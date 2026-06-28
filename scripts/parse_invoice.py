"""Throwaway: parse one PDF and print the mapped Invoice domain model.

Verifies the DI -> Invoice mapper end to end — especially that currency parses
correctly (e.g. '$ 212,09' should become 212.09, NOT 21209).

Run from anywhere:  python scripts/parse_invoice.py
"""

from pathlib import Path

from invoices.ingestion.parse import parse_invoice_file

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "data" / "valid" / "invoice_1.pdf"


def main() -> None:
    invoice = parse_invoice_file(PDF)
    print(invoice.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
