import reflex as rx
from reflex_web.state import PortfolioState
from reflex_web.styles import (
    COLORS,
    CONTAINER_STYLE,
    HALFTONE_GRID_BG,
    MONO_LABEL,
    SERIF_ACCENT,
)
from reflex_web.components.navbar import navbar
from reflex_web.components.motion import (
    smooth_scroll,
    page_transition,
    editorial_section,
    jumbo_pixel_hero,
    line_blur_wave_text,
    magnetic_element,
    rolling_link,
    kinetic_statement,
    pixel_hangeul_portal_enter,
    pixel_hangeul_portal_exit,
    split_screen_deck,
    coverflow_stage,
    pinned_pipeline_sequence,
)


def index() -> rx.Component:
    cfg = PortfolioState.site_config

    return smooth_scroll(
        rx.box(
            navbar("/"),
            page_transition(
                # 1. High-Density Jumbo Pixel Hero ("SAPERE AUDE") + Line-by-Line Blur-to-Sharp Description
                editorial_section(
                    rx.box(
                        rx.box(
                            rx.flex(
                                rx.text(
                                    cfg.hero_kicker,
                                    style=MONO_LABEL,
                                    class_name="gsap-reveal",
                                ),
                                rx.text(
                                    cfg.hero_status,
                                    style={
                                        **MONO_LABEL,
                                        "color": cfg.accent_color,
                                        "font_weight": "600",
                                    },
                                    class_name="gsap-reveal",
                                ),
                                justify="between",
                                wrap="wrap",
                                gap="12px",
                            ),
                            rx.box(
                                jumbo_pixel_hero(
                                    lines=[cfg.hero_line_1, cfg.hero_line_2],
                                    accent_word=cfg.hero_accent_word,
                                    accent_color=cfg.accent_color,
                                ),
                                margin_top="24px",
                            ),
                            rx.box(
                                class_name="gsap-line",
                                height="1px",
                                background_color=COLORS["ink"],
                                width="100%",
                                margin_y="clamp(20px, 4vh, 34px)",
                            ),
                            rx.flex(
                                line_blur_wave_text(
                                    lines=[
                                        cfg.hero_desc_1,
                                        cfg.hero_desc_2,
                                        cfg.hero_desc_3,
                                    ],
                                    trigger_mode="scroll",
                                    delay=0.35,
                                    font_size="1.08rem",
                                    line_height=1.65,
                                    color=COLORS["muted"],
                                    max_width="600px",
                                ),
                                rx.flex(
                                    magnetic_element(
                                        rolling_link(
                                            "Projects",
                                            href="/projects",
                                            hover_color=cfg.accent_color,
                                            cursor_label="PROJECTS",
                                            style={
                                                "background_color": COLORS["ink"],
                                                "color": COLORS["bg"],
                                                "padding": "14px 28px",
                                                "font_size": "0.9rem",
                                                "font_weight": "600",
                                                "border": f"1px solid {COLORS['ink']}",
                                            },
                                        ),
                                    ),
                                    magnetic_element(
                                        rolling_link(
                                            cfg.nav_cta_label,
                                            href=cfg.nav_cta_href,
                                            hover_color=cfg.accent_color,
                                            cursor_label="OPEN CV",
                                            style={
                                                "background_color": COLORS["bg"],
                                                "color": COLORS["ink"],
                                                "border": f"1px solid {COLORS['ink']}",
                                                "padding": "14px 28px",
                                                "font_size": "0.9rem",
                                                "font_weight": "600",
                                            },
                                        ),
                                    ),
                                    gap="16px",
                                    wrap="wrap",
                                    class_name="gsap-reveal",
                                ),
                                justify="between",
                                align="end",
                                wrap="wrap",
                                gap="24px",
                            ),
                            padding_y="clamp(36px, 7vh, 72px)",
                            style=CONTAINER_STYLE,
                        ),
                        style=HALFTONE_GRID_BG,
                    ),
                ),
                # 1. Portal Pembuka: "무함마드" Zoom-In menjadi ruang gelap Case Inspector
                pixel_hangeul_portal_enter(
                    accent_color=cfg.accent_color,
                    chamber_bg="#121212",
                ),
                # 2. Case Inspector di dalam ruang gelap #121212
                split_screen_deck(
                    items=PortfolioState.deck_items,
                    marquee_text=cfg.marquee_text,
                    accent_color=cfg.accent_color,
                    dark_chamber=True,
                ),
                # split_screen_deck(
                #     items=PortfolioState.honor_deck_items,
                #     marquee_text=cfg.marquee_text,
                #     accent_color=cfg.accent_color,
                #     dark_chamber=True,
                # ),
                # 3. Portal Penutup: Menyusut kembali ke "무함마드" & naik ke atas membuka Selected Work
                pixel_hangeul_portal_exit(
                    accent_color=cfg.accent_color,
                    chamber_bg="#121212",
                ),
                # 4. Selected Work dengan snap yang halus & tidak memaksa
                coverflow_stage(
                    items=PortfolioState.honor_deck_items,
                    accent_color=cfg.accent_color,
                ),
                # # 2. Full-Screen 100vh Pinned & Snap Case Inspector + True Stacking Deck
                # split_screen_deck(
                #     items=PortfolioState.deck_items,
                #     marquee_text=cfg.marquee_text,
                #     accent_color=cfg.accent_color,
                # ),
                # # 3. Full-Screen 100vh Scroll-Pinned & Snap 3D Funnel Stage
                # coverflow_stage(
                #     items=PortfolioState.deck_items,
                #     accent_color=cfg.accent_color,
                # ),
                # 4. Full-Screen 100vh Scroll-Pinned Execution Sequence
                pinned_pipeline_sequence(
                    accent_color=cfg.accent_color,
                ),
                # 5. Kinetic Broken-Line Statement with Magnetic Hover (Signal. over. noise.)
                editorial_section(
                    rx.box(
                        kinetic_statement(
                            lines=[
                                cfg.kinetic_line_1,
                                cfg.kinetic_line_2,
                                cfg.kinetic_line_3,
                            ],
                            accent_index=1,
                            accent_color=cfg.accent_color,
                        ),
                        padding_y="clamp(40px, 8vh, 76px)",
                        style=CONTAINER_STYLE,
                    ),
                    enable_scroll=True,
                ),
                # 6. Editorial Footer CTA
                editorial_section(
                    rx.box(
                        rx.box(
                            class_name="gsap-line",
                            height="1px",
                            background_color=COLORS["border"],
                            margin_bottom="clamp(28px, 6vh, 56px)",
                        ),
                        rx.flex(
                            rx.box(
                                rx.text(cfg.footer_kicker, style=MONO_LABEL),
                                rx.heading(
                                    cfg.footer_heading,
                                    rx.text.span(
                                        cfg.footer_accent,
                                        style=SERIF_ACCENT,
                                        font_size="clamp(2.1rem, 5vw, 3.2rem)",
                                    ),
                                    size="8",
                                    letter_spacing="-0.03em",
                                    margin_top="10px",
                                ),
                            ),
                            magnetic_element(
                                rolling_link(
                                    cfg.footer_cta_label,
                                    href="/contact",
                                    hover_color=COLORS["ink"],
                                    cursor_label="SAY HELLO",
                                    style={
                                        "background_color": cfg.accent_color,
                                        "color": "#F4F3EF",
                                        "padding": "16px 32px",
                                        "font_size": "0.95rem",
                                        "font_weight": "600",
                                        "border": f"1px solid {COLORS['ink']}",
                                    },
                                )
                            ),
                            justify="between",
                            align="center",
                            wrap="wrap",
                            gap="24px",
                        ),
                        padding_bottom="clamp(44px, 8vh, 88px)",
                        style=CONTAINER_STYLE,
                    ),
                    enable_scroll=True,
                ),
                page_key="home",
            ),
        ),
    )


home_page = index
