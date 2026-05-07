from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

import httpx
from bs4 import BeautifulSoup

from .parser import normalize_text, parse_registry_records


DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
)


@dataclass(slots=True)
class NafdacScraper:
    base_url: str
    timeout: float = 30.0

    async def fetch_html(self, path: str | None = None) -> str:
        url = self.base_url if path is None else f"{self.base_url.rstrip('/')}/{path.lstrip('/')}"
        async with httpx.AsyncClient(
            timeout=self.timeout,
            follow_redirects=True,
            headers={"User-Agent": DEFAULT_USER_AGENT},
        ) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.text

    def extract_rows(self, html: str) -> list[dict[str, Any]]:
        soup = BeautifulSoup(html, "html.parser")
        records: list[dict[str, Any]] = []

        for table in soup.find_all("table"):
            headers = [normalize_text(cell.get_text(" ", strip=True)).lower() for cell in table.find_all("th")]
            for row in table.find_all("tr"):
                cells = [normalize_text(cell.get_text(" ", strip=True)) for cell in row.find_all(["td", "th"])]
                if not cells:
                    continue

                if headers and len(headers) == len(cells):
                    records.append(dict(zip(headers, cells, strict=False)))
                elif len(cells) >= 2:
                    records.append({"nafdac_number": cells[0], "drug_name": cells[1], **_extra_cells_to_record(cells)})

        return records

    async def scrape(self, path: str | None = None) -> list[dict[str, Any]]:
        html = await self.fetch_html(path)
        return self.extract_rows(html)


def _extra_cells_to_record(cells: list[str]) -> dict[str, Any]:
    record: dict[str, Any] = {}
    if len(cells) > 2:
        record["manufacturer"] = cells[2]
    if len(cells) > 3:
        record["status"] = cells[3]
    if len(cells) > 4:
        record["expiry_date"] = cells[4]
    if len(cells) > 5:
        record["batch_number"] = cells[5]
    return record


async def scrape_registry_page(base_url: str, path: str | None = None) -> list[dict[str, Any]]:
    scraper = NafdacScraper(base_url=base_url)
    html = await scraper.fetch_html(path)
    return scraper.extract_rows(html)


async def scrape_and_parse_registry(base_url: str, path: str | None = None):
    raw_records = await scrape_registry_page(base_url, path)
    return parse_registry_records(raw_records)
