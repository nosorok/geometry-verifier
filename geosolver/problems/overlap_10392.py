"""
Skanavi 10.392 - overlap of an inscribed equilateral triangle and square.

An equilateral triangle and a square are inscribed in a circle of radius R and
share a vertex. Find the area common to both.

Solver's answer:  S = R^2 (8*sqrt(3) - 9) / 4

Verification mode: symbolic exact. We build the exact figure with R kept as a
symbol (sqrt(3) exact, never a decimal), compute the exact overlap polygon by
convex clipping, and prove each claim with exact algebra. The overlap area is
also independently reproduced; nothing uses the proposed answer to check itself.
"""

import sympy as sp

from geosolver.core import Problem, Step

R = sp.symbols("R", positive=True)
s3 = sp.sqrt(3)

answer = R**2 * (8*s3 - 9) / 4
known_answer = R**2 * (8*s3 - 9) / 4

# --- exact coordinates on the circle, shared vertex A at the top ------------
A = (sp.Integer(0), R)                      # 90 deg
B = (-R*s3/2, -R/2)                         # 210 deg  (triangle)
C = (R*s3/2, -R/2)                          # 330 deg  (triangle)
D = (R, sp.Integer(0))                      # 0 deg    (square)
E = (sp.Integer(0), -R)                     # 270 deg  (square)
F = (-R, sp.Integer(0))                     # 180 deg  (square)

TRI = [A, B, C]
SQ = [A, F, E, D]                           # square (diamond) vertices


def _cross(o, a, b):
    return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])


def _line_intersect(p1, p2, p3, p4):
    """Exact intersection of infinite lines p1p2 and p3p4."""
    x1, y1 = p1; x2, y2 = p2; x3, y3 = p3; x4, y4 = p4
    den = (x1-x2)*(y3-y4) - (y1-y2)*(x3-x4)
    px = ((x1*y2 - y1*x2)*(x3-x4) - (x1-x2)*(x3*y4 - y3*x4)) / den
    py = ((x1*y2 - y1*x2)*(y3-y4) - (y1-y2)*(x3*y4 - y3*x4)) / den
    return (sp.simplify(px), sp.simplify(py))


def _clip(subject, clip_poly):
    """Sutherland-Hodgman: clip convex `subject` by convex `clip_poly`.
    Inside = same side as the clip polygon's centroid (origin is inside here)."""
    cx = sum(p[0] for p in clip_poly) / len(clip_poly)
    cy = sum(p[1] for p in clip_poly) / len(clip_poly)
    centroid = (sp.simplify(cx), sp.simplify(cy))
    output = list(subject)
    n = len(clip_poly)
    for i in range(n):
        a = clip_poly[i]
        b = clip_poly[(i+1) % n]
        inside_sign = sp.sign(_cross(a, b, centroid))
        inp = output
        output = []
        if not inp:
            break
        for j in range(len(inp)):
            cur = inp[j]
            prv = inp[j-1]
            cur_in = sp.simplify(sp.sign(_cross(a, b, cur)) * inside_sign) >= 0
            prv_in = sp.simplify(sp.sign(_cross(a, b, prv)) * inside_sign) >= 0
            if cur_in:
                if not prv_in:
                    output.append(_line_intersect(prv, cur, a, b))
                output.append(cur)
            elif prv_in:
                output.append(_line_intersect(prv, cur, a, b))
    return output


def _area(poly):
    """Exact shoelace area."""
    acc = sp.Integer(0)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i+1) % n]
        acc += x1*y2 - x2*y1
    return sp.simplify(sp.Abs(acc) / 2)


def construct():
    overlap = _clip(TRI, SQ)
    overlap = [(sp.simplify(x), sp.simplify(y)) for (x, y) in overlap]
    overlap_area = _area(overlap)
    # crossing point P: triangle side A-C meets square side D-E
    P = _line_intersect(A, C, D, E)
    return dict(A=A, B=B, C=C, D=D, E=E, F=F,
                overlap=overlap, overlap_area=overlap_area, P=P)


def _on_circle(pt):
    return (pt[0]**2 + pt[1]**2, R**2)


def _dist2(p, q):
    return (p[0]-q[0])**2 + (p[1]-q[1])**2


def _line_val(pt, a, b):
    """Zero iff pt is on line a-b."""
    return _cross(a, b, pt)


plan = [
    Step(
        text="Set up the picture: triangle A,B,C and square A,D,E,F inscribed in "
             "the circle of radius R, sharing vertex A. All six points lie on the "
             "circle; the triangle is equilateral and the square's sides are equal.",
        claim="all six vertices lie on the circle; triangle equilateral; square regular",
        check=lambda c: [
            _on_circle(c["A"]), _on_circle(c["B"]), _on_circle(c["C"]),
            _on_circle(c["D"]), _on_circle(c["E"]), _on_circle(c["F"]),
            (_dist2(c["A"], c["B"]), _dist2(c["B"], c["C"])),
            (_dist2(c["B"], c["C"]), _dist2(c["C"], c["A"])),
            (_dist2(c["A"], c["D"]), _dist2(c["D"], c["E"])),
        ],
    ),
    Step(
        text="Use the symmetry: the whole figure is mirror-symmetric about the "
             "vertical through A, so the common region is a pentagon with apex A.",
        claim="C mirrors B and D mirrors F across the y-axis",
        check=lambda c: [(c["C"][0], -c["B"][0]), (c["C"][1], c["B"][1]),
                         (c["D"][0], -c["F"][0]), (c["D"][1], c["F"][1])],
    ),
    Step(
        text="Find where the triangle leaves the square: going down from A, side "
             "A-C meets the square's edge D-E at a point P. That crossing lies on "
             "both lines.",
        claim="P = AC ∩ DE lies on line AC and on line DE",
        check=lambda c: [(_line_val(c["P"], c["A"], c["C"]), 0),
                         (_line_val(c["P"], c["D"], c["E"]), 0)],
    ),
    Step(
        text="Close it along the base: the triangle's base BC is the horizontal "
             "line y = -R/2.",
        claim="B and C both lie on y = -R/2",
        check=lambda c: [(c["B"][1], -R/2), (c["C"][1], -R/2)],
    ),
    Step(
        text="Add up the area: the exact shoelace area of the overlap pentagon "
             "equals R^2 (8*sqrt(3) - 9)/4.",
        claim="overlap area = R^2 (8 sqrt(3) - 9)/4",
        check=lambda c: (c["overlap_area"], answer),
    ),
]


def true_answer(c):
    return c["overlap_area"]


problem = Problem(
    pid="overlap_10392",
    source="Skanavi 10.392",
    statement_ru="В круг радиуса R вписаны равносторонний треугольник и квадрат, "
                 "имеющие общую вершину. Вычислить площадь общей части "
                 "треугольника и квадрата.",
    statement_en="An equilateral triangle and a square are inscribed in a circle "
                 "of radius R and share a vertex. Find the area common to both.",
    symbols=[R],
    answer=answer,
    plan=plan,
    mode="symbolic",
    construct=construct,
    true_answer=true_answer,
    known_answer=known_answer,
)
