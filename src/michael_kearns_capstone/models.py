"""Validated data shared by the interface and the workflow."""
from dataclasses import asdict, dataclass, field
import io
from urllib.parse import urlsplit
from docx import Document
from pypdf import PdfReader


def valid_url(value: str) -> bool:
    """Basic syntax check only; NOT safe URL fetching or SSRF protection."""
    try:
        parsed = urlsplit(value)
        _ = parsed.port  # Raises for malformed port values.
        return (
            parsed.scheme in {"http", "https"}
            and bool(parsed.hostname)
            and not parsed.username
            and not parsed.password
            and not any(char.isspace() for char in value)
        )
    except ValueError:
        return False


def derive_company_id(company_url: str) -> str:
    host = (urlsplit(company_url).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host.split(".")[0] if host else "prospect"


def extract_uploaded_text(filename: str, raw_bytes: bytes, max_chars: int = 8000) -> str:
    """Extract text from optional product sheet/deck (.txt, .md, .pdf, .docx)."""
    if not raw_bytes:
        return ""
    lower = filename.lower()
    if lower.endswith((".txt", ".md")):
        return raw_bytes.decode("utf-8", errors="replace")[:max_chars]
    if lower.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(raw_bytes))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        return text[:max_chars]
    if lower.endswith(".docx"):
        doc = Document(io.BytesIO(raw_bytes))
        text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
        return text[:max_chars]
    raise ValueError(
        "Unsupported file type. Upload a .txt, .md, .pdf, or .docx file.")


@dataclass(frozen=True)
class SalesInputs:
    product_name: str
    company_url: str
    product_category: str
    competitors: tuple[str, ...]
    value_proposition: str
    target_customer: str
    product_doc_text: str = ""
    alert_keywords: tuple[str, ...] = field(default_factory=tuple)

    @property
    def company_id(self) -> str:
        return derive_company_id(self.company_url)

    @classmethod
    def from_form(
        cls,
        product_name,
        company_url,
        product_category,
        competitors,
        value_proposition,
        target_customer,
        *,
        product_doc_text: str = "",
        alert_keywords: str | tuple[str, ...] | list[str] = (),
    ):
        fields = [
            product_name,
            company_url,
            product_category,
            value_proposition,
            target_customer,
        ]
        fields = [field.strip() for field in fields]
        if not all(fields):
            raise ValueError("Complete all required fields.")
        if any(len(field) > 2000 for field in fields):
            raise ValueError("Keep each field under 2,001 characters.")
        urls = tuple(
            dict.fromkeys(
                line.strip() for line in competitors.splitlines() if line.strip()
            )
        )
        if not valid_url(fields[1]):
            raise ValueError("Enter a valid HTTP(S) company URL.")
        if not urls or len(urls) > 10 or not all(valid_url(u) and len(u) <= 2000 for u in urls):
            raise ValueError("Enter 1–10 valid competitor URLs, one per line.")

        doc_cleaned = (product_doc_text or "").strip()[:8000]
        if isinstance(alert_keywords, str):
            kw_tuple = tuple(
                dict.fromkeys(k.strip()
                              for k in alert_keywords.split(",") if k.strip())
            )
        else:
            kw_tuple = tuple(
                dict.fromkeys(str(k).strip()
                              for k in alert_keywords if str(k).strip())
            )

        return cls(
            fields[0],
            fields[1],
            fields[2],
            urls,
            fields[3],
            fields[4],
            product_doc_text=doc_cleaned,
            alert_keywords=kw_tuple,
        )

    def to_dict(self):
        return asdict(self)


def example_inputs() -> SalesInputs:
    return SalesInputs.from_form(
        "Intelligent Analytics Platform",
        "https://example.com",
        "Enterprise Data Analytics",
        "https://example.org",
        "Automate reporting and improve business intelligence.",
        "Chief Data Officer (example role)",
    )
