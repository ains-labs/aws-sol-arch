"""Run after hugo: check the reader's route and diagram artifacts."""
from pathlib import Path
from xml.etree import ElementTree as ET
import re

root = Path(__file__).resolve().parents[1]
site = root / 'docs'
topics = {
    'landing-zone': ('training-server', 'owner-tag', 'subscription-move', 'log-gap'),
    'review': ('summary-file', 'nightly-secret', 'restore-key', 'partner-route'),
    'posture': ('four-servers', 'weekend-sla', 'login-alert', 'audit-period'),
    'ccoe': ('shift-handover', 'standard-rollout', 'competing-requests', 'oncall-rehearsal'),
}
chapters = [slug for topic, cases in topics.items() for slug in (topic, *cases)]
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
home = (site / 'index.html').read_text()
for cls in ('category-nav', 'hero wrap', 'stack-map', 'journal wrap', 'entry-body', 'entry-arrow'):
    assert f'class="{cls}"' in home, f'missing portal element: {cls}'
search = (site / 'search/index.html').read_text()
for topic_slug, cases in topics.items():
    topic = f'topics/{topic_slug}/'
    assert f'/aws-sol-arch/{topic}' in home, topic_slug
    listing = (site / topic / 'index.html').read_text()
    assert listing.count('class="entry-body"') == len(cases) + 1, topic_slug
    for slug in (topic_slug, *cases):
        chapter = f'/aws-sol-arch/handbook/{slug}/'
        assert chapter in listing and chapter in search, slug
        page = (site / 'handbook' / slug / 'index.html').read_text()
        assert 'class="article-sidebar"' in page and 'id="TableOfContents"' in page, slug
assert 'name="q"' in home and 'name="category"' in home
print(f'Portal → categories/search → {len(chapters)} chapters, sidebars, answers and diagrams: OK')
