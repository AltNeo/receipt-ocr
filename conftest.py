"""Connects the checks to a database and to the expected answers beside each test file."""
import json
import os
import sqlite3
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
# test folder: (images, database)
RUNS = {"tests": ("receipts", "receipts.db"), "hidden_tests": ("hidden_tests/receipts", "hidden.db")}


def load(folder):
    return json.loads((folder / "expected.json").read_text(encoding="utf-8"))


def pytest_generate_tests(metafunc):
    if "expected" in metafunc.fixturenames:
        answers = load(Path(metafunc.module.__file__).parent)
        names = [Path(a["source_files"][0]).stem for a in answers]
        metafunc.parametrize("expected", answers, ids=names)


@pytest.fixture
def all_expected(request):
    return load(request.path.parent)


@pytest.fixture
def db(request):
    images, name = RUNS[request.path.parent.name]
    path = Path(os.environ.get("RECEIPTS_DB", ROOT / name))
    if not path.exists():
        pytest.fail(f"{path.name} does not exist yet. Run: python main.py {images} {name}", pytrace=False)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    yield connection
    connection.close()
