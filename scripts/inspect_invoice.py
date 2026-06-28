"""Throwaway exploration: parse ONE invoice and look at what Document Intelligence returns.

Run from anywhere:  python scripts/inspect_invoice.py
LEARNING tool, not part of the package — replaced by real ingestion in Phase 3.
Now recurses into nested ARRAY/OBJECT fields, so we can see line `Items` and the
`PaymentDetails` sub-fields (where the IBAN should live).
"""

from pathlib import Path

from invoices.clients.document_intelligence import analyze_invoice

# Anchor the data path to the project root (parents[1] of scripts/), so this runs
# regardless of the current working directory — same lesson as config.py.
ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "data" / "valid" / "invoice_1.pdf"


def dump_field(name: str, field, indent: int = 2) -> None:
    """Recursively print a DocumentField.

    A field's data lives in ONE of three places depending on its type:
      - ARRAY  -> `.value_array`  (a list of fields)
      - OBJECT -> `.value_object` (a dict of sub-fields)
      - scalar -> `.content` (raw text) + a typed `.value_*`
    We detect which by checking those attributes, and recurse into the containers.
    """
    pad = " " * indent
    if field.value_array is not None:
        print(f"{pad}{name}: array[{len(field.value_array)}]")
        for i, item in enumerate(field.value_array):
            dump_field(f"[{i}]", item, indent + 4)
    elif field.value_object is not None:
        print(f"{pad}{name}: object")
        for sub_name, sub in field.value_object.items():
            dump_field(sub_name, sub, indent + 4)
    else:
        print(f"{pad}{name}: ({field.type}) conf={field.confidence} -> {field.content!r}")


def main() -> None:
    print(f"Analyzing: {PDF.name}\n")
    result = analyze_invoice(PDF)

    documents = result.documents or []
    print(f"Documents found: {len(documents)}\n")

    for i, doc in enumerate(documents):
        print(f"=== Document {i}  (doc_type={doc.doc_type}, confidence={doc.confidence}) ===")
        for name, field in (doc.fields or {}).items():
            dump_field(name, field)
        print()

    # Cross-check: where the IBAN sits in the raw OCR text (compare vs PaymentDetails above).
    content = result.content or ""
    idx = content.upper().find("IBAN")
    if idx != -1:
        print(">>> Raw content around 'IBAN':")
        print("    " + content[max(0, idx - 10) : idx + 70].replace("\n", " "))


if __name__ == "__main__":
    main()
