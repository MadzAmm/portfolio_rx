from dataclasses import dataclass
from typing import Any
import reflex as rx
from reflex_web.state import PortfolioState
from reflex_web.styles import COLORS, MONO_LABEL
from reflex_web.components.motion import interactive_button, rolling_link

cfg = PortfolioState.site_config


# ---------------------------------------------------------------------------
# Typed Schemas (shared between states/project_detail.py & universal blocks)
# ---------------------------------------------------------------------------
@dataclass
class BriefCardItem:
    index: str = ""
    label: str = ""
    content: str = ""


@dataclass
class KpiItem:
    label: str = ""
    value: str = ""
    sub: str = ""
    accent: bool = False


@dataclass
class ResourceLink:
    label: str = ""
    url: str = ""
    is_external: bool = True
    accent: bool = False


@dataclass
class StatTestRow:
    test_name: str = ""
    variables: str = ""
    statistic: str = ""
    p_value: str = ""
    effect_size: str = ""
    decision: str = ""
    is_significant: bool = False


@dataclass
class ModelLeaderboardRow:
    model: str = ""
    primary_metric: str = ""
    primary_value: str = ""
    secondary_metric: str = ""
    secondary_value: str = ""
    status: str = ""
    is_best: bool = False


@dataclass
class FeatureImportanceRow:
    feature: str = ""
    importance: float = 0.0


@dataclass
class InsightItem:
    title: str = ""
    detail: str = ""
    tag: str = ""


# ---------------------------------------------------------------------------
# Core Primitives
# ---------------------------------------------------------------------------
def kpi_tile(
    label: rx.Var | str,
    value: rx.Var | str,
    sub: rx.Var | str,
    accent: bool = False,
) -> rx.Component:
    return rx.box(
        rx.text(label, style=MONO_LABEL),
        rx.heading(
            value,
            size="7",
            letter_spacing="-0.03em",
            color=cfg.accent_color if accent else COLORS["ink"],
            margin_top="10px",
        ),
        rx.text(
            sub,
            font_size="0.82rem",
            color=COLORS["muted"],
            margin_top="6px",
        ),
        padding="clamp(14px, 2.5vw, 22px)",
        min_width="0",
        background_color=COLORS["surface"],
        border=f"1px solid {COLORS['ink']}",
        border_radius="0px",
    )


def kpi_tile_from_item(item: KpiItem) -> rx.Component:
    return rx.box(
        rx.text(item.label, style=MONO_LABEL),
        rx.heading(
            item.value,
            size="7",
            letter_spacing="-0.03em",
            color=rx.cond(item.accent, cfg.accent_color, COLORS["ink"]),
            margin_top="10px",
        ),
        rx.text(
            item.sub,
            font_size="0.82rem",
            color=COLORS["muted"],
            margin_top="6px",
        ),
        padding="clamp(14px, 2.5vw, 22px)",
        min_width="0",
        background_color=COLORS["surface"],
        border=f"1px solid {COLORS['ink']}",
        border_radius="0px",
    )


def filter_chip(
    label: str,
    active: rx.Var | bool,
    on_click: Any,
    accent: bool = False,
) -> rx.Component:
    active_bg = cfg.accent_color if accent else COLORS["ink"]
    active_fg = "#F4F3EF" if accent else COLORS["bg"]
    return interactive_button(
        label,
        on_click=on_click,
        style={
            **MONO_LABEL,
            "padding": "7px 12px",
            "cursor": "pointer",
            "background_color": rx.cond(active, active_bg, "transparent"),
            "color": rx.cond(active, active_fg, COLORS["ink"]),
            "border": f"1px solid {COLORS['ink']}",
            "border_radius": "0px",
        },
    )


def recharts_tooltip() -> rx.Component:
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


def section_frame(
    eyebrow: str,
    title: rx.Var | str,
    *children: rx.Component,
    right_slot: rx.Component | None = None,
    bg: str | None = None,
    margin_top: str = "24px",
) -> rx.Component:
    return rx.box(
        rx.flex(
            rx.box(
                rx.text(eyebrow, style=MONO_LABEL),
                rx.heading(
                    title,
                    size="5",
                    letter_spacing="-0.02em",
                    margin_top="6px",
                ),
            ),
            right_slot if right_slot is not None else rx.fragment(),
            justify="between",
            align="center",
            wrap="wrap",
            gap="12px",
            margin_bottom="18px",
        ),
        *children,
        padding="clamp(18px, 3vw, 26px)",
        background_color=bg if bg is not None else COLORS["bg"],
        border=f"1px solid {COLORS['ink']}",
        border_radius="0px",
        margin_top=margin_top,
    )


# ---------------------------------------------------------------------------
# Section 7: Context & Methodology Brief
# ---------------------------------------------------------------------------
def _brief_card(item: BriefCardItem) -> rx.Component:
    return rx.box(
        rx.text(
            f"{item.index} | {item.label}",
            style={**MONO_LABEL, "color": cfg.accent_color, "font_weight": "700"},
        ),
        rx.text(
            item.content,
            color=COLORS["ink"],
            font_size="0.92rem",
            line_height="1.7",
            margin_top="10px",
        ),
        padding="clamp(14px, 2.5vw, 20px)",  # <-- ganti baris 230
        min_width="0",  # <-- pindahan dari baris 250
        background_color=COLORS["surface"],
        border=f"1px solid {COLORS['ink']}",
        border_radius="0px",
    )


def context_brief_grid(items: rx.Var[list[BriefCardItem]]) -> rx.Component:
    return rx.cond(
        items.length() > 0,
        section_frame(
            "CONTEXT & METHODOLOGY BRIEF",
            "Framing, Scope, Pipeline & Impact",
            rx.grid(
                rx.foreach(items, _brief_card),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="16px",
            ),
            bg=COLORS["bg"],
        ),
    )


# ---------------------------------------------------------------------------
# Section 8: Live App & Resource Bar (with Lazy Embed)
# ---------------------------------------------------------------------------
def _resource_chip(res: ResourceLink) -> rx.Component:
    return rx.box(
        rolling_link(
            res.label,
            href=res.url,
            is_external=res.is_external,
            hover_color="#F4F3EF",
            style={
                **MONO_LABEL,
                "font_weight": "700",
                "color": rx.cond(res.accent, "#F4F3EF", COLORS["ink"]),
            },
        ),
        padding="10px 14px",
        border=f"1px solid {COLORS['ink']}",
        background_color=rx.cond(res.accent, cfg.accent_color, "transparent"),
        _hover={"background_color": cfg.accent_color},
        border_radius="0px",
    )


def resource_action_bar(
    resources: rx.Var[list[ResourceLink]],
    embed_url: rx.Var[str],
    show_embed: rx.Var[bool],
    on_toggle_embed: Any,
) -> rx.Component:
    return rx.cond(
        (resources.length() > 0) | (embed_url != ""),
        rx.box(
            rx.flex(
                rx.flex(
                    rx.foreach(resources, _resource_chip),
                    wrap="wrap",
                    gap="10px",
                    align="center",
                ),
                rx.cond(
                    embed_url != "",
                    rx.flex(
                        interactive_button(
                            rx.cond(show_embed, "HIDE LIVE EMBED", "LOAD LIVE EMBED"),
                            on_click=on_toggle_embed,
                            style={
                                **MONO_LABEL,
                                "padding": "10px 14px",
                                "border": f"1px solid {COLORS['ink']}",
                                "background_color": rx.cond(
                                    show_embed, COLORS["ink"], "transparent"
                                ),
                                "color": rx.cond(
                                    show_embed, COLORS["bg"], COLORS["ink"]
                                ),
                                "font_weight": "700",
                                "cursor": "pointer",
                                "border_radius": "0px",
                            },
                        ),
                        rolling_link(
                            "OPEN EMBED ↗",
                            href=embed_url,
                            is_external=True,
                            hover_color=cfg.accent_color,
                            style={
                                **MONO_LABEL,
                                "color": COLORS["muted"],
                                "font_weight": "700",
                            },
                        ),
                        gap="14px",
                        align="center",
                        wrap="wrap",
                    ),
                ),
                justify="between",
                align="center",
                wrap="wrap",
                gap="14px",
            ),
            rx.cond(
                show_embed & (embed_url != ""),
                rx.box(
                    rx.el.iframe(
                        src=embed_url,
                        title="Interactive Application Preview",
                        width="100%",
                        class_name="ui-embed-frame",
                        loading="lazy",
                        style={
                            "border": "none",
                            "display": "block",
                            "background_color": COLORS["bg"],
                        },
                    ),
                    custom_attrs={"data-lenis-prevent": ""},
                    margin_top="18px",
                    border=f"1px solid {COLORS['ink']}",
                    background_color=COLORS["surface"],
                    width="100%",
                ),
            ),
            padding="clamp(12px, 2.5vw, 18px) clamp(14px, 2.5vw, 20px)",
            background_color=COLORS["surface"],
            border=f"1px solid {COLORS['ink']}",
            border_radius="0px",
            margin_top="24px",
        ),
    )


# ---------------------------------------------------------------------------
# Section 9: Statistical Test Summary Ledger
# ---------------------------------------------------------------------------
def _stat_test_row(row: StatTestRow) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.text(row.test_name, font_weight="600", font_size="0.86rem"),
        ),
        rx.table.cell(
            rx.text(row.variables, font_size="0.84rem", color=COLORS["muted"]),
        ),
        rx.table.cell(
            rx.text(row.statistic, style=MONO_LABEL),
        ),
        rx.table.cell(
            rx.text(
                row.p_value,
                style={
                    **MONO_LABEL,
                    "font_weight": "700",
                    "color": rx.cond(
                        row.is_significant, cfg.accent_color, COLORS["ink"]
                    ),
                },
            ),
        ),
        rx.table.cell(
            rx.text(
                rx.cond(row.effect_size != "", row.effect_size, "—"),
                style=MONO_LABEL,
            ),
        ),
        rx.table.cell(
            rx.text(
                row.decision,
                style={
                    **MONO_LABEL,
                    "font_weight": "700",
                    "color": rx.cond(
                        row.is_significant, cfg.accent_color, COLORS["muted"]
                    ),
                },
            ),
        ),
    )


def stat_test_ledger(rows: rx.Var[list[StatTestRow]]) -> rx.Component:
    return rx.cond(
        rows.length() > 0,
        section_frame(
            "STATISTICAL TEST SUMMARY LEDGER",
            "Hypothesis Tests, Effect Sizes & Decisions",
            rx.box(
                rx.table.root(
                    rx.table.header(
                        rx.table.row(
                            rx.table.column_header_cell("TEST"),
                            rx.table.column_header_cell("VARIABLES"),
                            rx.table.column_header_cell("STATISTIC"),
                            rx.table.column_header_cell("P-VALUE"),
                            rx.table.column_header_cell("EFFECT SIZE"),
                            rx.table.column_header_cell("DECISION"),
                        ),
                    ),
                    rx.table.body(rx.foreach(rows, _stat_test_row)),
                    width="100%",
                ),
                class_name="ui-table-scroll",
                width="100%",
                custom_attrs={"data-lenis-prevent": ""},
            ),
            bg=COLORS["bg"],
        ),
    )


# ---------------------------------------------------------------------------
# Section 10: Model Leaderboard & Diagnostics
# ---------------------------------------------------------------------------
def _leaderboard_row(row: ModelLeaderboardRow) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.text(row.model, font_weight="600", font_size="0.88rem"),
        ),
        rx.table.cell(
            rx.text(row.primary_metric, style=MONO_LABEL),
        ),
        rx.table.cell(
            rx.text(
                row.primary_value,
                style={
                    **MONO_LABEL,
                    "font_weight": "700",
                    "color": rx.cond(row.is_best, cfg.accent_color, COLORS["ink"]),
                },
            ),
        ),
        rx.table.cell(
            rx.text(
                rx.cond(
                    row.secondary_metric != "",
                    f"{row.secondary_metric}: {row.secondary_value}",
                    "—",
                ),
                style=MONO_LABEL,
            ),
        ),
        rx.table.cell(
            rx.text(
                rx.cond(
                    row.status != "",
                    row.status,
                    rx.cond(row.is_best, "BEST", "EVALUATED"),
                ),
                style={
                    **MONO_LABEL,
                    "font_weight": "700",
                    "color": rx.cond(row.is_best, cfg.accent_color, COLORS["muted"]),
                },
            ),
        ),
    )


def model_leaderboard_section(
    rows: rx.Var[list[ModelLeaderboardRow]],
    feature_importance: rx.Var[list[dict[str, Any]]],
    diagnostics_image_url: rx.Var[str],
    diagnostics_caption: rx.Var[str],
) -> rx.Component:
    return rx.cond(
        (rows.length() > 0)
        | (feature_importance.length() > 0)
        | (diagnostics_image_url != "")
        | (diagnostics_caption != ""),
        section_frame(
            "MODEL LEADERBOARD & DIAGNOSTICS",
            "Benchmark Comparison & Signal Drivers",
            rx.cond(
                rows.length() > 0,
                rx.box(
                    rx.table.root(
                        rx.table.header(
                            rx.table.row(
                                rx.table.column_header_cell("MODEL"),
                                rx.table.column_header_cell("METRIC"),
                                rx.table.column_header_cell("SCORE"),
                                rx.table.column_header_cell("SECONDARY"),
                                rx.table.column_header_cell("STATUS"),
                            ),
                        ),
                        rx.table.body(rx.foreach(rows, _leaderboard_row)),
                        width="100%",
                    ),
                    class_name="ui-table-scroll",
                    width="100%",
                    custom_attrs={"data-lenis-prevent": ""},
                ),
            ),
            rx.cond(
                (feature_importance.length() > 0)
                | (diagnostics_image_url != "")
                | (diagnostics_caption != ""),
                rx.box(
                    rx.cond(
                        feature_importance.length() > 0,
                        rx.box(
                            rx.text("FEATURE IMPORTANCE", style=MONO_LABEL),
                            rx.box(
                                rx.recharts.responsive_container(
                                    rx.recharts.bar_chart(
                                        rx.recharts.cartesian_grid(
                                            stroke_dasharray="3 3",
                                            stroke=COLORS["border"],
                                        ),
                                        rx.recharts.x_axis(
                                            type_="number",
                                            stroke=COLORS["ink"],
                                            tick={
                                                "fontSize": 11,
                                                "fontFamily": "JetBrains Mono, monospace",
                                            },
                                        ),
                                        rx.recharts.y_axis(
                                            data_key="feature",
                                            type_="category",
                                            width=130,
                                            stroke=COLORS["ink"],
                                            tick={
                                                "fontSize": 11,
                                                "fontFamily": "JetBrains Mono, monospace",
                                            },
                                        ),
                                        recharts_tooltip(),
                                        rx.recharts.bar(
                                            data_key="importance",
                                            name="Importance",
                                            fill=cfg.accent_color,
                                        ),
                                        data=feature_importance,
                                        layout="vertical",
                                        margin={
                                            "top": 8,
                                            "right": 16,
                                            "left": 0,
                                            "bottom": 8,
                                        },
                                    ),
                                    width="100%",
                                    height="100%",
                                ),
                                class_name="ui-chart-compact",
                                margin_top="12px",
                            ),
                            min_width="0",
                            padding="18px",
                            background_color=COLORS["bg"],
                            border=f"1px solid {COLORS['border']}",
                        ),
                    ),
                    rx.cond(
                        (diagnostics_image_url != "") | (diagnostics_caption != ""),
                        rx.box(
                            rx.text(
                                rx.cond(
                                    diagnostics_image_url != "",
                                    "DIAGNOSTICS PLOT",
                                    "DIAGNOSTICS NOTE",
                                ),
                                style=MONO_LABEL,
                            ),
                            rx.cond(
                                diagnostics_image_url != "",
                                rx.image(
                                    class_name="ui-diagnostic-img",
                                    src=diagnostics_image_url,
                                    alt="Model Diagnostics",
                                    width="100%",
                                    height="auto",
                                    margin_top="12px",
                                    border=f"1px solid {COLORS['border']}",
                                ),
                            ),
                            rx.cond(
                                diagnostics_caption != "",
                                rx.text(
                                    diagnostics_caption,
                                    font_size="0.82rem",
                                    color=COLORS["muted"],
                                    margin_top=rx.cond(
                                        diagnostics_image_url != "",
                                        "8px",
                                        "12px",
                                    ),
                                    white_space="pre-wrap",
                                ),
                            ),
                            min_width="0",
                            padding="clamp(14px, 2.5vw, 18px)",
                            background_color=COLORS["bg"],
                            border=f"1px solid {COLORS['border']}",
                        ),
                    ),
                    display="grid",
                    grid_template_columns="repeat(auto-fit, minmax(min(100%, 420px), 1fr))",
                    width="100%",
                    gap="18px",
                    margin_top="20px",
                ),
            ),
            bg=COLORS["surface"],
        ),
    )


# ---------------------------------------------------------------------------
# Section 11: Key Insights & Recommendations (+ Limitations/Caveats)
# ---------------------------------------------------------------------------
def _insight_item(item: InsightItem, accent: bool = False) -> rx.Component:
    return rx.box(
        rx.cond(
            item.tag != "",
            rx.text(
                item.tag,
                style={
                    **MONO_LABEL,
                    "color": cfg.accent_color if accent else COLORS["muted"],
                    "font_weight": "700",
                    "margin_bottom": "4px",
                },
            ),
        ),
        rx.text(item.title, font_weight="700", font_size="0.94rem"),
        rx.text(
            item.detail,
            font_size="0.88rem",
            color=COLORS["muted"],
            line_height="1.65",
            margin_top="4px",
        ),
        padding_y="14px",
        border_bottom=f"1px solid {COLORS['border']}",
    )


def insights_recommendations_section(
    insights: rx.Var[list[InsightItem]],
    limitations: rx.Var[list[str]],
    recommendations: rx.Var[list[InsightItem]],
) -> rx.Component:
    return rx.cond(
        (insights.length() > 0)
        | (limitations.length() > 0)
        | (recommendations.length() > 0),
        section_frame(
            "KEY INSIGHTS & RECOMMENDATIONS",
            "What Happened, Limitations & Next Actions",
            rx.grid(
                rx.box(
                    rx.text(
                        "01 | FINDINGS & EVIDENCE",
                        style={**MONO_LABEL, "font_weight": "700"},
                    ),
                    rx.cond(
                        insights.length() > 0,
                        rx.box(
                            rx.foreach(
                                insights,
                                lambda it: _insight_item(it, accent=False),
                            ),
                            margin_top="8px",
                        ),
                    ),
                    rx.cond(
                        limitations.length() > 0,
                        rx.box(
                            rx.text(
                                "LIMITATIONS & CAVEATS",
                                style={
                                    **MONO_LABEL,
                                    "color": COLORS["ink"],
                                    "font_weight": "700",
                                },
                            ),
                            rx.box(
                                rx.foreach(
                                    limitations,
                                    lambda line: rx.text(
                                        f"• {line}",
                                        font_size="0.84rem",
                                        color=COLORS["muted"],
                                        line_height="1.6",
                                    ),
                                ),
                                margin_top="8px",
                            ),
                            margin_top="18px",
                            padding="clamp(12px, 2.5vw, 16px)",
                            background_color=COLORS["surface"],
                            border=f"1px solid {COLORS['border']}",
                        ),
                    ),
                    min_width="0",
                ),
                rx.box(
                    rx.text(
                        "02 | RECOMMENDATIONS",
                        style={
                            **MONO_LABEL,
                            "color": cfg.accent_color,
                            "font_weight": "700",
                        },
                    ),
                    rx.cond(
                        recommendations.length() > 0,
                        rx.box(
                            rx.foreach(
                                recommendations,
                                lambda it: _insight_item(it, accent=True),
                            ),
                            margin_top="8px",
                        ),
                    ),
                    min_width="0",
                ),
                columns=rx.breakpoints(initial="1", lg="2"),
                gap="28px",
            ),
            bg=COLORS["bg"],
        ),
    )


# ---------------------------------------------------------------------------
# Section 12: Footer Project Navigation
# ---------------------------------------------------------------------------
def _tech_tag(tag: str) -> rx.Component:
    return rx.box(
        rx.text(tag, style={**MONO_LABEL, "color": COLORS["ink"]}),
        padding="6px 10px",
        border=f"1px solid {COLORS['border']}",
        background_color=COLORS["surface"],
        border_radius="0px",
    )


def project_footer_nav(
    tags: rx.Var[list[str]],
    updated_at: rx.Var[str],
    prev_slug: rx.Var[str],
    prev_title: rx.Var[str],
    next_slug: rx.Var[str],
    next_title: rx.Var[str],
) -> rx.Component:
    return rx.box(
        rx.cond(
            (tags.length() > 0) | (updated_at != ""),
            rx.flex(
                rx.flex(
                    rx.foreach(
                        tags,
                        lambda tag: rx.box(
                            rx.text(tag, style=MONO_LABEL),
                            padding="4px 10px",
                            border=f"1px solid {COLORS['border']}",
                            background_color=COLORS["surface"],
                        ),
                    ),
                    wrap="wrap",
                    gap="8px",
                ),
                rx.cond(
                    updated_at != "",
                    rx.text(
                        f"UPDATED {updated_at}",
                        style={**MONO_LABEL, "color": COLORS["muted"]},
                    ),
                ),
                justify="between",
                align="center",
                wrap="wrap",
                gap="12px",
                margin_bottom="28px",
            ),
        ),
        rx.cond(
            (prev_slug != "") | (next_slug != ""),
            rx.grid(
                rx.cond(
                    prev_slug != "",
                    rx.box(
                        rolling_link(
                            "← PREV",
                            href=f"/projects/{prev_slug}",
                            is_external=False,
                            hover_color="var(--ui-accent, var(--theme-accent, #D94E28))",
                            style={
                                **MONO_LABEL,
                                "color": COLORS["ink"],
                                "font_weight": "700",
                            },
                        ),
                        rx.text(
                            prev_title,
                            color=COLORS["muted"],
                            margin_top="4px",
                            max_width="min(320px, 100%)",
                            style={
                                **MONO_LABEL,
                                "font_size": "0.55rem",
                                "font_weight": "400",
                            },
                        ),
                        min_width="0",
                        flex="1 1 200px",
                        text_align="left",
                    ),
                    rx.box(),
                ),
                rx.cond(
                    next_slug != "",
                    rx.box(
                        rolling_link(
                            "NEXT →",
                            href=f"/projects/{next_slug}",
                            is_external=False,
                            hover_color="var(--ui-accent, var(--theme-accent, #D94E28))",
                            style={
                                **MONO_LABEL,
                                "color": COLORS["ink"],
                                "font_weight": "700",
                            },
                        ),
                        rx.text(
                            next_title,
                            color=COLORS["muted"],
                            margin_top="4px",
                            margin_left="auto",
                            max_width="min(320px, 100%)",
                            style={
                                **MONO_LABEL,
                                "font_size": "0.55rem",
                                "font_weight": "400",
                            },
                        ),
                        text_align="right",
                        min_width="0",
                        flex="1 1 200px",
                        class_name="project-footer-next",
                    ),
                    rx.box(),
                ),
                justify="between",
                align="center",
                wrap="wrap",
                padding_top="24px",
                border_top=f"1px solid {COLORS['border']}",
                columns="2",
                gap="12px",
                width="100%",
            ),
        ),
        margin_top="clamp(28px, 6dvh, 48px)",
        padding_top="24px",
        border_top=f"1px solid {COLORS['ink']}",
    )
