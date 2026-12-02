# import reflex as rx
# from reflex_web.state import PortfolioState
# from reflex_web.styles import COLORS, CONTAINER_STYLE, MONO_LABEL, SERIF_ACCENT
# from reflex_web.components.navbar import navbar
# from reflex_web.components.motion import (
#     smooth_scroll,
#     page_transition,
#     editorial_section,
#     wave_text_reveal,
#     interactive_button,
#     rolling_link,
#     magnetic_element,
# )


# def cv_section_header(num: str, title: str) -> rx.Component:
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
#             rx.text(
#                 title,
#                 style={
#                     **MONO_LABEL,
#                     "color": COLORS["ink"],
#                     "font_weight": "700",
#                 },
#             ),
#             gap="12px",
#             align="center",
#         ),
#         rx.box(
#             class_name="gsap-line",
#             height="1px",
#             background_color=COLORS["ink"],
#             width="100%",
#             margin_top="10px",
#         ),
#         margin_bottom="24px",
#     )


# def cv_entry_row(
#     period: str,
#     role: str,
#     organization: str,
#     bullets: list[str],
# ) -> rx.Component:
#     return rx.grid(
#         rx.text(period, style=MONO_LABEL),
#         rx.box(
#             rx.heading(
#                 role,
#                 size="5",
#                 weight="bold",
#                 letter_spacing="-0.02em",
#             ),
#             rx.text(
#                 organization,
#                 style={
#                     **SERIF_ACCENT,
#                     "font_size": "1.35rem",
#                     "color": COLORS["accent"],
#                     "margin_top": "2px",
#                 },
#             ),
#             rx.vstack(
#                 *[
#                     rx.text(
#                         f"— {b}",
#                         color=COLORS["muted"],
#                         font_size="0.95rem",
#                         line_height="1.6",
#                     )
#                     for b in bullets
#                 ],
#                 align="start",
#                 spacing="2",
#                 margin_top="10px",
#             ),
#         ),
#         columns=rx.breakpoints(initial="1", md="1fr 2.6fr"),
#         gap="16px",
#         padding_y="22px",
#         border_bottom=f"1px solid {COLORS['border']}",
#         class_name="gsap-reveal",
#     )


# def cv_page() -> rx.Component:
#     return smooth_scroll(
#         rx.box(
#             navbar("/cv"),
#             page_transition(
#                 editorial_section(
#                     rx.box(
#                         # Top Utility Strip
#                         rx.flex(
#                             rx.text(
#                                 "CURRICULUM VITAE // EDITION 2026",
#                                 style=MONO_LABEL,
#                             ),
#                             rx.flex(
#                                 magnetic_element(
#                                     interactive_button(
#                                         "PRINT / SAVE PDF",
#                                         on_click=rx.call_script("window.print()"),
#                                         style={
#                                             **MONO_LABEL,
#                                             "padding": "9px 16px",
#                                             "background_color": COLORS["ink"],
#                                             "color": COLORS["bg"],
#                                             "border": f"1px solid {COLORS['ink']}",
#                                             "border_radius": "0px",
#                                             "cursor": "pointer",
#                                             "font_weight": "600",
#                                         },
#                                     )
#                                 ),
#                                 rolling_link(
#                                     "CONTACT",
#                                     href="/contact",
#                                     hover_color=COLORS["accent"],
#                                     style={
#                                         **MONO_LABEL,
#                                         "padding": "9px 16px",
#                                         "border": f"1px solid {COLORS['ink']}",
#                                         "color": COLORS["ink"],
#                                     },
#                                 ),
#                                 gap="10px",
#                                 wrap="wrap",
#                             ),
#                             justify="between",
#                             align="center",
#                             wrap="wrap",
#                             gap="16px",
#                         ),
#                         # Identity Header
#                         rx.box(
#                             wave_text_reveal(
#                                 lines=["Muhammad"],
#                                 accent_word="",
#                                 accent_color=COLORS["accent"],
#                                 delay=0.12,
#                                 interactive=True,
#                             ),
#                             rx.text(
#                                 "Data Analyst · Statistical Modeler · Full-Stack Python Engineer",
#                                 style={
#                                     **SERIF_ACCENT,
#                                     "font_size": "clamp(1.4rem, 2.6vw, 2rem)",
#                                     "color": COLORS["muted"],
#                                     "margin_top": "6px",
#                                 },
#                             ),
#                             margin_top="20px",
#                         ),
#                         # Contact & Location Metadata Bar
#                         rx.grid(
#                             rx.box(
#                                 rx.text("LOCATION", style=MONO_LABEL),
#                                 rx.text(
#                                     "Jakarta Metropolitan Area, Indonesia",
#                                     font_weight="500",
#                                     margin_top="4px",
#                                 ),
#                             ),
#                             rx.box(
#                                 rx.text("EMAIL", style=MONO_LABEL),
#                                 rx.text(
#                                     PortfolioState.email_address,
#                                     font_weight="500",
#                                     margin_top="4px",
#                                 ),
#                             ),
#                             rx.box(
#                                 rx.text("REPOSITORY", style=MONO_LABEL),
#                                 rolling_link(
#                                     "github.com/MadzAmm",
#                                     href="https://github.com/MadzAmm",
#                                     is_external=True,
#                                     hover_color=COLORS["accent"],
#                                     style={
#                                         "font_weight": "500",
#                                         "color": COLORS["ink"],
#                                         "margin_top": "4px",
#                                     },
#                                 ),
#                             ),
#                             columns=rx.breakpoints(initial="1", md="3"),
#                             gap="20px",
#                             padding_y="20px",
#                             margin_top="28px",
#                             border_top=f"1px solid {COLORS['ink']}",
#                             border_bottom=f"1px solid {COLORS['ink']}",
#                         ),
#                         # Section 01: Executive Summary
#                         rx.box(
#                             cv_section_header("01", "EXECUTIVE PROFILE"),
#                             rx.text(
#                                 "Lulusan terbaik Sarjana Filsafat (IPK 3.86) dengan spesialisasi analitik data kuantitatif, pengujian hipotesis statistik, dan pengembangan aplikasi web full-stack berbasis Python. Terbukti mampu mengaudit dataset operasional berskala puluhan ribu baris serta mengemas model machine learning menjadi produk web interaktif yang siap produksi.",
#                                 font_size="1.08rem",
#                                 line_height="1.7",
#                                 color=COLORS["ink"],
#                                 class_name="gsap-reveal",
#                             ),
#                             margin_top="44px",
#                         ),
#                         # Section 02: Selected Engineering & Analytical Projects
#                         rx.box(
#                             cv_section_header("02", "SELECTED PROJECTS & RESEARCH"),
#                             cv_entry_row(
#                                 "2026",
#                                 "National Distribution & Waste Telemetry Audit (MBG 2026)",
#                                 "Python · Pandas · SciPy · Statsmodels · Plotly",
#                                 [
#                                     "Mengaudit 13.000+ baris data telemetri distribusi lintas 38 provinsi untuk mengidentifikasi pendorong sisa makanan dan penalti biaya efektif.",
#                                     "Merancang indeks risiko pembusukan serta analisis korelasi non-parametrik (Spearman) untuk mengisolasi klaster anomali.",
#                                 ],
#                             ),
#                             cv_entry_row(
#                                 "2026",
#                                 "Predictive Compensation & Academic Score Simulators",
#                                 "Python · Scikit-learn · Streamlit · NumPy",
#                                 [
#                                     "Membangun dan men-deploy dua aplikasi simulasi prediktif interaktif (Employee Salary Predictor & Exam Score Predictor) dengan latensi inferensi di bawah 30ms.",
#                                 ],
#                             ),
#                             cv_entry_row(
#                                 "2026",
#                                 "Automated Job Market Scraper & Full-Stack Web Portal",
#                                 "Python · Selenium · PostgreSQL · Supabase · Vercel",
#                                 [
#                                     "Mengekstrak dan melakukan deduplikasi 300+ lowongan kerja LinkedIn menjadi skema kualifikasi terstruktur.",
#                                     "Mengembangkan aplikasi web terintegrasi database PostgreSQL di Supabase dengan alur CI/CD otomatis via GitHub Actions dan Vercel.",
#                                 ],
#                             ),
#                             cv_entry_row(
#                                 "2026",
#                                 "End-to-End Statistical Hypothesis & EDA Framework",
#                                 "Python · Pingouin · SciPy · Matplotlib OO",
#                                 [
#                                     "Menyusun alur standar eksplorasi data univariat/bivariat, uji normalitas, homoskedastisitas, dan evaluasi ukuran efek (effect size) serta interval kepercayaan 95%.",
#                                 ],
#                             ),
#                             margin_top="44px",
#                         ),
#                         # Section 03: Education & Credentials
#                         rx.box(
#                             cv_section_header("03", "EDUCATION & CERTIFICATIONS"),
#                             cv_entry_row(
#                                 "GRADUATED",
#                                 "Sarjana Filsafat (S.Fil.) — IPK 3.86 / 4.00",
#                                 "Fakultas Ushuluddin, UIN Syarif Hidayatullah Jakarta",
#                                 [
#                                     "Lulusan Terbaik Program Studi pada Wisuda ke-132 dengan fondasi kuat pada logika formal, epistemologi, dan analisis argumentasi terstruktur.",
#                                 ],
#                             ),
#                             cv_entry_row(
#                                 "2026",
#                                 "Verified Data Science, Analytics & Web Engineering Credentials",
#                                 "9 Verified Certificates · CS50 Web Programming (Python & JavaScript)",
#                                 [
#                                     "Menyelesaikan 9 pelatihan bersertifikat di bidang Data Analysis, Data Science, dan Machine Learning serta pengembangan web full-stack.",
#                                 ],
#                             ),
#                             margin_top="44px",
#                         ),
#                         # Section 04: Technical Stack Matrix
#                         rx.box(
#                             cv_section_header("04", "TECHNICAL MATRIX"),
#                             rx.grid(
#                                 rx.box(
#                                     rx.text(
#                                         "DATA & STATISTICS",
#                                         style=MONO_LABEL,
#                                     ),
#                                     rx.text(
#                                         "Python, Pandas, NumPy, SciPy, Pingouin, Statsmodels, Scikit-learn, Matplotlib (OO), Plotly, Looker Studio",
#                                         margin_top="8px",
#                                         line_height="1.6",
#                                     ),
#                                     padding="20px",
#                                     border=f"1px solid {COLORS['border']}",
#                                     background_color=COLORS["surface"],
#                                 ),
#                                 rx.box(
#                                     rx.text(
#                                         "WEB, DATABASE & OPS",
#                                         style=MONO_LABEL,
#                                     ),
#                                     rx.text(
#                                         "Reflex, FastAPI, React/Next.js, PostgreSQL, Supabase, Selenium, Git/GitHub Actions, Vercel, Linux Ubuntu & Bash/CLI",
#                                         margin_top="8px",
#                                         line_height="1.6",
#                                     ),
#                                     padding="20px",
#                                     border=f"1px solid {COLORS['border']}",
#                                     background_color=COLORS["surface"],
#                                 ),
#                                 columns=rx.breakpoints(initial="1", md="2"),
#                                 gap="20px",
#                             ),
#                             margin_top="44px",
#                         ),
#                         padding_y="64px",
#                         style=CONTAINER_STYLE,
#                     ),
#                 ),
#                 page_key="cv",
#             ),
#         ),
#     )
#
#
import reflex as rx
from reflex_web.state import PortfolioState, CvEntryItem
from reflex_web.styles import COLORS, CONTAINER_STYLE, MONO_LABEL, SERIF_ACCENT
from reflex_web.components.navbar import navbar
from reflex_web.components.motion import (
    smooth_scroll,
    page_transition,
    editorial_section,
    wave_text_reveal,
    interactive_button,
    rolling_link,
    magnetic_element,
)


def cv_section_header(num: str, title: str) -> rx.Component:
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
            rx.text(
                title,
                style={
                    **MONO_LABEL,
                    "color": COLORS["ink"],
                    "font_weight": "700",
                },
            ),
            gap="12px",
            align="center",
        ),
        rx.box(
            class_name="gsap-line",
            height="1px",
            background_color=COLORS["ink"],
            width="100%",
            margin_top="10px",
        ),
        margin_bottom="24px",
    )


def cv_entry_row(entry: CvEntryItem) -> rx.Component:
    return rx.grid(
        rx.text(entry.period, style=MONO_LABEL),
        rx.box(
            rx.heading(
                entry.role,
                size="5",
                weight="bold",
                letter_spacing="-0.02em",
            ),
            rx.text(
                entry.organization,
                style={
                    **SERIF_ACCENT,
                    "font_size": "1.35rem",
                    "color": COLORS["accent"],
                    "margin_top": "2px",
                },
            ),
            rx.vstack(
                rx.foreach(
                    entry.bullets,
                    lambda b: rx.text(
                        f"— {b}",
                        color=COLORS["muted"],
                        font_size="0.95rem",
                        line_height="1.6",
                    ),
                ),
                align="start",
                spacing="2",
                margin_top="10px",
            ),
        ),
        columns=rx.breakpoints(initial="1", md="1fr 2.6fr"),
        gap="16px",
        padding_y="22px",
        border_bottom=f"1px solid {COLORS['border']}",
        class_name="gsap-reveal",
    )


def cv_page() -> rx.Component:
    cfg = PortfolioState.site_config
    return smooth_scroll(
        rx.box(
            navbar("/cv"),
            page_transition(
                editorial_section(
                    rx.box(
                        # Top Utility Strip
                        rx.flex(
                            rx.text(
                                "CURRICULUM VITAE // EDITION 2026",
                                style=MONO_LABEL,
                            ),
                            rx.flex(
                                magnetic_element(
                                    interactive_button(
                                        "PRINT / SAVE PDF",
                                        on_click=rx.call_script("window.print()"),
                                        style={
                                            **MONO_LABEL,
                                            "padding": "9px 16px",
                                            "background_color": COLORS["ink"],
                                            "color": COLORS["bg"],
                                            "border": f"1px solid {COLORS['ink']}",
                                            "border_radius": "0px",
                                            "cursor": "pointer",
                                            "font_weight": "600",
                                        },
                                    )
                                ),
                                rolling_link(
                                    "CONTACT",
                                    href="/contact",
                                    hover_color=COLORS["accent"],
                                    style={
                                        **MONO_LABEL,
                                        "padding": "9px 16px",
                                        "border": f"1px solid {COLORS['ink']}",
                                        "color": COLORS["ink"],
                                    },
                                ),
                                gap="10px",
                                wrap="wrap",
                            ),
                            justify="between",
                            align="center",
                            wrap="wrap",
                            gap="16px",
                        ),
                        # Identity Header
                        rx.box(
                            wave_text_reveal(
                                lines=[cfg.cv_full_name],
                                accent_word="",
                                accent_color=COLORS["accent"],
                                delay=0.12,
                                interactive=True,
                            ),
                            rx.text(
                                cfg.cv_subtitle,
                                style={
                                    **SERIF_ACCENT,
                                    "font_size": "clamp(1.4rem, 2.6vw, 2rem)",
                                    "color": COLORS["muted"],
                                    "margin_top": "6px",
                                },
                            ),
                            margin_top="20px",
                        ),
                        # Contact & Location Metadata Bar
                        rx.grid(
                            rx.box(
                                rx.text("LOCATION", style=MONO_LABEL),
                                rx.text(
                                    "Jakarta Metropolitan Area, Indonesia",
                                    font_weight="500",
                                    margin_top="4px",
                                ),
                            ),
                            rx.box(
                                rx.text("EMAIL", style=MONO_LABEL),
                                rx.text(
                                    cfg.email_address,
                                    font_weight="500",
                                    margin_top="4px",
                                ),
                            ),
                            rx.box(
                                rx.text("REPOSITORY", style=MONO_LABEL),
                                rolling_link(
                                    cfg.github_handle,
                                    href=cfg.github_url,
                                    is_external=True,
                                    hover_color=COLORS["accent"],
                                    style={
                                        "font_weight": "500",
                                        "color": COLORS["ink"],
                                        "margin_top": "4px",
                                    },
                                ),
                            ),
                            columns=rx.breakpoints(initial="1", md="3"),
                            gap="20px",
                            padding_y="20px",
                            margin_top="28px",
                            border_top=f"1px solid {COLORS['ink']}",
                            border_bottom=f"1px solid {COLORS['ink']}",
                        ),
                        # Section 01: Executive Summary
                        rx.box(
                            cv_section_header("01", "EXECUTIVE PROFILE"),
                            rx.text(
                                cfg.cv_summary,
                                font_size="1.08rem",
                                line_height="1.7",
                                color=COLORS["ink"],
                                class_name="gsap-reveal",
                            ),
                            margin_top="44px",
                        ),
                        # Section 02: Selected Engineering & Analytical Projects
                        rx.box(
                            cv_section_header("02", "SELECTED PROJECTS & RESEARCH"),
                            rx.foreach(PortfolioState.cv_projects, cv_entry_row),
                            margin_top="44px",
                        ),
                        # Section 03: Education & Credentials
                        rx.box(
                            cv_section_header("03", "EDUCATION & CERTIFICATIONS"),
                            rx.foreach(PortfolioState.cv_education, cv_entry_row),
                            margin_top="44px",
                        ),
                        # Section 04: Technical Stack Matrix
                        rx.box(
                            cv_section_header("04", "TECHNICAL MATRIX"),
                            rx.grid(
                                rx.box(
                                    rx.text(
                                        "DATA & STATISTICS",
                                        style=MONO_LABEL,
                                    ),
                                    rx.text(
                                        cfg.cv_stack_data,
                                        margin_top="8px",
                                        line_height="1.6",
                                    ),
                                    padding="20px",
                                    border=f"1px solid {COLORS['border']}",
                                    background_color=COLORS["surface"],
                                ),
                                rx.box(
                                    rx.text(
                                        "WEB, DATABASE & OPS",
                                        style=MONO_LABEL,
                                    ),
                                    rx.text(
                                        cfg.cv_stack_web,
                                        margin_top="8px",
                                        line_height="1.6",
                                    ),
                                    padding="20px",
                                    border=f"1px solid {COLORS['border']}",
                                    background_color=COLORS["surface"],
                                ),
                                columns=rx.breakpoints(initial="1", md="2"),
                                gap="20px",
                            ),
                            margin_top="44px",
                        ),
                        padding_y="64px",
                        style=CONTAINER_STYLE,
                    ),
                ),
                page_key="cv",
            ),
        ),
    )
