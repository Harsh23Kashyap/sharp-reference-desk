"""Serve the original design at the main URL; retain the newer application separately."""
from pathlib import Path
from xml.etree import ElementTree as ET
import sys,shutil,tempfile,tarfile,json,posixpath,re
MOBILE_CHART_STYLE = """
<style>
.instrument svg.scene-compact { display: none; }
@media (max-width: 650px) {
  .instrument svg.scene-wide { display: none; }
  .instrument svg.scene-compact { display: block; aspect-ratio: 300 / 350; }
  .scene-compact text, .scene-compact text.quiet { font-size: 16px; }
}
</style>
"""


def compact_attribution_chart(document):
    """Reflow the four signed bar pairs from the original chart."""
    pattern = re.compile(r'<svg class="scene" viewBox="0 0 600 370".*?</svg>', re.S)
    matches = list(pattern.finditer(document))
    if not matches:
        return document
    assert len(matches) == 1
    match = matches[0]
    chart = ET.fromstring(match[0])
    chart.set("class", "scene scene-compact")
    chart.set("viewBox", "0 0 300 350")
    labels = chart.findall("text")
    assert len(labels) == 4
    for label, y in zip(labels, (22, 44, 322, 343)):
        label.attrib.update(x="0", y=str(y))
    chart.find("path").set("d", "M150 82V297")
    rows = chart.findall("g")
    assert len(rows) == 4
    for index, row in enumerate(rows):
        top = 76 + 61 * index
        row.find("text").set("y", str(top))
        bars = row.findall("rect")
        assert len(bars) == 2
        for offset, bar in enumerate(bars):
            x = float(bar.get("x"))
            width = float(bar.get("width"))
            bar.attrib.update(
                x=f"{150 + (x - 360) * 0.9:.3f}",
                y=str(top + 7 + 14 * offset),
                width=f"{width * 0.9:.3f}",
                height="10",
            )
    wide = match[0].replace('class="scene"', 'class="scene scene-wide"', 1)
    chart_xml = ET.tostring(chart, encoding="unicode")
    document = document[:match.start()] + wide + chart_xml + document[match.end():]
    return document.replace("</head>", MOBILE_CHART_STYLE + "</head>", 1)


root=Path(sys.argv[1]).resolve();archive=Path('presentation/original-site.tar.gz')
original=root/'original'
if not original.exists():
 if (root/'baseline/index.html').exists():shutil.copytree(root/'baseline',original)
 elif archive.exists():
  original.mkdir()
  with tarfile.open(archive) as tar:tar.extractall(original,filter='data')
 else:raise RuntimeError('No verified original site is available')
assert (original/'index.html').is_file()
with tempfile.TemporaryDirectory() as d:
 temp=Path(d)/'upgraded';shutil.copytree(root,temp)
 shutil.copytree(temp,root/'upgraded')
 for p in sorted(original.rglob('*')):
  if p.is_file():
   dest=root/p.relative_to(original);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
for p in root.rglob('index.html'):
 rel=str(p.relative_to(root).parent);back=posixpath.relpath('.',rel);new=posixpath.relpath('upgraded/',rel)
 nav=f'<nav aria-label="Website versions" style="padding:1rem;text-align:center;font:inherit"><a href="{back}/">Original version</a> · <a href="{new}/">Updated version</a></nav>'
 original_page = p.read_text()
 t=compact_attribution_chart(original_page)
 if t != original_page:
  app = p.with_name("app.js")
  script = app.read_text()
  selector = 'document.querySelectorAll(".scene .motion-step").forEach'
  assert script.count(selector) == 1
  app.write_text(script.replace(
      selector,
      '[...document.querySelectorAll(".scene .motion-step")]'
      '.filter(node => node.closest("svg").getClientRects().length).forEach',
  ))
 closings=list(re.finditer('</body>',t,flags=re.I));assert closings
 # Export tools can contain a quoted closing tag. Only insert at the document's final one.
 closing=closings[-1];t=t[:closing.start()]+nav+t[closing.start():];p.write_text(t)
(root/'website-versions.json').write_text(json.dumps({'default':'original','original':'./','original_alias':'original/','updated':'upgraded/','scope':'Presentation routing only; original research records are retained.'},indent=2)+'\n')
print('Original design is the default; updated application retained at upgraded/.')
