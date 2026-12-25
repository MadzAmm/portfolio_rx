from __future__ import annotations

import copy
import csv
import io
import json
import re
from dataclasses import dataclass
from typing import Any

_INT_RE = re.compile(r"^-?(?:0|[1-9][0-9]*)$")
_FLOAT_RE = re.compile(r"^-?[0-9]+\.[0-9]+$")


@dataclass
class BpTextItem:
    text: str = ""


@dataclass
class BpNarrativeItem:
    tag: str = ""
    title: str = ""
    detail: str = ""


@dataclass
class BpStatTestItem:
    test_name: str = ""
    variables: str = ""
    statistic: str = ""
    p_value: str = ""
    effect_size: str = ""
    decision: str = ""
    is_significant: bool = False


@dataclass
class BpModelRowItem:
    model: str = ""
    primary_metric: str = "RMSE"
    primary_value: str = ""
    secondary_metric: str = "R2"
    secondary_value: str = ""
    status: str = ""
    is_best: bool = False


@dataclass
class BpFeatureItem:
    feature: str = ""
    importance: str = "0.0"


@dataclass
class BpSliderItem:
    key: str = ""
    label: str = ""
    op: str = "lte"
    min_val: str = "0"
    max_val: str = "100"
    step: str = "1"
    default_val: str = "100"
    decimals: str = "0"
    prefix: str = ""
    unit: str = ""


@dataclass
class BpKpiDefItem:
    label: str = ""
    key: str = ""
    agg: str = "mean"
    decimals: str = "0"
    sub: str = ""
    accent: bool = False


@dataclass
class BpChartXOptItem:
    key: str = ""
    label: str = ""
    title: str = ""


@dataclass
class BpChartSeriesItem:
    key: str = ""
    label: str = ""


@dataclass
class BpSecondarySeriesItem:
    key: str = ""
    label: str = ""
    agg: str = "mean"
    decimals: str = "1"


@dataclass
class BpTableColItem:
    key: str = ""
    label: str = ""
    suffix: str = ""
    bold: bool = False
    mono: bool = False
    accent: bool = False


def _s(val: Any) -> str:
    return "" if val is None else str(val)


def _num_str(val: Any, default: str = "0") -> str:
    if isinstance(val, bool) or val is None:
        return default
    return str(val)


def _to_float(val: str, default: float = 0.0) -> float:
    try:
        return float(str(val).strip())
    except (TypeError, ValueError):
        return default


def _to_int(val: str, default: int = 0) -> int:
    try:
        return int(round(float(str(val).strip())))
    except (TypeError, ValueError):
        return default


def _to_num(val: str, default: int | float = 0) -> int | float:
    raw = str(val).strip()
    if _INT_RE.match(raw):
        return int(raw)
    try:
        f = float(raw)
        return int(f) if f.is_integer() and "." not in raw else f
    except (TypeError, ValueError):
        return default


def _merge_item(
    old: dict[str, Any] | None,
    updates: dict[str, Any],
    optional_defaults: dict[str, Any] | None = None,
) -> dict[str, Any]:
    merged = dict(old) if isinstance(old, dict) else {}
    opt = optional_defaults or {}
    for k, v in updates.items():
        if k in opt and (old is None or k not in old) and v == opt[k]:
            continue
        merged[k] = v
    return merged


def _merge_by_key(
    existing: Any,
    built: list[dict[str, Any]],
    key_field: str = "key",
    optional_defaults: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    old_map: dict[str, dict[str, Any]] = {}
    if isinstance(existing, list):
        for item in existing:
            if isinstance(item, dict) and str(item.get(key_field) or "").strip():
                old_map[str(item[key_field]).strip()] = item

    out: list[dict[str, Any]] = []
    for item in built:
        k = str(item.get(key_field) or "").strip()
        out.append(_merge_item(old_map.get(k), item, optional_defaults))
    return out


def format_rows_meta(rows: list[dict[str, Any]]) -> tuple[int, str, str]:
    clean = [r for r in rows if isinstance(r, dict)]
    if not clean:
        return 0, "", ""
    cols: list[str] = []
    for row in clean[:20]:
        for k in row.keys():
            ks = str(k)
            if ks not in cols:
                cols.append(ks)
    preview = json.dumps(clean[:3], ensure_ascii=False, indent=2)
    if len(preview) > 1600:
        preview = preview[:1600] + "\n..."
    return len(clean), ", ".join(cols), preview


def parse_rows_upload(
    filename: str, content: bytes
) -> tuple[list[dict[str, Any]], str]:
    ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        return [], "File encoding must be UTF-8."

    if ext == "json":
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError as exc:
            return [], f"Invalid JSON rows (line {exc.lineno}): {exc.msg}"
        if isinstance(parsed, dict) and isinstance(parsed.get("rows"), list):
            parsed = parsed["rows"]
        if not isinstance(parsed, list):
            return (
                [],
                "JSON rows must be an array [...] or an object containing a 'rows' key.",
            )
        rows = [r for r in parsed if isinstance(r, dict)]
        return rows, ""

    if ext == "csv":
        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames:
            return [], "CSV header is empty."
        rows: list[dict[str, Any]] = []
        for raw_row in reader:
            row: dict[str, Any] = {}
            for k, v in raw_row.items():
                if k is None:
                    continue
                val = (v or "").strip()
                if _INT_RE.match(val):
                    row[k.strip()] = int(val)
                elif _FLOAT_RE.match(val):
                    row[k.strip()] = float(val)
                else:
                    row[k.strip()] = val
            if row:
                rows.append(row)
        return rows, ""

    return [], "Dataset format must be .csv or .json."


def dict_to_blueprint_fields(raw: dict[str, Any]) -> dict[str, Any]:
    links = raw.get("links") if isinstance(raw.get("links"), dict) else {}
    lab = raw.get("lab") if isinstance(raw.get("lab"), dict) else {}
    lab_filter = lab.get("filter") if isinstance(lab.get("filter"), dict) else {}
    primary = (
        lab.get("primary_chart") if isinstance(lab.get("primary_chart"), dict) else {}
    )
    secondary = (
        lab.get("secondary_chart")
        if isinstance(lab.get("secondary_chart"), dict)
        else {}
    )
    table = lab.get("table") if isinstance(lab.get("table"), dict) else {}

    rows_raw = raw.get("rows") if isinstance(raw.get("rows"), list) else []
    rows_count, rows_cols_csv, rows_preview = format_rows_meta(rows_raw)

    filter_opts = lab_filter.get("options")
    opts_csv = (
        ", ".join(str(x).strip() for x in filter_opts if str(x).strip())
        if isinstance(filter_opts, list)
        else ""
    )

    return {
        "bp_eyebrow": _s(raw.get("eyebrow")),
        "bp_accent_word": _s(raw.get("accent_word")),
        "bp_updated_at": _s(raw.get("updated_at")),
        "bp_primary_stat_note": _s(raw.get("primary_stat_note")),
        "bp_scope": _s(raw.get("scope")),
        "bp_diagnostics_image_url": _s(raw.get("diagnostics_image_url")),
        "bp_diagnostics_caption": _s(raw.get("diagnostics_caption")),
        "bp_link_streamlit": _s(links.get("streamlit")),
        "bp_link_notebook": _s(links.get("notebook")),
        "bp_link_dataset": _s(links.get("dataset")),
        "bp_link_embed": _s(links.get("embed")),
        "bp_insights": [
            BpNarrativeItem(
                tag=_s(x.get("tag")),
                title=_s(x.get("title")),
                detail=_s(x.get("detail")),
            )
            for x in (raw.get("insights") or [])
            if isinstance(x, dict)
        ],
        "bp_recommendations": [
            BpNarrativeItem(
                tag=_s(x.get("tag")),
                title=_s(x.get("title")),
                detail=_s(x.get("detail")),
            )
            for x in (raw.get("recommendations") or [])
            if isinstance(x, dict)
        ],
        "bp_limitations": [
            BpTextItem(text=_s(x)) for x in (raw.get("limitations") or []) if _s(x)
        ],
        "bp_stat_tests": [
            BpStatTestItem(
                test_name=_s(x.get("test_name")),
                variables=_s(x.get("variables")),
                statistic=_s(x.get("statistic")),
                p_value=_s(x.get("p_value")),
                effect_size=_s(x.get("effect_size")),
                decision=_s(x.get("decision")),
                is_significant=bool(x.get("is_significant", False)),
            )
            for x in (raw.get("stat_tests") or [])
            if isinstance(x, dict)
        ],
        "bp_model_leaderboard": [
            BpModelRowItem(
                model=_s(x.get("model")),
                primary_metric=_s(x.get("primary_metric")),
                primary_value=_s(x.get("primary_value")),
                secondary_metric=_s(x.get("secondary_metric")),
                secondary_value=_s(x.get("secondary_value")),
                status=_s(x.get("status")),
                is_best=bool(x.get("is_best", False)),
            )
            for x in (raw.get("model_leaderboard") or [])
            if isinstance(x, dict)
        ],
        "bp_feature_importance": [
            BpFeatureItem(
                feature=_s(x.get("feature")),
                importance=_num_str(x.get("importance"), "0.0"),
            )
            for x in (raw.get("feature_importance") or [])
            if isinstance(x, dict)
        ],
        "bp_lab_filter_key": _s(lab_filter.get("key")),
        "bp_lab_filter_label": _s(lab_filter.get("label")),
        "bp_lab_filter_all_label": _s(lab_filter.get("all_label")) or "All",
        "bp_lab_filter_options_csv": opts_csv,
        "bp_lab_sliders": [
            BpSliderItem(
                key=_s(x.get("key")),
                label=_s(x.get("label")),
                op=_s(x.get("op")) or "lte",
                min_val=_num_str(x.get("min"), "0"),
                max_val=_num_str(x.get("max"), "100"),
                step=_num_str(x.get("step"), "1"),
                default_val=_num_str(x.get("default"), "100"),
                decimals=_num_str(x.get("decimals"), "0"),
                prefix=_s(x.get("prefix")),
                unit=_s(x.get("unit")),
            )
            for x in (lab.get("sliders") or [])
            if isinstance(x, dict)
        ],
        "bp_lab_kpis": [
            BpKpiDefItem(
                label=_s(x.get("label")),
                key=_s(x.get("key")),
                agg=_s(x.get("agg")) or "mean",
                decimals=_num_str(x.get("decimals"), "0"),
                sub=_s(x.get("sub")),
                accent=bool(x.get("accent", False)),
            )
            for x in (lab.get("kpis") or [])
            if isinstance(x, dict)
        ],
        "bp_primary_eyebrow": _s(primary.get("eyebrow")),
        "bp_primary_controls_label": _s(primary.get("controls_label")),
        "bp_primary_default_mode": _s(primary.get("default_mode")) or "composed",
        "bp_primary_x_options": [
            BpChartXOptItem(
                key=_s(x.get("key")),
                label=_s(x.get("label")),
                title=_s(x.get("title")),
            )
            for x in (primary.get("x_options") or [])
            if isinstance(x, dict)
        ],
        "bp_primary_series": [
            BpChartSeriesItem(key=_s(x.get("key")), label=_s(x.get("label")))
            for x in (primary.get("series") or [])
            if isinstance(x, dict)
        ],
        "bp_secondary_eyebrow": _s(secondary.get("eyebrow")),
        "bp_secondary_title": _s(secondary.get("title")),
        "bp_secondary_group_by": _s(secondary.get("group_by")),
        "bp_secondary_series": [
            BpSecondarySeriesItem(
                key=_s(x.get("key")),
                label=_s(x.get("label")),
                agg=_s(x.get("agg")) or "mean",
                decimals=_num_str(x.get("decimals"), "1"),
            )
            for x in (secondary.get("series") or [])
            if isinstance(x, dict)
        ],
        "bp_table_eyebrow": _s(table.get("eyebrow")),
        "bp_table_title": _s(table.get("title")),
        "bp_table_columns": [
            BpTableColItem(
                key=_s(x.get("key")),
                label=_s(x.get("label")),
                suffix=_s(x.get("suffix")),
                bold=bool(x.get("bold", False)),
                mono=bool(x.get("mono", False)),
                accent=bool(x.get("accent", False)),
            )
            for x in (table.get("columns") or [])
            if isinstance(x, dict)
        ],
        "bp_rows_count": rows_count,
        "bp_rows_columns_csv": rows_cols_csv,
        "bp_rows_preview": rows_preview,
    }


def build_blueprint_dict(
    base_raw: dict[str, Any],
    slug: str,
    fields: dict[str, Any],
    replace_rows: bool = False,
    pending_rows: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    doc = copy.deepcopy(base_raw) if isinstance(base_raw, dict) else {}
    doc["slug"] = slug

    doc["eyebrow"] = str(fields["bp_eyebrow"]).strip()
    doc["accent_word"] = str(fields["bp_accent_word"]).strip()
    doc["updated_at"] = str(fields["bp_updated_at"]).strip()
    doc["primary_stat_note"] = str(fields["bp_primary_stat_note"]).strip()
    doc["scope"] = str(fields["bp_scope"]).strip()
    doc["diagnostics_image_url"] = str(fields["bp_diagnostics_image_url"]).strip()
    doc["diagnostics_caption"] = str(fields["bp_diagnostics_caption"]).strip()

    existing_links = doc.get("links") if isinstance(doc.get("links"), dict) else {}
    links = dict(existing_links)
    links["streamlit"] = str(fields["bp_link_streamlit"]).strip()
    links["notebook"] = str(fields["bp_link_notebook"]).strip()
    links["dataset"] = str(fields["bp_link_dataset"]).strip()
    links["embed"] = str(fields["bp_link_embed"]).strip()
    doc["links"] = links

    doc["insights"] = [
        {
            "tag": x.tag.strip(),
            "title": x.title.strip(),
            "detail": x.detail.strip(),
        }
        for x in fields["bp_insights"]
        if x.title.strip() or x.detail.strip()
    ]
    doc["recommendations"] = [
        {
            "tag": x.tag.strip(),
            "title": x.title.strip(),
            "detail": x.detail.strip(),
        }
        for x in fields["bp_recommendations"]
        if x.title.strip() or x.detail.strip()
    ]
    doc["limitations"] = [
        x.text.strip() for x in fields["bp_limitations"] if x.text.strip()
    ]

    doc["stat_tests"] = [
        {
            "test_name": x.test_name.strip(),
            "variables": x.variables.strip(),
            "statistic": x.statistic.strip(),
            "p_value": x.p_value.strip(),
            "effect_size": x.effect_size.strip(),
            "decision": x.decision.strip(),
            "is_significant": bool(x.is_significant),
        }
        for x in fields["bp_stat_tests"]
        if x.test_name.strip()
    ]
    doc["model_leaderboard"] = [
        {
            "model": x.model.strip(),
            "primary_metric": x.primary_metric.strip(),
            "primary_value": x.primary_value.strip(),
            "secondary_metric": x.secondary_metric.strip(),
            "secondary_value": x.secondary_value.strip(),
            "status": x.status.strip(),
            "is_best": bool(x.is_best),
        }
        for x in fields["bp_model_leaderboard"]
        if x.model.strip()
    ]
    doc["feature_importance"] = [
        {
            "feature": x.feature.strip(),
            "importance": _to_float(x.importance, 0.0),
        }
        for x in fields["bp_feature_importance"]
        if x.feature.strip()
    ]

    if replace_rows:
        doc["rows"] = list(pending_rows or [])
    elif "rows" not in doc or not isinstance(doc["rows"], list):
        doc["rows"] = []

    base_lab = doc.get("lab") if isinstance(doc.get("lab"), dict) else {}
    has_lab_input = bool(
        str(fields["bp_lab_filter_key"]).strip()
        or fields["bp_lab_sliders"]
        or fields["bp_lab_kpis"]
        or fields["bp_primary_x_options"]
        or fields["bp_primary_series"]
        or str(fields["bp_secondary_group_by"]).strip()
        or fields["bp_secondary_series"]
        or fields["bp_table_columns"]
    )

    if has_lab_input or base_lab:
        lab = dict(base_lab)

        old_filter = lab.get("filter") if isinstance(lab.get("filter"), dict) else None
        opts = [
            o.strip()
            for o in str(fields["bp_lab_filter_options_csv"]).split(",")
            if o.strip()
        ]
        lab["filter"] = _merge_item(
            old_filter,
            {
                "key": str(fields["bp_lab_filter_key"]).strip(),
                "label": str(fields["bp_lab_filter_label"]).strip(),
                "all_label": str(fields["bp_lab_filter_all_label"]).strip() or "All",
                "options": opts,
            },
            {"all_label": "All"},
        )

        built_sliders = [
            {
                "key": x.key.strip(),
                "label": x.label.strip(),
                "op": x.op.strip() or "lte",
                "min": _to_num(x.min_val, 0),
                "max": _to_num(x.max_val, 100),
                "step": _to_num(x.step, 1),
                "default": _to_num(x.default_val, 100),
                "decimals": _to_int(x.decimals, 0),
                "prefix": x.prefix,
                "unit": x.unit,
            }
            for x in fields["bp_lab_sliders"]
            if x.key.strip()
        ]
        lab["sliders"] = _merge_by_key(
            base_lab.get("sliders"),
            built_sliders,
            optional_defaults={"op": "lte", "decimals": 0, "prefix": "", "unit": ""},
        )

        built_kpis = [
            {
                "label": x.label.strip(),
                "key": x.key.strip(),
                "agg": x.agg.strip() or "mean",
                "decimals": _to_int(x.decimals, 0),
                "sub": x.sub.strip(),
                "accent": bool(x.accent),
            }
            for x in fields["bp_lab_kpis"]
            if x.key.strip() or x.label.strip()
        ]
        lab["kpis"] = _merge_by_key(
            base_lab.get("kpis"),
            built_kpis,
            optional_defaults={
                "agg": "mean",
                "decimals": 0,
                "sub": "",
                "accent": False,
            },
        )

        old_primary = (
            lab.get("primary_chart")
            if isinstance(lab.get("primary_chart"), dict)
            else None
        )
        built_x = [
            {"key": x.key.strip(), "label": x.label.strip(), "title": x.title.strip()}
            for x in fields["bp_primary_x_options"]
            if x.key.strip()
        ]
        built_p_series = [
            {"key": x.key.strip(), "label": x.label.strip()}
            for x in fields["bp_primary_series"]
            if x.key.strip()
        ]
        lab["primary_chart"] = _merge_item(
            old_primary,
            {
                "eyebrow": str(fields["bp_primary_eyebrow"]).strip(),
                "controls_label": str(fields["bp_primary_controls_label"]).strip(),
                "default_mode": str(fields["bp_primary_default_mode"]).strip()
                or "composed",
                "x_options": _merge_by_key(
                    old_primary.get("x_options") if old_primary else None, built_x
                ),
                "series": _merge_by_key(
                    old_primary.get("series") if old_primary else None, built_p_series
                ),
            },
            {"default_mode": "composed"},
        )

        old_secondary = (
            lab.get("secondary_chart")
            if isinstance(lab.get("secondary_chart"), dict)
            else None
        )
        built_s_series = [
            {
                "key": x.key.strip(),
                "label": x.label.strip(),
                "agg": x.agg.strip() or "mean",
                "decimals": _to_int(x.decimals, 1),
            }
            for x in fields["bp_secondary_series"]
            if x.key.strip()
        ]
        lab["secondary_chart"] = _merge_item(
            old_secondary,
            {
                "eyebrow": str(fields["bp_secondary_eyebrow"]).strip(),
                "title": str(fields["bp_secondary_title"]).strip(),
                "group_by": str(fields["bp_secondary_group_by"]).strip(),
                "series": _merge_by_key(
                    old_secondary.get("series") if old_secondary else None,
                    built_s_series,
                    optional_defaults={"agg": "mean", "decimals": 1},
                ),
            },
        )

        old_table = lab.get("table") if isinstance(lab.get("table"), dict) else None
        built_cols = [
            {
                "key": x.key.strip(),
                "label": x.label.strip(),
                "suffix": x.suffix,
                "bold": bool(x.bold),
                "mono": bool(x.mono),
                "accent": bool(x.accent),
            }
            for x in fields["bp_table_columns"]
            if x.key.strip()
        ]
        lab["table"] = _merge_item(
            old_table,
            {
                "eyebrow": str(fields["bp_table_eyebrow"]).strip(),
                "title": str(fields["bp_table_title"]).strip(),
                "columns": _merge_by_key(
                    old_table.get("columns") if old_table else None,
                    built_cols,
                    optional_defaults={
                        "suffix": "",
                        "bold": False,
                        "mono": False,
                        "accent": False,
                    },
                ),
            },
        )

        doc["lab"] = lab

    return doc
