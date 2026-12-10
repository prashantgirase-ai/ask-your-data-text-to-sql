"""Execution-accuracy benchmark: compare RESULTS of generated SQL vs reference SQL (not the SQL text).
Run: python src/benchmark.py   (needs ANTHROPIC_API_KEY). Add more questions to reach ~40 for a credible number.
"""
import json
from pathlib import Path
import pandas as pd
from db import run_query
from llm import generate_sql

CASES = json.load(open(Path(__file__).resolve().parents[1] / "data" / "benchmark.json"))


def same(a: pd.DataFrame, b: pd.DataFrame) -> bool:
    if a.shape != b.shape:
        return False
    a2 = a.round(2).astype(str).apply(lambda c: sorted(c), axis=0)
    b2 = b.round(2).astype(str).apply(lambda c: sorted(c), axis=0)
    return a2.equals(b2)


def main():
    ok = 0
    for c in CASES:
        try:
            _, got, _ = generate_sql(c["question"], run_query)
            hit = same(got, run_query(c["sql"]))
        except Exception as e:
            hit = False; print("ERR", c["question"], e)
        ok += hit
        print("PASS" if hit else "FAIL", "|", c["question"])
    print(f"\nExecution accuracy: {ok}/{len(CASES)} = {ok/len(CASES):.0%}")

if __name__ == "__main__":
    main()
