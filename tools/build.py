#!/usr/bin/env python3
"""Generates every SVG in ../assets for the s1nkhole profile README.
Run:  python3 tools/build.py
"""
import os, html, json, datetime, urllib.request

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
os.makedirs(OUT, exist_ok=True)

BG, PANEL, LINE = "#0d1117", "#0b1015", "#12303a"
CY, CY2, CY3 = "#00E5FF", "#00B8D9", "#006680"
DIM, TXT, AMB = "#8b949e", "#c9d1d9", "#ffb454"
MONO = "'Fira Code','JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',monospace"
W = 1000


def esc(s):
    return html.escape(s, quote=False)


def wrap(name, w, h, label, body, defs="", style=""):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           f'font-family="{MONO}" role="img" aria-label="{esc(label)}"><title>{esc(label)}</title>'
           f'<defs>{defs}<style>{style}</style></defs>{body}</svg>')
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)


def seq(attr, steps, dur):
    kt = ";".join(f"{t:.4f}" for t, _ in steps)
    vs = ";".join(str(v) for _, v in steps)
    return (f'<animate attributeName="{attr}" calcMode="discrete" dur="{dur}s" '
            f'repeatCount="indefinite" keyTimes="{kt}" values="{vs}"/>')


def vis(t0, hide):
    s = [(0, 1)] if t0 <= 0 else [(0, 0), (t0, 1)]
    if hide < 1:
        s.append((hide, 0))
    return s


def tspans(parts):
    return "".join(f'<tspan fill="{c}"{" font-weight=\"700\"" if b else ""}>{esc(t)}</tspan>'
                   for t, c, b in [(p + (False,))[:3] for p in parts])


def typed(uid, x, y, parts, t0, t1, hide, dur, size=16):
    """Typewriter line; t0,t1,hide are fractions of the loop."""
    cw = size * 0.6
    n = sum(len(p[0]) for p in parts)
    ws = [(0, 2)] + [(t0 + (t1 - t0) * i / n, round(i * cw + 2, 1)) for i in range(1, n + 1)]
    clip = (f'<clipPath id="c{uid}"><rect x="{x-2}" y="{y-size}" height="{size*1.6:.0f}" width="{n*cw+4:.0f}">'
            f'{seq("width", ws, dur)}</rect></clipPath>')
    txt = (f'<text x="{x}" y="{y}" font-size="{size}" clip-path="url(#c{uid})" xml:space="preserve" '
           f'style="white-space:pre">{tspans(parts)}{seq("opacity", vis(t0, hide), dur)}</text>')
    return clip + txt


GLOW = ('<filter id="glow" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="7" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
GRID = (f'<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">'
        f'<path d="M32 0H0V32" fill="none" stroke="{CY}" stroke-opacity=".07"/></pattern>')


# ───────────────────────── HEADER ─────────────────────────
def header():
    H = 300
    lines = ["neural link established...", "decrypting identity shard...",
             "access granted: LEVEL_5_CLEARANCE", "capability isolation: enforced",
             "break it → understand it → rebuild it better"]
    dur, n, cw, size = 5 * 4, len(lines), 9.6, 16
    typ = ""
    for i, ln in enumerate(lines):
        t0 = 0 if i == 0 else i / n + 0.005
        t1 = i / n + 0.12
        hide = (i + 1) / n
        total = (2 + len(ln)) * cw
        typ += typed(f"h{i}", (W - total) / 2, 252, [("> ", CY), (ln, TXT)], t0, t1, hide, dur)
    defs = (GLOW + GRID +
            f'<radialGradient id="bg" cx="50%" cy="0%" r="90%"><stop offset="0" stop-color="{CY3}" stop-opacity=".55"/>'
            f'<stop offset="1" stop-color="{BG}"/></radialGradient>'
            f'<linearGradient id="scan" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{CY}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{CY}" stop-opacity=".22"/><stop offset="1" stop-color="{CY}" stop-opacity="0"/></linearGradient>')
    style = ("@keyframes g1{0%,88%,100%{transform:translate(0,0)}90%{transform:translate(-5px,1px)}"
             "92%{transform:translate(4px,-2px)}94%{transform:translate(-2px,0)}96%{transform:translate(0,0)}}"
             "@keyframes g2{0%,88%,100%{transform:translate(0,0)}90%{transform:translate(5px,-1px)}"
             "93%{transform:translate(-4px,2px)}96%{transform:translate(0,0)}}"
             ".g1{animation:g1 6s infinite}.g2{animation:g2 6s infinite}")
    corner = lambda x, y, sx, sy: (f'<path d="M{x} {y+sy*28}V{y}H{x+sx*28}" fill="none" stroke="{CY}" stroke-width="2.5"/>')
    body = (f'<rect width="{W}" height="{H}" rx="14" fill="url(#bg)"/><rect width="{W}" height="{H}" rx="14" fill="url(#grid)"/>'
            f'<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="14" fill="none" stroke="{LINE}" stroke-width="1.5"/>'
            f'<rect y="-60" width="{W}" height="60" fill="url(#scan)"><animate attributeName="y" from="-60" to="{H}" dur="4.5s" repeatCount="indefinite"/></rect>'
            + corner(18, 18, 1, 1) + corner(W-18, 18, -1, 1) + corner(18, H-18, 1, -1) + corner(W-18, H-18, -1, -1) +
            f'<circle cx="46" cy="42" r="4" fill="{CY}"><animate attributeName="opacity" values="1;.2;1" dur="1.8s" repeatCount="indefinite"/></circle>'
            f'<text x="60" y="46" font-size="12" fill="{CY2}" letter-spacing="3">SYS.ONLINE</text>'
            f'<text x="{W-46}" y="46" font-size="12" fill="{DIM}" letter-spacing="3" text-anchor="end">LEVEL_5 // CLEARED</text>'
            f'<g text-anchor="middle" font-size="88" font-weight="700">'
            f'<text class="g1" x="{W/2}" y="148" fill="{CY3}">s1nkhole</text>'
            f'<text class="g2" x="{W/2}" y="148" fill="#ff2e63" opacity=".55">s1nkhole</text>'
            f'<text x="{W/2}" y="148" fill="{CY}" filter="url(#glow)">s1nkhole</text></g>'
            f'<text x="{W/2}" y="196" text-anchor="middle" font-size="17" letter-spacing="2" fill="{TXT}">'
            f'malware analysis  ·  reverse engineering  ·  systems security</text>'
            f'<path d="M{W/2-150} 214H{W/2+150}" stroke="{CY3}" stroke-width="1.5"/>' + typ)
    wrap("header.svg", W, H, "s1nkhole — malware analysis, reverse engineering, systems security", body, defs, style)


# ───────────────────────── SECTION TITLES ─────────────────────────
def section(num, title, status):
    H, cw = 46, 15.0
    x0 = 76
    lx = x0 + (3 + len(title)) * cw + 14
    sdot = W - 2 - (len(status) + 4) * 9.8 - 12
    ex = sdot - 16
    defs = (f'<linearGradient id="hl"><stop offset="0" stop-color="{CY}" stop-opacity="0"/><stop offset=".5" stop-color="{CY}"/>'
            f'<stop offset="1" stop-color="{CY}" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="lc"><rect x="{lx}" y="0" width="{ex-lx}" height="{H}"/></clipPath>')
    body = (f'<rect x="1" y="2" width="56" height="40" rx="5" fill="#0f1b22" stroke="{CY2}" stroke-width="1.5"/>'
            f'<text x="29" y="30" text-anchor="middle" font-size="20" font-weight="700" fill="{CY}">{num}</text>'
            f'<text x="{x0}" y="30" font-size="20" font-weight="700" letter-spacing="3"><tspan fill="{DIM}">// </tspan>'
            f'<tspan fill="{CY}">{esc(title)}</tspan></text>'
            f'<path d="M{lx} 22H{ex}" stroke="{LINE}" stroke-width="2"/>'
            f'<g clip-path="url(#lc)"><rect y="20" width="110" height="4" fill="url(#hl)">'
            f'<animate attributeName="x" from="{lx-110}" to="{ex}" dur="3.6s" repeatCount="indefinite"/></rect></g>'
            f'<circle cx="{sdot}" cy="22" r="3.5" fill="{CY}"><animate attributeName="opacity" values="1;.25;1" dur="2s" repeatCount="indefinite"/></circle>'
            f'<text x="{W-2}" y="27" text-anchor="end" font-size="13" fill="{CY2}" letter-spacing="2">[ {status} ]</text>')
    wrap(f"s{num}.svg", W, H, f"{num} — {title.lower()}", body, defs)


# ───────────────────────── TERMINAL ─────────────────────────
def terminal():
    dur = 16.0
    f = lambda t: t / dur
    rows = [("cmd", "cat /proc/identity", 0.4, 1.8),
            ("kv", "handle", "s1nkhole", 2.1), ("kv", "sector", "Russia // meatspace", 2.4),
            ("kv", "faculty", "School 21  [Sber / École 42 network]", 2.7),
            ("kv", "stage", "cybersecurity track — in progress", 3.0),
            ("kv", "focus", "malware analysis · reverse engineering · systems security", 3.3),
            ("kv", "status", "learning :: building :: breaking things", 3.6),
            ("cmd", "echo $MOTTO", 4.6, 5.8),
            ("out", "break it → understand it → rebuild it better", 6.1),
            ("cur", 6.6)]
    x, y0, step, size = 34, 86, 27, 16
    hide = f(15.0)
    body = (f'<rect x=".75" y=".75" width="{W-1.5}" height="354" rx="12" fill="{PANEL}" stroke="{LINE}" stroke-width="1.5"/>'
            f'<path d="M.75 12.75a12 12 0 0 1 12-12H{W-12.75}a12 12 0 0 1 12 12V40H.75Z" fill="#111a21"/>'
            f'<circle cx="26" cy="21" r="6" fill="{CY3}"/><circle cx="48" cy="21" r="6" fill="{CY2}"/><circle cx="70" cy="21" r="6" fill="{CY}"/>'
            f'<text x="{W/2}" y="26" text-anchor="middle" font-size="13" fill="{DIM}">guest@grid:~ — bash</text>')
    for i, r in enumerate(rows):
        y = y0 + i * step
        if r[0] == "cmd":
            body += typed(f"t{i}", x, y, [("guest@grid", CY), (":~$ ", DIM), (r[1], TXT)], f(r[2]), f(r[3]), hide, dur, size)
        elif r[0] == "kv":
            parts = [(r[1].ljust(8), CY2), (": ", DIM), (r[2], TXT)]
            body += (f'<text x="{x}" y="{y}" font-size="{size}" xml:space="preserve" style="white-space:pre">{tspans(parts)}'
                     f'{seq("opacity", vis(f(r[3]), hide), dur)}</text>')
        elif r[0] == "out":
            body += (f'<text x="{x}" y="{y}" font-size="{size}" fill="{CY}" font-weight="700">{esc(r[1])}'
                     f'{seq("opacity", vis(f(r[2]), hide), dur)}</text>')
        else:
            body += (f'<g>{seq("opacity", vis(f(r[1]), hide), dur)}'
                     f'<text x="{x}" y="{y}" font-size="{size}"><tspan fill="{CY}">guest@grid</tspan><tspan fill="{DIM}">:~$ </tspan></text>'
                     f'<rect x="{x+14*9.6}" y="{y-14}" width="10" height="19" fill="{CY}">'
                     f'<animate attributeName="opacity" values="1;0" dur="1s" calcMode="discrete" repeatCount="indefinite"/></rect></g>')
    wrap("terminal.svg", W, 356, "Identity: s1nkhole, School 21, cybersecurity track, malware analysis and systems security", body)


# ───────────────────────── PROJECT CARDS ─────────────────────────
def card(fn, pid, name, access, status, desc, tags):
    CW, CH = 300, 198
    VIO = "#a78bfa"
    sc = {"COMPLETE": CY2, "ACTIVE": CY, "BUILDING": AMB, "CONTRIBUTOR": VIO}[status]
    priv = access == "PRIVATE"
    ac = DIM if priv else (VIO if access == "FORK" else CY)
    aw = len(access) * 7.6 + 22
    sw = len(status) * 8.4 + 44
    b = (f'<rect x=".75" y=".75" width="{CW-1.5}" height="{CH-1.5}" rx="11" fill="{PANEL}" stroke="{LINE}" stroke-width="1.5"/>'
         f'<rect x="1" y=".75" width="{CW-2}" height="3.5" rx="1.7" fill="{sc}" opacity=".9"/>'
         f'<text x="20" y="35" font-size="12" fill="{DIM}" letter-spacing="2">{pid}</text>'
         f'<rect x="{CW-20-aw}" y="20" width="{aw}" height="22" rx="11" fill="none" stroke="{ac}" stroke-opacity=".6"/>'
         f'<text x="{CW-20-aw/2}" y="35" text-anchor="middle" font-size="11" fill="{ac}" letter-spacing="1.5">{access}</text>'
         f'<text x="20" y="72" font-size="{min(19, 258 / (0.6 * len(name))):.1f}" font-weight="700" fill="#ffffff">{esc(name)}</text>'
         f'<rect x="20" y="86" width="{sw}" height="24" rx="12" fill="{sc}" fill-opacity=".12" stroke="{sc}" stroke-opacity=".7"/>'
         f'<circle cx="35" cy="98" r="4" fill="{sc}">'
         + ('' if status == "COMPLETE" else '<animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/>') +
         f'</circle><text x="47" y="102.5" font-size="12" font-weight="700" fill="{sc}" letter-spacing="1.5">{status}</text>')
    for i, d in enumerate(desc):
        b += f'<text x="20" y="{136+i*18}" font-size="13" fill="{TXT}">{esc(d)}</text>'
    tx = 20
    for t in tags:
        tw = len(t) * 6.8 + 18
        b += (f'<rect x="{tx}" y="164" width="{tw}" height="22" rx="5" fill="#0f1b22" stroke="{CY3}"/>'
              f'<text x="{tx+tw/2}" y="179" text-anchor="middle" font-size="11" fill="{CY2}">{esc(t)}</text>')
        tx += tw + 8
    wrap(fn, CW, CH, f"{name}: {' '.join(desc)}", b)


# ───────────────────────── FOOTER ─────────────────────────
def footer():
    H = 120
    ecg = "M0 80H330l14-2 8 -36 14 62 12-48 8 24h14H1000"
    ecg = "M0 82H300l12-2 9-38 14 66 12-52 9 26h14l8-4H1000"
    style = "@keyframes d{from{stroke-dashoffset:1400}to{stroke-dashoffset:0}}.ecg{stroke-dasharray:1400;animation:d 3.6s linear infinite}"
    b = (f'<path d="{ecg}" fill="none" stroke="{LINE}" stroke-width="2"/>'
         f'<path class="ecg" d="{ecg}" fill="none" stroke="{CY}" stroke-width="2.5" filter="url(#glow)"/>'
         f'<text x="{W/2}" y="40" text-anchor="middle" font-size="16" letter-spacing="2" fill="{CY2}">// transmission ends // grid status: nominal //'
         f'</text><rect x="{W/2+284}" y="26" width="10" height="17" fill="{CY}"><animate attributeName="opacity" values="1;0" dur="1s" calcMode="discrete" repeatCount="indefinite"/></rect>')
    wrap("footer.svg", W, H, "transmission ends, grid status nominal", b, GLOW, style)



# ───────────────────────── TELEMETRY (real GitHub data) ─────────────────────────
USER = "s1nkhole"
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "telemetry.json")
FALLBACK = {"repos": 10, "followers": 105, "since": 2026, "stars": None, "langs": [], "date": "2026-12-05"}


def gh(path):
    hdr = {"User-Agent": "s1nkhole-readme", "Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        hdr["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com" + path, headers=hdr), timeout=20) as r:
        return json.load(r)


def collect():
    try:
        u = gh(f"/users/{USER}")
        repos = [r for r in gh(f"/users/{USER}/repos?per_page=100&type=owner") if not r["fork"]]
        total = {}
        for r in repos:
            for lang, n in gh(f"/repos/{USER}/{r['name']}/languages").items():
                total[lang] = total.get(lang, 0) + n
        s = sum(total.values()) or 1
        top = sorted(total.items(), key=lambda kv: -kv[1])[:5]
        data = {"repos": u["public_repos"], "followers": u["followers"], "since": int(u["created_at"][:4]),
                "stars": sum(r["stargazers_count"] for r in repos),
                "langs": [[k, round(v * 100 / s, 1)] for k, v in top],
                "date": datetime.datetime.utcnow().strftime("%Y-%m-%d")}
        json.dump(data, open(CACHE, "w"))
        return data
    except Exception as e:
        print("telemetry: live fetch failed (%s), using cache" % e)
        if os.path.exists(CACHE):
            return json.load(open(CACHE))
        return FALLBACK


def telemetry():
    d = collect()
    tiles = [("PUBLIC REPOS", d["repos"]), ("FOLLOWERS", d["followers"])]
    if d.get("stars") is not None:
        tiles.append(("STARS", d["stars"]))
    tiles.append(("ON THE GRID SINCE", d["since"]))
    langs = d.get("langs") or []
    H = 250 if langs else 168
    style = "@keyframes up{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}.t{animation:up .8s ease-out both}"
    b = f'<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="12" fill="{PANEL}" stroke="{LINE}" stroke-width="1.5"/>'
    n, gp = len(tiles), 16
    tw = (W - 48 - (n - 1) * gp) / n
    for i, (lab, val) in enumerate(tiles):
        x = 24 + i * (tw + gp)
        b += (f'<g class="t" style="animation-delay:{i*.15:.2f}s"><rect x="{x}" y="24" width="{tw}" height="96" rx="9" fill="#0f1b22" stroke="{LINE}"/>'
              f'<rect x="{x}" y="24" width="{tw}" height="3" rx="1.5" fill="{CY}" opacity=".85"/>'
              f'<text x="{x+tw/2}" y="82" text-anchor="middle" font-size="44" font-weight="700" fill="{CY}" filter="url(#glow)">{val}</text>'
              f'<text x="{x+tw/2}" y="108" text-anchor="middle" font-size="12" letter-spacing="2" fill="{DIM}">{lab}</text></g>')
    if langs:
        cols = [CY, CY2, CY3, AMB, DIM]
        b += (f'<text x="24" y="156" font-size="12" letter-spacing="2" fill="{DIM}">TOP LANGUAGES</text>'
              f'<clipPath id="lb"><rect x="24" y="166" height="14" width="0"><animate attributeName="width" from="0" to="{W-48}" dur="1.4s" fill="freeze"/></rect></clipPath>'
              f'<g clip-path="url(#lb)"><rect x="24" y="166" width="{W-48}" height="14" rx="7" fill="{LINE}"/>')
        x, tot = 24, sum(p for _, p in langs)
        for i, (name, pc) in enumerate(langs):
            w = (W - 48) * pc / tot
            b += f'<rect x="{x}" y="166" width="{w:.1f}" height="14" fill="{cols[i]}"/>'
            x += w
        b += '</g>'
        lx = 24
        for i, (name, pc) in enumerate(langs):
            b += (f'<circle cx="{lx+5}" cy="206" r="5" fill="{cols[i]}"/>'
                  f'<text x="{lx+16}" y="210" font-size="13" fill="{TXT}">{esc(name)} <tspan fill="{DIM}">{pc}%</tspan></text>')
            lx += 16 + (len(name) + len(str(pc)) + 3) * 7.8 + 28
    b += (f'<text x="{W-24}" y="{H-14}" text-anchor="end" font-size="11" fill="{DIM}">'
          f'snapshot {d["date"]} UTC · refreshed daily by GitHub Actions</text>')
    wrap("telemetry.svg", W, H, f"GitHub telemetry: {d['repos']} public repos, {d['followers']} followers", b, GLOW)


# ───────── THE LINE ─────────
DO = ["Analyze samples in isolated, offline labs", "Publish behavior, detections and write-ups",
      "Report findings to vendors and upstream", "Document what I learn so others can reuse it"]
DONT = ["Distribute live malware or working exploits", "Test systems without explicit permission",
        "Publish others' private samples or data", "Build tools that target people, not threats"]


def line():
    H = 330
    b = (f'<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="12" fill="{PANEL}" stroke="{LINE}" stroke-width="1.5"/>'
         f'<rect width="{W}" height="{H}" rx="12" fill="url(#grid)"/>'
         f'<text x="{W/2}" y="52" text-anchor="middle" font-size="24" font-weight="700" letter-spacing="8" fill="{CY}" filter="url(#glow)">THE LINE</text>'
         f'<text x="{W/2}" y="78" text-anchor="middle" font-size="13" fill="{DIM}">what I do — and what I never do</text>'
         f'<path d="M{W/2} 100V270" stroke="{LINE}" stroke-width="1.5" stroke-dasharray="4 5"/>')
    for col, head, items, x0, mark in [(CY, "I DO", DO, 44, "✓"), (AMB, "I DON'T", DONT, W / 2 + 36, "✕")]:
        b += f'<text x="{x0}" y="116" font-size="14" font-weight="700" letter-spacing="4" fill="{col}">{esc(head)}</text>'
        for i, t in enumerate(items):
            y = 152 + i * 38
            b += (f'<circle cx="{x0+9}" cy="{y-5}" r="10" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".7"/>'
                  f'<text x="{x0+9}" y="{y}" text-anchor="middle" font-size="12" font-weight="700" fill="{col}">{mark}</text>'
                  f'<text x="{x0+30}" y="{y}" font-size="15" fill="{TXT}">{esc(t)}</text>')
    b += (f'<path d="M44 288H{W-44}" stroke="{LINE}"/>'
          f'<text x="{W/2}" y="314" text-anchor="middle" font-size="14" letter-spacing="2" fill="{CY2}">break it → understand it → rebuild it better</text>')
    wrap("line.svg", W, H, "The line: what I do and what I never do in security work", b, GLOW + GRID)



# ───────────────────────── ARSENAL (grouped icon sheet) ─────────────────────────
# (label, simple-icons slug or None for a monogram tile, monogram text)
ARSENAL = [
    ("DEVELOPMENT", [("Python", "python"), ("Git", "git"), ("GitHub", "github"), ("Bash", "gnubash"), ("C++", "cplusplus"),
                     ("C", "c"), ("Flask", "flask"), ("FastAPI", "fastapi"), ("GCC", None, "GCC"), ("Make", None, "MAKE"),
                     ("CMake", "cmake"), ("Clang", "llvm")]),
    ("DEVOPS & LINUX", [("Linux", "linux"), ("Docker", "docker"), ("Actions", "githubactions"), ("Nginx", "nginx"),
                        ("Terraform", "terraform"), ("Grafana", "grafana"), ("Prometheus", "prometheus"),
                        ("Arch", "archlinux"), ("Kali", "kalilinux")]),
    ("TESTING & FUZZING", [("pytest", "pytest"), ("GoogleTest", None, "GTEST"), ("Valgrind", None, "VG"),
                           ("ASAN", None, "ASAN"), ("AFL++", None, "AFL++"), ("libFuzzer", None, "LF")]),
    ("SECURITY & NETWORK", [("Wireshark", "wireshark"), ("Nmap", None, "NMAP"), ("Burp Suite", "burpsuite"),
                            ("Metasploit", "metasploit"), ("Hashcat", "hashcat"), ("Suricata", None, "SURI"),
                            ("Wazuh", None, "WAZUH")]),
    ("REVERSE & LOW-LEVEL", [("Ghidra", None, "GHIDRA"), ("Assembly", None, "ASM"), ("NASM", None, "NASM"), ("seL4", None, "seL4")]),
]


def arsenal():
    icons = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "icons.json"), encoding="utf-8"))
    T, GAP, PITCH = 64, 16, 158
    H = 20 + len(ARSENAL) * PITCH
    style = "@keyframes pl{0%,100%{stroke:#006680}50%{stroke:#00E5FF}}.tile{animation:pl 6s ease-in-out infinite}"
    b = ""
    k = 0
    for g, (title, items) in enumerate(ARSENAL):
        y0 = 10 + g * PITCH
        tw = len(title) * 10.6
        b += (f'<rect x="44" y="{y0+9}" width="11" height="11" rx="2" fill="{CY}"/>'
              f'<text x="68" y="{y0+20}" font-size="14" font-weight="700" letter-spacing="3" fill="{DIM}">{esc(title)}</text>'
              f'<path d="M{68+tw+14} {y0+15}H{W-44}" stroke="{LINE}" stroke-width="2"/>')
        total = len(items) * T + (len(items) - 1) * GAP
        x = (W - total) / 2
        for it in items:
            label, slug = it[0], it[1]
            ty = y0 + 50
            b += (f'<rect class="tile" style="animation-delay:{(k*0.37)%6:.2f}s" x="{x}" y="{ty}" width="{T}" height="{T}" rx="14" '
                  f'fill="#0f1b22" stroke="{CY3}" stroke-width="1.6"/>')
            if slug:
                sc = 34 / 24
                b += f'<path transform="translate({x+T/2-17} {ty+T/2-17}) scale({sc:.4f})" d="{icons[slug]["path"]}" fill="{CY}"/>'
            else:
                mono = it[2]; fs = 22 if len(mono) <= 3 else 16 if len(mono) <= 5 else 12.5
                b += f'<text x="{x+T/2}" y="{ty+T/2+fs*0.36}" text-anchor="middle" font-size="{fs}" font-weight="700" fill="{CY2}">{esc(mono)}</text>'
            b += f'<text x="{x+T/2}" y="{ty+T+20}" text-anchor="middle" font-size="11.5" fill="{DIM}">{esc(label)}</text>'
            x += T + GAP
            k += 1
    wrap("arsenal.svg", W, H, "Arsenal: " + "; ".join(f"{t}: " + ", ".join(i[0] for i in its) for t, its in ARSENAL), b, "", style)

header()
for n, t, s in [("01", "WHOAMI", "OK"), ("02", "ARSENAL.LOADOUT", "ARMED"), ("03", "PROJECTS", "LIVE"),
                ("04", "TELEMETRY", "LIVE"), ("05", "UPLINK", "OPEN")]:
    section(n, t, s)
terminal()
card("p1.svg", "0x01", "ctf-lens", "PUBLIC", "ACTIVE", ["Static analysis of CTF files:", "flags, stego, PE/ELF, PCAP"], ["Python", "CTF", "PE/ELF"])
card("p2.svg", "0x02", "webrat-salat-analysis", "PUBLIC", "COMPLETE", ["Static analysis of WebRAT /", "Salat Stealer: C2, IOC, YARA"], ["malware RE", "YARA", "IOC"])
card("p3.svg", "0x03", "CapGuardOS", "PUBLIC", "BUILDING", ["Capability-based userland on", "seL4, isolated components"], ["seL4", "C", "AArch64"])
card("p4.svg", "0x04", "s21-networking-01", "PUBLIC", "COMPLETE", ["VLSM addressing, GNS3 lab,", "ARP/ICMP traffic in Wireshark"], ["School 21", "GNS3", "Wireshark"])
card("p5.svg", "0x05", "url-uptime-monitor", "PUBLIC", "COMPLETE", ["URL availability monitor: API,", "Prometheus metrics, Grafana"], ["FastAPI", "Docker", "Terraform"])
card("p6.svg", "0x06", "delonko-api", "PUBLIC", "COMPLETE", ["REST API for NGO project", "accounting and reports"], ["FastAPI", "PostgreSQL", "Alembic"])
card("p7.svg", "0x07", "electricity-check-skill", "PUBLIC", "COMPLETE", ["GigaCowork skill: checks power", "charges against norms"], ["Python", "openpyxl", "Excel"])
card("p8.svg", "0x08", "korni-ds-test-task", "PUBLIC", "COMPLETE", ["Rule-based answer checker,", "program ranking, materials"], ["Python", "pytest", "heuristics"])
card("p9.svg", "0x09", "FurrOS", "FORK", "CONTRIBUTOR", ["Linux distribution for x86_64,", "desktop chosen at install"], ["Linux", "Arch", "installer"])
card("p10.svg", "0x0A", "freefall", "FORK", "CONTRIBUTOR", ["Voice and screen agent that", "works with any model"], ["Python", "AI agent", "macOS"])
card("p11.svg", "0x0B", "linux", "FORK", "CONTRIBUTOR", ["The Linux kernel source tree", "fork for upstream patches"], ["C", "kernel", "KSPP"])
telemetry()
footer()
line()
arsenal()
print("assets:", sorted(os.listdir(OUT)))
