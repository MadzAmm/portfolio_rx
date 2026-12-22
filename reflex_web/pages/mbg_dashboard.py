import reflex as rx
from reflex_web.state import PortfolioState
from reflex_web.states.mbg import MbgState, MBG_CLUSTERS as CLUSTERS
from reflex_web.components.blocks import kpi_tile, filter_chip
from reflex_web.styles import COLORS, CONTAINER_STYLE, MONO_LABEL
from reflex_web.components.navbar import navbar
from reflex_web.components.motion import (
    smooth_scroll,
    page_transition,
    interactive_button,
    rolling_link,
    wave_text_reveal,
)

cfg = PortfolioState.site_config

MBG_UI_CSS = """
.radix-themes .rt-SliderRoot.mbg-slider,
.radix-themes .mbg-slider .rt-SliderRoot {
  min-height: 22px;
  cursor: pointer;
}
.radix-themes .rt-SliderRoot.mbg-slider .rt-SliderTrack,
.radix-themes .mbg-slider .rt-SliderTrack {
  height: 8px !important;
  box-sizing: border-box !important;
  background-color: color-mix(in srgb, var(--theme-ink, #121212) 16%, var(--theme-bg, #F4F3EF)) !important;
  border: 1px solid var(--theme-ink, #121212) !important;
  border-radius: 0px !important;
  box-shadow: none !important;
  overflow: hidden;
}
.radix-themes .rt-SliderRoot.mbg-slider .rt-SliderRange,
.radix-themes .mbg-slider .rt-SliderRange {
  background-color: var(--mbg-accent, var(--theme-accent, #D94E28)) !important;
  border-radius: 0px !important;
}
.radix-themes .rt-SliderRoot.mbg-slider .rt-SliderThumb,
.radix-themes .mbg-slider .rt-SliderThumb {
  width: 16px !important;
  height: 16px !important;
  background-color: var(--theme-bg, #F4F3EF) !important;
  border: 2px solid var(--theme-ink, #121212) !important;
  border-radius: 0px !important;
  box-shadow: 2px 2px 0px var(--mbg-accent, var(--theme-accent, #D94E28)) !important;
  cursor: grab;
}
.radix-themes .rt-SliderRoot.mbg-slider .rt-SliderThumb:active,
.radix-themes .mbg-slider .rt-SliderThumb:active {
  cursor: grabbing;
}
.radix-themes .rt-SliderRoot.mbg-slider .rt-SliderThumb:focus-visible,
.radix-themes .mbg-slider .rt-SliderThumb:focus-visible {
  outline: 2px solid var(--mbg-accent, var(--theme-accent, #D94E28)) !important;
  outline-offset: 2px !important;
}
.radix-themes .rt-SliderRoot.mbg-slider .rt-SliderThumb::before,
.radix-themes .rt-SliderRoot.mbg-slider .rt-SliderThumb::after,
.radix-themes .mbg-slider .rt-SliderThumb::before,
.radix-themes .mbg-slider .rt-SliderThumb::after {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
}

.mbg-table-scroll {
  width: 100%;
  max-width: 100%;
  max-height: 310px;
  overflow: auto;
  overscroll-behavior: contain;
  scrollbar-width: none;
  -ms-overflow-style: none;
  border-bottom: 1px solid var(--theme-border, #C9C5B8);
  background-color: var(--theme-bg, #F4F3EF);
  background-image:
    linear-gradient(to bottom, var(--theme-bg, #F4F3EF) 35%, color-mix(in srgb, var(--theme-bg, #F4F3EF) 0%, transparent)),
    linear-gradient(to top, var(--theme-bg, #F4F3EF) 35%, color-mix(in srgb, var(--theme-bg, #F4F3EF) 0%, transparent)),
    linear-gradient(to right, var(--theme-bg, #F4F3EF) 35%, color-mix(in srgb, var(--theme-bg, #F4F3EF) 0%, transparent)),
    linear-gradient(to left, var(--theme-bg, #F4F3EF) 35%, color-mix(in srgb, var(--theme-bg, #F4F3EF) 0%, transparent)),
    linear-gradient(to bottom, color-mix(in srgb, var(--theme-ink, #121212) 9%, transparent), transparent),
    linear-gradient(to top, color-mix(in srgb, var(--theme-ink, #121212) 9%, transparent), transparent),
    linear-gradient(to right, color-mix(in srgb, var(--theme-ink, #121212) 9%, transparent), transparent),
    linear-gradient(to left, color-mix(in srgb, var(--theme-ink, #121212) 9%, transparent), transparent);
  background-position:
    0 40px,
    0 100%,
    0 0,
    100% 0,
    0 40px,
    0 100%,
    0 0,
    100% 0;
  background-size:
    100% 26px,
    100% 26px,
    26px 100%,
    26px 100%,
    100% 10px,
    100% 10px,
    10px 100%,
    10px 100%;
  background-repeat:
    repeat-x, repeat-x, repeat-y, repeat-y,
    repeat-x, repeat-x, repeat-y, repeat-y;
  background-attachment:
    local, local, local, local,
    scroll, scroll, scroll, scroll;
}
.mbg-table-scroll::-webkit-scrollbar {
  display: none;
  width: 0;
  height: 0;
}
.mbg-table-scroll .rt-TableRoot,
.mbg-table-scroll .rt-ScrollAreaRoot,
.mbg-table-scroll .rt-ScrollAreaViewport {
  overflow: visible !important;
  height: auto !important;
  max-height: none !important;
  width: max-content !important;
  min-width: 100% !important;
  background: transparent !important;
}
.mbg-table-scroll .rt-ScrollAreaViewport > div {
  display: block !important;
  width: max-content !important;
  min-width: 100% !important;
}
.mbg-table-scroll .rt-ScrollAreaScrollbar,
.mbg-table-scroll .rt-ScrollAreaCorner {
  display: none !important;
}
.mbg-table-scroll .rt-TableRootTable {
  width: max-content !important;
  min-width: 100% !important;
  background: transparent !important;
}
.mbg-table-scroll tbody,
.mbg-table-scroll tbody tr,
.mbg-table-scroll tbody td {
  background: transparent !important;
  background-color: transparent !important;
}
.mbg-table-scroll th,
.mbg-table-scroll td {
  white-space: nowrap;
}
.mbg-table-scroll thead th {
  position: sticky;
  top: 0;
  z-index: 2;
  height: 40px;
  padding: 0 12px;
  vertical-align: middle;
  box-sizing: border-box;
  background-color: var(--theme-bg, #F4F3EF) !important;
  box-shadow: inset 0 -1px 0 var(--theme-ink, #121212);
}
"""


def _recharts_tooltip() -> rx.Component:
    return rx.recharts.tooltip(
        content_style={
            "backgroundColor": COLORS["bg"],
            "border": f"1px solid {COLORS['ink']}",
            "borderRadius": "0px",
            "boxShadow": f"3px 3px 0px {COLORS['ink']}",
            "color": COLORS["ink"],
            "fontFamily": "'JetBrains Mono', monospace",
            "fontSize": "11px",
            "padding": "10px 12px",
        },
        label_style={
            "color": COLORS["ink"],
            "fontFamily": "'JetBrains Mono', monospace",
            "fontSize": "11px",
            "fontWeight": "700",
            "marginBottom": "6px",
        },
        item_style={
            "color": COLORS["ink"],
            "fontFamily": "'JetBrains Mono', monospace",
            "fontSize": "11px",
            "padding": "2px 0px",
        },
    )


def _cluster_chip(cluster: str) -> rx.Component:
    return filter_chip(
        cluster,
        active=MbgState.selected_cluster == cluster,
        on_click=MbgState.set_cluster(cluster),
    )


def _x_metric_button(label: str, value: str) -> rx.Component:
    return filter_chip(
        label,
        active=MbgState.x_metric == value,
        on_click=MbgState.set_x_metric(value),
        accent=True,
    )


def _chart_mode_button(label: str, mode: str) -> rx.Component:
    return filter_chip(
        label,
        active=MbgState.chart_mode == mode,
        on_click=MbgState.set_chart_mode(mode),
    )


def _primary_xy_chart() -> rx.Component:
    x_key = MbgState.x_metric
    common_children = [
        rx.recharts.cartesian_grid(
            stroke_dasharray="3 3",
            stroke=COLORS["border"],
        ),
        rx.recharts.x_axis(
            data_key=x_key,
            stroke=COLORS["ink"],
            tick={"fontSize": 11, "fontFamily": "JetBrains Mono, monospace"},
        ),
        rx.recharts.y_axis(
            stroke=COLORS["ink"],
            tick={"fontSize": 11, "fontFamily": "JetBrains Mono, monospace"},
        ),
        _recharts_tooltip(),
        rx.recharts.legend(),
    ]

    composed_view = rx.recharts.responsive_container(
        rx.recharts.composed_chart(
            rx.recharts.area(
                data_key="spoilage_index",
                name="Spoilage Risk Index",
                stroke=cfg.accent_color,
                fill=cfg.accent_color,
                fill_opacity=0.16,
                type_="monotone",
            ),
            rx.recharts.line(
                data_key="plate_waste_pct",
                name="Plate Waste (%)",
                stroke=COLORS["ink"],
                stroke_width=2.5,
                type_="monotone",
                dot={"r": 4},
            ),
            *common_children,
            data=MbgState.filtered_data,
            margin={"top": 12, "right": 20, "left": 0, "bottom": 8},
        ),
        width="100%",
        height=360,
    )

    bar_view = rx.recharts.responsive_container(
        rx.recharts.bar_chart(
            rx.recharts.bar(
                data_key="plate_waste_pct",
                name="Plate Waste (%)",
                fill=COLORS["ink"],
            ),
            rx.recharts.bar(
                data_key="spoilage_index",
                name="Spoilage Risk Index",
                fill=cfg.accent_color,
            ),
            *common_children,
            data=MbgState.filtered_data,
            margin={"top": 12, "right": 20, "left": 0, "bottom": 8},
        ),
        width="100%",
        height=360,
    )

    area_view = rx.recharts.responsive_container(
        rx.recharts.area_chart(
            rx.recharts.area(
                data_key="spoilage_index",
                name="Spoilage Risk Index",
                stroke=cfg.accent_color,
                fill=cfg.accent_color,
                fill_opacity=0.22,
                type_="monotone",
            ),
            rx.recharts.area(
                data_key="plate_waste_pct",
                name="Plate Waste (%)",
                stroke=COLORS["ink"],
                fill=COLORS["ink"],
                fill_opacity=0.12,
                type_="monotone",
            ),
            *common_children,
            data=MbgState.filtered_data,
            margin={"top": 12, "right": 20, "left": 0, "bottom": 8},
        ),
        width="100%",
        height=360,
    )

    return rx.cond(
        MbgState.chart_mode == "bar",
        bar_view,
        rx.cond(
            MbgState.chart_mode == "area",
            area_view,
            composed_view,
        ),
    )


def _cluster_xy_chart() -> rx.Component:
    return rx.recharts.responsive_container(
        rx.recharts.bar_chart(
            rx.recharts.cartesian_grid(
                stroke_dasharray="3 3",
                stroke=COLORS["border"],
            ),
            rx.recharts.x_axis(
                data_key="cluster",
                stroke=COLORS["ink"],
                tick={"fontSize": 10, "fontFamily": "JetBrains Mono, monospace"},
            ),
            rx.recharts.y_axis(
                stroke=COLORS["ink"],
                tick={"fontSize": 11, "fontFamily": "JetBrains Mono, monospace"},
            ),
            _recharts_tooltip(),
            rx.recharts.legend(),
            rx.recharts.bar(
                data_key="avg_waste",
                name="Mean Waste (%)",
                fill=cfg.accent_color,
            ),
            rx.recharts.bar(
                data_key="avg_cost_k",
                name="Effective Cost (Rp k)",
                fill=COLORS["ink"],
            ),
            data=MbgState.cluster_summary,
            margin={"top": 12, "right": 16, "left": 0, "bottom": 8},
        ),
        width="100%",
        height=300,
    )


def _audit_row(row: dict) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.text(row["province"], font_weight="600", font_size="0.88rem"),
        ),
        rx.table.cell(
            rx.text(row["cluster"], style=MONO_LABEL),
        ),
        rx.table.cell(
            rx.text(f"{row['transit_min']}m", style=MONO_LABEL),
        ),
        rx.table.cell(
            rx.text(f"{row['arrival_temp_c']}°C", style=MONO_LABEL),
        ),
        rx.table.cell(
            rx.text(
                f"{row['plate_waste_pct']}%",
                style={**MONO_LABEL, "color": cfg.accent_color, "font_weight": "700"},
            ),
        ),
        rx.table.cell(
            rx.text(f"Rp {row['effective_cost_k']}k", style=MONO_LABEL),
        ),
    )


def mbg_dashboard_page() -> rx.Component:
    return smooth_scroll(
        rx.box(
            rx.el.style(MBG_UI_CSS),
            navbar("/projects"),
            page_transition(
                rx.box(
                    # Top Navigation Bar for Case Study
                    rx.flex(
                        rolling_link(
                            "← BACK TO PROJECTS",
                            href="/projects",
                            is_external=False,
                            hover_color=cfg.accent_color,
                            style={
                                **MONO_LABEL,
                                "color": COLORS["ink"],
                                "font_weight": "700",
                            },
                        ),
                        rolling_link(
                            "SOURCE REPOSITORY ↗",
                            href=PortfolioState.site_config.github_url,
                            is_external=True,
                            hover_color=cfg.accent_color,
                            style={
                                **MONO_LABEL,
                                "color": COLORS["muted"],
                                "font_weight": "700",
                            },
                        ),
                        justify="between",
                        align="center",
                        padding_bottom="18px",
                        border_bottom=f"1px solid {COLORS['border']}",
                    ),
                    # Header
                    rx.box(
                        rx.text(
                            "CASE STUDY 01 | INTERACTIVE REFLEX XY TELEMETRY LAB",
                            style={
                                **MONO_LABEL,
                                "color": cfg.accent_color,
                                "font_weight": "700",
                            },
                        ),
                        rx.box(
                            wave_text_reveal(
                                lines=["MBG 2026 Distribution & Waste Telemetry"],
                                accent_word="Telemetry",
                                accent_color=cfg.accent_color,
                                delay=0.12,
                            ),
                            margin_top="10px",
                        ),
                        rx.text(
                            "Eksplorasi interaktif hubungan antara durasi transit logistik, suhu kedatangan "
                            "makanan, indeks risiko pembusukan, serta penalti biaya efektif per porsi lintas klaster regional.",
                            color=COLORS["muted"],
                            max_width="760px",
                            line_height="1.7",
                            margin_top="14px",
                        ),
                        margin_top="28px",
                    ),
                    # KPI Strip
                    rx.grid(
                        kpi_tile(
                            "01 | AUDITED TRAYS",
                            MbgState.total_trays_label,
                            "Sampel porsi tervalidasi pada filter aktif",
                        ),
                        kpi_tile(
                            "02 | MEAN PLATE WASTE",
                            MbgState.avg_waste_label,
                            "Persentase rata-rata sisa makanan",
                            accent=True,
                        ),
                        kpi_tile(
                            "03 | EFFECTIVE COST",
                            MbgState.avg_cost_label,
                            "Biaya efektif per porsi setelah penalti limbah",
                        ),
                        kpi_tile(
                            "04 | HIGH-RISK NODES",
                            MbgState.high_risk_count,
                            "Provinsi dengan Spoilage Index ≥ 50",
                            accent=True,
                        ),
                        columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                        gap="18px",
                        margin_top="32px",
                    ),
                    # Interactive Controls Frame
                    rx.box(
                        rx.flex(
                            rx.box(
                                rx.text("REGIONAL CLUSTER FILTER", style=MONO_LABEL),
                                rx.flex(
                                    *[_cluster_chip(c) for c in CLUSTERS],
                                    wrap="wrap",
                                    gap="8px",
                                    margin_top="10px",
                                ),
                            ),
                            interactive_button(
                                "RESET FILTERS",
                                on_click=MbgState.reset_filters,
                                style={
                                    **MONO_LABEL,
                                    "padding": "8px 14px",
                                    "border": f"1px solid {COLORS['ink']}",
                                    "background_color": "transparent",
                                    "color": COLORS["ink"],
                                    "cursor": "pointer",
                                    "border_radius": "0px",
                                },
                            ),
                            justify="between",
                            align="start",
                            wrap="wrap",
                            gap="16px",
                        ),
                        rx.grid(
                            rx.box(
                                rx.flex(
                                    rx.text("MAX TRANSIT DURATION", style=MONO_LABEL),
                                    rx.text(
                                        f"≤ {MbgState.max_transit} min",
                                        style={
                                            **MONO_LABEL,
                                            "color": cfg.accent_color,
                                            "font_weight": "700",
                                        },
                                    ),
                                    justify="between",
                                ),
                                rx.slider(
                                    value=[MbgState.max_transit],
                                    min=30,
                                    max=150,
                                    step=5,
                                    on_change=MbgState.set_max_transit,
                                    class_name="mbg-slider",
                                    width="100%",
                                    margin_top="12px",
                                ),
                            ),
                            rx.box(
                                rx.flex(
                                    rx.text(
                                        "MIN ARRIVAL TEMPERATURE", style=MONO_LABEL
                                    ),
                                    rx.text(
                                        f"≥ {MbgState.min_temp}°C",
                                        style={
                                            **MONO_LABEL,
                                            "color": cfg.accent_color,
                                            "font_weight": "700",
                                        },
                                    ),
                                    justify="between",
                                ),
                                rx.slider(
                                    value=[MbgState.min_temp],
                                    min=45,
                                    max=68,
                                    step=1,
                                    on_change=MbgState.set_min_temp,
                                    class_name="mbg-slider",
                                    width="100%",
                                    margin_top="12px",
                                ),
                            ),
                            rx.box(
                                rx.text("X-AXIS DRIVER & GEOMETRY", style=MONO_LABEL),
                                rx.flex(
                                    _x_metric_button("Transit (min)", "transit_min"),
                                    _x_metric_button("Temp (°C)", "arrival_temp_c"),
                                    _chart_mode_button("Composed", "composed"),
                                    _chart_mode_button("Bar", "bar"),
                                    _chart_mode_button("Area", "area"),
                                    wrap="wrap",
                                    gap="6px",
                                    margin_top="10px",
                                ),
                            ),
                            columns=rx.breakpoints(initial="1", md="3"),
                            gap="24px",
                            margin_top="22px",
                            padding_top="20px",
                            border_top=f"1px solid {COLORS['border']}",
                        ),
                        padding="24px",
                        background_color=COLORS["bg"],
                        border=f"1px solid {COLORS['ink']}",
                        margin_top="24px",
                    ),
                    # Primary XY Telemetry Chart
                    rx.box(
                        rx.flex(
                            rx.box(
                                rx.text(
                                    "PRIMARY XY TELEMETRY | SPOILAGE INDEX & PLATE WASTE",
                                    style=MONO_LABEL,
                                ),
                                rx.heading(
                                    rx.cond(
                                        MbgState.x_metric == "transit_min",
                                        "Degradasi Kualitas terhadap Durasi Transit (Menit)",
                                        "Sensitivitas Limbah terhadap Suhu Kedatangan (°C)",
                                    ),
                                    size="5",
                                    letter_spacing="-0.02em",
                                    margin_top="6px",
                                ),
                            ),
                            rx.text(
                                "SPEARMAN RHO = +0.94 (p < 0.001)",
                                style={
                                    **MONO_LABEL,
                                    "color": cfg.accent_color,
                                    "font_weight": "700",
                                },
                            ),
                            justify="between",
                            align="center",
                            wrap="wrap",
                            gap="12px",
                            margin_bottom="18px",
                        ),
                        _primary_xy_chart(),
                        padding="26px",
                        background_color=COLORS["surface"],
                        border=f"1px solid {COLORS['ink']}",
                        margin_top="24px",
                    ),
                    # Secondary Grid: Cluster Bar Chart + Provincial Audit Table
                    rx.grid(
                        rx.box(
                            rx.text(
                                "REGIONAL CLUSTER AGGREGATION",
                                style=MONO_LABEL,
                            ),
                            rx.heading(
                                "Waste (%) vs Effective Cost (Rp k)",
                                size="5",
                                letter_spacing="-0.02em",
                                margin_top="6px",
                                margin_bottom="18px",
                            ),
                            _cluster_xy_chart(),
                            min_width="0",
                            padding="clamp(16px, 3vw, 24px)",
                            background_color=COLORS["bg"],
                            border=f"1px solid {COLORS['ink']}",
                        ),
                        rx.box(
                            rx.text(
                                "PROVINCIAL TELEMETRY LEDGER",
                                style=MONO_LABEL,
                            ),
                            rx.heading(
                                "Node-Level Audit Breakdown",
                                size="5",
                                letter_spacing="-0.02em",
                                margin_top="6px",
                                margin_bottom="14px",
                            ),
                            rx.box(
                                rx.table.root(
                                    rx.table.header(
                                        rx.table.row(
                                            rx.table.column_header_cell("PROVINCE"),
                                            rx.table.column_header_cell("CLUSTER"),
                                            rx.table.column_header_cell("TRANSIT"),
                                            rx.table.column_header_cell("TEMP"),
                                            rx.table.column_header_cell("WASTE"),
                                            rx.table.column_header_cell("COST"),
                                        ),
                                    ),
                                    rx.table.body(
                                        rx.foreach(
                                            MbgState.filtered_data,
                                            _audit_row,
                                        ),
                                    ),
                                    width="100%",
                                ),
                                class_name="mbg-table-scroll",
                                width="100%",
                                custom_attrs={"data-lenis-prevent": ""},
                            ),
                            min_width="0",
                            padding="clamp(16px, 3vw, 24px)",
                            background_color=COLORS["bg"],
                            border=f"1px solid {COLORS['ink']}",
                        ),
                        columns=rx.breakpoints(initial="1", lg="2"),
                        gap="24px",
                        margin_top="24px",
                    ),
                    padding_y="64px",
                    style=CONTAINER_STYLE,
                ),
                page_key="mbg-telemetry",
            ),
            style={"--mbg-accent": cfg.accent_color},
        ),
    )
