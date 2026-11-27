"""Build the static audit application from measured artifacts."""

import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "website"
OUT = WEB / "dist"
OUT.mkdir(exist_ok=True)
(OUT / "downloads").mkdir(exist_ok=True)
r = json.loads((ROOT / "results/study.json").read_text())
d = json.loads((WEB / "data.json").read_text())
assert len(r["runs"]) == 5760 and len(d["cases"]) == 48
s = (
    (WEB / "template.html")
    .read_text()
    .replace("/* STYLE */", (WEB / "style.css").read_text())
    .replace("<!-- EDITOR -->", (WEB / "editor.html").read_text())
)


def lead(p):
    return max(range(4), key=lambda i: (round(abs(p[i]), 9), -i))


c = next(
    c
    for c in d["cases"]
    if 40 < c["rank"] < 150
    and lead(c["exact"]) != lead(c["references"]["upper"]["phi"])
)
a, b = c["exact"], c["references"]["upper"]["phi"]
maxv = max(abs(v) for v in a + b) * 1.08
parts = [
    f'<svg class="scene" viewBox="0 0 600 370" role="img" aria-label="{html.escape(c["institution"])}: exact attributions change when comparing all other departments with the upper half"><text x="0" y="30">{html.escape(c["institution"])}</text><text class="quiet" x="0" y="58">Historical rank {c["rank"]} · fixed universe 189</text><path class="rule" d="M360 80v250"/><text class="quiet" x="205" y="355">All others (outline)</text><text class="quiet" x="390" y="355">Upper half (solid)</text>'
]
for j, name in enumerate(d["features"]):
    y = 100 + j * 57
    parts.append(f'<g class="motion-step"><text x="0" y="{y + 18}">{name}</text>')
    for series, values, offset in [("other", a, 0), ("measure", b, 19)]:
        value = values[j]
        length = abs(value) / maxv * 145
        start = 360 - length if value < 0 else 360
        parts.append(
            f'<rect class="{series}" x="{start:.2f}" y="{y + offset}" width="{max(0.8, length):.2f}" height="13" rx="2"/>'
        )
    parts.append("</g>")
parts.append("</svg>")
s = s.replace("<!-- HERO -->", "".join(parts)).replace(
    "<!-- HERO_CAPTION -->",
    f"{html.escape(c['institution'])}’s leading absolute feature changes from {d['features'][lead(a)]} to {d['features'][lead(b)]}. Both explanations are exact for their stated reference. The bars show attribution magnitude and sign; the department’s rank stays fixed.",
)
chart = [
    '<svg class="chart" viewBox="0 0 620 360" role="img" aria-label="Native mean errors 6.07, 3.67, 2.46; shared 5.72, 3.07, 0.95 at 512, 1024, 2048 requested rows; exact values in the expandable table">'
]
for v in [0, 2, 4, 6]:
    y = 292 - v * 34
    chart.append(
        f'<path class="axis" d="M64 {y}H580"/><text x="20" y="{y + 5}">{v}</text>'
    )
chart.append(
    '<text x="64" y="28">Mean error (rank units)</text><path class="primary-line" d="M322 52v240"/>'
)
for method in ["native", "shared"]:
    points = []
    for i, budget in enumerate([512, 1024, 2048]):
        value = next(
            v["l2"]
            for v in r["summaries"]
            if v["method"] == method and v["budget"] == budget
        )
        x = 100 + i * 222
        y = 292 - value * 34
        points.append(f"{x},{y:.2f}")
        chart.append(f'<circle class="point-{method}" cx="{x}" cy="{y:.2f}" r="5"/>')
    chart.append(
        f'<polyline class="{method}" points="{" ".join(points)}" stroke-width="2"/>'
    )
for i, v in enumerate(["512", "1,024", "2,048"]):
    chart.append(f'<text x="{100 + i * 222}" y="326" text-anchor="middle">{v}</text>')
chart.append(
    '<text x="100" y="355">Requested hybrid rows</text><path class="native" d="M328 20h24" stroke-width="2"/><text x="360" y="26">Native</text><path class="shared" d="M450 20h24" stroke-width="2"/><text x="482" y="26">Shared</text></svg>'
)
s = s.replace("<!-- ERROR_CHART -->", "".join(chart))
primary = r["paired_error_differences"][1]


def interval_x(value):
    return 12 + (value + 1.5) / 1.8 * 336


left, right, mean, zero = [
    interval_x(primary[k]) for k in ["lower", "upper", "mean"]
] + [interval_x(0)]
s = s.replace(
    "<!-- INTERVAL -->",
    f'<svg class="chart" viewBox="0 0 360 84" role="img" aria-label="Primary mean difference −0.59, interval −1.30 to +0.15 includes zero"><path class="axis" d="M12 30h336"/><path class="primary-line" d="M{zero:.3f} 6v48"/><path class="shared" stroke-width="3" d="M{left:.3f} 30H{right:.3f}M{left:.3f} 23v14M{right:.3f} 23v14"/><circle class="point-shared" cx="{mean:.3f}" cy="30" r="5"/><text x="12" y="74">−1.5</text><text x="{zero - 5:.3f}" y="74">0</text><text x="322" y="74">+0.3</text></svg>',
)

rows = []
for v in r["summaries"]:
    rows.append(
        f'<tr><td>{v["budget"]:,}</td><th scope="row">{v["method"].title()}</th><td>{v["l2"]:.3f}</td><td>{v["top1"]:.1%}</td><td>{v["top2_jaccard"]:.3f}</td></tr>'
    )
s = s.replace(
    "<!-- RESULT_TABLE -->",
    '<div class="table-scroll"><table><caption>48 cases × 20 seeds per method and budget</caption><thead><tr><th scope="col">Requests</th><th scope="col">Method</th><th scope="col">Mean L2</th><th scope="col">Leading-feature agreement</th><th scope="col">Top-two Jaccard</th></tr></thead><tbody>'
    + "".join(rows)
    + "</tbody></table></div>",
)
assert "<!-- HERO -->" not in s and "/* STYLE */" not in s
(OUT / "index.html").write_text(s)
for name in ["app.js", "data.json"]:
    shutil.copy(WEB / name, OUT / name)
shutil.copytree(WEB / "fonts", OUT / "fonts", dirs_exist_ok=True)
for name in ["FINDINGS.md", "PROTOCOL.md"]:
    shutil.copy(ROOT / name, OUT / "downloads" / name)
for name in ["summary.csv", "study.json"]:
    shutil.copy(ROOT / "results" / name, OUT / "downloads" / name)
(OUT / ".nojekyll").write_text("")
print(
    f"Built48 measured cases,5760 saved explanations. Hero case:{c['institution']}, rank{c['rank']}."
)
