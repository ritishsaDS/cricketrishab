#!/usr/bin/env python3
"""Color seminar deck for the canagliflozin nanosuspension synopsis."""

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

SW, SH = 13.333, 7.5
TOTAL = 25
FONT = "Calibri"

NAVY = "0B1D36"
NAVY2 = "143154"
INK = "1B2433"
MUTED = "4E5B6B"
TEAL = "0E7C78"
TEAL_D = "0A5C59"
ORCHID = "6D45C4"
CORAL = "E15A42"
GOLD = "E6A317"
GOLD_D = "8A5E08"
WHITE = "FFFFFF"
CREAM = "FBF6EF"
MINT = "E5F5F3"
LILAC = "F3EEFF"
BLUSH = "FDECEA"
HONEY = "FFF6E4"
LINE = "E7DCCE"
SOFT = "F4EFE7"

OUT = "/agent/repos/cricketrishab/presentations/Canagliflozin_Nanosuspension_IR_Pellets_Synopsis.pptx"


def C(h):
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _solid(shape, color, alpha=None):
    shape.fill.solid()
    shape.fill.fore_color.rgb = C(color)
    if alpha is None:
        return
    solid = shape._element.spPr.find(qn("a:solidFill"))
    srgb = solid.find(qn("a:srgbClr"))
    node = etree.SubElement(srgb, qn("a:alpha"))
    node.set("val", str(int(alpha * 1000)))


def _noline(shape):
    shape.line.fill.background()


def _border(shape, color, pt=1.0):
    shape.line.color.rgb = C(color)
    shape.line.width = Pt(pt)


def _shadow(shape):
    spPr = shape._element.spPr
    old = spPr.find(qn("a:effectLst"))
    if old is not None:
        spPr.remove(old)
    effect = etree.SubElement(spPr, qn("a:effectLst"))
    outer = etree.SubElement(effect, qn("a:outerShdw"))
    outer.set("blurRad", "70000")
    outer.set("dist", "28000")
    outer.set("dir", "2700000")
    outer.set("algn", "tl")
    outer.set("rotWithShape", "0")
    clr = etree.SubElement(outer, qn("a:srgbClr"))
    clr.set("val", "1A2744")
    al = etree.SubElement(clr, qn("a:alpha"))
    al.set("val", "16000")


def _run(run, text, size, bold, color, italic=False, spacing=None):
    run.text = text
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = C(color)
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", FONT)
    if spacing is not None:
        rPr.set("spc", str(int(spacing * 100)))


def R(slide, x, y, w, h, color, alpha=None, border=None, shadow=False, radius=None):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius is not None else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius is not None:
        sh.adjustments[0] = radius
    _solid(sh, color, alpha)
    if border:
        _border(sh, border, 1.0)
    else:
        _noline(sh)
    if shadow:
        _shadow(sh)
    return sh


def O(slide, x, y, w, h, color, alpha=None, border=None, bw=1.5):
    sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(w), Inches(h))
    if color is None:
        sh.fill.background()
    else:
        _solid(sh, color, alpha)
    if border:
        _border(sh, border, bw)
    else:
        _noline(sh)
    return sh


def T(slide, x, y, w, h, lines, anchor="top", align="left"):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.anchor = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}[anchor]
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.0)
    tf.margin_bottom = Inches(0.0)
    align_map = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align_map[ln.get("a", align)]
        p.space_before = Pt(ln.get("before", 0))
        p.space_after = Pt(ln.get("after", 0))
        if "ls" in ln:
            p.line_spacing = ln["ls"]
        parts = ln["t"]
        if isinstance(parts, str):
            parts = [(parts, ln.get("s", 14), ln.get("b", False), ln.get("c", INK), ln.get("i", False), ln.get("sp"))]
        for part in parts:
            text, size, bold, color = part[0], part[1], part[2], part[3]
            italic = part[4] if len(part) > 4 else False
            spacing = part[5] if len(part) > 5 else None
            _run(p.add_run(), text, size, bold, color, italic, spacing)
    return box


def P(text, size=14, bold=False, color=INK, before=0, after=0, a=None, i=False, ls=None, sp=None):
    d = {"t": text, "s": size, "b": bold, "c": color, "before": before, "after": after, "i": i}
    if a:
        d["a"] = a
    if ls:
        d["ls"] = ls
    if sp is not None:
        d["sp"] = sp
    return d


def rich(parts, before=0, after=0, a=None, ls=None):
    d = {"t": parts, "before": before, "after": after}
    if a:
        d["a"] = a
    if ls:
        d["ls"] = ls
    return d


def pill(slide, x, y, w, h, fill, text, size=11, fg=None, bold=True):
    R(slide, x, y, w, h, fill, radius=0.5)
    if fg is None:
        fg = NAVY if fill in (GOLD, HONEY, "F6C453") else WHITE
    T(slide, x, y, w, h, [P(text, size, bold, fg, a="center", sp=0.6)], anchor="middle", align="center")


def card(slide, x, y, w, h, fill=WHITE, lip=None, radius=0.1):
    R(slide, x, y, w, h, lip or fill, radius=radius, shadow=True)
    if lip:
        # White body sits under a colored lip. Inset keeps the side curves covered.
        R(slide, x + 0.045, y + 0.09, w - 0.09, h - 0.135, fill, radius=0.08)
    return y + (0.20 if lip else 0.12)


def footer(slide, n, dark=False):
    if dark:
        T(
            slide, 0.5, 7.12, 9.6, 0.28,
            [P("Canagliflozin nanosuspension  ·  Immediate-release pellets", 12, False, "D5E2EA")],
            anchor="middle",
        )
        T(
            slide, 10.6, 7.12, 2.2, 0.28,
            [P(f"{n:02d}   /   {TOTAL:02d}", 12, True, GOLD, a="right")],
            anchor="middle", align="right",
        )
        return
    R(slide, 0, 7.16, SW, 0.34, NAVY)
    T(
        slide, 0.42, 7.18, 9.8, 0.30,
        [P("Canagliflozin nanosuspension   ·   Immediate-release pellets   ·   Research synopsis", 12, False, "E4EEF2")],
        anchor="middle",
    )
    T(
        slide, 10.7, 7.18, 2.15, 0.30,
        [P(f"{n:02d}   /   {TOTAL:02d}", 12, True, GOLD, a="right")],
        anchor="middle", align="right",
    )


def chrome(prs, kicker, title, n, kicker_fill=TEAL, dark=False, kicker_w=2.3):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    if dark:
        R(s, 0, 0, SW, SH, NAVY)
        O(s, -1.8, -2.0, 5.2, 5.2, TEAL, alpha=28)
        O(s, 10.2, 4.6, 4.2, 4.2, CORAL, alpha=22)
    else:
        R(s, 0, 0, SW, SH, CREAM)
    cols = [TEAL, ORCHID, CORAL, GOLD]
    for i, c in enumerate(cols):
        R(s, i * SW / 4, 0, SW / 4 + 0.02, 0.08, c)
    pill(s, 0.42, 0.20, kicker_w, 0.32, kicker_fill, kicker, 11)
    title_color = WHITE if dark else NAVY
    T(s, 0.40, 0.56, 12.5, 0.52, [P(title, 28, True, title_color)])
    footer(s, n, dark=dark)
    return s


def bullet(text, color=TEAL, size=13, before=3, width_color=None):
    return rich(
        [("•   ", size, True, color), (text, size, False, INK)],
        before=before,
    )


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def build():
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    prs.core_properties.title = (
        "Formulation, Optimization, and Evaluation of "
        "Canagliflozin Nanosuspension-Loaded Immediate-Release Pellets"
    )
    prs.core_properties.author = "Nishant"
    prs.core_properties.subject = "Research synopsis · DDM College of Pharmacy"
    prs.core_properties.category = "Pharmaceutics"

    title_slide(prs)
    roadmap(prs)
    problem(prs)
    drug(prs)
    dissolution(prs)
    nanosuspension(prs)
    milling(prs)
    stabilizers(prs)
    pellets(prs)
    extrusion(prs)
    strategy(prs)
    gap(prs)
    questions(prs)
    objectives(prs)
    materials(prs)
    instruments(prs)
    plan(prs)
    method(prs)
    optimize(prs)
    evaluate(prs)
    performance(prs)
    literature(prs)
    significance(prs)
    references(prs)
    thanks(prs)

    prs.save(OUT)
    print(f"saved {OUT} slides={len(prs.slides)}")


def title_slide(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    R(s, 0, 0, SW, SH, NAVY)
    O(s, -2.1, -2.3, 6.4, 6.4, TEAL, alpha=55)
    O(s, 9.4, -1.8, 5.6, 5.6, ORCHID, alpha=42)
    O(s, 10.6, 4.7, 4.0, 4.0, CORAL, alpha=58)
    O(s, -1.1, 5.5, 3.4, 3.4, GOLD, alpha=30)
    O(s, 8.15, 1.55, 1.15, 1.15, None, border=GOLD, bw=1.25)
    O(s, 7.55, 5.85, 0.42, 0.42, GOLD)
    O(s, 12.55, 0.85, 0.22, 0.22, "F6C453")
    for i, c in enumerate([TEAL, ORCHID, CORAL, GOLD]):
        R(s, i * SW / 4, 0, SW / 4 + 0.02, 0.08, c)

    pill(s, 0.62, 0.38, 2.55, 0.34, GOLD, "RESEARCH SYNOPSIS", 11, NAVY)
    pill(s, 3.28, 0.38, 2.15, 0.34, TEAL, "PROPOSED STUDY", 11)
    T(s, 0.62, 0.88, 7.7, 0.32, [P("DDM COLLEGE OF PHARMACY", 13, True, "F6C453", sp=1.4)])
    T(
        s, 0.58, 1.22, 8.2, 2.35,
        [
            P("Formulation, Optimization,", 30, True, WHITE, after=0),
            P("and Evaluation of Canagliflozin", 30, True, WHITE, before=1),
            P("Nanosuspension-Loaded", 30, True, WHITE, before=1),
            P("Immediate-Release Pellets", 30, True, WHITE, before=1),
        ],
    )
    R(s, 0.66, 3.72, 1.55, 0.065, GOLD)
    T(
        s, 0.62, 3.92, 7.9, 1.15,
        [P(
            "A poorly water-soluble SGLT2 inhibitor, nanosized by media milling and built into immediate-release pellets for a faster, more even in-vitro dissolution.",
            16, False, "E4F1EF",
        )],
    )
    T(s, 0.62, 5.30, 7.6, 0.34, [P("Presented by Nishant", 18, True, WHITE)])
    T(s, 0.62, 5.68, 7.6, 0.55, [P("Pharmaceutics   ·   The experiments in this synopsis are still to be done", 14, False, "F0D7A4")])

    facts = [
        (TEAL, "THE DRUG", "Canagliflozin", "Oral SGLT2 inhibitor for type 2 diabetes. Dissolution, not a new mechanism, is the formulation problem."),
        (CORAL, "THE PROCESS", "Mill, then pelletize", "Top-down media milling, then extrusion–spheronization into immediate-release pellets."),
        (GOLD, "THE TEST", "In-vitro evidence", "Particle quality, dissolution versus the pure drug, solid state, and storage stability."),
    ]
    y = 0.62
    for lip, k, title, body in facts:
        card(s, 9.05, y, 3.85, 1.95, WHITE, lip=lip)
        T(s, 9.28, y + 0.28, 3.45, 0.24, [P(k, 11, True, lip, sp=0.8)])
        T(s, 9.28, y + 0.52, 3.45, 0.36, [P(title, 18, True, NAVY)])
        T(s, 9.28, y + 0.95, 3.45, 0.78, [P(body, 13, False, MUTED)])
        y += 2.12
    notes(
        s,
        "Open with the full title. Stress that this is a proposed study at DDM College of Pharmacy. "
        "The work combines media milling and immediate-release pellets. Do not present literature numbers as your own results.",
    )


def roadmap(prs):
    s = chrome(prs, "ROADMAP", "How this synopsis is organised", 2, TEAL, kicker_w=1.7)
    items = [
        ("01", TEAL, "The problem", "Oral delivery is easy to take. For this drug, dissolving in gut fluid may be the slow step."),
        ("02", ORCHID, "Nanosizing", "A stabilized nanosuspension, made by media milling, raises the surface available for dissolution."),
        ("03", CORAL, "Pellets", "Extrusion–spheronization turns that liquid into immediate-release multiparticulates."),
        ("04", GOLD, "The question", "Six research questions, eight objectives, and a gap that is about control — not a first-ever claim."),
        ("05", TEAL, "The plan", "Preformulation, design of experiments, pellet optimization, and a fixed list of tests."),
        ("06", ORCHID, "The boundary", "Better in-vitro dissolution is the target. Bioavailability and clinical effect are not claimed here."),
    ]
    for i, (num, col, title, body) in enumerate(items):
        c, r = i % 3, i // 3
        x = 0.42 + c * 4.25
        y = 1.32 + r * 2.78
        card(s, x, y, 4.08, 2.60, WHITE, lip=col)
        T(s, x + 0.22, y + 0.28, 1.3, 0.48, [P(num, 26, True, col)])
        T(s, x + 0.22, y + 0.88, 3.64, 0.40, [P(title, 18, True, NAVY)])
        T(s, x + 0.22, y + 1.36, 3.64, 0.95, [P(body, 14, False, MUTED)])
    notes(s, "Give the audience the path: problem, nanosuspension, pellets, questions, methods, and what you will not claim.")


def problem(prs):
    s = chrome(prs, "BACKGROUND", "Dissolution can limit an easy oral dose", 3, CORAL, kicker_w=1.9)
    card(s, 0.42, 1.28, 7.55, 3.55, NAVY, radius=0.1)
    T(s, 0.68, 1.48, 7.05, 0.28, [P("WHY THIS MATTERS", 12, True, GOLD, sp=0.8)])
    T(
        s, 0.68, 1.84, 7.05, 1.55,
        [P("Tablets and capsules are convenient, acceptable, and practical for long-term treatment. For a poorly water-soluble drug, that convenience does not guarantee the drug will dissolve in time.", 16, False, WHITE)],
    )
    caps = [("Delayed availability", TEAL), ("Variable exposure", CORAL), ("Uneven effect", GOLD)]
    for i, (lab, col) in enumerate(caps):
        R(s, 0.68 + i * 2.35, 3.65, 2.20, 0.78, col, radius=0.12)
        T(s, 0.74 + i * 2.35, 3.72, 2.08, 0.64, [P(lab, 13, True, WHITE if col != GOLD else NAVY, a="center")], anchor="middle", align="center")

    card(s, 8.15, 1.28, 4.75, 3.55, WHITE, lip=ORCHID)
    T(s, 8.38, 1.52, 4.35, 0.30, [P("Ways to speed dissolution", 16, True, NAVY)])
    ways = [
        "Particle-size reduction",
        "Solid dispersions",
        "Complexation",
        "Surfactant solubilization",
        "Lipid formulations",
        "Nanosuspensions",
    ]
    T(s, 8.38, 1.95, 4.3, 2.55, [bullet(w, ORCHID, 14, before=4) for w in ways])

    card(s, 0.42, 5.00, 12.48, 1.95, WHITE, lip=TEAL)
    T(s, 0.68, 5.24, 12.0, 0.32, [P("The choice in this synopsis", 16, True, NAVY)])
    T(
        s, 0.68, 5.62, 12.0, 1.05,
        [P("Use a nanosuspension so the molecule is not chemically modified, then place it in immediate-release pellets. The pellets are there for dose uniformity, handling, storage, and a release that is meant to be fast — not delayed.", 15, False, INK)],
    )
    notes(s, "Oral route advantages are real, but low solubility makes dissolution rate-limiting even when permeability is adequate. Name the usual formulation options, then land on nanosuspension plus immediate-release pellets.")


def drug(prs):
    s = chrome(prs, "THE DRUG", "Canagliflozin, from pharmacology to powder", 4, ORCHID, kicker_w=1.55)
    facts = [
        (TEAL, "CLASS", "SGLT2 inhibitor"),
        (ORCHID, "ROUTE", "Oral"),
        (CORAL, "USE", "Type 2 diabetes"),
        (GOLD, "EFFECT", "More glucose in urine"),
    ]
    for i, (col, k, v) in enumerate(facts):
        x = 0.42 + i * 3.22
        card(s, x, 1.28, 3.08, 1.42, WHITE, lip=col)
        T(s, x + 0.18, 1.48, 2.72, 0.24, [P(k, 12, True, col, sp=0.7)])
        T(s, x + 0.18, 1.78, 2.72, 0.62, [P(v, 16, True, NAVY)])

    card(s, 0.42, 2.88, 6.35, 2.55, WHITE, lip=TEAL)
    T(s, 0.66, 3.12, 5.95, 0.32, [P("How it works", 16, True, NAVY)])
    T(
        s, 0.66, 3.52, 5.9, 1.65,
        [P("It inhibits sodium–glucose cotransporter 2 in the proximal renal tubule. Glucose that would have been reabsorbed is excreted in urine. That is distinct from drugs that stimulate insulin secretion or improve insulin sensitivity.", 14, False, INK)],
    )
    card(s, 6.95, 2.88, 5.95, 2.55, WHITE, lip=CORAL)
    T(s, 7.18, 3.12, 5.5, 0.32, [P("What the formulator has to respect", 16, True, NAVY)])
    T(
        s, 7.18, 3.52, 5.5, 1.65,
        [P("Aqueous solubility, solid state, particle size, and interactions with excipients decide whether a conventional dosage form releases the drug fast enough in gut fluid.", 14, False, INK)],
    )
    card(s, 0.42, 5.58, 12.48, 1.38, MINT, radius=0.1)
    T(s, 0.66, 5.74, 12.05, 0.28, [P("A smaller particle is a hypothesis", 15, True, TEAL_D)])
    T(
        s, 0.66, 6.08, 12.05, 0.68,
        [P("Cutting the size increases surface area. It does not, by itself, prove better absorption. This study has to measure whether the nanosuspension and the pellets actually dissolve faster than the pure drug.", 14, False, INK)],
    )
    notes(s, "Keep pharmacology short. Examiners care that you know SGLT2 inhibition is not an insulin effect, and that the project is about dissolution of a poorly soluble solid.")


def dissolution(prs):
    s = chrome(prs, "DISSOLUTION", "Four levers that speed dissolution", 5, TEAL, kicker_w=1.85)
    levers = [
        ("01", "Surface area", "More solid in contact with the fluid. This is the lever nanosizing pulls."),
        ("02", "Wetting", "The liquid has to spread on the particle. Surfactants and polymers help."),
        ("03", "Boundary layer", "A thinner stagnant film around the particle lets dissolved drug escape faster."),
        ("04", "The gradient", "A larger gap between the surface concentration and the bulk pulls drug into solution."),
    ]
    cols = [TEAL, ORCHID, CORAL, GOLD]
    for i, ((num, title, body), col) in enumerate(zip(levers, cols)):
        x = 0.42 + i * 3.22
        card(s, x, 1.26, 3.08, 2.55, WHITE, lip=col)
        T(s, x + 0.18, 1.48, 2.7, 0.36, [P(num, 20, True, col)])
        T(s, x + 0.18, 1.92, 2.72, 0.36, [P(title, 16, True, NAVY)])
        T(s, x + 0.18, 2.36, 2.72, 1.15, [P(body, 13, False, MUTED)])

    card(s, 0.42, 3.98, 12.48, 1.28, NAVY, radius=0.1)
    T(s, 0.66, 4.12, 12.05, 0.36, [P("Noyes–Whitney  /  Nernst–Brunner", 12, True, GOLD, sp=0.6)])
    T(s, 0.66, 4.44, 12.05, 0.40, [P("dM/dt   =   D · A · (Cs − C)  /  h", 22, True, WHITE)])
    T(s, 0.66, 4.88, 12.05, 0.28, [P("A  surface area      h  layer thickness      Cs − C  concentration gap      D  diffusivity", 13, False, "D5E4EA")])

    card(s, 0.42, 5.42, 6.15, 1.55, BLUSH, radius=0.1)
    T(s, 0.62, 5.56, 5.8, 0.28, [P("Coarse crystals", 15, True, CORAL)])
    T(s, 0.62, 5.90, 5.8, 0.85, [P("Too little surface. Dissolution stays slow even if the pellet or tablet falls apart quickly.", 13, False, INK)])
    card(s, 6.75, 5.42, 6.15, 1.55, HONEY, radius=0.1)
    T(s, 6.95, 5.56, 5.8, 0.28, [P("Unstabilized fines", 15, True, GOLD_D)])
    T(s, 6.95, 5.90, 5.8, 0.85, [P("High surface energy makes particles stick. The area you just created disappears again.", 13, False, INK)])
    notes(s, "Walk the four levers, show the equation, then the two failure modes: crystals that are too big, and fines that aggregate. That sets up stabilizers.")


def nanosuspension(prs):
    s = chrome(prs, "NANOSUSPENSION", "The drug stays solid — and becomes tiny", 6, ORCHID, kicker_w=2.35)
    card(s, 0.42, 1.26, 12.48, 1.22, WHITE, lip=ORCHID)
    T(
        s, 0.68, 1.50, 12.0, 0.75,
        [P("A pharmaceutical nanosuspension is a colloidal dispersion of submicron drug particles in a liquid, held by a polymer, a surfactant, or both. Most of the drug is still a solid, which is why the approach suits molecules that will not form a simple aqueous solution.", 15, False, INK)],
    )
    cols = [
        (TEAL, "Why it helps", [
            "Specific surface area goes up.",
            "Dissolution rate can rise if the new surface stays available.",
            "Less dependence on large amounts of solubilizer.",
            "No need to change the drug molecule.",
        ]),
        (CORAL, "Two ways to make it", [
            "Top-down: break existing particles. Media milling is the method here.",
            "Bottom-up: form fine particles by precipitation.",
            "The choice depends on the drug, solvents, and scale-up.",
            "This synopsis stays with top-down milling.",
        ]),
        (GOLD, "What can go wrong", [
            "Aggregation after milling.",
            "Particle growth on standing.",
            "Sedimentation and poor redispersion.",
            "A drifting size distribution.",
        ]),
    ]
    for i, (col, title, items) in enumerate(cols):
        x = 0.42 + i * 4.25
        card(s, x, 2.66, 4.08, 4.25, WHITE, lip=col)
        T(s, x + 0.2, 2.90, 3.68, 0.36, [P(title, 16, True, NAVY)])
        T(s, x + 0.18, 3.36, 3.7, 3.25, [bullet(it, col if col != GOLD else GOLD_D, 13, before=6) for it in items])
    notes(s, "Define the nanosuspension as a solid dispersion, not a solution. Top-down media milling is the selected route. List physical instability so stabilizer screening feels necessary.")


def milling(prs):
    s = chrome(prs, "MEDIA MILLING", "Size reduction without dissolving the drug", 7, CORAL, kicker_w=2.15)
    steps = [
        ("1", "Disperse", "Drug in an aqueous stabilizer solution."),
        ("2", "Charge beads", "Zirconium oxide beads as the milling medium."),
        ("3", "Mill", "Collision and shear fracture the crystals."),
        ("4", "Separate", "Remove the beads from the dispersion."),
        ("5", "Read", "Appearance, size, PDI, and release."),
    ]
    cols = [TEAL, ORCHID, CORAL, GOLD, TEAL]
    for i, ((n, title, body), col) in enumerate(zip(steps, cols)):
        x = 0.42 + i * 2.56
        card(s, x, 1.26, 2.44, 1.95, WHITE, lip=col)
        O(s, x + 0.16, 1.46, 0.36, 0.36, col)
        T(s, x + 0.16, 1.46, 0.36, 0.36, [P(n, 13, True, WHITE if col != GOLD else NAVY, a="center")], anchor="middle", align="center")
        T(s, x + 0.58, 1.48, 1.7, 0.32, [P(title, 14, True, NAVY)])
        T(s, x + 0.16, 1.98, 2.12, 0.95, [P(body, 12, False, MUTED)])

    card(s, 0.42, 3.40, 6.35, 2.35, WHITE, lip=TEAL)
    T(s, 0.64, 3.62, 5.95, 0.30, [P("Knobs that matter", 16, True, NAVY)])
    T(
        s, 0.64, 4.02, 5.95, 1.45,
        [P("Drug concentration, stabilizer type and level, milling time, speed, bead size, bead load, temperature, and the drug-to-media ratio. Their weight depends on the mill and the formula.", 14, False, INK)],
    )
    card(s, 6.95, 3.40, 5.95, 2.35, WHITE, lip=CORAL)
    T(s, 7.16, 3.62, 5.55, 0.30, [P("Too little, or too much", 16, True, NAVY)])
    T(
        s, 7.16, 4.02, 5.55, 1.45,
        [P("A short mill leaves large particles. A very long mill spends energy, heats the batch, and can shed contaminants from the media. Weak stabilization lets particles cluster after the mill stops.", 14, False, INK)],
    )
    card(s, 0.42, 5.90, 12.48, 1.05, MINT, radius=0.1)
    T(
        s, 0.64, 6.05, 12.05, 0.75,
        [P("Keep the batch that wins together on size, polydispersity index, zeta potential, drug content, appearance, and dissolution — not the one with the smallest size alone.", 15, True, TEAL_D)],
        anchor="middle",
    )
    notes(s, "Media milling avoids dissolving the drug in organic solvent. Walk the five steps, then the failure modes of under-milling, over-milling, and poor stabilization. Selection is multi-criteria.")


def stabilizers(prs):
    s = chrome(prs, "STABILIZERS", "Keep the new surface from collapsing", 8, GOLD, kicker_w=1.85)
    mechs = [
        (TEAL, "Steric", "A polymer adsorbs and forms a layer so particles cannot touch. Poloxamers, povidone, and HPMC can work this way."),
        (ORCHID, "Electrostatic", "Surface charge pushes neighbouring particles apart. Zeta potential is a clue, not a guarantee."),
        (CORAL, "Electrosteric", "A polymer layer and charge together. Read zeta potential alongside the stabilizer, not instead of it."),
    ]
    for i, (col, title, body) in enumerate(mechs):
        x = 0.42 + i * 4.25
        card(s, x, 1.26, 4.08, 2.15, WHITE, lip=col)
        T(s, x + 0.2, 1.48, 3.7, 0.34, [P(title, 18, True, NAVY)])
        T(s, x + 0.2, 1.90, 3.7, 1.22, [P(body, 13, False, INK)])

    card(s, 0.42, 3.58, 12.48, 1.70, WHITE, lip=ORCHID)
    T(s, 0.66, 3.80, 12.0, 0.30, [P("Stabilizers to screen", 16, True, NAVY)])
    chips = [
        ("Poloxamer 188", TEAL),
        ("Poloxamer 407", TEAL),
        ("PVP K-25", ORCHID),
        ("PVP K-30", ORCHID),
        ("HPMC K15M", CORAL),
    ]
    for i, (name, col) in enumerate(chips):
        pill(s, 0.66 + i * 2.35, 4.28, 2.18, 0.46, col, name, 13)
    T(s, 0.66, 4.84, 12.0, 0.28, [P("The winner is the one with the best mix of size, distribution, physical stability, and early drug release.", 13, False, MUTED)])

    card(s, 0.42, 5.46, 6.15, 1.50, BLUSH, radius=0.1)
    T(s, 0.62, 5.60, 5.8, 0.28, [P("Too little", 15, True, CORAL)])
    T(s, 0.62, 5.94, 5.8, 0.78, [P("Bare surface. Particles aggregate, and the dissolution gain is lost.", 14, False, INK)])
    card(s, 6.75, 5.46, 6.15, 1.50, HONEY, radius=0.1)
    T(s, 6.95, 5.60, 5.8, 0.28, [P("Too much", 15, True, GOLD_D)])
    T(s, 6.95, 5.94, 5.8, 0.78, [P("The dispersion thickens, milling suffers, and drying or pelletizing gets harder.", 14, False, INK)])
    notes(s, "Stabilizer choice is experimental. Name steric, electrostatic, and electrosteric mechanisms, the five screening candidates, and the risk of both under- and over-stabilizing. Sodium lauryl sulfate is on the materials list as a surfactant, not in this screening set.")


def pellets(prs):
    s = chrome(prs, "PELLETS", "Many small units, meant to release at once", 9, CORAL, kicker_w=1.4)
    card(s, 0.42, 1.26, 12.48, 1.15, WHITE, lip=CORAL)
    T(
        s, 0.66, 1.50, 12.05, 0.7,
        [P("Pellets are small, free-flowing, nearly spherical solids. They can be filled into capsules or built into other oral forms. An immediate-release pellet has no coat and no matrix intended to delay or prolong release.", 15, False, INK)],
    )
    cols = [
        (TEAL, "One tablet", "The whole dose travels as a single unit. If it fails locally, the dose fails with it."),
        (ORCHID, "Many pellets", "The dose is spread among many units, which can distribute more evenly along the gut. Flow and packing are usually good."),
        (GOLD, "Still not enough", "A pellet of coarse drug can disintegrate quickly and still dissolve slowly. Nanosizing has to do that job."),
    ]
    for i, (col, title, body) in enumerate(cols):
        x = 0.42 + i * 4.25
        card(s, x, 2.58, 4.08, 2.45, WHITE, lip=col)
        T(s, x + 0.2, 2.82, 3.68, 0.40, [P(title, 18, True, NAVY)])
        T(s, x + 0.2, 3.32, 3.68, 1.4, [P(body, 14, False, INK)])
    card(s, 0.42, 5.20, 12.48, 1.75, NAVY, radius=0.1)
    T(s, 0.68, 5.40, 12.0, 0.30, [P("How the two ideas meet", 14, True, GOLD, sp=0.6)])
    T(
        s, 0.68, 5.78, 12.0, 0.9,
        [P("The nanosuspension changes the drug surface. The pellet makes that dispersion a solid dose you can handle, pack, and store. Neither step replaces the other.", 16, False, WHITE)],
    )
    notes(s, "Define pellets and immediate release. Contrast a single unit with multiparticulates, then say clearly that pelletizing coarse crystals does not fix slow dissolution.")


def extrusion(prs):
    s = chrome(prs, "PELLETIZING", "Extrusion–spheronization, then a fast breakup", 10, TEAL, kicker_w=1.9)
    steps = [
        ("1", "Blend", "Mix the powders."),
        ("2", "Wet", "Make a plastic wet mass."),
        ("3", "Extrude", "Form cylinders."),
        ("4", "Round", "Spheronize."),
        ("5", "Dry", "To constant weight."),
        ("6", "Sieve", "Keep the size cut."),
    ]
    cols = [TEAL, ORCHID, CORAL, GOLD, TEAL, ORCHID]
    for i, ((n, title, body), col) in enumerate(zip(steps, cols)):
        x = 0.40 + i * 2.15
        card(s, x, 1.26, 2.05, 1.72, WHITE, lip=col)
        T(s, x + 0.12, 1.44, 1.8, 0.26, [P(n + "   " + title, 13, True, NAVY)])
        T(s, x + 0.12, 1.82, 1.8, 0.85, [P(body, 13, False, MUTED)])

    blocks = [
        (TEAL, "Microcrystalline cellulose", "Holds water, stays plastic, and helps the extrudate round into spheres."),
        (ORCHID, "Starch and lactose", "Corn starch and lactose support the pellet matrix and dilution."),
        (CORAL, "Superdisintegrants", "Sodium starch glycolate and Kyron T\u2011314 wick and swell, so the pellet opens fast."),
        (GOLD, "The liquid is the drug", "The nanosuspension itself wets the mass. Too much or too little ruins extrusion."),
    ]
    for i, (col, title, body) in enumerate(blocks):
        x = 0.42 + (i % 4) * 3.22
        y = 3.16
        card(s, x, y, 3.08, 2.15, WHITE, lip=col)
        T(s, x + 0.16, y + 0.22, 2.76, 0.55, [P(title, 14, True, NAVY)])
        T(s, x + 0.16, y + 0.82, 2.76, 1.1, [P(body, 13, False, INK)])

    card(s, 0.42, 5.48, 12.48, 1.48, HONEY, radius=0.1)
    T(s, 0.64, 5.62, 12.05, 0.28, [P("Where the nanosuspension can be lost", 15, True, GOLD_D)])
    T(
        s, 0.64, 5.98, 12.05, 0.75,
        [P("Stabilizers change how the wet mass feels. Drying can pull nanoparticles into clusters. The pellet matrix can also slow the release that nanosizing was meant to speed up. Those risks are measured, not assumed away.", 14, False, INK)],
    )
    notes(s, "Six process steps, then the excipient roles. Emphasize that the nanosuspension is the granulating liquid, and that drying can destroy the nanosize advantage.")


def strategy(prs):
    s = chrome(prs, "STRATEGY", "From powder to a pellet you can test", 11, GOLD, kicker_w=1.6, dark=True)
    steps = [
        ("1", "Know the drug", "Identity, solubility, compatibility"),
        ("2", "Screen", "Five stabilizer candidates"),
        ("3", "Mill and design", "Media milling plus DoE"),
        ("4", "Characterize", "Size, PDI, zeta, content"),
        ("5", "Pelletize", "Extrude and spheronize"),
        ("6", "Tune pellets", "Disintegrant, speed, time"),
        ("7", "Compare release", "Drug vs dispersion vs pellets"),
        ("8", "Store", "Solid state and ICH stability"),
    ]
    cols = [TEAL, ORCHID, CORAL, GOLD, TEAL, ORCHID, CORAL, GOLD]
    for i, ((n, title, body), col) in enumerate(zip(steps, cols)):
        c, r = i % 4, i // 4
        x = 0.42 + c * 3.22
        y = 1.28 + r * 2.15
        R(s, x, y, 3.08, 2.00, WHITE, radius=0.1, shadow=True)
        O(s, x + 0.16, y + 0.18, 0.42, 0.42, col)
        fg = NAVY if col == GOLD else WHITE
        T(s, x + 0.16, y + 0.18, 0.42, 0.42, [P(n, 14, True, fg, a="center")], anchor="middle", align="center")
        T(s, x + 0.68, y + 0.22, 2.2, 0.36, [P(title, 15, True, NAVY)])
        T(s, x + 0.18, y + 0.78, 2.72, 0.95, [P(body, 14, False, MUTED)])
    T(
        s, 0.5, 5.70, 12.3, 1.15,
        [P("Success, inside this synopsis: faster in-vitro dissolution than pure canagliflozin, still visible after pelletizing, with compatibility and storage behaviour recorded. That is not a bioavailability claim.", 15, False, "E7F3F1")],
    )
    notes(s, "Use this as the one-slide map of the whole project. Close by repeating the in-vitro boundary so nobody hears a clinical claim.")


def gap(prs):
    s = chrome(prs, "RESEARCH GAP", "What is still unresolved for this product", 12, CORAL, kicker_w=2.05)
    gaps = [
        ("01", TEAL, "Dissolution is the hurdle", "Canagliflozin is a useful oral antidiabetic, but poor aqueous solubility can slow dissolution in gastrointestinal fluid."),
        ("02", ORCHID, "The dispersion must be earned", "Particle size, PDI, zeta potential, content, and release depend on stabilizer and milling settings. Aggregation undoes the work."),
        ("03", CORAL, "A liquid is not a dose", "Extrusion, spheronization, and drying can cluster nanoparticles, move drug around, or hide it inside a slow matrix."),
        ("04", GOLD, "Storage is part of quality", "The final pellet still needs a compatibility check, a solid-state look, and a stability study. The fresh nanosuspension cannot stand in for that."),
    ]
    for i, (n, col, title, body) in enumerate(gaps):
        c, r = i % 2, i // 2
        x = 0.42 + c * 6.45
        y = 1.26 + r * 1.85
        card(s, x, y, 6.28, 1.72, WHITE, lip=col)
        T(s, x + 0.18, y + 0.22, 0.7, 0.32, [P(n, 14, True, col)])
        T(s, x + 0.85, y + 0.22, 5.2, 0.32, [P(title, 15, True, NAVY)])
        T(s, x + 0.18, y + 0.64, 5.92, 0.85, [P(body, 13, False, INK)])

    card(s, 0.42, 5.08, 12.48, 1.88, NAVY, radius=0.1)
    T(s, 0.66, 5.24, 12.0, 0.26, [P("PROBLEM STATEMENT", 12, True, GOLD, sp=0.8)])
    T(
        s, 0.66, 5.56, 12.0, 1.15,
        [P("Develop a stable canagliflozin nanosuspension by media milling, find the formulation and process factors that control it, and build that dispersion into immediate-release pellets that keep drug content, pellet quality, and the dissolution gain.", 15, False, WHITE)],
    )
    notes(s, "Four gaps, then the problem statement almost verbatim in plain language. Do not say nobody has made canagliflozin nanosuspension pellets before. Patel and Patel, 2022, already did.")


def questions(prs):
    s = chrome(prs, "QUESTIONS", "Six questions the experiments will answer", 13, ORCHID, kicker_w=1.75)
    qs = [
        (TEAL, "Can media milling give a canagliflozin nanosuspension with suitable particle size, polydispersity index, zeta potential, and drug content?"),
        (ORCHID, "Which formulation and process variables actually move those properties, and the in-vitro dissolution curve?"),
        (CORAL, "Can the optimized dispersion be built into immediate-release pellets by extrusion–spheronization without losing the quality that matters?"),
        (GOLD, "How do the nanosuspension and the pellets dissolve, compared with pure canagliflozin?"),
        (TEAL, "Do the excipients or the process show an interaction, or change the solid state, by FTIR, DSC, and XRD where available?"),
        (ORCHID, "Can the optimized pellets keep their critical quality attributes under appropriate storage conditions?"),
    ]
    for i, (col, text) in enumerate(qs):
        y = 1.24 + i * 0.95
        R(s, 0.42, y, 12.48, 0.86, WHITE, radius=0.1, border=LINE, shadow=True)
        O(s, 0.58, y + 0.20, 0.46, 0.46, col)
        fg = NAVY if col == GOLD else WHITE
        T(s, 0.58, y + 0.20, 0.46, 0.46, [P(str(i + 1), 16, True, fg, a="center")], anchor="middle", align="center")
        T(s, 1.22, y + 0.12, 11.45, 0.64, [P(text, 15, False, INK)], anchor="middle")
    notes(s, "These six questions match section 3.2.1 of the synopsis. Read them as the contract for the results chapters.")


def objectives(prs):
    s = chrome(prs, "OBJECTIVES", "Eight objectives, in the order of the work", 14, TEAL, kicker_w=1.8)
    objs = [
        ("1", TEAL, "Preformulation", "Identify canagliflozin, record physicochemical properties, and test drug–excipient compatibility."),
        ("2", ORCHID, "Build the nanosuspension", "Prepare it by media milling. Screen stabilizers and the variables that set particle size."),
        ("3", CORAL, "Optimize the dispersion", "Use an experimental design. Judge size, PDI, zeta potential, content, and dissolution together."),
        ("4", GOLD, "Make the pellets", "Load the optimized nanosuspension by extrusion–spheronization, with a superdisintegrant."),
        ("5", TEAL, "Characterize the pellets", "Size, shape, surface morphology, drug content, percentage yield, and related physical tests."),
        ("6", ORCHID, "Compare release", "Dissolution of the nanosuspension and the pellets, set beside the pure drug."),
        ("7", CORAL, "Check the solid state", "FTIR and DSC, plus XRD where available, for interactions and changes in physical form."),
        ("8", GOLD, "Study stability", "Store the optimized pellets under conditions aligned with applicable ICH guidance, and retest."),
    ]
    for i, (n, col, title, body) in enumerate(objs):
        c, r = i % 2, i // 2
        x = 0.42 + c * 6.45
        y = 1.24 + r * 1.45
        R(s, x, y, 6.28, 1.34, WHITE, radius=0.1, border=LINE, shadow=True)
        O(s, x + 0.14, y + 0.42, 0.50, 0.50, col)
        fg = NAVY if col == GOLD else WHITE
        T(s, x + 0.14, y + 0.42, 0.50, 0.50, [P(n, 16, True, fg, a="center")], anchor="middle", align="center")
        T(s, x + 0.78, y + 0.14, 5.3, 0.32, [P(title, 15, True, NAVY)])
        T(s, x + 0.78, y + 0.50, 5.3, 0.70, [P(body, 13, False, MUTED)])
    notes(s, "Objectives follow the synopsis order: preformulation, formulation, optimization, pellets, pellet tests, dissolution comparison, solid state, stability.")


def materials(prs):
    s = chrome(prs, "MATERIALS", "What goes into the formulation", 15, TEAL, kicker_w=1.7)
    card(s, 0.42, 1.24, 4.15, 5.70, NAVY, radius=0.1)
    T(s, 0.66, 1.48, 3.7, 0.24, [P("MODEL DRUG", 12, True, GOLD, sp=0.8)])
    T(s, 0.66, 1.85, 3.7, 0.85, [P("Canagliflozin", 26, True, WHITE)])
    T(s, 0.66, 2.75, 3.7, 1.3, [P("Used for both the nanosuspension and the immediate-release pellets.", 15, False, "D7E8E6")])
    T(s, 0.66, 4.20, 3.7, 1.1, [P("All materials analytical or pharmaceutical grade, from established suppliers, and used as the method requires.", 14, False, "F0D7A4")])
    T(s, 0.66, 5.70, 3.7, 0.85, [P("Location of the work: DDM College of Pharmacy.", 14, True, WHITE)])

    card(s, 4.75, 1.24, 8.15, 2.55, WHITE, lip=TEAL)
    T(s, 5.0, 1.46, 7.7, 0.30, [P("Stabilizers in the screen", 16, True, NAVY)])
    names = ["Poloxamer 188", "Poloxamer 407", "PVP K-25", "PVP K-30", "HPMC K15M"]
    fills = [TEAL, TEAL, ORCHID, ORCHID, CORAL]
    for i, (name, col) in enumerate(zip(names, fills)):
        pill(s, 5.0 + (i % 3) * 2.45, 1.95 + (i // 3) * 0.62, 2.30, 0.46, col, name, 13)
    T(s, 5.0, 3.25, 7.6, 0.30, [P("Chosen on size, PDI, physical stability, and early release — not by habit.", 13, False, MUTED)])

    card(s, 4.75, 3.96, 8.15, 2.98, WHITE, lip=CORAL)
    T(s, 5.0, 4.18, 7.7, 0.30, [P("Pellet excipients, media, and liquids", 16, True, NAVY)])
    T(
        s, 5.0, 4.58, 7.6, 2.1,
        [
            bullet("Microcrystalline cellulose, corn starch, lactose.", CORAL, 14, 2),
            bullet("Superdisintegrants: sodium starch glycolate, Kyron T-314.", CORAL, 14, 2),
            bullet("Sodium lauryl sulfate as a surfactant where the method needs wetting.", CORAL, 14, 2),
            bullet("Zirconium oxide beads as the milling medium.", CORAL, 14, 2),
            bullet("Methanol, hydrochloric acid, phosphate buffers, distilled water.", CORAL, 14, 2),
        ],
    )
    notes(s, "Drug, five stabilizers, pellet excipients, SLS, zirconium oxide beads, and the analytical solvents. Grade and supplier standard as in the synopsis. Location is DDM College of Pharmacy.")


def instruments(prs):
    s = chrome(prs, "EQUIPMENT", "The bench the method assumes", 16, ORCHID, kicker_w=1.8)
    tiles = [
        (TEAL, "Identity and assay", "Calibrated balance, pH meter, UV–Visible spectrophotometer. HPLC if a validated content or stability-indicating method needs it."),
        (ORCHID, "Solid state", "FTIR spectrometer and differential scanning calorimeter. X-ray diffractometer where it is available."),
        (CORAL, "The nanosuspension", "Particle-size analyzer by dynamic light scattering, and a zeta-potential analyzer. Media mill with suitable beads."),
        (GOLD, "Making pellets", "Magnetic stirrer, sonicator, extrusion–spheronization assembly, hot-air oven, and sieve shaker."),
        (TEAL, "Pellet performance", "Dissolution apparatus, disintegration apparatus, friability tester, and scanning electron microscope where available."),
        (ORCHID, "Storage", "A stability chamber for the optimized pellets, under the conditions set with applicable ICH guidance."),
    ]
    for i, (col, title, body) in enumerate(tiles):
        c, r = i % 3, i // 3
        x = 0.42 + c * 4.25
        y = 1.28 + r * 2.80
        card(s, x, y, 4.08, 2.62, WHITE, lip=col)
        T(s, x + 0.2, y + 0.28, 3.68, 0.55, [P(title, 16, True, NAVY)])
        T(s, x + 0.2, y + 0.95, 3.68, 1.4, [P(body, 14, False, INK)])
    notes(s, "Mention XRD, HPLC, and SEM as available or as-needed, matching the synopsis. Do not promise an instrument the college may not have.")


def plan(prs):
    s = chrome(prs, "PLAN OF WORK", "The study in the order it will be run", 17, CORAL, kicker_w=2.05)
    steps = [
        ("1", TEAL, "Preformulation", "Organoleptic properties, melting point, UV scan, solubility, compatibility."),
        ("2", ORCHID, "Screen", "Five stabilizers. Keep the best size, PDI, and early release."),
        ("3", CORAL, "Optimize milling", "Design of experiments in software such as Design-Expert."),
        ("4", GOLD, "Test the dispersion", "Appearance, size, PDI, zeta potential, content, dissolution."),
        ("5", TEAL, "Placebo pellets", "Find excipients and a wet mass that extrudes and rounds."),
        ("6", ORCHID, "Drug pellets", "The nanosuspension is the liquid. Dry to constant weight."),
        ("7", CORAL, "Tune and compare", "Factorial on the pellets. Dissolution versus the pure drug."),
        ("8", GOLD, "Confirm and store", "FTIR, DSC, XRD if available. Then ICH-aligned stability."),
    ]
    for i, (n, col, title, body) in enumerate(steps):
        c, r = i % 4, i // 4
        x = 0.40 + c * 3.22
        y = 1.28 + r * 2.55
        if c < 3:
            R(s, x + 1.5, y + 1.05, 1.9, 0.045, "E4D3B0")
        card(s, x, y, 3.05, 2.35, WHITE, lip=col)
        O(s, x + 0.16, y + 0.26, 0.40, 0.40, col)
        fg = NAVY if col == GOLD else WHITE
        T(s, x + 0.16, y + 0.26, 0.40, 0.40, [P(n, 14, True, fg, a="center")], anchor="middle", align="center")
        T(s, x + 0.66, y + 0.30, 2.2, 0.34, [P(title, 14, True, NAVY)])
        T(s, x + 0.16, y + 0.82, 2.72, 1.25, [P(body, 13, False, INK)])
    notes(s, "A single path: preformulation, stabilizer screen, milling DoE, nanosuspension tests, placebo pellets, drug pellets, pellet factorial and dissolution, solid state and stability.")


def method(prs):
    s = chrome(prs, "METHOD", "Preformulation, then the first milling trials", 18, TEAL, kicker_w=1.45)
    card(s, 0.42, 1.24, 6.35, 5.70, WHITE, lip=TEAL)
    T(s, 0.66, 1.48, 5.9, 0.34, [P("Preformulation of canagliflozin", 16, True, NAVY)])
    rows = [
        ("Look", "Colour, appearance, and nature, against a reference where one exists."),
        ("Melt", "Open-capillary melting range, compared with reported data, as a purity check."),
        ("UV", "Scan a suitable solution, find the wavelength of maximum absorption, and use it only after the method is shown to be suitable."),
        ("Solubility", "Water, 0.1 N hydrochloric acid, phosphate buffer pH 6.8 and pH 7.4, and a surfactant medium. Excess drug, controlled temperature and shaking, filter, dilute, assay."),
        ("Compatibility", "Physical mixtures by FTIR and DSC. XRD where available, for a change in the crystalline drug."),
    ]
    y = 1.95
    for k, v in rows:
        T(s, 0.66, y, 1.45, 0.55, [P(k, 13, True, TEAL)])
        T(s, 2.15, y, 4.3, 0.7, [P(v, 12, False, INK)])
        y += 0.92

    card(s, 6.95, 1.24, 5.95, 5.70, WHITE, lip=CORAL)
    T(s, 7.18, 1.48, 5.5, 0.55, [P("First nanosuspension batches", 16, True, NAVY)])
    items = [
        "Weigh the drug and disperse it in aqueous stabilizer.",
        "Add zirconium oxide beads of a suitable size.",
        "Mill under controlled agitation. Hold conditions steady so batches can be compared.",
        "Separate the beads.",
        "Vary stabilizer type and level, time, speed, bead quantity, and the drug-to-stabilizer ratio.",
        "Record appearance, particle size, PDI, and dissolution.",
        "Take the best stabilizer and conditions into the designed optimization.",
    ]
    T(s, 7.15, 2.15, 5.5, 4.4, [bullet(it, CORAL, 13, before=5) for it in items])
    notes(s, "Preformulation list is organoleptic, melting point, UV lambda max, five solubility media, and FTIR/DSC/XRD compatibility. Milling description follows section 5.3.2.")


def optimize(prs):
    s = chrome(prs, "OPTIMIZATION", "A design of experiments, then a pellet factorial", 19, ORCHID, kicker_w=2.15)
    card(s, 0.42, 1.24, 6.35, 4.35, WHITE, lip=ORCHID)
    T(s, 0.66, 1.46, 5.9, 0.5, [P("Nanosuspension design", 18, True, NAVY)])
    T(s, 0.66, 2.05, 5.9, 0.7, [P("Screen first. Then a suitable design in software such as Design-Expert, with response surfaces where they help.", 14, False, INK)])
    T(s, 0.66, 2.8, 2.7, 0.28, [P("FACTORS MAY INCLUDE", 11, True, ORCHID, sp=0.5)])
    T(s, 3.5, 2.8, 2.9, 0.28, [P("RESPONSES", 11, True, ORCHID, sp=0.5)])
    T(s, 0.66, 3.15, 2.7, 2.1, [P("Stabilizer level\nMilling time\nMilling speed\nBead quantity\nDrug concentration", 14, False, INK)])
    T(s, 3.5, 3.15, 2.9, 2.1, [P("Mean particle size\nPolydispersity index\nZeta potential\nDrug content\nDissolution", 14, False, INK)])

    card(s, 6.95, 1.24, 5.95, 4.35, WHITE, lip=CORAL)
    T(s, 7.18, 1.46, 5.5, 0.5, [P("Pellet factorial", 18, True, NAVY)])
    T(s, 7.18, 2.05, 5.5, 0.85, [P("Placebo pellets first. Then drug pellets, with the nanosuspension as the granulating liquid, dried to constant weight.", 14, False, INK)])
    T(s, 7.18, 2.95, 2.5, 0.28, [P("FACTORS", 11, True, CORAL, sp=0.5)])
    T(s, 9.7, 2.95, 2.9, 0.28, [P("RESPONSES", 11, True, CORAL, sp=0.5)])
    T(s, 7.18, 3.30, 2.5, 1.9, [P("Superdisintegrant level\nSpheronizer speed\nSpheronizer time", 14, False, INK)])
    T(s, 9.7, 3.30, 2.9, 1.9, [P("Pellet size\nPercentage yield\nDrug content\nDisintegration time\nDrug release", 14, False, INK)])

    card(s, 0.42, 5.75, 12.48, 1.20, MINT, radius=0.1)
    T(
        s, 0.66, 5.95, 12.05, 0.85,
        [P("The optimized nanosuspension is the one with the best joint profile against the preset goals, then checked experimentally. It — not the smallest particle size on its own — is what goes into the pellets.", 15, False, TEAL_D)],
        anchor="middle",
    )
    notes(s, "DoE factors and responses are those named in sections 5.3.3 and 5.3.5.3. Say they are candidate factors from preliminary trials, not a locked matrix, because the synopsis keeps that flexibility.")


def evaluate(prs):
    s = chrome(prs, "EVALUATION", "The same questions, asked of every batch", 20, TEAL, kicker_w=1.8)
    card(s, 0.42, 1.24, 6.35, 4.55, WHITE, lip=TEAL)
    T(s, 0.66, 1.46, 5.9, 0.36, [P("Optimized nanosuspension", 17, True, NAVY)])
    items = [
        "Colour, homogeneity, sediment, and visible aggregates.",
        "Mean size and PDI by dynamic light scattering, after suitable dilution, in replicate.",
        "Zeta potential, interpreted with the stabilizer and with what you see on standing.",
        "Drug content: dilute, filter, validated assay.",
        "Dissolution versus pure drug on a USP apparatus. Replace the volume withdrawn.",
    ]
    T(s, 0.62, 1.98, 5.9, 3.5, [bullet(it, TEAL, 13, before=5) for it in items])

    card(s, 6.95, 1.24, 5.95, 4.55, WHITE, lip=CORAL)
    T(s, 7.18, 1.46, 5.5, 0.36, [P("Immediate-release pellets", 17, True, NAVY)])
    items = [
        "Colour, defects, shape, and sphericity by microscopy or image analysis.",
        "Sieve-size distribution and percentage yield versus theoretical solids.",
        "Flow: bulk and tapped density, angle of repose, Carr’s index, Hausner’s ratio.",
        "Friability as percent weight lost, and disintegration time.",
        "Content after crushing and extraction. SEM for surface, pores, and cracks, where available.",
    ]
    T(s, 6.92, 1.98, 5.75, 3.5, [bullet(it, CORAL, 13, before=5) for it in items])

    card(s, 0.42, 5.95, 12.48, 1.00, NAVY, radius=0.1)
    T(
        s, 0.64, 6.08, 12.05, 0.74,
        [P("Zeta potential does not prove stability when a steric stabilizer is doing the work. Read it with the rest of the data.", 15, False, WHITE)],
        anchor="middle",
    )
    notes(s, "Nanosuspension tests: appearance, DLS size and PDI, zeta, content, dissolution. Pellet tests: shape, sieves, yield, flow, friability, disintegration, content, SEM. Remind the audience that zeta potential is not a standalone stability proof.")


def performance(prs):
    s = chrome(prs, "PERFORMANCE", "Release, solid state, and storage", 21, CORAL, kicker_w=2.0)
    cols = [
        (TEAL, "Three-way dissolution", [
            "Pure canagliflozin, the optimized nanosuspension, and the optimized pellets.",
            "Medium, apparatus, temperature, and agitation set so the comparison is fair and discriminatory.",
            "Surfactant only if sink conditions need it.",
            "Cumulative percent released versus time.",
            "A kinetic model, if used, describes the curve. It does not prove a mechanism.",
        ]),
        (ORCHID, "Compatibility", [
            "Samples: drug, excipients, physical mixtures, suitable solids from the nanosuspension, and pellets.",
            "FTIR, generally 400 to 4000 cm-1, watching characteristic bands.",
            "DSC for the melting endotherm and other transitions.",
            "XRD, where available, for a change in crystal form.",
        ]),
        (GOLD, "Stability", [
            "Applicable ICH guidance for stability of drug products.",
            "Well-closed containers.",
            "A preliminary accelerated condition: 40 ± 2 °C and 75 ± 5% relative humidity.",
            "Long-term condition and duration follow the guideline, the intended storage, and the scope.",
            "Recheck appearance, content, size, friability, disintegration, and dissolution against the start.",
        ]),
    ]
    for i, (col, title, items) in enumerate(cols):
        x = 0.40 + i * 4.28
        card(s, x, 1.24, 4.12, 4.70, WHITE, lip=col)
        T(s, x + 0.18, 1.46, 3.76, 0.55, [P(title, 15, True, NAVY)])
        T(s, x + 0.12, 2.05, 3.85, 3.65, [bullet(it, col if col != GOLD else GOLD_D, 12, before=4) for it in items])
    card(s, 0.42, 6.08, 12.48, 0.90, MINT, radius=0.08)
    T(
        s, 0.6, 6.18, 12.15, 0.7,
        [P("Replicates, reported as mean ± standard deviation. Factor effects come from the design software. The significance level is chosen before the analysis.", 14, False, TEAL_D)],
        anchor="middle",
    )
    notes(s, "Dissolution is three-way. FTIR range is generally 400–4000 cm-1. Accelerated condition quoted from the synopsis: 40 ± 2 °C / 75 ± 5% RH. Statistics: mean ± SD, significance preset.")


def literature(prs):
    s = chrome(prs, "LITERATURE", "Published benchmarks — not this study’s results", 22, CORAL, kicker_w=1.8)
    R(s, 0.42, 1.22, 12.48, 0.48, CORAL, radius=0.08)
    T(
        s, 0.55, 1.22, 12.22, 0.48,
        [P("Figures on this slide come from other papers. They are context. They are not data from the proposed experiments.", 14, True, WHITE, a="center")],
        anchor="middle", align="center",
    )
    card(s, 0.42, 1.86, 6.35, 3.55, WHITE, lip=TEAL)
    T(s, 0.64, 2.08, 5.95, 0.26, [P("PATEL & PATEL, 2022", 13, True, TEAL, sp=0.5)])
    T(s, 0.64, 2.38, 5.95, 0.4, [P("Canagliflozin nanosuspension pellets, already reported.", 14, True, NAVY)])
    lines = [
        "Media milling with poloxamer 407; pellets of microcrystalline cellulose and sodium starch glycolate.",
        "Nanosuspension about 120.5 nm, drug content 99.14%.",
        "Pellets: content 99.11%, disintegration about 23.3 seconds, 89.59% released in 10 minutes.",
        "FTIR and DSC: no significant interaction in that formula.",
    ]
    T(s, 0.6, 2.85, 5.95, 2.3, [bullet(t, TEAL, 12, before=3) for t in lines])

    card(s, 6.95, 1.86, 5.95, 3.55, WHITE, lip=ORCHID)
    T(s, 7.16, 2.08, 5.55, 0.26, [P("PIRINCCI TOK ET AL., 2023", 13, True, ORCHID, sp=0.5)])
    T(s, 7.16, 2.38, 5.55, 0.4, [P("Stabilizer screening for wet-milled canagliflozin.", 14, True, NAVY)])
    lines = [
        "Forty-two experiments on wettability, solubility in stabilizer solutions, and viscosity.",
        "Optimized size about 204.5 nm.",
        "Dissolution about 3.05 times a marketed product at pH 4.5, and 3.51 times at pH 6.8, under the stated non-sink conditions.",
        "Three months of size, PDI, and zeta potential at room temperature and at 4 °C.",
    ]
    T(s, 7.12, 2.85, 5.55, 2.3, [bullet(t, ORCHID, 12, before=3) for t in lines])

    card(s, 0.42, 5.55, 12.48, 1.42, HONEY, radius=0.1)
    T(s, 0.64, 5.68, 12.05, 0.28, [P("Where this synopsis still has work to do", 14, True, GOLD_D)])
    T(
        s, 0.64, 6.02, 12.05, 0.75,
        [P("Not a claim that the dosage form is new. A defined stabilizer screen, designed optimization, a three-way dissolution comparison, solid-state checks, and stability — the contribution the proposal itself asks for.", 13, False, INK)],
    )
    notes(s, "Be explicit that Patel and Patel 2022 and Pirincci Tok et al. 2023 are published numbers. Your contribution is the screen, the design, the comparison, solid state, and stability described in the synopsis.")


def significance(prs):
    s = chrome(prs, "SIGNIFICANCE", "What the study can hand back", 23, TEAL, kicker_w=1.95)
    card(s, 0.42, 1.26, 6.35, 4.15, WHITE, lip=TEAL)
    T(s, 0.66, 1.50, 5.9, 0.4, [P("It can establish", 18, True, NAVY)])
    items = [
        "Whether this stabilizer set and this mill can produce a usable canagliflozin nanosuspension.",
        "Which factors have to be controlled for a repeatable dispersion and a repeatable pellet.",
        "Whether the dissolution gain survives extrusion, spheronization, and drying.",
        "Whether the pellet’s content, solid state, and release still look acceptable after storage.",
    ]
    T(s, 0.62, 2.05, 5.9, 3.05, [bullet(it, TEAL, 14, before=6) for it in items])

    card(s, 6.95, 1.26, 5.95, 4.15, WHITE, lip=CORAL)
    T(s, 7.18, 1.50, 5.5, 0.4, [P("It cannot, by itself, establish", 18, True, NAVY)])
    items = [
        "Higher oral bioavailability.",
        "A better clinical effect in type 2 diabetes.",
        "That canagliflozin nanosuspension pellets have never been made. Patel and Patel, 2022, already combined them.",
    ]
    T(s, 6.95, 2.05, 5.7, 3.05, [bullet(it, CORAL, 14, before=8) for it in items])

    card(s, 0.42, 5.58, 12.48, 1.38, NAVY, radius=0.1)
    T(
        s, 0.66, 5.78, 12.05, 1.0,
        [P("The value is a controlled, comparable, stability-backed in-vitro formulation — a base for the next development questions, and honest about the questions this design does not close.", 16, False, WHITE)],
        anchor="middle",
    )
    notes(s, "Quote the synopsis on the limit: enhanced in-vitro dissolution does not establish oral bioavailability or clinical efficacy. Also decline any first-ever claim.")


def references(prs):
    s = chrome(prs, "SOURCES", "Selected references from the synopsis", 24, ORCHID, kicker_w=1.55)
    refs = [
        ("Patel & Patel, 2022", "Canagliflozin immediate-release pellets from a media-milled nanosuspension. Folia Medica, 64(3), 488–500."),
        ("Tian et al., 2022", "Wet media milling: formulation and process variables. International Journal of Pharmaceutics, 626, 121862."),
        ("Muley, Nandgude & Poddar, 2016", "Extrusion–spheronization reviewed. Asian Journal of Pharmaceutical Sciences, 11(6), 684–699."),
        ("Li, Azad, Davé & Bilgili, 2016", "Nanomilling for bioavailability, formulation and process together. Pharmaceutics, 8(2), 17."),
        ("Goel, Sachdeva & Agarwal, 2019", "Nanosuspension technology, patents, and characterization. Recent Patents on Drug Delivery & Formulation, 13(2), 91–104."),
        ("Rossier et al., 2024", "Nanocrystals and nanosuspensions from classic formulas to delivery systems. Drug Delivery and Translational Research, 14(12), 3438–3451."),
        ("Grangeia et al., 2020", "Quality by design in pharmaceutical manufacturing. European Journal of Pharmaceutics and Biopharmaceutics, 147, 19–37."),
        ("ICH, 2023", "Q2(R2) Validation of analytical procedures, and Q14 Analytical procedure development."),
    ]
    for i, (who, what) in enumerate(refs):
        c, r = i % 2, i // 2
        x = 0.42 + c * 6.45
        y = 1.24 + r * 1.38
        R(s, x, y, 6.28, 1.26, WHITE, radius=0.1, border=LINE, shadow=True)
        R(s, x, y, 0.08, 1.26, [TEAL, ORCHID, CORAL, GOLD][r % 4])
        T(s, x + 0.24, y + 0.10, 5.9, 0.30, [P(who, 13, True, NAVY)])
        T(s, x + 0.24, y + 0.44, 5.9, 0.70, [P(what, 12, False, MUTED)])
    notes(s, "The synopsis lists 28 references. These eight are the ones closest to milling, pellets, quality by design, and the analytical guidelines named in the reference list. Pirincci Tok et al., 2023, and Peltonen and Hirvonen, 2016, are discussed in the literature review.")


def thanks(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    R(s, 0, 0, SW, SH, NAVY)
    O(s, -2.0, -2.2, 6.0, 6.0, TEAL, alpha=40)
    O(s, 9.8, -1.6, 5.0, 5.0, ORCHID, alpha=35)
    O(s, 11.0, 5.0, 3.6, 3.6, CORAL, alpha=45)
    O(s, 1.2, 5.8, 2.2, 2.2, GOLD, alpha=25)
    for i, c in enumerate([TEAL, ORCHID, CORAL, GOLD]):
        R(s, i * SW / 4, 0, SW / 4 + 0.02, 0.08, c)
    T(s, 0.7, 1.15, 12.0, 0.9, [P("Thank you", 60, True, WHITE)])
    T(s, 0.75, 2.15, 10, 0.45, [P("Questions and discussion", 22, False, "F6C453")])
    R(s, 0.78, 2.75, 1.5, 0.06, GOLD)
    T(
        s, 0.75, 3.05, 11.5, 1.15,
        [P("Formulation, Optimization, and Evaluation of Canagliflozin Nanosuspension-Loaded Immediate-Release Pellets", 18, False, "E7F2F0")],
    )
    T(s, 0.75, 4.35, 10, 0.4, [P("Nishant", 22, True, WHITE)])
    T(s, 0.75, 4.82, 10, 0.35, [P("DDM College of Pharmacy    ·    Pharmaceutics    ·    Proposed study", 15, False, "F0D7A4")])
    chips = [("Media milling", TEAL), ("Immediate-release pellets", CORAL), ("In-vitro evidence", GOLD)]
    x = 0.75
    for lab, col in chips:
        w = 2.55 if lab != "Immediate-release pellets" else 3.35
        pill(s, x, 5.85, w, 0.48, col, lab, 14, NAVY if col == GOLD else WHITE)
        x += w + 0.18
    T(
        s, 0.75, 6.55, 11.5, 0.45,
        [P("Literature numbers in this deck belong to the cited authors. Results of this project will come from the experiments.", 13, False, "C9D8E4")],
    )
    notes(s, "Stop. Invite questions. If asked for results, repeat that the synopsis is a plan. Offer the Patel 2022 and Pirincci Tok 2023 figures only as published context.")


if __name__ == "__main__":
    build()
