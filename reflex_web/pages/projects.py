# import reflex as rx
# from reflex_web.state import PortfolioState, ProjectItem
# from reflex_web.styles import COLORS, CONTAINER_STYLE, MONO_LABEL
# from reflex_web.components.navbar import navbar
# from reflex_web.components.motion import (
#     smooth_scroll,
#     page_transition,
#     motion_card,
#     interactive_button,
#     rolling_link,
#     wave_text_reveal,
#     clip_reveal_frame,
#     project_visual_artwork,
# )

# CATEGORIES = ["All", "Web App", "Data & Systems"]
# cfg = PortfolioState.site_config


# def filter_chip(category: str) -> rx.Component:

#     is_selected = PortfolioState.selected_category == category
#     return interactive_button(
#         category,
#         on_click=PortfolioState.set_category(category),
#         style={
#             **MONO_LABEL,
#             "padding": "9px 16px",
#             "cursor": "pointer",
#             "background_color": rx.cond(is_selected, COLORS["ink"], "transparent"),
#             "color": rx.cond(is_selected, COLORS["bg"], COLORS["ink"]),
#             "border": f"1px solid {COLORS['ink']}",
#             "border_radius": "0px",
#         },
#     )


# def view_mode_toggle() -> rx.Component:
#     is_desc = PortfolioState.projects_view_mode == "descriptive"
#     return rx.flex(
#         interactive_button(
#             "01 | DESCRIPTIVE",
#             on_click=PortfolioState.set_projects_view_mode("descriptive"),
#             style={
#                 **MONO_LABEL,
#                 "padding": "9px 14px",
#                 "cursor": "pointer",
#                 "background_color": rx.cond(is_desc, cfg.accent_color, "transparent"),
#                 "color": rx.cond(is_desc, COLORS["bg"], COLORS["ink"]),
#                 "border": f"1px solid {COLORS['ink']}",
#                 "border_radius": "0px",
#             },
#         ),
#         interactive_button(
#             "02 | VISUAL MASONRY",
#             on_click=PortfolioState.set_projects_view_mode("visual"),
#             style={
#                 **MONO_LABEL,
#                 "padding": "9px 14px",
#                 "cursor": "pointer",
#                 "background_color": rx.cond(~is_desc, cfg.accent_color, "transparent"),
#                 "color": rx.cond(~is_desc, COLORS["bg"], COLORS["ink"]),
#                 "border": f"1px solid {COLORS['ink']}",
#                 "border_left": "none",
#                 "border_radius": "0px",
#             },
#         ),
#         align="center",
#     )


# def _project_launch_action(project: ProjectItem) -> rx.Component:
#     return rx.cond(
#         project.demo_url == "",
#         rx.text("CASE ARCHIVE", style=MONO_LABEL),
#         rx.cond(
#             project.demo_url.startswith("http"),
#             rolling_link(
#                 "Launch App ↗",
#                 href=project.demo_url,
#                 is_external=True,
#                 hover_color=cfg.accent_color,
#                 style={
#                     **MONO_LABEL,
#                     "color": COLORS["ink"],
#                     "font_weight": "700",
#                 },
#             ),
#             rolling_link(
#                 "Interactive View →",
#                 href=project.demo_url,
#                 is_external=False,
#                 hover_color=cfg.accent_color,
#                 style={
#                     **MONO_LABEL,
#                     "color": COLORS["ink"],
#                     "font_weight": "700",
#                 },
#             ),
#         ),
#     )


# def descriptive_project_card(project: ProjectItem) -> rx.Component:
#     return motion_card(
#         rx.box(
#             clip_reveal_frame(
#                 rx.box(
#                     project_visual_artwork(
#                         project_id=project.id,
#                         index=project.index,
#                         accent_color=cfg.accent_color,
#                     ),
#                     height="220px",
#                     border_bottom=f"1px solid {COLORS['ink']}",
#                 ),
#                 enable_scroll=True,
#             ),
#             rx.box(
#                 rx.flex(
#                     rx.text(
#                         f"{project.index} — {project.category}",
#                         style=MONO_LABEL,
#                     ),
#                     rx.text(project.year, style=MONO_LABEL),
#                     justify="between",
#                 ),
#                 rx.heading(
#                     project.title,
#                     size="6",
#                     letter_spacing="-0.025em",
#                     margin_top="14px",
#                 ),
#                 rx.text(
#                     project.summary,
#                     color=COLORS["muted"],
#                     margin_top="10px",
#                     line_height="1.65",
#                 ),
#                 rx.box(
#                     rx.text(
#                         "MEASURED IMPACT:",
#                         style={**MONO_LABEL, "color": COLORS["ink"]},
#                     ),
#                     rx.text(project.impact, font_size="0.9rem", margin_top="4px"),
#                     background_color=COLORS["surface"],
#                     border=f"1px solid {COLORS['border']}",
#                     padding="14px 16px",
#                     margin_top="18px",
#                 ),
#                 rx.flex(
#                     rx.foreach(
#                         project.stack,
#                         lambda tag: rx.box(
#                             rx.text(tag, style=MONO_LABEL),
#                             border=f"1px solid {COLORS['border']}",
#                             padding="4px 10px",
#                         ),
#                     ),
#                     wrap="wrap",
#                     gap="8px",
#                     margin_top="20px",
#                 ),
#                 rx.flex(
#                     interactive_button(
#                         "Buka Studi Kasus",
#                         on_click=PortfolioState.open_project(project.id),
#                         style={
#                             **MONO_LABEL,
#                             "color": cfg.accent_color,
#                             "font_weight": "700",
#                             "background_color": "transparent",
#                             "border": "none",
#                             "padding": "0",
#                             "cursor": "pointer",
#                         },
#                     ),
#                     _project_launch_action(project),
#                     justify="between",
#                     align="center",
#                     margin_top="28px",
#                     padding_top="16px",
#                     border_top=f"1px solid {COLORS['border']}",
#                 ),
#                 padding="28px",
#             ),
#             border=f"1px solid {COLORS['ink']}",
#             box_shadow="none",
#             border_radius="0px",
#             background_color=COLORS["bg"],
#             height="100%",
#             custom_attrs={"data-cursor": "INSPECT"},
#         ),
#         layout_id=f"desc-{project.id}",
#     )


# def visual_masonry_tile(project: ProjectItem) -> rx.Component:
#     arrow_svg = rx.html(
#         '<svg width="14" height="14" viewBox="0 0 24 24" fill="none">'
#         '<path d="M7 17L17 7M17 7H8M17 7V16" '
#         'stroke="currentColor" stroke-width="2.2" stroke-linecap="square"/>'
#         "</svg>"
#     )
#     tile_link_style = {
#         "width": "32px",
#         "height": "32px",
#         "border_radius": "0px",
#         "border": f"1px solid {COLORS['ink']}",
#         "background_color": COLORS["ink"],
#         "color": COLORS["bg"],
#         "display": "flex",
#         "align_items": "center",
#         "justify_content": "center",
#     }

#     return rx.box(
#         clip_reveal_frame(
#             rx.box(
#                 rx.box(
#                     project_visual_artwork(
#                         project_id=project.id,
#                         index=project.index,
#                         accent_color=cfg.accent_color,
#                     ),
#                     height="100%",
#                     width="100%",
#                 ),
#                 rx.flex(
#                     rx.button(
#                         rx.html(
#                             '<svg width="14" height="14" viewBox="0 0 24 24" fill="none">'
#                             '<path d="M15 3H21V9M9 21H3V15M21 3L14 10M3 21L10 14" '
#                             'stroke="currentColor" stroke-width="2.2" stroke-linecap="square"/>'
#                             "</svg>"
#                         ),
#                         on_click=PortfolioState.open_project(project.id),
#                         aria_label="Inspect Case Study",
#                         style={
#                             "width": "32px",
#                             "height": "32px",
#                             "border_radius": "0px",
#                             "border": f"1px solid {COLORS['ink']}",
#                             "background_color": COLORS["bg"],
#                             "color": COLORS["ink"],
#                             "cursor": "pointer",
#                             "display": "flex",
#                             "align_items": "center",
#                             "justify_content": "center",
#                             "padding": "0",
#                         },
#                         _hover={
#                             "background_color": cfg.accent_color,
#                             "color": "#F4F3EF",
#                         },
#                         custom_attrs={"data-cursor": "DETAIL"},
#                     ),
#                     rx.cond(
#                         project.demo_url != "",
#                         rx.cond(
#                             project.demo_url.startswith("http"),
#                             rx.link(
#                                 arrow_svg,
#                                 href=project.demo_url,
#                                 is_external=True,
#                                 aria_label="Launch External Application",
#                                 style=tile_link_style,
#                                 _hover={"background_color": cfg.accent_color},
#                                 custom_attrs={"data-cursor": "LAUNCH"},
#                             ),
#                             rx.link(
#                                 arrow_svg,
#                                 href=project.demo_url,
#                                 is_external=False,
#                                 aria_label="Open Interactive Dashboard",
#                                 style=tile_link_style,
#                                 _hover={"background_color": cfg.accent_color},
#                                 custom_attrs={"data-cursor": "LAUNCH"},
#                             ),
#                         ),
#                     ),
#                     gap="6px",
#                     position="absolute",
#                     bottom="12px",
#                     right="12px",
#                     z_index="5",
#                 ),
#                 position="relative",
#                 height="100%",
#                 width="100%",
#                 border=f"1px solid {COLORS['ink']}",
#                 border_radius="0px",
#                 box_shadow="none",
#             ),
#             enable_scroll=True,
#             style={"flex": "1", "min_height": "0", "width": "100%"},
#         ),
#         rx.flex(
#             rx.text(
#                 f"{project.index} | {project.title}",
#                 style={
#                     **MONO_LABEL,
#                     "color": COLORS["ink"],
#                     "font_weight": "600",
#                 },
#             ),
#             rx.text(project.year, style=MONO_LABEL),
#             justify="between",
#             align="center",
#             padding_top="8px",
#             flex_shrink="0",
#         ),
#         class_name=f"masonry-span-{project.col_span} masonry-row-{project.row_span}",
#         display="flex",
#         flex_direction="column",
#         height="100%",
#         border_radius="0px",
#     )


# def case_study_modal() -> rx.Component:
#     p = PortfolioState.active_project
#     return rx.cond(
#         PortfolioState.has_active_project,
#         rx.box(
#             rx.box(
#                 # Modal Top Strip
#                 rx.flex(
#                     rx.text(
#                         f"CASE DOSSIER // {p.index} — {p.category}",
#                         style={
#                             **MONO_LABEL,
#                             "color": cfg.accent_color,
#                             "font_weight": "700",
#                         },
#                     ),
#                     interactive_button(
#                         "TUTUP",
#                         on_click=PortfolioState.close_project,
#                         style={
#                             **MONO_LABEL,
#                             "padding": "6px 14px",
#                             "border": f"1px solid {COLORS['ink']}",
#                             "background_color": COLORS["bg"],
#                             "color": COLORS["ink"],
#                             "cursor": "pointer",
#                             "border_radius": "0px",
#                         },
#                     ),
#                     justify="between",
#                     align="center",
#                     padding_bottom="16px",
#                     border_bottom=f"1px solid {COLORS['ink']}",
#                 ),
#                 # Title & Metric
#                 rx.heading(
#                     p.title,
#                     size="7",
#                     letter_spacing="-0.03em",
#                     margin_top="20px",
#                 ),
#                 rx.text(
#                     p.metric_badge,
#                     style={
#                         **MONO_LABEL,
#                         "color": cfg.accent_color,
#                         "margin_top": "6px",
#                     },
#                 ),
#                 # Structured 3-Part Editorial Breakdown
#                 rx.grid(
#                     rx.box(
#                         rx.text("01 / MASALAH", style=MONO_LABEL),
#                         rx.text(
#                             p.problem,
#                             margin_top="8px",
#                             line_height="1.65",
#                             font_size="0.95rem",
#                         ),
#                         padding_top="18px",
#                         border_top=f"1px solid {COLORS['border']}",
#                     ),
#                     rx.box(
#                         rx.text("02 / ARSITEKTUR", style=MONO_LABEL),
#                         rx.text(
#                             p.architecture,
#                             margin_top="8px",
#                             line_height="1.65",
#                             font_size="0.95rem",
#                         ),
#                         padding_top="18px",
#                         border_top=f"1px solid {COLORS['border']}",
#                     ),
#                     columns=rx.breakpoints(initial="1", md="2"),
#                     gap="24px",
#                     margin_top="22px",
#                 ),
#                 rx.box(
#                     rx.text(
#                         "03 / HASIL TERUKUR",
#                         style={**MONO_LABEL, "color": COLORS["ink"]},
#                     ),
#                     rx.text(
#                         p.impact,
#                         margin_top="6px",
#                         line_height="1.65",
#                         font_weight="500",
#                     ),
#                     margin_top="22px",
#                     padding="18px",
#                     background_color=COLORS["surface"],
#                     border=f"1px solid {COLORS['ink']}",
#                 ),
#                 # Footer: Tech Stack + Interactive Demo Link + Source Repository (GitHub)
#                 rx.flex(
#                     rx.flex(
#                         rx.foreach(
#                             p.stack,
#                             lambda tag: rx.box(
#                                 rx.text(tag, style=MONO_LABEL),
#                                 border=f"1px solid {COLORS['border']}",
#                                 padding="4px 10px",
#                             ),
#                         ),
#                         wrap="wrap",
#                         gap="8px",
#                     ),
#                     rx.flex(
#                         rx.cond(
#                             p.demo_url != "",
#                             rx.cond(
#                                 p.demo_url.startswith("http"),
#                                 rolling_link(
#                                     "LIVE APP ↗",
#                                     href=p.demo_url,
#                                     is_external=True,
#                                     hover_color=cfg.accent_color,
#                                     style={
#                                         **MONO_LABEL,
#                                         "color": cfg.accent_color,
#                                         "font_weight": "700",
#                                     },
#                                 ),
#                                 rolling_link(
#                                     "INTERACTIVE VIEW →",
#                                     href=p.demo_url,
#                                     is_external=False,
#                                     hover_color=cfg.accent_color,
#                                     style={
#                                         **MONO_LABEL,
#                                         "color": cfg.accent_color,
#                                         "font_weight": "700",
#                                     },
#                                 ),
#                             ),
#                         ),
#                         rolling_link(
#                             "SOURCE REPOSITORY",
#                             href=p.repo_url,
#                             is_external=True,
#                             hover_color=cfg.accent_color,
#                             style={
#                                 **MONO_LABEL,
#                                 "color": COLORS["ink"],
#                                 "font_weight": "700",
#                             },
#                         ),
#                         gap="18px",
#                         align="center",
#                         wrap="wrap",
#                     ),
#                     justify="between",
#                     align="center",
#                     wrap="wrap",
#                     gap="16px",
#                     margin_top="24px",
#                     padding_top="16px",
#                     border_top=f"1px solid {COLORS['border']}",
#                 ),
#                 max_width="760px",
#                 width="100%",
#                 background_color=COLORS["bg"],
#                 border=f"1px solid {COLORS['ink']}",
#                 box_shadow="none",
#                 border_radius="0px",
#                 padding="36px",
#                 margin="24px",
#             ),
#             position="fixed",
#             inset="0",
#             background_color="rgba(18, 18, 18, 0.45)",
#             backdrop_filter="blur(6px)",
#             z_index="130",
#             display="flex",
#             align_items="center",
#             justify_content="center",
#         ),
#     )


# def projects_page() -> rx.Component:
#     is_descriptive = PortfolioState.projects_view_mode == "descriptive"
#     return smooth_scroll(
#         rx.box(
#             navbar("/projects"),
#             case_study_modal(),
#             page_transition(
#                 rx.box(
#                     rx.text("ARCHIVE & CASE STUDIES", style=MONO_LABEL),
#                     rx.box(
#                         wave_text_reveal(
#                             lines=["Selected Projects & Audits"],
#                             accent_word="Projects",
#                             accent_color=cfg.accent_color,
#                             delay=0.14,
#                         ),
#                         margin_top="10px",
#                     ),
#                     rx.flex(
#                         rx.flex(
#                             *[filter_chip(cat) for cat in CATEGORIES],
#                             gap="8px",
#                             wrap="wrap",
#                         ),
#                         view_mode_toggle(),
#                         justify="between",
#                         align="center",
#                         wrap="wrap",
#                         gap="16px",
#                         margin_top="28px",
#                         padding_bottom="20px",
#                         border_bottom=f"1px solid {COLORS['border']}",
#                     ),
#                     rx.cond(
#                         is_descriptive,
#                         rx.grid(
#                             rx.foreach(
#                                 PortfolioState.filtered_projects,
#                                 descriptive_project_card,
#                             ),
#                             columns=rx.breakpoints(initial="1", md="2"),
#                             gap="28px",
#                             margin_top="32px",
#                         ),
#                         rx.box(
#                             rx.foreach(
#                                 PortfolioState.filtered_projects,
#                                 visual_masonry_tile,
#                             ),
#                             display="grid",
#                             grid_template_columns=rx.breakpoints(
#                                 initial="1fr",
#                                 sm="repeat(2, minmax(0, 1fr))",
#                                 lg="repeat(3, minmax(0, 1fr))",
#                             ),
#                             grid_auto_rows="165px",
#                             grid_auto_flow="dense",
#                             gap="24px",
#                             margin_top="32px",
#                         ),
#                     ),
#                     padding_y="64px",
#                     style=CONTAINER_STYLE,
#                 ),
#                 page_key="projects",
#             ),
#         ),
#     )


import reflex as rx
from reflex_web.state import HonorItem, PortfolioState, ProjectItem
from reflex_web.styles import COLORS, CONTAINER_STYLE, MONO_LABEL
from reflex_web.components.navbar import navbar
from reflex_web.components.motion import (
    smooth_scroll,
    page_transition,
    motion_card,
    interactive_button,
    rolling_link,
    wave_text_reveal,
    clip_reveal_frame,
    project_visual_artwork,
)

CATEGORIES = ["All", "Data", "Web App", "Credentials"]
cfg = PortfolioState.site_config


def filter_chip(category: str) -> rx.Component:
    is_selected = PortfolioState.selected_category == category
    return interactive_button(
        category,
        on_click=PortfolioState.set_category(category),
        style={
            **MONO_LABEL,
            "padding": "9px 16px",
            "cursor": "pointer",
            "background_color": rx.cond(is_selected, COLORS["ink"], "transparent"),
            "color": rx.cond(is_selected, COLORS["bg"], COLORS["ink"]),
            "border": f"1px solid {COLORS['ink']}",
            "border_radius": "0px",
        },
    )


def view_mode_toggle() -> rx.Component:
    is_desc = PortfolioState.projects_view_mode == "descriptive"
    return rx.cond(
        PortfolioState.selected_category != "Credentials",
        rx.flex(
            interactive_button(
                "01 | DESCRIPTIVE",
                on_click=PortfolioState.set_projects_view_mode("descriptive"),
                style={
                    **MONO_LABEL,
                    "padding": "9px 14px",
                    "cursor": "pointer",
                    "background_color": rx.cond(
                        is_desc, cfg.accent_color, "transparent"
                    ),
                    "color": rx.cond(is_desc, COLORS["bg"], COLORS["ink"]),
                    "border": f"1px solid {COLORS['ink']}",
                    "border_radius": "0px",
                },
            ),
            interactive_button(
                "02 | VISUAL MASONRY",
                on_click=PortfolioState.set_projects_view_mode("visual"),
                style={
                    **MONO_LABEL,
                    "padding": "9px 14px",
                    "cursor": "pointer",
                    "background_color": rx.cond(
                        ~is_desc, cfg.accent_color, "transparent"
                    ),
                    "color": rx.cond(~is_desc, COLORS["bg"], COLORS["ink"]),
                    "border": f"1px solid {COLORS['ink']}",
                    "border_left": "none",
                    "border_radius": "0px",
                },
            ),
            align="center",
        ),
    )


def _project_launch_action(project: ProjectItem) -> rx.Component:
    return rx.cond(
        project.demo_url == "",
        rx.text("CASE ARCHIVE", style=MONO_LABEL),
        rx.cond(
            project.demo_url.startswith("http"),
            rolling_link(
                "Launch App ↗",
                href=project.demo_url,
                is_external=True,
                hover_color=cfg.accent_color,
                style={
                    **MONO_LABEL,
                    "color": COLORS["ink"],
                    "font_weight": "700",
                },
            ),
            rolling_link(
                "Interactive View →",
                href=project.demo_url,
                is_external=False,
                hover_color=cfg.accent_color,
                style={
                    **MONO_LABEL,
                    "color": COLORS["ink"],
                    "font_weight": "700",
                },
            ),
        ),
    )


def descriptive_project_card(project: ProjectItem) -> rx.Component:
    return motion_card(
        rx.box(
            clip_reveal_frame(
                rx.box(
                    project_visual_artwork(
                        project_id=project.id,
                        index=project.index,
                        accent_color=cfg.accent_color,
                        media_type=project.media_type,
                        media_url=project.media_url,
                        chart_preset=project.chart_preset,
                    ),
                    height="220px",
                    border_bottom=f"1px solid {COLORS['ink']}",
                ),
                enable_scroll=True,
            ),
            rx.box(
                rx.flex(
                    rx.text(
                        f"{project.index} — {project.category}",
                        style=MONO_LABEL,
                    ),
                    rx.text(project.year, style=MONO_LABEL),
                    justify="between",
                ),
                rx.heading(
                    project.title,
                    size="6",
                    letter_spacing="-0.025em",
                    margin_top="14px",
                ),
                rx.text(
                    project.summary,
                    color=COLORS["muted"],
                    margin_top="10px",
                    line_height="1.65",
                ),
                rx.box(
                    rx.text(
                        "MEASURED IMPACT:",
                        style={**MONO_LABEL, "color": COLORS["ink"]},
                    ),
                    rx.text(project.impact, font_size="0.9rem", margin_top="4px"),
                    background_color=COLORS["surface"],
                    border=f"1px solid {COLORS['border']}",
                    padding="14px 16px",
                    margin_top="18px",
                ),
                rx.flex(
                    rx.foreach(
                        project.stack,
                        lambda tag: rx.box(
                            rx.text(tag, style=MONO_LABEL),
                            border=f"1px solid {COLORS['border']}",
                            padding="4px 10px",
                        ),
                    ),
                    wrap="wrap",
                    gap="8px",
                    margin_top="20px",
                ),
                rx.flex(
                    interactive_button(
                        "Buka Studi Kasus",
                        on_click=PortfolioState.open_project(project.id),
                        style={
                            **MONO_LABEL,
                            "color": cfg.accent_color,
                            "font_weight": "700",
                            "background_color": "transparent",
                            "border": "none",
                            "padding": "0",
                            "cursor": "pointer",
                        },
                    ),
                    _project_launch_action(project),
                    justify="between",
                    align="center",
                    margin_top="28px",
                    padding_top="16px",
                    border_top=f"1px solid {COLORS['border']}",
                ),
                padding="28px",
            ),
            border=f"1px solid {COLORS['ink']}",
            box_shadow="none",
            border_radius="0px",
            background_color=COLORS["bg"],
            height="100%",
            custom_attrs={"data-cursor": "INSPECT"},
        ),
        layout_id=f"desc-{project.id}",
    )


def visual_masonry_tile(project: ProjectItem) -> rx.Component:
    arrow_svg = rx.html(
        '<svg width="14" height="14" viewBox="0 0 24 24" fill="none">'
        '<path d="M7 17L17 7M17 7H8M17 7V16" '
        'stroke="currentColor" stroke-width="2.2" stroke-linecap="square"/>'
        "</svg>"
    )
    tile_link_style = {
        "width": "32px",
        "height": "32px",
        "border_radius": "0px",
        "border": f"1px solid {COLORS['ink']}",
        "background_color": COLORS["ink"],
        "color": COLORS["bg"],
        "display": "flex",
        "align_items": "center",
        "justify_content": "center",
    }

    return rx.box(
        clip_reveal_frame(
            rx.box(
                rx.box(
                    project_visual_artwork(
                        project_id=project.id,
                        index=project.index,
                        accent_color=cfg.accent_color,
                        media_type=project.media_type,
                        media_url=project.media_url,
                        chart_preset=project.chart_preset,
                    ),
                    height="100%",
                    width="100%",
                ),
                rx.flex(
                    rx.button(
                        rx.html(
                            '<svg width="14" height="14" viewBox="0 0 24 24" fill="none">'
                            '<path d="M15 3H21V9M9 21H3V15M21 3L14 10M3 21L10 14" '
                            'stroke="currentColor" stroke-width="2.2" stroke-linecap="square"/>'
                            "</svg>"
                        ),
                        on_click=PortfolioState.open_project(project.id),
                        aria_label="Inspect Case Study",
                        style={
                            "width": "32px",
                            "height": "32px",
                            "border_radius": "0px",
                            "border": f"1px solid {COLORS['ink']}",
                            "background_color": COLORS["bg"],
                            "color": COLORS["ink"],
                            "cursor": "pointer",
                            "display": "flex",
                            "align_items": "center",
                            "justify_content": "center",
                            "padding": "0",
                        },
                        _hover={
                            "background_color": cfg.accent_color,
                            "color": "#F4F3EF",
                        },
                        custom_attrs={"data-cursor": "DETAIL"},
                    ),
                    rx.cond(
                        project.demo_url != "",
                        rx.cond(
                            project.demo_url.startswith("http"),
                            rx.link(
                                arrow_svg,
                                href=project.demo_url,
                                is_external=True,
                                aria_label="Launch External Application",
                                style=tile_link_style,
                                _hover={"background_color": cfg.accent_color},
                                custom_attrs={"data-cursor": "LAUNCH"},
                            ),
                            rx.link(
                                arrow_svg,
                                href=project.demo_url,
                                is_external=False,
                                aria_label="Open Interactive Dashboard",
                                style=tile_link_style,
                                _hover={"background_color": cfg.accent_color},
                                custom_attrs={"data-cursor": "LAUNCH"},
                            ),
                        ),
                    ),
                    gap="6px",
                    position="absolute",
                    bottom="12px",
                    right="12px",
                    z_index="5",
                ),
                position="relative",
                height="100%",
                width="100%",
                border=f"1px solid {COLORS['ink']}",
                border_radius="0px",
                box_shadow="none",
            ),
            enable_scroll=True,
            style={"flex": "1", "min_height": "0", "width": "100%"},
        ),
        rx.flex(
            rx.text(
                f"{project.index} | {project.title}",
                style={
                    **MONO_LABEL,
                    "color": COLORS["ink"],
                    "font_weight": "600",
                },
            ),
            rx.text(project.year, style=MONO_LABEL),
            justify="between",
            align="center",
            padding_top="8px",
            flex_shrink="0",
        ),
        class_name=f"masonry-span-{project.col_span} masonry-row-{project.row_span}",
        display="flex",
        flex_direction="column",
        height="100%",
        border_radius="0px",
    )


def honor_credential_card(honor: HonorItem) -> rx.Component:
    return motion_card(
        rx.box(
            rx.cond(
                honor.image_url != "",
                rx.image(
                    src=honor.image_url,
                    alt=honor.title,
                    width="100%",
                    height="168px",
                    object_fit="cover",
                    border_bottom=f"1px solid {COLORS['ink']}",
                ),
            ),
            rx.box(
                rx.flex(
                    rx.text(
                        f"CRED | {honor.index}",
                        style={
                            **MONO_LABEL,
                            "color": cfg.accent_color,
                            "font_weight": "700",
                        },
                    ),
                    rx.text(
                        f"{honor.category} · {honor.year}",
                        style=MONO_LABEL,
                    ),
                    justify="between",
                    align="center",
                    wrap="wrap",
                    gap="6px",
                ),
                rx.heading(
                    honor.title,
                    size="5",
                    letter_spacing="-0.02em",
                    margin_top="12px",
                    line_height="1.25",
                ),
                rx.text(
                    honor.issuer,
                    style={
                        **MONO_LABEL,
                        "color": COLORS["ink"],
                        "font_weight": "700",
                        "margin_top": "8px",
                    },
                ),
                rx.text(
                    honor.summary,
                    color=COLORS["muted"],
                    font_size="0.9rem",
                    line_height="1.6",
                    margin_top="10px",
                ),
                rx.flex(
                    rx.text(
                        honor.metric,
                        style={
                            **MONO_LABEL,
                            "color": cfg.accent_color,
                            "font_weight": "700",
                        },
                    ),
                    rx.cond(
                        honor.verify_url.startswith("http"),
                        rolling_link(
                            "VERIFY ↗",
                            href=honor.verify_url,
                            is_external=True,
                            hover_color=cfg.accent_color,
                            style={**MONO_LABEL, "font_weight": "700"},
                        ),
                        rolling_link(
                            "PROFILE →",
                            href=honor.verify_url,
                            is_external=False,
                            hover_color=cfg.accent_color,
                            style={**MONO_LABEL, "font_weight": "700"},
                        ),
                    ),
                    justify="between",
                    align="center",
                    wrap="wrap",
                    gap="8px",
                    margin_top="18px",
                    padding_top="14px",
                    border_top=f"1px solid {COLORS['border']}",
                ),
                padding="22px",
            ),
            border=f"1px solid {COLORS['ink']}",
            border_radius="0px",
            background_color=COLORS["bg"],
            height="100%",
        ),
        layout_id=f"honor-{honor.id}",
    )


def case_study_modal() -> rx.Component:
    p = PortfolioState.active_project
    return rx.cond(
        PortfolioState.has_active_project,
        rx.box(
            # Kotak Konten Pop-Up (klik di dalam tidak menutup; wheel/touch scroll di-isolasi dari Lenis)
            rx.box(
                # Modal Top Strip
                rx.flex(
                    rx.text(
                        f"CASE DOSSIER | {p.index} — {p.category}",
                        style={
                            **MONO_LABEL,
                            "color": cfg.accent_color,
                            "font_weight": "700",
                        },
                    ),
                    interactive_button(
                        "TUTUP",
                        on_click=PortfolioState.close_project,
                        style={
                            **MONO_LABEL,
                            "padding": "6px 14px",
                            "border": f"1px solid {COLORS['ink']}",
                            "background_color": COLORS["bg"],
                            "color": COLORS["ink"],
                            "cursor": "pointer",
                            "border_radius": "0px",
                        },
                    ),
                    justify="between",
                    align="center",
                    padding_bottom="16px",
                    border_bottom=f"1px solid {COLORS['ink']}",
                ),
                # Visual / Media Preview Banner (sinkron dengan Admin)
                rx.box(
                    project_visual_artwork(
                        project_id=p.id,
                        index=p.index,
                        accent_color=cfg.accent_color,
                        media_type=p.media_type,
                        media_url=p.media_url,
                        chart_preset=p.chart_preset,
                    ),
                    height="220px",
                    width="100%",
                    margin_top="18px",
                    border=f"1px solid {COLORS['ink']}",
                    overflow="hidden",
                ),
                # Title & Metric
                rx.heading(
                    p.title,
                    size="7",
                    letter_spacing="-0.03em",
                    margin_top="20px",
                ),
                rx.text(
                    p.metric_badge,
                    style={
                        **MONO_LABEL,
                        "color": cfg.accent_color,
                        "margin_top": "6px",
                    },
                ),
                # Structured 3-Part Editorial Breakdown
                rx.grid(
                    rx.box(
                        rx.text("01 | MASALAH", style=MONO_LABEL),
                        rx.text(
                            p.problem,
                            margin_top="8px",
                            line_height="1.65",
                            font_size="0.95rem",
                        ),
                        padding_top="18px",
                        border_top=f"1px solid {COLORS['border']}",
                    ),
                    rx.box(
                        rx.text("02 | ARSITEKTUR", style=MONO_LABEL),
                        rx.text(
                            p.architecture,
                            margin_top="8px",
                            line_height="1.65",
                            font_size="0.95rem",
                        ),
                        padding_top="18px",
                        border_top=f"1px solid {COLORS['border']}",
                    ),
                    columns=rx.breakpoints(initial="1", md="2"),
                    gap="24px",
                    margin_top="22px",
                ),
                rx.box(
                    rx.text(
                        "03 | HASIL TERUKUR",
                        style={**MONO_LABEL, "color": COLORS["ink"]},
                    ),
                    rx.text(
                        p.impact,
                        margin_top="6px",
                        line_height="1.65",
                        font_weight="500",
                    ),
                    margin_top="22px",
                    padding="18px",
                    background_color=COLORS["surface"],
                    border=f"1px solid {COLORS['ink']}",
                ),
                # Footer: Tech Stack + Interactive Demo Link + Source Repository (GitHub)
                rx.flex(
                    rx.flex(
                        rx.foreach(
                            p.stack,
                            lambda tag: rx.box(
                                rx.text(tag, style=MONO_LABEL),
                                border=f"1px solid {COLORS['border']}",
                                padding="4px 10px",
                            ),
                        ),
                        wrap="wrap",
                        gap="8px",
                    ),
                    rx.flex(
                        rx.cond(
                            p.demo_url != "",
                            rx.cond(
                                p.demo_url.startswith("http"),
                                rolling_link(
                                    "LIVE APP ↗",
                                    href=p.demo_url,
                                    is_external=True,
                                    hover_color=cfg.accent_color,
                                    style={
                                        **MONO_LABEL,
                                        "color": cfg.accent_color,
                                        "font_weight": "700",
                                    },
                                ),
                                rolling_link(
                                    "INTERACTIVE VIEW →",
                                    href=p.demo_url,
                                    is_external=False,
                                    hover_color=cfg.accent_color,
                                    style={
                                        **MONO_LABEL,
                                        "color": cfg.accent_color,
                                        "font_weight": "700",
                                    },
                                ),
                            ),
                        ),
                        rolling_link(
                            "SOURCE REPOSITORY",
                            href=p.repo_url,
                            is_external=True,
                            hover_color=cfg.accent_color,
                            style={
                                **MONO_LABEL,
                                "color": COLORS["ink"],
                                "font_weight": "700",
                            },
                        ),
                        gap="18px",
                        align="center",
                        wrap="wrap",
                    ),
                    justify="between",
                    align="center",
                    wrap="wrap",
                    gap="16px",
                    margin_top="24px",
                    padding_top="16px",
                    border_top=f"1px solid {COLORS['border']}",
                ),
                on_click=rx.stop_propagation,
                max_width="760px",
                width="100%",
                max_height="88vh",
                overflow_y="auto",
                overscroll_behavior="contain",
                background_color=COLORS["bg"],
                border=f"1px solid {COLORS['ink']}",
                box_shadow="none",
                border_radius="0px",
                padding="36px",
                cursor="default",
                custom_attrs={"data-lenis-prevent": ""},
            ),
            # Backdrop Area Luar (klik di sini menutup pop-up)
            on_click=PortfolioState.close_project,
            position="fixed",
            inset="0",
            background_color="rgba(18, 18, 18, 0.45)",
            backdrop_filter="blur(6px)",
            z_index="130",
            display="flex",
            align_items="center",
            justify_content="center",
            padding="24px",
            overflow_y="auto",
            overscroll_behavior="contain",
            cursor="pointer",
            custom_attrs={"data-lenis-prevent": ""},
        ),
    )


def _credentials_section() -> rx.Component:
    is_only_credentials = PortfolioState.selected_category == "Credentials"
    return rx.cond(
        (PortfolioState.selected_category == "All") | is_only_credentials,
        rx.box(
            rx.flex(
                rx.box(
                    rx.text(
                        "VERIFICATION | HONORS & CREDENTIALS",
                        style={
                            **MONO_LABEL,
                            "color": cfg.accent_color,
                            "font_weight": "700",
                        },
                    ),
                    rx.heading(
                        "Academic Honors & Certifications",
                        size="7",
                        letter_spacing="-0.025em",
                        margin_top="8px",
                    ),
                ),
                justify="between",
                align="end",
                wrap="wrap",
                gap="12px",
                margin_bottom="24px",
            ),
            rx.grid(
                rx.foreach(
                    PortfolioState.honors,
                    honor_credential_card,
                ),
                columns=rx.breakpoints(initial="1", md="3"),
                gap="22px",
            ),
            id="credentials",
            margin_top=rx.cond(is_only_credentials, "32px", "72px"),
            padding_top=rx.cond(is_only_credentials, "0px", "44px"),
            border_top=rx.cond(
                is_only_credentials, "none", f"1px solid {COLORS['ink']}"
            ),
        ),
    )


def projects_page() -> rx.Component:
    is_descriptive = PortfolioState.projects_view_mode == "descriptive"
    return rx.fragment(
        case_study_modal(),
        smooth_scroll(
            rx.box(
                navbar("/projects"),
                page_transition(
                    rx.box(
                        rx.text("ARCHIVE & CASE STUDIES", style=MONO_LABEL),
                        rx.box(
                            wave_text_reveal(
                                lines=["Selected Projects & Audits"],
                                accent_word="Projects",
                                accent_color=cfg.accent_color,
                                delay=0.14,
                            ),
                            margin_top="10px",
                        ),
                        rx.flex(
                            rx.flex(
                                *[filter_chip(cat) for cat in CATEGORIES],
                                gap="8px",
                                wrap="wrap",
                            ),
                            view_mode_toggle(),
                            justify="between",
                            align="center",
                            wrap="wrap",
                            gap="16px",
                            margin_top="28px",
                            padding_bottom="20px",
                            border_bottom=f"1px solid {COLORS['border']}",
                        ),
                        # Daftar Proyek (tampil saat All, Data, atau Web App)
                        rx.cond(
                            PortfolioState.selected_category != "Credentials",
                            rx.cond(
                                is_descriptive,
                                rx.grid(
                                    rx.foreach(
                                        PortfolioState.filtered_projects,
                                        descriptive_project_card,
                                    ),
                                    columns=rx.breakpoints(initial="1", md="2"),
                                    gap="28px",
                                    margin_top="32px",
                                ),
                                rx.box(
                                    rx.foreach(
                                        PortfolioState.filtered_projects,
                                        visual_masonry_tile,
                                    ),
                                    display="grid",
                                    grid_template_columns=rx.breakpoints(
                                        initial="1fr",
                                        sm="repeat(2, minmax(0, 1fr))",
                                        lg="repeat(3, minmax(0, 1fr))",
                                    ),
                                    grid_auto_rows="165px",
                                    grid_auto_flow="dense",
                                    gap="24px",
                                    margin_top="32px",
                                ),
                            ),
                        ),
                        # Credentials (default di bawah saat All, dan tampil di atas saat filter Credentials dipilih)
                        _credentials_section(),
                        padding_y="64px",
                        style=CONTAINER_STYLE,
                    ),
                    page_key="projects",
                ),
            ),
        ),
    )
