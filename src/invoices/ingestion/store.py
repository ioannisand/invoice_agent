"""Persist a domain Invoice into the database.

The mapping (Pydantic `Invoice` -> SQLAlchemy rows) is the seam where our two model
worlds meet: validation/IO on one side, storage on the other.
"""

from invoices.db.models import InvoiceRow, LineItemRow
from invoices.db.session import async_session
from invoices.models import Invoice


def invoice_to_row(invoice: Invoice) -> InvoiceRow:
    """Map the Pydantic Invoice to ORM rows, line items included."""
    return InvoiceRow(
        invoice_id=invoice.invoice_id,
        invoice_date=invoice.invoice_date,
        vendor_name=invoice.vendor_name,
        vendor_address=invoice.vendor_address,
        customer_name=invoice.customer_name,
        customer_address=invoice.customer_address,
        customer_tax_id=invoice.customer_tax_id,
        subtotal=invoice.subtotal,
        total_tax=invoice.total_tax,
        invoice_total=invoice.invoice_total,
        iban=invoice.iban,
        iban_confidence=invoice.iban_confidence,
        line_items=[
            LineItemRow(
                description=li.description,
                quantity=li.quantity,
                unit=li.unit,
                unit_price=li.unit_price,
                amount=li.amount,
                tax_rate=li.tax_rate,
            )
            for li in invoice.line_items
        ],
    )


async def save_invoice(invoice: Invoice) -> int:
    """Persist an Invoice (and its line items) in one transaction; return its DB id.

    Assigning the LineItemRows to `row.line_items` and adding just the parent is enough:
    the relationship cascades the inserts and fills each item's `invoice_pk` for us.
    """
    async with async_session() as session:
        row = invoice_to_row(invoice)
        session.add(row)
        await session.commit()
        return row.id
