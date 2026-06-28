"""Map Azure Document Intelligence output into our domain `Invoice` model.

Separation of duties: the client (`clients/document_intelligence.py`) just "talks to
Azure" and returns the raw `AnalyzeResult`; this module owns the translation into our
schema. That keeps the boundary thin and the domain mapping in one place.
"""

from decimal import Decimal
from pathlib import Path

from azure.ai.documentintelligence.models import AnalyzeResult, DocumentField

from invoices.clients.document_intelligence import analyze_invoice
from invoices.models import Invoice, LineItem

# --- small helpers that pull DI's *typed* values (never the raw string) ---------------


def _money(field: DocumentField | None) -> Decimal | None:
    """CURRENCY field -> Decimal. Via str() so we don't inherit float artifacts."""
    if field is None or field.value_currency is None or field.value_currency.amount is None:
        return None
    return Decimal(str(field.value_currency.amount))


def _number(field: DocumentField | None) -> Decimal | None:
    if field is None or field.value_number is None:
        return None
    return Decimal(str(field.value_number))


def _text(field: DocumentField | None) -> str | None:
    """Prefer the typed string; fall back to raw content (e.g. for ADDRESS fields)."""
    if field is None:
        return None
    return field.value_string or field.content


def _date(field: DocumentField | None):
    return field.value_date if field is not None else None


def _extract_iban(fields: dict[str, DocumentField]) -> tuple[str | None, float | None]:
    """IBAN lives at PaymentDetails[0].IBAN: navigate array -> object -> sub-field."""
    payment = fields.get("PaymentDetails")
    if payment is None or not payment.value_array:
        return None, None
    first = payment.value_array[0]
    if first.value_object is None:
        return None, None
    iban = first.value_object.get("IBAN")
    if iban is None:
        return None, None
    return (iban.value_string or iban.content), iban.confidence


def _line_items(fields: dict[str, DocumentField]) -> list[LineItem]:
    items = fields.get("Items")
    if items is None or not items.value_array:
        return []
    result: list[LineItem] = []
    for item in items.value_array:
        obj = item.value_object or {}
        result.append(
            LineItem(
                description=_text(obj.get("Description")),
                quantity=_number(obj.get("Quantity")),
                unit=_text(obj.get("Unit")),
                unit_price=_money(obj.get("UnitPrice")),
                amount=_money(obj.get("Amount")),
                tax_rate=_text(obj.get("TaxRate")),
            )
        )
    return result


# --- the public mapping functions -----------------------------------------------------


def result_to_invoice(result: AnalyzeResult) -> Invoice:
    """Translate the first recognized document in an AnalyzeResult into our Invoice."""
    documents = result.documents or []
    if not documents:
        return Invoice()  # nothing recognized; return empty and flag upstream later
    fields = documents[0].fields or {}

    iban, iban_confidence = _extract_iban(fields)
    return Invoice(
        invoice_id=_text(fields.get("InvoiceId")),
        invoice_date=_date(fields.get("InvoiceDate")),
        vendor_name=_text(fields.get("VendorName")),
        vendor_address=_text(fields.get("VendorAddress")),
        customer_name=_text(fields.get("CustomerName")),
        customer_address=_text(fields.get("CustomerAddress")),
        customer_tax_id=_text(fields.get("CustomerTaxId")),
        subtotal=_money(fields.get("SubTotal")),
        total_tax=_money(fields.get("TotalTax")),
        invoice_total=_money(fields.get("InvoiceTotal")),
        iban=iban,
        iban_confidence=iban_confidence,
        line_items=_line_items(fields),
    )


def parse_invoice_file(pdf_path: str | Path) -> Invoice:
    """Convenience: analyze a PDF with DI and return the mapped Invoice."""
    return result_to_invoice(analyze_invoice(pdf_path))
