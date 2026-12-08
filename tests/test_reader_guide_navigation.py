from html.parser import HTMLParser
from pathlib import Path
from types import SimpleNamespace

from paper_lab.build import build, reader_guide_download

ROOT = Path(__file__).resolve().parents[1]


class Links(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.hrefs = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.hrefs.append(dict(attrs).get("href"))


def test_reader_link_is_only_added_for_an_available_published_guide(tmp_path):
    lab = SimpleNamespace(id="example", status="published", source_dir=tmp_path)
    href = "../downloads/example/README.md"
    assert reader_guide_download(lab, []) is None
    (tmp_path / "README.md").write_text("guide contents")
    assert reader_guide_download(lab, []) == href
    assert reader_guide_download(lab, [{"html": f'<p><a href="{href}">existing link</a></p>'}]) is None
    lab.status = "draft"
    assert reader_guide_download(lab, []) is None


def test_every_published_guide_can_be_opened_from_its_article(tmp_path):
    site = tmp_path / "site"
    labs = build(ROOT, site_dir=site)
    count = 0
    for lab in labs:
        if lab.status != "published":
            continue
        readme = lab.source_dir / "README.md"
        if not readme.is_file():
            continue
        count += 1
        link = f"../downloads/{lab.id}/README.md"
        html = (site / "papers" / f"{lab.slug}.html").read_text()
        assert Links(html).hrefs.count(link) == 1, lab.id
        assert (site / "downloads" / lab.id / "README.md").read_bytes() == readme.read_bytes()
    assert count >= 104
