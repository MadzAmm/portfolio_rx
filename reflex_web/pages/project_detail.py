import reflex as rx

from reflex_web.state import PortfolioState
from reflex_web.states.project_detail import (
    LabTableCell,
    LabTableRow,
    ProjectDetailState,
)
from reflex_web.components.blocks import (
    context_brief_grid,
    filter_chip,
    insights_recommendations_section,
    kpi_tile_from_item,
    model_leaderboard_section,
    project_footer_nav,
    recharts_tooltip,
    resource_action_bar,
    stat_test_ledger,
)
from reflex_web.styles import COLORS, CONTAINER_STYLE, MONO_LABEL
from reflex_web.components.navbar import navbar
from reflex_web.components.motion import (
    interactive_button,
    page_transition,
    rolling_link,
    smooth_scroll,
    wave_text_reveal,
)

cfg = PortfolioState.site_config
_MONO_BASE = {
    k: v
    for k, v in MONO_LABEL.items()
    if k not in {"color", "font_weight", "fontWeight"}
}


# ---------------------------------------------------------------------------
# Universal Schema-Driven Interactive Lab (Sections 4-6)
# ---------------------------------------------------------------------------
def _lab_filter_chip(option: str) -> rx.Component:
    return filter_chip(
        option,
        active=ProjectDetailState.lab_filter_value == option,
        on_click=ProjectDetailState.set_lab_filter(option),
    )


def _lab_x_option_chip(opt: dict[str, str]) -> rx.Component:
    return filter_chip(
        opt["label"],
        active=ProjectDetailState.lab_x_key == opt["key"],
        on_click=ProjectDetailState.set_lab_x_key(opt["key"]),
        accent=True,
    )


def _lab_chart_mode_button(label: str, mode: str) -> rx.Component:
    return filter_chip(
        label,
        active=ProjectDetailState.lab_chart_mode == mode,
        on_click=ProjectDetailState.set_lab_chart_mode(mode),
    )


def _primary_common_axes() -> list[rx.Component]:
    return [
        rx.recharts.cartesian_grid(
            stroke_dasharray="3 3",
            stroke=COLORS["border"],
        ),
        rx.recharts.x_axis(
            data_key="x",
            stroke=COLORS["ink"],
            tick={"fontSize": 11, "fontFamily": "JetBrains Mono, monospace"},
        ),
        rx.recharts.y_axis(
            stroke=COLORS["ink"],
            tick={"fontSize": 11, "fontFamily": "JetBrains Mono, monospace"},
        ),
        recharts_tooltip(),
        rx.recharts.legend(),
    ]


def _lab_primary_chart() -> rx.Component:
    composed_dual = rx.recharts.responsive_container(
        rx.recharts.composed_chart(
            rx.recharts.area(
                data_key="y1",
                name=ProjectDetailState.lab_primary_y1_label,
                stroke=cfg.accent_color,
                fill=cfg.accent_color,
                fill_opacity=0.16,
                type_="monotone",
            ),
            rx.recharts.line(
                data_key="y2",
                name=ProjectDetailState.lab_primary_y2_label,
                stroke=COLORS["ink"],
                stroke_width=2.5,
                type_="monotone",
                dot={"r": 4},
            ),
            *_primary_common_axes(),
            data=ProjectDetailState.lab_primary_data,
            margin={"top": 12, "right": 20, "left": 0, "bottom": 8},
        ),
        width="100%",
        height="100%",
    )

    composed_single = rx.recharts.responsive_container(
        rx.recharts.composed_chart(
            rx.recharts.area(
                data_key="y1",
                name=ProjectDetailState.lab_primary_y1_label,
                stroke=cfg.accent_color,
                fill=cfg.accent_color,
                fill_opacity=0.18,
                type_="monotone",
            ),
            *_primary_common_axes(),
            data=ProjectDetailState.lab_primary_data,
            margin={"top": 12, "right": 20, "left": 0, "bottom": 8},
        ),
        width="100%",
        height="100%",
    )

    bar_dual = rx.recharts.responsive_container(
        rx.recharts.bar_chart(
            rx.recharts.bar(
                data_key="y2",
                name=ProjectDetailState.lab_primary_y2_label,
                fill=COLORS["ink"],
            ),
            rx.recharts.bar(
                data_key="y1",
                name=ProjectDetailState.lab_primary_y1_label,
                fill=cfg.accent_color,
            ),
            *_primary_common_axes(),
            data=ProjectDetailState.lab_primary_data,
            margin={"top": 12, "right": 20, "left": 0, "bottom": 8},
        ),
        width="100%",
        height="100%",
    )

    bar_single = rx.recharts.responsive_container(
        rx.recharts.bar_chart(
            rx.recharts.bar(
                data_key="y1",
                name=ProjectDetailState.lab_primary_y1_label,
                fill=cfg.accent_color,
            ),
            *_primary_common_axes(),
            data=ProjectDetailState.lab_primary_data,
            margin={"top": 12, "right": 20, "left": 0, "bottom": 8},
        ),
        width="100%",
        height="100%",
    )

    area_dual = rx.recharts.responsive_container(
        rx.recharts.area_chart(
            rx.recharts.area(
                data_key="y1",
                name=ProjectDetailState.lab_primary_y1_label,
                stroke=cfg.accent_color,
                fill=cfg.accent_color,
                fill_opacity=0.22,
                type_="monotone",
            ),
            rx.recharts.area(
                data_key="y2",
                name=ProjectDetailState.lab_primary_y2_label,
                stroke=COLORS["ink"],
                fill=COLORS["ink"],
                fill_opacity=0.12,
                type_="monotone",
            ),
            *_primary_common_axes(),
            data=ProjectDetailState.lab_primary_data,
            margin={"top": 12, "right": 20, "left": 0, "bottom": 8},
        ),
        width="100%",
        height="100%",
    )

    area_single = rx.recharts.responsive_container(
        rx.recharts.area_chart(
            rx.recharts.area(
                data_key="y1",
                name=ProjectDetailState.lab_primary_y1_label,
                stroke=cfg.accent_color,
                fill=cfg.accent_color,
                fill_opacity=0.22,
                type_="monotone",
            ),
            *_primary_common_axes(),
            data=ProjectDetailState.lab_primary_data,
            margin={"top": 12, "right": 20, "left": 0, "bottom": 8},
        ),
        width="100%",
        height="100%",
    )

    return rx.box(
        rx.cond(
            ProjectDetailState.lab_chart_mode == "bar",
            rx.cond(ProjectDetailState.lab_primary_has_y2, bar_dual, bar_single),
            rx.cond(
                ProjectDetailState.lab_chart_mode == "area",
                rx.cond(ProjectDetailState.lab_primary_has_y2, area_dual, area_single),
                rx.cond(
                    ProjectDetailState.lab_primary_has_y2,
                    composed_dual,
                    composed_single,
                ),
            ),
        ),
        class_name="ui-chart-primary",
    )


def _secondary_bar_view(include_g2: bool) -> rx.Component:
    bars = [
        rx.recharts.bar(
            data_key="g1",
            name=ProjectDetailState.lab_secondary_g1_label,
            fill=cfg.accent_color,
        ),
    ]
    if include_g2:
        bars.append(
            rx.recharts.bar(
                data_key="g2",
                name=ProjectDetailState.lab_secondary_g2_label,
                fill=COLORS["ink"],
            )
        )
    return rx.recharts.responsive_container(
        rx.recharts.bar_chart(
            rx.recharts.cartesian_grid(
                stroke_dasharray="3 3",
                stroke=COLORS["border"],
            ),
            rx.recharts.x_axis(
                data_key="group",
                stroke=COLORS["ink"],
                tick={"fontSize": 10, "fontFamily": "JetBrains Mono, monospace"},
            ),
            rx.recharts.y_axis(
                stroke=COLORS["ink"],
                tick={"fontSize": 11, "fontFamily": "JetBrains Mono, monospace"},
            ),
            recharts_tooltip(),
            rx.recharts.legend(),
            *bars,
            data=ProjectDetailState.lab_secondary_data,
            margin={"top": 12, "right": 16, "left": 0, "bottom": 8},
        ),
        width="100%",
        height="100%",
    )


def _lab_secondary_card() -> rx.Component:
    return rx.box(
        rx.text(ProjectDetailState.lab_secondary_eyebrow, style=MONO_LABEL),
        rx.heading(
            ProjectDetailState.lab_secondary_title,
            size="5",
            letter_spacing="-0.02em",
            margin_top="6px",
            margin_bottom="18px",
        ),
        rx.box(
            rx.cond(
                ProjectDetailState.lab_secondary_has_g2,
                _secondary_bar_view(True),
                _secondary_bar_view(False),
            ),
            class_name="ui-chart-secondary",
        ),
        min_width="0",
        padding="clamp(14px, 3vw, 24px)",
        background_color=COLORS["bg"],
        border=f"1px solid {COLORS['ink']}",
    )


def _lab_table_header(label: str) -> rx.Component:
    return rx.table.column_header_cell(label)


def _lab_table_cell(cell: LabTableCell) -> rx.Component:
    return rx.table.cell(
        rx.cond(
            cell.mono,
            rx.text(
                cell.text,
                style=_MONO_BASE,
                font_weight=rx.cond(cell.accent | cell.bold, "700", "400"),
                color=rx.cond(cell.accent, cfg.accent_color, COLORS["ink"]),
            ),
            rx.text(
                cell.text,
                font_weight=rx.cond(cell.bold, "600", "400"),
                font_size="0.88rem",
                color=rx.cond(cell.accent, cfg.accent_color, COLORS["ink"]),
            ),
        ),
    )


def _lab_table_row(row: LabTableRow) -> rx.Component:
    return rx.table.row(
        rx.foreach(row.cells, _lab_table_cell),
    )


def _lab_table_card() -> rx.Component:
    return rx.box(
        rx.text(ProjectDetailState.lab_table_eyebrow, style=MONO_LABEL),
        rx.heading(
            ProjectDetailState.lab_table_title,
            size="5",
            letter_spacing="-0.02em",
            margin_top="6px",
            margin_bottom="14px",
        ),
        rx.box(
            rx.table.root(
                rx.table.header(
                    rx.table.row(
                        rx.foreach(
                            ProjectDetailState.lab_table_headers,
                            _lab_table_header,
                        ),
                    ),
                ),
                rx.table.body(
                    rx.foreach(
                        ProjectDetailState.lab_table_rows,
                        _lab_table_row,
                    ),
                ),
                width="100%",
            ),
            class_name="ui-table-scroll",
            width="100%",
            custom_attrs={"data-lenis-prevent": ""},
        ),
        min_width="0",
        padding="clamp(14px, 3vw, 24px)",
        background_color=COLORS["bg"],
        border=f"1px solid {COLORS['ink']}",
    )


def _interactive_lab_section() -> rx.Component:
    return rx.box(
        # Section 4: Interactive Controls Frame
        rx.box(
            rx.flex(
                rx.cond(
                    ProjectDetailState.lab_has_filter,
                    rx.box(
                        rx.text(ProjectDetailState.lab_filter_label, style=MONO_LABEL),
                        rx.flex(
                            rx.foreach(
                                ProjectDetailState.lab_filter_options,
                                _lab_filter_chip,
                            ),
                            wrap="wrap",
                            gap="8px",
                            margin_top="10px",
                        ),
                        min_width="0",
                    ),
                ),
                interactive_button(
                    "RESET FILTERS",
                    on_click=ProjectDetailState.reset_lab_filters,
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
                rx.cond(
                    ProjectDetailState.lab_has_s1,
                    rx.box(
                        rx.flex(
                            rx.text(ProjectDetailState.lab_s1_label, style=MONO_LABEL),
                            rx.text(
                                ProjectDetailState.lab_s1_display,
                                style={
                                    **MONO_LABEL,
                                    "color": cfg.accent_color,
                                    "font_weight": "700",
                                },
                            ),
                            justify="between",
                            wrap="wrap",
                            gap="8px",
                        ),
                        rx.slider(
                            value=[ProjectDetailState.lab_s1_val],
                            min=ProjectDetailState.lab_s1_min,
                            max=ProjectDetailState.lab_s1_max,
                            step=ProjectDetailState.lab_s1_step,
                            on_change=ProjectDetailState.set_lab_s1,
                            class_name="ui-slider",
                            width="100%",
                            margin_top="12px",
                        ),
                        min_width="0",
                    ),
                ),
                rx.cond(
                    ProjectDetailState.lab_has_s2,
                    rx.box(
                        rx.flex(
                            rx.text(ProjectDetailState.lab_s2_label, style=MONO_LABEL),
                            rx.text(
                                ProjectDetailState.lab_s2_display,
                                style={
                                    **MONO_LABEL,
                                    "color": cfg.accent_color,
                                    "font_weight": "700",
                                },
                            ),
                            justify="between",
                            wrap="wrap",
                            gap="8px",
                        ),
                        rx.slider(
                            value=[ProjectDetailState.lab_s2_val],
                            min=ProjectDetailState.lab_s2_min,
                            max=ProjectDetailState.lab_s2_max,
                            step=ProjectDetailState.lab_s2_step,
                            on_change=ProjectDetailState.set_lab_s2,
                            class_name="ui-slider",
                            width="100%",
                            margin_top="12px",
                        ),
                        min_width="0",
                    ),
                ),
                rx.cond(
                    ProjectDetailState.lab_has_primary_chart,
                    rx.box(
                        rx.text(
                            ProjectDetailState.lab_controls_panel_label,
                            style=MONO_LABEL,
                        ),
                        rx.flex(
                            rx.foreach(
                                ProjectDetailState.lab_x_options,
                                _lab_x_option_chip,
                            ),
                            _lab_chart_mode_button("Composed", "composed"),
                            _lab_chart_mode_button("Bar", "bar"),
                            _lab_chart_mode_button("Area", "area"),
                            wrap="wrap",
                            gap="6px",
                            margin_top="10px",
                        ),
                        min_width="0",
                    ),
                ),
                columns=rx.breakpoints(initial="1", sm="2", lg="3"),
                class_name="ui-filter-grid",
                gap="24px",
                margin_top="22px",
                padding_top="20px",
                border_top=f"1px solid {COLORS['border']}",
            ),
            padding="clamp(14px, 3vw, 24px)",
            background_color=COLORS["bg"],
            border=f"1px solid {COLORS['ink']}",
            margin_top="24px",
        ),
        # Section 5: Primary XY Chart
        rx.cond(
            ProjectDetailState.lab_has_primary_chart,
            rx.box(
                rx.flex(
                    rx.box(
                        rx.text(
                            ProjectDetailState.lab_primary_eyebrow,
                            style=MONO_LABEL,
                        ),
                        rx.heading(
                            ProjectDetailState.lab_primary_title,
                            size="5",
                            letter_spacing="-0.02em",
                            margin_top="6px",
                        ),
                        min_width="0",
                    ),
                    rx.cond(
                        ProjectDetailState.primary_stat_note != "",
                        rx.text(
                            ProjectDetailState.primary_stat_note,
                            style={
                                **MONO_LABEL,
                                "color": cfg.accent_color,
                                "font_weight": "700",
                            },
                        ),
                    ),
                    justify="between",
                    align="center",
                    wrap="wrap",
                    gap="12px",
                    margin_bottom="18px",
                ),
                _lab_primary_chart(),
                padding="clamp(14px, 3vw, 26px)",
                background_color=COLORS["surface"],
                border=f"1px solid {COLORS['ink']}",
                margin_top="24px",
            ),
        ),
        # Section 6: Secondary Grid (Grouped Bar + Dynamic Audit Table)
        rx.cond(
            ProjectDetailState.lab_has_secondary_chart
            & ProjectDetailState.lab_has_table,
            rx.grid(
                _lab_secondary_card(),
                _lab_table_card(),
                columns=rx.breakpoints(initial="1", lg="2"),
                gap="24px",
                margin_top="24px",
            ),
            rx.fragment(
                rx.cond(
                    ProjectDetailState.lab_has_secondary_chart,
                    rx.box(_lab_secondary_card(), margin_top="24px"),
                ),
                rx.cond(
                    ProjectDetailState.lab_has_table,
                    rx.box(_lab_table_card(), margin_top="24px"),
                ),
            ),
        ),
    )


# ---------------------------------------------------------------------------
# Universal Content & Fallback States
# ---------------------------------------------------------------------------
def _loading_view() -> rx.Component:
    return rx.box(
        rx.text("LOADING CASE STUDY...", style=MONO_LABEL),
        padding="clamp(28px, 8dvh, 80px) clamp(16px, 4vw, 28px)",
        text_align="center",
        border=f"1px solid {COLORS['border']}",
        background_color=COLORS["surface"],
        margin_top="28px",
    )


def _not_found_view() -> rx.Component:
    return rx.box(
        rx.text(
            "404 | CASE STUDY NOT FOUND",
            style={**MONO_LABEL, "color": cfg.accent_color, "font_weight": "700"},
        ),
        rx.heading(
            "Proyek tidak ditemukan",
            size="7",
            letter_spacing="-0.03em",
            margin_top="10px",
        ),
        rx.text(
            rx.cond(
                ProjectDetailState.current_slug != "",
                f"Slug '{ProjectDetailState.current_slug}' belum disiapkan, masih dalam proses pengembangan",
                "URL studi kasus tidak valid.",
            ),
            color=COLORS["muted"],
            margin_top="10px",
        ),
        rx.box(
            rolling_link(
                "← KEMBALI KE DAFTAR PROYEK",
                href="/projects",
                is_external=False,
                hover_color=cfg.accent_color,
                style={**MONO_LABEL, "color": COLORS["ink"], "font_weight": "700"},
            ),
            margin_top="22px",
        ),
        padding="clamp(24px, 6dvh, 48px) clamp(16px, 4vw, 28px)",
        border=f"1px solid {COLORS['ink']}",
        background_color=COLORS["surface"],
        margin_top="28px",
    )


def _top_action_bar() -> rx.Component:
    return rx.flex(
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
            href=rx.cond(
                ProjectDetailState.repo_url != "",
                ProjectDetailState.repo_url,
                cfg.github_url,
            ),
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
        wrap="wrap",
        gap="12px",
        padding_bottom="18px",
        border_bottom=f"1px solid {COLORS['border']}",
    )


def _project_content() -> rx.Component:
    return rx.fragment(
        # Section 2: Hero & Header
        rx.box(
            rx.text(
                ProjectDetailState.eyebrow,
                style={
                    **MONO_LABEL,
                    "color": cfg.accent_color,
                    "font_weight": "700",
                },
            ),
            rx.box(
                wave_text_reveal(
                    lines=ProjectDetailState.title_lines,
                    accent_word=ProjectDetailState.accent_word,
                    accent_color=cfg.accent_color,
                    delay=0.12,
                ),
                class_name="detail-hero-title",
                min_width="0",
                margin_top="10px",
            ),
            rx.cond(
                ProjectDetailState.summary != "",
                rx.text(
                    ProjectDetailState.summary,
                    color=COLORS["muted"],
                    max_width="760px",
                    line_height="1.7",
                    margin_top="14px",
                ),
            ),
            rx.flex(
                rx.cond(
                    ProjectDetailState.category != "",
                    rx.box(
                        rx.text(ProjectDetailState.category, style=MONO_LABEL),
                        padding="5px 10px",
                        border=f"1px solid {COLORS['border']}",
                        background_color=COLORS["surface"],
                    ),
                ),
                rx.cond(
                    ProjectDetailState.year != "",
                    rx.box(
                        rx.text(ProjectDetailState.year, style=MONO_LABEL),
                        padding="5px 10px",
                        border=f"1px solid {COLORS['border']}",
                        background_color=COLORS["surface"],
                    ),
                ),
                rx.cond(
                    ProjectDetailState.metric_badge != "",
                    rx.box(
                        rx.text(
                            ProjectDetailState.metric_badge,
                            style={
                                **MONO_LABEL,
                                "color": COLORS["ink"],
                                "font_weight": "700",
                            },
                        ),
                        padding="5px 10px",
                        border=f"1px solid {COLORS['ink']}",
                        background_color=COLORS["bg"],
                    ),
                ),
                wrap="wrap",
                gap="8px",
                margin_top="18px",
            ),
            margin_top="28px",
        ),
        # Section 8: Live App & Resource Bar (Lazy Embed)
        resource_action_bar(
            ProjectDetailState.resources,
            ProjectDetailState.embed_url,
            ProjectDetailState.show_embed,
            ProjectDetailState.toggle_embed,
        ),
        # Section 7: Context & Methodology Brief
        context_brief_grid(ProjectDetailState.brief_items),
        # Section 3: KPI Strip (reaktif jika lab.kpis ada, statis jika dari JSON)
        rx.cond(
            ProjectDetailState.kpis.length() > 0,
            rx.grid(
                rx.foreach(ProjectDetailState.kpis, kpi_tile_from_item),
                columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                gap="18px",
                margin_top="28px",
            ),
        ),
        # Sections 4-6: Schema-driven Interactive Lab
        rx.cond(
            ProjectDetailState.has_lab,
            _interactive_lab_section(),
        ),
        # Section 9: Statistical Test Summary Ledger
        stat_test_ledger(ProjectDetailState.stat_tests),
        # Section 10: Model Leaderboard & Diagnostics
        model_leaderboard_section(
            ProjectDetailState.model_leaderboard,
            ProjectDetailState.feature_importance,
            ProjectDetailState.diagnostics_image_url,
            ProjectDetailState.diagnostics_caption,
        ),
        # Section 11: Key Insights & Recommendations (+ Limitations)
        insights_recommendations_section(
            ProjectDetailState.insights,
            ProjectDetailState.limitations,
            ProjectDetailState.recommendations,
        ),
        # Section 12: Footer Project Navigation
        project_footer_nav(
            ProjectDetailState.tags,
            ProjectDetailState.updated_at,
            ProjectDetailState.prev_slug,
            ProjectDetailState.prev_title,
            ProjectDetailState.next_slug,
            ProjectDetailState.next_title,
        ),
    )


def project_detail_page() -> rx.Component:
    return smooth_scroll(
        rx.box(
            navbar("/projects"),
            page_transition(
                rx.box(
                    # Section 1: Top Action Bar
                    _top_action_bar(),
                    rx.cond(
                        ProjectDetailState.current_slug == "",
                        _loading_view(),
                        rx.cond(
                            ProjectDetailState.project_exists,
                            _project_content(),
                            _not_found_view(),
                        ),
                    ),
                    padding_top="clamp(28px, 5dvh, 64px)",
                    padding_bottom="max(clamp(32px, 6dvh, 64px), env(safe-area-inset-bottom))",
                    overflow_x="clip",
                    style=CONTAINER_STYLE,
                ),
                page_key=ProjectDetailState.current_slug,
            ),
            style={"--ui-accent": cfg.accent_color},
        ),
    )
