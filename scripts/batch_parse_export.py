"""ONE-SHOT (run before losing Azure): parse every PDF in data/valid/, store in Postgres,
and freeze the results to a git-tracked JSON so the work survives the laptop handover.

    python scripts/batch_parse_export.py

- Stores each parsed invoice in Postgres (visible in adminer).
- Writes exports/invoices.json (TRACKED by git) — reload at home with scripts/load_export.py.
- Resilient: a failure on one PDF is logged and skipped, not fatal. The Azure SDK
  auto-retries throttling (F0 is rate-limited), so just let it run.
"""

import asyncio
import json
from pathlib import Path

from invoices.db.session import init_db
from invoices.ingestion.parse import parse_invoice_file
from invoices.ingestion.store import save_invoice

ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT / "data" / "valid"
EXPORT = ROOT / "exports" / "invoices.json"


async def main() -> None:
    await init_db()
    pdfs = sorted(PDF_DIR.glob("*.pdf"))
    print(f"Found {len(pdfs)} PDFs in {PDF_DIR}\n")

    records: list[dict] = []
    ok = failed = 0
    for i, pdf in enumerate(pdfs, 1):
        try:
            invoice = parse_invoice_file(pdf)          # Azure DI call
            await save_invoice(invoice)                # -> Postgres
            records.append(
                {"source_file": pdf.name, "invoice": invoice.model_dump(mode="json")}
            )
            ok += 1
            print(f"[{i}/{len(pdfs)}] OK   {pdf.name}")
        except Exception as e:  # noqa: BLE001 - keep the batch alive
            failed += 1
            print(f"[{i}/{len(pdfs)}] FAIL {pdf.name}: {e}")

    EXPORT.parent.mkdir(parents=True, exist_ok=True)
    EXPORT.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nDone. Parsed {ok}, failed {failed}. Export -> {EXPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    asyncio.run(main())
