"""Build persistencedynamics.com from the repo's Markdown.

Usage: python3 site/build.py [outdir]   (default: _site)
Needs: pip install markdown
Pages: home, the persistor, the theory (theory/01 to 07 and 09 on one page), what came before, and about.
Also writes sitemap.xml (lastmod from git history), robots.txt, llms.txt, 404.html and og.png (the share image).
"""
import html, json, re, shutil, subprocess, sys
from pathlib import Path
import markdown

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from figures import FIGS  # noqa: E402
from piece_figures import FIGURES  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_site"
SITE = "https://persistencedynamics.com"
THEORY = ["01-the-two-operations", "02-the-two-crossed-dimensions", "03-the-four-regimes",
          "04-why-this-order", "05-the-cycle-closes", "06-the-fractal-recursion", "07-the-five-dimensions", "09-how-it-could-be-wrong"]
NAV = [("/persistor/", "The persistor", "Persistor"), ("/theory/", "The theory", "Theory"), ("/lineage/", "What came before", "Lineage"), ("/about/", "About", "About")]
LINKS = {"theory/03-the-four-regimes.md": "/theory/#s3"}
LINKS.update({f"theory/{s}.md": f"/theory/#s{i+1}" for i, s in enumerate(THEORY)})
LINKS.update({"persistor/README.md": "/persistor/", "theory/08-what-came-before.md": "/lineage/", "about/README.md": "/about/"})

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400'
         '&amp;display=swap" rel="stylesheet">')
BAR = '<div class="bar" aria-hidden="true"><i style="background:#1B5BD8"></i><i style="background:#B77800"></i><i style="background:#D63A1F"></i><i style="background:#924D35"></i></div>'
CITE = ('<p>Cite as: van der Klein, R. (2026). <i>Persistence Dynamics: The Internal Geometry of Dissipative-Autopoietic Systems.</i> '
        'Zenodo. <a href="https://doi.org/10.5281/zenodo.20415561">doi:10.5281/zenodo.20415561</a></p><p style="margin:0">Text and figures are licensed CC BY 4.0.</p>')

# Search metadata. Wording comes from the paper (Zenodo v1, May 2026): its title, abstract and keywords.
DOI = "10.5281/zenodo.20415561"
AUTHOR = "Raimo van der Klein"
OG_IMAGE = f"{SITE}/og.png"
OG_ALT = "Four things keep this going. Take one away. A bamboo water-tipper, stuck, with one of its four lines struck out."
PAPER = {
    "@type": "ScholarlyArticle", "@id": f"https://doi.org/{DOI}",
    "name": "Persistence Dynamics: The Internal Geometry of Dissipative-Autopoietic Systems",
    "headline": "Persistence Dynamics: The Internal Geometry of Dissipative-Autopoietic Systems",
    "abstract": ("Persistence Dynamics specifies the internal geometry of systems that maintain themselves by running. "
                 "Two operations (hold and cross), each either active or latent, produce four regimes (Potentiality, "
                 "Construction, Encounter, Conservation) that any persisting system traverses in a forced order."),
    "author": {"@id": f"{SITE}/about/#author"},
    "datePublished": "2026-05-27", "inLanguage": "en",
    "identifier": {"@type": "PropertyValue", "propertyID": "DOI", "value": DOI},
    "url": f"https://doi.org/{DOI}", "sameAs": f"https://zenodo.org/records/{DOI.split('.')[-1]}",
    "publisher": {"@type": "Organization", "name": "Zenodo", "url": "https://zenodo.org"},
    "keywords": ["dissipative systems", "autopoiesis", "persistence", "four regimes", "golden ratio",
                 "scale invariance", "structural geometry"],
}
PERSON = {"@type": "Person", "@id": f"{SITE}/about/#author", "name": AUTHOR, "url": f"{SITE}/about/",
          "jobTitle": "Founder", "worksFor": {"@type": "Organization", "name": "Encounter", "url": "https://encounter.bio"}}
WEBSITE = {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": "Persistence Dynamics",
           "description": "The theory of what makes things last: the internal geometry of systems that maintain themselves by running.",
           "inLanguage": "en", "author": {"@id": f"{SITE}/about/#author"}, "publisher": {"@id": f"{SITE}/about/#author"},
           "license": "https://creativecommons.org/licenses/by/4.0/"}

# One description per page, under about 160 characters, in the paper's and the site's own terms.
DESC = {
    "/": ("The internal geometry of systems that maintain themselves by running: two operations, "
          "four regimes in a forced order, closure, and recursion across scales."),
    "/persistor/": ("The persistor is the unit of Persistence Dynamics: one cycle that creates the structure for the next. "
                    "Everything that outlasts its own passing is a persistor, or is made of them."),
    "/theory/": ("How a persistor works, in eight steps: hold and cross, four regimes, the forced order, closure, "
                 "each cycle built on the last, and how the theory could be wrong."),
    "/lineage/": ("What Persistence Dynamics builds on, from Cannon, Schrödinger and Prigogine to Maturana and Varela, "
                  "and how it sits beside Friston, Kauffman, Cronin and Walker."),
    "/about/": ("Persistence Dynamics is developed by Raimo van der Klein, founder of Encounter. First published on Zenodo "
                "in May 2026, doi:10.5281/zenodo.20415561."),
}


# The interactive pieces, in the order a visitor meets them. Each belongs to one step of the theory and has a page
# of its own under /theory/; the first, the bamboo, is the home page's opening.
# (slug, short name, theory step, opening line, line that leads to it, page description)
PIECES = [
    ("", "Bamboo", 1, "Four relations keep a round going", "", ""),
    ("pacemaker-cell", "Pacemaker cell", 3, "A threshold keeps the heart from settling",
     "The bamboo sets its own rhythm by loading and letting go. So does the heart.",
     "The beat of a heart cell read with hold and cross, in a published model: without its threshold the cell settles in the middle; without a relation it stops."),
    ("immune-response", "Immune response", 4, "Each regime produces what the next one consumes",
     "The heart shows how the regimes follow each other. An immune response shows what each one does.",
     "An immune response as four types of system in one order: capacitor, factory, reactor, homeostat. Each with the relation that turns it."),
    ("star", "Massive star", 5, "A star lasts for as long as its ash can become fuel",
     "A round needs a return. In a star the return can be followed until it fails.",
     "The core of a star read with hold and cross: contraction loads until the ash ignites, and every star ends with a load that does not reach that threshold."),
    ("star-generations", "Star generations", 6, "Each round is built on the one that closed",
     "When the last round of a star has closed, what it made is still there.",
     "Recursion read in one line of stars: what a closed round leaves is what the next is built on, so each generation passed is a level."),
    ("living-cell", "Five conditions", 7, "Five conditions, each resting on the one below",
     "When one round rests on another, it matters where a stopped one is restored.",
     "Identity, other, occurrence, closure, recursion: what has to be in place before a round can run, with systems that stop at each."),
]
purl = lambda slug: f"/theory/{slug}/" if slug else "/"
DESC.update({purl(p[0]): p[5] for p in PIECES[1:]})


def still(slug):
    return f'<img src="/stills/{slug or "bamboo"}.png" alt="" width="360" height="360" loading="lazy">'


def next_piece(i):
    """The way on from piece i: one line, and the opening of the next piece."""
    if i + 1 < len(PIECES):
        slug, _, _, ask, lead, _ = PIECES[i + 1]
        return f'<nav class="next" aria-label="Next"><p>{lead}</p><a href="{purl(slug)}">{ask} →</a></nav>'
    return '<nav class="next" aria-label="Next"><p>The theory connects the six.</p><a href="/theory/">How a persistor works, in eight steps →</a></nav>'


def plate(current=None):
    """All six as one plate of small drawings."""
    return '<ul class="plate">' + "".join(
        f'<li><span aria-current="page">{still(p[0])}{p[1]}</span></li>' if i == current else
        f'<li><a href="{purl(p[0])}">{still(p[0])}{p[1]}</a></li>' for i, p in enumerate(PIECES)) + "</ul>"


def piece_pages(toc):
    names = dict(toc)
    for i, (slug, name, step, ask, _, desc) in enumerate(PIECES):
        if not slug:
            continue
        body = (HERE / f"pieces/{slug}.html").read_text(encoding="utf-8")
        body = re.sub(r"<!-- fig:(\w+) -->", lambda m: FIGURES[m.group(1)](), body)
        body, _, script = body.partition("<script>")
        head = body.rstrip().removesuffix("</div>\n</div>\n</div>")
        rule = f'<p class="rulelink"><a href="/theory/#s{step}">In the theory: {html.escape(names[step][0].lower() + names[step][1:])} →</a></p>'
        script = f'<script src="/feel.js"></script><script>{script}' if script else ""
        main = (f'<link rel="stylesheet" href="/feel.css"><div class="piece">{head}{rule}</div></div></div>'
                f'{next_piece(i)}{plate(i)}</div>{script}')
        write(purl(slug), page(purl(slug), name, desc, main))


def jsonld(url, full, desc, kind="WebPage"):
    web = {"@type": kind, "@id": f"{SITE}{url}#page", "url": f"{SITE}{url}", "name": full, "description": desc,
           "isPartOf": {"@id": f"{SITE}/#website"}, "inLanguage": "en", "author": {"@id": f"{SITE}/about/#author"},
           "about": {"@id": f"https://doi.org/{DOI}"}, "license": "https://creativecommons.org/licenses/by/4.0/",
           "primaryImageOfPage": {"@type": "ImageObject", "url": OG_IMAGE}}
    if kind == "ProfilePage":
        web["mainEntity"] = {"@id": f"{SITE}/about/#author"}
    data = {"@context": "https://schema.org", "@graph": [web, WEBSITE, PERSON, PAPER]}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def page(url, title, desc, main, script="", full=None, kind="WebPage", index=True):
    nav = "".join(f'<a href="{u}" aria-label="{l}"{" aria-current=\"page\"" if url == u else " aria-current=\"true\"" if url.startswith(u) else ""}><span class="nl">{l}</span><span class="ns" aria-hidden="true">{sh}</span></a>' for u, l, sh in NAV)
    full = full or f"{title} · Persistence Dynamics"
    if index:
        meta = f"""<link rel="canonical" href="{SITE}{url}">
<meta name="author" content="{AUTHOR}">
<meta property="og:type" content="{'website' if url == '/' else 'article'}">
<meta property="og:site_name" content="Persistence Dynamics">
<meta property="og:locale" content="en_GB">
<meta property="og:title" content="{html.escape(full)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{SITE}{url}">
<meta property="og:image" content="{OG_IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{html.escape(OG_ALT)}">
<meta name="twitter:card" content="summary_large_image">
{jsonld(url, full, desc, kind)}"""
    else:
        meta = '<meta name="robots" content="noindex">'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full)}</title>
<meta name="description" content="{html.escape(desc)}">
{meta}
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="/style.css">
</head>
<body>
{BAR}
<div class="wrap">
<header class="head">
<a class="mark" href="/">Persistence Dynamics</a>
<nav aria-label="Main">{nav}</nav>
</header>
<main>
{main}
</main>
<footer class="foot"><div class="row"><div></div><div class="note">{CITE}</div><div></div></div></footer>
</div>
{script}
</body>
</html>
"""


class Counter:
    def __init__(self):
        self.n = 0

    def next(self):
        self.n += 1
        return self.n


def render(md_text, src, figs, live=False):
    htm = markdown.markdown(md_text, extensions=["tables", "sane_lists"])
    def figure(name):
        if live and name in ("waves", "phase"):
            return FIGS[name](figs.next(), interactive=True)
        return FIGS[name](figs.next())
    htm = re.sub(r"<!-- fig:(\w+) -->", lambda m: figure(m.group(1)), htm)
    htm = re.sub(r"<!-- eq: (.*?) -->", lambda m: f'<div class="math">{m.group(1)}</div>', htm, flags=re.S)
    htm = re.sub(r"<p>(<figure.*?</figure>)</p>", r"\1", htm, flags=re.S)
    htm = re.sub(r"<p>(<div class=\"math\">.*?</div>)</p>", r"\1", htm, flags=re.S)
    htm = htm.replace("<table>", '<div class="tablewrap"><table>').replace("</table>", "</table></div>")
    base = (ROOT / src).parent

    def fix(m):
        href = m.group(1)
        if re.match(r"^(https?:|#|/)", href):
            return m.group(0)
        rel = (base / href.split("#")[0]).resolve().relative_to(ROOT).as_posix()
        return f'href="{LINKS.get(rel, "/")}"'
    return re.sub(r'href="([^"]+)"', fix, htm)


def split_title(text):
    m = re.match(r"\s*#\s+(.+?)\n(.*)", text, flags=re.S)
    return m.group(1).strip(), m.group(2)


def write(url, text):
    path = OUT / "index.html" if url == "/" else OUT / url.strip("/") / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def theory_page():
    figs, sections, toc = Counter(), [], []
    for i, s in enumerate(THEORY, 1):
        title, rest = split_title((ROOT / f"theory/{s}.md").read_text())
        body = render(rest, f"theory/{s}.md", figs, live=True)
        body = re.sub(r"<h2>(.*?)</h2>", r'<h3 class="sub">\1</h3>', body)
        body = body.replace(f'href="{SITE}/', 'href="/')
        body += "".join(f'<a class="see" href="{purl(p[0])}">{still(p[0])}<span><b>{p[3]}</b><i>{p[1]}</i></span></a>' for p in PIECES if p[2] == i)
        toc.append((i, title))
        sections.append(f'<section id="s{i}"><h2 data-num="{i}">{html.escape(title)}</h2>{body}</section>')
    side = "".join(f'<li><span>{i}</span><a href="#s{i}">{html.escape(t)}</a></li>' for i, t in toc)
    main = f"""<article class="page row">
<div></div>
<div class="body">
<h1>The theory</h1>
<p class="lede" style="margin-top:0">How a persistor works, in eight steps. Each answers one question and builds on the one before: what a persisting system does, what phases that gives, why they come in one order, why the cycle closes, how each cycle builds on the last, what has to be in place, and how the theory could be shown wrong.</p>
{''.join(sections)}
<nav class="pager"><a href="/persistor/">← The persistor</a><a href="/lineage/">What came before →</a></nav>
</div>
<aside class="side"><div class="sticky"><p class="sc muted" style="margin:0">Contents</p><ol>{side}</ol></div></aside>
</article>"""
    write("/theory/", page("/theory/", "The theory", DESC["/theory/"], main, SYNC))
    return toc


def doc(src, url, prev=None, nxt=None, kind="WebPage"):
    title, rest = split_title((ROOT / src).read_text())
    body = render(rest, src, Counter())
    body = re.sub(r"<h2>(.*?)</h2>", r'</section><section><h2>\1</h2>', body)
    body = f"<section>{body}</section>"
    p = f'<a href="{prev[0]}">← {prev[1]}</a>' if prev else "<span></span>"
    n = f'<a href="{nxt[0]}">{nxt[1]} →</a>' if nxt else "<span></span>"
    main = f"""<article class="page row">
<div></div>
<div class="body">
<h1>{html.escape(title)}</h1>
{body}
<nav class="pager">{p}{n}</nav>
</div>
<div></div>
</article>"""
    write(url, page(url, title, DESC[url], main, kind=kind))


SYNC = """<script>
(function(){
var w=document.querySelector('svg.waves'),p=document.querySelector('svg.phase');if(!w||!p)return;
var cur=w.querySelector('.cursor'),dh=w.querySelector('.dot-h'),dc=w.querySelector('.dot-c'),dp=p.querySelector('.dot-p');
var names=[].slice.call(document.querySelectorAll('.rname'));
function H(a){return(1+Math.cos(a*Math.PI/180))/2}function C(a){return(1+Math.sin(a*Math.PI/180))/2}
function draw(a){var x=70+670*a/360;cur.setAttribute('x1',x);cur.setAttribute('x2',x);
dh.setAttribute('cx',x);dh.setAttribute('cy',218-170*H(a));dc.setAttribute('cx',x);dc.setAttribute('cy',218-170*C(a));
dp.setAttribute('cx',100+(1-H(a))*320);dp.setAttribute('cy',80+(1-C(a))*320);
var r=Math.floor(a/90)%4;names.forEach(function(n){n.classList.toggle('on',+n.getAttribute('data-i')===r)})}
if(matchMedia('(prefers-reduced-motion: reduce)').matches){draw(45);return}
var t0=null;function step(t){if(t0===null)t0=t;draw(((t-t0)/16000*360)%360);requestAnimationFrame(step)}requestAnimationFrame(step);
})();
</script>"""

REGS = [("Potentiality", "var(--pot)", "hold active · cross active"),
        ("Construction", "var(--con)", "hold latent · cross active"),
        ("Encounter", "var(--enc)", "hold latent · cross latent"),
        ("Conservation", "var(--cons)", "hold active · cross latent")]

EXAMPLES = [
    ("An immune response", "over days to weeks", [
        "A lymph node gathers antigen until it crosses the threshold for priming T-cells.",
        "One T-cell clone is selected and expands into an army of the same specificity.",
        "The T-cells meet the tumour at many sites at once. Nothing is held back and nothing more is reached for: the meeting is the work.",
        "The tumour is cleared. A memory population is kept; the rest is released. Memory is the starting material of the next response."]),
    ("A neuron", "in a few milliseconds", [
        "The membrane charges as inputs arrive, until it reaches the firing threshold.",
        "The neuron fires. One spike is built and travels down the axon.",
        "Transmitter meets receptors at many synapses at once.",
        "During the refractory period the neuron restores its resting state and cannot fire. Then it charges again."]),
]


def section(title, inner, first=False):
    pad = "padding-top:96px" if first else "padding-top:64px"
    wrap_open = "" if first else '<section class="rule">'
    wrap_close = "" if first else "</section>"
    return f"""{wrap_open}<div class="row sec" style="{pad}"><div></div><div>{f'<h2 class="h2">{title}</h2>' if title else ''}{inner}</div><div></div></div>{wrap_close}"""


TIPPER = (HERE / "tipper.html").read_text(encoding="utf-8")


def home(toc):
    heads = "".join(f'<div class="cy-h" style="border-color:{c}"><span class="cy-n">{n}</span><span class="cy-b">{b}</span></div>' for n, c, b in REGS)
    grids = ""
    for name, span, steps in EXAMPLES:
        cells = "".join(f'<div class="cy-c" style="border-color:{c}"><span class="cy-n cy-m">{n}</span>{t}</div>' for (n, c, _), t in zip(REGS, steps))
        grids += f'<p class="cy-t"><b>{name}</b>, {span}</p><div class="cycle">{cells}</div>'
    knocks_fig = FIGS["knocks"](1)
    square_fig = FIGS["square"](2)
    yields_fig = FIGS["yields"](3)
    main = f"""<section class="home-top" style="padding-top:52px">
<p class="lede" style="margin:0 0 6px">Everything is impermanent.</p>
<h1 class="thesis">Persistence is not stillness.<br>Persistence is change, organised.</h1>
<p style="margin:12px 0 0;font-size:15px;color:#6B655B">From <i>Riding Change</i>, by Raimo van der Klein.</p>
{TIPPER}
{next_piece(0)}
</section>
<section class="sec row">
<div></div>
<div>
<p class="lede" style="margin-top:0">A cell, a flame, an immune response, a team: each keeps its shape while the world around it runs down. Erwin Schrödinger asked how in 1944. Ilya Prigogine and then Humberto Maturana and Francisco Varela showed which kinds of system can do it. None of them described the cycle that runs inside such a system. Persistence Dynamics does.</p>
</div>
<div></div>
</section>
{section("Why anything lasts", f'''<p style="font-style:italic;margin:0 0 4px">“When a series of changes has run all its course, another change ensues. When it obtains free course, it will continue long.”</p>
<p class="note" style="margin:0 0 28px">The Book of Changes, the I Ching, Great Appendix, in James Legge’s translation. 窮則變，變則通，通則久. It is the main inspiration for Persistence Dynamics.</p>
<p class="big">Everything passes. Most things run out. A few return before they do, and those are the things we still see.</p>
<p>Nobody designed them. The world knocks things about, from both sides, without warning: a flood, a frost, a bad week. A store that takes no notice of how full it is drifts with the knocks until it runs dry or spills over. One that lets more go when it is full, and takes more in when it is low, rides them out.</p>
{knocks_fig}
<p>That answer is the first rule of the theory. <b>Cross follows hold</b>: what a thing lets go of follows what it keeps.</p>
<p>Then the pieces. Water comes in drops, food in bites, people one at a time. A thing made of pieces has only so many states, so a thing that keeps going must come back to where it was. Lasting turns into a round.</p>
<p>Sometimes you cannot see the round. A flame looks still. It is a crowd of small rounds, each catching and burning out, out of step with the rest. Sometimes the thing goes round itself, because it cannot stop halfway. The bamboo is never half tipped.</p>
<p>Every round closes the same way: something comes back to what let go, if only a signal. A cup of coffee cooling on the table spends its heat, and nothing comes back. It just runs out. A flame spends too, but its heat lights the next bit of fuel, and without that heat the next bit would not burn.</p>
<p class="big">All dissipative systems spend. Persistors are the ones where something returns.</p>
<p>Dissipative is the physicists’ word for anything kept going by what flows through it, the coffee and the flame alike. Ilya Prigogine showed how such systems can build order. Which of them keep themselves going is the question here.</p>
<p>The bamboo also keeps its own time. Nobody tells it when to tip. It loads until it is full enough, lets go, and loads again. A faster trickle gives a quicker beat. That loading and letting go is a capacitor, and it is where a persistor’s rhythm comes from: no clock outside it sets the beat.</p>
<p>What hardly passes needs none of this. A proton has sat unchanged for the age of the universe. The theory is about everything else.</p>
<p class="note">How exact this is. The first step is proven and checked by computer: whatever stays in a finite room under every run of knocks has a cross, the net flow out, that answers its hold. It says that cross must answer, not how strongly or how late. The round needs things to come in pieces. That a round closes with a return is the theory’s definition of a round, and that such returns keep systems going is known as feedback and autocatalysis. A round of the thing itself needs that it cannot rest in the middle. Each step is known on its own, and the rest of the theory does not follow from them. <a href="/theory/#s1">The derivation and its limits</a></p>''')}
{section("What lasts is made of persistors", '''<p class="big">If it is still here while its parts move on, something in it is going round.</p>
<p>A cell, an immune response, a team: each keeps its shape by running one cycle that creates the structure for the next. That cycle is the <b>persistor</b>, the unit of the theory. Everything that outlasts its own passing is a persistor, or is made of them. Persistors sit inside persistors, from a molecule to an institution. It is a large claim, and the theory is built so that it can be tested and could fail.</p>
<p>A persistor keeps two things: its material, and the form that material has. Material handed on is gone. Form can be handed on and still be kept. A cook who gives away a meal no longer has it; a cook who gives away the recipe still does.</p>
<p><a href="/persistor/">The persistor →</a></p>
</div><div></div></div><div class="row"><div></div><div style="grid-column:2/-1">''' + plate() + '''</div></div><div class="row"><div></div><div>''')}
{section("Cross follows hold", f'''<p class="big">A persistor does two things. It <b>holds</b>: it keeps what it has gathered. It <b>crosses</b>: it reaches beyond itself to engage something else. The two are not independent switches. Cross follows hold, and spends it.</p>
<p>At any moment each operation is either active or latent, and each acts on the other. While hold is active, it raises cross. While cross is active, it empties hold. While hold is latent, cross fades. While cross is latent, hold refills. Hold feeds cross and cross consumes hold. That opposition is what keeps a persistor turning, and it is the dynamic in Persistence Dynamics.</p>
<p>In every regime two of these relations are at work, and one of the two operations is being pushed across its midline. No regime is a place to rest. The middle is: hold and cross both level, loss and refill in balance. A persistor goes round itself only when it cannot settle there, as the bamboo cannot. Otherwise its rounds run one level down.</p>''')}
{section("Four regimes, one order", f'''<p>Two operations, each active or latent, give four combinations: the four <b>regimes</b>. A persistor always runs through them in the same order. Here is the same cycle in two systems that run at very different speeds.</p>
</div><div></div></div><div class="row"><div></div><div class="cywrap">{grids}<p class="note" style="margin-top:6px">Encounter, with both operations latent, is not idle: the system is no longer gathering or building, because it is in contact. Between each regime and the next is a threshold: one operation turns at its extreme, a capacitor firing, and the other switches. Potentiality is the loading regime, and its threshold fires when cross turns at its peak, which opens Construction. The four turning points are points of no return: the operation that has just switched cannot switch back, because the one that pushed it is still on the same side of its midline. After Conservation the round closes, and what it releases becomes the material of the next Potentiality.</p></div><div></div></div><div class="row"><div></div><div>
<p style="margin-top:24px"><a href="/theory/">How it works, step by step →</a></p>''')}
{section("Why this order and no other", f'''<p class="big">The order of the regimes is not observed and then named. It follows from the two operations.</p>
<p>Write each regime as two bits, hold first and cross second, with 1 for active and 0 for latent, and the four regimes become the corners of a square. The four relations decide every step. In Potentiality only hold is being pushed across its midline, so the next regime is Construction. From Construction only cross can switch, then hold again, then cross. No other step is open, and no step switches both operations at once. This holds however slowly each operation answers the other.</p>
{square_fig}
<p>What a cycle produces is the area its loop encloses on this square. Going once round, one switch at a time, encloses all of it. A shortcut across the diagonal, where both operations switch at once, skips a regime and encloses half. An order that crosses its own path encloses nothing, and the same loop run backwards consumes what the forward loop produces. Of the six orders that visit all four regimes, only one produces the full amount.</p>
{yields_fig}
<p>The loop runs this way round because cross follows hold. Run backwards, hold would have to follow cross. When each operation answers the other in proportion and nothing is lost, the relations give two waves of the same period, cross a quarter of a period behind hold.</p>
<p>A second argument, independent of the first, gives the same order. Each regime produces what the next one consumes. Potentiality gathers the material that Construction builds from. Construction delivers the forms that Encounter brings into contact. Encounter leaves the outcomes that Conservation keeps, and Conservation releases the material the next Potentiality gathers.</p>
<p>These are derivations, small calculations on the two operations, not measurements. Any two quantities that rise and fall a quarter turn apart pass through four regimes in this order, so seeing four regimes is not evidence on its own. What a measurement can test is the direction, and only when hold and cross are assigned by a rule written down before the data is read. Swap the two labels and the loop runs the other way.</p>
<p><a href="/theory/#s4">Why this order, in full →</a></p>''')}
{section("What it is for", '''<p class="big">Its first use is reading where a system is stuck. Because the order is fixed, a system that stops running stops at a particular threshold. First fix the level you read it at, because every regime holds a faster cycle one level down, and a reading that changes level can make anything fit. Then you can ask which regime it is in, which threshold it cannot cross, and what has to be in place underneath before it can.</p>
<p>That reading works the same way in a cell, a team or a market, which gives it two further uses.</p>
<ol class="steps">
<li><span>1</span><div><b>One vocabulary across fields.</b> A finding in one field gets a form that can be read in another.</div></li>
<li><span>2</span><div><b>A theory that can fail.</b> Each rule names what would break it. A thing that keeps going round while every return to its hold is withheld would break the rule for a round. A system in which cross switches on while hold is latent, at one level, would break cross follows hold. A transition that switches both at once would break the order. <a href="/theory/#s8">How it could be wrong</a></div></li>
</ol>''')}
{section("Who", '''<p>Persistence Dynamics is developed by Raimo van der Klein at <a href="https://encounter.bio">Encounter</a>, which applies it to cancer. It was first published as a preprint on <a href="https://doi.org/10.5281/zenodo.20415561">Zenodo</a> in May 2026. It builds on a line of thinkers from the I Ching to C. S. Holling: <a href="/lineage/">what came before</a>.</p>
<p><a href="/about/">About the author and the paper →</a></p>''')}"""
    write("/", page("/", "Persistence Dynamics", DESC["/"], main,
                    full="Persistence Dynamics: The Internal Geometry of Dissipative-Autopoietic Systems"))

# Each page and the files it is built from, for the sitemap's lastmod.
SOURCES = {"/": ["site/build.py", "site/figures.py", "site/tipper.html"], "/persistor/": ["persistor/README.md"],
           "/theory/": [f"theory/{s}.md" for s in THEORY] + ["site/figures.py"],
           "/lineage/": ["theory/08-what-came-before.md"], "/about/": ["about/README.md"]}
SOURCES.update({purl(p[0]): [f"site/pieces/{p[0]}.html", "site/piece_figures.py", "site/feel.js", "site/feel.css"] for p in PIECES[1:]})


def lastmod(paths):
    """Date of the last commit that touched any of the page's sources (needs full git history)."""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", *paths], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        out = ""
    return out or __import__("datetime").date.today().isoformat()


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    toc = theory_page()
    home(toc)
    piece_pages(toc)
    doc("persistor/README.md", "/persistor/", prev=("/", "Home"), nxt=("/theory/", "How it works: the theory"))
    doc("theory/08-what-came-before.md", "/lineage/", prev=("/theory/", "The theory"), nxt=("/about/", "About"))
    doc("about/README.md", "/about/", prev=("/lineage/", "What came before"), nxt=("/persistor/", "Start with the persistor"), kind="ProfilePage")
    shutil.copy(HERE / "style.css", OUT / "style.css")
    shutil.copy(HERE / "feel.css", OUT / "feel.css")
    shutil.copy(HERE / "feel.js", OUT / "feel.js")
    shutil.copytree(HERE / "stills", OUT / "stills")
    shutil.copy(HERE / "favicon.svg", OUT / "favicon.svg")
    (OUT / "CNAME").write_text("persistencedynamics.com\n")
    shutil.copy(HERE / "og.png", OUT / "og.png")
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{lastmod(src)}</lastmod></url>\n"
                                               for u, src in SOURCES.items()) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    (OUT / "llms.txt").write_text(
        "# Persistence Dynamics\n\n> A theory of what makes things last. Two operations (hold, cross), each active or latent, give four regimes "
        "(Potentiality, Construction, Encounter, Conservation) in one forced order. The unit is the persistor, "
        "a holon in Koestler's sense: one cycle that creates the structure for the next. Every closed cycle is one part of a larger one.\n\n"
        f"- [The persistor]({SITE}/persistor/): the unit of the theory; everything that outlasts its own passing is a persistor, or is made of them\n- [The theory]({SITE}/theory/): how a persistor works, in eight steps, and how it could be wrong\n"
        + "".join(f"- [{p[1]}]({SITE}{purl(p[0])}): {p[5]}\n" for p in PIECES[1:]) +
        f"- [What came before]({SITE}/lineage/): the traditions the theory builds on\n- [About]({SITE}/about/): Raimo van der Klein, Encounter, and the paper (Zenodo, doi:10.5281/zenodo.20415561)\n")
    (OUT / "404.html").write_text(page("/404/", "Not found", "Page not found.", index=False, main=
        '<section class="sec row"><div></div><div><h1 class="thesis">This page does not persist.</h1>'
        '<p class="lede"><a href="/">Back to the start</a></p></div><div></div></section>'))
    print(f"built {OUT}")


if __name__ == "__main__":
    main()
