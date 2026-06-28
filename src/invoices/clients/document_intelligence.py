"""Thin wrapper around Azure Document Intelligence.

This lives in `clients/` — the external-services boundary — so it's allowed to import
the heavy Azure SDK. The shared `models`/`core` packages deliberately do NOT import it,
which keeps the future API container slim (it can `import invoices.models` without the
ingestion SDKs).
"""

from pathlib import Path

from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.ai.documentintelligence.models import AnalyzeResult
from azure.core.credentials import AzureKeyCredential

from invoices.core.config import settings


def get_client() -> DocumentIntelligenceClient:
    """Build a Document Intelligence client from validated settings."""
    return DocumentIntelligenceClient(
        endpoint=settings.documentintelligence_endpoint,
        credential=AzureKeyCredential(settings.documentintelligence_key),
    )


def analyze_invoice(pdf_path: str | Path) -> AnalyzeResult:
    """Run the `prebuilt-invoice` model on a local PDF and return the full result.

    Long-running-operation (poller) pattern: `begin_analyze_document` *starts* the job
    and returns a poller; `.result()` blocks until Azure finishes, then hands back the
    parsed `AnalyzeResult`. The `with` blocks close the HTTP transport and the file.
    """
    with get_client() as client, open(pdf_path, "rb") as f:
        poller = client.begin_analyze_document("prebuilt-invoice", body=f)
        return poller.result()
