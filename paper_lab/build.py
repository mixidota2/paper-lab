"""Generate site/ from papers/*/lab.yaml.

CLI:
    paper-lab build
    python -m paper_lab.build
    python -m paper_lab
"""

from __future__ import annotations

from .retail_grain import widget as retail_grain_widget
from .deep_cross_division import widget as dcdn_widget
from .series_cv import widget as series_cv_widget
from .reusegr import widget as reusegr_widget
from .trial_trace import widget as trial_trace_widget
from .assortment_observation import widget as assortment_observation_widget
from .inventory_ct import widget as inventory_ct_widget
from .ono_inventory import widget as ono_inventory_widget
from .replenishment_guide import SLUG as REPLENISHMENT_GUIDE, load_cards, render_cards, survey_dates

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Sequence
import shutil
import tempfile

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markdown import Markdown

from paper_lab.display_labels import LABELS, display_text, explorer_view, explorer_axes

from paper_lab.batch08 import widget as batch08_widget
from paper_lab.harness_cost import widget as harness_cost_widget
from paper_lab.batch28 import widget as batch28_widget
from paper_lab.batch29 import widget as batch29_widget
from paper_lab.isomorph30 import widget as isomorph30_widget
from paper_lab.invevolve30 import widget as invevolve30_widget
from paper_lab.fbsde30 import widget as fbsde30_widget
from paper_lab.retailbench30 import widget as retailbench30_widget
from paper_lab.deepstock01 import widget as deepstock01_widget
from paper_lab.projection01 import widget as projection01_widget
from paper_lab.forecast01 import widget as forecast01_widget
from paper_lab.inventory02 import widget as inventory02_widget
from paper_lab.zalando05 import widget as zalando05_widget
from paper_lab.exaone05 import widget as exaone05_widget
from paper_lab.sparse05 import widget as sparse05_widget
from paper_lab.forgetting05 import widget as forgetting05_widget

from paper_lab.models import (
    STANDARD_SECTIONS,
    TOPIC_LABELS,
    VERIFICATION_KEYS,
    VERIFICATION_LABELS,
    VERIFICATION_STATUS_LABELS,
    VERIFICATION_STATUSES,
    Lab,
    LabError,
    load_all_labs,
)

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"


def find_root(explicit: Path | None = None) -> Path:
    if explicit is not None:
        return explicit.resolve()
    cwd = Path.cwd()
    if (cwd / "papers").is_dir():
        return cwd
    pkg_root = Path(__file__).resolve().parent.parent
    if (pkg_root / "papers").is_dir():
        return pkg_root
    return cwd


def markdown_to_html(text: str) -> str:
    if not text or not str(text).strip():
        return ""
    md = Markdown(extensions=["tables", "fenced_code", "smarty", "sane_lists"])
    return md.convert(text)


def results_to_html(results: Any, slug: str = "") -> str:
    if results is None:
        return ""
    chunks: list[str] = []
    note = None
    if isinstance(results, dict):
        note = results.get("note") or results.get("disclaimer")
        if note:
            chunks.append(f'<p class="callout-body"><em>{_escape(display_text(slug, note))}</em></p>')
        experiments = results.get("experiments")
        if isinstance(experiments, list) and experiments:
            for i, exp in enumerate(experiments, start=1):
                if not isinstance(exp, dict):
                    continue
                name = exp.get("name") or f"実験 {i}"
                chunks.append(f"<h3>{_escape(display_text(slug, name))}</h3>")
                meta_bits = []
                for key in ("dataset", "n", "seed"):
                    if key in exp:
                        meta_bits.append(
                            f"<li><strong>{_escape({'dataset': 'データ', 'n': '対象数（単位は実験の説明を参照）', 'seed': '乱数シード'}[key])}</strong>: {_escape(str(exp[key]))}</li>"
                        )
                if meta_bits:
                    chunks.append("<ul>" + "".join(meta_bits) + "</ul>")
                metrics = exp.get("metrics")
                if isinstance(metrics, dict) and metrics:
                    chunks.append(_metrics_table(metrics, slug))
    raw = json.dumps(results, indent=2, ensure_ascii=False)
    terms = [(old, meaning) for old, meaning in LABELS.get(slug, {}).items() if old in raw]
    if terms:
        chunks.append('<details><summary>元データの用語と意味</summary><dl>' + ''.join(
            f'<dt>{_escape(old)}</dt><dd>{_escape(meaning)}</dd>' for old, meaning in terms
        ) + '</dl></details>')
    chunks.append(
        "<details><summary>計算結果の元データ（results.json）</summary>"
        f'<pre><code>{_escape(raw)}</code></pre></details>'
    )
    return "\n".join(chunks)


def _metrics_table(metrics: dict[str, Any], slug: str = "") -> str:
    rows = []
    cols: list[str] = []
    for spec in metrics.values():
        if isinstance(spec, dict):
            for col in spec:
                if col not in cols:
                    cols.append(str(col))
    if not cols:
        cols = ["value"]
    head = "".join(f"<th>{_escape('値' if c == 'value' else display_text(slug, c))}</th>" for c in cols)
    body = []
    for name, spec in metrics.items():
        cells = [f"<th scope='row'>{_escape(display_text(slug, name))}</th>"]
        if isinstance(spec, dict):
            for col in cols:
                val = spec.get(col, "")
                cells.append(f"<td>{_escape(display_text(slug, val))}</td>")
        else:
            cells.append(f"<td colspan='{len(cols)}'>{_escape(display_text(slug, spec))}</td>")
        body.append("<tr>" + "".join(cells) + "</tr>")
    return (
        '<div class="matrix-scroll" tabindex="0" role="region" aria-label="実験結果の表"><table class="metrics"><thead><tr><th>指標</th>'
        + head
        + "</tr></thead><tbody>"
        + "".join(body)
        + "</tbody></table></div>"
    )


def _escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def paper_sections(lab: Lab) -> list[dict[str, Any]]:
    rendered: list[dict[str, Any]] = []
    for key, title in STANDARD_SECTIONS:
        html = ""
        extra: dict[str, Any] = {}
        if key == "core_idea":
            extra["author_claim_html"] = markdown_to_html(lab.core_idea.author_claim)
            extra["interpretation_html"] = markdown_to_html(
                lab.core_idea.research_bot_interpretation
            )
            leftover = lab.sections.get("core_idea") or ""
            html = markdown_to_html(leftover)
            if not extra["author_claim_html"] and not extra["interpretation_html"] and not html:
                html = ""
        elif key == "results":
            html = results_to_html(lab.results, lab.id)
            leftover = lab.sections.get("results") or ""
            # Skip leftover if it is only a filename or raw JSON already rendered.
            if leftover and not leftover.strip().endswith(".json"):
                stripped = leftover.strip()
                if not (stripped.startswith("{") or stripped.startswith("[")):
                    html = (html + markdown_to_html(leftover)).strip()
        elif key == "mapping":
            html = markdown_to_html(lab.mapping_markdown or lab.sections.get("mapping", ""))
        else:
            html = markdown_to_html(lab.sections.get(key, ""))

        if key == "executable_understanding":
            if lab.id == "ono-inventory-forecast-selection":
                html += ono_inventory_widget(lab.results)
            if lab.id == "retail-forecast-decision-grain":
                html += retail_grain_widget(lab.source_dir)
            if lab.id == "deep-cross-division":
                html += dcdn_widget(lab.source_dir)
            if lab.id == "series-wise-validation":
                html += series_cv_widget(lab.source_dir)
            if lab.id == "query-prefix-reuse":
                html += reusegr_widget(lab.source_dir)
            if lab.id == "trial-by-trace-evidence-boundaries":
                html += trial_trace_widget(lab.source_dir)
            if lab.id in {"reasoncast-agentic-demand-forecasting", "retailbench-long-horizon-store-agents"}:
                html += (lab.source_dir / "interactive.html").read_text(encoding="utf-8")
            if lab.id == "harness-buys-tokens-not-pass-rate":
                html += harness_cost_widget(lab.results)
            else:
                html += batch08_widget(lab.results)
            html += batch28_widget(lab.results)
            html += batch29_widget(lab.results)
            html += isomorph30_widget(lab.results)
            html += invevolve30_widget(lab.results)
            html += fbsde30_widget(lab.results)
            html += retailbench30_widget(lab.results)
            html += deepstock01_widget(lab.results)
            html += projection01_widget(lab.results)
            html += forecast01_widget(lab.results)
            html += inventory02_widget(lab.results)
            html += zalando05_widget(lab.results)
            html += exaone05_widget(lab.results)
            html += sparse05_widget(lab.results)
            html += forgetting05_widget(lab.results)
            if lab.id == "assortment-observation-budget":
                html += assortment_observation_widget(lab.results, lab.source_dir)
            if lab.id == "inventory-common-threshold-history":
                html += inventory_ct_widget(lab.results, lab.source_dir)

        rendered.append(
            {
                "key": key,
                "title": title,
                "html": html,
                "empty": not html and not extra.get("author_claim_html")
                and not extra.get("interpretation_html"),
                **extra,
            }
        )
    return rendered



def reader_guide_download(lab: Lab, sections: list[dict[str, Any]]) -> str | None:
    """Only add a guide link when a public article doesn't already render one."""
    if lab.status != "published" or not (lab.source_dir / "README.md").is_file():
        return None
    url = f"../downloads/{lab.id}/README.md"
    if any(
        f'href="{url}"' in section.get(field, "")
        for section in sections
        for field in ("html", "author_claim_html", "interpretation_html")
    ):
        return None
    return url


def jinja_env() -> Environment:
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html", "j2"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["md"] = markdown_to_html
    return env



def _resolve_build_path(path: Path) -> Path:
    """Resolve a path, allowing missing outputs but not unresolved link loops."""
    resolved = path.resolve()
    # Python 3.13 resolve(strict=False) no longer raises for symlink loops.
    # stat follows the resolved path and reports ELOOP, unlike exists/is_dir
    # which may suppress it. Missing targets remain valid for new outputs.
    try:
        resolved.stat()
    except FileNotFoundError:
        pass
    return resolved


def _reject_output_overlap(site: Path, source: Path) -> None:
    source = _resolve_build_path(source)
    if site == source or site in source.parents or source in site.parents:
        raise LabError(f"Unsafe build output overlaps source: {site} ({source})")


def _validate_output(root: Path, papers: Path, site: Path) -> None:
    # Generated directories may live below root; root itself and ancestors may not.
    if site == root or site in root.parents:
        raise LabError(f"Unsafe build output contains project root: {site}")
    protected = [papers, Path(__file__).resolve().parent, TEMPLATES_DIR]
    protected += [root / name for name in (
        "papers", "paper_lab", "guides", "research-data", "tests", "tools",
        "skills", ".cursor", ".agents", ".github", ".git",
    )]
    protected += [path for path in root.iterdir() if path.is_file()] if root.is_dir() else []
    for source in protected:
        _reject_output_overlap(site, source)
    if site.exists() and not site.is_dir():
        raise LabError(f"Build output is not a directory: {site}")

def build(
    root: Path | None = None,
    papers_dir: Path | None = None,
    site_dir: Path | None = None,
) -> list[Lab]:
    try:
        root = _resolve_build_path(find_root(root))
        papers = _resolve_build_path(Path(papers_dir) if papers_dir else root / "papers")
        site = _resolve_build_path(Path(site_dir) if site_dir else root / "site")
        _validate_output(root, papers, site)
    except (OSError, RuntimeError) as exc:
        raise LabError(f"Cannot resolve safe build paths: {exc}") from exc

    if not papers.is_dir():
        raise LabError(f"papers directory not found: {papers}")

    labs = load_all_labs(papers)
    # A selected Lab or a source file may itself be reached through a symlink.
    try:
        # Resolve individual inputs too: a protected directory can contain links
        # to originals in the output. Check terminal figure paths explicitly;
        # rglob does not descend through symlinked intermediate directories.
        inputs = [TEMPLATES_DIR / name for name in (
            "style.css", "library.js", "interactives.js", "index.html",
            "paper.html", "guide.html", "teaching.html",
        )]
        inputs += [root / "guides" / name for name in (
            "shelf-decisions.md", f"{REPLENISHMENT_GUIDE}.md",
            "store-layout-fixed-counts.md",
            "replenishment-evidence.yaml", "replenishment-filter.js",
        )]
        inputs.append(papers / "_toy_common.py")
        for source in inputs:
            _reject_output_overlap(site, source)
        for lab in labs:
            _reject_output_overlap(site, lab.source_dir)
            for figure in lab.figures:
                _reject_output_overlap(site, lab.source_dir / figure["path"])
            for source in lab.source_dir.rglob("*"):
                if source.is_symlink():
                    _reject_output_overlap(site, source)
    except (OSError, RuntimeError) as exc:
        raise LabError(f"Cannot resolve safe Lab source paths: {exc}") from exc
    # Complete generation before touching the last successful output. Both trees
    # share a parent filesystem so directory renames do not fall back to copying.
    site.parent.mkdir(parents=True, exist_ok=True)
    workspace = Path(tempfile.mkdtemp(prefix=f".{site.name}-build-", dir=site.parent))
    staged = workspace / "next"
    backup = workspace / "previous"
    retain_recovery = False
    try:
        _render_site(root, papers, staged, labs)
        if site.exists():
            site.rename(backup)
        staged.rename(site)
    except BaseException:
        # Inspect paths rather than a flag set after rename: an interruption can
        # arrive after the filesystem changed but before Python advances.
        if backup.exists():
            if site.exists():
                retain_recovery = True
                raise LabError(
                    f"Build installation was interrupted. Check output at {site}; "
                    f"previous output is retained at {backup}."
                )
            try:
                backup.rename(site)
            except BaseException as restore_error:
                # Never clean up the only surviving copy after a failed rollback.
                retain_recovery = True
                raise LabError(
                    f"Build installation and rollback failed. Check {site}; "
                    f"recovery files are retained at {workspace}."
                ) from restore_error
        raise
    finally:
        if not retain_recovery:
            try:
                shutil.rmtree(workspace)
            except OSError as cleanup_error:
                # The output may already be installed. Report the leftover rather
                # than presenting successful generation as a failed installation.
                print(f"warning: Build temporary files remain at {workspace}: {cleanup_error}",
                      file=sys.stderr)

    print(f"Built {len(labs)} paper page(s) → {site}")
    for lab in labs:
        flag = " EXAMPLE" if lab.example else ""
        print(f"  - {lab.id}: {lab.title}{flag}")
    return labs


def _render_site(root: Path, papers: Path, site: Path, labs: list[Lab]) -> None:
    env = jinja_env()

    # Render into a new directory, so stale files cannot survive a successful build.
    assets = site / "assets"
    papers_out = site / "papers"
    assets.mkdir(parents=True)
    papers_out.mkdir()
    figures_out = site / "figures"

    css_src = TEMPLATES_DIR / "style.css"
    (assets / "style.css").write_text(css_src.read_text(encoding="utf-8"), encoding="utf-8")
    for name in ("library.js", "interactives.js"):
        shutil.copy2(TEMPLATES_DIR / name, assets / name)
    (site / ".nojekyll").write_text("", encoding="utf-8")

    topics = sorted({topic for lab in labs for topic in lab.topics})
    verdicts = sorted({lab.verdict for lab in labs})
    catalog = [lab.to_catalog_entry() for lab in labs]

    lab_ids = {lab.id for lab in labs}
    shelf_ids = {
        "storewide-shelf-decomposition", "assortment-replenishment-hard-constraints",
        "shelf-placement-options", "whole-foods-shelf",
    }
    guide_source = root / "guides" / "shelf-decisions.md"
    layout_source = root / "guides" / "store-layout-fixed-counts.md"
    # These guides link to each other and to all four shelf Labs.
    shelf_available = guide_source.is_file() and layout_source.is_file() and shelf_ids <= lab_ids
    layout_available = shelf_available
    survey_source = root / "guides" / f"{REPLENISHMENT_GUIDE}.md"
    survey_ids = {
        "inventory-common-threshold-history", "orpr-or-guided-pretrain-reinforce-inventory",
        "bridging-forecast-accuracy-inventory-kpis",
    }
    survey_available = survey_source.is_file() and shelf_available and survey_ids <= lab_ids
    guide_count = int(shelf_available) + int(survey_available) + int(layout_available)
    if guide_count:
        guides_out = site / "guides"
        guides_out.mkdir()
        template = env.get_template("guide.html")
        guide_entries = [("index", "テーマガイド", True, "")]
        if shelf_available:
            guide_entries.append(("shelf-decisions", "棚割りの判断と手法を比較する", False, markdown_to_html(guide_source.read_text(encoding="utf-8"))))
        if layout_available:
            guide_entries.append(("store-layout-fixed-counts", "店舗レイアウト最適化：棚本数を固定したカテゴリ配置", False, markdown_to_html(layout_source.read_text(encoding="utf-8"))))
        if survey_available:
            evidence_source = root / "guides" / "replenishment-evidence.yaml"
            try:
                cards = load_cards(evidence_source)
            except (ValueError, TypeError, KeyError) as exc:
                raise LabError(f"Invalid replenishment survey: {exc}") from exc
            survey = markdown_to_html(survey_source.read_text(encoding="utf-8"))
            if survey.count("<!-- EVIDENCE_CARDS -->") != 1:
                raise LabError("Survey requires exactly one evidence-card position")
            survey = survey.replace("<!-- EVIDENCE_CARDS -->", render_cards(cards))
            guide_entries.append((REPLENISHMENT_GUIDE, "需要予測から補充判断へ：企業事例と証拠の限界", False, survey))
            shutil.copy2(root / "guides" / "replenishment-filter.js", assets / "replenishment-filter.js")
            guide_downloads = site / "downloads" / "guides"
            guide_downloads.mkdir(parents=True)
            for source in (survey_source, evidence_source):
                shutil.copy2(source, guide_downloads / source.name)
        for name, title, is_index, content in guide_entries:
            (guides_out / f"{name}.html").write_text(template.render(
                title=title, is_index=is_index, paper_count=len(labs), guide_count=guide_count,
                shelf_available=shelf_available, survey_available=survey_available, layout_available=layout_available,
                survey_dates=survey_dates(cards) if survey_available else "",
                content=content), encoding="utf-8")

    index_html = env.get_template("index.html").render(
        labs=labs,
        topics=topics,
        verdicts=verdicts,
        verification_statuses=VERIFICATION_STATUSES,
        verification_status_labels=VERIFICATION_STATUS_LABELS,
        verification_keys=VERIFICATION_KEYS,
        verification_labels=VERIFICATION_LABELS,
        topic_labels=TOPIC_LABELS,
        catalog_json=json.dumps(catalog, ensure_ascii=False),
        guide_count=guide_count,
        paper_count=len(labs),
    )
    (site / "index.html").write_text(index_html, encoding="utf-8")

    paper_template = env.get_template("paper.html")
    for lab in labs:
        download_dir = site / "downloads" / lab.id
        download_dir.mkdir(parents=True)
        for name in ("run.py", "results.json", "lab.yaml", "README.md", "method.md", "experiment.md", "validation.md", "implementation.md", "mapping.md", "NOTICE.txt", "official-check.json", "plot.py", "render.py", "author-orderbook.csv", "model.js", "interactive.js", "ui.js", "test.cjs"):
            source = lab.source_dir / name
            if source.is_file():
                shutil.copy2(source, download_dir / name)
        if lab.id in {"retail-forecast-decision-grain", "hasterad-retail-substitution"}:
            shutil.copy2(lab.source_dir / "evidence.md", download_dir / "evidence.md")
        if lab.id in {"deep-cross-division", "discounted-perishables-forecast"}:
            shutil.copy2(lab.source_dir / "evidence.md", download_dir / "evidence.md")
            shutil.copy2(lab.source_dir / "interactive.html", download_dir / "interactive.html")
        if lab.id == "fafe-goyal-multilocation-newsvendor":
            for name in ("interactive.html", "copy.json", "fafe-reference-sweep.json",
                         "independent_oracle.py", "dom.test.cjs", "model.test.cjs"):
                shutil.copy2(lab.source_dir / name, download_dir / name)
        if lab.id == "series-wise-validation":
            for name in ("table3.json", "evidence.md"):
                shutil.copy2(lab.source_dir / name, download_dir / name)
        if lab.id in {"storewide-shelf-decomposition", "assortment-replenishment-hard-constraints", "shelf-placement-options"}:
            shutil.copy2(lab.source_dir / "interactive.html", download_dir / "interactive.html")
        if lab.id in {"reasoncast-agentic-demand-forecasting", "retailbench-long-horizon-store-agents"}:
            # Hash the exact copied bytes; the sidecars are excluded to avoid self-reference.
            implementation = {"status": "content-hash", "algorithm": "sha256", "runtime": "javascript",
                              "files": {name: hashlib.sha256((download_dir / name).read_bytes()).hexdigest()
                                        for name in ("model.js", "interactive.js", "run.py")}}
            manifest = json.dumps(implementation, sort_keys=True)
            (download_dir / "implementation.json").write_text(manifest + "\n", encoding="utf-8")
            (download_dir / "implementation.js").write_text(
                "window.ReferenceImplementation = " + manifest + ";\n", encoding="utf-8")
        helper = papers / "_toy_common.py"
        if helper.is_file():
            shutil.copy2(helper, site / "downloads" / "_toy_common.py")
        rendered_figures = []
        for figure in lab.figures:
            source = lab.source_dir / figure["path"]
            destination = figures_out / lab.id / figure["path"]
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
            rendered_figures.append({**figure, "url": f"../figures/{lab.id}/{figure['path']}"})
        local_experiment_files = [name for name in ("plot.py", "author-orderbook.csv", "table3.json")
                                  if (lab.source_dir / name).is_file()]
        if lab.id == "discounted-perishables-forecast":
            local_experiment_files += ["interactive.html", "evidence.md"]
        if lab.id == "deep-cross-division":
            local_experiment_files += ["interactive.html", "test.cjs", "evidence.md"]
        if lab.id == "fafe-goyal-multilocation-newsvendor":
            local_experiment_files += ["interactive.html"]
        if lab.id == "featurearc-inherited-defects-chain-gates":
            local_experiment_files += ["render.py", "interactive.js"]
        sections = paper_sections(lab)
        html = paper_template.render(
            lab=lab,
            shelf_guide=shelf_available and lab.id in shelf_ids,
            explorer_axes=explorer_axes(lab.id),
            explorer_display=explorer_view(lab.id, (lab.results or {}).get("explorer")),
            sections=sections,
            reader_guide=reader_guide_download(lab, sections),
            verification_keys=VERIFICATION_KEYS,
            verification_labels=VERIFICATION_LABELS,
            verification_status_labels=VERIFICATION_STATUS_LABELS,
            topic_labels=TOPIC_LABELS,
            figures=rendered_figures,
            local_experiment_files=local_experiment_files,
            standalone_toy=not (lab.source_dir / "run.py").is_file() or "_toy_common" not in (lab.source_dir / "run.py").read_text(encoding="utf-8"),
        )
        (papers_out / f"{lab.slug}.html").write_text(html, encoding="utf-8")

    # Drop stale generated paper pages that no longer have a lab.
    live = {f"{lab.slug}.html" for lab in labs}
    for existing in papers_out.glob("*.html"):
        if existing.name not in live:
            existing.unlink()


def _add_build_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="Project root (directory that contains papers/). Default: cwd, then package root.",
    )
    parser.add_argument(
        "--papers",
        type=Path,
        default=None,
        help="Papers directory (default: <root>/papers)",
    )
    parser.add_argument(
        "--out",
        "--site",
        dest="out",
        type=Path,
        default=None,
        help="Output directory (default: <root>/site)",
    )


def run_build(args: argparse.Namespace) -> int:
    try:
        build(root=args.root, papers_dir=args.papers, site_dir=args.out)
    except LabError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Direct entry: `python -m paper_lab.build`."""
    parser = argparse.ArgumentParser(
        prog="python -m paper_lab.build",
        description="Generate the Interactive Research Library static site from papers/*/lab.yaml.",
    )
    _add_build_args(parser)
    args = parser.parse_args(list(argv) if argv is not None else None)
    return run_build(args)


def cli(argv: Sequence[str] | None = None) -> int:
    """Console script entry: `paper-lab` / `paper-lab build`."""
    parser = argparse.ArgumentParser(
        prog="paper-lab",
        description="Interactive Research Library generator. HTML is generated from lab.yaml; do not edit site/ by hand.",
    )
    sub = parser.add_subparsers(dest="cmd")
    build_parser = sub.add_parser(
        "build",
        help="Read papers/*/lab.yaml and write site/",
    )
    _add_build_args(build_parser)

    raw = list(argv) if argv is not None else sys.argv[1:]
    if not raw:
        raw = ["build"]
    args = parser.parse_args(raw)
    if args.cmd == "build":
        return run_build(args)
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
