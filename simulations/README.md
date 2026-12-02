# Simulations

| Path | Content |
|---|---|
| [`../bridgelib/frame3d.py`](../bridgelib/frame3d.py) | 3-D frame / truss solver (direct stiffness, tension-only and compression-only members), verified in `tests/test_frame3d.py` |
| [`../bridgelib/bridge.py`](../bridgelib/bridge.py) | Load stepping, capacity checks, failure-mode ranking, deflection band, opening torque (energy method), boat-envelope clearance |
| [`scripts/sensitivity.py`](scripts/sensitivity.py) | Sensitivity of the failure loads to glue, pin and stick strength |
| [`assumptions/README.md`](assumptions/README.md) | Every modelling assumption in one place |
| [`results/`](results/) | Sensitivity results (JSON / CSV). Per-design results are in each design's `data/` folder |

Re-run everything with:

```bash
python build_all.py                          # all designs (about 10 min on 4 cores) + comparison
python simulations/scripts/sensitivity.py    # sensitivity chart -> charts/sensitivity.png
```

The results are **analytical / numerical estimates**. No finite-element analysis of continua and no CFD were
performed, and nothing has been physically tested.
