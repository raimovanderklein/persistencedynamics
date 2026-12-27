"""Still figures for the piece pages: the immune response and the five conditions."""
import math

INK, SOFT, MUTED, OUT = "#161513", "#4D4843", "#6B655B", "#C8321A"
WATER, BAM, OCHRE, BODY, PALE = "#2A6F97", "#66752B", "#B77800", "#F0EBDF", "#BFD3DE"
ORANGE, GREEN = "#E8B27C", "#A9BE6B"


def svg(w, h, inner, label, cls=""):
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}" class="{cls}">{inner}</svg>'


def dot(x, y, r, fill="none", stroke="none", w=1.4, extra=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {extra}/>'


def line(x1, y1, x2, y2, c=INK, w=1.4, extra=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}" {extra}/>'


def txt(x, y, t, c=SOFT, size=14, a="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{c}" font-size="{size}" text-anchor="{a}">{t}</text>'


def sunflower(cx, cy, r, n, total=None):
    total = total or n
    return [(cx + math.cos(i * 2.39996) * r * math.sqrt((i + .5) / total), cy + math.sin(i * 2.39996) * r * math.sqrt((i + .5) / total)) for i in range(n)]


def quarter(q):
    """Hold and cross during one regime: that quarter of the two waves."""
    pts = lambda f: " ".join(f"{i * 3:.1f},{46 - 42 * f((q + i / 30) * math.pi / 2):.1f}" for i in range(31))
    return svg(150, 52, line(0, 25, 90, 25, MUTED, 1, 'stroke-dasharray="2 4"')
               + f'<polyline points="{pts(lambda a: (1 + math.cos(a)) / 2)}" fill="none" stroke="{BAM}" stroke-width="2.2"/>'
               + f'<polyline points="{pts(lambda a: (1 + math.sin(a)) / 2)}" fill="none" stroke="{WATER}" stroke-width="2.2"/>'
               + txt(97, 46 - 42 * (1 + math.cos((q + 1) * math.pi / 2)) / 2 + (5 if q in (0, 2) else 9 if q == 1 else 4), "hold", BAM, 14)
               + txt(97, 46 - 42 * (1 + math.sin((q + 1) * math.pi / 2)) / 2 + (9 if q == 0 else 4 if q in (1, 3) else 5), "cross" if q in (0, 2) else "cross", WATER, 14), "Hold and cross in this regime", "q")


def tcell(x, y, r=8, fit=True, fill="none"):
    d = r * .5
    mark = f'<path d="M{x:.1f} {y-d:.1f}l{d:.1f} {d:.1f}l{-d:.1f} {d:.1f}l{-d:.1f} {-d:.1f}z" fill="{OCHRE}"/>' if fit else dot(x, y, d * .62, MUTED)
    return dot(x, y, r, fill, INK, 1.3) + mark


def immune_scene(q):
    s = ""
    if q == 0:
        s += dot(150, 75, 62, BODY, INK, 1.6)
        s += "".join(f'<path d="M{x:.1f} {y-4:.1f}l4 4l-4 4l-4 -4z" fill="{OCHRE}"/>' for x, y in sunflower(150, 75, 52, 34))
        s += "".join(tcell(x, y, 8, True, PALE) for x, y in [(118, 52), (184, 60), (128, 100), (176, 104), (150, 74)])
        s += "".join(f'<path d="M{x} {y}l4 4l-4 4l-4 -4z" fill="{OCHRE}"/>' for x, y in [(40, 60), (60, 88), (28, 96), (72, 62)])
    if q == 1:
        for r in range(3):
            for c in range(3):
                s += tcell(24 + c * 28, 38 + r * 34, 9, r == 1 and c == 2, PALE if r == 1 and c == 2 else "none")
        s += "".join(tcell(150 + c * 24, 23 + r * 25, 9, True, PALE) for r in range(5) for c in range(6))
        s += f'<path d="M98 72h28m-7 -5l7 5l-7 5" fill="none" stroke="{INK}" stroke-width="1.4"/>'
    if q == 2:
        for i, (x, y) in enumerate([(40, 34), (98, 28), (158, 40), (222, 30), (270, 58), (62, 82), (126, 92), (190, 84), (244, 108), (34, 124), (98, 134), (170, 130)]):
            k = [.9, .5, .75, .3, .6, .8, .25, .55, .9, .45, .7, .35][i]
            rr = 15
            s += f'<path d="{blob(x, y, 7 + 6 * (1 - k), i)}" fill="#CFA38F" stroke="{INK}" stroke-width="1.2"/>'
            a = k * 2 * math.pi
            s += f'<path d="M{x} {y-rr}A{rr} {rr} 0 {int(a > math.pi)} 1 {x+rr*math.sin(a):.1f} {y-rr*math.cos(a):.1f}" fill="none" stroke="{WATER}" stroke-width="2"/>'
            s += tcell(x - 13, y - 9, 7, True, PALE)
    if q == 3:
        s += dot(150, 75, 46, "none", MUTED, 1.2, 'stroke-dasharray="2 5"')
        s += "".join(tcell(150 + math.cos(i * math.pi / 4) * (46 + [0, 7, -4, 0, 5, 0, -6, 2][i]), 75 + math.sin(i * math.pi / 4) * (46 + [0, 7, -4, 0, 5, 0, -6, 2][i]), 9, True, PALE) for i in range(8))
        s += "".join(f'<g opacity=".3">{tcell(x, y, 7)}</g>' for x, y in [(34, 40), (58, 106), (20, 92), (258, 36), (276, 88), (240, 122), (70, 28)])
    return svg(300, 150, s, ["Resting T-cells among antigen in a lymph node", "One of nine candidate cells is selected and multiplied", "T-cells at many tumour sites, each at a different stage", "A small memory population kept near one level, others released"][q])


def blob(x, y, r, i):
    p = [(x + math.cos(a) * r * (1 + .13 * math.sin(a * 3 + i * 2)), y + math.sin(a) * r * (1 + .13 * math.sin(a * 3 + i * 2))) for a in [k / 18 * 2 * math.pi for k in range(18)]]
    return "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in p) + "Z"


def immune():
    rows = [
        ("Potentiality", "capacitor", "Antigen gathers in a lymph node and primes resting T-cells. The pool is still well filled, and recruitment from it rises to its peak. Below the threshold for priming nothing follows; at the threshold the whole response does.",
         "Cross empties hold.", "Every cell recruited leaves the resting pool.", "Cells receive the signal and stay where they are. Compare anergy."),
        ("Construction", "factory", "Of many equal candidates, one clone fits the antigen. It is selected and divides into an army of one specificity, while the resting pool runs low.",
         "While hold is latent, cross fades.", "With few resting cells left, recruitment ends.", "Recruitment goes on while the pool runs out. We know of no clear case."),
        ("Encounter", "reactor", "T-cells and tumour meet at many sites, each at its own rate. No more cells are recruited and none are held back. The meeting is the work.",
         "While cross is latent, hold refills.", "Once stimulation ends, some of the survivors return to rest.", "Stimulation goes on, and the pool is not restored. Compare exhaustion."),
        ("Conservation", "homeostat", "A memory population is kept at a steady level and the rest is released. The level is watched and corrected for years.",
         "Hold raises cross.", "The fuller the pool, the sooner the next antigen recruits from it.", "The pool is there and is never engaged. Compare immunological ignorance."),
    ]
    return '<div class="quad">' + "".join(
        f'<section class="r{i}"><h3>{n} <i>{t}</i></h3>{immune_scene(i)}<p>{d}</p><div class="turn">{quarter(i)}<p><b>{rel}</b> {why}</p></div><p class="fail">If this relation fails: {f}</p></section>'
        for i, (n, t, d, rel, why, f) in enumerate(rows)) + "</div>"


def turning(x, y, r, c=INK):
    """A closed round, drawn as a circle with its direction."""
    return dot(x, y, r, "none", c, 1.8) + f'<path d="M{x-5} {y-r-5}l6 5l-6 5" fill="none" stroke="{c}" stroke-width="1.8"/>'


def ring(x, y, r, gaps=0, seed=0):
    if not gaps:
        return dot(x, y, r, BODY, INK, 2.4)
    out = dot(x, y, r, BODY)
    for i in range(24):
        if (i * 7 + seed) % 24 < gaps:
            continue
        a, b = i / 24 * 2 * math.pi, (i + .8) / 24 * 2 * math.pi
        out += f'<path d="M{x+r*math.cos(a):.1f} {y+r*math.sin(a):.1f}A{r} {r} 0 0 1 {x+r*math.cos(b):.1f} {y+r*math.sin(b):.1f}" fill="none" stroke="{INK}" stroke-width="2.4"/>'
    return out


def arrow(x1, y1, x2, y2, c=INK):
    a = math.atan2(y2 - y1, x2 - x1)
    h = "".join(line(x2, y2, x2 - 7 * math.cos(a + k), y2 - 7 * math.sin(a + k), c, 1.6) for k in (.5, -.5))
    return line(x1, y1, x2, y2, c, 1.6) + h


def five_conditions():
    food = [(22, 24), (168, 30), (30, 104), (160, 104), (14, 64), (178, 68), (52, 12), (140, 122)]
    f = "".join(dot(x, y, 4, WATER) for x, y in food)
    inside = "".join(dot(x, y, 3, BAM) for x, y in sunflower(95, 65, 26, 12))
    s = [ring(95, 65, 38), f + ring(95, 65, 38) + inside,
         f + ring(95, 65, 38, 7) + inside + arrow(30, 65, 74, 65, WATER) + arrow(116, 65, 162, 50, MUTED),
         f + ring(95, 65, 38) + inside + arrow(30, 65, 74, 65, WATER) + f'<path d="M95 65C120 60 120 50 118 42" fill="none" stroke="{OUT}" stroke-width="1.6"/>' + f'<path d="M{95+38*math.cos(-1.3):.1f} {65+38*math.sin(-1.3):.1f}A38 38 0 0 1 {95+38*math.cos(-.5):.1f} {65+38*math.sin(-.5):.1f}" fill="none" stroke="{OUT}" stroke-width="4"/>',
         # the closed round is a line now, and the next round stands on it
         f'<ellipse cx="95" cy="112" rx="44" ry="3.5" fill="{BODY}" stroke="{INK}" stroke-width="2"/>' + turning(95, 65, 38, INK)]
    rows = [("Identity", "Hold needs something that can hold.", "An empty vesicle: a membrane closed on itself, with nothing to exchange."),
            ("Other", "Cross needs something beyond the thing to reach.", "A dormant spore in soil: intact, food around it, no exchange."),
            ("Occurrence", "Hold and cross have to switch in fact, on real material.", "A red blood cell: it takes up and gives off oxygen on every passage, but cannot rebuild itself. It lasts about four months."),
            ("Closure", "The round has to return what lets the next one begin.", "A bacterium: what it takes in rebuilds it, so that it can take in again."),
            ("Recursion", "The closed round has to become something the next one is built on.", "An immune memory: what one response has left is what the next one starts from.")]
    return '<ol class="five">' + "".join(f'<li>{svg(190, 130, s[i], n)}<div><h3>{n}</h3><p>{r}</p></div><p class="ex">{e}</p></li>' for i, (n, r, e) in reversed(list(enumerate(rows)))) + "</ol>"


FIGURES = {"immune": immune, "five": five_conditions}
