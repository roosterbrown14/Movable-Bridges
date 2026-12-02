"""Verification of the 3-D frame solver against closed-form solutions."""
import math

import numpy as np
import pytest

from bridgelib.frame3d import Model


def test_simply_supported_beam_midspan_deflection():
    L, E, I, P = 300.0, 1e4, 100.0, 10.0
    m = Model()
    n = 9
    for i in range(n):
        m.node(f"n{i}", (i * L / (n - 1), 0, 0))
    for i in range(n - 1):
        m.beam(f"b{i}", f"n{i}", f"n{i + 1}", E, 50, I, 200, 300)
    m.fix("n0", (0, 1, 2, 3))
    m.fix(f"n{n - 1}", (1, 2))
    F = np.zeros((n, 6))
    F[n // 2, 2] = -P
    r = m.solve(F)
    assert r["u"][n // 2, 2] == pytest.approx(-P * L ** 3 / (48 * E * I), rel=1e-5)


def test_cantilever_tip_deflection_and_rotation():
    L, E, I, P = 120.0, 2e4, 40.0, 5.0
    m = Model()
    m.node("a", (0, 0, 0)); m.node("b", (L / 2, 0, 0)); m.node("c", (L, 0, 0))
    m.beam("ab", "a", "b", E, 10, I, I, 2 * I)
    m.beam("bc", "b", "c", E, 10, I, I, 2 * I)
    m.fix("a")
    F = np.zeros((3, 6))
    F[2, 2] = -P
    r = m.solve(F)
    assert r["u"][2, 2] == pytest.approx(-P * L ** 3 / (3 * E * I), rel=1e-5)
    assert abs(r["u"][2, 4]) == pytest.approx(P * L ** 2 / (2 * E * I), rel=1e-5)


def test_two_bar_truss_forces():
    m = Model()
    a, b, c = m.node("a", (0, 0, 0)), m.node("b", (100, 0, 0)), m.node("c", (50, 0, -50))
    m.fix(a); m.fix(b); m.fix(c, (1,))
    m.truss("ac", a, c, 1e4)
    m.truss("bc", b, c, 1e4)
    F = np.zeros((3, 6)); F[2, 2] = -10.0
    r = m.solve(F)
    assert r["N"] == pytest.approx([10 / math.sqrt(2)] * 2, rel=1e-9)


def test_tension_only_members_go_slack():
    m = Model()
    a, b, c = m.node("a", (0, 0, 0)), m.node("b", (100, 0, 0)), m.node("c", (50, 0, -50))
    m.fix(a); m.fix(b); m.fix(c, (1,))
    m.truss("ac", a, c, 1e4, mode="tension")
    m.truss("bc", b, c, 1e4, mode="tension")
    m.truss("spring", m.node("g", (50, 0, -60)), c, 1.0)
    m.fix("g")
    F = np.zeros((4, 6)); F[2, 2] = +10.0       # push up: strings must go slack
    r = m.solve(F)
    assert not r["active"][0] and not r["active"][1]


def test_compression_only_support_lifts_off():
    """Beam on two compression-only seats with an end moment that lifts one end."""
    m = Model()
    for i, x in enumerate((0, 100, 200)):
        m.node(f"n{i}", (x, 0, 0))
    m.beam("b0", "n0", "n1", 1e4, 20, 100, 100, 100)
    m.beam("b1", "n1", "n2", 1e4, 20, 100, 100, 100)
    m.support("s0", "n0", (0, 0, 1), mode="compression")
    m.support("s1", "n1", (0, 0, 1), mode="compression")
    m.support("s2", "n2", (0, 0, 1))
    m.fix("n0", (0, 1, 3, 5)); m.fix("n1", (1,)); m.fix("n2", (1,))
    F = np.zeros((len(m.xyz), 6)); F[2, 2] = -10.0     # load on the overhang end
    r = m.solve(F)
    names = [e.name for e in m.elems]
    assert r["N"][names.index("s1")] <= 1e-9
