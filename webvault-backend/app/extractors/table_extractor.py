"""Table extractor – extracts HTML tables to structured JSON."""

from typing import Dict, List

from bs4 import BeautifulSoup


class TableExtractor:
    """Extract HTML tables and convert to structured data."""

    @staticmethod
    def extract(html: str) -> List[Dict]:
        """Extract all tables from HTML."""
        soup = BeautifulSoup(html, "lxml")
        tables = []

        for table in soup.find_all("table"):
            try:
                rows = table.find_all("tr")
                if not rows:
                    continue

                # Extract headers
                headers = []
                header_row = rows[0]
                for th in header_row.find_all(["th", "td"]):
                    headers.append(th.get_text(strip=True)[:255])

                if not headers:
                    continue

                # Extract data rows
                data_rows = []
                for row in rows[1:]:
                    cells = [
                        td.get_text(strip=True)[:1000]
                        for td in row.find_all(["td", "th"])
                    ]
                    if cells:
                        # Create dict mapping header to cell value
                        row_dict = {}
                        for i, cell in enumerate(cells):
                            key = headers[i] if i < len(headers) else f"col_{i}"
                            row_dict[key] = cell
                        data_rows.append(row_dict)

                if data_rows:
                    tables.append(
                        {
                            "table_html": str(table)[:50000],  # Limit HTML size
                            "table_data": data_rows[:1000],  # Max 1000 rows
                            "headers": headers,
                            "row_count": len(data_rows),
                            "col_count": len(headers),
                        }
                    )
            except Exception:
                continue

        return tables[:50]  # Max 50 tables per page
