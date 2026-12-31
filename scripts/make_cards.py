"""Writes about-card.svg and stack-card.svg. Run from the repo root."""
from pathlib import Path
from xml.sax.saxutils import escape

BEIGE, SAND, INK, GREEN, SAGE, BROWN = "#F8F3E9", "#E8D8BF", "#292720", "#527653", "#C5D3B5", "#7A6A55"
SERIF, MONO = "Georgia,'Times New Roman',serif", "'SF Mono',Consolas,monospace"
NAME = "Shaik Shaheeq"
COLLEGE = "B.Tech, Computer Science · IIIT Kottayam"
HEADLINE = "I build AI that ships."
SUMMARY = ["AI/ML and full stack developer specialising in",
           "Generative AI and LLMs. Builds end to end: from",
           "computer-vision models and grounded assistants",
           "to the APIs and interfaces people actually use."]
PROJECTS = [("AgriNova AI", "Precision farming: disease detection + AI advisor"),
            ("Meridian", "Blends 6 global weather models, with uncertainty"),
            ("NutriSense", "AI food scanning with a Gemini-backed assistant"),
            ("SatQuery-AI", "UI prototype for plain-language satellite queries")]
STACK = ["Python", "C++", "TypeScript", "React", "Next.js"]

def text(x, y, s, size, color=INK, font=SERIF, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{color}" {extra}>{escape(s)}</text>'

def line(y, w):
    return f'<rect x="36" y="{y}" width="{w}" height="2" fill="{SAGE}"/>'

def save(name, w, h, body):
    bg = f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="{BEIGE}" stroke="{SAND}" stroke-width="2"/>'
    Path(name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{bg}{"".join(body)}</svg>\n', encoding="utf-8")

CSS = """<style>
.up{animation:up .6s ease-out both}
.ch{animation:show .01s linear both}
.grow{transform-box:fill-box;transform-origin:left;animation:grow .8s ease-out both}
.cursor{animation:show .01s linear both,blink 1s step-end infinite}
.dot{animation:pulse 2.4s ease-in-out infinite}
@keyframes up{from{opacity:0;transform:translateY(10px)}}
@keyframes show{from{fill-opacity:0}}
@keyframes grow{from{transform:scaleX(0)}}
@keyframes blink{50%{fill-opacity:0}}
@keyframes pulse{50%{opacity:.25}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""

def up(delay, *items):
    return f'<g class="up" style="animation-delay:{delay:.2f}s">{"".join(items)}</g>'

def rule(y, delay):
    return f'<rect class="grow" style="animation-delay:{delay}s" x="36" y="{y}" width="428" height="2" fill="{SAGE}"/>'

def typed(y, s, size, font, start, step, weight="normal", cursor=False):
    spans = "".join(f'<tspan class="ch" style="animation-delay:{start + i * step:.2f}s">{escape(c)}</tspan>'
                    for i, c in enumerate(s))
    if cursor:
        end = f"{start + len(s) * step:.2f}s"
        spans += f'<tspan class="cursor" style="animation-delay:{end},{end}">▌</tspan>'
    return (f'<text x="36" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{GREEN}" xml:space="preserve">{spans}</text>')

about = [CSS,
         typed(42, "shaheeq@github ~ $ whoami", 14, MONO, 0.1, 0.04),
         up(0.4, text(36, 86, NAME, 36)),
         up(0.6, text(36, 112, COLLEGE, 16, BROWN, extra='font-style="italic"')),
         rule(128, 0.7),
         typed(162, HEADLINE, 23, SERIF, 1.0, 0.045, "bold", cursor=True)]
about += [up(1.8 + i * 0.15, text(36, 190 + i * 23, s, 16.5)) for i, s in enumerate(SUMMARY)]
about += [rule(278, 2.3), up(2.5, text(36, 308, "BEST PROJECTS", 13, GREEN, MONO))]
for i, (name, desc) in enumerate(PROJECTS):
    y = 340 + i * 54
    dot = f'<circle class="dot" style="animation-delay:{i * 0.4:.1f}s" cx="23" cy="{y - 7}" r="4" fill="{GREEN}"/>'
    about.append(up(2.7 + i * 0.2, dot, text(36, y, name, 20, extra='font-weight="bold"'),
                    text(36, y + 20, desc, 13, BROWN, MONO)))
save("about-card.svg", 500, 558, about)

stack = [text(36, 58, "Tech Stack", 32), line(76, 828)]
for i, name in enumerate(STACK):
    x = 36 + i * 169
    fill, ink = [(SAGE, INK), (SAND, INK), (GREEN, BEIGE)][i % 3]
    stack += [f'<rect x="{x}" y="104" width="152" height="48" rx="24" fill="{fill}"/>',
              text(x + 76, 134, name, 17, ink, MONO, 'text-anchor="middle"')]
save("stack-card.svg", 900, 184, stack)
