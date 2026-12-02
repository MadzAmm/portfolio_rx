import reflex as rx
from reflex_web.state import (
    PortfolioState,
    ProjectItem,
    NavMenuItem,
    PedigreeItem,
    CvEntryItem,
    ContactMessageItem,
)
from reflex_web.styles import COLORS, CONTAINER_STYLE, MONO_LABEL
from reflex_web.components.motion import interactive_button, rolling_link


def _input_style() -> dict:
    return {
        "width": "100%",
        "padding": "10px 12px",
        "border": f"1px solid {COLORS['ink']}",
        "border_radius": "0px",
        "background_color": COLORS["bg"],
        "color": COLORS["ink"],
        "font_size": "0.9rem",
        "outline": "none",
    }


def _textarea_style(min_h: str = "84px") -> dict:
    return {
        **_input_style(),
        "min_height": min_h,
        "line_height": "1.55",
    }


def _field_block(label: str, control: rx.Component) -> rx.Component:
    return rx.box(
        rx.text(label, style={**MONO_LABEL, "margin_bottom": "6px"}),
        control,
        width="100%",
    )


def _admin_tab_button(label: str, tab_key: str) -> rx.Component:
    active = PortfolioState.admin_active_tab == tab_key
    return interactive_button(
        label,
        on_click=PortfolioState.set_admin_tab(tab_key),
        style={
            **MONO_LABEL,
            "padding": "10px 14px",
            "cursor": "pointer",
            "background_color": rx.cond(active, COLORS["ink"], "transparent"),
            "color": rx.cond(active, COLORS["bg"], COLORS["ink"]),
            "border": f"1px solid {COLORS['ink']}",
            "border_radius": "0px",
        },
    )


def _admin_login_gate() -> rx.Component:
    return rx.box(
        rx.box(
            rx.text(
                "RESTRICTED CONSOLE | CMS GATEWAY",
                style={
                    **MONO_LABEL,
                    "color": COLORS["accent"],
                    "font_weight": "700",
                },
            ),
            rx.heading(
                "Editorial Admin Access",
                size="7",
                letter_spacing="-0.03em",
                margin_top="10px",
            ),
            rx.text(
                "Masukkan passcode administrator untuk mengelola arsip projek, struktur menu navigasi, "
                "konten halaman, CV, dan kotak masuk pengunjung.",
                color=COLORS["muted"],
                font_size="0.92rem",
                line_height="1.6",
                margin_top="10px",
            ),
            rx.box(
                _field_block(
                    "ADMIN PASSCODE",
                    rx.input(
                        type="password",
                        placeholder="Masukkan passcode...",
                        value=PortfolioState.admin_passcode_input,
                        on_change=PortfolioState.set_admin_passcode_input,
                        style=_input_style(),
                    ),
                ),
                margin_top="22px",
            ),
            rx.cond(
                PortfolioState.admin_auth_error != "",
                rx.text(
                    PortfolioState.admin_auth_error,
                    color=COLORS["accent"],
                    font_size="0.85rem",
                    font_weight="600",
                    margin_top="10px",
                ),
            ),
            rx.flex(
                interactive_button(
                    "AUTHENTICATE →",
                    on_click=PortfolioState.admin_login,
                    style={
                        **MONO_LABEL,
                        "padding": "12px 20px",
                        "background_color": COLORS["accent"],
                        "color": "#F4F3EF",
                        "border": f"1px solid {COLORS['ink']}",
                        "border_radius": "0px",
                        "cursor": "pointer",
                        "font_weight": "700",
                    },
                ),
                rolling_link(
                    "← PUBLIC SITE",
                    href="/",
                    is_external=False,
                    hover_color=COLORS["accent"],
                    style={**MONO_LABEL, "color": COLORS["ink"]},
                ),
                justify="between",
                align="center",
                margin_top="24px",
            ),
            max_width="460px",
            width="100%",
            padding="36px",
            background_color=COLORS["bg"],
            border=f"1px solid {COLORS['ink']}",
        ),
        min_height="100vh",
        display="flex",
        align_items="center",
        justify_content="center",
        padding="24px",
        background_color=COLORS["surface"],
    )


# --- TAB 01: PROJECTS CRUD ---
def _project_editor_panel() -> rx.Component:
    return rx.cond(
        PortfolioState.editing_project_id != "",
        rx.box(
            rx.flex(
                rx.text(
                    rx.cond(
                        PortfolioState.editing_project_id == "__NEW__",
                        "CREATE NEW PROJECT DOSSIER",
                        f"EDITING | {PortfolioState.editing_project_id}",
                    ),
                    style={
                        **MONO_LABEL,
                        "color": COLORS["accent"],
                        "font_weight": "700",
                    },
                ),
                interactive_button(
                    "BATAL",
                    on_click=PortfolioState.cancel_edit_project,
                    style={
                        **MONO_LABEL,
                        "padding": "6px 12px",
                        "border": f"1px solid {COLORS['ink']}",
                        "background_color": "transparent",
                        "color": COLORS["ink"],
                        "cursor": "pointer",
                        "border_radius": "0px",
                    },
                ),
                justify="between",
                align="center",
                padding_bottom="14px",
                border_bottom=f"1px solid {COLORS['border']}",
            ),
            rx.grid(
                _field_block(
                    "INDEX (01, 02...)",
                    rx.input(
                        value=PortfolioState.proj_form_index,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "index", v
                        ),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "UNIQUE SLUG / ID",
                    rx.input(
                        value=PortfolioState.proj_form_id,
                        on_change=lambda v: PortfolioState.set_proj_form_field("id", v),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "CATEGORY",
                    rx.select(
                        ["Data & Systems", "Web App"],
                        value=PortfolioState.proj_form_category,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "category", v
                        ),
                    ),
                ),
                _field_block(
                    "YEAR",
                    rx.input(
                        value=PortfolioState.proj_form_year,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "year", v
                        ),
                        style=_input_style(),
                    ),
                ),
                columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                gap="14px",
                margin_top="18px",
            ),
            rx.grid(
                _field_block(
                    "PROJECT TITLE",
                    rx.input(
                        value=PortfolioState.proj_form_title,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "title", v
                        ),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "METRIC BADGE",
                    rx.input(
                        value=PortfolioState.proj_form_metric,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "metric", v
                        ),
                        style=_input_style(),
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="14px",
                margin_top="14px",
            ),
            rx.grid(
                _field_block(
                    "INTERACTIVE | DEMO URL (OPSIONAL)",
                    rx.input(
                        placeholder="/projects/mbg-telemetry atau https://...",
                        value=PortfolioState.proj_form_demo_url,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "demo_url", v
                        ),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "GITHUB REPOSITORY URL",
                    rx.input(
                        value=PortfolioState.proj_form_repo_url,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "repo_url", v
                        ),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "MASONRY COL SPAN (1-3)",
                    rx.select(
                        ["1", "2", "3"],
                        value=PortfolioState.proj_form_col_span,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "col_span", v
                        ),
                    ),
                ),
                _field_block(
                    "MASONRY ROW SPAN (1-3)",
                    rx.select(
                        ["1", "2", "3"],
                        value=PortfolioState.proj_form_row_span,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "row_span", v
                        ),
                    ),
                ),
                columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                gap="14px",
                margin_top="14px",
            ),
            rx.box(
                _field_block(
                    "TECH STACK (PISAHKAN DENGAN KOMA)",
                    rx.input(
                        value=PortfolioState.proj_form_stack_csv,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "stack_csv", v
                        ),
                        style=_input_style(),
                    ),
                ),
                margin_top="14px",
            ),
            rx.grid(
                _field_block(
                    "RINGKASAN EKSEKUTIF",
                    rx.text_area(
                        value=PortfolioState.proj_form_summary,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "summary", v
                        ),
                        style=_textarea_style("78px"),
                    ),
                ),
                _field_block(
                    "01 | MASALAH (CASE STUDY)",
                    rx.text_area(
                        value=PortfolioState.proj_form_problem,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "problem", v
                        ),
                        style=_textarea_style("78px"),
                    ),
                ),
                _field_block(
                    "02 | ARSITEKTUR (CASE STUDY)",
                    rx.text_area(
                        value=PortfolioState.proj_form_architecture,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "architecture", v
                        ),
                        style=_textarea_style("78px"),
                    ),
                ),
                _field_block(
                    "03 | HASIL TERUKUR",
                    rx.text_area(
                        value=PortfolioState.proj_form_impact,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "impact", v
                        ),
                        style=_textarea_style("78px"),
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="14px",
                margin_top="14px",
            ),
            rx.flex(
                interactive_button(
                    "SIMPAN PERUBAHAN PROJEK",
                    on_click=PortfolioState.save_project_form,
                    style={
                        **MONO_LABEL,
                        "padding": "12px 22px",
                        "background_color": COLORS["accent"],
                        "color": "#F4F3EF",
                        "border": f"1px solid {COLORS['ink']}",
                        "border_radius": "0px",
                        "cursor": "pointer",
                        "font_weight": "700",
                    },
                ),
                margin_top="20px",
            ),
            padding="24px",
            background_color=COLORS["surface"],
            border=f"1px solid {COLORS['ink']}",
            margin_bottom="24px",
        ),
    )


def _project_admin_row(proj: ProjectItem, idx: int) -> rx.Component:
    return rx.flex(
        rx.box(
            rx.flex(
                rx.text(
                    f"{proj.index} | {proj.category} · {proj.year}",
                    style={**MONO_LABEL, "color": COLORS["accent"]},
                ),
                rx.cond(
                    proj.demo_url != "",
                    rx.text(f"DEMO: {proj.demo_url}", style=MONO_LABEL),
                ),
                gap="14px",
                wrap="wrap",
            ),
            rx.heading(proj.title, size="4", margin_top="4px"),
            rx.text(
                proj.summary,
                font_size="0.86rem",
                color=COLORS["muted"],
                margin_top="4px",
            ),
        ),
        rx.flex(
            interactive_button(
                "↑",
                on_click=PortfolioState.move_project(idx, -1),
                style={
                    **MONO_LABEL,
                    "padding": "6px 10px",
                    "border": f"1px solid {COLORS['ink']}",
                    "background_color": COLORS["bg"],
                    "color": COLORS["ink"],
                    "cursor": "pointer",
                    "border_radius": "0px",
                },
            ),
            interactive_button(
                "↓",
                on_click=PortfolioState.move_project(idx, 1),
                style={
                    **MONO_LABEL,
                    "padding": "6px 10px",
                    "border": f"1px solid {COLORS['ink']}",
                    "background_color": COLORS["bg"],
                    "color": COLORS["ink"],
                    "cursor": "pointer",
                    "border_radius": "0px",
                },
            ),
            interactive_button(
                "EDIT",
                on_click=PortfolioState.select_edit_project(proj.id),
                style={
                    **MONO_LABEL,
                    "padding": "6px 12px",
                    "border": f"1px solid {COLORS['ink']}",
                    "background_color": COLORS["ink"],
                    "color": COLORS["bg"],
                    "cursor": "pointer",
                    "border_radius": "0px",
                },
            ),
            interactive_button(
                "HAPUS",
                on_click=PortfolioState.delete_project(proj.id),
                style={
                    **MONO_LABEL,
                    "padding": "6px 12px",
                    "border": f"1px solid {COLORS['accent']}",
                    "background_color": "transparent",
                    "color": COLORS["accent"],
                    "cursor": "pointer",
                    "border_radius": "0px",
                },
            ),
            gap="8px",
            wrap="wrap",
            flex_shrink="0",
        ),
        justify="between",
        align="center",
        wrap="wrap",
        gap="16px",
        padding="18px",
        background_color=COLORS["bg"],
        border=f"1px solid {COLORS['ink']}",
    )


def _tab_projects() -> rx.Component:
    return rx.box(
        rx.flex(
            rx.box(
                rx.text("PORTFOLIO REPOSITORY MANAGER", style=MONO_LABEL),
                rx.heading("Projects & Case Studies", size="6", margin_top="4px"),
            ),
            interactive_button(
                "+ TAMBAH PROJEK BARU",
                on_click=PortfolioState.start_new_project,
                style={
                    **MONO_LABEL,
                    "padding": "10px 18px",
                    "background_color": COLORS["ink"],
                    "color": COLORS["bg"],
                    "border": f"1px solid {COLORS['ink']}",
                    "border_radius": "0px",
                    "cursor": "pointer",
                    "font_weight": "700",
                },
            ),
            justify="between",
            align="center",
            wrap="wrap",
            gap="14px",
            margin_bottom="20px",
        ),
        _project_editor_panel(),
        rx.flex(
            rx.foreach(PortfolioState.projects, _project_admin_row),
            direction="column",
            gap="12px",
        ),
    )


# --- TAB 02: MENU & NAVIGATION ---
def _nav_item_row(item: NavMenuItem, idx: int) -> rx.Component:
    return rx.box(
        rx.flex(
            rx.flex(
                rx.text(
                    f"{item.num} | {item.href}",
                    style={
                        **MONO_LABEL,
                        "color": COLORS["accent"],
                        "font_weight": "700",
                    },
                ),
                rx.text(
                    rx.cond(item.visible, "STATUS: VISIBLE", "STATUS: HIDDEN"),
                    style=MONO_LABEL,
                ),
                gap="16px",
                align="center",
            ),
            rx.flex(
                interactive_button(
                    "↑",
                    on_click=PortfolioState.move_nav_item(idx, -1),
                    style={
                        **MONO_LABEL,
                        "padding": "5px 10px",
                        "border": f"1px solid {COLORS['ink']}",
                        "background_color": COLORS["bg"],
                        "color": COLORS["ink"],
                        "cursor": "pointer",
                        "border_radius": "0px",
                    },
                ),
                interactive_button(
                    "↓",
                    on_click=PortfolioState.move_nav_item(idx, 1),
                    style={
                        **MONO_LABEL,
                        "padding": "5px 10px",
                        "border": f"1px solid {COLORS['ink']}",
                        "background_color": COLORS["bg"],
                        "color": COLORS["ink"],
                        "cursor": "pointer",
                        "border_radius": "0px",
                    },
                ),
                interactive_button(
                    rx.cond(item.visible, "SEMBUNYIKAN", "TAMPILKAN"),
                    on_click=PortfolioState.toggle_nav_visible(idx),
                    style={
                        **MONO_LABEL,
                        "padding": "5px 12px",
                        "border": f"1px solid {COLORS['ink']}",
                        "background_color": rx.cond(
                            item.visible, COLORS["ink"], COLORS["accent"]
                        ),
                        "color": "#F4F3EF",
                        "cursor": "pointer",
                        "border_radius": "0px",
                    },
                ),
                gap="8px",
            ),
            justify="between",
            align="center",
            wrap="wrap",
            gap="12px",
        ),
        rx.grid(
            _field_block(
                "MENU LABEL",
                rx.input(
                    value=item.label,
                    on_change=lambda v: PortfolioState.update_nav_field(
                        idx, "label", v
                    ),
                    style=_input_style(),
                ),
            ),
            _field_block(
                "SUB-LABEL",
                rx.input(
                    value=item.sub,
                    on_change=lambda v: PortfolioState.update_nav_field(idx, "sub", v),
                    style=_input_style(),
                ),
            ),
            _field_block(
                "ROUTE HREF",
                rx.input(
                    value=item.href,
                    on_change=lambda v: PortfolioState.update_nav_field(idx, "href", v),
                    style=_input_style(),
                ),
            ),
            columns=rx.breakpoints(initial="1", md="3"),
            gap="12px",
            margin_top="14px",
        ),
        padding="18px",
        background_color=COLORS["bg"],
        border=f"1px solid {COLORS['ink']}",
    )


def _tab_navigation() -> rx.Component:
    return rx.box(
        rx.text("HUD NAVBAR & DRAWER ORCHESTRATION", style=MONO_LABEL),
        rx.heading("Struktur Menu & Identitas Header", size="6", margin_top="4px"),
        rx.grid(
            _field_block(
                "BRAND MONOGRAM",
                rx.input(
                    value=PortfolioState.site_config.brand_name,
                    on_change=lambda v: PortfolioState.update_site_field(
                        "brand_name", v
                    ),
                    style=_input_style(),
                ),
            ),
            _field_block(
                "LOCATION TELEMETRY CODE",
                rx.input(
                    value=PortfolioState.site_config.location_code,
                    on_change=lambda v: PortfolioState.update_site_field(
                        "location_code", v
                    ),
                    style=_input_style(),
                ),
            ),
            _field_block(
                "NAV CTA LABEL",
                rx.input(
                    value=PortfolioState.site_config.nav_cta_label,
                    on_change=lambda v: PortfolioState.update_site_field(
                        "nav_cta_label", v
                    ),
                    style=_input_style(),
                ),
            ),
            _field_block(
                "NAV CTA HREF",
                rx.input(
                    value=PortfolioState.site_config.nav_cta_href,
                    on_change=lambda v: PortfolioState.update_site_field(
                        "nav_cta_href", v
                    ),
                    style=_input_style(),
                ),
            ),
            columns=rx.breakpoints(initial="1", sm="2", lg="4"),
            gap="14px",
            margin_top="18px",
        ),
        rx.flex(
            interactive_button(
                "SIMPAN KONFIGURASI HEADER",
                on_click=PortfolioState.save_site_config,
                style={
                    **MONO_LABEL,
                    "padding": "10px 18px",
                    "background_color": COLORS["accent"],
                    "color": "#F4F3EF",
                    "border": f"1px solid {COLORS['ink']}",
                    "border_radius": "0px",
                    "cursor": "pointer",
                    "font_weight": "700",
                },
            ),
            margin_top="16px",
            margin_bottom="24px",
        ),
        rx.flex(
            rx.foreach(PortfolioState.nav_items, _nav_item_row),
            direction="column",
            gap="12px",
        ),
    )


# --- TAB 03: PAGE COPY & CONTACT ---
def _tab_pages_copy() -> rx.Component:
    cfg = PortfolioState.site_config
    return rx.box(
        rx.flex(
            rx.box(
                rx.text("EDITORIAL COPY & GLOBAL METADATA", style=MONO_LABEL),
                rx.heading("Konten Home, About & Kontak", size="6", margin_top="4px"),
            ),
            interactive_button(
                "SIMPAN SEMUA TEKS HALAMAN",
                on_click=PortfolioState.save_site_config,
                style={
                    **MONO_LABEL,
                    "padding": "11px 20px",
                    "background_color": COLORS["accent"],
                    "color": "#F4F3EF",
                    "border": f"1px solid {COLORS['ink']}",
                    "border_radius": "0px",
                    "cursor": "pointer",
                    "font_weight": "700",
                },
            ),
            justify="between",
            align="center",
            wrap="wrap",
            gap="14px",
            margin_bottom="20px",
        ),
        rx.box(
            rx.text(
                "01 | HOME HERO & TICKER",
                style={**MONO_LABEL, "color": COLORS["accent"]},
            ),
            rx.grid(
                _field_block(
                    "HERO KICKER",
                    rx.input(
                        value=cfg.hero_kicker,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "hero_kicker", v
                        ),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "HERO STATUS BADGE",
                    rx.input(
                        value=cfg.hero_status,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "hero_status", v
                        ),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "HERO DISPLAY LINE 1",
                    rx.input(
                        value=cfg.hero_line_1,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "hero_line_1", v
                        ),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "HERO DISPLAY LINE 2",
                    rx.input(
                        value=cfg.hero_line_2,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "hero_line_2", v
                        ),
                        style=_input_style(),
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="14px",
                margin_top="14px",
            ),
            rx.box(
                _field_block(
                    "MARQUEE TICKER TEXT",
                    rx.input(
                        value=cfg.marquee_text,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "marquee_text", v
                        ),
                        style=_input_style(),
                    ),
                ),
                margin_top="14px",
            ),
            padding="22px",
            background_color=COLORS["bg"],
            border=f"1px solid {COLORS['ink']}",
        ),
        rx.box(
            rx.text(
                "02 | ABOUT NARRATIVE", style={**MONO_LABEL, "color": COLORS["accent"]}
            ),
            rx.grid(
                _field_block(
                    "ABOUT HEADLINE LINE 1",
                    rx.input(
                        value=cfg.about_headline_1,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "about_headline_1", v
                        ),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "ABOUT HEADLINE LINE 2",
                    rx.input(
                        value=cfg.about_headline_2,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "about_headline_2", v
                        ),
                        style=_input_style(),
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="14px",
                margin_top="14px",
            ),
            rx.grid(
                _field_block(
                    "PARAGRAF UTAMA 1",
                    rx.text_area(
                        value=cfg.about_p1,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "about_p1", v
                        ),
                        style=_textarea_style("90px"),
                    ),
                ),
                _field_block(
                    "PARAGRAF UTAMA 2",
                    rx.text_area(
                        value=cfg.about_p2,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "about_p2", v
                        ),
                        style=_textarea_style("90px"),
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="14px",
                margin_top="14px",
            ),
            padding="22px",
            background_color=COLORS["bg"],
            border=f"1px solid {COLORS['ink']}",
            margin_top="18px",
        ),
        rx.box(
            rx.text(
                "03 | CONTACT & SOCIAL ENDPOINTS",
                style={**MONO_LABEL, "color": COLORS["accent"]},
            ),
            rx.grid(
                _field_block(
                    "EMAIL ADDRESS",
                    rx.input(
                        value=cfg.email_address,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "email_address", v
                        ),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "AVAILABILITY BADGE",
                    rx.input(
                        value=cfg.availability_badge,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "availability_badge", v
                        ),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "GITHUB HANDLE LABEL",
                    rx.input(
                        value=cfg.github_handle,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "github_handle", v
                        ),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "GITHUB PROFILE URL",
                    rx.input(
                        value=cfg.github_url,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "github_url", v
                        ),
                        style=_input_style(),
                    ),
                ),
                columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                gap="14px",
                margin_top="14px",
            ),
            padding="22px",
            background_color=COLORS["bg"],
            border=f"1px solid {COLORS['ink']}",
            margin_top="18px",
        ),
    )


# --- TAB 04: ABOUT PEDIGREE & CV ---
def _tab_cv_about() -> rx.Component:
    cfg = PortfolioState.site_config
    return rx.box(
        rx.text("CURRICULUM VITAE & PEDIGREE MANAGER", style=MONO_LABEL),
        rx.heading("Entri CV & Rekam Jejak Akademik", size="6", margin_top="4px"),
        # CV Header & Stacks
        rx.box(
            rx.grid(
                _field_block(
                    "CV FULL NAME",
                    rx.input(
                        value=cfg.cv_full_name,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "cv_full_name", v
                        ),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "CV SUBTITLE",
                    rx.input(
                        value=cfg.cv_subtitle,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "cv_subtitle", v
                        ),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "DATA & ANALYTICS STACK",
                    rx.input(
                        value=cfg.cv_stack_data,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "cv_stack_data", v
                        ),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "WEB & INFRASTRUCTURE STACK",
                    rx.input(
                        value=cfg.cv_stack_web,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "cv_stack_web", v
                        ),
                        style=_input_style(),
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="14px",
            ),
            rx.box(
                _field_block(
                    "EXECUTIVE SUMMARY (CV)",
                    rx.text_area(
                        value=cfg.cv_summary,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "cv_summary", v
                        ),
                        style=_textarea_style("80px"),
                    ),
                ),
                margin_top="14px",
            ),
            interactive_button(
                "SIMPAN HEADER & STACK CV",
                on_click=PortfolioState.save_site_config,
                style={
                    **MONO_LABEL,
                    "margin_top": "14px",
                    "padding": "10px 18px",
                    "background_color": COLORS["accent"],
                    "color": "#F4F3EF",
                    "border": f"1px solid {COLORS['ink']}",
                    "border_radius": "0px",
                    "cursor": "pointer",
                    "font_weight": "700",
                },
            ),
            padding="22px",
            background_color=COLORS["bg"],
            border=f"1px solid {COLORS['ink']}",
            margin_top="18px",
        ),
        # Quick-Add New CV Entry
        rx.box(
            rx.text(
                "TAMBAH ENTRI CV BARU", style={**MONO_LABEL, "color": COLORS["accent"]}
            ),
            rx.grid(
                _field_block(
                    "TIPE ENTRI",
                    rx.select(
                        ["project", "education"],
                        value=PortfolioState.cv_entry_type,
                        on_change=lambda v: PortfolioState.set_cv_entry_field(
                            "entry_type", v
                        ),
                    ),
                ),
                _field_block(
                    "PERIODE / TAHUN",
                    rx.input(
                        value=PortfolioState.cv_period,
                        on_change=lambda v: PortfolioState.set_cv_entry_field(
                            "period", v
                        ),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "PERAN / GELAR / JUDUL PROJEK",
                    rx.input(
                        value=PortfolioState.cv_role,
                        on_change=lambda v: PortfolioState.set_cv_entry_field(
                            "role", v
                        ),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "INSTITUSI / TECH STACK",
                    rx.input(
                        value=PortfolioState.cv_org,
                        on_change=lambda v: PortfolioState.set_cv_entry_field("org", v),
                        style=_input_style(),
                    ),
                ),
                columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                gap="12px",
                margin_top="12px",
            ),
            rx.box(
                _field_block(
                    "POIN PENCAPAIAN (1 BARIS PER POIN)",
                    rx.text_area(
                        value=PortfolioState.cv_bullets_raw,
                        on_change=lambda v: PortfolioState.set_cv_entry_field(
                            "bullets_raw", v
                        ),
                        style=_textarea_style("72px"),
                    ),
                ),
                margin_top="12px",
            ),
            interactive_button(
                "+ TAMBAHKAN KE CV",
                on_click=PortfolioState.add_cv_entry,
                style={
                    **MONO_LABEL,
                    "margin_top": "12px",
                    "padding": "10px 18px",
                    "background_color": COLORS["ink"],
                    "color": COLORS["bg"],
                    "border": f"1px solid {COLORS['ink']}",
                    "border_radius": "0px",
                    "cursor": "pointer",
                },
            ),
            padding="22px",
            background_color=COLORS["surface"],
            border=f"1px solid {COLORS['ink']}",
            margin_top="18px",
        ),
        # Existing CV Entries List
        rx.grid(
            rx.box(
                rx.text("DAFTAR PROJEK DI CV", style=MONO_LABEL),
                rx.flex(
                    rx.foreach(
                        PortfolioState.cv_projects,
                        lambda item: rx.flex(
                            rx.box(
                                rx.text(item.period, style=MONO_LABEL),
                                rx.text(
                                    item.role, font_weight="600", font_size="0.9rem"
                                ),
                            ),
                            interactive_button(
                                "HAPUS",
                                on_click=PortfolioState.delete_cv_project(item.id),
                                style={
                                    **MONO_LABEL,
                                    "padding": "4px 10px",
                                    "border": f"1px solid {COLORS['accent']}",
                                    "color": COLORS["accent"],
                                    "background_color": "transparent",
                                    "cursor": "pointer",
                                    "border_radius": "0px",
                                },
                            ),
                            justify="between",
                            align="center",
                            padding="12px",
                            border=f"1px solid {COLORS['border']}",
                            background_color=COLORS["bg"],
                        ),
                    ),
                    direction="column",
                    gap="10px",
                    margin_top="10px",
                ),
            ),
            rx.box(
                rx.text("DAFTAR PENDIDIKAN DI CV", style=MONO_LABEL),
                rx.flex(
                    rx.foreach(
                        PortfolioState.cv_education,
                        lambda item: rx.flex(
                            rx.box(
                                rx.text(item.period, style=MONO_LABEL),
                                rx.text(
                                    item.role, font_weight="600", font_size="0.9rem"
                                ),
                            ),
                            interactive_button(
                                "HAPUS",
                                on_click=PortfolioState.delete_cv_education(item.id),
                                style={
                                    **MONO_LABEL,
                                    "padding": "4px 10px",
                                    "border": f"1px solid {COLORS['accent']}",
                                    "color": COLORS["accent"],
                                    "background_color": "transparent",
                                    "cursor": "pointer",
                                    "border_radius": "0px",
                                },
                            ),
                            justify="between",
                            align="center",
                            padding="12px",
                            border=f"1px solid {COLORS['border']}",
                            background_color=COLORS["bg"],
                        ),
                    ),
                    direction="column",
                    gap="10px",
                    margin_top="10px",
                ),
            ),
            columns=rx.breakpoints(initial="1", md="2"),
            gap="18px",
            margin_top="18px",
        ),
        # Pedigree Items (About Page)
        rx.box(
            rx.text("REKAM JEJAK HALAMAN ABOUT (PEDIGREE)", style=MONO_LABEL),
            rx.grid(
                _field_block(
                    "LABEL TAHUN | KATEGORI",
                    rx.input(
                        placeholder="2026 | RESEARCH",
                        value=PortfolioState.ped_year,
                        on_change=lambda v: PortfolioState.set_ped_field("year", v),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "JUDUL MILESTONE",
                    rx.input(
                        value=PortfolioState.ped_title,
                        on_change=lambda v: PortfolioState.set_ped_field("title", v),
                        style=_input_style(),
                    ),
                ),
                _field_block(
                    "DESKRIPSI SINGKAT",
                    rx.input(
                        value=PortfolioState.ped_detail,
                        on_change=lambda v: PortfolioState.set_ped_field("detail", v),
                        style=_input_style(),
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="3"),
                gap="12px",
                margin_top="12px",
            ),
            interactive_button(
                "+ TAMBAH MILESTONE ABOUT",
                on_click=PortfolioState.add_pedigree_item,
                style={
                    **MONO_LABEL,
                    "margin_top": "12px",
                    "padding": "9px 16px",
                    "background_color": COLORS["ink"],
                    "color": COLORS["bg"],
                    "border": f"1px solid {COLORS['ink']}",
                    "border_radius": "0px",
                    "cursor": "pointer",
                },
            ),
            rx.flex(
                rx.foreach(
                    PortfolioState.pedigree_items,
                    lambda ped: rx.flex(
                        rx.box(
                            rx.text(ped.year, style=MONO_LABEL),
                            rx.text(ped.title, font_weight="600", font_size="0.9rem"),
                        ),
                        interactive_button(
                            "HAPUS",
                            on_click=PortfolioState.delete_pedigree_item(ped.id),
                            style={
                                **MONO_LABEL,
                                "padding": "4px 10px",
                                "border": f"1px solid {COLORS['accent']}",
                                "color": COLORS["accent"],
                                "background_color": "transparent",
                                "cursor": "pointer",
                                "border_radius": "0px",
                            },
                        ),
                        justify="between",
                        align="center",
                        padding="12px",
                        border=f"1px solid {COLORS['border']}",
                        background_color=COLORS["bg"],
                    ),
                ),
                direction="column",
                gap="8px",
                margin_top="14px",
            ),
            padding="22px",
            background_color=COLORS["bg"],
            border=f"1px solid {COLORS['ink']}",
            margin_top="22px",
        ),
    )


# --- TAB 05: INBOX MESSAGES ---
def _message_card(msg: ContactMessageItem) -> rx.Component:
    return rx.box(
        rx.flex(
            rx.flex(
                rx.text(
                    rx.cond(msg.read, "READ", "● NEW BRIEF"),
                    style={
                        **MONO_LABEL,
                        "color": rx.cond(msg.read, COLORS["muted"], COLORS["accent"]),
                        "font_weight": "700",
                    },
                ),
                rx.text(msg.timestamp, style=MONO_LABEL),
                gap="14px",
            ),
            rx.flex(
                interactive_button(
                    rx.cond(msg.read, "TANDAI BELUM DIBACA", "TANDAI DIBACA"),
                    on_click=PortfolioState.toggle_message_read(msg.id),
                    style={
                        **MONO_LABEL,
                        "padding": "5px 10px",
                        "border": f"1px solid {COLORS['ink']}",
                        "background_color": COLORS["bg"],
                        "color": COLORS["ink"],
                        "cursor": "pointer",
                        "border_radius": "0px",
                    },
                ),
                interactive_button(
                    "HAPUS",
                    on_click=PortfolioState.delete_message(msg.id),
                    style={
                        **MONO_LABEL,
                        "padding": "5px 10px",
                        "border": f"1px solid {COLORS['accent']}",
                        "background_color": "transparent",
                        "color": COLORS["accent"],
                        "cursor": "pointer",
                        "border_radius": "0px",
                    },
                ),
                gap="10px",
                wrap="wrap",
            ),
            justify="between",
            align="center",
            wrap="wrap",
            gap="10px",
        ),
        rx.heading(
            f"{msg.name} — {msg.email}",
            size="4",
            margin_top="10px",
        ),
        rx.text(
            msg.message,
            margin_top="8px",
            line_height="1.65",
            font_size="0.94rem",
        ),
        padding="20px",
        background_color=COLORS["bg"],
        border=f"1px solid {COLORS['ink']}",
    )


def _tab_inbox() -> rx.Component:
    return rx.box(
        rx.text("INCOMING COLLABORATION BRIEFS", style=MONO_LABEL),
        rx.heading(
            f"Kotak Masuk ({PortfolioState.unread_messages_count} Belum Dibaca)",
            size="6",
            margin_top="4px",
            margin_bottom="18px",
        ),
        rx.cond(
            PortfolioState.contact_messages.length() == 0,
            rx.box(
                rx.text(
                    "Belum ada pesan masuk dari halaman /contact.",
                    color=COLORS["muted"],
                ),
                padding="32px",
                border=f"1px solid {COLORS['border']}",
                background_color=COLORS["bg"],
            ),
            rx.flex(
                rx.foreach(PortfolioState.contact_messages, _message_card),
                direction="column",
                gap="14px",
            ),
        ),
    )


# --- TAB 06: SECURITY & SYSTEM ---
def _tab_security() -> rx.Component:
    return rx.grid(
        rx.box(
            rx.text("AUTHENTICATION CREDENTIALS", style=MONO_LABEL),
            rx.heading("Ubah Passcode Admin", size="5", margin_top="6px"),
            rx.box(
                _field_block(
                    "PASSCODE BARU (MIN. 6 KARAKTER)",
                    rx.input(
                        type="password",
                        value=PortfolioState.admin_new_passcode,
                        on_change=PortfolioState.set_admin_new_passcode,
                        style=_input_style(),
                    ),
                ),
                margin_top="16px",
            ),
            interactive_button(
                "PERBARUI PASSCODE",
                on_click=PortfolioState.update_admin_passcode,
                style={
                    **MONO_LABEL,
                    "margin_top": "14px",
                    "padding": "10px 18px",
                    "background_color": COLORS["ink"],
                    "color": COLORS["bg"],
                    "border": f"1px solid {COLORS['ink']}",
                    "border_radius": "0px",
                    "cursor": "pointer",
                },
            ),
            padding="24px",
            background_color=COLORS["bg"],
            border=f"1px solid {COLORS['ink']}",
        ),
        rx.box(
            rx.text("STORAGE & RECOVERY", style=MONO_LABEL),
            rx.heading("Reset Konten ke Bawaan", size="5", margin_top="6px"),
            rx.text(
                "Mengembalikan daftar projek, struktur menu navigasi, dan teks halaman ke konfigurasi awal "
                "(pesan inbox dan passcode tetap dipertahankan).",
                color=COLORS["muted"],
                font_size="0.9rem",
                line_height="1.6",
                margin_top="10px",
            ),
            interactive_button(
                "RESTORE FACTORY CONTENT",
                on_click=PortfolioState.reset_all_cms,
                style={
                    **MONO_LABEL,
                    "margin_top": "18px",
                    "padding": "10px 18px",
                    "background_color": "transparent",
                    "color": COLORS["accent"],
                    "border": f"1px solid {COLORS['accent']}",
                    "border_radius": "0px",
                    "cursor": "pointer",
                    "font_weight": "700",
                },
            ),
            padding="24px",
            background_color=COLORS["bg"],
            border=f"1px solid {COLORS['ink']}",
        ),
        columns=rx.breakpoints(initial="1", md="2"),
        gap="20px",
    )


def _admin_workspace() -> rx.Component:
    return rx.box(
        # Top Console Header
        rx.box(
            rx.flex(
                rx.flex(
                    rx.text(
                        "CMS CONSOLE | PORTFOLIOMANAGER",
                        style={
                            **MONO_LABEL,
                            "color": COLORS["accent"],
                            "font_weight": "700",
                        },
                    ),
                    rx.text("PERSISTENT JSON SYNC: ACTIVE", style=MONO_LABEL),
                    gap="12px",
                    align="center",
                    wrap="wrap",
                ),
                rx.flex(
                    rolling_link(
                        "VIEW LIVE SITE ↗",
                        href="/",
                        is_external=False,
                        hover_color=COLORS["accent"],
                        style={
                            **MONO_LABEL,
                            "color": COLORS["ink"],
                            "font_weight": "700",
                        },
                    ),
                    interactive_button(
                        "LOCK SESSION",
                        on_click=PortfolioState.admin_logout,
                        style={
                            **MONO_LABEL,
                            "padding": "7px 14px",
                            "border": f"1px solid {COLORS['ink']}",
                            "background_color": COLORS["ink"],
                            "color": COLORS["bg"],
                            "cursor": "pointer",
                            "border_radius": "0px",
                        },
                    ),
                    gap="12px",
                    align="center",
                    wrap="wrap",
                ),
                justify="between",
                align="center",
                wrap="wrap",
                gap="14px",
                style=CONTAINER_STYLE,
                padding_y="16px",
            ),
            background_color=COLORS["bg"],
            border_bottom=f"1px solid {COLORS['ink']}",
            position="sticky",
            top="0",
            z_index="40",
        ),
        rx.box(
            # Toast Banner
            rx.cond(
                PortfolioState.admin_toast != "",
                rx.box(
                    rx.text(
                        f"● {PortfolioState.admin_toast}",
                        style={
                            **MONO_LABEL,
                            "color": COLORS["accent"],
                            "font_weight": "700",
                        },
                    ),
                    padding="12px 16px",
                    background_color=COLORS["bg"],
                    border=f"1px solid {COLORS['accent']}",
                    margin_bottom="20px",
                ),
            ),
            # Module Switcher Bar
            rx.flex(
                _admin_tab_button("01 | PROJECTS", "projects"),
                _admin_tab_button("02 | MENU & NAV", "navigation"),
                _admin_tab_button("03 | PAGE COPY", "pages"),
                _admin_tab_button("04 | ABOUT & CV", "cv_about"),
                _admin_tab_button(
                    f"05 | INBOX ({PortfolioState.unread_messages_count})",
                    "inbox",
                ),
                _admin_tab_button("06 | SECURITY", "security"),
                wrap="wrap",
                gap="8px",
                padding_bottom="20px",
                border_bottom=f"1px solid {COLORS['border']}",
                margin_bottom="28px",
            ),
            # Active Module View
            rx.cond(
                PortfolioState.admin_active_tab == "navigation",
                _tab_navigation(),
                rx.cond(
                    PortfolioState.admin_active_tab == "pages",
                    _tab_pages_copy(),
                    rx.cond(
                        PortfolioState.admin_active_tab == "cv_about",
                        _tab_cv_about(),
                        rx.cond(
                            PortfolioState.admin_active_tab == "inbox",
                            _tab_inbox(),
                            rx.cond(
                                PortfolioState.admin_active_tab == "security",
                                _tab_security(),
                                _tab_projects(),
                            ),
                        ),
                    ),
                ),
            ),
            padding_y="36px",
            style=CONTAINER_STYLE,
        ),
        min_height="100vh",
        background_color=COLORS["surface"],
    )


def admin_page() -> rx.Component:
    return rx.cond(
        PortfolioState.admin_authenticated,
        _admin_workspace(),
        _admin_login_gate(),
    )
