from typing import Any
from urllib.parse import unquote
import reflex as rx
from dataclasses import dataclass, field

from reflex_web.lib.loader import get_project, get_projects, get_summaries
from reflex_web.components.blocks import (
    BriefCardItem,
    InsightItem,
    KpiItem,
    ModelLeaderboardRow,
    ResourceLink,
    StatTestRow,
)


def _as_bool(val: Any) -> bool:
    if isinstance(val, bool):
        return val
    return str(val).strip().lower() in {"true", "1", "yes"}


def _as_float(val: Any, default: float = 0.0) -> float:
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


def _fmt_num(val: float, decimals: int = 0) -> str:
    if decimals <= 0:
        return f"{int(round(val)):,}"
    return f"{val:,.{decimals}f}"


def _compute_agg(values: list[float], agg: str, threshold: float = 0.0) -> float:
    if agg == "sum":
        return sum(values)
    if agg == "mean":
        return sum(values) / len(values) if values else 0.0
    if agg == "min":
        return min(values) if values else 0.0
    if agg == "max":
        return max(values) if values else 0.0
    if agg == "count":
        return float(len(values))
    if agg == "count_gte":
        return float(sum(1 for v in values if v >= threshold))
    if agg == "count_lte":
        return float(sum(1 for v in values if v <= threshold))
    return 0.0


@dataclass
class LabTableCell:
    text: str = ""
    bold: bool = False
    mono: bool = True
    accent: bool = False


@dataclass
class LabTableRow:
    cells: list[LabTableCell] = field(default_factory=list)


class ProjectDetailState(rx.State):
    current_slug: str = ""
    show_embed: bool = False

    # Generic schema-driven interactive lab state
    lab_filter_value: str = "All"
    lab_s1_val: float = 0.0
    lab_s2_val: float = 0.0
    lab_x_key: str = ""
    lab_chart_mode: str = "composed"

    def _extract_slug(self) -> str:
        # 1) Path utama dari ReflexURL.path ("/projects/<slug>")
        url_obj = getattr(self.router, "url", None)
        url_path = str(getattr(url_obj, "path", "") or "").strip("/")
        if url_path.startswith("projects/"):
            segment = url_path.split("/", 1)[1].split("/", 1)[0]
            if segment and segment != "[slug]":
                return unquote(segment).strip()

        # 2) Fallback: router_data["query"]["slug"]
        query = (self.router_data or {}).get("query", {}) or {}
        q_slug = query.get("slug", "")
        if isinstance(q_slug, list):
            q_slug = q_slug[0] if q_slug else ""
        if q_slug and q_slug != "[slug]":
            return unquote(str(q_slug)).strip()

        # 3) Fallback: DynamicRouteVar "slug" yang dipasang add_page
        dyn_slug = getattr(self, "slug", "")
        if isinstance(dyn_slug, str) and dyn_slug and dyn_slug != "[slug]":
            return unquote(dyn_slug).strip()

        return ""

    def _item(self) -> dict[str, Any]:
        return get_project(self.current_slug)

    def _lab_cfg(self) -> dict[str, Any]:
        raw = self._item().get("lab")
        return raw if isinstance(raw, dict) else {}

    def _lab_rows(self) -> list[dict[str, Any]]:
        raw = self._item().get("rows") or []
        return [r for r in raw if isinstance(r, dict)]

    def _lab_sliders(self) -> list[dict[str, Any]]:
        raw = self._lab_cfg().get("sliders") or []
        return [s for s in raw if isinstance(s, dict)]

    def _slider_cfg(self, idx: int) -> dict[str, Any]:
        sliders = self._lab_sliders()
        return sliders[idx] if idx < len(sliders) else {}

    def _slider_default(self, cfg_dict: dict[str, Any]) -> float:
        if not cfg_dict:
            return 0.0
        if "default" in cfg_dict:
            return _as_float(cfg_dict.get("default"))
        op = str(cfg_dict.get("op", "lte")).strip().lower()
        return _as_float(cfg_dict.get("max" if op == "lte" else "min", 0.0))

    def _init_lab_defaults(self):
        lab = self._lab_cfg()
        if not lab:
            self.lab_filter_value = "All"
            self.lab_s1_val = 0.0
            self.lab_s2_val = 0.0
            self.lab_x_key = ""
            self.lab_chart_mode = "composed"
            return

        filt = lab.get("filter") or {}
        self.lab_filter_value = str(filt.get("all_label", "All") or "All")
        self.lab_s1_val = self._slider_default(self._slider_cfg(0))
        self.lab_s2_val = self._slider_default(self._slider_cfg(1))

        primary = lab.get("primary_chart") or {}
        x_opts = [x for x in (primary.get("x_options") or []) if isinstance(x, dict)]
        self.lab_x_key = str(x_opts[0].get("key", "") or "") if x_opts else ""
        self.lab_chart_mode = str(primary.get("default_mode", "composed") or "composed")

    def _lab_filtered_rows(self) -> list[dict[str, Any]]:
        rows = self._lab_rows()
        lab = self._lab_cfg()
        if not rows or not lab:
            return []

        filt = lab.get("filter") or {}
        f_key = str(filt.get("key", "") or "").strip()
        all_label = str(filt.get("all_label", "All") or "All")

        s1 = self._slider_cfg(0)
        s2 = self._slider_cfg(1)

        out: list[dict[str, Any]] = []
        for r in rows:
            if f_key and self.lab_filter_value != all_label:
                if str(r.get(f_key, "")) != self.lab_filter_value:
                    continue

            if s1 and s1.get("key"):
                v = _as_float(r.get(str(s1["key"])))
                op = str(s1.get("op", "lte")).strip().lower()
                if (op == "lte" and v > self.lab_s1_val) or (
                    op == "gte" and v < self.lab_s1_val
                ):
                    continue

            if s2 and s2.get("key"):
                v = _as_float(r.get(str(s2["key"])))
                op = str(s2.get("op", "gte")).strip().lower()
                if (op == "lte" and v > self.lab_s2_val) or (
                    op == "gte" and v < self.lab_s2_val
                ):
                    continue

            out.append(r)

        primary = lab.get("primary_chart") or {}
        x_opts = [x for x in (primary.get("x_options") or []) if isinstance(x, dict)]
        sort_key = self.lab_x_key or (
            str(x_opts[0].get("key", "") or "") if x_opts else ""
        )
        if sort_key:
            out.sort(key=lambda row: _as_float(row.get(sort_key, 0.0)))
        return out

    def _summary_pos(self) -> int:
        for idx, entry in enumerate(get_summaries()):
            if entry.get("slug") == self.current_slug:
                return idx
        return -1

    @rx.event
    def load_project(self):
        self.current_slug = self._extract_slug()
        self.show_embed = False
        self._init_lab_defaults()

    @rx.event
    def toggle_embed(self):
        self.show_embed = not self.show_embed

    @rx.event
    def set_lab_filter(self, value: str):
        self.lab_filter_value = value

    @rx.event
    def set_lab_s1(self, val: list[int | float]):
        if val:
            self.lab_s1_val = float(val[0])

    @rx.event
    def set_lab_s2(self, val: list[int | float]):
        if val:
            self.lab_s2_val = float(val[0])

    @rx.event
    def set_lab_x_key(self, key: str):
        self.lab_x_key = key

    @rx.event
    def set_lab_chart_mode(self, mode: str):
        self.lab_chart_mode = mode

    @rx.event
    def reset_lab_filters(self):
        self._init_lab_defaults()

    @rx.var
    def project_exists(self) -> bool:
        return bool(self.current_slug) and self.current_slug in get_projects()

    @rx.var
    def has_lab(self) -> bool:
        return bool(self._lab_cfg()) and bool(self._lab_rows())

    # --- Header & Metadata (Sections 1-2) ---
    @rx.var
    def eyebrow(self) -> str:
        item = self._item()
        if not item:
            return ""
        custom = str(item.get("eyebrow", "") or "").strip()
        if custom:
            return custom
        label = str(item.get("label", "") or "").strip()
        category = str(item.get("category", "") or "").strip().upper()
        parts = [
            p for p in [f"CASE STUDY {label}" if label else "CASE STUDY", category] if p
        ]
        return " | ".join(parts)

    @rx.var
    def title(self) -> str:
        return str(self._item().get("title", "") or self.current_slug)

    @rx.var
    def title_lines(self) -> list[str]:
        t = str(self._item().get("title", "") or self.current_slug).strip()
        return [t] if t else []

    @rx.var
    def accent_word(self) -> str:
        return str(self._item().get("accent_word", "") or "").strip()

    @rx.var
    def summary(self) -> str:
        return str(self._item().get("summary", "") or "")

    @rx.var
    def category(self) -> str:
        return str(self._item().get("category", "") or "")

    @rx.var
    def year(self) -> str:
        return str(self._item().get("year", "") or "")

    @rx.var
    def metric_badge(self) -> str:
        return str(self._item().get("metric_badge", "") or "")

    @rx.var
    def updated_at(self) -> str:
        return str(self._item().get("updated_at", "") or "")

    @rx.var
    def repo_url(self) -> str:
        links = self._item().get("links") or {}
        return str(links.get("repo", "") or "").strip()

    @rx.var
    def primary_stat_note(self) -> str:
        return str(self._item().get("primary_stat_note", "") or "").strip()

    @rx.var
    def tags(self) -> list[str]:
        raw = self._item().get("tags") or []
        return [str(t) for t in raw if str(t).strip()]

    # --- Section 3: KPIs (reaktif jika lab.kpis ada, statis jika dari JSON) ---
    @rx.var
    def kpis(self) -> list[KpiItem]:
        lab_kpis = self._lab_cfg().get("kpis") or []
        if lab_kpis and self._lab_rows():
            rows = self._lab_filtered_rows()
            out: list[KpiItem] = []
            for entry in lab_kpis:
                if not isinstance(entry, dict):
                    continue
                key = str(entry.get("key", "") or "").strip()
                agg = str(entry.get("agg", "mean") or "mean").strip().lower()
                decimals = int(_as_float(entry.get("decimals", 0)))
                prefix = str(entry.get("prefix", "") or "")
                suffix = str(entry.get("suffix", "") or "")
                threshold = _as_float(entry.get("threshold", 0.0))
                vals = [_as_float(r.get(key)) for r in rows] if key else []
                metric = _compute_agg(vals, agg, threshold) if rows else 0.0
                out.append(
                    KpiItem(
                        label=str(entry.get("label", "") or ""),
                        value=f"{prefix}{_fmt_num(metric, decimals)}{suffix}",
                        sub=str(entry.get("sub", "") or ""),
                        accent=_as_bool(entry.get("accent", False)),
                    )
                )
            return out

        raw = self._item().get("kpis") or []
        out = []
        for entry in raw:
            if not isinstance(entry, dict):
                continue
            out.append(
                KpiItem(
                    label=str(entry.get("label", "") or ""),
                    value=str(entry.get("value", "") or ""),
                    sub=str(entry.get("sub", "") or ""),
                    accent=_as_bool(entry.get("accent", False)),
                )
            )
        return out

    # --- Sections 4-6: Schema-driven Interactive Lab Vars ---
    @rx.var
    def lab_has_filter(self) -> bool:
        filt = self._lab_cfg().get("filter") or {}
        return bool(str(filt.get("key", "") or "").strip())

    @rx.var
    def lab_filter_label(self) -> str:
        filt = self._lab_cfg().get("filter") or {}
        return str(filt.get("label", "FILTER") or "FILTER")

    @rx.var
    def lab_filter_options(self) -> list[str]:
        filt = self._lab_cfg().get("filter") or {}
        f_key = str(filt.get("key", "") or "").strip()
        all_label = str(filt.get("all_label", "All") or "All")
        if not f_key:
            return []

        explicit = filt.get("options") or []
        if explicit:
            opts = [str(o) for o in explicit if str(o).strip()]
            return opts if all_label in opts else [all_label, *opts]

        seen: list[str] = [all_label]
        for r in self._lab_rows():
            val = str(r.get(f_key, "") or "").strip()
            if val and val not in seen:
                seen.append(val)
        return seen

    @rx.var
    def lab_has_s1(self) -> bool:
        return bool(self._slider_cfg(0).get("key"))

    @rx.var
    def lab_s1_label(self) -> str:
        return str(self._slider_cfg(0).get("label", "") or "")

    @rx.var
    def lab_s1_min(self) -> float:
        return _as_float(self._slider_cfg(0).get("min", 0.0))

    @rx.var
    def lab_s1_max(self) -> float:
        return _as_float(self._slider_cfg(0).get("max", 100.0))

    @rx.var
    def lab_s1_step(self) -> float:
        step = _as_float(self._slider_cfg(0).get("step", 1.0), 1.0)
        return step if step > 0 else 1.0

    @rx.var
    def lab_s1_display(self) -> str:
        cfg_d = self._slider_cfg(0)
        if not cfg_d:
            return ""
        dec = int(_as_float(cfg_d.get("decimals", 0)))
        prefix = str(cfg_d.get("prefix", "") or "")
        unit = str(cfg_d.get("unit", "") or "")
        return f"{prefix}{_fmt_num(self.lab_s1_val, dec)}{unit}"

    @rx.var
    def lab_has_s2(self) -> bool:
        return bool(self._slider_cfg(1).get("key"))

    @rx.var
    def lab_s2_label(self) -> str:
        return str(self._slider_cfg(1).get("label", "") or "")

    @rx.var
    def lab_s2_min(self) -> float:
        return _as_float(self._slider_cfg(1).get("min", 0.0))

    @rx.var
    def lab_s2_max(self) -> float:
        return _as_float(self._slider_cfg(1).get("max", 100.0))

    @rx.var
    def lab_s2_step(self) -> float:
        step = _as_float(self._slider_cfg(1).get("step", 1.0), 1.0)
        return step if step > 0 else 1.0

    @rx.var
    def lab_s2_display(self) -> str:
        cfg_d = self._slider_cfg(1)
        if not cfg_d:
            return ""
        dec = int(_as_float(cfg_d.get("decimals", 0)))
        prefix = str(cfg_d.get("prefix", "") or "")
        unit = str(cfg_d.get("unit", "") or "")
        return f"{prefix}{_fmt_num(self.lab_s2_val, dec)}{unit}"

    @rx.var
    def lab_has_primary_chart(self) -> bool:
        primary = self._lab_cfg().get("primary_chart") or {}
        series = [s for s in (primary.get("series") or []) if isinstance(s, dict)]
        return bool(series)

    @rx.var
    def lab_primary_eyebrow(self) -> str:
        primary = self._lab_cfg().get("primary_chart") or {}
        return str(primary.get("eyebrow", "PRIMARY XY TELEMETRY") or "")

    @rx.var
    def lab_primary_title(self) -> str:
        primary = self._lab_cfg().get("primary_chart") or {}
        x_opts = [x for x in (primary.get("x_options") or []) if isinstance(x, dict)]
        for opt in x_opts:
            if str(opt.get("key", "")) == self.lab_x_key:
                t = str(opt.get("title", "") or "").strip()
                if t:
                    return t
        if x_opts and x_opts[0].get("title"):
            return str(x_opts[0]["title"])
        return str(primary.get("title", "") or "")

    @rx.var
    def lab_controls_panel_label(self) -> str:
        primary = self._lab_cfg().get("primary_chart") or {}
        return str(primary.get("controls_label", "X-AXIS DRIVER & GEOMETRY") or "")

    @rx.var
    def lab_x_options(self) -> list[dict[str, str]]:
        primary = self._lab_cfg().get("primary_chart") or {}
        out: list[dict[str, str]] = []
        for opt in primary.get("x_options") or []:
            if not isinstance(opt, dict):
                continue
            k = str(opt.get("key", "") or "").strip()
            lbl = str(opt.get("label", k) or k).strip()
            if k:
                out.append({"key": k, "label": lbl})
        return out

    @rx.var
    def lab_primary_y1_label(self) -> str:
        primary = self._lab_cfg().get("primary_chart") or {}
        series = [s for s in (primary.get("series") or []) if isinstance(s, dict)]
        return str(series[0].get("label", "") or "") if len(series) >= 1 else ""

    @rx.var
    def lab_primary_y2_label(self) -> str:
        primary = self._lab_cfg().get("primary_chart") or {}
        series = [s for s in (primary.get("series") or []) if isinstance(s, dict)]
        return str(series[1].get("label", "") or "") if len(series) >= 2 else ""

    @rx.var
    def lab_primary_has_y2(self) -> bool:
        primary = self._lab_cfg().get("primary_chart") or {}
        series = [s for s in (primary.get("series") or []) if isinstance(s, dict)]
        return len(series) >= 2 and bool(series[1].get("key"))

    @rx.var
    def lab_primary_data(self) -> list[dict[str, Any]]:
        primary = self._lab_cfg().get("primary_chart") or {}
        series = [s for s in (primary.get("series") or []) if isinstance(s, dict)]
        if not series:
            return []
        x_opts = [x for x in (primary.get("x_options") or []) if isinstance(x, dict)]
        x_key = self.lab_x_key or (str(x_opts[0].get("key", "")) if x_opts else "")
        y1_key = str(series[0].get("key", "") or "")
        y2_key = str(series[1].get("key", "") or "") if len(series) >= 2 else ""

        out: list[dict[str, Any]] = []
        for r in self._lab_filtered_rows():
            item: dict[str, Any] = {
                "x": r.get(x_key, "") if x_key else "",
                "y1": _as_float(r.get(y1_key, 0.0)) if y1_key else 0.0,
            }
            if y2_key:
                item["y2"] = _as_float(r.get(y2_key, 0.0))
            out.append(item)
        return out

    @rx.var
    def lab_has_secondary_chart(self) -> bool:
        sec = self._lab_cfg().get("secondary_chart") or {}
        series = [s for s in (sec.get("series") or []) if isinstance(s, dict)]
        return bool(str(sec.get("group_by", "") or "").strip()) and bool(series)

    @rx.var
    def lab_secondary_eyebrow(self) -> str:
        sec = self._lab_cfg().get("secondary_chart") or {}
        return str(sec.get("eyebrow", "GROUPED AGGREGATION") or "")

    @rx.var
    def lab_secondary_title(self) -> str:
        sec = self._lab_cfg().get("secondary_chart") or {}
        return str(sec.get("title", "") or "")

    @rx.var
    def lab_secondary_g1_label(self) -> str:
        sec = self._lab_cfg().get("secondary_chart") or {}
        series = [s for s in (sec.get("series") or []) if isinstance(s, dict)]
        return str(series[0].get("label", "") or "") if len(series) >= 1 else ""

    @rx.var
    def lab_secondary_g2_label(self) -> str:
        sec = self._lab_cfg().get("secondary_chart") or {}
        series = [s for s in (sec.get("series") or []) if isinstance(s, dict)]
        return str(series[1].get("label", "") or "") if len(series) >= 2 else ""

    @rx.var
    def lab_secondary_has_g2(self) -> bool:
        sec = self._lab_cfg().get("secondary_chart") or {}
        series = [s for s in (sec.get("series") or []) if isinstance(s, dict)]
        return len(series) >= 2 and bool(series[1].get("key"))

    @rx.var
    def lab_secondary_data(self) -> list[dict[str, Any]]:
        sec = self._lab_cfg().get("secondary_chart") or {}
        group_key = str(sec.get("group_by", "") or "").strip()
        series = [s for s in (sec.get("series") or []) if isinstance(s, dict)]
        if not group_key or not series:
            return []

        buckets: dict[str, list[dict[str, Any]]] = {}
        for r in self._lab_filtered_rows():
            g = str(r.get(group_key, "") or "").strip()
            if g:
                buckets.setdefault(g, []).append(r)

        out: list[dict[str, Any]] = []
        s1 = series[0]
        s2 = series[1] if len(series) >= 2 else None
        for g_name, items in buckets.items():
            row: dict[str, Any] = {"group": g_name}
            vals1 = [_as_float(i.get(str(s1.get("key", "")))) for i in items]
            dec1 = int(_as_float(s1.get("decimals", 1)))
            row["g1"] = round(
                _compute_agg(
                    vals1,
                    str(s1.get("agg", "mean")),
                    _as_float(s1.get("threshold", 0.0)),
                ),
                dec1,
            )
            if s2 and s2.get("key"):
                vals2 = [_as_float(i.get(str(s2.get("key", "")))) for i in items]
                dec2 = int(_as_float(s2.get("decimals", 2)))
                row["g2"] = round(
                    _compute_agg(
                        vals2,
                        str(s2.get("agg", "mean")),
                        _as_float(s2.get("threshold", 0.0)),
                    ),
                    dec2,
                )
            out.append(row)
        return out

    @rx.var
    def lab_has_table(self) -> bool:
        tbl = self._lab_cfg().get("table") or {}
        cols = [c for c in (tbl.get("columns") or []) if isinstance(c, dict)]
        return bool(cols)

    @rx.var
    def lab_table_eyebrow(self) -> str:
        tbl = self._lab_cfg().get("table") or {}
        return str(tbl.get("eyebrow", "DATA LEDGER") or "")

    @rx.var
    def lab_table_title(self) -> str:
        tbl = self._lab_cfg().get("table") or {}
        return str(tbl.get("title", "Node-Level Breakdown") or "")

    @rx.var
    def lab_table_headers(self) -> list[str]:
        tbl = self._lab_cfg().get("table") or {}
        return [
            str(c.get("label", c.get("key", "")) or "")
            for c in (tbl.get("columns") or [])
            if isinstance(c, dict)
        ]

    @rx.var
    def lab_table_rows(self) -> list[LabTableRow]:
        tbl = self._lab_cfg().get("table") or {}
        cols = [c for c in (tbl.get("columns") or []) if isinstance(c, dict)]
        if not cols:
            return []

        rows_out: list[LabTableRow] = []
        for r in self._lab_filtered_rows():
            cells: list[LabTableCell] = []
            for c in cols:
                key = str(c.get("key", "") or "")
                raw = r.get(key, "")
                if "decimals" in c and c["decimals"] is not None:
                    val_str = _fmt_num(_as_float(raw), int(_as_float(c["decimals"])))
                else:
                    val_str = str(raw)
                prefix = str(c.get("prefix", "") or "")
                suffix = str(c.get("suffix", "") or "")
                cells.append(
                    LabTableCell(
                        text=f"{prefix}{val_str}{suffix}",
                        bold=_as_bool(c.get("bold", False)),
                        mono=_as_bool(c.get("mono", True)),
                        accent=_as_bool(c.get("accent", False)),
                    )
                )
            rows_out.append(LabTableRow(cells=cells))
        return rows_out

    # --- Section 7: Context & Methodology Brief ---
    @rx.var
    def brief_items(self) -> list[BriefCardItem]:
        item = self._item()
        mapping = [
            ("PROBLEM", str(item.get("problem", "") or "").strip()),
            ("SCOPE & DATASET", str(item.get("scope", "") or "").strip()),
            ("ARCHITECTURE & METHOD", str(item.get("architecture", "") or "").strip()),
            ("IMPACT", str(item.get("impact", "") or "").strip()),
        ]
        items: list[BriefCardItem] = []
        counter = 1
        for label, content in mapping:
            if content:
                items.append(
                    BriefCardItem(index=f"0{counter}", label=label, content=content)
                )
                counter += 1
        return items

    # --- Section 8: Live App & Resource Bar ---
    @rx.var
    def resources(self) -> list[ResourceLink]:
        links = self._item().get("links") or {}
        if not isinstance(links, dict):
            return []

        self_path = f"/projects/{self.current_slug}"
        streamlit = str(links.get("streamlit", "") or "").strip()
        demo = str(links.get("demo", "") or "").strip()
        demo_label = str(links.get("demo_label", "") or "").strip()
        notebook = str(links.get("notebook", "") or "").strip()
        dataset = str(links.get("dataset", "") or "").strip()

        out: list[ResourceLink] = []
        if streamlit:
            out.append(
                ResourceLink(
                    label="LIVE PREDICTOR ↗",
                    url=streamlit,
                    is_external=streamlit.startswith(("http://", "https://")),
                    accent=True,
                )
            )
        if demo and demo.rstrip("/") != self_path.rstrip("/"):
            ext = demo.startswith(("http://", "https://"))
            label_base = (demo_label or "LIVE DEMO").upper()
            out.append(
                ResourceLink(
                    label=f"{label_base} ↗" if ext else label_base,
                    url=demo,
                    is_external=ext,
                    accent=not bool(streamlit),
                )
            )
        if notebook:
            out.append(
                ResourceLink(
                    label="NOTEBOOK ↗",
                    url=notebook,
                    is_external=notebook.startswith(("http://", "https://")),
                    accent=False,
                )
            )
        if dataset:
            out.append(
                ResourceLink(
                    label="DATASET / KAGGLE ↗",
                    url=dataset,
                    is_external=dataset.startswith(("http://", "https://")),
                    accent=False,
                )
            )
        return out

    @rx.var
    def embed_url(self) -> str:
        links = self._item().get("links") or {}
        if not isinstance(links, dict):
            return ""
        url = str(links.get("embed", "") or "").strip()
        if url.startswith(("http://", "https://")):
            return url
        return ""

    # --- Section 9: Statistical Test Summary Ledger ---
    @rx.var
    def stat_tests(self) -> list[StatTestRow]:
        raw = self._item().get("stat_tests") or []
        out: list[StatTestRow] = []
        for entry in raw:
            if not isinstance(entry, dict):
                continue
            out.append(
                StatTestRow(
                    test_name=str(entry.get("test_name", "") or ""),
                    variables=str(entry.get("variables", "") or ""),
                    statistic=str(entry.get("statistic", "") or ""),
                    p_value=str(entry.get("p_value", "") or ""),
                    effect_size=str(entry.get("effect_size", "") or ""),
                    decision=str(entry.get("decision", "") or ""),
                    is_significant=_as_bool(entry.get("is_significant", False)),
                )
            )
        return out

    # --- Section 10: Model Leaderboard & Diagnostics ---
    @rx.var
    def model_leaderboard(self) -> list[ModelLeaderboardRow]:
        raw = self._item().get("model_leaderboard") or []
        out: list[ModelLeaderboardRow] = []
        for entry in raw:
            if not isinstance(entry, dict):
                continue
            out.append(
                ModelLeaderboardRow(
                    model=str(entry.get("model", "") or ""),
                    primary_metric=str(entry.get("primary_metric", "") or ""),
                    primary_value=str(entry.get("primary_value", "") or ""),
                    secondary_metric=str(entry.get("secondary_metric", "") or ""),
                    secondary_value=str(entry.get("secondary_value", "") or ""),
                    status=str(entry.get("status", "") or ""),
                    is_best=_as_bool(entry.get("is_best", False)),
                )
            )
        return out

    @rx.var
    def feature_importance(self) -> list[dict[str, Any]]:
        raw = self._item().get("feature_importance") or []
        out: list[dict[str, Any]] = []
        for entry in raw:
            if not isinstance(entry, dict):
                continue
            name = str(entry.get("feature", "") or "").strip()
            if not name:
                continue
            out.append(
                {
                    "feature": name,
                    "importance": _as_float(entry.get("importance", 0.0)),
                }
            )
        return out

    @rx.var
    def diagnostics_image_url(self) -> str:
        return str(self._item().get("diagnostics_image_url", "") or "").strip()

    @rx.var
    def diagnostics_caption(self) -> str:
        return str(self._item().get("diagnostics_caption", "") or "").strip()

    # --- Section 11: Key Insights & Recommendations ---
    @rx.var
    def insights(self) -> list[InsightItem]:
        raw = self._item().get("insights") or []
        out: list[InsightItem] = []
        for entry in raw:
            if not isinstance(entry, dict):
                continue
            out.append(
                InsightItem(
                    tag=str(entry.get("tag", "") or ""),
                    title=str(entry.get("title", "") or ""),
                    detail=str(entry.get("detail", "") or ""),
                )
            )
        return out

    @rx.var
    def limitations(self) -> list[str]:
        raw = self._item().get("limitations") or []
        return [str(line) for line in raw if str(line).strip()]

    @rx.var
    def recommendations(self) -> list[InsightItem]:
        raw = self._item().get("recommendations") or []
        out: list[InsightItem] = []
        for entry in raw:
            if not isinstance(entry, dict):
                continue
            out.append(
                InsightItem(
                    tag=str(entry.get("tag", "") or ""),
                    title=str(entry.get("title", "") or ""),
                    detail=str(entry.get("detail", "") or ""),
                )
            )
        return out

    # --- Section 12: Prev / Next Navigation dari SUMMARIES ---
    @rx.var
    def prev_slug(self) -> str:
        summaries = get_summaries()
        pos = self._summary_pos()
        if len(summaries) >= 2 and pos >= 0:
            return str(summaries[(pos - 1) % len(summaries)].get("slug", "") or "")
        return ""

    @rx.var
    def prev_title(self) -> str:
        summaries = get_summaries()
        pos = self._summary_pos()
        if len(summaries) >= 2 and pos >= 0:
            return str(summaries[(pos - 1) % len(summaries)].get("title", "") or "")
        return ""

    @rx.var
    def next_slug(self) -> str:
        summaries = get_summaries()
        pos = self._summary_pos()
        if len(summaries) >= 2 and pos >= 0:
            return str(summaries[(pos + 1) % len(summaries)].get("slug", "") or "")
        return ""

    @rx.var
    def next_title(self) -> str:
        summaries = get_summaries()
        pos = self._summary_pos()
        if len(summaries) >= 2 and pos >= 0:
            return str(summaries[(pos + 1) % len(summaries)].get("title", "") or "")
        return ""
