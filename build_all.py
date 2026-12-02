#!/usr/bin/env python3
"""Rebuild every deliverable for all ten bridges, then the comparison.

    python build_all.py              # everything (about 10-15 min on 4 cores)
    python build_all.py 03 07        # only designs 03 and 07, then the comparison
    python build_all.py --compare    # only re-draw the comparison from data/*/summary.json
"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

SLUGS = ["01-single-leaf-bascule", "02-double-leaf-bascule", "03-vertical-lift", "04-central-pivot-swing",
         "05-retractable-sliding", "06-rolling-bascule", "07-folding-articulated", "08-counterweighted-drawbridge",
         "09-tilting", "10-telescoping"]


def _one(slug):
    import warnings
    warnings.filterwarnings("ignore")
    from bridgelib.build import build
    t = time.time()
    s = build(slug, log=lambda *a: None)
    return slug, s, time.time() - t


def main(argv):
    only = [a for a in argv if not a.startswith("-")]
    todo = [s for s in SLUGS if not only or s[:2] in only]
    if "--compare" not in argv:
        with ProcessPoolExecutor(max_workers=4) as ex:
            for slug, s, dt in ex.map(_one, todo):
                print(f"{slug:32s} P_fail {s['P_fail_N']:6.0f} N  mass {s['mass_bridge_g']:5.0f} g  "
                      f"cost ${s['cost_cad']:.2f}  interference {list(s['interference'].values())}  ({dt:.0f} s)", flush=True)
    from bridgelib.compare import compare
    summaries = [json.loads((ROOT / s / "data" / "summary.json").read_text()) for s in SLUGS
                 if (ROOT / s / "data" / "summary.json").exists()]
    compare(summaries, ROOT)
    print("comparison written")


if __name__ == "__main__":
    main(sys.argv[1:])
