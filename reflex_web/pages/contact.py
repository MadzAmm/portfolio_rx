import reflex as rx
from reflex_web.state import PortfolioState
from reflex_web.styles import COLORS, CONTAINER_STYLE, MONO_LABEL, SERIF_ACCENT
from reflex_web.components.navbar import navbar
from reflex_web.components.motion import (
    smooth_scroll,
    page_transition,
    interactive_button,
    rolling_link,
    chamfer_magnetic_button,
    jumbo_pixel_hero,
    page_circuit_overlay,
)

cfg = PortfolioState.site_config


def ledger_field(num: str, label: str, control: rx.Component) -> rx.Component:
    return rx.box(
        rx.flex(
            rx.text(
                num,
                style={
                    **MONO_LABEL,
                    "color": cfg.accent_color,
                    "font_weight": "700",
                },
            ),
            rx.text(label, style=MONO_LABEL),
            gap="10px",
            align="center",
            margin_bottom="8px",
        ),
        rx.box(
            rx.box(
                control,
                class_name="proj-cf-in",
            ),
            class_name="proj-cf contact-field-box",
        ),
        width="100%",
    )


def contact_page() -> rx.Component:
    cfg = PortfolioState.site_config
    return smooth_scroll(
        rx.box(
            navbar("/contact"),
            page_transition(
                rx.box(
                    # Continuous unbroken PCB circuit with glowing accent nodes
                    page_circuit_overlay(accent_color=cfg.accent_color),
                    # Content layer omits z-index so fixed pixel hero canvas (z=15) stays visible
                    rx.box(
                        # Top Header: Pixel Hero aligned with Home & /projects
                        rx.box(
                            rx.flex(
                                rx.text(
                                    "CORRESPONDENCE · INQUIRIES",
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
                                cfg.contact_headline,
                                as_="h1",
                                class_name="sr-only",
                            ),
                            rx.box(
                                jumbo_pixel_hero(
                                    lines=[cfg.contact_headline],
                                    accent_word=cfg.contact_accent_word,
                                    accent_color=cfg.accent_color,
                                    sub=5,
                                    max_height_px=220,
                                    auto_wrap=True,
                                ),
                                margin_top="14px",
                            ),
                            padding_bottom="clamp(16px, 2.5vh, 24px)",
                            border_bottom=f"1px solid {COLORS['border']}",
                            custom_attrs={"data-hero-circuit-host": "true"},
                        ),
                        rx.grid(
                            # Left Column: CMS Headline + Accent Word, Direct Email Card & Socials
                            rx.box(
                                rx.box(
                                    rx.box(
                                        rx.flex(
                                            rx.box(class_name="contact-dot"),
                                            rx.text(
                                                cfg.availability_badge,
                                                style=MONO_LABEL,
                                            ),
                                            align="center",
                                            gap="8px",
                                        ),
                                        class_name="proj-cf-in",
                                        padding="6px 12px",
                                    ),
                                    class_name="proj-cf contact-badge",
                                ),
                                rx.cond(
                                    cfg.contact_intro != "",
                                    rx.text(
                                        cfg.contact_intro,
                                        color=COLORS["muted"],
                                        line_height="1.65",
                                        margin_top="20px",
                                        max_width="440px",
                                    ),
                                ),
                                # Chamfered Direct Correspondence Box
                                rx.box(
                                    rx.box(
                                        rx.text(
                                            "DIRECT CORRESPONDENCE",
                                            style=MONO_LABEL,
                                        ),
                                        rx.flex(
                                            rx.text(
                                                cfg.email_address,
                                                style={
                                                    **SERIF_ACCENT,
                                                    "font_size": "clamp(1.12rem, 2.5vw, 1.55rem)",
                                                    "color": cfg.accent_color,
                                                    "overflow_wrap": "anywhere",
                                                    "word_break": "break-word",
                                                    "min_width": "0",
                                                },
                                            ),
                                            rx.box(
                                                rx.box(
                                                    interactive_button(
                                                        rx.cond(
                                                            PortfolioState.email_copied,
                                                            "COPIED",
                                                            "COPY",
                                                        ),
                                                        on_click=PortfolioState.copy_email,
                                                        class_name="proj-chip-btn",
                                                        style={
                                                            "padding": "7px 14px",
                                                            "min_height": "34px",
                                                            "font_weight": rx.cond(
                                                                PortfolioState.email_copied,
                                                                "700",
                                                                "500",
                                                            ),
                                                        },
                                                    ),
                                                    class_name="proj-cf-in",
                                                ),
                                                class_name=rx.cond(
                                                    PortfolioState.email_copied,
                                                    "proj-cf proj-chip is-selected",
                                                    "proj-cf proj-chip",
                                                ),
                                            ),
                                            justify="between",
                                            align="center",
                                            wrap="wrap",
                                            gap="12px",
                                            margin_top="10px",
                                        ),
                                        class_name="proj-cf-in",
                                        padding="clamp(16px, 2.6vw, 22px)",
                                    ),
                                    class_name="proj-cf contact-card",
                                    margin_top="32px",
                                    custom_attrs={"data-cursor": "COPY"},
                                ),
                                rx.cond(
                                    PortfolioState.social_links.length() > 0,
                                    rx.flex(
                                        rx.foreach(
                                            PortfolioState.social_links,
                                            lambda s: rx.box(
                                                rx.box(
                                                    rolling_link(
                                                        s["label"],
                                                        href=s["url"],
                                                        is_external=True,
                                                        hover_color=cfg.accent_color,
                                                        class_name="contact-social-link",
                                                        style={
                                                            **MONO_LABEL,
                                                            "color": COLORS["ink"],
                                                            "font_weight": "600",
                                                        },
                                                    ),
                                                    class_name="proj-cf-in",
                                                ),
                                                class_name="proj-cf contact-social-chip",
                                            ),
                                        ),
                                        gap="10px",
                                        wrap="wrap",
                                        margin_top="22px",
                                    ),
                                ),
                                min_width="0",
                            ),
                            # Right Column: Chamfered Brief Form Panel
                            rx.box(
                                rx.box(
                                    rx.flex(
                                        rx.text(
                                            "THE BRIEF | THREE LINES",
                                            style=MONO_LABEL,
                                        ),
                                        rx.box(
                                            rx.box(
                                                rx.text(
                                                    "0",
                                                    PortfolioState.filled_fields_count,
                                                    "/03 FILLED",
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
                                        justify="between",
                                        align="center",
                                        wrap="wrap",
                                        gap="10px",
                                        padding_bottom="16px",
                                        border_bottom=f"1px solid {COLORS['border']}",
                                        margin_bottom="24px",
                                    ),
                                    rx.vstack(
                                        rx.input(
                                            value=PortfolioState.honeypot,
                                            on_change=PortfolioState.set_honeypot,
                                            display="none",
                                            tab_index=-1,
                                        ),
                                        ledger_field(
                                            "01",
                                            "NAMA LENGKAP",
                                            rx.el.input(
                                                type="text",
                                                placeholder="Tuliskan nama Anda...",
                                                value=PortfolioState.sender_name,
                                                on_change=PortfolioState.set_sender_name,
                                                class_name="contact-input",
                                            ),
                                        ),
                                        ledger_field(
                                            "02",
                                            "ALAMAT EMAIL",
                                            rx.el.input(
                                                type="email",
                                                placeholder="nama@perusahaan.com",
                                                value=PortfolioState.sender_email,
                                                on_change=PortfolioState.set_sender_email,
                                                class_name="contact-input",
                                            ),
                                        ),
                                        ledger_field(
                                            "03",
                                            "RINGKASAN PESAN",
                                            rx.el.textarea(
                                                placeholder="Jelaskan kebutuhan proyek, analisis data, atau peran yang Anda tawarkan...",
                                                value=PortfolioState.message_body,
                                                on_change=PortfolioState.set_message_body,
                                                rows=5,
                                                class_name="contact-textarea",
                                            ),
                                        ),
                                        chamfer_magnetic_button(
                                            label=rx.cond(
                                                PortfolioState.form_status == "sending",
                                                "MENGIRIM BRIEF...",
                                                "KIRIM BRIEF",
                                            ),
                                            on_click=PortfolioState.submit_contact,
                                            variant="solid",
                                            corners="tl-br",
                                            chamfer=14,
                                            strength=0.06,
                                            full_width=True,
                                            show_arrow=False,
                                            accent_color=cfg.accent_color,
                                            style={"margin_top": "6px"},
                                        ),
                                        rx.cond(
                                            PortfolioState.form_feedback != "",
                                            rx.box(
                                                rx.box(
                                                    rx.text(
                                                        PortfolioState.form_feedback,
                                                        style={
                                                            **MONO_LABEL,
                                                            "color": rx.cond(
                                                                PortfolioState.form_status
                                                                == "error",
                                                                cfg.accent_color,
                                                                "#16A34A",
                                                            ),
                                                            "line_height": "1.55",
                                                        },
                                                    ),
                                                    class_name="proj-cf-in",
                                                    padding="12px 15px",
                                                ),
                                                class_name=rx.cond(
                                                    PortfolioState.form_status == "error",
                                                    "proj-cf contact-feedback is-error",
                                                    "proj-cf contact-feedback is-success",
                                                ),
                                            ),
                                        ),
                                        spacing="5",
                                        width="100%",
                                    ),
                                    class_name="proj-cf-in",
                                    padding="clamp(20px, 3vw, 34px)",
                                ),
                                class_name="proj-cf contact-form-card",
                                min_width="0",
                            ),
                            columns=rx.breakpoints(
                                initial="1",
                                md="minmax(0, 1fr) minmax(0, 1.2fr)",
                            ),
                            gap="clamp(32px, 5vw, 56px)",
                            align="start",
                            margin_top="clamp(28px, 4.5vh, 48px)",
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
                page_key="contact",
            ),
        ),
    )
