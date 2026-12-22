"""Draws assets/skyline.svg from the public contribution calendar. Stdlib only."""
import math, re, sys, urllib.request
USER = "HarshKumar3014"
src = open(sys.argv[1]).read() if len(sys.argv) > 1 else urllib.request.urlopen(
    urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode()
tips = {}
for i, t in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)', src):
    m = re.match(r"\s*([\d,]+) contribution", t)
    tips[i] = int(m[1].replace(",", "")) if m else 0
days = []
for td in re.findall(r"<td[^>]*data-date[^>]*>", src):
    i = re.search(r'\bid="([^"]+)"', td)[1]
    d, w = map(int, re.search(r"component-(\d+)-(\d+)", i).groups())
    days.append((w, d, tips.get(i, 0)))
if len(days) < 300:
    sys.exit("calendar did not parse, keeping the old image")
days.sort()
W, D, X0, Y0 = (19.6, 2.5), (-8.5, 9.5), 98, 150
RAMP = [((38, 41, 51),) * 3, ((60, 84, 190), (40, 57, 135), (30, 43, 105)), ((124, 149, 255), (80, 100, 195), (58, 75, 155)), ((243, 154, 92), (190, 108, 55), (150, 82, 40))]
hexc = lambda c: "#%02x%02x%02x" % c
out = {}
for w, d, n in days:
    x, y = X0 + w * W[0] + d * D[0], Y0 + w * W[1] + d * D[1]
    h = min(118, 12 + 24 * math.sqrt(n)) if n else 0
    top, front, side = map(hexc, RAMP[0 if not n else 1 if n < 3 else 2 if n < 8 else 3])
    k = .84
    a, b = (W[0] * k, W[1] * k), (D[0] * k, D[1] * k)
    P = lambda *p: " ".join(f"{px:.1f},{py:.1f}" for px, py in p)
    s = ""
    if h:
        s += f'<path fill="{front}" d="M{P((x+b[0],y+b[1]),(x+a[0]+b[0],y+a[1]+b[1]),(x+a[0]+b[0],y+a[1]+b[1]-h),(x+b[0],y+b[1]-h))}z"/>'
        s += f'<path fill="{side}" d="M{P((x+a[0],y+a[1]),(x+a[0]+b[0],y+a[1]+b[1]),(x+a[0]+b[0],y+a[1]+b[1]-h),(x+a[0],y+a[1]-h))}z"/>'
    s += f'<path fill="{top}" d="M{P((x,y-h),(x+a[0],y+a[1]-h),(x+a[0]+b[0],y+a[1]+b[1]-h),(x+b[0],y+b[1]-h))}z"/>'
    if h:
        s = f'<g class="b" style="transform-origin:{x:.0f}px {y+a[1]+b[1]:.0f}px;animation-delay:{w*.055:.2f}s">{s}</g>'
    out.setdefault(w, []).append(s)
total = sum(n for *_, n in days)
css = "@keyframes g{0%,100%{transform:scaleY(1)}7%{transform:scaleY(.12)}16%{transform:scaleY(1.1)}20%{transform:scaleY(1)}}.b{animation:g 9s ease-in-out infinite}text{font:500 25px -apple-system,'Segoe UI',Helvetica,Arial,sans-serif}@media(prefers-reduced-motion:reduce){.b{animation:none}}"
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 380" role="img" aria-label="{total} GitHub contributions in the last year"><style>{css}</style><rect x="1" y="1" width="1198" height="378" rx="20" fill="#13151b" stroke="#262932" stroke-width="2"/>' + "".join("".join(v) for _, v in sorted(out.items())) + f'<text x="40" y="344" fill="#ededea">{total} contributions in the last year</text></svg>'
open("assets/skyline.svg", "w").write(svg)
print(total, len(days))
