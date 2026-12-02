import reflex as rx
from reflex_web.state import PortfolioState, PedigreeItem
from reflex_web.styles import COLORS, CONTAINER_STYLE, MONO_LABEL, SERIF_ACCENT
from reflex_web.components.navbar import navbar
from reflex_web.components.motion import (
    smooth_scroll,
    page_transition,
    editorial_section,
    wave_text_reveal,
    line_blur_wave_text,
    rolling_link,
    magnetic_element,
)


def pedigree_row(ped: PedigreeItem) -> rx.Component:
    return rx.box(
        rx.grid(
            rx.text(ped.year, style={**MONO_LABEL, "color": COLORS["accent"]}),
            rx.heading(ped.title, size="5", letter_spacing="-0.02em", weight="bold"),
            rx.text(ped.detail, color=COLORS["muted"], font_size="0.95rem"),
            columns=rx.breakpoints(initial="1", md="0.9fr 2fr 2.4fr"),
            gap="16px",
            padding_y="22px",
            align="center",
        ),
        border_bottom=f"1px solid {COLORS['border']}",
        class_name="gsap-reveal",
    )


def awwwards_capability_box(
    num: str,
    tag: str,
    title: str,
    italic_sub: str,
    items: list[str],
) -> rx.Component:
    return rx.box(
        rx.flex(
            rx.text(
                num,
                style={
                    **MONO_LABEL,
                    "color": COLORS["accent"],
                    "font_weight": "700",
                },
            ),
            rx.text(tag, style=MONO_LABEL),
            justify="between",
            align="center",
            padding_bottom="14px",
            border_bottom=f"1px solid {COLORS['ink']}",
        ),
        rx.box(
            rx.heading(
                title,
                size="6",
                weight="bold",
                letter_spacing="-0.03em",
                margin_top="18px",
            ),
            rx.text(
                italic_sub,
                style={
                    **SERIF_ACCENT,
                    "font_size": "1.65rem",
                    "color": COLORS["muted"],
                    "line_height": "1.1",
                },
            ),
        ),
        rx.vstack(
            *[
                rx.flex(
                    rx.text(
                        f"0{idx + 1}",
                        style={
                            **MONO_LABEL,
                            "font_size": "0.65rem",
                            "color": COLORS["accent"],
                        },
                    ),
                    rx.text(
                        item,
                        color=COLORS["ink"],
                        font_size="0.92rem",
                        line_height="1.45",
                    ),
                    align="baseline",
                    gap="10px",
                    width="100%",
                    padding_y="9px",
                    border_bottom=f"1px solid {COLORS['border']}",
                )
                for idx, item in enumerate(items)
            ],
            align="start",
            spacing="0",
            margin_top="20px",
            width="100%",
        ),
        padding="30px",
        border=f"1px solid {COLORS['ink']}",
        background_color=COLORS["surface"],
        transition="background-color 0.25s ease",
        _hover={"background_color": COLORS["bg"]},
        class_name="gsap-reveal",
    )


def about_page() -> rx.Component:
    cfg = PortfolioState.site_config
    return smooth_scroll(
        rx.box(
            navbar("/about"),
            page_transition(
                editorial_section(
                    rx.box(
                        rx.flex(
                            rx.text(
                                "PROFILE & METHODOLOGY",
                                style=MONO_LABEL,
                                class_name="gsap-reveal",
                            ),
                            magnetic_element(
                                rolling_link(
                                    "OPEN CURRICULUM VITAE",
                                    href="/cv",
                                    hover_color=COLORS["accent"],
                                    cursor_label="VIEW CV",
                                    style={
                                        **MONO_LABEL,
                                        "padding": "9px 18px",
                                        "background_color": COLORS["ink"],
                                        "color": COLORS["bg"],
                                        "border": f"1px solid {COLORS['ink']}",
                                        "font_weight": "600",
                                    },
                                )
                            ),
                            justify="between",
                            align="center",
                            wrap="wrap",
                            gap="14px",
                        ),
                        rx.box(
                            wave_text_reveal(
                                lines=[
                                    cfg.about_headline_1,
                                    cfg.about_headline_2,
                                ],
                                accent_word="rekayasa",
                                accent_color=COLORS["accent"],
                                delay=0.14,
                                interactive=True,
                            ),
                            margin_top="18px",
                        ),
                        rx.box(
                            class_name="gsap-line",
                            height="1px",
                            background_color=COLORS["ink"],
                            margin_y="44px",
                        ),
                        rx.vstack(
                            line_blur_wave_text(
                                text=cfg.about_p1,
                                max_chars=90,
                                trigger_mode="scroll",
                                font_size="1.2rem",
                                line_height=1.52,
                                letter_spacing="-0.02em",
                                color=COLORS["ink"],
                                max_width="860px",
                            ),
                            line_blur_wave_text(
                                text=cfg.about_p2,
                                max_chars=90,
                                trigger_mode="scroll",
                                font_size="1.2rem",
                                line_height=1.52,
                                letter_spacing="-0.02em",
                                color=COLORS["ink"],
                                max_width="860px",
                            ),
                            spacing="6",
                            max_width="860px",
                        ),
                        rx.box(
                            class_name="gsap-line",
                            height="1px",
                            background_color=COLORS["border"],
                            margin_y="52px",
                        ),
                        rx.text(
                            "ACADEMIC & ENGINEERING INDEX",
                            style=MONO_LABEL,
                            margin_bottom="12px",
                        ),
                        rx.box(
                            rx.foreach(PortfolioState.pedigree_items, pedigree_row),
                            border_top=f"1px solid {COLORS['ink']}",
                        ),
                        rx.text(
                            "TECHNICAL CAPABILITIES",
                            style=MONO_LABEL,
                            margin_top="56px",
                            margin_bottom="20px",
                        ),
                        rx.grid(
                            awwwards_capability_box(
                                "01",
                                "DATA & ANALYTICS",
                                "Statistical Modeling",
                                "Inference & Telemetry",
                                [
                                    "Python (Pandas, SciPy, Pingouin, Statsmodels)",
                                    "Scikit-learn & Feature Engineering",
                                    "EDA & Non-Parametric Hypothesis Testing",
                                    "Looker Studio & Matplotlib OO",
                                ],
                            ),
                            awwwards_capability_box(
                                "02",
                                "BACKEND & AUTOMATION",
                                "Systems & APIs",
                                "Architecture & Pipelines",
                                [
                                    "Reflex & FastAPI Full-Stack",
                                    "PostgreSQL & Supabase Cloud",
                                    "Selenium Automated Extraction",
                                    "Ubuntu Shell & CLI Automation",
                                ],
                            ),
                            awwwards_capability_box(
                                "03",
                                "FRONTEND & MOTION",
                                "Interactive Interfaces",
                                "Editorial Choreography",
                                [
                                    "React / Next.js Component Bridge",
                                    "Framer Motion, GSAP & Lenis",
                                    "Editorial Grid & Design Systems",
                                    "GitHub Actions & Vercel CI/CD",
                                ],
                            ),
                            columns=rx.breakpoints(initial="1", md="3"),
                            gap="24px",
                        ),
                        rx.flex(
                            rolling_link(
                                "Lihat Studi Kasus",
                                href="/projects",
                                hover_color=COLORS["accent"],
                                style={
                                    **MONO_LABEL,
                                    "color": COLORS["ink"],
                                    "font_weight": "700",
                                },
                            ),
                            rolling_link(
                                "Buka Curriculum Vitae",
                                href="/cv",
                                hover_color=COLORS["accent"],
                                style={
                                    **MONO_LABEL,
                                    "color": COLORS["accent"],
                                    "font_weight": "700",
                                },
                            ),
                            justify="between",
                            margin_top="52px",
                            padding_top="24px",
                            border_top=f"1px solid {COLORS['border']}",
                        ),
                        padding_y="64px",
                        style=CONTAINER_STYLE,
                    ),
                ),
                page_key="about",
            ),
        ),
    )
