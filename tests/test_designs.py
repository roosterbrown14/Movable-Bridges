"""Checks on every design: it builds, the analysis gives sensible numbers, the
open bridge clears the boat envelope, printed parts fit the printer, meshes
are watertight and the generated deliverables exist.

The slow geometry checks (interference) are read from data/validation.json,
which build_all.py writes; run `python build_all.py` first.
"""
import csv
import json
from pathlib import Path

import numpy as np
import pytest

from bridgelib.validate import load_design, mesh_report, BUILD_MAX

ROOT = Path(__file__).resolve().parents[1]
SLUGS = sorted(p.name for p in ROOT.iterdir() if p.is_dir() and p.name[:2].isdigit())


def test_ten_designs():
    assert len(SLUGS) == 10


@pytest.fixture(scope="module", params=SLUGS)
def design(request):
    return request.param, load_design(request.param)


def test_builds_and_has_mechanism(design):
    slug, d = design
    assert len(d.parts) > 50
    assert d.moving_groups(), "every bridge must have at least one moving group"


def test_opening_clears_boat_envelope(design):
    slug, d = design
    assert d.nav_clear(0.0) < 0, "closed bridge should block the envelope (otherwise it would not need to open)"
    assert d.nav_clear(1.0) > 0, "open bridge must clear the 120 x 180 mm boat envelope"


def test_meshes_and_printer_volume(design):
    slug, d = design
    for m in mesh_report(d):
        assert m["watertight"], m
        if m["kind"] == "pla":
            assert max(m["extents"]) <= BUILD_MAX, m


def test_wood_pieces_fit_stock(design):
    from bridgelib import materials as M
    slug, d = design
    for p in d.parts:
        if p.kind == "wood" and not (p.category == "deck" and abs(p.cut_len - 57) < 1):
            assert p.cut_len <= M.STICK_USABLE + 1e-6, (p.name, p.cut_len)
        if p.kind == "skewer":
            assert p.cut_len <= M.SKEWER_USABLE + 1e-6, (p.name, p.cut_len)


def test_analysis_results(design):
    slug, d = design
    r = d.analyse(n_steps=12)
    assert 50 < r["P_fail"] < 2000
    assert r["P_work"] == pytest.approx(r["P_fail"] / 2.5)
    assert 0 <= r["d_work"] < 30
    assert r["modes"][0]["P_fail"] == pytest.approx(r["P_fail"])


@pytest.mark.parametrize("slug", SLUGS)
def test_generated_outputs(slug):
    base = ROOT / slug
    s = json.loads((base / "data" / "summary.json").read_text())
    v = json.loads((base / "data" / "validation.json").read_text())
    assert all(len(x) == 0 for x in v["interference"].values()), v["interference"]
    assert v["all_watertight"] and v["all_pla_fit_245"]
    for f in ["README.md", "bom/bom.csv", "bom/bom.md", "bom/cutting_list.csv", "charts/load_deflection.png",
              "charts/failure_loads.png", "charts/opening_torque.png", "animations/opening.gif",
              "cad/assemblies/assembled_closed.stl", "cad/assemblies/assembled_open.stl", "cad/exploded/exploded.stl",
              "cad/step/assembly_closed.step", "drawings/general_arrangement.png", "drawings/girder_template_1to1.pdf",
              "renders/iso_closed.png", "renders/exploded.png", "renders/section_midspan.png", "cad/viewer.html"]:
        assert (base / f).exists(), f
    assert s["P_fail_N"] > 0 and s["cost_cad"] > 0


@pytest.mark.parametrize("slug", SLUGS)
def test_bom_columns(slug):
    with open(ROOT / slug / "bom" / "bom.csv") as f:
        header = next(csv.reader(f))
    for col in ["Part ID", "Component", "Description", "Dimensions (mm)", "Material", "Qty", "Unit cost (CAD)",
                "Total cost (CAD)", "Supplier", "Product link", "Manufacturing / purchasing notes"]:
        assert col in header
