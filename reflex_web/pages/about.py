import reflex as rx
from reflex_web.state import PortfolioState, PedigreeItem, CapabilityItem
from reflex_web.styles import COLORS, CONTAINER_STYLE, MONO_LABEL, SERIF_ACCENT
from reflex_web.components.navbar import navbar
from reflex_web.components.motion import (
    smooth_scroll,
    page_transition,
    editorial_section,
    line_blur_wave_text,
    chamfer_magnetic_button,
    jumbo_pixel_hero,
    page_circuit_overlay,
)


def pedigree_row(ped: PedigreeItem) -> rx.Component:
    cfg = PortfolioState.site_config
    return rx.box(
        rx.box(
            rx.grid(
                rx.box(
                    rx.box(
                        rx.box(
                            rx.text(
                                ped.year,
                                style={
                                    **MONO_LABEL,
                                    "color": cfg.accent_color,
                                    "font_weight": "700",
                                },
                            ),
                            class_name="proj-cf-in",
                            padding="5px 10px",
                        ),
                        class_name="proj-cf about-year-tag",
                    ),
                    min_width="0",
                ),
                rx.heading(
                    ped.title,
                    size="5",
                    letter_spacing="-0.02em",
                    weight="bold",
                    line_height="1.25",
                    min_width="0",
                ),
                rx.text(
                    ped.detail,
                    color=COLORS["muted"],
                    font_size="0.95rem",
                    line_height="1.6",
                    min_width="0",
                ),
                columns=rx.breakpoints(
                    initial="1",
                    md="minmax(0, 0.95fr) minmax(0, 1.85fr) minmax(0, 2.35fr)",
                ),
                gap="clamp(12px, 2vw, 20px)",
                align="center",
            ),
            class_name="proj-cf-in",
            padding="clamp(16px, 2.4vw, 24px)",
        ),
        class_name="proj-cf about-pedigree-card gsap-reveal",
    )


def capability_bullet_row(item: rx.Var[str], idx: rx.Var[int]) -> rx.Component:
    cfg = PortfolioState.site_config
    return rx.flex(
        rx.text(
            rx.cond(idx < 9, f"0{idx + 1}", f"{idx + 1}"),
            color=cfg.accent_color,
            style={
                **MONO_LABEL,
                "font_size": "0.65rem",
                "font_weight": "700",
                "flex_shrink": "0",
            },
        ),
        rx.text(
            item,
            color=COLORS["ink"],
            font_size="0.92rem",
            line_height="1.48",
            min_width="0",
        ),
        align="baseline",
        gap="10px",
        width="100%",
        class_name="about-cap-bullet",
    )


def awwwards_capability_box(cap: rx.Var[CapabilityItem]) -> rx.Component:
    cfg = PortfolioState.site_config
    return rx.box(
        rx.box(
            rx.flex(
                rx.box(
                    rx.box(
                        rx.text(
                            cap.num,
                            style={
                                **MONO_LABEL,
                                "color": cfg.accent_color,
                                "font_weight": "700",
                            },
                        ),
                        class_name="proj-cf-in",
                        padding="3px 8px",
                    ),
                    class_name="proj-cf about-cap-num",
                ),
                rx.text(
                    cap.tag,
                    style={**MONO_LABEL, "text_align": "right"},
                    min_width="0",
                ),
                justify="between",
                align="center",
                gap="10px",
                padding_bottom="14px",
                border_bottom=f"1px solid {COLORS['ink']}",
            ),
            rx.box(
                rx.heading(
                    cap.title,
                    size="6",
                    weight="bold",
                    letter_spacing="-0.03em",
                    line_height="1.15",
                    margin_top="18px",
                ),
                rx.text(
                    cap.italic_sub,
                    style={
                        **SERIF_ACCENT,
                        "font_size": "clamp(1.3rem, 2vw, 1.6rem)",
                        "color": COLORS["muted"],
                        "line_height": "1.15",
                    },
                    margin_top="4px",
                ),
            ),
            rx.vstack(
                rx.foreach(cap.bullets, capability_bullet_row),
                align="start",
                spacing="0",
                margin_top="18px",
                width="100%",
            ),
            class_name="proj-cf-in",
            padding="clamp(20px, 2.8vw, 28px)",
        ),
        class_name="proj-cf about-cap-card gsap-reveal",
    )


def about_page() -> rx.Component:
    cfg = PortfolioState.site_config
    full_headline = f"{cfg.about_headline_1} {cfg.about_headline_2}"
    return smooth_scroll(
        rx.box(
            navbar("/about"),
            page_transition(
                rx.box(
                    # Continuous unbroken PCB circuit with glowing accent nodes
                    page_circuit_overlay(accent_color=cfg.accent_color),
                    # Content layer omits z-index so fixed pixel hero canvas (z=15) stays visible
                    rx.box(
                        # Top Header: Single CMS-driven Pixel Hero aligned with Home / Projects / Contact
                        rx.box(
                            rx.flex(
                                rx.text(
                                    "PROFILE & METHODOLOGY",
                                    style=MONO_LABEL,
                                ),
                                rx.cond(
                                    PortfolioState.has_nav_cta,
                                    chamfer_magnetic_button(
                                        label=PortfolioState.nav_cta_display_label,
                                        href=cfg.nav_cta_href,
                                        variant="solid",
                                        size="sm",
                                        corners="tl-br",
                                        chamfer=10,
                                        accent_color=cfg.accent_color,
                                        cursor_label="VIEW CV",
                                    ),
                                ),
                                justify="between",
                                align="center",
                                wrap="wrap",
                                gap="14px",
                            ),
                            rx.heading(
                                full_headline,
                                as_="h1",
                                class_name="sr-only",
                            ),
                            rx.box(
                                jumbo_pixel_hero(
                                    lines=[full_headline],
                                    accent_word=cfg.about_accent_word,
                                    accent_color=cfg.accent_color,
                                    sub=3,
                                    max_height_px=240,
                                    auto_wrap=True,
                                ),
                                margin_top="16px",
                            ),
                            padding_bottom="clamp(16px, 2.5vh, 24px)",
                            border_bottom=f"1px solid {COLORS['border']}",
                            custom_attrs={"data-hero-circuit-host": "true"},
                        ),
                        # Editorial Body wrapped separately so hero canvas never shares a stacking context
                        editorial_section(
                            rx.box(
                                # 01: CMS Narrative Manifesto
                                rx.cond(
                                    (cfg.about_p1 != "") | (cfg.about_p2 != ""),
                                    rx.box(
                                        rx.box(
                                            rx.flex(
                                                rx.text(
                                                    "01 | PHILOSOPHY & APPROACH",
                                                    style=MONO_LABEL,
                                                ),
                                                rx.text(
                                                    "METHODOLOGY",
                                                    style={
                                                        **MONO_LABEL,
                                                        "color": cfg.accent_color,
                                                        "font_weight": "700",
                                                    },
                                                ),
                                                justify="between",
                                                align="center",
                                                wrap="wrap",
                                                gap="10px",
                                                padding_bottom="14px",
                                                border_bottom=f"1px solid {COLORS['border']}",
                                                margin_bottom="22px",
                                            ),
                                            rx.vstack(
                                                rx.cond(
                                                    cfg.about_p1 != "",
                                                    line_blur_wave_text(
                                                        text=cfg.about_p1,
                                                        max_chars=90,
                                                        trigger_mode="scroll",
                                                        font_size="clamp(1.02rem, 1.8vw, 1.2rem)",
                                                        line_height=1.56,
                                                        letter_spacing="-0.015em",
                                                        color=COLORS["ink"],
                                                        max_width="860px",
                                                    ),
                                                ),
                                                rx.cond(
                                                    cfg.about_p2 != "",
                                                    line_blur_wave_text(
                                                        text=cfg.about_p2,
                                                        max_chars=90,
                                                        trigger_mode="scroll",
                                                        font_size="clamp(1.02rem, 1.8vw, 1.2rem)",
                                                        line_height=1.56,
                                                        letter_spacing="-0.015em",
                                                        color=COLORS["ink"],
                                                        max_width="860px",
                                                    ),
                                                ),
                                                spacing="5",
                                                max_width="860px",
                                                width="100%",
                                            ),
                                            class_name="proj-cf-in",
                                            padding="clamp(22px, 3.5vw, 38px)",
                                        ),
                                        class_name="proj-cf about-manifesto gsap-reveal",
                                    ),
                                ),
                                # 02: Academic & Engineering Index (CMS pedigree_items)
                                rx.cond(
                                    PortfolioState.pedigree_items.length() > 0,
                                    rx.box(
                                        rx.box(
                                            class_name="gsap-line",
                                            height="1px",
                                            background_color=COLORS["border"],
                                            margin_y="clamp(36px, 5vh, 52px)",
                                        ),
                                        rx.flex(
                                            rx.text(
                                                "02 | ACADEMIC & ENGINEERING INDEX",
                                                style=MONO_LABEL,
                                            ),
                                            rx.text(
                                                PortfolioState.pedigree_items.length(),
                                                " ENTRIES",
                                                style={
                                                    **MONO_LABEL,
                                                    "color": cfg.accent_color,
                                                    "font_weight": "700",
                                                },
                                            ),
                                            justify="between",
                                            align="center",
                                            wrap="wrap",
                                            gap="10px",
                                            margin_bottom="16px",
                                        ),
                                        rx.vstack(
                                            rx.foreach(
                                                PortfolioState.pedigree_items,
                                                pedigree_row,
                                            ),
                                            spacing="3",
                                            width="100%",
                                        ),
                                        width="100%",
                                    ),
                                ),
                                # 03: Technical Capabilities (CMS capabilities)
                                rx.cond(
                                    PortfolioState.capabilities.length() > 0,
                                    rx.box(
                                        rx.box(
                                            class_name="gsap-line",
                                            height="1px",
                                            background_color=COLORS["border"],
                                            margin_y="clamp(36px, 5vh, 52px)",
                                        ),
                                        rx.flex(
                                            rx.text(
                                                "03 | TECHNICAL CAPABILITIES",
                                                style=MONO_LABEL,
                                            ),
                                            rx.text(
                                                PortfolioState.capabilities.length(),
                                                " DOMAINS",
                                                style={
                                                    **MONO_LABEL,
                                                    "color": cfg.accent_color,
                                                    "font_weight": "700",
                                                },
                                            ),
                                            justify="between",
                                            align="center",
                                            wrap="wrap",
                                            gap="10px",
                                            margin_bottom="18px",
                                        ),
                                        rx.grid(
                                            rx.foreach(
                                                PortfolioState.capabilities,
                                                awwwards_capability_box,
                                            ),
                                            columns=rx.breakpoints(
                                                initial="1",
                                                sm="repeat(2, minmax(0, 1fr))",
                                                lg="repeat(3, minmax(0, 1fr))",
                                            ),
                                            gap="clamp(16px, 2.2vw, 24px)",
                                            align="stretch",
                                        ),
                                        width="100%",
                                    ),
                                ),
                                margin_top="clamp(28px, 4.5vh, 44px)",
                                width="100%",
                            ),
                        ),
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
                page_key="about",
            ),
        ),
    )
