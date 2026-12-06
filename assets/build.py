"""Builds the System-window SVGs for the profile README, dark and light.
Run: python assets/build.py  ->  assets/<name>.svg (dark) and assets/<name>-light.svg"""
import base64
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
W = 1000

THEMES = {
    "dark": dict(bg="#02040A", panel="#06101E", border="#3FB6FF", accent="#BDEBFF", shadow="#8B5CFF",
                 shadow_text="#E2D6FF", arise="#EDE4FF", red="#FF4D5E", text="#FFFFFF", sub="#CFEFFF",
                 label="#7FD4FF", muted="#5C8DB8", dim="#2B5D8A", line="#1E4A73", track="#0B2036",
                 desc="#7FA9CF", quest="#CFE3F5", aura="#123A66", glow=None),
    "light": dict(bg="#FFFFFF", panel="#F2F8FF", border="#1F8FE0", accent="#0A4D8C", shadow="#6E40FF",
                  shadow_text="#5A2FD6", arise="#3B1C99", red="#D92B3A", text="#0B1B2E", sub="#1B3A5C",
                  label="#1F6FB5", muted="#6A87A3", dim="#9DBAD6", line="#C9DCEE", track="#E3EEF9",
                  desc="#4F6E8C", quest="#2A4560", aura="#BFE0FF", glow="#3FB6FF"),
}
C = THEMES["dark"]  # swapped per theme in __main__


def font(name):
    b64 = base64.b64encode((HERE / "fonts" / f"{name}.woff2").read_bytes()).decode()
    return f"@font-face{{font-family:{name};src:url(data:font/woff2;base64,{b64})}}"


FONTS = font("Orbitron") + font("Rajdhani")


def glow_filter():
    # Dark: blur the shape's own color. Light: a blue halo, so dark text doesn't smudge.
    if C["glow"] is None:
        inner = '<feGaussianBlur stdDeviation="4" result="b"/>'
    else:
        inner = (f'<feGaussianBlur in="SourceAlpha" stdDeviation="3" result="a"/>'
                 f'<feFlood flood-color="{C["glow"]}" flood-opacity=".45"/><feComposite in2="a" operator="in" result="b"/>')
    return (f'<filter id="glow" x="-50%" y="-50%" width="200%" height="200%">{inner}'
            '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


def svg(h, body):
    style = f"""<style>
{FONTS}
.o{{font-family:Orbitron,sans-serif;font-weight:700}}
.r{{font-family:Rajdhani,sans-serif;font-weight:600}}
@keyframes pulse{{0%,100%{{opacity:.45}}50%{{opacity:1}}}}
@keyframes rise{{0%{{transform:translateY(0);opacity:0}}20%{{opacity:.8}}100%{{transform:translateY(-120px);opacity:0}}}}
@keyframes drift{{0%,100%{{transform:translateX(-20px)}}50%{{transform:translateX(20px)}}}}
.pulse{{animation:pulse 3s ease-in-out infinite}}
</style>{glow_filter()}<filter id="smoke"><feGaussianBlur stdDeviation="18"/></filter>"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">'
            f"<defs>{style}</defs>{body}</svg>")


def text(x, y, s, size, fill, cls="r", anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def window(x, y, w, h, title, icon=False):
    """A System window: glass panel, glowing border, corner brackets, boxed title."""
    c, color = 14, C["border"]  # corner bracket length
    corners = "".join(
        f'<path d="M{px},{py + sy * c} V{py} H{px + sx * c}" stroke="{C["accent"]}" stroke-width="3" fill="none"/>'
        for px, py, sx, sy in [(x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)])
    tw = len(title) * 17 + (70 if icon else 40)
    tx = x + (w - tw) / 2
    badge = (f'<circle cx="{tx + 26}" cy="{y}" r="11" fill="none" stroke="{C["accent"]}" stroke-width="2"/>'
             + text(tx + 26, y + 6, "!", 16, C["accent"], "o", "middle")) if icon else ""
    title_x = tx + tw / 2 + (14 if icon else 0)
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{C["panel"]}" fill-opacity=".92"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{color}" stroke-width="2" filter="url(#glow)" class="pulse"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{color}" stroke-width="1"/>'
            + corners
            + f'<rect x="{tx}" y="{y - 18}" width="{tw}" height="36" fill="{C["panel"]}" stroke="{color}" stroke-width="1.5" filter="url(#glow)"/>'
            + badge + text(title_x, y + 7, title, 20, C["accent"], "o", "middle", 'letter-spacing="4"'))


def backdrop(h, aura=None):
    return (f'<rect width="{W}" height="{h}" fill="{C["bg"]}"/>'
            f'<ellipse cx="{W / 2}" cy="{h}" rx="420" ry="90" fill="{aura or C["shadow"]}" opacity=".25" filter="url(#smoke)"/>')


def particles(h, n=14):
    out = []
    for i in range(n):
        x, d, delay = 60 + i * 67 % 900, 4 + i % 4, (i * 0.7) % 5
        out.append(f'<circle cx="{x}" cy="{h - 10}" r="{1.5 + i % 3}" fill="{C["shadow"]}" '
                   f'style="animation:rise {d}s linear {delay}s infinite;opacity:0"/>')
    return "".join(out)


def header():
    h = 300
    return svg(h, backdrop(h) + particles(h) + window(120, 50, 760, 210, "NOTIFICATION", icon=True)
               + text(500, 112, "A new Player has awakened.", 22, C["sub"], anchor="middle")
               + text(500, 180, "XYRELIX", 60, C["text"], "o", "middle", 'letter-spacing="14" filter="url(#glow)"')
               + text(500, 228, "Class: Shadow Engineer  //  Full Stack + Smart Contracts", 20, C["label"], anchor="middle"))


def status():
    h = 470
    body = backdrop(h, C["aura"]) + window(40, 40, 920, 400, "STATUS")
    fields = [("NAME", "Xyrelix"), ("JOB", "Shadow Engineer"), ("TITLE", "Wallet Guardian")]
    for i, (k, v) in enumerate(fields):
        y = 110 + i * 46
        body += text(80, y, k, 15, C["label"], "o", extra='letter-spacing="2"') + text(190, y, v, 24, C["text"])
    body += text(80, 248, "RANK", 15, C["label"], "o", extra='letter-spacing="2"')
    for i, r in enumerate("EDCBAS"):
        x, top = 190 + i * 40, r == "S"
        col = C["shadow"] if top else C["dim"]
        body += (f'<rect x="{x}" y="226" width="30" height="30" fill="none" stroke="{col}" stroke-width="{2 if top else 1}"'
                 + (' filter="url(#glow)" class="pulse"' if top else "") + "/>"
                 + text(x + 15, 248, r, 16, C["text"] if top else C["muted"], "o", "middle"))
    body += text(190, 282, "ascending...", 17, C["shadow"])

    stats = [("STR", 8, "Backend & APIs"), ("AGI", 9, "Shipping speed, hackathon-tested"),
             ("INT", 8, "Smart contracts & protocol design"), ("PER", 9, "Security: spotting risky approvals"),
             ("VIT", 10, "Grinding silently")]
    body += f'<line x1="500" y1="80" x2="500" y2="300" stroke="{C["line"]}"/>'
    for i, (k, n, desc) in enumerate(stats):
        y = 98 + i * 44
        body += (text(530, y + 6, k, 17, C["accent"], "o")
                 + f'<rect x="590" y="{y - 8}" width="320" height="12" fill="{C["track"]}" stroke="{C["line"]}"/>'
                 + f'<rect x="590" y="{y - 8}" width="0" height="12" fill="{C["border"]}" filter="url(#glow)">'
                 f'<animate attributeName="width" from="0" to="{n * 32}" dur="1.4s" begin="{i * 0.15}s" fill="freeze"/></rect>'
                 + text(590, y + 24, desc, 15, C["desc"]))

    body += f'<line x1="80" y1="322" x2="920" y2="322" stroke="{C["line"]}"/>'
    body += text(500, 352, "DUNGEONS CLEARED", 15, C["label"], "o", "middle", 'letter-spacing="3"')
    chains = ["Ethereum", "Base", "Arc", "Stellar", "Celo", "Reactive", "Aevum"]
    cw, gap = 104, 12
    x0 = 500 - (len(chains) * cw + (len(chains) - 1) * gap) / 2
    for i, c in enumerate(chains):
        x = x0 + i * (cw + gap)
        body += (f'<rect x="{x}" y="372" width="{cw}" height="34" fill="{C["track"]}" stroke="{C["border"]}" stroke-opacity=".6"/>'
                 + text(x + cw / 2, 395, c, 17, C["text"], anchor="middle"))
    return svg(h, body)


def section(title, shadow=False):
    h = 70
    color = C["shadow"] if shadow else C["border"]
    grad = (f'<linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="{color}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{color}"/></linearGradient>'
            f'<linearGradient id="r" x1="0" x2="1"><stop offset="0" stop-color="{color}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>')
    half = len(title) * 17 + 46
    return svg(h, f"<defs>{grad}</defs>"
               + f'<rect x="120" y="34" width="{380 - half}" height="2" fill="url(#l)"/>'
               + f'<rect x="{500 + half}" y="34" width="{380 - half}" height="2" fill="url(#r)"/>'
               + f'<path d="M{500 - half} 35 l8 -8 l8 8 l-8 8z M{500 + half} 35 l-8 -8 l-8 8 l8 8z" fill="{color}" filter="url(#glow)"/>'
               + text(500, 44, title, 26, C["shadow_text"] if shadow else C["accent"], "o", "middle",
                      'letter-spacing="8" filter="url(#glow)"'))


def quest():
    h = 380
    body = backdrop(h, C["aura"]) + window(40, 40, 920, 310, "QUEST INFO", icon=True)
    body += text(500, 92, "Daily Quest: Keep Leveling Up", 24, C["text"], anchor="middle")
    goals = [("Ship one commit", True), ("Build impactful products", False),
             ("Master scalable architectures", False), ("Contribute to open source", False),
             ("Reach S-Rank", False)]
    for i, (g, done) in enumerate(goals):
        y = 130 + i * 36
        body += (f'<rect x="150" y="{y - 16}" width="20" height="20" fill="none" stroke="{C["border"]}" stroke-width="1.5"/>'
                 + (f'<path d="M154 {y - 6} l5 6 l9 -12" stroke="{C["accent"]}" stroke-width="3" fill="none" filter="url(#glow)"/>' if done else "")
                 + text(190, y, g, 21, C["text"] if done else C["quest"])
                 + text(850, y, "COMPLETE" if done else "IN PROGRESS", 14, C["accent"] if done else C["muted"], "o", "end",
                        'letter-spacing="2"'))
    body += (f'<line x1="150" y1="304" x2="850" y2="304" stroke="{C["line"]}"/>'
             + text(500, 332, "WARNING: Skipping the daily quest triggers the Penalty Zone.", 19, C["red"], "r pulse", "middle"))
    return svg(h, body)


def footer():
    h = 240
    smoke = "".join(
        f'<ellipse cx="{x}" cy="{190}" rx="{rx}" ry="50" fill="{C["shadow"]}" opacity=".35" filter="url(#smoke)" '
        f'style="animation:drift {d}s ease-in-out infinite"/>'
        for x, rx, d in [(260, 160, 7), (500, 220, 9), (740, 160, 8)])
    return svg(h, f'<rect width="{W}" height="{h}" fill="{C["bg"]}"/>' + smoke + particles(h, 18)
               + text(500, 60, "[SYSTEM]  Shadow extraction available. Awaiting command...", 18, C["label"], anchor="middle")
               + text(500, 150, "ARISE", 84, C["arise"], "o pulse", "middle",
                      'letter-spacing="24" filter="url(#glow)"'))


if __name__ == "__main__":
    for theme, suffix in [("dark", ""), ("light", "-light")]:
        C = THEMES[theme]
        out = {"header": header(), "status": status(), "quest": quest(), "footer": footer(),
               "sec-shadow-army": section("SHADOW ARMY", shadow=True), "sec-skills": section("SKILLS"),
               "sec-hunter-records": section("HUNTER RECORDS"), "sec-join-the-raid": section("JOIN THE RAID")}
        for name, s in out.items():
            (HERE / f"{name}{suffix}.svg").write_text(s, encoding="utf-8")
    print("built dark + light")
