"""SQLAlchemy ORM models — how invoices are STORED.

Distinct from the Pydantic `Invoice` (validation / I/O); a mapper bridges the two.
SQLAlchemy 2.0 typed style: `Mapped[...]` annotations drive the column types, and
`mapped_column(...)` adds specifics (primary key, foreign key, precision, index).
"""

from datetime import date
from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from invoices.db.base import Base


class InvoiceRow(Base):
    __tablename__ = "invoices"

    # Surrogate primary key: our own clean id, separate from the document's `invoice_id`
    # (which is extracted data — not guaranteed unique, clean, or even present).
    id: Mapped[int] = mapped_column(primary_key=True)

    invoice_id: Mapped[str | None] = mapped_column(index=True)
    invoice_date: Mapped[date | None]
    vendor_name: Mapped[str | None]
    vendor_address: Mapped[str | None]
    customer_name: Mapped[str | None]
    customer_address: Mapped[str | None]
    customer_tax_id: Mapped[str | None]

    # Money as NUMERIC(12,2): exact decimals in the DB, matching our Pydantic Decimal.
    subtotal: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    total_tax: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    invoice_total: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))

    iban: Mapped[str | None] = mapped_column(index=True)
    iban_confidence: Mapped[float | None]

    # One-to-many: an invoice has many line items. delete-orphan => deleting an
    # invoice (or detaching an item) deletes the item rows too.
    line_items: Mapped[list["LineItemRow"]] = relationship(
        back_populates="invoice", cascade="all, delete-orphan"
    )


class LineItemRow(Base):
    __tablename__ = "line_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    # Foreign key linking each item back to its parent invoice's surrogate id.
    invoice_pk: Mapped[int] = mapped_column(ForeignKey("invoices.id"))

    description: Mapped[str | None]
    quantity: Mapped[Decimal | None] = mapped_column(Numeric(12, 3))
    unit: Mapped[str | None]
    unit_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    amount: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    tax_rate: Mapped[str | None]

    invoice: Mapped["InvoiceRow"] = relationship(back_populates="line_items")
