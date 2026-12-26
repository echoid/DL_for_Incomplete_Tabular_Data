"""Check every exported year against annual_counts.csv and verify Figure 1a and Figure 3."""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check():
    lines = (ROOT / "Scopus_2026_queries.txt").read_text(encoding="utf-8-sig").splitlines()
    queries = {lines[i - 1]: q for i, q in enumerate(lines) if q.startswith("TITLE-ABS-KEY(")}
    with (ROOT / "annual_counts.csv").open(encoding="utf-8-sig", newline="") as f:
        table = list(csv.DictReader(f))
    years = list(range(2000, 2027))
    if len(queries) != 10 or list(table[0]) != ["year", *queries] or [int(r["year"]) for r in table] != years:
        raise ValueError("Unexpected query labels or publication years")
    def standard(query):
        return re.sub(r"\s*([()])\s*", r"\1", query.strip())
    for name, query in queries.items():
        with (ROOT / "year_exports" / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
            raw = list(csv.reader(f))
        header, = [r[0] for r in raw if r and "TITLE-ABS-KEY(" in r[0]]
        expression = header[header.index("TITLE-ABS-KEY("):]
        if standard(expression) not in {standard(query), standard(query + ")")}:
            raise ValueError(f"Query mismatch for {name}")
        data = {}
        for row in raw:
            if row and re.fullmatch(r"[0-9]{4}", row[0]):
                year, count = map(int, row)
                if year in data or year not in years or count < 0:
                    raise ValueError(f"Invalid row in {name} for {year}")
                data[year] = count
        if data != {int(r["year"]): int(r[name]) for r in table if r[name] != ""}:
            raise ValueError(f"Annual counts or missing years differ for {name}")
    total = mentions = 0
    for row in table:
        t, m, d, u = (int(row[k]) for k in list(queries)[:4])
        q10 = int(row["Q10_MAR_MNAR_phrases"])
        parts = (u - d, u - m, m + d - u, t - u)
        if min(parts) < 0 or sum(parts) != t or not 0 < q10 <= t:
            raise ValueError(f"Invalid partition or subset for {row['year']}")
        total += t
        mentions += q10
    print(f"All ten queries match. Figure 3 pooled share: {mentions:,} / {total:,} = {100*mentions/total:.2f}%")


if __name__ == "__main__":
    check()
