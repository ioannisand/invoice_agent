"""Reload exports/invoices.json into Postgres — NO Azure needed.

Run at home after `docker compose up -d` and `pip install -e ".[db]"`:

    python scripts/load_export.py

Rebuilds the database from the frozen extraction output, so you continue exactly where
you left off without re-parsing any PDFs.
"""

import asyncio
import json
from pathlib import Path

from invoices.db.session import init_db
from invoices.ingestion.store import save_invoice
from invoices.models import Invoice

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "exports" / "invoices.json"


async def main() -> None:
    await init_db()
    records = json.loads(EXPORT.read_text(encoding="utf-8"))
    for i, rec in enumerate(records, 1):
        invoice = Invoice.model_validate(rec["invoice"])  # JSON -> typed Invoice
        await save_invoice(invoice)
        print(f"[{i}/{len(records)}] loaded {rec['source_file']}")
    print(f"\nLoaded {len(records)} invoices into Postgres.")


if __name__ == "__main__":
    asyncio.run(main())
