import reflex as rx
from reflex_web.state import PortfolioState
from reflex_web.styles import (
    COLORS,
    CONTAINER_STYLE,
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
    neural_prediction_showcase,
    chamfer_magnetic_button,
    pixel_hangeul_portal_enter,
    pixel_hangeul_portal_exit,
    split_screen_deck,
    coverflow_stage,
    pinned_pipeline_sequence,
    line_blur_wave_text,
    hero_circuit_overlay,
    deferred_mount,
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
                            padding_y="clamp(36px, 7vh, 72px)",
                            style={
                                **CONTAINER_STYLE,
                                "position": "relative",
                                "z_index": "1",
                            },
                        ),
                        hero_circuit_overlay(accent_color=cfg.accent_color),
                        style={
                            "background_color": "var(--theme-bg, #F4F3EF)",
                            "position": "relative",
                            "overflow": "hidden",
                        },
                        custom_attrs={"data-hero-circuit-host": "true"},
                    ),
                ),
                # 1. Portal Pembuka: "무함마드" Zoom-In menjadi ruang gelap Case Inspector
                pixel_hangeul_portal_enter(
                    accent_color=cfg.accent_color,
                    chamber_bg="#121212",
                ),
                # 2. Case Inspector di dalam ruang gelap #121212
                deferred_mount(
                    split_screen_deck(
                        items=PortfolioState.deck_items,
                        marquee_text=cfg.marquee_text,
                        accent_color=cfg.accent_color,
                        dark_chamber=True,
                    ),
                    delay_ms=980,
                    min_height="100vh",
                    placeholder_bg="#121212",
                ),
                # 3. Portal Penutup: Menyusut kembali ke "무함마드" & naik ke atas membuka Selected Work
                deferred_mount(
                    pixel_hangeul_portal_exit(
                        accent_color=cfg.accent_color,
                        chamber_bg="#121212",
                    ),
                    delay_ms=1060,
                    min_height="60vh",
                    placeholder_bg="#121212",
                ),
                # 4. Selected Work dengan snap yang halus & tidak memaksa
                deferred_mount(
                    coverflow_stage(
                        items=PortfolioState.honor_deck_items,
                        accent_color=cfg.accent_color,
                    ),
                    delay_ms=1200,
                    min_height="80vh",
                    placeholder_bg="var(--theme-bg, #F4F3EF)",
                ),
                deferred_mount(
                    pinned_pipeline_sequence(
                        skills=PortfolioState.skill_stack_items,
                        accent_color=cfg.accent_color,
                    ),
                    delay_ms=1380,
                    min_height="100vh",
                    placeholder_bg="var(--theme-bg, #F4F3EF)",
                ),
                # 5. Neural Network Softmax Pixel Classifier (CAT 0.50 · FISH 0.10 · FOX 0.40)
                deferred_mount(
                    neural_prediction_showcase(
                        accent_color=cfg.accent_color,
                    ),
                    delay_ms=1560,
                    min_height="60vh",
                    placeholder_bg="var(--theme-bg, #F4F3EF)",
                ),
                # 6. Editorial Footer CTA (no divider line, no 06 kicker)
                deferred_mount(
                    editorial_section(
                        rx.box(
                            rx.flex(
                                rx.box(
                                    rx.heading(
                                        cfg.footer_heading,
                                        rx.text.span(
                                            cfg.footer_accent,
                                            style=SERIF_ACCENT,
                                            font_size="clamp(2.15rem, 5vw, 3.35rem)",
                                        ),
                                        size="8",
                                        letter_spacing="-0.03em",
                                        line_height="1.08",
                                        font_size="clamp(1.9rem, 4.6vw, 3.05rem)",
                                    ),
                                ),
                                chamfer_magnetic_button(
                                    label=cfg.footer_cta_label,
                                    href="/contact",
                                    variant="solid",
                                    corners="tl-br",
                                    chamfer=14,
                                    border_width=1.25,
                                    draw_width=3.5,
                                    accent_color=cfg.accent_color,
                                    cursor_label="PREDICT",
                                ),
                                justify="between",
                                align="center",
                                wrap="wrap",
                                gap="24px",
                            ),
                            padding_top="clamp(20px, 4vh, 44px)",
                            padding_bottom="clamp(44px, 8vh, 88px)",
                            style=CONTAINER_STYLE,
                        ),
                        enable_scroll=True,
                    ),
                    delay_ms=1650,
                    min_height="220px",
                    placeholder_bg="var(--theme-bg, #F4F3EF)",
                ),
                page_key="home",
            ),
        ),
    )


home_page = index
