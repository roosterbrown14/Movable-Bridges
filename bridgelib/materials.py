"""Material properties, standard stock dimensions and prices.

Every number here is an *assumed design value*, not a measurement.  Sources are
typical published ranges for the material class; the value actually used is
deliberately conservative because craft-grade sticks, skewers and hand-applied
hot glue vary a lot.  See docs/engineering-report.md section 2 for discussion.

Units: mm, N, MPa (= N/mm^2), g, g/cm^3, CAD dollars.
"""
from dataclasses import dataclass

G = 9.81e-3  # N per gram

# --------------------------------------------------------------------------
# Standard stock
# --------------------------------------------------------------------------
STICK_L = 114.0        # craft (popsicle) stick length, mm
STICK_W = 10.0         # width, mm
STICK_T = 2.0          # thickness, mm
STICK_ROUND = 5.0      # rounded end radius; square-cut pieces lose this per end
STICK_USABLE = STICK_L - 2 * STICK_ROUND   # 104 mm usable for square-ended pieces
KERF = 1.0             # craft-knife / snips cut loss, mm

SKEWER_D = 3.0         # bamboo skewer diameter, mm
SKEWER_L = 300.0       # skewer length (12 in), mm
SKEWER_USABLE = SKEWER_L - 2 * 8.0  # pointed tip + uneven butt trimmed

STRING_D = 1.2         # braided nylon mason line (#18), mm
GLUE_STICK_D = 7.0     # mini hot-glue stick diameter
GLUE_STICK_L = 100.0   # mini hot-glue stick length


@dataclass(frozen=True)
class Material:
    name: str
    kind: str            # wood | skewer | string | pla | glue | steel | fixture
    density: float       # g/cm^3
    E: float = 0.0       # MPa, axial modulus
    ft: float = 0.0      # MPa, tensile strength (design characteristic)
    fc: float = 0.0      # MPa, compressive (crushing) strength
    fb: float = 0.0      # MPa, bending strength (modulus of rupture)
    fv: float = 0.0      # MPa, shear strength
    note: str = ""


# Craft sticks are usually birch.  Clear birch: E ~ 11-14 GPa, MOR ~ 100 MPa,
# tension parallel ~ 100+ MPa.  Craft sticks have grain run-out, knots and are
# rotary-cut veneer, so strengths are cut to ~40 % of clear-wood values.
WOOD = Material("Birch craft stick", "wood", 0.65, E=10_000, ft=40, fc=30,
                fb=55, fv=6,
                note="Birch craft stick; strengths ~40% of clear birch for grain run-out and defects")

# Bamboo skewer: published tensile tests of bamboo strands 150-300 MPa.
# Skewers are machined from culm wall; we use 120 MPa tension.
BAMBOO = Material("Bamboo skewer", "skewer", 0.75, E=15_000, ft=120, fc=50,
                  fb=120, fv=15,
                  note="Bamboo skewer 3 mm; fv is cross-grain shear used for pin checks")

# Braided nylon mason line #18: catalogue break ~ 25-40 kg.  Knots retain ~60 %.
STRING = Material("Braided nylon mason line #18", "string", 1.14, E=2_000,
                  note="Break load used: 200 N straight, 120 N knotted")
STRING_BREAK_N = 200.0
STRING_KNOT_EFF = 0.60
STRING_CAP_N = STRING_BREAK_N * STRING_KNOT_EFF   # 120 N per knotted strand

# FDM PLA.  Datasheet bulk ~ 50-60 MPa; printed along layers ~ 40, across ~ 20.
PLA = Material("PLA (FDM)", "pla", 1.24, E=3_000, ft=35, fc=50, fb=45, fv=20,
               note="Use 35 MPa in-layer, 18 MPa across layers; HDT ~55 C")
PLA_ACROSS_LAYERS = 18.0
PLA_BEARING = 30.0     # MPa, bearing stress on a printed bore around a skewer
WOOD_FC_PERP = 4.0   # MPa, craft-stick crushing perpendicular to grain (bearing at seats)

# EVA hot-melt (low-temperature craft glue).  Lap-shear on wood 1.5-3 MPa when
# fully wetted; hand-applied beads give maybe 50 % effective coverage.
GLUE = Material("EVA hot glue (mini stick)", "glue", 0.95, E=60, fv=1.0,
                note="Effective lap shear 1.0 MPa (2 MPa x 50% coverage); peel ~0.3 MPa")
GLUE_PEEL = 0.3
GLUE_FILM = 0.30       # mm average film thickness
GLUE_G = 20.0          # MPa shear modulus used for joint compliance

STEEL = Material("Steel (ballast nuts)", "steel", 7.85)
FIXTURE = Material("Test-rig abutment (not part of bridge)", "fixture", 0.0)

MATERIALS = {m.kind: m for m in [WOOD, BAMBOO, STRING, PLA, GLUE, STEEL, FIXTURE]}

# --------------------------------------------------------------------------
# Section helpers
# --------------------------------------------------------------------------
STICK_A = STICK_W * STICK_T                    # 20 mm^2
STICK_I_WEAK = STICK_W * STICK_T ** 3 / 12     # 6.67 mm^4 (bending through thickness)
STICK_I_STRONG = STICK_T * STICK_W ** 3 / 12   # 166.7 mm^4 (on edge)
SKEWER_A = 3.141592653589793 * SKEWER_D ** 2 / 4
SKEWER_I = 3.141592653589793 * SKEWER_D ** 4 / 64

# --------------------------------------------------------------------------
# Prices, CAD, Canadian retail (late 2026, estimates, not quotes)
# --------------------------------------------------------------------------
PRICES = {
    # key: (unit, unit price CAD, pack description, supplier)
    "stick":   ("each", 2.50 / 150, "Craft sticks 114x10x2 mm, 150-pack ~$2.50", "Dollarama / Michaels"),
    "skewer":  ("each", 1.50 / 100, "Bamboo skewers 3x300 mm, 100-pack ~$1.50", "Dollarama / grocery"),
    "string":  ("m",    7.97 / 76,  "#18 braided nylon mason line, 76 m ~$7.97", "Home Depot / Canadian Tire"),
    "glue":    ("stick", 4.00 / 30, "Mini hot-glue sticks 7x100 mm, 30-pack ~$4.00", "Dollarama / Michaels"),
    "pla":     ("g",    25.0 / 1000, "PLA filament 1.75 mm, 1 kg ~$25", "Amazon.ca / Creality / Elegoo"),
    "nut_m10": ("each", 0.25,       "M10 hex nut, zinc (ballast)", "Home Depot / Fastenal"),
    "grease":  ("each", 0.0,        "Petroleum jelly, smear (shop stock)", "Pharmacy"),
}
NUT_M10_G = 10.6   # g per M10 DIN 934 nut


def glue_sticks_for(grams: float) -> float:
    """Number of mini glue sticks (fractional) for a glue mass in grams."""
    import math
    stick_g = math.pi * (GLUE_STICK_D / 2) ** 2 * GLUE_STICK_L * GLUE.density / 1000
    return grams / stick_g


# Print settings used for every PLA part unless a part overrides them
PRINT_DEFAULT = dict(layer_mm=0.20, walls=3, infill_pct=25, nozzle_mm=0.4,
                     top_bottom_layers=4, material="PLA")
WALL_MM = 3 * 0.42     # 3 perimeters with a 0.4 nozzle

# Fits and tolerances for FDM parts (diametral clearance, mm)
FIT = {
    "skewer_running": 0.40,   # bore = 3.4 mm for a 3.0 mm skewer that must rotate
    "skewer_press":   0.10,   # bore = 3.1 mm press/glue fit
    "slide":          0.50,   # sliding PLA-on-PLA or PLA-on-wood
    "stick_slot":     0.30,   # slot for a 2 mm stick = 2.3 mm
}
