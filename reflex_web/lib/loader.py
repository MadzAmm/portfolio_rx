from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
CONTENT_DIR = Path(__file__).resolve().parent.parent / "content"
DATA_CONTENT_DIR = PROJECT_ROOT / "data" / "content"
CMS_STORAGE_PATH = PROJECT_ROOT / "data" / "portfolio_cms.json"

_SLUG_RE = re.compile(r"[^a-z0-9]+")
_EYEBROW_CASE_NUM_RE = re.compile(r"(?i)\b(CASE\s+STUDY\s+)(\d+)\b")


def sync_eyebrow_index(eyebrow: str, old_label: str, new_index: str) -> str:
    text = str(eyebrow or "").strip()
    target = str(new_index or "").strip()
    if not text or not target:
        return text
    old = str(old_label or "").strip()

    def _repl(match: re.Match[str]) -> str:
        found = match.group(2)
        if old:
            same_raw = found == old
            same_num = found.isdigit() and old.isdigit() and int(found) == int(old)
            if not (same_raw or same_num):
                return match.group(0)
        return f"{match.group(1)}{target}"

    return _EYEBROW_CASE_NUM_RE.sub(_repl, text, count=1)

_SCALAR_OVERRIDES: tuple[tuple[str, str], ...] = (
    ("index", "label"),
    ("title", "title"),
    ("category", "category"),
    ("year", "year"),
    ("metric_badge", "metric_badge"),
    ("summary", "summary"),
    ("problem", "problem"),
    ("architecture", "architecture"),
    ("impact", "impact"),
)

_LINK_OVERRIDES: tuple[tuple[str, str], ...] = (
    ("repo_url", "repo"),
    ("demo_url", "demo"),
    ("demo_label", "demo_label"),
)

_CACHE_SIG: tuple[Any, ...] | None = None
_CACHE_BLUEPRINTS: dict[str, dict[str, Any]] = {}
_CACHE_SOURCES: dict[str, str] = {}
_CACHE_PROJECTS: dict[str, dict[str, Any]] = {}
_CACHE_SUMMARIES: list[dict[str, Any]] = []


def normalize_slug(value: str) -> str:
    raw = str(value or "").strip().lower()
    raw = raw.split("?", 1)[0].split("#", 1)[0]
    if raw.startswith("/projects/"):
        raw = raw.removeprefix("/projects/")
    raw = raw.strip("/")
    return _SLUG_RE.sub("-", raw).strip("-")


def derive_project_slug(project: dict[str, Any]) -> str:
    explicit = normalize_slug(str(project.get("slug") or ""))
    if explicit:
        return explicit

    demo_url = str(project.get("demo_url") or "").strip()
    if demo_url.startswith("/projects/"):
        from_demo = normalize_slug(demo_url)
        if from_demo:
            return from_demo

    project_id = str(project.get("id") or "").strip()
    if project_id.lower().startswith("proj-"):
        project_id = project_id[5:]
    return normalize_slug(project_id)


def _file_sig(path: Path) -> tuple[str, int, int] | None:
    try:
        st = path.stat()
    except OSError:
        return None
    return (str(path), st.st_mtime_ns, st.st_size)


def _compute_signature() -> tuple[Any, ...]:
    content_sigs: list[tuple[str, int, int]] = []
    for folder in (CONTENT_DIR, DATA_CONTENT_DIR):
        if not folder.exists():
            continue
        for path in sorted(folder.glob("*.json")):
            sig = _file_sig(path)
            if sig is not None:
                content_sigs.append(sig)
    return (tuple(content_sigs), _file_sig(CMS_STORAGE_PATH))


def _read_blueprints() -> tuple[dict[str, dict[str, Any]], dict[str, str]]:
    blueprints: dict[str, dict[str, Any]] = {}
    sources: dict[str, str] = {}

    for source_name, folder in (("git", CONTENT_DIR), ("runtime", DATA_CONTENT_DIR)):
        if not folder.exists():
            continue
        for path in sorted(folder.glob("*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if not isinstance(data, dict):
                continue
            slug = normalize_slug(str(data.get("slug") or path.stem))
            if not slug:
                continue
            data["slug"] = slug
            blueprints[slug] = data
            sources[slug] = source_name

    return blueprints, sources


def _read_cms_projects() -> list[dict[str, Any]]:
    if not CMS_STORAGE_PATH.exists():
        return []
    try:
        raw = json.loads(CMS_STORAGE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    if not isinstance(raw, dict):
        return []
    projects = raw.get("projects")
    if not isinstance(projects, list):
        return []
    return [item for item in projects if isinstance(item, dict)]


def _merge_project(
    slug: str,
    cms_item: dict[str, Any],
    blueprint: dict[str, Any] | None,
) -> dict[str, Any]:
    if blueprint is not None:
        resolved = copy.deepcopy(blueprint)
        resolved["slug"] = slug

        old_label = str(blueprint.get("label") or "").strip()
        for cms_key, target_key in _SCALAR_OVERRIDES:
            val = str(cms_item.get(cms_key) or "").strip()
            if val:
                resolved[target_key] = val

        cms_index = str(cms_item.get("index") or "").strip()
        if cms_index and resolved.get("eyebrow"):
            resolved["eyebrow"] = sync_eyebrow_index(
                str(resolved.get("eyebrow") or ""), old_label, cms_index
            )

        raw_stack = cms_item.get("stack")
        if isinstance(raw_stack, list):
            cleaned_stack = [str(s).strip() for s in raw_stack if str(s).strip()]
            if cleaned_stack:
                resolved["tags"] = cleaned_stack

        existing_links = resolved.get("links")
        links = dict(existing_links) if isinstance(existing_links, dict) else {}
        for cms_key, link_key in _LINK_OVERRIDES:
            val = str(cms_item.get(cms_key) or "").strip()
            if val:
                links[link_key] = val
        resolved["links"] = links
        return resolved

    label = str(cms_item.get("index") or "").strip()
    category = str(cms_item.get("category") or "Data").strip()
    year = str(cms_item.get("year") or "2026").strip()
    eyebrow = (
        f"CASE STUDY {label} | {category.upper()} · {year}"
        if label
        else f"{category.upper()} · {year}"
    )
    raw_stack = cms_item.get("stack")
    tags = (
        [str(s).strip() for s in raw_stack if str(s).strip()]
        if isinstance(raw_stack, list)
        else []
    )
    return {
        "slug": slug,
        "label": label,
        "eyebrow": eyebrow,
        "title": str(cms_item.get("title") or slug).strip(),
        "accent_word": "",
        "category": category,
        "year": year,
        "metric_badge": str(cms_item.get("metric_badge") or "").strip(),
        "summary": str(cms_item.get("summary") or "").strip(),
        "problem": str(cms_item.get("problem") or "").strip(),
        "architecture": str(cms_item.get("architecture") or "").strip(),
        "impact": str(cms_item.get("impact") or "").strip(),
        "tags": tags,
        "links": {
            "repo": str(cms_item.get("repo_url") or "").strip(),
            "demo": str(cms_item.get("demo_url") or "").strip(),
            "demo_label": str(cms_item.get("demo_label") or "").strip(),
            "streamlit": "",
            "notebook": "",
            "dataset": "",
            "embed": "",
        },
    }


def _build_summaries(projects: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "slug": slug,
            "label": item.get("label", ""),
            "title": item.get("title", slug),
            "summary": item.get("summary", ""),
            "tags": item.get("tags", []),
            "year": item.get("year", ""),
            "links": item.get("links", {}),
        }
        for slug, item in projects.items()
    ]


def _ensure_loaded(force: bool = False) -> None:
    global _CACHE_SIG, _CACHE_BLUEPRINTS, _CACHE_SOURCES
    global _CACHE_PROJECTS, _CACHE_SUMMARIES

    sig = _compute_signature()
    if not force and _CACHE_SIG == sig:
        return

    blueprints, sources = _read_blueprints()
    cms_projects = _read_cms_projects()

    catalog: dict[str, dict[str, Any]] = {}
    seen_slugs: set[str] = set()

    for cms_item in cms_projects:
        slug = derive_project_slug(cms_item)
        if not slug or slug in seen_slugs:
            continue
        seen_slugs.add(slug)
        enabled = bool(cms_item.get("enable_detail_page", False))
        if not enabled:
            continue
        blueprint = blueprints.get(slug)
        catalog[slug] = _merge_project(slug, cms_item, blueprint)

    for slug, blueprint in blueprints.items():
        if slug in seen_slugs:
            continue
        catalog[slug] = copy.deepcopy(blueprint)
        seen_slugs.add(slug)

    _CACHE_SIG = sig
    _CACHE_BLUEPRINTS = blueprints
    _CACHE_SOURCES = sources
    _CACHE_PROJECTS = catalog
    _CACHE_SUMMARIES = _build_summaries(catalog)


def reload_catalog() -> None:
    _ensure_loaded(force=True)


def get_projects() -> dict[str, dict[str, Any]]:
    _ensure_loaded()
    return _CACHE_PROJECTS


def get_project(slug: str) -> dict[str, Any]:
    _ensure_loaded()
    return _CACHE_PROJECTS.get(normalize_slug(slug), {})


def get_summaries() -> list[dict[str, Any]]:
    _ensure_loaded()
    return _CACHE_SUMMARIES


def get_blueprint_slugs() -> set[str]:
    _ensure_loaded()
    return set(_CACHE_BLUEPRINTS.keys())


def has_blueprint(slug: str) -> bool:
    normalized = normalize_slug(slug)
    if not normalized:
        return False
    _ensure_loaded()
    return normalized in _CACHE_BLUEPRINTS


def get_blueprint_source(slug: str) -> str:
    normalized = normalize_slug(slug)
    if not normalized:
        return "none"
    _ensure_loaded()
    return _CACHE_SOURCES.get(normalized, "none")


def get_blueprint_raw(slug: str) -> dict[str, Any]:
    normalized = normalize_slug(slug)
    if not normalized:
        return {}
    _ensure_loaded()
    return copy.deepcopy(_CACHE_BLUEPRINTS.get(normalized, {}))


def get_blueprint_effective(slug: str) -> dict[str, Any]:
    normalized = normalize_slug(slug)
    if not normalized:
        return {}
    _ensure_loaded()
    blueprint = _CACHE_BLUEPRINTS.get(normalized)
    cms_item = next(
        (item for item in _read_cms_projects() if derive_project_slug(item) == normalized),
        None,
    )
    if cms_item is not None:
        return _merge_project(normalized, cms_item, blueprint)
    return copy.deepcopy(blueprint) if blueprint is not None else {}


def _find_runtime_files(clean_slug: str) -> list[Path]:
    if not DATA_CONTENT_DIR.exists():
        return []
    root = DATA_CONTENT_DIR.resolve()
    matches: list[Path] = []
    for path in sorted(DATA_CONTENT_DIR.glob("*.json")):
        resolved = path.resolve()
        if resolved.parent != root:
            continue
        file_slug = normalize_slug(path.stem)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and data.get("slug"):
                file_slug = normalize_slug(str(data["slug"]))
        except (OSError, json.JSONDecodeError):
            pass
        if file_slug == clean_slug:
            matches.append(resolved)
    return matches


def save_runtime_blueprint(slug: str, data: dict[str, Any]) -> tuple[bool, str]:
    clean_slug = normalize_slug(slug)
    if not clean_slug:
        return False, "Slug tidak valid."
    if not isinstance(data, dict):
        return False, "Root JSON harus berupa objek {...}."

    payload = copy.deepcopy(data)
    payload["slug"] = clean_slug

    root = DATA_CONTENT_DIR.resolve()
    root.mkdir(parents=True, exist_ok=True)
    target = (root / f"{clean_slug}.json").resolve()
    if target.parent != root:
        return False, "Path slug ditolak."

    for stale in _find_runtime_files(clean_slug):
        if stale != target:
            stale.unlink(missing_ok=True)

    tmp = target.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(target)
    reload_catalog()
    return True, f"Blueprint '{clean_slug}.json' tersimpan dan langsung aktif."


def delete_runtime_blueprint(slug: str) -> tuple[bool, str]:
    clean_slug = normalize_slug(slug)
    if not clean_slug:
        return False, "Slug tidak valid."

    removed = 0
    for path in _find_runtime_files(clean_slug):
        path.unlink(missing_ok=True)
        removed += 1

    reload_catalog()
    if removed == 0:
        return False, "Tidak ada override runtime yang dapat dihapus."

    fallback = get_blueprint_source(clean_slug)
    if fallback == "git":
        return (
            True,
            f"Override runtime dihapus. Kembali ke baseline Git '{clean_slug}'.",
        )
    return True, f"Blueprint runtime '{clean_slug}.json' dihapus."
