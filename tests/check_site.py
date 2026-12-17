"""Run after hugo: check the reader's route and diagram artifacts."""
from pathlib import Path
from xml.etree import ElementTree as ET
import re

root = Path(__file__).resolve().parents[1]
site = root / 'docs'
groups = {
    'landing-zone': {
        'g1': ('account-request', 'legacy-enrolment'),
        'g2': ('owner-tag', 'subscription-move'),
        'g3': ('log-gap', 'guardrail-scope'),
        'g4': ('training-server', 'retention-release'),
    },
    'review': {
        'r1': ('nightly-secret', 'workload-identity'),
        'r2': ('partner-route', 'outbound-destination'),
        'r3': ('summary-file', 'restore-key'),
        'r4': ('read-trace', 'safe-log-fields'),
    },
    'posture': {
        'p1': ('four-servers', 'region-inventory'),
        'p2': ('login-alert', 'risk-order'),
        'p3': ('weekend-sla', 'image-recheck'),
        'p4': ('audit-period', 'audit-sample'),
    },
    'ccoe': {
        'c1': ('standard-rollout', 'runbook-revision'),
        'c2': ('competing-requests', 'team-boundary'),
        'c3': ('shift-handover', 'executive-brief'),
        'c4': ('oncall-rehearsal', 'reviewer-calibration'),
    },
}
topics = {topic: tuple(s for cases in rows.values() for s in cases) for topic, rows in groups.items()}
chapters = [slug for topic, cases in topics.items() for slug in (topic, *cases)]
assert len(chapters) == len(set(chapters)) == 36
assert all(len(rows) == 4 and all(len(cases) == 2 for cases in rows.values()) for rows in groups.values())
assert set(chapters) == {p.parent.name for p in (root / 'content/handbook').glob('*/index.md')}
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
    assert re.search(r'<img\b[^>]*src="concept-map.svg"[^>]*alt="[^"]+"', listing), topic_slug
    for asset in ('concept-map.svg', 'concept-map.mmd'):
        assert f'href="{asset}"' in listing and (site / topic / asset).is_file(), (topic_slug, asset)
    diagram = ET.parse(site / topic / 'concept-map.svg').getroot()
    assert diagram.find('{*}title') is not None and diagram.find('{*}desc') is not None, topic_slug
    labels = ' '.join(diagram.itertext())
    for code in groups[topic_slug]:
        assert code.upper() in labels and f'href="#{code}"' in listing, code
    assert listing.count('class="decision-group"') == len(groups[topic_slug]), topic_slug
    for code, group_cases in groups[topic_slug].items():
        for view in (index, listing):
            section = re.findall(fr'<section class="decision-group" id="{code}">(.*?)</section>', view, re.S)
            assert len(section) == 1, code
            tag = 'li' if view == index else 'h3'
            case_links = re.findall(fr'<{tag}><a href="/aws-sol-arch/handbook/([^/"]+)/">', section[0])
            assert sorted(case_links) == sorted(group_cases), (code, case_links)
    for slug in (topic_slug, *cases):
        chapter = f'/aws-sol-arch/handbook/{slug}/'
        assert chapter in listing and chapter in search, slug
        page = (site / 'handbook' / slug / 'index.html').read_text()
        assert 'class="article-sidebar"' in page and 'id="TableOfContents"' in page, slug
assert 'name="q"' in home and 'name="category"' in home
print(f'Portal → categories/search → {len(chapters)} chapters, sidebars, answers and diagrams: OK')
