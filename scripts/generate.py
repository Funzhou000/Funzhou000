#!/usr/bin/env python3
"""Generate light/dark botanical SVG profile assets and README.md for Funzhou000.

Usage:
  python3 scripts/generate.py dist                # Generate SVGs into dist/
  python3 scripts/generate.py --readme BASE_URL   # Rewrite README.md pinned to BASE_URL

CI publishes dist/ to the orphan `output` branch, then rewrites README.md with
BASE_URL pinned to that exact commit SHA so GitHub Camo never serves stale images.
Edit the configuration constants below and push to `main` to refresh automatically.
"""
import json
import math
import os
import subprocess
import sys
from xml.sax.saxutils import escape

# ---------------------------------------------------------------- configuration
OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "Funzhou000")
ASSET_BASE = f"https://raw.githubusercontent.com/{OWNER}/{OWNER}/output"

DISPLAY_NAME = "Li Fangzhou"
SUBTITLE = "Java Backend & AI Infra · CS '28"
EPIGRAPH = (
    "Focused on high-concurrency backend systems, distributed consistency, "
    "and LLM / MCP infrastructure."
)
CORE_STACK = (
    "Java 21 · Spring Boot · Redis / Lua · MySQL · Redisson · "
    "JUC · async-profiler · LLM / MCP"
)
EMAIL = "lifunzhou@gmail.com"

SERIF = (
    "'Iowan Old Style','Baskerville','Palatino Linotype',Palatino,"
    "'Book Antiqua',Georgia,'Times New Roman',serif"
)

THEMES = {
    "light": dict(
        ink="#2F3A30",
        muted="#6C7768",
        rule="#E3E2D8",
        frame="#B9C4AE",
        paper="#FBF7F1",
        accent="#B4566A",
        stem="#7C946F",
        leaf="#8FAA80",
        leaf2="#6F8D62",
        petal="#EAA9B6",
        petal2="#F6D3DA",
        heart="#D8A443",
    ),
    "dark": dict(
        ink="#ECE8DF",
        muted="#A6AFA0",
        rule="#29312A",
        frame="#4D5D49",
        paper="#131813",
        accent="#E28EA1",
        stem="#6F8F64",
        leaf="#7FA272",
        leaf2="#5E8455",
        petal="#D6899B",
        petal2="#B4687B",
        heart="#E1B456",
    ),
}

PROJECTS = [
    dict(
        slug="redisson",
        name="Redisson",
        role="Contributor",
        repo="redisson/redisson",
        url="https://github.com/redisson/redisson/pull/7448",
        desc="Fixed RMapCache RedisReadonlyException on read-only replicas, with Testcontainers tests.",
        badge="PR #7448 · Merged",
        track_prs=True,
    ),
    dict(
        slug="langchain4j",
        name="LangChain4j",
        role="Contributor",
        repo="langchain4j/langchain4j",
        url="https://github.com/langchain4j/langchain4j/pull/7565",
        desc="Propagated IOException in MCP JsonRpcIoHandler.submit, fixing silent transport failures.",
        badge="PR #7565 · Merged",
        track_prs=True,
    ),
    dict(
        slug="shorter-url",
        name="Shorter-URL",
        role="Author",
        repo=f"{OWNER}/Shorter-URL",
        url=f"https://github.com/{OWNER}/Shorter-URL",
        desc="Redis+Lua segment IDs, Filter-on-Miss Bloom & async-profiler (8.99M zero-loss clicks).",
        badge="87.0k RPS · P99 -74%",
        track_prs=False,
    ),
    # Uncomment after pushing docs/rfc/001-quota-billing.md (or commits) to Funzhou000/bella-openapi:
    # dict(
    #     slug="bella-openapi",
    #     name="Bella OpenAPI (Fork)",
    #     role="Active Work",
    #     repo=f"{OWNER}/bella-openapi",
    #     url=f"https://github.com/{OWNER}/bella-openapi/blob/main/docs/rfc/001-quota-billing.md",
    #     desc="Quota & billing consistency — RFC-001: Redis Lua atomic freeze, Stream & MySQL ledger.",
    #     badge="RFC-001 · AI Gateway",
    #     track_prs=False,
    # ),
]

PARTICULARS = [
    ("SEEKING", "Backend & AI Infra Intern"),
    ("AVAILABILITY", "Immediate · Long-term"),
    ("CORRESPONDENCE", EMAIL),
]

W = 960
NUMERALS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]


# ---------------------------------------------------------------- primitives
def svg(h, body, title, style=""):
    style_tag = f"<style>{style}</style>" if style else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" '
        f'viewBox="0 0 {W} {h}" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title>{style_tag}{body}</svg>\n"
    )


def text(x, y, s, size, fill, italic=False, spacing=0, anchor="middle", weight=400, extra=""):
    st = ' font-style="italic"' if italic else ""
    ex = f" {extra}" if extra else ""
    return (
        f'<text x="{x}" y="{y}" font-family="{SERIF}" font-size="{size}" font-weight="{weight}"'
        f'{st} letter-spacing="{spacing}" fill="{fill}" text-anchor="{anchor}"{ex}>'
        f"{escape(s)}</text>"
    )


def serif_w(s, size):
    w = 0.0
    for ch in s:
        if ch == " ":
            w += 0.26
        elif ch in "-.,ilIjtf'":
            w += 0.30
        elif ch in "mwMW":
            w += 0.85
        elif ch.isupper():
            w += 0.72
        else:
            w += 0.54
    return w * size


def caps_w(s, size, spacing):
    return len(s) * (size * 0.74 + spacing)


def f2(v):
    return f"{v:.1f}"


# ---------------------------------------------------------------- botanicals
def flower(x, y, r, t, petals=5, rot=0, cls="bloom", delay=0.0):
    """Five-petal blossom: outer petals, lighter inner petals, golden heart."""
    outer = "".join(
        f'<ellipse cx="0" cy="{f2(-r * 0.52)}" rx="{f2(r * 0.38)}" ry="{f2(r * 0.56)}" '
        f'fill="{t["petal"]}" transform="rotate({k * 360 / petals:.1f})"/>'
        for k in range(petals)
    )
    inner = "".join(
        f'<ellipse cx="0" cy="{f2(-r * 0.32)}" rx="{f2(r * 0.17)}" ry="{f2(r * 0.30)}" '
        f'fill="{t["petal2"]}" transform="rotate({k * 360 / petals + 36:.1f})"/>'
        for k in range(petals)
    )
    dots = "".join(
        f'<circle cx="{f2(math.cos(a) * r * 0.30)}" cy="{f2(math.sin(a) * r * 0.30)}" '
        f'r="{f2(max(r * 0.05, 0.7))}" fill="{t["heart"]}"/>'
        for a in (k * 2 * math.pi / 8 for k in range(8))
    )
    style = f' style="animation-delay:{delay:.2f}s"' if cls else ""
    c = f' class="{cls}"' if cls else ""
    return (
        f'<g transform="translate({f2(x)} {f2(y)}) rotate({rot})"><g{c}{style}>'
        f'{outer}{inner}<circle r="{f2(r * 0.20)}" fill="{t["heart"]}"/>{dots}</g></g>'
    )


def leaf(x, y, length, angle, t, dark=False):
    fill = t["leaf2"] if dark else t["leaf"]
    L = length
    return (
        f'<g transform="translate({f2(x)} {f2(y)}) rotate({angle:.1f})">'
        f'<path d="M0 0 Q{f2(L * 0.42)} {f2(-L * 0.34)} {f2(L)} 0 Q{f2(L * 0.42)} {f2(L * 0.34)} 0 0Z" fill="{fill}"/>'
        f'<path d="M{f2(L * 0.08)} 0 L{f2(L * 0.82)} 0" stroke="{t["paper"]}" stroke-opacity=".45" stroke-width=".8"/>'
        f"</g>"
    )


def bud(x, y, angle, size, t):
    s = size
    return (
        f'<g transform="translate({f2(x)} {f2(y)}) rotate({angle:.1f})">'
        f'<path d="M0 0 C{f2(s * 0.5)} {f2(-s * 0.2)} {f2(s * 0.55)} {f2(-s * 0.9)} 0 {f2(-s * 1.25)} '
        f'C{f2(-s * 0.55)} {f2(-s * 0.9)} {f2(-s * 0.5)} {f2(-s * 0.2)} 0 0Z" fill="{t["petal"]}"/>'
        f'<path d="M0 0 C{f2(s * 0.4)} {f2(-s * 0.1)} {f2(s * 0.45)} {f2(-s * 0.45)} {f2(s * 0.2)} {f2(-s * 0.6)} '
        f'L0 {f2(-s * 0.3)} L{f2(-s * 0.2)} {f2(-s * 0.6)} C{f2(-s * 0.45)} {f2(-s * 0.45)} '
        f'{f2(-s * 0.4)} {f2(-s * 0.1)} 0 0Z" fill="{t["leaf2"]}"/></g>'
    )


def bez(p, u):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p
    m = 1 - u
    x = m**3 * x0 + 3 * m * m * u * x1 + 3 * m * u * u * x2 + u**3 * x3
    y = m**3 * y0 + 3 * m * m * u * y1 + 3 * m * u * u * y2 + u**3 * y3
    dx = 3 * m * m * (x1 - x0) + 6 * m * u * (x2 - x1) + 3 * u * u * (x3 - x2)
    dy = 3 * m * m * (y1 - y0) + 6 * m * u * (y2 - y1) + 3 * u * u * (y3 - y2)
    return x, y, math.degrees(math.atan2(dy, dx))


def sprig(t, delay=0.0):
    """A corner spray in local coordinates (origin at the corner, growing right and down)."""
    p = ((10, 168), (14, 96), (52, 38), (176, 14))
    d = (
        f'<path d="M{p[0][0]} {p[0][1]} C{p[1][0]} {p[1][1]} {p[2][0]} {p[2][1]} {p[3][0]} {p[3][1]}" '
        f'fill="none" stroke="{t["stem"]}" stroke-width="1.4" stroke-linecap="round"/>'
    )
    for i, u in enumerate((0.12, 0.26, 0.4, 0.55, 0.7, 0.84)):
        x, y, a = bez(p, u)
        side = 1 if i % 2 == 0 else -1
        d += leaf(x, y, 22 - i * 1.6, a + side * 52, t, dark=i % 3 == 1)
    x, y, a = bez(p, 0.47)
    fx, fy = x + 26, y + 22
    d += (
        f'<path d="M{f2(x)} {f2(y)} Q{f2(x + 6)} {f2(y + 18)} {f2(fx)} {f2(fy)}" fill="none" '
        f'stroke="{t["stem"]}" stroke-width="1.1"/>'
    )
    d += leaf(x + 12, y + 14, 14, 20, t, dark=True)
    d += flower(fx, fy, 19, t, rot=12, delay=delay + 0.2)
    x, y, a = bez(p, 0.2)
    d += flower(x + 2, y, 12, t, rot=-20, delay=delay + 0.5)
    x, y, a = bez(p, 0.78)
    d += flower(x + 4, y + 10, 10, t, rot=30, delay=delay + 0.8)
    x, y, a = bez(p, 1)
    d += bud(x + 2, y, a + 90, 11, t)
    return d


def ornament(cx, cy, half, t, cls=""):
    """A horizontal sprig: stems with leaves either side of a small blossom."""
    c = f' class="{cls}"' if cls else ""
    out = f"<g{c}>"
    for sgn in (-1, 1):
        out += (
            f'<line class="l" x1="{cx + sgn * 14}" y1="{cy}" x2="{cx + sgn * half}" y2="{cy}" '
            f'stroke="{t["stem"]}" stroke-width="1.1"/>'
        )
        for k, frac in enumerate((0.42, 0.72)):
            x = cx + sgn * half * frac
            up = -1 if k == 0 else 1
            ang = (180 if sgn < 0 else 0) + sgn * up * 38
            out += f'<g class="g">{leaf(x, cy, 13 - k * 2, ang, t, dark=k == 1)}</g>'
        out += f'<circle class="g" cx="{cx + sgn * half}" cy="{cy}" r="2" fill="{t["petal"]}"/>'
    out += f'<g class="g">{flower(cx, cy, 10, t, cls="")}</g></g>'
    return out


ANIM_CSS = """
.bloom{transform-box:fill-box;transform-origin:center;transform:scale(0);animation:bloom 1s ease-out forwards}
.draw .l{stroke-dasharray:140;stroke-dashoffset:140;animation:draw 1.6s .5s ease-out forwards}
.draw .g{opacity:0;animation:fade .8s 1.5s ease-out forwards}
.rise{opacity:0;animation:rise 1.1s .1s ease-out forwards}
.petal{transform-box:fill-box;transform-origin:center;opacity:0;animation:fall linear infinite}
@keyframes bloom{60%{transform:scale(1.08)}to{transform:scale(1)}}
@keyframes draw{to{stroke-dashoffset:0}}
@keyframes fade{to{opacity:1}}
@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@keyframes fall{0%{opacity:0;transform:translate(0,0) rotate(0)}12%{opacity:.75}
88%{opacity:.6}100%{opacity:0;transform:translate(70px,330px) rotate(300deg)}}
@media (prefers-reduced-motion:reduce){.bloom{animation:none;transform:none}
.draw .l,.draw .g,.rise{animation:none;opacity:1;stroke-dashoffset:0}.petal{display:none}}
"""

PETALS = [  # x, start y, duration, delay (negative = already falling on load)
    (96, -20, 13, -2),
    (190, -40, 16, -9),
    (262, -10, 14, -5),
    (640, -30, 15, -11),
    (728, -20, 12, -1),
    (812, -50, 17, -7),
    (884, -10, 13, -4),
    (420, -60, 19, -14),
]


# ---------------------------------------------------------------- sections
def header(t):
    H = 150
    cx = W / 2
    petals = "".join(
        f'<ellipse class="petal" cx="{x}" cy="{y}" rx="4" ry="6.5" fill="{t["petal"]}" '
        f'style="animation-duration:{d}s;animation-delay:{dl}s"/>'
        for x, y, d, dl in PETALS
    )
    body = (
        '<defs><clipPath id="c"><rect x="1" y="1" width="958" height="148" rx="6"/></clipPath></defs>'
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="6" fill="{t["paper"]}" stroke="{t["frame"]}"/>'
        f'<rect x="12" y="12" width="{W - 24}" height="{H - 24}" rx="3" fill="none" stroke="{t["frame"]}" stroke-width=".6"/>'
        '<g clip-path="url(#c)">'
        f'<g transform="translate(4 4) scale(.42)">{sprig(t, 0)}</g>'
        f'<g transform="translate({W - 4} {H - 4}) rotate(180) scale(.42)">{sprig(t, 0.4)}</g>'
        f'<g transform="translate({W - 4} 4) scale(-.42 .42)">{sprig(t, 0.8)}</g>'
        f'<g transform="translate(4 {H - 4}) scale(.42 -.42)">{sprig(t, 1.0)}</g>'
        f"{petals}</g>"
        '<g class="rise">'
        + text(cx, 74, DISPLAY_NAME, 52, t["ink"], spacing=0.5)
        + text(cx, 108, SUBTITLE, 19, t["muted"], True)
        + "</g>"
        + ornament(cx, 130, 100, t, "draw")
    )
    return svg(H, body, f"{DISPLAY_NAME} — {SUBTITLE}", ANIM_CSS)


def epigraph(t):
    H = 56
    css = (
        ".ep{opacity:0;animation:epfade .9s .25s ease-out forwards}"
        "@keyframes epfade{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}"
        "@media (prefers-reduced-motion:reduce){.ep{animation:none;opacity:1}}"
    )
    body = f'<g class="ep">{text(W / 2, 34, EPIGRAPH, 17.5, t["ink"], True)}</g>'
    return svg(H, body, f"Focus: {EPIGRAPH}", css)


def label(t, title, sub=None, sub_italic=True, sub_size=15, sub_spacing=0):
    H = 66 if sub else 42
    cx = W / 2
    size, sp = 12.5, 4.2
    tw = caps_w(title, size, sp)
    y = 26
    ly = y - 4.5
    body = ""
    for sgn in (-1, 1):
        x0, x1 = cx + sgn * (tw / 2 + 22), cx + sgn * (tw / 2 + 92)
        body += (
            f'<line x1="{f2(x0)}" y1="{ly}" x2="{f2(x1)}" y2="{ly}" stroke="{t["stem"]}" stroke-width="1"/>'
            + leaf(x1, ly, 12, (0 if sgn > 0 else 180) - 32, t)
            + leaf(x1 - sgn * 14, ly, 9, (0 if sgn > 0 else 180) + 36, t, dark=True)
        )
    body += text(cx, y, title, size, t["ink"], spacing=sp)
    if sub:
        body += text(cx, 54, sub, sub_size, t["muted"], italic=sub_italic, spacing=sub_spacing)
    return svg(H, body, f"{title.title()} — {sub}" if sub else title.title())


def merged_count(repo):
    try:
        out = subprocess.run(
            [
                "gh",
                "search",
                "prs",
                "--author",
                OWNER,
                "--repo",
                repo,
                "--merged",
                "--limit",
                "1000",
                "--json",
                "number",
            ],
            capture_output=True,
            text=True,
            timeout=60,
            check=True,
        ).stdout
        return len(json.loads(out))
    except Exception as e:  # offline, no gh, or rate limit: fall back to static badge
        print(f"count unavailable for {repo}: {e}", file=sys.stderr)
        return None


def entry(t, i, p, count, last):
    H = 64
    nx, tx, rx = 72, 104, W - 24
    title_size = 24
    role = p["role"].upper()
    role_sp, role_size = 3, 11.5
    title_end = tx + serif_w(p["name"], title_size) + 22
    lead_end = rx - caps_w(role, role_size, role_sp) - 14
    leader = ""
    if lead_end - title_end > 20:
        leader = (
            f'<line x1="{f2(title_end)}" y1="25" x2="{f2(lead_end)}" y2="25" stroke="{t["frame"]}" '
            f'stroke-width="1.4" stroke-dasharray="0.1 6" stroke-linecap="round"/>'
        )
    role_fill = t["accent"] if p["role"] in ("Committer", "Author") else t["muted"]
    body = (
        text(nx, 29, NUMERALS[i] + ".", 17, t["accent"], anchor="end")
        + text(tx, 29, p["name"], title_size, t["ink"], anchor="start")
        + leader
        + text(rx, 29, role, role_size, role_fill, spacing=role_sp, anchor="end")
        + text(tx, 51, p["desc"], 14.5, t["muted"], True, anchor="start")
    )
    badge = p.get("badge")
    if p.get("track_prs") and count and count > 1:
        badge = f"{count} merged pull requests"
    if badge:
        body += text(rx, 51, badge, 13, t["accent"], True, anchor="end")
    if not last:
        body += f'<line x1="{tx}" y1="{H - 0.5}" x2="{rx}" y2="{H - 0.5}" stroke="{t["rule"]}"/>'
    return svg(H, body, f'{NUMERALS[i]}. {p["name"]} — {p["role"]}: {p["desc"]}')


def particulars(t):
    H = 78
    col = W / len(PARTICULARS)
    body = (
        f'<line x1="0" y1="6" x2="{W}" y2="6" stroke="{t["frame"]}"/>'
        f'<line x1="0" y1="{H - 6}" x2="{W}" y2="{H - 6}" stroke="{t["frame"]}"/>'
    )
    for x, y, flip in ((0, 6, 1), (W, 6, -1), (0, H - 6, 1), (W, H - 6, -1)):
        body += leaf(x + flip * 4, y, 13, 0 if flip > 0 else 180, t)
    body += flower(W / 2, 6, 7, t, cls="") + flower(W / 2, H - 6, 7, t, cls="", rot=36)
    for i, (cap, main) in enumerate(PARTICULARS):
        cx = col * i + col / 2
        if i:
            body += f'<line x1="{col * i}" y1="22" x2="{col * i}" y2="{H - 22}" stroke="{t["rule"]}"/>'
        size = 21 if len(main) < 16 else (18.5 if len(main) < 22 else 17)
        body += (
            text(cx, 34, cap, 11, t["accent"], spacing=3.5)
            + text(cx, 59, main, size, t["ink"])
        )
    return svg(H, body, "Particulars: " + "; ".join(f"{c.title()}: {m}" for c, m in PARTICULARS))


def build_assets(out):
    os.makedirs(out, exist_ok=True)
    counts = [merged_count(p["repo"]) if p.get("track_prs") else None for p in PROJECTS]
    files = {}
    for th, t in THEMES.items():
        files[f"header-{th}.svg"] = header(t)
        files[f"epigraph-{th}.svg"] = epigraph(t)
        files[f"label-work-{th}.svg"] = label(t, "SELECTED WORK & OPEN SOURCE")
        for i, p in enumerate(PROJECTS):
            files[f'entry-{p["slug"]}-{th}.svg'] = entry(
                t, i, p, counts[i], i == len(PROJECTS) - 1
            )
        files[f"label-stack-{th}.svg"] = label(
            t,
            "CORE STACK & ACTIVITY",
            sub=CORE_STACK,
            sub_italic=False,
            sub_size=14.5,
            sub_spacing=0.35,
        )
        files[f"particulars-{th}.svg"] = particulars(t)
    for name, content in files.items():
        with open(os.path.join(out, name), "w", encoding="utf-8") as f:
            f.write(content)
    print(f"wrote {len(files)} files to {out}; merged PR counts: {counts}")


def build_readme(base):
    def pic(name, alt):
        return (
            f'<picture><source media="(prefers-color-scheme: dark)" srcset="{base}/{name}-dark.svg">'
            f'<img src="{base}/{name}-light.svg" width="100%" alt="{escape(alt)}"></picture>'
        )

    entries = "\n".join(
        f'<a href="{p["url"]}">{pic("entry-" + p["slug"], p["name"] + " — " + p["role"])}</a>'
        for p in PROJECTS
    )
    particulars_alt = " · ".join(f"{c.title()}: {m}" for c, m in PARTICULARS)
    readme = f"""<div align="center">

{pic("header", f"{DISPLAY_NAME} — {SUBTITLE}")}

{pic("epigraph", EPIGRAPH)}

{pic("label-work", "Selected work and open source")}
{entries}

{pic("label-stack", f"Core stack and activity — {CORE_STACK}")}
{pic("snake", "Contribution graph being eaten by a snake")}

<a href="mailto:{EMAIL}">{pic("particulars", particulars_alt)}</a>

</div>
"""
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme)
    print(f"wrote README.md (assets from {base})")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--readme"]:
        build_readme(sys.argv[2] if len(sys.argv) > 2 else ASSET_BASE)
    else:
        build_assets(sys.argv[1] if len(sys.argv) > 1 else "dist")
