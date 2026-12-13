"""Check that the shipped SQL answer key remains valid on the installed engine."""

import json
from pathlib import Path

import pytest

from python.sql_benchmark import SqlBenchmarkRunner, _columns_match, _values_match


DATA_DIR = Path(__file__).resolve().parents[1] / "sql_benchmark_data"
QUESTIONS = json.loads((DATA_DIR / "questions.json").read_text(encoding="utf-8"))["questions"]


@pytest.fixture(scope="module")
def reference_runner():
    with SqlBenchmarkRunner(llm_callback=None, data_dir=DATA_DIR) as runner:
        yield runner


@pytest.mark.parametrize("question", QUESTIONS, ids=[str(q["id"]) for q in QUESTIONS])
def test_reference_query_matches_saved_answer(reference_runner, question):
    # Exercise the same normalization, CSV loading and execution path as the
    # benchmark. Never regenerate the answer key from the upgraded engine.
    sql = reference_runner.normalize_sql(question["sql"])
    actual = reference_runner._execute_sql(sql)

    assert actual.row_count == question["row_count"]
    assert _columns_match(question["columns"], actual.columns), actual.columns
    assert _values_match(question["first_row"], actual.first_row), actual.first_row
