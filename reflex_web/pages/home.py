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
    split_screen_deck,
    coverflow_stage,
    pinned_pipeline_sequence,
)


def index() -> rx.Component:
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
                                    "DATA ANALYST & FULL-STACK PYTHON ENGINEER",
                                    style=MONO_LABEL,
                                    class_name="gsap-reveal",
                                ),
                                rx.text(
                                    "● DARE TO KNOW // OPEN FOR ROLES",
                                    style={
                                        **MONO_LABEL,
                                        "color": COLORS["accent"],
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
                                    lines=["SAPERE", "AUDE"],
                                    accent_word="AUDE",
                                    accent_color="#D94E28",
                                ),
                                margin_top="24px",
                            ),
                            rx.box(
                                class_name="gsap-line",
                                height="1px",
                                background_color=COLORS["ink"],
                                width="100%",
                                margin_y="34px",
                            ),
                            rx.flex(
                                line_blur_wave_text(
                                    lines=[
                                        "Menggabungkan ketajaman analisis statistik, rekayasa backend Python,",
                                        "serta koreografi antarmuka web modern untuk mengubah data kompleks",
                                        "menjadi keputusan yang terukur.",
                                    ],
                                    trigger_mode="mount",
                                    delay=0.35,
                                    font_size="1.08rem",
                                    line_height=1.65,
                                    color=COLORS["muted"],
                                    max_width="580px",
                                ),
                                rx.flex(
                                    magnetic_element(
                                        rolling_link(
                                            "Eksplorasi Projek",
                                            href="/projects",
                                            hover_color=COLORS["accent"],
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
                                            "Curriculum Vitae",
                                            href="/cv",
                                            hover_color=COLORS["accent"],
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
                            padding_y="72px",
                            style=CONTAINER_STYLE,
                        ),
                        style=HALFTONE_GRID_BG,
                    ),
                ),
                # 2. Full-Screen 100vh Pinned & Snap Case Inspector + True Stacking Deck
                split_screen_deck(
                    items=PortfolioState.deck_items,
                    marquee_text="SELECTED AUDITS * TELEMETRY SYSTEMS * PYTHON & DATA ENGINEERING *",
                    accent_color="#D94E28",
                ),
                # 3. Full-Screen 100vh Scroll-Pinned & Snap 3D Funnel Stage
                coverflow_stage(
                    items=PortfolioState.deck_items,
                    accent_color="#D94E28",
                ),
                # 4. Full-Screen 100vh Scroll-Pinned Execution Sequence
                pinned_pipeline_sequence(
                    accent_color="#D94E28",
                ),
                # 5. Kinetic Broken-Line Statement with Magnetic Hover (Signal. over. noise.)
                editorial_section(
                    rx.box(
                        kinetic_statement(
                            lines=["Signal.", "over.", "noise."],
                            accent_index=1,
                            accent_color="#D94E28",
                        ),
                        padding_y="76px",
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
                            margin_bottom="56px",
                        ),
                        rx.flex(
                            rx.box(
                                rx.text("05 / NEXT STEP", style=MONO_LABEL),
                                rx.heading(
                                    "Siap membangun sistem ",
                                    rx.text.span(
                                        "berikutnya?",
                                        style=SERIF_ACCENT,
                                        font_size="3.2rem",
                                    ),
                                    size="8",
                                    letter_spacing="-0.03em",
                                    margin_top="10px",
                                ),
                            ),
                            magnetic_element(
                                rolling_link(
                                    "Mulai Kolaborasi",
                                    href="/contact",
                                    hover_color=COLORS["ink"],
                                    cursor_label="SAY HELLO",
                                    style={
                                        "background_color": COLORS["accent"],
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
                        padding_bottom="88px",
                        style=CONTAINER_STYLE,
                    ),
                    enable_scroll=True,
                ),
                page_key="home",
            ),
        ),
    )


home_page = index
