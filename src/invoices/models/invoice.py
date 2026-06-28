"""The shared invoice data contract.

Pydantic models that ingestion *produces* and the API/agent later *consume* — one
definition, imported by both. Two deliberate choices:
  - Every field is Optional: real extraction is imperfect, so we ingest invoices with
    gaps and flag them later, rather than rejecting them (the opposite of config.py,
    which is strict because a missing setting means a broken app).
  - Money is `Decimal`, never `float` (floats can't represent 0.10 exactly).
"""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class LineItem(BaseModel):
    description: str | None = None
    quantity: Decimal | None = None
    unit: str | None = None
    unit_price: Decimal | None = None
    amount: Decimal | None = None
    tax_rate: str | None = None


class Invoice(BaseModel):
    invoice_id: str | None = None
    invoice_date: date | None = None

    vendor_name: str | None = None
    vendor_address: str | None = None
    customer_name: str | None = None
    customer_address: str | None = None
    customer_tax_id: str | None = None

    subtotal: Decimal | None = None
    total_tax: Decimal | None = None
    invoice_total: Decimal | None = None

    # The IBAN is buried in DI's PaymentDetails[] — we promote it here, with its
    # confidence, because it's the field this whole project revolves around.
    iban: str | None = None
    iban_confidence: float | None = None

    line_items: list[LineItem] = []
