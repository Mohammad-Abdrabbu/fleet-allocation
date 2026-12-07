from pathlib import Path

from fleet.report import load_rows, markdown_table, summarize

rows = load_rows("results/results.csv")
summary = summarize(rows)
text = (
    "## Finishing time (lower is better) — mean ± std over 10 seeds, 20 tasks\n\n"
    + markdown_table(summary, "finish")
    + "\n\n## Total distance (lower is better) — mean ± std over 10 seeds, 20 tasks\n\n"
    + markdown_table(summary, "distance")
    + "\n"
)
Path("results/results.md").write_text(text)
print(text)