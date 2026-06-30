"""Throwaway: parse invoice_1, persist it, and read it back.

Run:  python scripts/store_invoice.py
Then refresh adminer -> the `invoices` and `line_items` tables now have rows.

NOTE: re-running inserts a NEW copy each time (no idempotency yet — that arrives in
the batch phase, Phase 5).
"""

import asyncio
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from invoices.db.models import InvoiceRow
from invoices.db.session import async_session, init_db
from invoices.ingestion.parse import parse_invoice_file
from invoices.ingestion.store import save_invoice

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "data" / "valid" / "invoice_1.pdf"


async def main() -> None:
    await init_db()  # idempotent: creates tables only if missing

    invoice = parse_invoice_file(PDF)
    pk = await save_invoice(invoice)
    print(f"Saved invoice -> DB id={pk}")

    # Read it back. We eager-load line_items with selectinload because in async,
    # touching a lazy relationship after the query would error (no implicit IO).
    async with async_session() as session:
        stmt = (
            select(InvoiceRow)
            .where(InvoiceRow.id == pk)
            .options(selectinload(InvoiceRow.line_items))
        )
        row = (await session.execute(stmt)).scalar_one()
        print(
            f"Read back: invoice_id={row.invoice_id}, total={row.invoice_total}, "
            f"iban={row.iban}, line_items={len(row.line_items)}"
        )


if __name__ == "__main__":
    asyncio.run(main())
