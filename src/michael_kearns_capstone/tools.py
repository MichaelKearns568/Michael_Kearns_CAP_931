"""Public research retrieval, fictional demo fixture, and LangChain tools."""
from __future__ import annotations

import ipaddress
import re
from typing import List
from urllib.parse import parse_qs, quote_plus, unquote, urlsplit
from bs4 import BeautifulSoup
import httpx
from .models import valid_url

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}
MAX_HTML_BYTES = 1_500_000


def _is_safe_public_url(url: str) -> bool:
    if not valid_url(url):
        return False
    host = (urlsplit(url).hostname or "").lower()
    if host in {"localhost", "127.0.0.1", "0.0.0.0", "::1"} or host.endswith(".local"):
        return False
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            return False
    except ValueError:
        pass
    return True


def fetch_public_page(url: str, max_chars: int = 1200) -> str:
    """Fetch readable text from a public HTTP(S) URL with timeout and size guardrails."""
    if not _is_safe_public_url(url):
        return f"URL: {url}\nSTATUS: blocked_or_invalid_url"
    try:
        with httpx.Client(
            headers=DEFAULT_HEADERS,
            timeout=10.0,
            follow_redirects=True,
            max_redirects=5,
        ) as client:
            resp = client.get(url)
            resp.raise_for_status()
            raw = resp.content[:MAX_HTML_BYTES]
        soup = BeautifulSoup(raw.decode(
            "utf-8", errors="replace"), "html.parser")
        for tag in soup(["script", "style", "noscript", "svg"]):
            tag.decompose()
        title = soup.title.string.strip() if soup.title and soup.title.string else "Untitled"
        cleaned = re.sub(
            r"\s+", " ", soup.get_text(" ", strip=True))[:max_chars]
        return f"URL: {url}\nTITLE: {title}\nEXCERPT: {cleaned}"
    except Exception as exc:
        return f"URL: {url}\nSTATUS: fetch_error ({type(exc).__name__}: {exc})"


def search_public_sources(query: str, max_results: int = 5) -> List[dict[str, str]]:
    """Query public web search results for strategy, leadership, press, jobs, and filings."""
    q = query.strip()
    if not q:
        return []
    url = f"https://html.duckduckgo.com/html/?q={quote_plus(q)}"
    results: List[dict[str, str]] = []
    try:
        with httpx.Client(
            headers=DEFAULT_HEADERS,
            timeout=10.0,
            follow_redirects=True,
            max_redirects=5,
        ) as client:
            resp = client.get(url)
            resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        for row in soup.select(".result")[:max_results]:
            a_tag = row.select_one("a.result__a")
            snip_tag = row.select_one(".result__snippet")
            if not a_tag:
                continue
            href = a_tag.get("href", "")
            if "uddg=" in href:
                target = parse_qs(urlsplit(href).query).get("uddg", [""])[0]
                href = unquote(target) or href
            if _is_safe_public_url(href):
                results.append(
                    {
                        "title": a_tag.get_text(" ", strip=True),
                        "url": href,
                        "snippet": snip_tag.get_text(" ", strip=True) if snip_tag else "",
                    }
                )
    except Exception:
        return []
    return results


def check_keyword_alerts(text: str, keywords: tuple[str, ...] | list[str]) -> List[str]:
    """Return any user-selected alert keywords found in research/report text."""
    lowered = text.lower()
    return [kw for kw in keywords if kw and kw.lower() in lowered]


def demo_research(company_url: str) -> str:
    """Pure Python fixture; never visits a URL or invents real sources."""
    return (
        f"Requested prospect URL (not fetched): {company_url}\n"
        "FICTIONAL SCENARIO ONLY: Example Corporation is considering cloud "
        "modernization, analytics and process automation.\n"
        "Actual strategy, competitor relationships, leadership and financial "
        "filings: unverified.\n"
        "Sources: none retrieved. Do not treat this as actual prospect data."
    )


def build_research_tool():
    from langchain_core.tools import tool

    @tool
    def get_company_research(company_url: str, topic_query: str = "") -> str:
        """Fetch public webpage content and search public web sources for a company URL."""
        page_summary = fetch_public_page(company_url)
        domain = urlsplit(company_url).hostname or company_url
        search_q = topic_query.strip(
        ) or f"{domain} strategy leadership press release careers 10-K"
        hits = search_public_sources(search_q, max_results=3)
        if not hits:
            return f"{page_summary}\n\nPUBLIC_SEARCH_RESULTS: none retrieved."
        formatted_hits = "\n".join(
            f"- [{i}] {h['title']} | {h['url']} | {h['snippet']}"
            for i, h in enumerate(hits, start=1)
        )
        return f"{page_summary}\n\nPUBLIC_SEARCH_RESULTS:\n{formatted_hits}"

    return get_company_research
