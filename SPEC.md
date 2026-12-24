# Project spec

## Goal

Read every receipt image in a folder and store the purchases in one SQLite database, in one format, whatever the receipt looked like.

**Command:** `python main.py <image folder> <database file>`

**Included:** OCR, one-shot AI harmonization, validation, SQLite.
**Not included:** a user interface, hosting, training a model, handwriting.

## Rules the tests check

The tables are in `schema.sql`. How you fill them is up to you.

1. Store what the receipt prints, even if it looks wrong.
2. If the receipt doesn't show a value, store `NULL`. Don't guess or calculate it.
3. Each purchase appears once, however many images show it and however often you run the program.
4. `needs_review` is 1 if the numbers printed on the receipt don't add up, otherwise 0.
5. `date` is `YYYY-MM-DD`. `currency` is a three-letter code.
6. `receipt_number` is text, exactly as printed.
7. `unit` is filled when a unit is printed beside the quantity in that row.
8. Every line item belongs to a receipt, and only real items are stored as items.
9. `source_file` is the image the receipt came from.

Amounts and quantities must be exact. The order of items, capital letters, extra spaces and small typos in names don't matter.

## Concepts

The agent ticks a box only after the quiz, and adds your explanation in your words.

- [ ] **1. Pipeline:** what each stage receives and returns, and how to find the stage that caused a wrong answer
  - My explanation:
- [ ] **2. OCR:** what it gives you, and what it loses
  - My explanation:
- [ ] **3. Data modelling:** why there are two tables, and what makes a purchase unique
  - My explanation:
- [ ] **4. Harmonization:** different names and formats for the same thing
  - My explanation:
- [ ] **5. Structured AI output:** one-shot prompting, and what a schema does and doesn't guarantee
  - My explanation:
- [ ] **6. Validation:** how code can check an answer without knowing the right one
  - My explanation:
- [ ] **7. Safe storage:** what happens if the program runs twice, or stops halfway
  - My explanation:

## My design

For each stage: what goes in, what comes out, what it decides, and what happens when something goes wrong.

### What differs between the receipts

### OCR

### AI harmonizer

### Validation

### Storage

## Build progress

- [ ] OCR
- [ ] AI harmonizer
- [ ] Validation
- [ ] Storage
- [ ] `pytest` passes after running the pipeline twice
- [ ] `pytest hidden_tests` passes
- [ ] I can explain the whole pipeline

## Bug log

| What failed | Which stage caused it | How I knew | What I changed |
|---|---|---|---|
