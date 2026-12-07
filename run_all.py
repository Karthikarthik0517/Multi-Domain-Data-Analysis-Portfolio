"""Regenerate everything: datasets (optional), charts, PDF reports and the presentation.

    python run_all.py              # reports + charts + presentation
    python run_all.py --data       # also regenerate the simulated datasets
    python run_all.py --notebooks  # also rebuild and execute the notebooks
"""
import argparse
import importlib
import subprocess
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

MODULES = ["p1_sales", "p2_students", "p3_weather", "p4_housing", "p5_covid"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", action="store_true", help="regenerate simulated datasets")
    ap.add_argument("--notebooks", action="store_true", help="rebuild and execute notebooks")
    args = ap.parse_args()

    if args.data:
        subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_datasets.py")], check=True)
    results = {}
    for name in MODULES:
        mod = importlib.import_module(f"src.{name}")
        results[name] = mod.run()
        df, r, q, ins = results[name]
        print(f"[ok] {name}: {len(df):,} rows, {int((q['status'] == 'FAIL').sum())} failed check(s)")
    if args.notebooks:
        subprocess.run([sys.executable, str(ROOT / "scripts" / "build_notebooks.py")], check=True)
    sys.path.insert(0, str(ROOT / "scripts"))
    from build_presentation import build
    print("deck:", build(results))
    print("Done. Reports in reports/, charts in visualizations/, deck in presentation/.")


if __name__ == "__main__":
    main()
