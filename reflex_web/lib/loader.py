import json
from pathlib import Path

CONTENT_DIR = Path(__file__).resolve().parent.parent / "content"


def _load_all() -> dict[str, dict]:
    catalog: dict[str, dict] = {}
    if not CONTENT_DIR.exists():
        return catalog
    for path in sorted(CONTENT_DIR.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        slug = data.get("slug", path.stem)
        catalog[slug] = data
    return catalog


# Konstanta global read-only (1x di RAM)
PROJECTS: dict[str, dict] = _load_all()

SUMMARIES: list[dict] = [
    {
        "slug": slug,
        "label": item.get("label", ""),
        "title": item.get("title", slug),
        "summary": item.get("summary", ""),
        "tags": item.get("tags", []),
        "year": item.get("year", ""),
        "links": item.get("links", {}),
    }
    for slug, item in PROJECTS.items()
]
