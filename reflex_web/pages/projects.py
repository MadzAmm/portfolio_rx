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
    jumbo_pixel_hero,
    page_circuit_overlay,
    clip_reveal_frame,
    project_visual_artwork,
    credential_list_showcase,
)

CATEGORIES = ["All", "Data", "Web App", "Credentials"]
cfg = PortfolioState.site_config


def filter_chip(category: str) -> rx.Component:
    is_selected = PortfolioState.selected_category == category
    return rx.box(
        rx.box(
            interactive_button(
                category,
                on_click=PortfolioState.set_category(category),
                class_name="proj-chip-btn",
                style={"font_weight": rx.cond(is_selected, "700", "500")},
            ),
            class_name="proj-cf-in",
        ),
        class_name=rx.cond(is_selected, "proj-cf proj-chip is-selected", "proj-cf proj-chip"),
    )


def view_mode_toggle() -> rx.Component:
    is_desc = PortfolioState.projects_view_mode == "descriptive"
    return rx.cond(
        PortfolioState.selected_category != "Credentials",
        rx.box(
            rx.box(
                interactive_button(
                    "01 | DESCRIPTIVE",
                    on_click=PortfolioState.set_projects_view_mode("descriptive"),
                    class_name="proj-seg-btn",
                    style={
                        "background_color": rx.cond(
                            is_desc, cfg.accent_color, "transparent"
                        ),
                        "color": rx.cond(is_desc, "#F4F3EF", COLORS["ink"]),
                        "font_weight": rx.cond(is_desc, "700", "500"),
                    },
                ),
                interactive_button(
                    "02 | VISUAL MASONRY",
                    on_click=PortfolioState.set_projects_view_mode("visual"),
                    class_name="proj-seg-btn",
                    style={
                        "background_color": rx.cond(
                            ~is_desc, cfg.accent_color, "transparent"
                        ),
                        "color": rx.cond(~is_desc, "#F4F3EF", COLORS["ink"]),
                        "font_weight": rx.cond(~is_desc, "700", "500"),
                    },
                ),
                class_name="proj-cf-in",
            ),
            class_name="proj-cf proj-seg",
        ),
    )


def _project_launch_action(project: ProjectItem) -> rx.Component:
    return rx.cond(
        project.demo_url == "",
        rx.text("CASE ARCHIVE", style=MONO_LABEL),
        rx.cond(
            project.demo_url.startswith("http"),
            rolling_link(
                rx.cond(
                    project.demo_label != "",
                    f"{project.demo_label} ↗",
                    "Launch App ↗",
                ),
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
                rx.cond(
                    project.demo_label != "",
                    f"{project.demo_label} →",
                    "Interactive View →",
                ),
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
            rx.box(
                rx.box(
                    rx.box(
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
                                    height="clamp(185px, 24vw, 224px)",
                                    width="100%",
                                ),
                                enable_scroll=True,
                            ),
                            class_name="proj-cf-in",
                        ),
                        class_name="proj-cf proj-cf-sm",
                    ),
                    padding="14px 14px 0 14px",
                ),
                rx.flex(
                    rx.flex(
                        rx.text(
                            f"{project.index} — {project.category}",
                            style=MONO_LABEL,
                        ),
                        rx.text(project.year, style=MONO_LABEL),
                        justify="between",
                        gap="8px",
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
                        rx.box(
                            rx.text(
                                "MEASURED IMPACT:",
                                style={**MONO_LABEL, "color": COLORS["ink"]},
                            ),
                            rx.text(project.impact, font_size="0.9rem", margin_top="4px"),
                            class_name="proj-cf-in",
                            padding="14px 16px",
                        ),
                        class_name="proj-cf proj-cf-xs",
                        margin_top="18px",
                    ),
                    rx.flex(
                        rx.foreach(
                            project.stack,
                            lambda tag: rx.box(
                                rx.box(
                                    rx.text(tag, style=MONO_LABEL),
                                    class_name="proj-cf-in",
                                    padding="4px 10px",
                                ),
                                class_name="proj-cf proj-tag",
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
                        wrap="wrap",
                        gap="10px",
                        margin_top="auto",
                        padding_top="20px",
                        border_top=f"1px solid {COLORS['border']}",
                    ),
                    direction="column",
                    padding="clamp(20px, 2.5vw, 28px)",
                    flex="1",
                    width="100%",
                ),
                class_name="proj-cf-in",
            ),
            class_name="proj-cf proj-card",
            custom_attrs={"data-cursor": "INSPECT"},
        ),
        layout_id=f"desc-{project.id}",
        style={"height": "100%"},
    )


def visual_masonry_tile(project: ProjectItem) -> rx.Component:
    arrow_svg = rx.html(
        '<svg width="14" height="14" viewBox="0 0 24 24" fill="none">'
        '<path d="M7 17L17 7M17 7H8M17 7V16" '
        'stroke="currentColor" stroke-width="2.2" stroke-linecap="square"/>'
        "</svg>"
    )

    return rx.box(
        rx.box(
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
                        height="100%",
                        width="100%",
                    ),
                    enable_scroll=True,
                    style={"height": "100%", "width": "100%"},
                ),
                rx.flex(
                    rx.box(
                        rx.box(
                            rx.button(
                                rx.html(
                                    '<svg width="14" height="14" viewBox="0 0 24 24" fill="none">'
                                    '<path d="M15 3H21V9M9 21H3V15M21 3L14 10M3 21L10 14" '
                                    'stroke="currentColor" stroke-width="2.2" stroke-linecap="square"/>'
                                    "</svg>"
                                ),
                                on_click=PortfolioState.open_project(project.id),
                                aria_label="Inspect Case Study",
                                class_name="proj-icon-hit",
                                custom_attrs={"data-cursor": "DETAIL"},
                            ),
                            class_name="proj-cf-in",
                        ),
                        class_name="proj-cf proj-icon-btn",
                    ),
                    rx.cond(
                        project.demo_url != "",
                        rx.cond(
                            project.demo_url.startswith("http"),
                            rx.box(
                                rx.box(
                                    rx.link(
                                        arrow_svg,
                                        href=project.demo_url,
                                        is_external=True,
                                        aria_label=rx.cond(
                                            project.demo_label != "",
                                            project.demo_label,
                                            "Launch External Application",
                                        ),
                                        class_name="proj-icon-hit",
                                        custom_attrs={"data-cursor": "LAUNCH"},
                                    ),
                                    class_name="proj-cf-in",
                                ),
                                class_name="proj-cf proj-icon-btn is-solid",
                            ),
                            rx.box(
                                rx.box(
                                    rx.link(
                                        arrow_svg,
                                        href=project.demo_url,
                                        is_external=False,
                                        aria_label=rx.cond(
                                            project.demo_label != "",
                                            project.demo_label,
                                            "Open Dashboard",
                                        ),
                                        class_name="proj-icon-hit",
                                        custom_attrs={"data-cursor": "LAUNCH"},
                                    ),
                                    class_name="proj-cf-in",
                                ),
                                class_name="proj-cf proj-icon-btn is-solid",
                            ),
                        ),
                    ),
                    gap="6px",
                    position="absolute",
                    bottom="14px",
                    right="18px",
                    z_index="5",
                ),
                class_name="proj-cf-in",
            ),
            class_name="proj-cf proj-tile",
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
            gap="8px",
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
            rx.box(
                rx.cond(
                    honor.image_url != "",
                    rx.box(
                        rx.box(
                            rx.box(
                                rx.image(
                                    src=honor.image_url,
                                    alt=honor.title,
                                    width="100%",
                                    height="168px",
                                    object_fit="cover",
                                    display="block",
                                ),
                                class_name="proj-cf-in",
                            ),
                            class_name="proj-cf proj-cf-sm",
                        ),
                        padding="12px 12px 0 12px",
                    ),
                ),
                rx.flex(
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
                        rx.box(
                            rx.box(
                                rx.text(
                                    honor.metric,
                                    style={
                                        **MONO_LABEL,
                                        "color": cfg.accent_color,
                                        "font_weight": "700",
                                    },
                                ),
                                class_name="proj-cf-in",
                                padding="4px 10px",
                            ),
                            class_name="proj-cf proj-tag is-surface",
                        ),
                        rx.cond(
                            honor.verify_url != "",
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
                        ),
                        justify="between",
                        align="center",
                        wrap="wrap",
                        gap="8px",
                        margin_top="auto",
                        padding_top="18px",
                        border_top=f"1px solid {COLORS['border']}",
                    ),
                    direction="column",
                    padding="22px",
                    flex="1",
                    width="100%",
                ),
                class_name="proj-cf-in",
            ),
            class_name="proj-cf proj-card",
        ),
        layout_id=f"honor-{honor.id}",
        style={"height": "100%"},
    )


def case_study_modal() -> rx.Component:
    p = PortfolioState.active_project
    return rx.cond(
        PortfolioState.has_active_project,
        rx.box(
            # Kotak Konten Pop-Up (tl-br chamfer frame, hidden scrollbar, scroll terisolasi dari Lenis)
            rx.box(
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
                        rx.box(
                            rx.box(
                                interactive_button(
                                    "TUTUP",
                                    on_click=PortfolioState.close_project,
                                    class_name="proj-chip-btn",
                                    style={"padding": "6px 14px", "min_height": "32px"},
                                ),
                                class_name="proj-cf-in",
                            ),
                            class_name="proj-cf proj-chip",
                        ),
                        justify="between",
                        align="center",
                        gap="12px",
                        wrap="wrap",
                        padding_bottom="16px",
                        border_bottom=f"1px solid {COLORS['ink']}",
                    ),
                    # Visual / Media Preview Banner (sinkron dengan Admin)
                    rx.box(
                        rx.box(
                            project_visual_artwork(
                                project_id=p.id,
                                index=p.index,
                                accent_color=cfg.accent_color,
                                media_type=p.media_type,
                                media_url=p.media_url,
                                chart_preset=p.chart_preset,
                            ),
                            class_name="proj-cf-in",
                            height="clamp(145px, 28dvh, 220px)",
                            width="100%",
                        ),
                        class_name="proj-cf proj-cf-sm",
                        width="100%",
                        margin_top="18px",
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
                    # Structured 3-Part Editorial Breakdown (cross-cut inner panels)
                    rx.grid(
                        rx.box(
                            rx.box(
                                rx.text("01 | MASALAH", style=MONO_LABEL),
                                rx.text(
                                    p.problem,
                                    margin_top="8px",
                                    line_height="1.65",
                                    font_size="0.95rem",
                                ),
                                class_name="proj-cf-in",
                                padding="16px",
                            ),
                            class_name="proj-cf proj-cf-xs",
                            style={"--pc-bg": COLORS["bg"]},
                        ),
                        rx.box(
                            rx.box(
                                rx.text("02 | ARSITEKTUR", style=MONO_LABEL),
                                rx.text(
                                    p.architecture,
                                    margin_top="8px",
                                    line_height="1.65",
                                    font_size="0.95rem",
                                ),
                                class_name="proj-cf-in",
                                padding="16px",
                            ),
                            class_name="proj-cf proj-cf-xs",
                            style={"--pc-bg": COLORS["bg"]},
                        ),
                        columns=rx.breakpoints(initial="1", md="2"),
                        gap="16px",
                        margin_top="20px",
                    ),
                    rx.box(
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
                            class_name="proj-cf-in",
                            padding="18px",
                        ),
                        class_name="proj-cf proj-cf-sm",
                        style={"--pc-bg": COLORS["surface"]},
                        margin_top="18px",
                    ),
                    # Footer: Tech Stack + Interactive Demo Link + Source Repository (GitHub)
                    rx.flex(
                        rx.flex(
                            rx.foreach(
                                p.stack,
                                lambda tag: rx.box(
                                    rx.box(
                                        rx.text(tag, style=MONO_LABEL),
                                        class_name="proj-cf-in",
                                        padding="4px 10px",
                                    ),
                                    class_name="proj-cf proj-tag",
                                ),
                            ),
                            wrap="wrap",
                            gap="8px",
                        ),
                        rx.flex(
                            rx.cond(
                                (PortfolioState.active_project_detail_url != "")
                                & (p.demo_url != PortfolioState.active_project_detail_url),
                                rolling_link(
                                    "FULL CASE STUDY →",
                                    href=PortfolioState.active_project_detail_url,
                                    is_external=False,
                                    hover_color=cfg.accent_color,
                                    style={
                                        **MONO_LABEL,
                                        "color": cfg.accent_color,
                                        "font_weight": "700",
                                    },
                                ),
                            ),
                            rx.cond(
                                p.demo_url != "",
                                rx.cond(
                                    p.demo_url.startswith("http"),
                                    rolling_link(
                                        rx.cond(
                                            p.demo_label != "",
                                            f"{p.demo_label} ↗",
                                            "LIVE APP ↗",
                                        ),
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
                                        rx.cond(
                                            p.demo_label != "",
                                            f"{p.demo_label} →",
                                            "INTERACTIVE VIEW →",
                                        ),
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
                            rx.cond(
                                p.repo_url != "",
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
                    class_name="proj-cf-in proj-modal-scroll",
                    custom_attrs={"data-lenis-prevent": ""},
                ),
                on_click=rx.stop_propagation,
                class_name="proj-cf proj-modal-shell",
                custom_attrs={"data-lenis-prevent": ""},
            ),
            # Backdrop Area Luar (klik di sini menutup pop-up)
            on_click=PortfolioState.close_project,
            class_name="proj-modal-backdrop",
            position="fixed",
            inset="0",
            background_color="rgba(18, 18, 18, 0.48)",
            backdrop_filter="blur(6px)",
            z_index="130",
            display="flex",
            align_items="center",
            justify_content="center",
            padding="clamp(10px, 3vw, 24px)",
            overflow_y="auto",
            overscroll_behavior="contain",
            cursor="pointer",
            custom_attrs={"data-lenis-prevent": ""},
        ),
    )


def credentials_view_toggle() -> rx.Component:
    is_cards = PortfolioState.credentials_view_mode == "cards"
    is_list = PortfolioState.credentials_view_mode == "list"
    return rx.box(
        rx.box(
            interactive_button(
                "01 | INDEX",
                on_click=PortfolioState.set_credentials_view_mode("list"),
                class_name="proj-seg-btn",
                style={
                    "background_color": rx.cond(is_list, cfg.accent_color, "transparent"),
                    "color": rx.cond(is_list, "#F4F3EF", COLORS["ink"]),
                    "font_weight": rx.cond(is_list, "700", "500"),
                },
            ),
            interactive_button(
                "02 | CARDS",
                on_click=PortfolioState.set_credentials_view_mode("cards"),
                class_name="proj-seg-btn",
                style={
                    "background_color": rx.cond(is_cards, cfg.accent_color, "transparent"),
                    "color": rx.cond(is_cards, "#F4F3EF", COLORS["ink"]),
                    "font_weight": rx.cond(is_cards, "700", "500"),
                },
            ),
            class_name="proj-cf-in",
        ),
        class_name="proj-cf proj-seg",
    )


def _credentials_section() -> rx.Component:
    is_only_credentials = PortfolioState.selected_category == "Credentials"
    is_list = PortfolioState.credentials_view_mode == "list"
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
                    min_width="0",
                ),
                credentials_view_toggle(),
                justify="between",
                align="end",
                wrap="wrap",
                gap="16px",
                margin_bottom="24px",
                width="100%",
            ),
            rx.cond(
                is_list,
                credential_list_showcase(
                    items=PortfolioState.honor_deck_items,
                    accent_color=cfg.accent_color,
                ),
                rx.grid(
                    rx.foreach(
                        PortfolioState.honors,
                        honor_credential_card,
                    ),
                    columns=rx.breakpoints(initial="1", sm="2", lg="3"),
                    gap="22px",
                ),
            ),
            id="credentials",
            margin_top=rx.cond(is_only_credentials, "32px", "72px"),
            padding_top=rx.cond(is_only_credentials, "0px", "44px"),
            border_top="none",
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
                        # Continuous unbroken PCB circuit synced across Header -> Filters -> Grid -> Credentials
                        page_circuit_overlay(accent_color=cfg.accent_color),
                        # Content layer intentionally omits z-index so CredentialListShowcase fixed preview (z=70) stays above pixel canvas (z=15)
                        rx.box(
                            rx.box(
                                rx.flex(
                                    rx.text(
                                        "ARCHIVE & CASE STUDIES · AUDITS",
                                        style=MONO_LABEL,
                                    ),
                                    rx.text(
                                        "INTERACTIVE PIXEL HEADER",
                                        style={
                                            **MONO_LABEL,
                                            "color": cfg.accent_color,
                                            "font_weight": "600",
                                        },
                                    ),
                                    justify="between",
                                    align="center",
                                    wrap="wrap",
                                    gap="10px",
                                ),
                                rx.heading(
                                    "Selected Projects & Audits",
                                    as_="h1",
                                    class_name="sr-only",
                                ),
                                rx.box(
                                    jumbo_pixel_hero(
                                        lines=["SELECTED", "PROJECTS"],
                                        accent_word="PROJECTS",
                                        accent_color=cfg.accent_color,
                                        sub=5,
                                        max_height_px=240,
                                    ),
                                    margin_top="14px",
                                ),
                                custom_attrs={"data-hero-circuit-host": "true"},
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
                                margin_top="clamp(18px, 3vh, 28px)",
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
                            position="relative",
                            padding_y="clamp(36px, 6vh, 64px)",
                            style=CONTAINER_STYLE,
                        ),
                        position="relative",
                        overflow="clip",
                        background_color="var(--theme-bg, #F4F3EF)",
                        width="100%",
                        min_height="calc(100dvh - 64px)",
                        custom_attrs={"data-page-circuit-host": "true"},
                    ),
                    page_key="projects",
                ),
            ),
        ),
    )
