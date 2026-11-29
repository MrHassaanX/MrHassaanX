#!/usr/bin/env python3
"""Builds assets/hero.svg, assets/terminal.svg and assets/divider.svg.

Run locally:  python scripts/build_assets.py
The GitHub Action in .github/workflows runs it every 12 hours so the terminal
shows live repo / star / follower counts.
"""
import base64, json, os, struct, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

USER, NAME = "MrHassaanX", "Mohammed Hassaan", "Mr.Stax"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
FALLBACK = dict(repos="-", stars="-", followers="-", uptime="-")  # used if the API is unreachable

BLUE, TEAL, GREEN = "#2AA5E0", "#19C9B5", "#2FBF71"
INK, PANEL, LINE, TEXT, MUTED = "#070C10", "#0C141A", "#1E2B33", "#E8F1F2", "#7E94A0"
SANS = "'Segoe UI Variable Display','Segoe UI','SF Pro Display',-apple-system,'Helvetica Neue',Arial,sans-serif"
MONO = "'SFMono-Regular','JetBrains Mono',Consolas,'Liberation Mono',Menlo,monospace"

_png = (OUT / "logo.png").read_bytes()
LOGO = base64.b64encode(_png).decode()
LW, LH = struct.unpack(">II", _png[16:24])
LOGO_MASK = base64.b64encode((OUT / "logo-mask.png").read_bytes()).decode()


def logo(cx, cy, h):
    w = h * LW / LH
    return f'<image href="data:image/png;base64,{LOGO}" x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w:.1f}" height="{h}"/>'


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def anim(attr, pts, T, mode="discrete"):
    kt = ";".join(f"{t / T:.4f}" for t, _ in pts)
    vs = ";".join(str(v) for _, v in pts)
    return (f'<animate attributeName="{attr}" calcMode="{mode}" dur="{T}s" repeatCount="indefinite" '
            f'keyTimes="{kt}" values="{vs}"/>')


# ---------------------------------------------------------------- stats
def api(path):
    h = {"Accept": "application/vnd.github+json"}
    if os.getenv("GITHUB_TOKEN"):
        h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com" + path, headers=h), timeout=15) as r:
        return json.load(r)


def stats():
    try:
        u = api(f"/users/{USER}")
        repos = api(f"/users/{USER}/repos?per_page=100&type=owner")
        days = (datetime.now(timezone.utc) - datetime.fromisoformat(u["created_at"].replace("Z", "+00:00"))).days
        y, d = divmod(days, 365)
        up = (f"{y} year{'s' * (y != 1)}, " if y else "") + f"{d} day{'s' * (d != 1)}"
        return dict(repos=str(u["public_repos"]), stars=str(sum(r["stargazers_count"] for r in repos)),
                    followers=str(u["followers"]), uptime=up)
    except Exception as e:  # offline, rate limited, etc.
        print("stats fallback:", e)
        return FALLBACK


# ---------------------------------------------------------------- terminal
T, HIDE, CW, FS = 19.5, 18.8, 9, 15
_n = 0


def show(a, b=HIDE):
    return anim("opacity", [(0, 0), (a, 1), (b, 0)], T)


def mono(x, y, s, fill, a, weight=400):
    return (f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{FS}" font-weight="{weight}" fill="{fill}" '
            f'textLength="{len(s) * CW}" lengthAdjust="spacing" opacity="0">{esc(s)}{show(a)}</text>')


def typed(x, y, s, a, per=0.09):
    global _n
    _n += 1
    pts = [(0, 0)] + [(a + i * per, i * CW) for i in range(1, len(s))] + [(a + len(s) * per, 999), (HIDE, 0)]
    return (f'<clipPath id="c{_n}"><rect x="{x}" y="{y - 17}" width="0" height="24">{anim("width", pts, T)}</rect></clipPath>'
            f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{FS}" fill="{TEXT}" textLength="{len(s) * CW}" '
            f'lengthAdjust="spacing" clip-path="url(#c{_n})">{esc(s)}</text>')


def anim_t(typ, pts, T, dur=None):
    kt = ";".join(f"{t / T:.4f}" for t, _ in pts)
    vs = ";".join(str(v) for _, v in pts)
    return (f'<animateTransform attributeName="transform" type="{typ}" calcMode="linear" dur="{T}s" '
            f'repeatCount="indefinite" keyTimes="{kt}" values="{vs}"/>')


def terminal_logo(cx, cy, h, a):
    """Logo intro: scan-line reveal + pop-in + ripple, then orbit ring, float, glow and a periodic shine."""
    w = h * LW / LH
    x0, y0 = cx - w / 2, cy - h / 2
    ripple_r = [(0, 30), (a + .5, 30), (a + 1.8, 150), (T, 150)]
    ripple_o = [(0, 0), (a + .5, .6), (a + 1.8, 0), (T, 0)]
    ring_o = [(0, 0), (a + .9, 0), (a + 1.7, .7), (T, .7)]
    orbit = f"M{cx - 112},{cy} a112,112 0 1,1 224,0 a112,112 0 1,1 -224,0"
    return f"""<g opacity="0">{show(a)}
<defs>
<clipPath id="rv"><rect x="{cx - 115}" y="{y0 - 14:.1f}" width="230" height="0">{anim("height", [(0, 0), (a, 0), (a + 1.0, h + 28), (HIDE, h + 28), (T, 0)], T, "linear")}</rect></clipPath>
<mask id="lm" maskUnits="userSpaceOnUse" x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h}"><image href="data:image/png;base64,{LOGO_MASK}" x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h}"/></mask>
<linearGradient id="rg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient>
<linearGradient id="bm"><stop offset="0" stop-color="{TEAL}" stop-opacity="0"/><stop offset=".5" stop-color="#C9FFF1"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></linearGradient>
<linearGradient id="sh"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".8"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
</defs>
<circle cx="{cx}" cy="{cy}" r="120" fill="url(#lg)">{anim("opacity", [(0, .55), (2.2, 1), (4.4, .55)], 4.4, "linear")}</circle>
<circle cx="{cx}" cy="{cy}" fill="none" stroke="{TEAL}" stroke-width="1.5" r="30" opacity="0">{anim("r", ripple_r, T, "linear")}{anim("opacity", ripple_o, T, "linear")}</circle>
<g opacity="0">{anim("opacity", ring_o, T, "linear")}
<circle cx="{cx}" cy="{cy}" r="112" fill="none" stroke="url(#rg)" stroke-width="1.5" stroke-dasharray="2 9" stroke-linecap="round"><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="36s" repeatCount="indefinite"/></circle>
<circle r="3.5" fill="{TEAL}"><animateMotion path="{orbit}" dur="7s" repeatCount="indefinite"/></circle>
</g>
<g clip-path="url(#rv)"><g transform="translate({cx} {cy})"><g>{anim_t("scale", [(0, .8), (a, .8), (a + .5, 1.06), (a + .85, 1), (HIDE, 1), (T, .8)], T)}
<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" dur="4.5s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/>
<g transform="translate({-cx} {-cy})">{logo(cx, cy, h)}
<g mask="url(#lm)"><g transform="translate(0 {y0:.1f}) skewX(-20) translate(0 {-y0:.1f})"><rect x="{x0 - 40:.1f}" y="{y0 - 10:.1f}" width="46" height="{h + 20}" fill="url(#sh)"><animateTransform attributeName="transform" type="translate" calcMode="linear" dur="4.5s" repeatCount="indefinite" keyTimes="0;.38;1" values="0 0;{w + 150:.0f} 0;{w + 150:.0f} 0"/></rect></g></g>
</g></g></g></g></g>
<rect x="{cx - 90}" y="{y0:.1f}" width="180" height="3" fill="url(#bm)" opacity="0">{anim("y", [(0, round(y0, 1)), (a, round(y0, 1)), (a + 1.0, round(y0 + h, 1)), (T, round(y0 + h, 1))], T, "linear")}{show(a, a + 1.05)}</rect>
</g>
"""


def terminal(st):
    X0, IX = 40, 310
    prompt = lambda y, a, cmd: (mono(X0, y, "mr.stax@github", TEAL, a, 700) + mono(X0 + 14 * CW, y, ":- ~", BLUE, a)
                                + mono(X0 + 18 * CW, y, "$", GREEN, a) + typed(X0 + 20 * CW, y, cmd, a + 0.3))
    o = [prompt(88, 0.4, "whoami"), mono(X0, 114, NAME + " (Mr.Stax)", TEXT, 1.9, 700), prompt(152, 2.6, "neofetch")]

    N0 = 4.0
    o.append(mono(IX, 190, "MrHassaanX", "url(#g)", N0, 700) + mono(IX + 10 * CW, 190, "@github.com", MUTED, N0))
    o.append(mono(IX, 212, "-" * 26, LINE, N0 + 0.2))
    rows = [("OS", "GitHub Profile"), ("Role", "Developer • Programmer • Gamer"), ("Learning", "Machine Learning"),
            ("Repos", st["repos"]), ("Stars", st["stars"]), ("Followers", st["followers"])]
    for i, (k, v) in enumerate(rows, start=2):
        a, y = N0 + 0.2 * i, 190 + 22 * i
        o.append(mono(IX, y, k + ":", TEAL, a, 700) + mono(IX + 11 * CW, y, v, TEXT, a))
    cols = [BLUE, "#22B6D0", TEAL, "#25C39A", GREEN, "#8FE3A8", TEXT]
    sw = "".join(f'<rect x="{IX + i * 34}" y="354" width="28" height="14" rx="4" fill="{c}"/>' for i, c in enumerate(cols))
    o.append(f'<g opacity="0">{show(N0 + 1.8)}{sw}</g>')

    o.append(terminal_logo(164, 272, 190, N0))

    o.append(prompt(412, 7.4, "uptime"))
    o.append(mono(X0, 438, st["uptime"], TEXT, 8.6, 700))
    o.append(mono(X0, 476, "mr.stax@github", TEAL, 9.4, 700) + mono(X0 + 14 * CW, 476, ":- ~", BLUE, 9.4)
             + mono(X0 + 18 * CW, 476, "$", GREEN, 9.4))
    o.append(f'<g opacity="0">{show(9.4)}<rect x="{X0 + 20 * CW}" y="462" width="{CW}" height="18" rx="1.5" fill="{TEAL}">'
             f'<animate attributeName="opacity" calcMode="discrete" dur="1.1s" repeatCount="indefinite" keyTimes="0;.55" values="1;0"/></rect></g>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 520" width="960" height="520" role="img" aria-label="Terminal: whoami, neofetch and uptime for {USER}">
<defs>
<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="{TEAL}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient>
<linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity=".7"/><stop offset=".5" stop-color="{LINE}"/><stop offset="1" stop-color="{GREEN}" stop-opacity=".7"/></linearGradient>
<radialGradient id="lg"><stop offset="0" stop-color="{TEAL}" stop-opacity=".30"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>
<radialGradient id="amb" cx=".88" cy=".1" r=".7"><stop offset="0" stop-color="{TEAL}" stop-opacity=".16"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>
</defs>
<rect x=".75" y=".75" width="958.5" height="518.5" rx="16" fill="{PANEL}" stroke="url(#bd)" stroke-width="1.5"/>
<rect x=".75" y=".75" width="958.5" height="518.5" rx="16" fill="url(#amb)"/>
<path d="M1 44.5H959" stroke="{LINE}"/>
<circle cx="28" cy="22" r="6" fill="#FF5F57"/><circle cx="48" cy="22" r="6" fill="#FEBC2E"/><circle cx="68" cy="22" r="6" fill="#28C840"/>
<text x="480" y="27" text-anchor="middle" font-family="{SANS}" font-size="13" fill="{MUTED}">stax - zsh</text>
{"".join(o)}
</svg>'''


# ---------------------------------------------------------------- hero
def rise(b, dy=12, d=.8):
    return (f'<animate attributeName="opacity" from="0" to="1" dur="{d}s" begin="{b}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 {dy}" to="0 0" dur="{d}s" begin="{b}s" fill="freeze"/>')


def hero():
    W, H = 1200, 300
    sub = ""
    for i, (w, x) in enumerate([("DEVELOPER", 466), ("PROGRAMMER", 626), ("GAMER", 760)]):
        sub += (f'<text x="{x}" y="224" text-anchor="middle" font-family="{MONO}" font-size="15" font-weight="600" '
                f'letter-spacing="4" fill="#8B9AA5" opacity="0">{w}{rise(1.7 + .2 * i, 10)}</text>')
    for i, x in enumerate([543, 709]):
        sub += (f'<circle cx="{x}" cy="219" r="3" fill="{GREEN}" opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".6s" '
                f'begin="{1.9 + .2 * i}s" fill="freeze"/><animate attributeName="r" values="3;4.2;3" dur="2.6s" begin="{2.6 + .4 * i}s" repeatCount="indefinite"/></circle>')
    blob = lambda x, y, r, c, op, vals, dur: (
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity="{op}" filter="url(#bl)">'
        f'<animateTransform attributeName="transform" type="translate" values="{vals}" dur="{dur}s" repeatCount="indefinite"/></circle>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{NAME}: Developer, Programmer, Gamer">
<defs>
<clipPath id="card"><rect width="{W}" height="{H}" rx="36"/></clipPath>
<filter id="bl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="60"/></filter>
<pattern id="gl" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#fff" stroke-width="1"/></pattern>
<mask id="gm" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="url(#gl)" opacity=".9"/></mask>
<linearGradient id="sw"><stop offset="0" stop-color="{TEAL}" stop-opacity="0"/><stop offset=".5" stop-color="{TEAL}" stop-opacity=".85"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></linearGradient>
<linearGradient id="nm" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="360" y2="0">
<stop offset="0" stop-color="#EEF4F6"/><stop offset=".35" stop-color="#EEF4F6"/><stop offset=".5" stop-color="#9DF5D2"/><stop offset=".65" stop-color="#EEF4F6"/><stop offset="1" stop-color="#EEF4F6"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-400 0;1300 0;1300 0" keyTimes="0;.4;1" dur="8s" begin="2.4s" repeatCount="indefinite"/></linearGradient>
<linearGradient id="ln"><stop offset="0" stop-color="{GREEN}" stop-opacity="0"/><stop offset=".25" stop-color="{GREEN}"/><stop offset=".75" stop-color="{TEAL}"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></linearGradient>
<radialGradient id="sp"><stop offset="0" stop-color="#fff"/><stop offset=".35" stop-color="{TEAL}" stop-opacity=".7"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>
<linearGradient id="bd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GREEN}" stop-opacity=".4"/><stop offset=".4" stop-color="{LINE}"/><stop offset="1" stop-color="{LINE}"/></linearGradient>
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="#0A0E12"/>
{blob(380, 120, 170, GREEN, .32, "0 0;60 30;-30 20;0 0", 14)}
{blob(880, 200, 150, BLUE, .28, "0 0;-70 -30;40 -10;0 0", 17)}
{blob(640, 310, 130, TEAL, .16, "0 0;50 -20;-50 -10;0 0", 19)}
<rect width="{W}" height="{H}" fill="url(#gl)" opacity=".045"/>
<rect y="0" width="420" height="{H}" fill="url(#sw)" mask="url(#gm)"><animate attributeName="x" values="-420;1200;1200" keyTimes="0;.55;1" dur="11s" begin="1s" repeatCount="indefinite"/></rect>
<text x="600" y="158" text-anchor="middle" font-family="{SANS}" font-size="58" font-weight="800" letter-spacing="6" fill="url(#nm)" opacity="0">{NAME.upper()}{rise(.3, 16, 1.0)}</text>
<rect x="600" y="186" width="0" height="2" rx="1" fill="url(#ln)"><animate attributeName="x" from="600" to="240" dur="1.1s" begin="1s" fill="freeze"/><animate attributeName="width" from="0" to="720" dur="1.1s" begin="1s" fill="freeze"/></rect>
<circle cy="187" r="9" fill="url(#sp)" opacity="0"><animate attributeName="cx" from="250" to="950" dur="5s" begin="2.3s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.12;.88;1" dur="5s" begin="2.3s" repeatCount="indefinite"/></circle>
{sub}
<g opacity="0">{rise(.9, -8)}
<rect x="1006" y="26" width="164" height="34" rx="17" fill="#10161B" stroke="{LINE}"/>
<circle cx="1026" cy="43" r="4" fill="{GREEN}"/>
<circle cx="1026" cy="43" r="4" fill="none" stroke="{GREEN}"><animate attributeName="r" from="4" to="11" dur="2.4s" repeatCount="indefinite"/><animate attributeName="opacity" from=".7" to="0" dur="2.4s" repeatCount="indefinite"/></circle>
<text x="1042" y="47.5" font-family="{MONO}" font-size="12" font-weight="600" letter-spacing="1.5" fill="#A8B5BE">@{USER.upper()}</text>
</g>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="36" fill="none" stroke="url(#bd)"/>
</svg>"""


def divider():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 6" width="1200" height="6" role="presentation">
<defs><linearGradient id="s"><stop offset="0" stop-color="{TEAL}" stop-opacity="0"/><stop offset=".5" stop-color="{TEAL}"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></linearGradient></defs>
<rect y="2" width="1200" height="2" rx="1" fill="{LINE}"/>
<rect y="1.5" width="320" height="3" rx="1.5" fill="url(#s)"><animate attributeName="x" from="-320" to="1200" dur="6s" repeatCount="indefinite"/></rect>
</svg>'''


if __name__ == "__main__":
    for name, svg in {"terminal.svg": terminal(stats()), "hero.svg": hero(), "divider.svg": divider()}.items():
        (OUT / name).write_text(svg, encoding="utf-8")
        ET.fromstring(svg)  # fails loudly if the SVG is malformed
        print("wrote", name, f"{len(svg) / 1024:.0f} KB")
