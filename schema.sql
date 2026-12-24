-- The database your pipeline has to produce. Do not rename tables or columns.
-- You may add constraints or indexes if you can explain why you need them.

CREATE TABLE receipts (
    id             INTEGER PRIMARY KEY,
    vendor         TEXT,
    receipt_number TEXT,
    date           TEXT,     -- YYYY-MM-DD
    currency       TEXT,     -- three-letter code, e.g. USD
    subtotal       REAL,
    tax            REAL,
    total          REAL,
    source_file    TEXT,     -- the image this came from
    needs_review   INTEGER   -- 1 if the printed numbers don't add up, otherwise 0
);

CREATE TABLE line_items (
    id          INTEGER PRIMARY KEY,
    receipt_id  INTEGER REFERENCES receipts(id),
    description TEXT,
    quantity    REAL,
    unit        TEXT,        -- only if printed next to the quantity, e.g. kg
    unit_price  REAL,
    line_total  REAL
);

-- Rules
-- 1. Store what the receipt prints, even if it looks wrong.
-- 2. If the receipt does not show a value, store NULL.
-- 3. Each purchase appears once, however many times you run the pipeline.
