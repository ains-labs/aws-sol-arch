"""Run after hugo: check the reader's route and diagram artifacts."""
from pathlib import Path
from xml.etree import ElementTree as ET
import re

root = Path(__file__).resolve().parents[1]
site = root / 'docs'
chapters = ('landing-zone', 'review', 'posture', 'ccoe')
assert (site / 'index.html').exists(), 'build the portal first'
index = (site / 'handbook/index.html').read_text()
assert '/aws-sol-arch/handbook/' in (site / 'index.html').read_text()
for slug in chapters:
    path = f'handbook/{slug}/'
    assert f'/aws-sol-arch/{path}' in index, f'missing from handbook: {slug}'
    page = (site / path / 'index.html').read_text()
    assert '<h1' in page and '<details' in page, slug
    assert re.search(r'<img\b[^>]*src="sequence.svg"[^>]*alt="[^"]+"', page), slug
    assert 'sequenceDiagram' in (site / path / 'sequence.mmd').read_text(), slug
    svg = ET.parse(site / path / 'sequence.svg').getroot()
    assert svg.tag.endswith('}svg') and 'error' not in svg.get('aria-roledescription', ''), slug
    assert len(svg.findall('.//{*}text')) >= 5, slug
print(f'Portal → handbook → {len(chapters)} chapters, answers and diagrams: OK')
