"""Checks on the finished database. They only read it, so how you fill it is up to you."""
from difflib import SequenceMatcher
from pathlib import PurePath

COLUMNS = {
    "receipts": {"id", "vendor", "receipt_number", "date", "currency", "subtotal", "tax",
                 "total", "source_file", "needs_review"},
    "line_items": {"id", "receipt_id", "description", "quantity", "unit", "unit_price", "line_total"},
}


def clean(value):
    return " ".join(str(value or "").split()).casefold()


def similar(a, b):
    """True for the same text, allowing for small OCR typos."""
    return SequenceMatcher(None, clean(a), clean(b)).ratio() >= 0.85


def same_number(actual, expected):
    if actual is None or expected is None:
        return actual is None and expected is None
    try:
        return abs(float(actual) - float(expected)) < 0.005
    except ValueError:
        return False


def find(db, expected):
    number = clean(expected["receipt_number"])
    rows = [r for r in db.execute("SELECT * FROM receipts") if clean(r["receipt_number"]) == number]
    assert rows, (f"No receipt with the number printed on {expected['source_files'][0]}. "
                  "Is it missing, or was the number stored differently?")
    return rows[0]


def items_of(db, row):
    return db.execute("SELECT * FROM line_items WHERE receipt_id = ?", (row["id"],)).fetchall()


def where(expected):
    return f"Compare it with {expected['source_files'][0]}."


# --- whole database ---

def test_schema(db):
    for table, wanted in COLUMNS.items():
        actual = {r["name"] for r in db.execute(f"PRAGMA table_info({table})")}
        assert wanted <= actual, f"Table {table} is missing: {sorted(wanted - actual)}"


def test_each_purchase_is_stored_once(db, all_expected):
    numbers = [clean(r["receipt_number"]) for r in db.execute("SELECT * FROM receipts")]
    repeated = sorted({n for n in numbers if numbers.count(n) > 1})
    assert not repeated, f"Stored more than once: {repeated}"
    assert len(numbers) == len(all_expected), (
        f"Found {len(numbers)} receipts, but there are {len(all_expected)} different purchases.")


def test_every_item_belongs_to_a_receipt(db):
    lost = db.execute("SELECT description FROM line_items WHERE receipt_id IS NULL "
                      "OR receipt_id NOT IN (SELECT id FROM receipts)").fetchall()
    assert not lost, f"Items without a receipt: {[r['description'] for r in lost]}"


# --- one receipt at a time ---

def test_vendor(db, expected):
    actual = find(db, expected)["vendor"]
    assert similar(actual, expected["vendor"]), f"vendor is {actual!r}. {where(expected)}"


def test_date(db, expected):
    actual = find(db, expected)["date"]
    assert actual == expected["date"], f"date is {actual!r}. {where(expected)}"


def test_currency(db, expected):
    actual = find(db, expected)["currency"]
    assert clean(actual) == clean(expected["currency"]), f"currency is {actual!r}. {where(expected)}"


def test_amounts(db, expected):
    row = find(db, expected)
    wrong = [f"{f} is {row[f]!r}" for f in ("subtotal", "tax", "total")
             if not same_number(row[f], expected[f])]
    assert not wrong, f"{', '.join(wrong)}. {where(expected)}"


def test_source_file(db, expected):
    actual = find(db, expected)["source_file"]
    name = PurePath(str(actual).replace("\\", "/")).name
    assert name in expected["source_files"], f"source_file is {actual!r}, which is a different receipt."


def test_needs_review(db, expected):
    actual = find(db, expected)["needs_review"]
    assert actual in (0, 1), f"needs_review is {actual!r}, it should be 0 or 1."
    assert bool(actual) == expected["needs_review"], (
        f"needs_review is {actual}. Check the arithmetic on {expected['source_files'][0]}.")


def test_items(db, expected):
    left = items_of(db, find(db, expected))
    wrong = []
    for item in expected["items"]:
        match = next((r for r in left if similar(r["description"], item["description"])), None)
        if match is None:
            wrong.append("an item on the receipt was not found by its description")
            continue
        left.remove(match)
        for field in ("quantity", "unit_price", "line_total"):
            if not same_number(match[field], item[field]):
                wrong.append(f"{match['description']!r}: {field} is {match[field]!r}")
        # Units are only checked where the receipt prints one beside the quantity.
        if item["unit"] and clean(match["unit"]) != clean(item["unit"]):
            wrong.append(f"{match['description']!r}: unit is {match['unit']!r}")
    wrong += [f"{r['description']!r} is not an item on this receipt" for r in left]
    assert not wrong, f"{'; '.join(wrong)}. {where(expected)}"
