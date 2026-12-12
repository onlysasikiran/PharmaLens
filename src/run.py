import argparse
from pathlib import Path
from time import perf_counter

import pandas as pd

from .analyze import analyze, recommendations
from .clean import clean
from .simulate import simulate
from .study import ROOT, SEED


def run(data_dir, raw_path=None, seed=SEED):
    if raw_path is None:
        raw_path = data_dir / "raw" / "synthetic_responses.csv"
        raw_path.parent.mkdir(parents=True, exist_ok=True)
        simulate(seed).to_csv(raw_path, index=False)

    processed = data_dir / "processed"
    processed.mkdir(parents=True, exist_ok=True)
    start = perf_counter()
    raw = pd.read_csv(raw_path, dtype=str, keep_default_na=False)
    cleaned, log, excluded = clean(raw)
    cleaned_at = perf_counter()
    scorecard, crosstabs, coverage = analyze(cleaned)
    actions = recommendations(scorecard)
    analyzed_at = perf_counter()

    outputs = {
        "cleaned_responses": cleaned, "cleaning_log": log, "excluded_responses": excluded,
        "benchmark_scorecard": scorecard, "survey_crosstabs": crosstabs,
        "cohort_coverage": coverage, "recommendations": actions,
    }
    for name, frame in outputs.items():
        frame.to_csv(processed / f"{name}.csv", index=False, float_format="%.9g")

    timings = {"clean": cleaned_at - start, "analyze": analyzed_at - cleaned_at}
    return outputs, timings


def main():
    parser = argparse.ArgumentParser(description="Run the PharmaLens synthetic benchmark.")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--raw", type=Path, help="Use an existing synthetic raw CSV.")
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    outputs, timings = run(args.data_dir, args.raw, args.seed)
    print(f"{len(outputs['cleaned_responses'])} companies, {len(outputs['excluded_responses'])} rows excluded")
    print(f"Clean {timings['clean']:.3f}s | Analyze {timings['analyze']:.3f}s")


if __name__ == "__main__":
    main()
