import datetime as dt
import price_history as h

D = dt.date
q = h.periods("quarter", D(2023, 12, 31), D(2026, 12, 30))
# 1095 days before 30 Dec 2026 is 31 Dec 2023: Q4 2023 is only partly available and stays out.
assert q[0] == ("2024 Q1", D(2024, 1, 1), D(2024, 3, 31)) and q[-1] == ("2026 Q4", D(2026, 10, 1), D(2026, 12, 30)), q
assert len(q) == 12
m = h.periods("month", D(2026, 1, 1), D(2026, 3, 1))
assert [x[0] for x in m] == ["2026-01", "2026-02", "2026-03"] and m[1][2] == D(2026, 2, 28) and m[2][2] == D(2026, 3, 1)
assert h.periods("year", D(2024, 5, 1), D(2026, 12, 30))[0] == ("2024", D(2024, 1, 1), D(2024, 12, 31))
assert h.add_months(D(2026, 12, 1), 1) == D(2027, 1, 1)

answers = iter([(100, 50), (None, 0), (300, 3), (120, 40)])
h.search = lambda token, **k: {"summary": dict(zip(("median", "sales_used"), next(answers)), currency="USD", units_sold=1, listings_sold=1, listings_used=500 if k["sold_after"] == D(2026, 1, 1) else 9, average=None, min=None, max=None)}
rows = h.history("t", "month", D(2026, 1, 1), today=D(2026, 4, 30), q="x")
assert [r["note"] for r in rows] == ["newest 500 listings", "few sales", "few sales", "not finished"], rows
assert h.change(rows)[2] == 20.0  # The month with 3 sales does not count.
assert h.svg(rows, "a < b & c").count("<rect") == 5 and "a &lt; b &amp; c" in h.svg(rows, "a < b & c")
print("ok")

# The copy in the skill must stay the same.
import pathlib
here = pathlib.Path(__file__).parent
assert (here / "price_history.py").read_text(encoding="utf-8") == (here / "skills/ebay-price-history/scripts/price_history.py").read_text(encoding="utf-8")
