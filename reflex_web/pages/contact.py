# import reflex as rx
# from reflex_web.state import PortfolioState
# from reflex_web.styles import COLORS, CONTAINER_STYLE, MONO_LABEL, SERIF_ACCENT
# from reflex_web.components.navbar import navbar
# from reflex_web.components.motion import (
#     smooth_scroll,
#     page_transition,
#     interactive_button,
#     magnetic_element,
#     wave_text_reveal,
#     rolling_link,
# )


# def ledger_field(num: str, label: str, control: rx.Component) -> rx.Component:
#     return rx.box(
#         rx.flex(
#             rx.text(
#                 num,
#                 style={
#                     **MONO_LABEL,
#                     "color": COLORS["accent"],
#                     "font_weight": "700",
#                 },
#             ),
#             rx.text(label, style=MONO_LABEL),
#             gap="10px",
#             align="center",
#             margin_bottom="8px",
#         ),
#         control,
#         width="100%",
#         padding_bottom="14px",
#         border_bottom=f"1px solid {COLORS['ink']}",
#     )


# def contact_page() -> rx.Component:
#     return smooth_scroll(
#         rx.box(
#             navbar("/contact"),
#             page_transition(
#                 rx.box(
#                     rx.grid(
#                         # Left Column: Editorial Statement + Direct Email Line
#                         rx.box(
#                             rx.flex(
#                                 rx.box(
#                                     width="8px",
#                                     height="8px",
#                                     border_radius="9999px",
#                                     background_color="#16A34A",
#                                 ),
#                                 rx.text(
#                                     "AVAILABLE FOR OPPORTUNITIES",
#                                     style=MONO_LABEL,
#                                 ),
#                                 align="center",
#                                 gap="8px",
#                             ),
#                             rx.box(
#                                 wave_text_reveal(
#                                     lines=["Drop me a line."],
#                                     accent_word="line.",
#                                     accent_color="#D94E28",
#                                     delay=0.14,
#                                     interactive=True,
#                                 ),
#                                 margin_top="14px",
#                             ),
#                             rx.text(
#                                 "Isi ringkasan kebutuhan proyek atau posisi yang ditawarkan, atau salin alamat email langsung untuk korespondensi cepat.",
#                                 color=COLORS["muted"],
#                                 line_height="1.65",
#                                 margin_top="16px",
#                                 max_width="420px",
#                             ),
#                             rx.box(
#                                 rx.text("DIRECT CORRESPONDENCE", style=MONO_LABEL),
#                                 rx.flex(
#                                     rx.text(
#                                         PortfolioState.email_address,
#                                         style={
#                                             **SERIF_ACCENT,
#                                             "font_size": "1.65rem",
#                                             "color": COLORS["ink"],
#                                         },
#                                     ),
#                                     magnetic_element(
#                                         interactive_button(
#                                             rx.cond(
#                                                 PortfolioState.email_copied,
#                                                 "COPIED",
#                                                 "COPY",
#                                             ),
#                                             on_click=PortfolioState.copy_email,
#                                             style={
#                                                 **MONO_LABEL,
#                                                 "padding": "7px 14px",
#                                                 "border": f"1px solid {COLORS['ink']}",
#                                                 "border_radius": "0px",
#                                                 "background_color": rx.cond(
#                                                     PortfolioState.email_copied,
#                                                     COLORS["ink"],
#                                                     "transparent",
#                                                 ),
#                                                 "color": rx.cond(
#                                                     PortfolioState.email_copied,
#                                                     COLORS["bg"],
#                                                     COLORS["ink"],
#                                                 ),
#                                                 "cursor": "pointer",
#                                             },
#                                         )
#                                     ),
#                                     justify="between",
#                                     align="center",
#                                     margin_top="8px",
#                                 ),
#                                 padding_y="18px",
#                                 border_top=f"1px solid {COLORS['ink']}",
#                                 border_bottom=f"1px solid {COLORS['ink']}",
#                                 margin_top="36px",
#                                 custom_attrs={"data-cursor": "COPY"},
#                             ),
#                             rx.flex(
#                                 rolling_link(
#                                     "GITHUB // MADZAMM",
#                                     href="https://github.com/MadzAmm",
#                                     is_external=True,
#                                     hover_color=COLORS["accent"],
#                                     style={
#                                         **MONO_LABEL,
#                                         "color": COLORS["ink"],
#                                         "font_weight": "600",
#                                     },
#                                 ),
#                                 rolling_link(
#                                     "CURRICULUM VITAE",
#                                     href="/cv",
#                                     hover_color=COLORS["accent"],
#                                     style={
#                                         **MONO_LABEL,
#                                         "color": COLORS["accent"],
#                                         "font_weight": "600",
#                                     },
#                                 ),
#                                 gap="24px",
#                                 margin_top="24px",
#                             ),
#                         ),
#                         # Right Column: Open-Canvas Editorial Form with High-Contrast Visible Inputs
#                         rx.box(
#                             rx.flex(
#                                 rx.text(
#                                     "THE BRIEF // THREE LINES",
#                                     style=MONO_LABEL,
#                                 ),
#                                 rx.text(
#                                     "0",
#                                     PortfolioState.filled_fields_count,
#                                     "/03 FILLED",
#                                     style={
#                                         **MONO_LABEL,
#                                         "color": COLORS["accent"],
#                                         "font_weight": "700",
#                                     },
#                                 ),
#                                 justify="between",
#                                 align="center",
#                                 padding_bottom="14px",
#                                 border_bottom=f"1px solid {COLORS['ink']}",
#                                 margin_bottom="28px",
#                             ),
#                             rx.vstack(
#                                 rx.input(
#                                     value=PortfolioState.honeypot,
#                                     on_change=PortfolioState.set_honeypot,
#                                     display="none",
#                                     tab_index=-1,
#                                 ),
#                                 ledger_field(
#                                     "01",
#                                     "NAMA LENGKAP",
#                                     rx.el.input(
#                                         type="text",
#                                         placeholder="Tuliskan nama Anda...",
#                                         value=PortfolioState.sender_name,
#                                         on_change=PortfolioState.set_sender_name,
#                                         style={
#                                             "width": "100%",
#                                             "border": "none",
#                                             "outline": "none",
#                                             "box_shadow": "none",
#                                             "background_color": "transparent",
#                                             "color": "var(--theme-ink, #121212)",
#                                             "caret_color": "var(--theme-accent, #D94E28)",
#                                             "font_family": "'Plus Jakarta Sans', sans-serif",
#                                             "font_size": "1.08rem",
#                                             "padding": "6px 0",
#                                         },
#                                     ),
#                                 ),
#                                 ledger_field(
#                                     "02",
#                                     "ALAMAT EMAIL",
#                                     rx.el.input(
#                                         type="email",
#                                         placeholder="nama@perusahaan.com",
#                                         value=PortfolioState.sender_email,
#                                         on_change=PortfolioState.set_sender_email,
#                                         style={
#                                             "width": "100%",
#                                             "border": "none",
#                                             "outline": "none",
#                                             "box_shadow": "none",
#                                             "background_color": "transparent",
#                                             "color": "var(--theme-ink, #121212)",
#                                             "caret_color": "var(--theme-accent, #D94E28)",
#                                             "font_family": "'Plus Jakarta Sans', sans-serif",
#                                             "font_size": "1.08rem",
#                                             "padding": "6px 0",
#                                         },
#                                     ),
#                                 ),
#                                 ledger_field(
#                                     "03",
#                                     "RINGKASAN PESAN",
#                                     rx.el.textarea(
#                                         placeholder="Jelaskan kebutuhan proyek, analisis data, atau peran yang Anda tawarkan...",
#                                         value=PortfolioState.message_body,
#                                         on_change=PortfolioState.set_message_body,
#                                         rows=5,
#                                         style={
#                                             "width": "100%",
#                                             "min_height": "130px",
#                                             "border": "none",
#                                             "outline": "none",
#                                             "box_shadow": "none",
#                                             "resize": "vertical",
#                                             "background_color": "transparent",
#                                             "color": "var(--theme-ink, #121212)",
#                                             "caret_color": "var(--theme-accent, #D94E28)",
#                                             "font_family": "'Plus Jakarta Sans', sans-serif",
#                                             "font_size": "1.08rem",
#                                             "line_height": "1.6",
#                                             "padding": "6px 0",
#                                         },
#                                     ),
#                                 ),
#                                 interactive_button(
#                                     rx.cond(
#                                         PortfolioState.form_status == "sending",
#                                         "MENGIRIM BRIEF...",
#                                         "KIRIM BRIEF",
#                                     ),
#                                     on_click=PortfolioState.submit_contact,
#                                     style={
#                                         "width": "100%",
#                                         "padding": "16px",
#                                         "margin_top": "8px",
#                                         "background_color": COLORS["ink"],
#                                         "color": COLORS["bg"],
#                                         "border": f"1px solid {COLORS['ink']}",
#                                         "border_radius": "0px",
#                                         "font_weight": "700",
#                                         "letter_spacing": "0.08em",
#                                         "cursor": "pointer",
#                                     },
#                                 ),
#                                 rx.cond(
#                                     PortfolioState.form_feedback != "",
#                                     rx.text(
#                                         PortfolioState.form_feedback,
#                                         style={
#                                             **MONO_LABEL,
#                                             "color": rx.cond(
#                                                 PortfolioState.form_status == "error",
#                                                 COLORS["accent"],
#                                                 "#16A34A",
#                                             ),
#                                         },
#                                     ),
#                                 ),
#                                 spacing="5",
#                                 width="100%",
#                             ),
#                         ),
#                         columns=rx.breakpoints(initial="1", md="1fr 1.2fr"),
#                         gap="56px",
#                         align="start",
#                     ),
#                     padding_y="72px",
#                     style=CONTAINER_STYLE,
#                 ),
#                 page_key="contact",
#             ),
#         ),
#     )
#
#
import reflex as rx
from reflex_web.state import PortfolioState
from reflex_web.styles import COLORS, CONTAINER_STYLE, MONO_LABEL, SERIF_ACCENT
from reflex_web.components.navbar import navbar
from reflex_web.components.motion import (
    smooth_scroll,
    page_transition,
    interactive_button,
    magnetic_element,
    wave_text_reveal,
    rolling_link,
)


def ledger_field(num: str, label: str, control: rx.Component) -> rx.Component:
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
            rx.text(label, style=MONO_LABEL),
            gap="10px",
            align="center",
            margin_bottom="8px",
        ),
        control,
        width="100%",
        padding_bottom="14px",
        border_bottom=f"1px solid {COLORS['ink']}",
    )


def contact_page() -> rx.Component:
    cfg = PortfolioState.site_config
    return smooth_scroll(
        rx.box(
            navbar("/contact"),
            page_transition(
                rx.box(
                    rx.grid(
                        # Left Column: Editorial Statement + Direct Email Line
                        rx.box(
                            rx.flex(
                                rx.box(
                                    width="8px",
                                    height="8px",
                                    border_radius="9999px",
                                    background_color="#16A34A",
                                ),
                                rx.text(
                                    cfg.availability_badge,
                                    style=MONO_LABEL,
                                ),
                                align="center",
                                gap="8px",
                            ),
                            rx.box(
                                wave_text_reveal(
                                    lines=["Drop me a line."],
                                    accent_word="line.",
                                    accent_color="#D94E28",
                                    delay=0.14,
                                    interactive=True,
                                ),
                                margin_top="14px",
                            ),
                            rx.text(
                                "Isi ringkasan kebutuhan proyek atau posisi yang ditawarkan, atau salin alamat email langsung untuk korespondensi cepat.",
                                color=COLORS["muted"],
                                line_height="1.65",
                                margin_top="16px",
                                max_width="420px",
                            ),
                            rx.box(
                                rx.text("DIRECT CORRESPONDENCE", style=MONO_LABEL),
                                rx.flex(
                                    rx.text(
                                        cfg.email_address,
                                        style={
                                            **SERIF_ACCENT,
                                            "font_size": "1.65rem",
                                            "color": COLORS["ink"],
                                        },
                                    ),
                                    magnetic_element(
                                        interactive_button(
                                            rx.cond(
                                                PortfolioState.email_copied,
                                                "COPIED",
                                                "COPY",
                                            ),
                                            on_click=PortfolioState.copy_email,
                                            style={
                                                **MONO_LABEL,
                                                "padding": "7px 14px",
                                                "border": f"1px solid {COLORS['ink']}",
                                                "border_radius": "0px",
                                                "background_color": rx.cond(
                                                    PortfolioState.email_copied,
                                                    COLORS["ink"],
                                                    "transparent",
                                                ),
                                                "color": rx.cond(
                                                    PortfolioState.email_copied,
                                                    COLORS["bg"],
                                                    COLORS["ink"],
                                                ),
                                                "cursor": "pointer",
                                            },
                                        )
                                    ),
                                    justify="between",
                                    align="center",
                                    margin_top="8px",
                                ),
                                padding_y="18px",
                                border_top=f"1px solid {COLORS['ink']}",
                                border_bottom=f"1px solid {COLORS['ink']}",
                                margin_top="36px",
                                custom_attrs={"data-cursor": "COPY"},
                            ),
                            rx.flex(
                                rolling_link(
                                    f"GITHUB // {cfg.github_handle}",
                                    href=cfg.github_url,
                                    is_external=True,
                                    hover_color=COLORS["accent"],
                                    style={
                                        **MONO_LABEL,
                                        "color": COLORS["ink"],
                                        "font_weight": "600",
                                    },
                                ),
                                rolling_link(
                                    "CURRICULUM VITAE",
                                    href="/cv",
                                    hover_color=COLORS["accent"],
                                    style={
                                        **MONO_LABEL,
                                        "color": COLORS["accent"],
                                        "font_weight": "600",
                                    },
                                ),
                                gap="24px",
                                margin_top="24px",
                            ),
                        ),
                        # Right Column: Open-Canvas Editorial Form
                        rx.box(
                            rx.flex(
                                rx.text(
                                    "THE BRIEF // THREE LINES",
                                    style=MONO_LABEL,
                                ),
                                rx.text(
                                    "0",
                                    PortfolioState.filled_fields_count,
                                    "/03 FILLED",
                                    style={
                                        **MONO_LABEL,
                                        "color": COLORS["accent"],
                                        "font_weight": "700",
                                    },
                                ),
                                justify="between",
                                align="center",
                                padding_bottom="14px",
                                border_bottom=f"1px solid {COLORS['ink']}",
                                margin_bottom="28px",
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
                                        style={
                                            "width": "100%",
                                            "border": "none",
                                            "outline": "none",
                                            "box_shadow": "none",
                                            "background_color": "transparent",
                                            "color": "var(--theme-ink, #121212)",
                                            "caret_color": "var(--theme-accent, #D94E28)",
                                            "font_family": "'Plus Jakarta Sans', sans-serif",
                                            "font_size": "1.08rem",
                                            "padding": "6px 0",
                                        },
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
                                        style={
                                            "width": "100%",
                                            "border": "none",
                                            "outline": "none",
                                            "box_shadow": "none",
                                            "background_color": "transparent",
                                            "color": "var(--theme-ink, #121212)",
                                            "caret_color": "var(--theme-accent, #D94E28)",
                                            "font_family": "'Plus Jakarta Sans', sans-serif",
                                            "font_size": "1.08rem",
                                            "padding": "6px 0",
                                        },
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
                                        style={
                                            "width": "100%",
                                            "min_height": "130px",
                                            "border": "none",
                                            "outline": "none",
                                            "box_shadow": "none",
                                            "resize": "vertical",
                                            "background_color": "transparent",
                                            "color": "var(--theme-ink, #121212)",
                                            "caret_color": "var(--theme-accent, #D94E28)",
                                            "font_family": "'Plus Jakarta Sans', sans-serif",
                                            "font_size": "1.08rem",
                                            "line_height": "1.6",
                                            "padding": "6px 0",
                                        },
                                    ),
                                ),
                                interactive_button(
                                    rx.cond(
                                        PortfolioState.form_status == "sending",
                                        "MENGIRIM BRIEF...",
                                        "KIRIM BRIEF",
                                    ),
                                    on_click=PortfolioState.submit_contact,
                                    style={
                                        "width": "100%",
                                        "padding": "16px",
                                        "margin_top": "8px",
                                        "background_color": COLORS["ink"],
                                        "color": COLORS["bg"],
                                        "border": f"1px solid {COLORS['ink']}",
                                        "border_radius": "0px",
                                        "font_weight": "700",
                                        "letter_spacing": "0.08em",
                                        "cursor": "pointer",
                                    },
                                ),
                                rx.cond(
                                    PortfolioState.form_feedback != "",
                                    rx.text(
                                        PortfolioState.form_feedback,
                                        style={
                                            **MONO_LABEL,
                                            "color": rx.cond(
                                                PortfolioState.form_status == "error",
                                                COLORS["accent"],
                                                "#16A34A",
                                            ),
                                        },
                                    ),
                                ),
                                spacing="5",
                                width="100%",
                            ),
                        ),
                        columns=rx.breakpoints(initial="1", md="1fr 1.2fr"),
                        gap="56px",
                        align="start",
                    ),
                    padding_y="72px",
                    style=CONTAINER_STYLE,
                ),
                page_key="contact",
            ),
        ),
    )
