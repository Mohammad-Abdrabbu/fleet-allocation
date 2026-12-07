import pytest

from fleet.experiment import write_csv
from fleet.report import load_rows, markdown_table, summarize


def row(allocator, robots, seed, finish, distance, completed=5):
    return {"allocator": allocator, "robots": robots, "seed": seed,
            "finish": finish, "distance": distance, "completed": completed}


# §2's Q2 numbers: 20, 22, 24 → 22.0 ± 2.0
ROWS = [
    row("a", 3, 0, 20, 100.0), row("a", 3, 1, 22, 100.0), row("a", 3, 2, 24, 100.0),
    row("b", 3, 0, 10, 50.0),  row("b", 3, 1, 10, 60.0),  row("b", 3, 2, 10, 70.0),
    row("a", 4, 0, 15, 80.0),  row("a", 4, 1, 15, 80.0),  row("a", 4, 2, 15, 80.0),
    row("b", 4, 0, 9, 40.0),   row("b", 4, 1, 11, 40.0),  row("b", 4, 2, 13, 40.0),
]


def test_load_rows_converts_types(tmp_path):
    p = tmp_path / "r.csv"
    write_csv(ROWS, p)
    back = load_rows(p)
    assert back == ROWS                       # same values AND types: ints are ints, distance a float
    assert isinstance(back[0]["finish"], int) and isinstance(back[0]["distance"], float)


def test_summarize_mean_and_std():
    s = {(x["allocator"], x["robots"]): x for x in summarize(ROWS)}
    assert len(s) == 4
    a3 = s[("a", 3)]
    assert a3["runs"] == 3
    assert a3["finish_mean"] == 22 and a3["finish_std"] == pytest.approx(2.0)     # §2 Q2
    assert a3["distance_mean"] == 100 and a3["distance_std"] == 0                  # no spread at all
    b3 = s[("b", 3)]
    assert b3["distance_mean"] == 60 and b3["distance_std"] == pytest.approx(10.0)


def test_markdown_table_exact():
    expected = (
        "| allocator | 3 robots | 4 robots |\n"
        "|---|---|---|\n"
        "| a | 22.0 ± 2.0 | 15.0 ± 0.0 |\n"
        "| b | 10.0 ± 0.0 | 11.0 ± 2.0 |"
    )
    assert markdown_table(summarize(ROWS), "finish") == expected


def test_real_results_have_every_group():
    rows = load_rows("results/results.csv")
    assert len(rows) == 240 and all(r["completed"] == 20 for r in rows)
    summary = summarize(rows)
    assert len(summary) == 4 * 6 and all(s["runs"] == 10 for s in summary)