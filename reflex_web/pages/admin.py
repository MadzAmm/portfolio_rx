import reflex as rx
from reflex_web.state import (
    PortfolioState,
    CapabilityItem,
    CHART_PRESET_OPTIONS,
    HonorItem,
    ProjectItem,
    NavMenuItem,
    PedigreeItem,
    CvEntryItem,
    ContactMessageItem,
    SkillStackItem,
)
from reflex_web.styles import (
    COLORS,
    CONTAINER_STYLE,
    MONO_LABEL,
    THEME_TOGGLE_SCRIPT,
)
from reflex_web.components.motion import (
    interactive_button,
    jumbo_pixel_hero,
    page_circuit_overlay,
    rolling_link,
    smooth_scroll,
)

from reflex_web.lib.blueprint_editor import (
    BpChartSeriesItem,
    BpChartXOptItem,
    BpFeatureItem,
    BpKpiDefItem,
    BpModelRowItem,
    BpNarrativeItem,
    BpSecondarySeriesItem,
    BpSliderItem,
    BpStatTestItem,
    BpTableColItem,
    BpTextItem,
)

ACCENT = PortfolioState.site_config.accent_color


def _input_style() -> dict:
    return {
        "width": "100%",
        "min_width": "0",
        "min_height": "44px",
        "padding": "10px 14px",
        "border": f"1px solid {COLORS['ink']}",
        "border_radius": "0px",
        "background_color": COLORS["bg"],
        "color": COLORS["ink"],
        "font_size": "0.95rem",
        "line_height": "1.5",
        "outline": "none",
        "transition": "border-color 0.18s ease, box-shadow 0.18s ease",
        "_focus": {
            "border_color": ACCENT,
            "box_shadow": f"3px 3px 0px {ACCENT}",
        },
    }


def _textarea_style(min_h: str = "108px") -> dict:
    return {
        **_input_style(),
        "min_height": min_h,
        "padding": "12px 14px",
        "line_height": "1.65",
        "resize": "vertical",
    }


def _text_input(
    value,
    on_change,
    placeholder: str = "",
    input_type: str = "text",
) -> rx.Component:
    return rx.input(
        type=input_type,
        size="3",
        placeholder=placeholder,
        value=value,
        on_change=on_change,
        style=_input_style(),
    )


def _text_area(
    value,
    on_change,
    placeholder: str = "",
    min_h: str = "108px",
) -> rx.Component:
    return rx.text_area(
        size="3",
        placeholder=placeholder,
        value=value,
        on_change=on_change,
        style=_textarea_style(min_h),
        custom_attrs={"data-lenis-prevent": "true"},
    )


def _select_input(items: list[str], value, on_change) -> rx.Component:
    return rx.select(
        items,
        size="3",
        value=value,
        on_change=on_change,
        width="100%",
        style={
            "width": "100%",
            "min_height": "44px",
            "background_color": COLORS["bg"],
            "color": COLORS["ink"],
            "border": f"1px solid {COLORS['ink']}",
            "border_radius": "0px",
        },
    )


def _section_card(
    index_label: str,
    title: str,
    *children,
    subtitle: str = "",
    margin_top: str = "0px",
) -> rx.Component:
    return rx.box(
        rx.box(
            rx.box(
                rx.text(
                    index_label,
                    style={
                        **MONO_LABEL,
                        "color": ACCENT,
                        "font_weight": "700",
                    },
                ),
                rx.heading(
                    title,
                    size="5",
                    color=COLORS["ink"],
                    letter_spacing="-0.02em",
                    margin_top="4px",
                ),
                rx.cond(
                    subtitle != "",
                    rx.text(
                        subtitle,
                        font_size="0.88rem",
                        color=COLORS["muted"],
                        margin_top="4px",
                        line_height="1.55",
                    ),
                ),
                padding_bottom="16px",
                border_bottom=f"1px solid {COLORS['border']}",
                margin_bottom="20px",
            ),
            *children,
            class_name="proj-cf-in",
            padding="clamp(18px, 2.8vw, 28px)",
            color=COLORS["ink"],
        ),
        class_name="proj-cf admin-section-card",
        margin_top=margin_top,
    )


def _field_block(
    label: str,
    control: rx.Component,
    hint: str = "",
) -> rx.Component:
    return rx.box(
        rx.flex(
            rx.text(
                label,
                style={
                    **MONO_LABEL,
                    "font_weight": "700",
                    "letter_spacing": "0.08em",
                },
            ),
            rx.cond(
                hint != "",
                rx.text(
                    hint,
                    font_size="0.76rem",
                    color=COLORS["muted"],
                ),
            ),
            justify="between",
            align="baseline",
            wrap="wrap",
            gap="6px",
            margin_bottom="7px",
        ),
        control,
        width="100%",
        min_width="0",
    )


def _admin_tab_button(label: str, tab_key: str) -> rx.Component:
    active = PortfolioState.admin_active_tab == tab_key
    return rx.box(
        rx.el.button(
            label,
            type="button",
            on_click=PortfolioState.set_admin_tab(tab_key),
            class_name=rx.cond(
                active,
                "proj-cf-in admin-tab-btn is-active",
                "proj-cf-in admin-tab-btn",
            ),
            style={
                **MONO_LABEL,
                "padding": "10px 16px",
                "cursor": "pointer",
                "background_color": rx.cond(active, COLORS["ink"], COLORS["bg"]),
                "color": rx.cond(active, COLORS["bg"], COLORS["ink"]),
                "border": "none",
                "border_radius": "0px",
                "font_weight": rx.cond(active, "700", "500"),
                "width": "100%",
                "display": "block",
            },
        ),
        class_name=rx.cond(
            active,
            "proj-cf admin-tab-cf is-active",
            "proj-cf admin-tab-cf",
        ),
    )


def _admin_login_gate() -> rx.Component:
    return rx.box(
        page_circuit_overlay(accent_color=ACCENT),
        rx.box(
            rx.heading(
                "CMS Gate — Editorial Admin Access",
                as_="h1",
                class_name="sr-only",
            ),
            jumbo_pixel_hero(
                lines=["CMS GATE"],
                accent_word="GATE",
                accent_color=ACCENT,
                sub=4,
                max_height_px=120,
            ),
            width="100%",
            max_width="480px",
            padding_bottom="8px",
            custom_attrs={"data-hero-circuit-host": "true"},
        ),
        rx.box(
            rx.box(
                rx.text(
                    "RESTRICTED CONSOLE | CMS GATEWAY",
                    style={
                        **MONO_LABEL,
                        "color": ACCENT,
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
                    "Masukkan passcode administrator untuk mengelola identitas visual, arsip projek, "
                    "navigasi, konten halaman, CV, dan kotak masuk pengunjung.",
                    color=COLORS["muted"],
                    font_size="0.94rem",
                    line_height="1.65",
                    margin_top="10px",
                ),
                rx.box(
                    _field_block(
                        "ADMIN PASSCODE",
                        _text_input(
                            value=PortfolioState.admin_passcode_input,
                            on_change=PortfolioState.set_admin_passcode_input,
                            placeholder="Masukkan passcode...",
                            input_type="password",
                        ),
                    ),
                    margin_top="24px",
                ),
                rx.cond(
                    PortfolioState.admin_auth_error != "",
                    rx.text(
                        PortfolioState.admin_auth_error,
                        color=ACCENT,
                        font_size="0.86rem",
                        font_weight="600",
                        margin_top="10px",
                    ),
                ),
                rx.flex(
                    rx.box(
                        rx.el.button(
                            "AUTHENTICATE →",
                            type="button",
                            on_click=PortfolioState.admin_login,
                            class_name="proj-cf-in admin-util-btn",
                            style={
                                **MONO_LABEL,
                                "padding": "12px 22px",
                                "background_color": ACCENT,
                                "color": "#F4F3EF",
                                "font_weight": "700",
                            },
                        ),
                        class_name="proj-cf admin-util-cf is-accent",
                    ),
                    rolling_link(
                        "← PUBLIC SITE",
                        href="/",
                        is_external=False,
                        hover_color=ACCENT,
                        style={**MONO_LABEL, "color": COLORS["ink"]},
                    ),
                    justify="between",
                    align="center",
                    wrap="wrap",
                    gap="14px",
                    margin_top="26px",
                ),
                class_name="proj-cf-in",
                padding="clamp(24px, 4vw, 38px)",
                color=COLORS["ink"],
            ),
            class_name="proj-cf admin-login-card",
            position="relative",
        ),
        min_height="100dvh",
        display="flex",
        flex_direction="column",
        align_items="center",
        justify_content="center",
        gap="clamp(16px, 3vh, 24px)",
        padding="24px",
        position="relative",
        overflow="clip",
        background_color="var(--theme-bg, #F4F3EF)",
        color=COLORS["ink"],
        custom_attrs={"data-page-circuit-host": "true"},
    )


# TAB 01: IDENTITY, COLOR STUDIO & EXPERIENCE SWITCHES


def _color_swatch_chip(label: str, hex_code: str) -> rx.Component:
    return rx.button(
        rx.box(
            width="14px",
            height="14px",
            background_color=hex_code,
            border=f"1px solid {COLORS['ink']}",
            flex_shrink="0",
        ),
        rx.text(
            label, style={**MONO_LABEL, "font_size": "0.72rem", "color": COLORS["ink"]}
        ),
        on_click=PortfolioState.set_accent_from_hex(hex_code),
        type="button",
        style={
            "display": "inline-flex",
            "align_items": "center",
            "gap": "8px",
            "padding": "7px 11px",
            "background_color": COLORS["surface"],
            "border": f"1px solid {COLORS['ink']}",
            "border_radius": "0px",
            "cursor": "pointer",
            "color": COLORS["ink"],
        },
    )


def _accent_color_studio() -> rx.Component:
    return rx.box(
        rx.grid(
            # Kolom Kiri: 2D Saturation/Value Box + EyeDropper + Live Preview
            rx.box(
                rx.text(
                    "2D SATURATION × BRIGHTNESS MATRIX",
                    style={**MONO_LABEL, "margin_bottom": "8px"},
                ),
                rx.box(
                    # Layer 1: Hue murni
                    rx.box(
                        position="absolute",
                        inset="0",
                        background=f"hsl({PortfolioState.accent_hue}, 100%, 50%)",
                    ),
                    # Layer 2: Gradien putih ke transparan (Saturation)
                    rx.box(
                        position="absolute",
                        inset="0",
                        background="linear-gradient(to right, #FFFFFF, rgba(255,255,255,0))",
                    ),
                    # Layer 3: Gradien hitam ke transparan (Brightness/Value)
                    rx.box(
                        position="absolute",
                        inset="0",
                        background="linear-gradient(to top, #000000, rgba(0,0,0,0))",
                    ),
                    # Indikator Titik Aktif
                    rx.box(
                        position="absolute",
                        left=f"{PortfolioState.accent_sat}%",
                        bottom=f"{PortfolioState.accent_val}%",
                        transform="translate(-50%, 50%)",
                        width="16px",
                        height="16px",
                        border_radius="999px",
                        border="2px solid #FFFFFF",
                        box_shadow="0 0 0 1.5px #111111",
                        pointer_events="none",
                    ),
                    position="relative",
                    width="100%",
                    height="190px",
                    border=f"1px solid {COLORS['ink']}",
                    overflow="hidden",
                ),
                # Native EyeDropper / OS Color Picker Box + Live Swatch
                rx.flex(
                    rx.box(
                        rx.el.label(
                            rx.flex(
                                rx.el.input(
                                    type="color",
                                    value=PortfolioState.accent_hex_solid,
                                    on_change=PortfolioState.set_accent_from_hex,
                                    style={
                                        "width": "34px",
                                        "height": "34px",
                                        "border": f"1px solid {COLORS['ink']}",
                                        "padding": "0",
                                        "background": "transparent",
                                        "cursor": "pointer",
                                    },
                                ),
                                rx.box(
                                    rx.text(
                                        "EYEDROPPER & OS PICKER",
                                        style={
                                            **MONO_LABEL,
                                            "font_weight": "700",
                                            "font_size": "0.74rem",
                                        },
                                    ),
                                    rx.text(
                                        "Klik kotak warna untuk pipet layar",
                                        font_size="0.75rem",
                                        color=COLORS["muted"],
                                    ),
                                ),
                                align="center",
                                gap="10px",
                                cursor="pointer",
                            ),
                        ),
                        padding="8px 12px",
                        background_color=COLORS["surface"],
                        border=f"1px solid {COLORS['ink']}",
                        flex="1",
                    ),
                    # Preview dengan Checkerboard Alpha
                    rx.box(
                        rx.box(
                            width="100%",
                            height="100%",
                            background_color=ACCENT,
                        ),
                        width="54px",
                        height="54px",
                        border=f"1px solid {COLORS['ink']}",
                        background_image=(
                            "linear-gradient(45deg, #ccc 25%, transparent 25%), "
                            "linear-gradient(-45deg, #ccc 25%, transparent 25%), "
                            "linear-gradient(45deg, transparent 75%, #ccc 75%), "
                            "linear-gradient(-45deg, transparent 75%, #ccc 75%)"
                        ),
                        background_size="12px 12px",
                        background_position="0 0, 0 6px, 6px -6px, -6px 0px",
                        flex_shrink="0",
                    ),
                    gap="10px",
                    align="stretch",
                    margin_top="12px",
                ),
            ),
            # Kolom Kanan: Hue, Saturation, Value, Alpha Sliders & HEX Input
            rx.flex(
                # Hue Slider
                rx.box(
                    rx.flex(
                        rx.text("HUE SPECTRUM", style=MONO_LABEL),
                        rx.text(f"{PortfolioState.accent_hue}°", style=MONO_LABEL),
                        justify="between",
                        margin_bottom="6px",
                    ),
                    rx.box(
                        height="12px",
                        width="100%",
                        border=f"1px solid {COLORS['ink']}",
                        margin_bottom="8px",
                        background=(
                            "linear-gradient(to right, "
                            "#ff0000 0%, #ffff00 17%, #00ff00 33%, "
                            "#00ffff 50%, #0000ff 67%, #ff00ff 83%, #ff0000 100%)"
                        ),
                    ),
                    rx.slider(
                        min=0,
                        max=360,
                        value=[PortfolioState.accent_hue],
                        on_change=PortfolioState.set_accent_hue,
                        width="100%",
                    ),
                ),
                # Saturation & Brightness Sliders
                rx.grid(
                    rx.box(
                        rx.flex(
                            rx.text("SATURATION", style=MONO_LABEL),
                            rx.text(f"{PortfolioState.accent_sat}%", style=MONO_LABEL),
                            justify="between",
                            margin_bottom="6px",
                        ),
                        rx.slider(
                            min=0,
                            max=100,
                            value=[PortfolioState.accent_sat],
                            on_change=PortfolioState.set_accent_sat,
                            width="100%",
                        ),
                    ),
                    rx.box(
                        rx.flex(
                            rx.text("BRIGHTNESS", style=MONO_LABEL),
                            rx.text(f"{PortfolioState.accent_val}%", style=MONO_LABEL),
                            justify="between",
                            margin_bottom="6px",
                        ),
                        rx.slider(
                            min=0,
                            max=100,
                            value=[PortfolioState.accent_val],
                            on_change=PortfolioState.set_accent_val,
                            width="100%",
                        ),
                    ),
                    columns=rx.breakpoints(initial="1", sm="2"),
                    gap="14px",
                ),
                # Alpha Slider
                rx.box(
                    rx.flex(
                        rx.text("ALPHA OPACITY", style=MONO_LABEL),
                        rx.text(f"{PortfolioState.accent_alpha}%", style=MONO_LABEL),
                        justify="between",
                        margin_bottom="6px",
                    ),
                    rx.box(
                        rx.box(
                            width="100%",
                            height="100%",
                            background=f"linear-gradient(to right, transparent, {PortfolioState.accent_hex_solid})",
                        ),
                        height="12px",
                        width="100%",
                        border=f"1px solid {COLORS['ink']}",
                        margin_bottom="8px",
                        background_image=(
                            "linear-gradient(45deg, #ccc 25%, transparent 25%), "
                            "linear-gradient(-45deg, #ccc 25%, transparent 25%), "
                            "linear-gradient(45deg, transparent 75%, #ccc 75%), "
                            "linear-gradient(-45deg, transparent 75%, #ccc 75%)"
                        ),
                        background_size="10px 10px",
                    ),
                    rx.slider(
                        min=0,
                        max=100,
                        value=[PortfolioState.accent_alpha],
                        on_change=PortfolioState.set_accent_alpha,
                        width="100%",
                    ),
                ),
                # Manual HEX / RGBA Input + Live UI Preview
                rx.grid(
                    _field_block(
                        "HEX / HEXA VALUE",
                        _text_input(
                            value=PortfolioState.site_config.accent_color,
                            on_change=PortfolioState.set_accent_from_hex,
                            placeholder="#D94E28",
                        ),
                    ),
                    rx.box(
                        rx.text(
                            "LIVE UI CONTRAST PREVIEW",
                            style={**MONO_LABEL, "margin_bottom": "7px"},
                        ),
                        rx.flex(
                            rx.box(
                                "PRIMARY CTA",
                                style={
                                    **MONO_LABEL,
                                    "padding": "10px 14px",
                                    "background_color": ACCENT,
                                    "color": "#F4F3EF",
                                    "border": f"1px solid {COLORS['ink']}",
                                    "font_weight": "700",
                                },
                            ),
                            rx.text(
                                "● SIGNAL ACTIVE",
                                style={
                                    **MONO_LABEL,
                                    "color": ACCENT,
                                    "font_weight": "700",
                                },
                            ),
                            align="center",
                            gap="12px",
                            wrap="wrap",
                        ),
                    ),
                    columns=rx.breakpoints(initial="1", sm="2"),
                    gap="14px",
                    align_items="end",
                ),
                direction="column",
                gap="16px",
            ),
            columns=rx.breakpoints(initial="1", lg="2"),
            gap="24px",
        ),
        # Preset Swatches Bar
        rx.box(
            rx.text(
                "EDITORIAL ACCENT PRESETS",
                style={**MONO_LABEL, "margin_bottom": "8px"},
            ),
            rx.flex(
                _color_swatch_chip("INTERNATIONAL ORANGE", "#D94E28"),
                _color_swatch_chip("VERMILION INK", "#E63946"),
                _color_swatch_chip("COBALT TELEMETRY", "#2563EB"),
                _color_swatch_chip("EMERALD AUDIT", "#059669"),
                _color_swatch_chip("AMBER SIGNAL", "#D97706"),
                _color_swatch_chip("CRIMSON ARCHIVE", "#991B1B"),
                wrap="wrap",
                gap="8px",
            ),
            margin_top="18px",
            padding_top="16px",
            border_top=f"1px solid {COLORS['border']}",
        ),
    )


def _toggle_row(
    title: str,
    description: str,
    checked,
    on_change,
) -> rx.Component:
    return rx.flex(
        rx.box(
            rx.text(title, font_weight="700", font_size="0.95rem", color=COLORS["ink"]),
            rx.text(
                description,
                font_size="0.84rem",
                color=COLORS["muted"],
                margin_top="3px",
                line_height="1.5",
            ),
        ),
        rx.switch(
            size="3",
            checked=checked,
            on_change=on_change,
        ),
        justify="between",
        align="center",
        gap="16px",
        padding="16px 18px",
        color=COLORS["ink"],
        background_color=COLORS["surface"],
        border=f"1px solid {COLORS['ink']}",
    )


def _tab_identity_theme() -> rx.Component:
    cfg = PortfolioState.site_config
    return rx.box(
        rx.flex(
            rx.box(
                rx.text("BRAND SYSTEM & VISUAL TOKENS", style=MONO_LABEL),
                rx.heading(
                    "Identitas Situs, Warna Aksen & Efek", size="6", margin_top="4px"
                ),
            ),
            interactive_button(
                "SIMPAN IDENTITAS & TEMA",
                on_click=PortfolioState.save_site_config,
                style={
                    **MONO_LABEL,
                    "padding": "12px 20px",
                    "background_color": ACCENT,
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
            margin_bottom="22px",
        ),
        _section_card(
            "01 | BRAND & HEADER TELEMETRY",
            "Identitas Utama & Tombol CTA Navbar",
            rx.grid(
                _field_block(
                    "BRAND MONOGRAM",
                    _text_input(
                        value=cfg.brand_name,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "brand_name", v
                        ),
                    ),
                    hint="Tampil di pojok kiri atas navbar",
                ),
                _field_block(
                    "LOCATION TELEMETRY CODE",
                    _text_input(
                        value=cfg.location_code,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "location_code", v
                        ),
                    ),
                    hint="Kode kota di samping jam live",
                ),
                _field_block(
                    "NAVBAR CTA LABEL",
                    _text_input(
                        value=cfg.nav_cta_label,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "nav_cta_label", v
                        ),
                    ),
                    hint="Teks tombol kanan atas",
                ),
                _field_block(
                    "NAVBAR CTA ROUTE / URL",
                    _text_input(
                        value=cfg.nav_cta_href,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "nav_cta_href", v
                        ),
                    ),
                    hint="Tujuan klik tombol CTA (mis. /cv)",
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="18px",
            ),
        ),
        _section_card(
            "02 | ACCENT COLOR STUDIO",
            "Kustomisasi Warna Aksen Utama",
            _accent_color_studio(),
            subtitle="Gunakan Color Matrix, Hue/Alpha Slider, EyeDropper, atau preset editorial untuk mengatur warna aksen seluruh situs.",
            margin_top="20px",
        ),
        _section_card(
            "03 | INTERACTION & MOTION EXPERIENCE",
            "Kontrol Animasi Layar & Kursor",
            rx.grid(
                _toggle_row(
                    "Editorial Preloader Screen",
                    "Menampilkan layar pembuka progres saat pertama kali membuka situs.",
                    cfg.enable_preloader,
                    lambda v: PortfolioState.update_site_field("enable_preloader", v),
                ),
                _toggle_row(
                    "Interactive Cursor Trail",
                    "Menampilkan jejak kursor halus pada perangkat desktop.",
                    cfg.enable_cursor_trail,
                    lambda v: PortfolioState.update_site_field(
                        "enable_cursor_trail", v
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="16px",
            ),
            margin_top="20px",
        ),
    )


# TAB 02: PROJECTS & CASE STUDIES CRUD
def _project_editor_panel() -> rx.Component:
    return rx.cond(
        PortfolioState.editing_project_id != "",
        rx.box(
            rx.flex(
                rx.text(
                    rx.cond(
                        PortfolioState.editing_project_id == "__NEW__",
                        "CREATE NEW PROJECT DOSSIER",
                        f"EDITING DOSSIER | {PortfolioState.editing_project_id}",
                    ),
                    style={
                        **MONO_LABEL,
                        "color": ACCENT,
                        "font_weight": "700",
                    },
                ),
                interactive_button(
                    "TUTUP EDITOR",
                    on_click=PortfolioState.cancel_edit_project,
                    style={
                        **MONO_LABEL,
                        "padding": "7px 14px",
                        "border": f"1px solid {COLORS['ink']}",
                        "background_color": COLORS["bg"],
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
                    "INDEX URUTAN",
                    _text_input(
                        value=PortfolioState.proj_form_index,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "index", v
                        ),
                        placeholder="01",
                    ),
                ),
                _field_block(
                    "UNIQUE SLUG / ID",
                    _text_input(
                        value=PortfolioState.proj_form_id,
                        on_change=lambda v: PortfolioState.set_proj_form_field("id", v),
                        placeholder="proj-nama-unik",
                    ),
                ),
                _field_block(
                    "KATEGORI PROJEK",
                    _select_input(
                        ["Data", "Web App"],
                        value=PortfolioState.proj_form_category,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "category", v
                        ),
                    ),
                ),
                _field_block(
                    "TAHUN RILIS",
                    _text_input(
                        value=PortfolioState.proj_form_year,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "year", v
                        ),
                        placeholder="2026",
                    ),
                ),
                columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                gap="16px",
                margin_top="18px",
            ),
            rx.grid(
                _field_block(
                    "JUDUL PROJEK",
                    _text_input(
                        value=PortfolioState.proj_form_title,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "title", v
                        ),
                    ),
                ),
                _field_block(
                    "METRIC BADGE",
                    _text_input(
                        value=PortfolioState.proj_form_metric,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "metric", v
                        ),
                        placeholder="13,000+ Operational Rows | 38 Provinces",
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="16px",
                margin_top="16px",
            ),
            rx.grid(
                _field_block(
                    "DEMO / INTERACTIVE URL (OPSIONAL)",
                    _text_input(
                        value=PortfolioState.proj_form_demo_url,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "demo_url", v
                        ),
                        placeholder="/projects/mbg-telemetry atau https://...",
                    ),
                ),
                _field_block(
                    "LABEL TOMBOL DEMO",
                    _text_input(
                        value=PortfolioState.proj_form_demo_label,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "demo_label", v
                        ),
                        placeholder="Interactive Dashboard / Live Simulator",
                    ),
                ),
                _field_block(
                    "GITHUB REPOSITORY URL",
                    _text_input(
                        value=PortfolioState.proj_form_repo_url,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "repo_url", v
                        ),
                        placeholder="https://github.com/MadzAmm/...",
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="3"),
                gap="16px",
                margin_top="16px",
            ),
            # Masonry Layout Controls + Tech Stack
            rx.grid(
                rx.box(
                    rx.text(
                        "UKURAN KARTU MASONRY (COL × ROW SPAN)",
                        style={
                            **MONO_LABEL,
                            "font_weight": "700",
                            "margin_bottom": "7px",
                        },
                    ),
                    rx.grid(
                        _select_input(
                            ["1", "2", "3"],
                            value=PortfolioState.proj_form_col_span,
                            on_change=lambda v: PortfolioState.set_proj_form_field(
                                "col_span", v
                            ),
                        ),
                        _select_input(
                            ["1", "2", "3"],
                            value=PortfolioState.proj_form_row_span,
                            on_change=lambda v: PortfolioState.set_proj_form_field(
                                "row_span", v
                            ),
                        ),
                        columns="2",
                        gap="10px",
                    ),
                ),
                _field_block(
                    "TECH STACK (PISAHKAN DENGAN KOMA)",
                    _text_input(
                        value=PortfolioState.proj_form_stack_csv,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "stack_csv", v
                        ),
                        placeholder="Python, Pandas, SciPy, Reflex",
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="16px",
                margin_top="16px",
            ),
            # Case Inspector Visual Mode (Default Animated Chart / Image / Video)
            rx.box(
                rx.flex(
                    rx.text(
                        "CASE INSPECTOR VISUAL DISPLAY",
                        style={
                            **MONO_LABEL,
                            "font_weight": "700",
                            "color": ACCENT,
                        },
                    ),
                    rx.text(
                        "DEFAULT: INFINITE ANIMATED SVG CHART JIKA TANPA MEDIA",
                        style=MONO_LABEL,
                    ),
                    justify="between",
                    align="center",
                    wrap="wrap",
                    gap="8px",
                    margin_bottom="12px",
                ),
                # Tombol Pilihan Mode: Animated Chart | Image | Video
                rx.flex(
                    interactive_button(
                        "01 | ANIMATED CHART",
                        on_click=lambda: PortfolioState.set_proj_form_media_type(
                            "chart"
                        ),
                        style={
                            **MONO_LABEL,
                            "padding": "9px 14px",
                            "border": f"1px solid {COLORS['ink']}",
                            "border_radius": "0px",
                            "cursor": "pointer",
                            "font_weight": "700",
                            "background_color": rx.cond(
                                PortfolioState.proj_form_media_type == "chart",
                                ACCENT,
                                COLORS["bg"],
                            ),
                            "color": rx.cond(
                                PortfolioState.proj_form_media_type == "chart",
                                "#F4F3EF",
                                COLORS["ink"],
                            ),
                        },
                    ),
                    interactive_button(
                        "02 | IMAGE",
                        on_click=lambda: PortfolioState.set_proj_form_media_type(
                            "image"
                        ),
                        style={
                            **MONO_LABEL,
                            "padding": "9px 14px",
                            "border": f"1px solid {COLORS['ink']}",
                            "border_radius": "0px",
                            "cursor": "pointer",
                            "font_weight": "700",
                            "background_color": rx.cond(
                                PortfolioState.proj_form_media_type == "image",
                                ACCENT,
                                COLORS["bg"],
                            ),
                            "color": rx.cond(
                                PortfolioState.proj_form_media_type == "image",
                                "#F4F3EF",
                                COLORS["ink"],
                            ),
                        },
                    ),
                    interactive_button(
                        "03 | VIDEO",
                        on_click=lambda: PortfolioState.set_proj_form_media_type(
                            "video"
                        ),
                        style={
                            **MONO_LABEL,
                            "padding": "9px 14px",
                            "border": f"1px solid {COLORS['ink']}",
                            "border_radius": "0px",
                            "cursor": "pointer",
                            "font_weight": "700",
                            "background_color": rx.cond(
                                PortfolioState.proj_form_media_type == "video",
                                ACCENT,
                                COLORS["bg"],
                            ),
                            "color": rx.cond(
                                PortfolioState.proj_form_media_type == "video",
                                "#F4F3EF",
                                COLORS["ink"],
                            ),
                        },
                    ),
                    gap="10px",
                    wrap="wrap",
                    margin_bottom="14px",
                ),
                # Kondisional: Pilih 1 dari 8 Grafik Default ATAU Upload/URL Image & Video
                rx.cond(
                    PortfolioState.proj_form_media_type == "chart",
                    rx.box(
                        rx.text(
                            "PILIH PRESET GRAFIK INFINITY",
                            style={
                                **MONO_LABEL,
                                "font_weight": "700",
                                "margin_bottom": "7px",
                            },
                        ),
                        rx.select.root(
                            rx.select.trigger(
                                placeholder="Pilih grafik animasi default...",
                                style={
                                    "width": "100%",
                                    "border": f"1px solid {COLORS['ink']}",
                                    "border_radius": "0px",
                                    "background_color": COLORS["bg"],
                                    "color": COLORS["ink"],
                                    "font_family": "'JetBrains Mono', monospace",
                                    "font_size": "12px",
                                },
                            ),
                            rx.select.content(
                                *[
                                    rx.select.item(opt["label"], value=opt["value"])
                                    for opt in CHART_PRESET_OPTIONS
                                ],
                                custom_attrs={"data-lenis-prevent": "true"},
                            ),
                            value=PortfolioState.proj_form_chart_preset,
                            on_change=PortfolioState.set_proj_form_chart_preset,
                        ),
                    ),
                    rx.grid(
                        rx.box(
                            rx.text(
                                "UPLOAD FILE MEDIA (PNG / JPG / WEBP / MP4 / WEBM)",
                                style={
                                    **MONO_LABEL,
                                    "font_weight": "700",
                                    "margin_bottom": "7px",
                                },
                            ),
                            rx.upload(
                                rx.flex(
                                    rx.text(
                                        "KLIK ATAU SERET FILE KE SINI",
                                        style={**MONO_LABEL, "font_weight": "700"},
                                    ),
                                    rx.foreach(
                                        rx.selected_files("case_media_upload"),
                                        lambda f: rx.text(
                                            f"FILE SIAP: {f}",
                                            style={**MONO_LABEL, "color": ACCENT},
                                        ),
                                    ),
                                    direction="column",
                                    align="center",
                                    gap="4px",
                                ),
                                id="case_media_upload",
                                accept={
                                    "image/png": [".png"],
                                    "image/jpeg": [".jpg", ".jpeg"],
                                    "image/webp": [".webp"],
                                    "video/mp4": [".mp4"],
                                    "video/webm": [".webm"],
                                },
                                max_files=1,
                                border=f"1px dashed {COLORS['ink']}",
                                padding="14px",
                                width="100%",
                                background_color=COLORS["bg"],
                            ),
                            rx.flex(
                                interactive_button(
                                    "UNGGAH FILE SEKARANG",
                                    on_click=PortfolioState.handle_case_media_upload(
                                        rx.upload_files(upload_id="case_media_upload")
                                    ),
                                    style={
                                        **MONO_LABEL,
                                        "padding": "8px 14px",
                                        "background_color": COLORS["ink"],
                                        "color": COLORS["bg"],
                                        "border": f"1px solid {COLORS['ink']}",
                                        "border_radius": "0px",
                                        "cursor": "pointer",
                                        "font_weight": "700",
                                    },
                                ),
                                margin_top="8px",
                            ),
                        ),
                        rx.box(
                            _field_block(
                                "ATAU URL MEDIA LANGSUNG (IMAGE / MP4 / YOUTUBE)",
                                _text_input(
                                    value=PortfolioState.proj_form_media_url,
                                    on_change=PortfolioState.set_proj_form_media_url,
                                    placeholder="/_upload/... atau https://youtube.com/watch?v=...",
                                ),
                            ),
                            rx.cond(
                                PortfolioState.proj_form_media_url != "",
                                rx.text(
                                    f"AKTIF: {PortfolioState.proj_form_media_url}",
                                    style={
                                        **MONO_LABEL,
                                        "color": ACCENT,
                                        "margin_top": "6px",
                                        "word_break": "break-all",
                                    },
                                ),
                            ),
                        ),
                    ),
                ),
                padding="18px",
                margin_top="16px",
                border=f"1px solid {COLORS['border']}",
                background_color=COLORS["surface"],
            ),
            rx.grid(
                _field_block(
                    "RINGKASAN EKSEKUTIF",
                    _text_area(
                        value=PortfolioState.proj_form_summary,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "summary", v
                        ),
                        min_h="104px",
                    ),
                ),
                _field_block(
                    "01 | MASALAH (CASE STUDY)",
                    _text_area(
                        value=PortfolioState.proj_form_problem,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "problem", v
                        ),
                        min_h="104px",
                    ),
                ),
                _field_block(
                    "02 | ARSITEKTUR (CASE STUDY)",
                    _text_area(
                        value=PortfolioState.proj_form_architecture,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "architecture", v
                        ),
                        min_h="104px",
                    ),
                ),
                _field_block(
                    "03 | HASIL TERUKUR",
                    _text_area(
                        value=PortfolioState.proj_form_impact,
                        on_change=lambda v: PortfolioState.set_proj_form_field(
                            "impact", v
                        ),
                        min_h="104px",
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="16px",
                margin_top="16px",
            ),
            rx.box(
                rx.grid(
                    _field_block(
                        "DETAIL SLUG (/projects/<slug>)",
                        _text_input(
                            value=PortfolioState.proj_form_slug,
                            on_change=lambda v: PortfolioState.set_proj_form_field(
                                "slug", v
                            ),
                            placeholder="mbg-telemetry",
                        ),
                    ),
                    _toggle_row(
                        "Aktifkan Halaman Detail Universal",
                        "Membuka route /projects/<slug> tanpa blueprint. Jika blueprint sudah ada, halaman detail otomatis aktif.",
                        PortfolioState.proj_form_enable_detail_page,
                        PortfolioState.set_proj_form_enable_detail_page,
                    ),
                    columns=rx.breakpoints(initial="1", md="2"),
                    gap="16px",
                    align_items="center",
                ),
                rx.flex(
                    rx.cond(
                        PortfolioState.proj_form_blueprint_source == "runtime",
                        rx.text(
                            f"STATUS: BLUEPRINT RUNTIME AKTIF (data/content/{PortfolioState.proj_form_effective_slug}.json).",
                            style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"},
                        ),
                        rx.cond(
                            PortfolioState.proj_form_blueprint_source == "git",
                            rx.text(
                                f"STATUS: BASELINE GIT AKTIF (/projects/{PortfolioState.proj_form_effective_slug}) — edit di modal akan tersimpan ke data/content/.",
                                style={
                                    **MONO_LABEL,
                                    "color": ACCENT,
                                    "font_weight": "700",
                                },
                            ),
                            rx.cond(
                                PortfolioState.proj_form_enable_detail_page,
                                rx.text(
                                    f"STATUS: ROUTE AKTIF VIA CMS (/projects/{PortfolioState.proj_form_effective_slug}).",
                                    style={
                                        **MONO_LABEL,
                                        "color": COLORS["ink"],
                                        "font_weight": "700",
                                    },
                                ),
                                rx.text(
                                    "STATUS: NONAKTIF (hanya tampil sebagai kartu masonry & modal di /projects).",
                                    style={**MONO_LABEL, "color": COLORS["muted"]},
                                ),
                            ),
                        ),
                    ),
                    interactive_button(
                        "KELOLA BLUEPRINT JSON",
                        on_click=PortfolioState.open_blueprint_modal,
                        style={
                            **MONO_LABEL,
                            "padding": "9px 16px",
                            "background_color": COLORS["ink"],
                            "color": COLORS["bg"],
                            "border": f"1px solid {COLORS['ink']}",
                            "border_radius": "0px",
                            "cursor": "pointer",
                            "font_weight": "700",
                            "flex_shrink": "0",
                        },
                    ),
                    justify="between",
                    align="center",
                    wrap="wrap",
                    gap="12px",
                    margin_top="14px",
                    padding_top="14px",
                    border_top=f"1px solid {COLORS['border']}",
                ),
                padding="16px",
                background_color=COLORS["surface"],
                border=f"1px solid {COLORS['border']}",
                margin_top="18px",
            ),
            rx.flex(
                interactive_button(
                    "SIMPAN PERUBAHAN PROJEK",
                    on_click=PortfolioState.save_project_form,
                    style={
                        **MONO_LABEL,
                        "padding": "12px 22px",
                        "background_color": ACCENT,
                        "color": "#F4F3EF",
                        "border": f"1px solid {COLORS['ink']}",
                        "border_radius": "0px",
                        "cursor": "pointer",
                        "font_weight": "700",
                    },
                ),
                margin_top="22px",
            ),
            padding="26px",
            background_color=COLORS["bg"],
            border=f"1px solid {COLORS['ink']}",
            box_shadow=f"4px 4px 0px {ACCENT}",
            margin_bottom="26px",
        ),
    )


_BP_MODAL_CSS = """
html:has([data-bp-modal="open"]),
body:has([data-bp-modal="open"]) {
  overflow: hidden !important;
  overscroll-behavior: none !important;
}
[data-bp-modal="open"] {
  overscroll-behavior: contain;
}
[data-bp-modal-body="true"] {
  overflow-y: auto !important;
  overflow-x: hidden !important;
  overscroll-behavior: contain !important;
  -webkit-overflow-scrolling: touch;
  touch-action: pan-y;
}
[data-bp-modal-tabs="true"] {
  overflow-x: auto !important;
  overflow-y: hidden !important;
  overscroll-behavior-x: contain;
  -webkit-overflow-scrolling: touch;
  touch-action: pan-x;
  scrollbar-width: thin;
}
[data-bp-modal-tabs="true"]::-webkit-scrollbar {
  height: 5px;
}
[data-bp-modal-tabs="true"]::-webkit-scrollbar-thumb {
  background: rgba(128, 128, 128, 0.45);
}
@media (max-height: 540px) {
  [data-bp-modal="open"] {
    padding: 6px !important;
  }
  [data-bp-modal-card="true"] {
    height: calc(100dvh - 12px) !important;
    max-height: calc(100dvh - 12px) !important;
    box-shadow: none !important;
  }
  [data-bp-modal-header="true"] {
    padding: 8px 14px !important;
  }
  [data-bp-modal-tabs="true"] {
    padding: 6px 14px 8px 14px !important;
  }
  [data-bp-modal-body="true"] {
    padding: 12px 14px !important;
  }
  [data-bp-modal-footer="true"] {
    padding: 8px 14px !important;
  }
}
"""


def _bp_tab_button(label: str, tab_key: str) -> rx.Component:
    active = PortfolioState.bp_modal_tab == tab_key
    return rx.box(
        interactive_button(
            label,
            on_click=PortfolioState.set_bp_modal_tab(tab_key),
            style={
                **MONO_LABEL,
                "padding": "9px 13px",
                "background_color": rx.cond(active, COLORS["ink"], COLORS["bg"]),
                "color": rx.cond(active, COLORS["bg"], COLORS["ink"]),
                "border": f"1px solid {COLORS['ink']}",
                "border_radius": "0px",
                "cursor": "pointer",
                "font_weight": "700",
                "white_space": "nowrap",
                "line_height": "1.2",
                "flex_shrink": "0",
            },
        ),
        flex_shrink="0",
    )


def _blueprint_editor_modal() -> rx.Component:
    return rx.cond(
        PortfolioState.bp_modal_open,
        rx.fragment(
            rx.el.style(_BP_MODAL_CSS),
            rx.box(
                rx.box(
                    # Header
                    rx.flex(
                        rx.box(
                            rx.text(
                                f"BLUEPRINT EDITOR | /projects/{PortfolioState.bp_modal_slug}",
                                style={
                                    **MONO_LABEL,
                                    "color": ACCENT,
                                    "font_weight": "700",
                                    "overflow_wrap": "anywhere",
                                },
                            ),
                            rx.flex(
                                rx.heading(
                                    "Konfigurasi JSON Studi Kasus",
                                    size=rx.breakpoints(initial="4", md="5"),
                                ),
                                rx.text(
                                    rx.cond(
                                        PortfolioState.bp_modal_source == "runtime",
                                        "[RUNTIME: data/content/]",
                                        rx.cond(
                                            PortfolioState.bp_modal_source == "git",
                                            "[BASELINE GIT]",
                                            "[DRAFT BARU]",
                                        ),
                                    ),
                                    style={**MONO_LABEL, "color": COLORS["muted"]},
                                ),
                                align="center",
                                wrap="wrap",
                                gap="8px",
                                margin_top="2px",
                            ),
                            min_width="0",
                            flex="1",
                        ),
                        rx.box(
                            _bp_mini_btn(
                                "× TUTUP", PortfolioState.close_blueprint_modal
                            ),
                            flex_shrink="0",
                        ),
                        justify="between",
                        align="center",
                        wrap="wrap",
                        gap="10px",
                        flex_shrink="0",
                        padding=rx.breakpoints(initial="12px 14px", md="16px 22px"),
                        border_bottom=f"1px solid {COLORS['ink']}",
                        background_color=COLORS["bg"],
                        custom_attrs={"data-bp-modal-header": "true"},
                    ),
                    # Tab Strip (satu baris horizontal, anti-terpotong)
                    rx.flex(
                        _bp_tab_button("01 | META & LINKS", "meta"),
                        _bp_tab_button("02 | TEMUAN & NARASI", "narrative"),
                        _bp_tab_button("03 | STAT & MODEL", "stats"),
                        _bp_tab_button("04 | LAB & DATASET", "lab"),
                        _bp_tab_button("05 | RAW & UTILITAS", "raw"),
                        gap="8px",
                        align="center",
                        wrap="nowrap",
                        flex_shrink="0",
                        width="100%",
                        min_width="0",
                        overflow_x="auto",
                        overflow_y="hidden",
                        padding=rx.breakpoints(
                            initial="10px 14px 12px 14px",
                            md="12px 22px",
                        ),
                        border_bottom=f"1px solid {COLORS['border']}",
                        background_color=COLORS["surface"],
                        custom_attrs={
                            "data-bp-modal-tabs": "true",
                            "data-lenis-prevent": "true",
                        },
                    ),
                    # Scrollable Body
                    rx.box(
                        rx.cond(
                            PortfolioState.bp_modal_tab == "meta",
                            _bp_tab_meta(),
                            rx.cond(
                                PortfolioState.bp_modal_tab == "narrative",
                                _bp_tab_narrative(),
                                rx.cond(
                                    PortfolioState.bp_modal_tab == "stats",
                                    _bp_tab_stats(),
                                    rx.cond(
                                        PortfolioState.bp_modal_tab == "lab",
                                        _bp_tab_lab(),
                                        _bp_tab_raw(),
                                    ),
                                ),
                            ),
                        ),
                        flex="1 1 0%",
                        min_height="0",
                        min_width="0",
                        overflow_y="auto",
                        overflow_x="hidden",
                        padding=rx.breakpoints(initial="14px", md="20px 22px"),
                        custom_attrs={
                            "data-bp-modal-body": "true",
                            "data-lenis-prevent": "true",
                        },
                    ),
                    # Footer
                    rx.flex(
                        rx.text(
                            PortfolioState.bp_modal_toast,
                            style={
                                **MONO_LABEL,
                                "color": ACCENT,
                                "font_weight": "700",
                                "overflow_wrap": "anywhere",
                            },
                            flex="1",
                            min_width="0",
                        ),
                        rx.flex(
                            _bp_mini_btn("BATAL", PortfolioState.close_blueprint_modal),
                            interactive_button(
                                "SIMPAN BLUEPRINT",
                                on_click=PortfolioState.save_blueprint_modal,
                                style={
                                    **MONO_LABEL,
                                    "padding": "10px 18px",
                                    "background_color": ACCENT,
                                    "color": "#F4F3EF",
                                    "border": f"1px solid {COLORS['ink']}",
                                    "border_radius": "0px",
                                    "cursor": "pointer",
                                    "font_weight": "700",
                                    "white_space": "nowrap",
                                },
                            ),
                            gap="8px",
                            align="center",
                            flex_shrink="0",
                        ),
                        justify="between",
                        align="center",
                        wrap="wrap",
                        gap="10px",
                        flex_shrink="0",
                        padding=rx.breakpoints(initial="10px 14px", md="14px 22px"),
                        border_top=f"1px solid {COLORS['ink']}",
                        background_color=COLORS["bg"],
                        custom_attrs={"data-bp-modal-footer": "true"},
                    ),
                    width="min(1120px, 100%)",
                    height=rx.breakpoints(
                        initial="calc(100dvh - 20px)",
                        md="min(88dvh, 880px)",
                    ),
                    max_height=rx.breakpoints(
                        initial="calc(100dvh - 20px)",
                        md="min(90dvh, 920px)",
                    ),
                    min_width="0",
                    display="flex",
                    flex_direction="column",
                    background_color=COLORS["bg"],
                    border=f"1px solid {COLORS['ink']}",
                    box_shadow=rx.breakpoints(
                        initial=f"3px 3px 0px {ACCENT}",
                        md=f"6px 6px 0px {ACCENT}",
                    ),
                    overflow="hidden",
                    custom_attrs={"data-bp-modal-card": "true"},
                ),
                position="fixed",
                inset="0",
                z_index="9999",
                width="100vw",
                height="100dvh",
                overflow="hidden",
                background_color="rgba(0, 0, 0, 0.72)",
                display="flex",
                align_items="center",
                justify_content="center",
                padding=rx.breakpoints(initial="10px", sm="16px", md="24px"),
                custom_attrs={
                    "data-bp-modal": "open",
                    "data-lenis-prevent": "true",
                },
            ),
        ),
    )


def _bp_bool_chip(label: str, is_on, on_click) -> rx.Component:
    return interactive_button(
        rx.cond(is_on, f"{label}: YA", f"{label}: TIDAK"),
        on_click=on_click,
        style={
            **MONO_LABEL,
            "padding": "7px 12px",
            "background_color": rx.cond(is_on, ACCENT, COLORS["bg"]),
            "color": rx.cond(is_on, "#F4F3EF", COLORS["ink"]),
            "border": f"1px solid {COLORS['ink']}",
            "border_radius": "0px",
            "cursor": "pointer",
            "font_weight": "700",
        },
    )


def _bp_mini_btn(label: str, on_click, danger: bool = False) -> rx.Component:
    return interactive_button(
        label,
        on_click=on_click,
        style={
            **MONO_LABEL,
            "padding": "6px 12px",
            "background_color": "transparent",
            "color": ACCENT if danger else COLORS["ink"],
            "border": f"1px solid {ACCENT if danger else COLORS['ink']}",
            "border_radius": "0px",
            "cursor": "pointer",
            "font_weight": "700",
        },
    )


def _bp_tab_meta() -> rx.Component:
    return rx.box(
        rx.box(
            rx.text(
                "Title, summary, problem, architecture, impact, tags, repo, demo, dan kontrol masonry tetap dikelola dari form utama projek agar tidak duplikat.",
                style={**MONO_LABEL, "color": COLORS["muted"]},
            ),
            padding="12px 14px",
            background_color=COLORS["surface"],
            border=f"1px solid {COLORS['border']}",
            margin_bottom="18px",
        ),
        rx.grid(
            _field_block(
                "EYEBROW HEADER",
                _text_input(
                    value=PortfolioState.bp_eyebrow,
                    on_change=lambda v: PortfolioState.set_bp_field("bp_eyebrow", v),
                    placeholder="CASE STUDY 01 | INTERACTIVE LAB",
                ),
            ),
            _field_block(
                "ACCENT WORD",
                _text_input(
                    value=PortfolioState.bp_accent_word,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_accent_word", v
                    ),
                    placeholder="Telemetry",
                ),
            ),
            _field_block(
                "UPDATED AT",
                _text_input(
                    value=PortfolioState.bp_updated_at,
                    on_change=lambda v: PortfolioState.set_bp_field("bp_updated_at", v),
                    placeholder="2026-12",
                ),
            ),
            columns=rx.breakpoints(initial="1", md="3"),
            gap="14px",
        ),
        rx.grid(
            _field_block(
                "PRIMARY STAT NOTE",
                _text_input(
                    value=PortfolioState.bp_primary_stat_note,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_primary_stat_note", v
                    ),
                ),
            ),
            _field_block(
                "DIAGNOSTICS IMAGE URL",
                _text_input(
                    value=PortfolioState.bp_diagnostics_image_url,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_diagnostics_image_url", v
                    ),
                    placeholder="/_upload/... atau https://...",
                ),
            ),
            columns=rx.breakpoints(initial="1", md="2"),
            gap="14px",
            margin_top="14px",
        ),
        rx.box(
            _field_block(
                "SCOPE & KONTEKS DATASET",
                _text_area(
                    value=PortfolioState.bp_scope,
                    on_change=lambda v: PortfolioState.set_bp_field("bp_scope", v),
                    min_h="90px",
                ),
            ),
            margin_top="14px",
        ),
        rx.box(
            _field_block(
                "DIAGNOSTICS CAPTION",
                _text_input(
                    value=PortfolioState.bp_diagnostics_caption,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_diagnostics_caption", v
                    ),
                ),
            ),
            margin_top="14px",
        ),
        rx.text(
            "TAUTAN TAMBAHAN (LINKS)",
            style={
                **MONO_LABEL,
                "color": ACCENT,
                "font_weight": "700",
                "margin_top": "22px",
                "margin_bottom": "10px",
            },
        ),
        rx.grid(
            _field_block(
                "STREAMLIT URL",
                _text_input(
                    value=PortfolioState.bp_link_streamlit,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_link_streamlit", v
                    ),
                    placeholder="https://....streamlit.app",
                ),
            ),
            _field_block(
                "NOTEBOOK URL",
                _text_input(
                    value=PortfolioState.bp_link_notebook,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_link_notebook", v
                    ),
                    placeholder="https://github.com/...",
                ),
            ),
            _field_block(
                "DATASET URL",
                _text_input(
                    value=PortfolioState.bp_link_dataset,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_link_dataset", v
                    ),
                    placeholder="https://www.kaggle.com/...",
                ),
            ),
            _field_block(
                "EMBED IFRAME URL",
                _text_input(
                    value=PortfolioState.bp_link_embed,
                    on_change=lambda v: PortfolioState.set_bp_field("bp_link_embed", v),
                    placeholder="https://...",
                ),
            ),
            columns=rx.breakpoints(initial="1", md="2"),
            gap="14px",
        ),
    )


def _bp_narrative_card(item: BpNarrativeItem, idx: int, section: str) -> rx.Component:
    return rx.box(
        rx.flex(
            rx.text(f"{section.upper()} #{idx + 1}", style=MONO_LABEL),
            _bp_mini_btn(
                "HAPUS",
                PortfolioState.remove_bp_list_item(section, idx),
                danger=True,
            ),
            justify="between",
            align="center",
            margin_bottom="10px",
        ),
        rx.grid(
            _field_block(
                "TAG",
                _text_input(
                    value=item.tag,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        section, idx, "tag", v
                    ),
                    placeholder="LOGISTICS 01",
                ),
            ),
            _field_block(
                "JUDUL",
                _text_input(
                    value=item.title,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        section, idx, "title", v
                    ),
                ),
            ),
            columns=rx.breakpoints(initial="1", md="2"),
            gap="12px",
        ),
        rx.box(
            _field_block(
                "DETAIL",
                _text_area(
                    value=item.detail,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        section, idx, "detail", v
                    ),
                    min_h="78px",
                ),
            ),
            margin_top="10px",
        ),
        padding="14px",
        background_color=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        margin_bottom="12px",
    )


def _bp_tab_narrative() -> rx.Component:
    return rx.box(
        rx.flex(
            rx.text(
                "INSIGHTS", style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"}
            ),
            _bp_mini_btn(
                "+ TAMBAH INSIGHT", PortfolioState.add_bp_list_item("insights")
            ),
            justify="between",
            align="center",
            margin_bottom="10px",
        ),
        rx.foreach(
            PortfolioState.bp_insights,
            lambda item, idx: _bp_narrative_card(item, idx, "insights"),
        ),
        rx.flex(
            rx.text(
                "RECOMMENDATIONS",
                style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"},
            ),
            _bp_mini_btn(
                "+ TAMBAH REKOMENDASI",
                PortfolioState.add_bp_list_item("recommendations"),
            ),
            justify="between",
            align="center",
            margin_top="22px",
            margin_bottom="10px",
        ),
        rx.foreach(
            PortfolioState.bp_recommendations,
            lambda item, idx: _bp_narrative_card(item, idx, "recommendations"),
        ),
        rx.flex(
            rx.text(
                "LIMITATIONS",
                style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"},
            ),
            _bp_mini_btn(
                "+ TAMBAH LIMITASI",
                PortfolioState.add_bp_list_item("limitations"),
            ),
            justify="between",
            align="center",
            margin_top="22px",
            margin_bottom="10px",
        ),
        rx.foreach(
            PortfolioState.bp_limitations,
            lambda item, idx: rx.flex(
                rx.box(
                    _text_input(
                        value=item.text,
                        on_change=lambda v: PortfolioState.set_bp_list_field(
                            "limitations", idx, "text", v
                        ),
                        placeholder="Catatan batasan data atau metodologi...",
                    ),
                    flex="1",
                    min_width="0",
                ),
                _bp_mini_btn(
                    "HAPUS",
                    PortfolioState.remove_bp_list_item("limitations", idx),
                    danger=True,
                ),
                gap="10px",
                align="center",
                margin_bottom="10px",
            ),
        ),
    )


def _bp_stat_test_card(item: BpStatTestItem, idx: int) -> rx.Component:
    return rx.box(
        rx.flex(
            _bp_bool_chip(
                "SIGNIFIKAN",
                item.is_significant,
                PortfolioState.toggle_bp_list_bool("stat_tests", idx, "is_significant"),
            ),
            _bp_mini_btn(
                "HAPUS",
                PortfolioState.remove_bp_list_item("stat_tests", idx),
                danger=True,
            ),
            justify="between",
            align="center",
            margin_bottom="10px",
        ),
        rx.grid(
            _field_block(
                "TEST NAME",
                _text_input(
                    value=item.test_name,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "stat_tests", idx, "test_name", v
                    ),
                ),
            ),
            _field_block(
                "VARIABLES",
                _text_input(
                    value=item.variables,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "stat_tests", idx, "variables", v
                    ),
                ),
            ),
            _field_block(
                "STATISTIC",
                _text_input(
                    value=item.statistic,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "stat_tests", idx, "statistic", v
                    ),
                ),
            ),
            _field_block(
                "P-VALUE",
                _text_input(
                    value=item.p_value,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "stat_tests", idx, "p_value", v
                    ),
                ),
            ),
            _field_block(
                "EFFECT SIZE",
                _text_input(
                    value=item.effect_size,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "stat_tests", idx, "effect_size", v
                    ),
                ),
            ),
            _field_block(
                "DECISION",
                _text_input(
                    value=item.decision,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "stat_tests", idx, "decision", v
                    ),
                ),
            ),
            columns=rx.breakpoints(initial="1", sm="2", lg="3"),
            gap="10px",
        ),
        padding="14px",
        background_color=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        margin_bottom="12px",
    )


def _bp_model_card(item: BpModelRowItem, idx: int) -> rx.Component:
    return rx.box(
        rx.flex(
            _bp_bool_chip(
                "BEST",
                item.is_best,
                PortfolioState.toggle_bp_list_bool("model_leaderboard", idx, "is_best"),
            ),
            _bp_mini_btn(
                "HAPUS",
                PortfolioState.remove_bp_list_item("model_leaderboard", idx),
                danger=True,
            ),
            justify="between",
            align="center",
            margin_bottom="10px",
        ),
        rx.grid(
            _field_block(
                "MODEL",
                _text_input(
                    value=item.model,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "model_leaderboard", idx, "model", v
                    ),
                ),
            ),
            _field_block(
                "PRIMARY METRIC",
                _text_input(
                    value=item.primary_metric,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "model_leaderboard", idx, "primary_metric", v
                    ),
                ),
            ),
            _field_block(
                "PRIMARY VALUE",
                _text_input(
                    value=item.primary_value,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "model_leaderboard", idx, "primary_value", v
                    ),
                ),
            ),
            _field_block(
                "SECONDARY METRIC",
                _text_input(
                    value=item.secondary_metric,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "model_leaderboard", idx, "secondary_metric", v
                    ),
                ),
            ),
            _field_block(
                "SECONDARY VALUE",
                _text_input(
                    value=item.secondary_value,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "model_leaderboard", idx, "secondary_value", v
                    ),
                ),
            ),
            _field_block(
                "STATUS",
                _text_input(
                    value=item.status,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "model_leaderboard", idx, "status", v
                    ),
                ),
            ),
            columns=rx.breakpoints(initial="1", sm="2", lg="3"),
            gap="10px",
        ),
        padding="14px",
        background_color=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        margin_bottom="12px",
    )


def _bp_tab_stats() -> rx.Component:
    return rx.box(
        rx.flex(
            rx.text(
                "STAT TESTS",
                style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"},
            ),
            _bp_mini_btn("+ TAMBAH UJI", PortfolioState.add_bp_list_item("stat_tests")),
            justify="between",
            align="center",
            margin_bottom="10px",
        ),
        rx.foreach(PortfolioState.bp_stat_tests, _bp_stat_test_card),
        rx.flex(
            rx.text(
                "MODEL LEADERBOARD",
                style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"},
            ),
            _bp_mini_btn(
                "+ TAMBAH MODEL",
                PortfolioState.add_bp_list_item("model_leaderboard"),
            ),
            justify="between",
            align="center",
            margin_top="22px",
            margin_bottom="10px",
        ),
        rx.foreach(PortfolioState.bp_model_leaderboard, _bp_model_card),
        rx.flex(
            rx.text(
                "FEATURE IMPORTANCE",
                style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"},
            ),
            _bp_mini_btn(
                "+ TAMBAH FITUR",
                PortfolioState.add_bp_list_item("feature_importance"),
            ),
            justify="between",
            align="center",
            margin_top="22px",
            margin_bottom="10px",
        ),
        rx.foreach(
            PortfolioState.bp_feature_importance,
            lambda item, idx: rx.grid(
                _text_input(
                    value=item.feature,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "feature_importance", idx, "feature", v
                    ),
                    placeholder="transit_min",
                ),
                _text_input(
                    value=item.importance,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "feature_importance", idx, "importance", v
                    ),
                    placeholder="0.36",
                ),
                _bp_mini_btn(
                    "HAPUS",
                    PortfolioState.remove_bp_list_item("feature_importance", idx),
                    danger=True,
                ),
                columns=rx.breakpoints(initial="1", sm="3"),
                gap="10px",
                align_items="center",
                margin_bottom="8px",
            ),
        ),
    )


def _bp_slider_card(item: BpSliderItem, idx: int) -> rx.Component:
    return rx.box(
        rx.flex(
            rx.text(f"SLIDER #{idx + 1}", style=MONO_LABEL),
            _bp_mini_btn(
                "HAPUS",
                PortfolioState.remove_bp_list_item("sliders", idx),
                danger=True,
            ),
            justify="between",
            align="center",
            margin_bottom="10px",
        ),
        rx.grid(
            _field_block(
                "KEY",
                _text_input(
                    value=item.key,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "sliders", idx, "key", v
                    ),
                ),
            ),
            _field_block(
                "LABEL",
                _text_input(
                    value=item.label,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "sliders", idx, "label", v
                    ),
                ),
            ),
            _field_block(
                "OP",
                _select_input(
                    ["lte", "gte"],
                    value=item.op,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "sliders", idx, "op", v
                    ),
                ),
            ),
            _field_block(
                "MIN",
                _text_input(
                    value=item.min_val,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "sliders", idx, "min_val", v
                    ),
                ),
            ),
            _field_block(
                "MAX",
                _text_input(
                    value=item.max_val,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "sliders", idx, "max_val", v
                    ),
                ),
            ),
            _field_block(
                "STEP",
                _text_input(
                    value=item.step,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "sliders", idx, "step", v
                    ),
                ),
            ),
            _field_block(
                "DEFAULT",
                _text_input(
                    value=item.default_val,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "sliders", idx, "default_val", v
                    ),
                ),
            ),
            _field_block(
                "DECIMALS",
                _text_input(
                    value=item.decimals,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "sliders", idx, "decimals", v
                    ),
                ),
            ),
            _field_block(
                "PREFIX",
                _text_input(
                    value=item.prefix,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "sliders", idx, "prefix", v
                    ),
                ),
            ),
            _field_block(
                "UNIT",
                _text_input(
                    value=item.unit,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "sliders", idx, "unit", v
                    ),
                ),
            ),
            columns=rx.breakpoints(initial="2", md="5"),
            gap="10px",
        ),
        padding="14px",
        background_color=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        margin_bottom="12px",
    )


def _bp_kpi_card(item: BpKpiDefItem, idx: int) -> rx.Component:
    return rx.box(
        rx.flex(
            _bp_bool_chip(
                "ACCENT",
                item.accent,
                PortfolioState.toggle_bp_list_bool("kpis", idx, "accent"),
            ),
            _bp_mini_btn(
                "HAPUS",
                PortfolioState.remove_bp_list_item("kpis", idx),
                danger=True,
            ),
            justify="between",
            align="center",
            margin_bottom="10px",
        ),
        rx.grid(
            _field_block(
                "LABEL",
                _text_input(
                    value=item.label,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "kpis", idx, "label", v
                    ),
                ),
            ),
            _field_block(
                "KEY",
                _text_input(
                    value=item.key,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "kpis", idx, "key", v
                    ),
                ),
            ),
            _field_block(
                "AGG",
                _text_input(
                    value=item.agg,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "kpis", idx, "agg", v
                    ),
                    placeholder="sum / mean",
                ),
            ),
            _field_block(
                "DECIMALS",
                _text_input(
                    value=item.decimals,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "kpis", idx, "decimals", v
                    ),
                ),
            ),
            columns=rx.breakpoints(initial="2", md="4"),
            gap="10px",
        ),
        rx.box(
            _field_block(
                "SUBTITLE",
                _text_input(
                    value=item.sub,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "kpis", idx, "sub", v
                    ),
                ),
            ),
            margin_top="10px",
        ),
        padding="14px",
        background_color=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        margin_bottom="12px",
    )


def _bp_tab_lab() -> rx.Component:
    return rx.box(
        # Dataset Rows Uploader
        rx.box(
            rx.flex(
                rx.text(
                    "DATASET ROWS (.CSV / .JSON)",
                    style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"},
                ),
                rx.text(
                    f"TOTAL: {PortfolioState.bp_rows_count} BARIS",
                    style={**MONO_LABEL, "font_weight": "700"},
                ),
                justify="between",
                align="center",
                wrap="wrap",
                gap="10px",
            ),
            rx.cond(
                PortfolioState.bp_rows_columns_csv != "",
                rx.text(
                    f"KOLOM: {PortfolioState.bp_rows_columns_csv}",
                    style={**MONO_LABEL, "color": COLORS["muted"], "margin_top": "6px"},
                ),
            ),
            rx.flex(
                rx.upload(
                    rx.text("Pilih file .csv atau .json", style=MONO_LABEL),
                    id="bp_rows_upload",
                    accept={
                        "text/csv": [".csv"],
                        "application/json": [".json"],
                    },
                    max_files=1,
                    border=f"1px dashed {COLORS['ink']}",
                    padding="12px 16px",
                    border_radius="0px",
                    cursor="pointer",
                    max_width="100%",
                    box_sizing="border-box",
                ),
                interactive_button(
                    "MUAT DATASET",
                    on_click=PortfolioState.handle_bp_rows_upload(
                        rx.upload_files(upload_id="bp_rows_upload")
                    ),
                    style={
                        **MONO_LABEL,
                        "padding": "10px 16px",
                        "background_color": COLORS["ink"],
                        "color": COLORS["bg"],
                        "border": f"1px solid {COLORS['ink']}",
                        "border_radius": "0px",
                        "cursor": "pointer",
                        "font_weight": "700",
                    },
                ),
                _bp_mini_btn(
                    "KOSONGKAN ROWS", PortfolioState.clear_bp_rows, danger=True
                ),
                gap="10px",
                wrap="wrap",
                align="center",
                margin_top="12px",
            ),
            rx.cond(
                PortfolioState.bp_rows_preview != "",
                rx.box(
                    rx.text(
                        PortfolioState.bp_rows_preview,
                        font_family="monospace",
                        font_size="0.75rem",
                        white_space="pre-wrap",
                        color=COLORS["ink"],
                    ),
                    padding="10px",
                    background_color=COLORS["bg"],
                    border=f"1px solid {COLORS['border']}",
                    max_height="150px",
                    overflow_y="auto",
                    margin_top="12px",
                    custom_attrs={
                        "data-lenis-prevent": "true",
                        "data-admin-scroll": "true",
                    },
                ),
            ),
            padding="14px",
            background_color=COLORS["surface"],
            border=f"1px solid {COLORS['ink']}",
            margin_bottom="20px",
        ),
        # Lab Filter
        rx.text(
            "LAB FILTER",
            style={
                **MONO_LABEL,
                "color": ACCENT,
                "font_weight": "700",
                "margin_bottom": "8px",
            },
        ),
        rx.grid(
            _field_block(
                "FILTER KEY",
                _text_input(
                    value=PortfolioState.bp_lab_filter_key,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_lab_filter_key", v
                    ),
                    placeholder="cluster",
                ),
            ),
            _field_block(
                "FILTER LABEL",
                _text_input(
                    value=PortfolioState.bp_lab_filter_label,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_lab_filter_label", v
                    ),
                ),
            ),
            _field_block(
                "ALL LABEL",
                _text_input(
                    value=PortfolioState.bp_lab_filter_all_label,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_lab_filter_all_label", v
                    ),
                ),
            ),
            _field_block(
                "OPTIONS (CSV)",
                _text_input(
                    value=PortfolioState.bp_lab_filter_options_csv,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_lab_filter_options_csv", v
                    ),
                    placeholder="All, Java-Bali, Sumatera",
                ),
            ),
            columns=rx.breakpoints(initial="1", md="2"),
            gap="12px",
        ),
        # Sliders & KPIs
        rx.flex(
            rx.text(
                "SLIDERS", style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"}
            ),
            _bp_mini_btn("+ TAMBAH SLIDER", PortfolioState.add_bp_list_item("sliders")),
            justify="between",
            align="center",
            margin_top="22px",
            margin_bottom="10px",
        ),
        rx.foreach(PortfolioState.bp_lab_sliders, _bp_slider_card),
        rx.flex(
            rx.text(
                "KPI CARDS", style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"}
            ),
            _bp_mini_btn("+ TAMBAH KPI", PortfolioState.add_bp_list_item("kpis")),
            justify="between",
            align="center",
            margin_top="22px",
            margin_bottom="10px",
        ),
        rx.foreach(PortfolioState.bp_lab_kpis, _bp_kpi_card),
        # Primary Chart
        rx.text(
            "PRIMARY CHART",
            style={
                **MONO_LABEL,
                "color": ACCENT,
                "font_weight": "700",
                "margin_top": "22px",
                "margin_bottom": "8px",
            },
        ),
        rx.grid(
            _field_block(
                "EYEBROW",
                _text_input(
                    value=PortfolioState.bp_primary_eyebrow,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_primary_eyebrow", v
                    ),
                ),
            ),
            _field_block(
                "CONTROLS LABEL",
                _text_input(
                    value=PortfolioState.bp_primary_controls_label,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_primary_controls_label", v
                    ),
                ),
            ),
            _field_block(
                "DEFAULT MODE",
                _text_input(
                    value=PortfolioState.bp_primary_default_mode,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_primary_default_mode", v
                    ),
                    placeholder="composed",
                ),
            ),
            columns=rx.breakpoints(initial="1", md="3"),
            gap="12px",
        ),
        rx.flex(
            rx.text("X-AXIS OPTIONS", style=MONO_LABEL),
            _bp_mini_btn("+ X OPTION", PortfolioState.add_bp_list_item("x_options")),
            justify="between",
            align="center",
            margin_top="12px",
            margin_bottom="8px",
        ),
        rx.foreach(
            PortfolioState.bp_primary_x_options,
            lambda item, idx: rx.grid(
                _text_input(
                    value=item.key,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "x_options", idx, "key", v
                    ),
                    placeholder="key",
                ),
                _text_input(
                    value=item.label,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "x_options", idx, "label", v
                    ),
                    placeholder="label",
                ),
                _text_input(
                    value=item.title,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "x_options", idx, "title", v
                    ),
                    placeholder="chart title",
                ),
                _bp_mini_btn(
                    "HAPUS",
                    PortfolioState.remove_bp_list_item("x_options", idx),
                    danger=True,
                ),
                columns=rx.breakpoints(initial="1", md="4"),
                gap="8px",
                align_items="center",
                margin_bottom="8px",
            ),
        ),
        rx.flex(
            rx.text("PRIMARY SERIES", style=MONO_LABEL),
            _bp_mini_btn("+ SERIES", PortfolioState.add_bp_list_item("primary_series")),
            justify="between",
            align="center",
            margin_top="12px",
            margin_bottom="8px",
        ),
        rx.foreach(
            PortfolioState.bp_primary_series,
            lambda item, idx: rx.grid(
                _text_input(
                    value=item.key,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "primary_series", idx, "key", v
                    ),
                    placeholder="key",
                ),
                _text_input(
                    value=item.label,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "primary_series", idx, "label", v
                    ),
                    placeholder="label",
                ),
                _bp_mini_btn(
                    "HAPUS",
                    PortfolioState.remove_bp_list_item("primary_series", idx),
                    danger=True,
                ),
                columns=rx.breakpoints(initial="1", md="3"),
                gap="8px",
                align_items="center",
                margin_bottom="8px",
            ),
        ),
        # Secondary Chart
        rx.text(
            "SECONDARY CHART",
            style={
                **MONO_LABEL,
                "color": ACCENT,
                "font_weight": "700",
                "margin_top": "22px",
                "margin_bottom": "8px",
            },
        ),
        rx.grid(
            _field_block(
                "EYEBROW",
                _text_input(
                    value=PortfolioState.bp_secondary_eyebrow,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_secondary_eyebrow", v
                    ),
                ),
            ),
            _field_block(
                "TITLE",
                _text_input(
                    value=PortfolioState.bp_secondary_title,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_secondary_title", v
                    ),
                ),
            ),
            _field_block(
                "GROUP BY",
                _text_input(
                    value=PortfolioState.bp_secondary_group_by,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_secondary_group_by", v
                    ),
                    placeholder="cluster",
                ),
            ),
            columns=rx.breakpoints(initial="1", md="3"),
            gap="12px",
        ),
        rx.flex(
            rx.text("SECONDARY SERIES", style=MONO_LABEL),
            _bp_mini_btn(
                "+ SERIES", PortfolioState.add_bp_list_item("secondary_series")
            ),
            justify="between",
            align="center",
            margin_top="12px",
            margin_bottom="8px",
        ),
        rx.foreach(
            PortfolioState.bp_secondary_series,
            lambda item, idx: rx.grid(
                _text_input(
                    value=item.key,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "secondary_series", idx, "key", v
                    ),
                    placeholder="key",
                ),
                _text_input(
                    value=item.label,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "secondary_series", idx, "label", v
                    ),
                    placeholder="label",
                ),
                _text_input(
                    value=item.agg,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "secondary_series", idx, "agg", v
                    ),
                    placeholder="mean",
                ),
                _text_input(
                    value=item.decimals,
                    on_change=lambda v: PortfolioState.set_bp_list_field(
                        "secondary_series", idx, "decimals", v
                    ),
                    placeholder="1",
                ),
                _bp_mini_btn(
                    "HAPUS",
                    PortfolioState.remove_bp_list_item("secondary_series", idx),
                    danger=True,
                ),
                columns=rx.breakpoints(initial="2", md="5"),
                gap="8px",
                align_items="center",
                margin_bottom="8px",
            ),
        ),
        # Table
        rx.text(
            "TABLE CONFIG",
            style={
                **MONO_LABEL,
                "color": ACCENT,
                "font_weight": "700",
                "margin_top": "22px",
                "margin_bottom": "8px",
            },
        ),
        rx.grid(
            _field_block(
                "EYEBROW",
                _text_input(
                    value=PortfolioState.bp_table_eyebrow,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_table_eyebrow", v
                    ),
                ),
            ),
            _field_block(
                "TITLE",
                _text_input(
                    value=PortfolioState.bp_table_title,
                    on_change=lambda v: PortfolioState.set_bp_field(
                        "bp_table_title", v
                    ),
                ),
            ),
            columns=rx.breakpoints(initial="1", md="2"),
            gap="12px",
        ),
        rx.flex(
            rx.text("TABLE COLUMNS", style=MONO_LABEL),
            _bp_mini_btn("+ KOLOM", PortfolioState.add_bp_list_item("table_columns")),
            justify="between",
            align="center",
            margin_top="12px",
            margin_bottom="8px",
        ),
        rx.foreach(
            PortfolioState.bp_table_columns,
            lambda item, idx: rx.box(
                rx.grid(
                    _text_input(
                        value=item.key,
                        on_change=lambda v: PortfolioState.set_bp_list_field(
                            "table_columns", idx, "key", v
                        ),
                        placeholder="key",
                    ),
                    _text_input(
                        value=item.label,
                        on_change=lambda v: PortfolioState.set_bp_list_field(
                            "table_columns", idx, "label", v
                        ),
                        placeholder="LABEL",
                    ),
                    _text_input(
                        value=item.suffix,
                        on_change=lambda v: PortfolioState.set_bp_list_field(
                            "table_columns", idx, "suffix", v
                        ),
                        placeholder="suffix (%, m, °C)",
                    ),
                    columns=rx.breakpoints(initial="1", md="3"),
                    gap="8px",
                ),
                rx.flex(
                    _bp_bool_chip(
                        "BOLD",
                        item.bold,
                        PortfolioState.toggle_bp_list_bool(
                            "table_columns", idx, "bold"
                        ),
                    ),
                    _bp_bool_chip(
                        "MONO",
                        item.mono,
                        PortfolioState.toggle_bp_list_bool(
                            "table_columns", idx, "mono"
                        ),
                    ),
                    _bp_bool_chip(
                        "ACCENT",
                        item.accent,
                        PortfolioState.toggle_bp_list_bool(
                            "table_columns", idx, "accent"
                        ),
                    ),
                    _bp_mini_btn(
                        "HAPUS",
                        PortfolioState.remove_bp_list_item("table_columns", idx),
                        danger=True,
                    ),
                    wrap="wrap",
                    gap="8px",
                    margin_top="8px",
                ),
                padding="10px",
                background_color=COLORS["surface"],
                border=f"1px solid {COLORS['border']}",
                margin_bottom="8px",
            ),
        ),
    )


def _bp_tab_raw() -> rx.Component:
    return rx.box(
        rx.flex(
            rx.upload(
                rx.text("Upload blueprint .json", style=MONO_LABEL),
                id="bp_json_upload",
                accept={"application/json": [".json"]},
                max_files=1,
                border=f"1px dashed {COLORS['ink']}",
                padding="10px 14px",
                border_radius="0px",
                cursor="pointer",
                max_width="100%",
            ),
            _bp_mini_btn(
                "IMPOR & SIMPAN .JSON",
                PortfolioState.handle_bp_json_upload(
                    rx.upload_files(upload_id="bp_json_upload")
                ),
            ),
            _bp_mini_btn("UNDUH .JSON", PortfolioState.download_blueprint_json),
            rx.cond(
                PortfolioState.bp_modal_source == "runtime",
                _bp_mini_btn(
                    "HAPUS OVERRIDE RUNTIME",
                    PortfolioState.delete_bp_runtime_override,
                    danger=True,
                ),
            ),
            wrap="wrap",
            gap="10px",
            align="center",
            margin_bottom="14px",
        ),
        rx.text_area(
            value=PortfolioState.bp_raw_json,
            on_change=lambda v: PortfolioState.set_bp_field("bp_raw_json", v),
            width="100%",
            min_height="200px",
            height="min(52dvh, 460px)",
            font_family="monospace",
            font_size="0.82rem",
            line_height="1.5",
            padding="14px",
            background_color=COLORS["surface"],
            color=COLORS["ink"],
            border=f"1px solid {COLORS['ink']}",
            border_radius="0px",
            custom_attrs={"data-lenis-prevent": "true"},
        ),
    )


def _project_admin_row(proj: ProjectItem, idx: int) -> rx.Component:
    return rx.flex(
        rx.box(
            rx.flex(
                rx.text(
                    f"{proj.index} | {proj.category} · {proj.year}",
                    style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"},
                ),
                rx.text(
                    f"GRID {proj.col_span}×{proj.row_span}",
                    style=MONO_LABEL,
                ),
                rx.text(
                    rx.cond(
                        proj.media_type == "chart",
                        f"VISUAL: {proj.chart_preset}",
                        f"MEDIA: {proj.media_type}",
                    ),
                    style=MONO_LABEL,
                ),
                rx.cond(
                    proj.demo_url != "",
                    rx.text(f"DEMO: {proj.demo_label}", style=MONO_LABEL),
                ),
                rx.cond(
                    PortfolioState.active_detail_slugs.contains(proj.slug),
                    rx.text(
                        f"DETAIL: /projects/{proj.slug}",
                        style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"},
                    ),
                ),
                gap="14px",
                wrap="wrap",
            ),
            rx.heading(proj.title, size="4", margin_top="6px"),
            rx.text(
                proj.summary,
                font_size="0.88rem",
                color=COLORS["muted"],
                margin_top="4px",
                line_height="1.55",
            ),
            flex="1",
            min_width="240px",
        ),
        rx.flex(
            interactive_button(
                "↑",
                on_click=PortfolioState.move_project(idx, -1),
                style={
                    **MONO_LABEL,
                    "padding": "7px 11px",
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
                    "padding": "7px 11px",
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
                    "padding": "7px 14px",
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
                    "padding": "7px 14px",
                    "border": f"1px solid {ACCENT}",
                    "background_color": "transparent",
                    "color": ACCENT,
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
        padding="20px",
        background_color=COLORS["bg"],
        border=f"1px solid {COLORS['ink']}",
    )


def _honor_admin_row(honor: HonorItem, idx: int) -> rx.Component:
    return rx.flex(
        rx.box(
            rx.text(
                f"{honor.index} | {honor.category} · {honor.issuer} ({honor.year})",
                style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"},
            ),
            rx.heading(honor.title, size="4", margin_top="4px"),
            rx.text(
                honor.summary,
                font_size="0.86rem",
                color=COLORS["muted"],
                margin_top="4px",
            ),
            rx.text(
                f"VERIFY: {honor.verify_url}",
                style={**MONO_LABEL, "font_size": "0.72rem", "margin_top": "6px"},
            ),
            flex="1",
            min_width="240px",
        ),
        rx.flex(
            interactive_button(
                "↑",
                on_click=PortfolioState.move_honor_item(idx, -1),
                style={
                    **MONO_LABEL,
                    "padding": "7px 11px",
                    "border": f"1px solid {COLORS['ink']}",
                    "background_color": COLORS["bg"],
                    "color": COLORS["ink"],
                    "cursor": "pointer",
                    "border_radius": "0px",
                },
            ),
            interactive_button(
                "↓",
                on_click=PortfolioState.move_honor_item(idx, 1),
                style={
                    **MONO_LABEL,
                    "padding": "7px 11px",
                    "border": f"1px solid {COLORS['ink']}",
                    "background_color": COLORS["bg"],
                    "color": COLORS["ink"],
                    "cursor": "pointer",
                    "border_radius": "0px",
                },
            ),
            interactive_button(
                "HAPUS",
                on_click=PortfolioState.delete_honor_item(honor.id),
                style={
                    **MONO_LABEL,
                    "padding": "7px 14px",
                    "border": f"1px solid {ACCENT}",
                    "background_color": "transparent",
                    "color": ACCENT,
                    "cursor": "pointer",
                    "border_radius": "0px",
                },
            ),
            gap="8px",
            flex_shrink="0",
        ),
        justify="between",
        align="center",
        wrap="wrap",
        gap="14px",
        padding="18px",
        background_color=COLORS["bg"],
        border=f"1px solid {COLORS['ink']}",
    )


def _honors_admin_section() -> rx.Component:
    return rx.box(
        rx.text(
            "SECTION 03 | HONORS & CREDENTIALS",
            style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"},
        ),
        rx.heading(
            "Certificates & Academic Honors",
            size="5",
            margin_top="4px",
            margin_bottom="16px",
        ),
        rx.grid(
            _field_block(
                "JUDUL SERTIFIKAT / PENGHARGAAN",
                _text_input(
                    value=PortfolioState.honor_title,
                    on_change=lambda v: PortfolioState.set_honor_field("title", v),
                    placeholder="IBM Data Analyst Professional Certificate",
                ),
            ),
            _field_block(
                "PENERBIT / INSTITUSI",
                _text_input(
                    value=PortfolioState.honor_issuer,
                    on_change=lambda v: PortfolioState.set_honor_field("issuer", v),
                    placeholder="IBM / UIN Syarif Hidayatullah Jakarta",
                ),
            ),
            _field_block(
                "KATEGORI",
                _select_input(
                    ["ACADEMIC HONOR", "CERTIFICATION", "ENGINEERING CREDENTIAL"],
                    value=PortfolioState.honor_category,
                    on_change=lambda v: PortfolioState.set_honor_field("category", v),
                ),
            ),
            _field_block(
                "TAHUN",
                _text_input(
                    value=PortfolioState.honor_year,
                    on_change=lambda v: PortfolioState.set_honor_field("year", v),
                    placeholder="2026",
                ),
            ),
            columns=rx.breakpoints(initial="1", sm="2", lg="4"),
            gap="14px",
        ),
        rx.grid(
            _field_block(
                "METRIC / PREDIKAT BADGE",
                _text_input(
                    value=PortfolioState.honor_metric,
                    on_change=lambda v: PortfolioState.set_honor_field("metric", v),
                    placeholder="WISUDA KE-132 // IPK 3.86",
                ),
            ),
            _field_block(
                "URL VERIFIKASI SERTIFIKAT",
                _text_input(
                    value=PortfolioState.honor_verify_url,
                    on_change=lambda v: PortfolioState.set_honor_field("verify_url", v),
                    placeholder="/projects#credentials atau https://coursera.org/share/...",
                ),
            ),
            _field_block(
                "URL GAMBAR SERTIFIKAT (OPSIONAL)",
                _text_input(
                    value=PortfolioState.honor_image_url,
                    on_change=lambda v: PortfolioState.set_honor_field("image_url", v),
                    placeholder="/certificates/ibm-da.png (kosongkan untuk kartu tipografi)",
                ),
            ),
            columns=rx.breakpoints(initial="1", md="3"),
            gap="14px",
            margin_top="14px",
        ),
        rx.box(
            _field_block(
                "RINGKASAN SINGKAT",
                _text_input(
                    value=PortfolioState.honor_summary,
                    on_change=lambda v: PortfolioState.set_honor_field("summary", v),
                    placeholder="Deskripsi singkat pencapaian atau kompetensi yang divalidasi.",
                ),
            ),
            margin_top="14px",
        ),
        interactive_button(
            "+ TAMBAH SERTIFIKAT / PENGHARGAAN",
            on_click=PortfolioState.add_honor_item,
            style={
                **MONO_LABEL,
                "margin_top": "16px",
                "padding": "11px 18px",
                "background_color": ACCENT,
                "color": "#F4F3EF",
                "border": f"1px solid {COLORS['ink']}",
                "border_radius": "0px",
                "cursor": "pointer",
                "font_weight": "700",
            },
        ),
        rx.flex(
            rx.foreach(PortfolioState.honors, _honor_admin_row),
            direction="column",
            gap="10px",
            margin_top="20px",
        ),
        padding="24px",
        margin_top="32px",
        background_color=COLORS["surface"],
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
                    "padding": "11px 18px",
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
            margin_bottom="22px",
        ),
        _project_editor_panel(),
        rx.flex(
            rx.foreach(PortfolioState.projects, _project_admin_row),
            direction="column",
            gap="12px",
        ),
        _honors_admin_section(),
    )


# TAB 03: MENU & NAVIGATION DRAWER
def _nav_item_row(item: NavMenuItem, idx: int) -> rx.Component:
    return rx.box(
        rx.flex(
            rx.flex(
                rx.text(
                    f"{item.num} | {item.href}",
                    style={
                        **MONO_LABEL,
                        "color": ACCENT,
                        "font_weight": "700",
                    },
                ),
                rx.text(
                    rx.cond(item.visible, "● VISIBLE IN HUD", "○ HIDDEN"),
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
                        "padding": "6px 11px",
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
                        "padding": "6px 11px",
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
                        "padding": "6px 13px",
                        "border": f"1px solid {COLORS['ink']}",
                        "background_color": rx.cond(
                            item.visible, "#181815", ACCENT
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
                "NOMOR INDEX",
                _text_input(
                    value=item.num,
                    on_change=lambda v: PortfolioState.update_nav_field(idx, "num", v),
                ),
            ),
            _field_block(
                "MENU LABEL",
                _text_input(
                    value=item.label,
                    on_change=lambda v: PortfolioState.update_nav_field(
                        idx, "label", v
                    ),
                ),
            ),
            _field_block(
                "SUB-LABEL",
                _text_input(
                    value=item.sub,
                    on_change=lambda v: PortfolioState.update_nav_field(idx, "sub", v),
                ),
            ),
            _field_block(
                "ROUTE HREF",
                _text_input(
                    value=item.href,
                    on_change=lambda v: PortfolioState.update_nav_field(idx, "href", v),
                ),
            ),
            columns=rx.breakpoints(initial="1", sm="2", lg="4"),
            gap="14px",
            margin_top="16px",
        ),
        rx.box(
            _field_block(
                "DESKRIPSI DRAWER NAVIGASI",
                _text_input(
                    value=item.desc,
                    on_change=lambda v: PortfolioState.update_nav_field(idx, "desc", v),
                ),
                hint="Tampil di kartu menu layar penuh saat ikon Menu dibuka",
            ),
            margin_top="14px",
        ),
        padding="22px",
        background_color=COLORS["bg"],
        border=f"1px solid {COLORS['ink']}",
    )


def _tab_navigation() -> rx.Component:
    return rx.box(
        rx.flex(
            rx.box(
                rx.text("HUD NAVBAR & FULLSCREEN DRAWER", style=MONO_LABEL),
                rx.heading(
                    "Struktur Menu & Deskripsi Navigasi", size="6", margin_top="4px"
                ),
            ),
            interactive_button(
                "SIMPAN KONFIGURASI MENU",
                on_click=PortfolioState.save_site_config,
                style={
                    **MONO_LABEL,
                    "padding": "12px 20px",
                    "background_color": ACCENT,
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
            margin_bottom="22px",
        ),
        rx.flex(
            rx.foreach(PortfolioState.nav_items, _nav_item_row),
            direction="column",
            gap="14px",
        ),
    )


# TAB 04: HOME HERO, KINETIC STATEMENT & FOOTER CTA
def _tab_home_copy() -> rx.Component:
    cfg = PortfolioState.site_config
    return rx.box(
        rx.flex(
            rx.box(
                rx.text("LANDING PAGE & GLOBAL FOOTER", style=MONO_LABEL),
                rx.heading(
                    "Konten Home, Kinetic Typography & Footer",
                    size="6",
                    margin_top="4px",
                ),
            ),
            interactive_button(
                "SIMPAN KONTEN HOME & FOOTER",
                on_click=PortfolioState.save_site_config,
                style={
                    **MONO_LABEL,
                    "padding": "12px 20px",
                    "background_color": ACCENT,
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
            margin_bottom="22px",
        ),
        _section_card(
            "01 | HERO HEADLINE & STATUS",
            "Tipografi Pembuka Utama",
            rx.grid(
                _field_block(
                    "HERO KICKER (ROLE)",
                    _text_input(
                        value=cfg.hero_kicker,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "hero_kicker", v
                        ),
                    ),
                ),
                _field_block(
                    "HERO STATUS BADGE",
                    _text_input(
                        value=cfg.hero_status,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "hero_status", v
                        ),
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="18px",
            ),
            rx.grid(
                _field_block(
                    "HERO DISPLAY BARIS 1",
                    _text_input(
                        value=cfg.hero_line_1,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "hero_line_1", v
                        ),
                    ),
                ),
                _field_block(
                    "HERO DISPLAY BARIS 2",
                    _text_input(
                        value=cfg.hero_line_2,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "hero_line_2", v
                        ),
                    ),
                ),
                _field_block(
                    "HERO ACCENT WORD",
                    _text_input(
                        value=cfg.hero_accent_word,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "hero_accent_word", v
                        ),
                    ),
                    hint="Kata pada Hero yang diwarnai aksen",
                ),
                columns=rx.breakpoints(initial="1", md="3"),
                gap="18px",
                margin_top="18px",
            ),
        ),
        _section_card(
            "02 | MARQUEE TICKER",
            "Teks Berjalan di Case Inspector",
            _field_block(
                "MARQUEE TICKER TEXT",
                _text_input(
                    value=cfg.marquee_text,
                    on_change=lambda v: PortfolioState.update_site_field(
                        "marquee_text", v
                    ),
                ),
            ),
            margin_top="20px",
        ),
        _section_card(
            "03 | GLOBAL FOOTER CALL-TO-ACTION",
            "Penutup Halaman & Tombol Ajak Kolaborasi",
            rx.grid(
                _field_block(
                    "FOOTER CTA BUTTON LABEL",
                    _text_input(
                        value=cfg.footer_cta_label,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "footer_cta_label", v
                        ),
                    ),
                ),
                _field_block(
                    "FOOTER HEADING UTAMA",
                    _text_input(
                        value=cfg.footer_heading,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "footer_heading", v
                        ),
                    ),
                ),
                _field_block(
                    "FOOTER ACCENT WORD",
                    _text_input(
                        value=cfg.footer_accent,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "footer_accent", v
                        ),
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="18px",
            ),
            margin_top="20px",
        ),
        _skill_stack_admin_section(),
    )


def _skill_stack_admin_row(skill: SkillStackItem, idx: int) -> rx.Component:
    return rx.box(
        rx.box(
            rx.flex(
                rx.flex(
                    rx.text(
                        skill.index,
                        style={
                            **MONO_LABEL,
                            "color": ACCENT,
                            "font_weight": "700",
                            "min_width": "26px",
                        },
                    ),
                    rx.cond(
                        (idx % 2) == 0,
                        rx.text(
                            "↕ VERT",
                            style={
                                **MONO_LABEL,
                                "font_size": "0.62rem",
                                "opacity": "0.72",
                            },
                        ),
                        rx.text(
                            "↔ HORIZ",
                            style={
                                **MONO_LABEL,
                                "font_size": "0.62rem",
                                "color": ACCENT,
                            },
                        ),
                    ),
                    gap="10px",
                    align="center",
                ),
                rx.flex(
                    rx.el.button(
                        rx.el.span(
                            rx.cond(skill.accent, "ACCENT: ON", "ACCENT: OFF"),
                            class_name="skill-chamfer-btn-inner",
                            style={**MONO_LABEL, "padding": "5px 10px", "font_size": "0.64rem", "font_weight": "700"},
                        ),
                        type="button",
                        class_name=rx.cond(
                            skill.accent,
                            "skill-chamfer-btn is-accent",
                            "skill-chamfer-btn",
                        ),
                        on_click=PortfolioState.toggle_skill_accent(skill.id),
                    ),
                    rx.el.button(
                        rx.el.span(
                            rx.cond(skill.visible, "LIVE", "HIDDEN"),
                            class_name="skill-chamfer-btn-inner",
                            style={**MONO_LABEL, "padding": "5px 10px", "font_size": "0.64rem", "font_weight": "700"},
                        ),
                        type="button",
                        class_name=rx.cond(
                            skill.visible,
                            "skill-chamfer-btn is-solid",
                            "skill-chamfer-btn",
                        ),
                        on_click=PortfolioState.toggle_skill_visible(skill.id),
                    ),
                    rx.el.button(
                        rx.el.span(
                            "↑",
                            class_name="skill-chamfer-btn-inner",
                            style={**MONO_LABEL, "padding": "5px 9px", "font_size": "0.7rem", "font_weight": "700"},
                        ),
                        type="button",
                        class_name="skill-chamfer-btn",
                        on_click=PortfolioState.move_skill_item(idx, -1),
                    ),
                    rx.el.button(
                        rx.el.span(
                            "↓",
                            class_name="skill-chamfer-btn-inner",
                            style={**MONO_LABEL, "padding": "5px 9px", "font_size": "0.7rem", "font_weight": "700"},
                        ),
                        type="button",
                        class_name="skill-chamfer-btn",
                        on_click=PortfolioState.move_skill_item(idx, 1),
                    ),
                    rx.el.button(
                        rx.el.span(
                            "HAPUS",
                            class_name="skill-chamfer-btn-inner",
                            style={**MONO_LABEL, "padding": "5px 10px", "font_size": "0.64rem", "color": ACCENT, "font_weight": "700"},
                        ),
                        type="button",
                        class_name="skill-chamfer-btn",
                        on_click=PortfolioState.delete_skill_item(skill.id),
                    ),
                    wrap="wrap",
                    gap="8px",
                    align="center",
                ),
                justify="between",
                align="center",
                wrap="wrap",
                gap="10px",
                margin_bottom="12px",
            ),
            rx.grid(
                rx.box(
                    rx.text("SKILL (PIXEL)", style={**MONO_LABEL, "font_size": "0.62rem", "margin_bottom": "5px", "opacity": "0.72"}),
                    rx.el.input(
                        value=skill.name,
                        on_change=lambda v: PortfolioState.update_skill_item(skill.id, "name", v),
                        placeholder="PANDAS / PYTORCH",
                        style={
                            "width": "100%",
                            "padding": "9px 11px",
                            "border": f"1px solid {COLORS['border']}",
                            "background_color": COLORS["surface"],
                            "color": COLORS["ink"],
                            "font_family": "'IBM Plex Mono', monospace",
                            "font_size": "0.82rem",
                            "font_weight": "700",
                            "border_radius": "0px",
                        },
                    ),
                ),
                rx.box(
                    rx.text("KATEGORI", style={**MONO_LABEL, "font_size": "0.62rem", "margin_bottom": "5px", "opacity": "0.72"}),
                    rx.el.input(
                        value=skill.category,
                        on_change=lambda v: PortfolioState.update_skill_item(skill.id, "category", v),
                        placeholder="MACHINE LEARNING",
                        style={
                            "width": "100%",
                            "padding": "9px 11px",
                            "border": f"1px solid {COLORS['border']}",
                            "background_color": COLORS["surface"],
                            "color": COLORS["ink"],
                            "font_family": "'IBM Plex Mono', monospace",
                            "font_size": "0.78rem",
                            "border_radius": "0px",
                        },
                    ),
                ),
                rx.box(
                    rx.text("DETAIL SINGKAT", style={**MONO_LABEL, "font_size": "0.62rem", "margin_bottom": "5px", "opacity": "0.72"}),
                    rx.el.input(
                        value=skill.detail,
                        on_change=lambda v: PortfolioState.update_skill_item(skill.id, "detail", v),
                        placeholder="Pipelines · CV & Feature Ops",
                        style={
                            "width": "100%",
                            "padding": "9px 11px",
                            "border": f"1px solid {COLORS['border']}",
                            "background_color": COLORS["surface"],
                            "color": COLORS["ink"],
                            "font_family": "'IBM Plex Mono', monospace",
                            "font_size": "0.78rem",
                            "border_radius": "0px",
                        },
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="3"),
                gap="12px",
            ),
            class_name="skill-stage-admin-card-inner",
        ),
        class_name="skill-stage-admin-card",
        margin_bottom="12px",
        style={
            "--sk-border": rx.cond(skill.accent, ACCENT, COLORS["border"]),
        },
    )


def _skill_stack_admin_section() -> rx.Component:
    return rx.box(
        rx.box(
            rx.flex(
                rx.box(
                    rx.text(
                        "04B | NEURAL STACK · PIXEL SCROLLYTELLING",
                        style={**MONO_LABEL, "color": ACCENT, "font_weight": "700", "margin_bottom": "4px"},
                    ),
                    rx.text(
                        "Urutan ganjil/genap otomatis menentukan arah selang-seling vertikal & horizontal sebelum konvergensi jaringan neuron.",
                        style={"font_size": "0.84rem", "opacity": "0.76"},
                    ),
                ),
                rx.flex(
                    rx.el.button(
                        rx.el.span(
                            "SIMPAN PERUBAHAN",
                            class_name="skill-chamfer-btn-inner",
                            style={**MONO_LABEL, "padding": "8px 14px", "font_weight": "700"},
                        ),
                        type="button",
                        class_name="skill-chamfer-btn is-accent",
                        on_click=PortfolioState.save_skill_stack,
                    ),
                    rx.el.button(
                        rx.el.span(
                            "RESET DEFAULT",
                            class_name="skill-chamfer-btn-inner",
                            style={**MONO_LABEL, "padding": "8px 12px"},
                        ),
                        type="button",
                        class_name="skill-chamfer-btn",
                        on_click=PortfolioState.reset_skill_stack_defaults,
                    ),
                    wrap="wrap",
                    gap="10px",
                    align="center",
                ),
                justify="between",
                align="center",
                wrap="wrap",
                gap="14px",
                margin_bottom="18px",
            ),
            # Quick-add form
            rx.box(
                rx.box(
                    rx.text(
                        "TAMBAH SKILL BARU",
                        style={**MONO_LABEL, "font_weight": "700", "margin_bottom": "12px"},
                    ),
                    rx.grid(
                        rx.box(
                            rx.text("NAMA SKILL", style={**MONO_LABEL, "font_size": "0.62rem", "margin_bottom": "5px"}),
                            rx.el.input(
                                value=PortfolioState.skill_name,
                                on_change=lambda v: PortfolioState.set_skill_field("name", v),
                                placeholder="mis. DUCKDB / SEABORN / POLARS",
                                style={
                                    "width": "100%",
                                    "padding": "10px 12px",
                                    "border": f"1px solid {COLORS['ink']}",
                                    "background_color": COLORS["bg"],
                                    "color": COLORS["ink"],
                                    "font_family": "'IBM Plex Mono', monospace",
                                    "font_size": "0.82rem",
                                    "border_radius": "0px",
                                },
                            ),
                        ),
                        rx.box(
                            rx.text("KATEGORI", style={**MONO_LABEL, "font_size": "0.62rem", "margin_bottom": "5px"}),
                            rx.el.input(
                                value=PortfolioState.skill_category,
                                on_change=lambda v: PortfolioState.set_skill_field("category", v),
                                placeholder="DATA ENGINEERING",
                                style={
                                    "width": "100%",
                                    "padding": "10px 12px",
                                    "border": f"1px solid {COLORS['border']}",
                                    "background_color": COLORS["bg"],
                                    "color": COLORS["ink"],
                                    "font_family": "'IBM Plex Mono', monospace",
                                    "font_size": "0.82rem",
                                    "border_radius": "0px",
                                },
                            ),
                        ),
                        rx.box(
                            rx.text("RINGKASAN 1 BARIS", style={**MONO_LABEL, "font_size": "0.62rem", "margin_bottom": "5px"}),
                            rx.el.input(
                                value=PortfolioState.skill_detail,
                                on_change=lambda v: PortfolioState.set_skill_field("detail", v),
                                placeholder="Columnar OLAP · Parquet Analytics",
                                style={
                                    "width": "100%",
                                    "padding": "10px 12px",
                                    "border": f"1px solid {COLORS['border']}",
                                    "background_color": COLORS["bg"],
                                    "color": COLORS["ink"],
                                    "font_family": "'IBM Plex Mono', monospace",
                                    "font_size": "0.82rem",
                                    "border_radius": "0px",
                                },
                            ),
                        ),
                        columns=rx.breakpoints(initial="1", md="3"),
                        gap="12px",
                    ),
                    rx.flex(
                        rx.el.button(
                            rx.el.span(
                                rx.cond(
                                    PortfolioState.skill_accent,
                                    "WARNA PIXEL: ACCENT",
                                    "WARNA PIXEL: INK",
                                ),
                                class_name="skill-chamfer-btn-inner",
                                style={**MONO_LABEL, "padding": "8px 14px", "font_weight": "700"},
                            ),
                            type="button",
                            class_name=rx.cond(
                                PortfolioState.skill_accent,
                                "skill-chamfer-btn is-accent",
                                "skill-chamfer-btn",
                            ),
                            on_click=PortfolioState.toggle_skill_form_accent,
                        ),
                        rx.el.button(
                            rx.el.span(
                                "+ TAMBAH KE NEURAL STACK",
                                class_name="skill-chamfer-btn-inner",
                                style={**MONO_LABEL, "padding": "8px 16px", "font_weight": "700"},
                            ),
                            type="button",
                            class_name="skill-chamfer-btn is-solid",
                            on_click=PortfolioState.add_skill_item,
                        ),
                        wrap="wrap",
                        gap="10px",
                        margin_top="14px",
                        align="center",
                    ),
                    class_name="skill-stage-admin-card-inner",
                    style={"background": COLORS["surface"]},
                ),
                class_name="skill-stage-admin-card",
                margin_bottom="20px",
                style={"--sk-border": COLORS["ink"]},
            ),
            # Existing skill rows
            rx.foreach(
                PortfolioState.skill_stack,
                lambda sk, idx: _skill_stack_admin_row(sk, idx),
            ),
            class_name="skill-stage-admin-card-inner",
            padding="22px",
        ),
        class_name="skill-stage-admin-card",
        margin_top="24px",
        style={"--sk-border": COLORS["ink"]},
    )


# TAB 05: ABOUT NARRATIVE, PEDIGREE & CONTACT ENDPOINTS
def _pedigree_edit_card(ped: PedigreeItem, idx: int) -> rx.Component:
    return rx.box(
        rx.flex(
            rx.text(
                f"MILESTONE #{idx + 1}",
                style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"},
            ),
            interactive_button(
                "HAPUS",
                on_click=PortfolioState.delete_pedigree_item(ped.id),
                style={
                    **MONO_LABEL,
                    "padding": "5px 12px",
                    "border": f"1px solid {ACCENT}",
                    "color": ACCENT,
                    "background_color": "transparent",
                    "cursor": "pointer",
                    "border_radius": "0px",
                },
            ),
            justify="between",
            align="center",
            margin_bottom="12px",
        ),
        rx.grid(
            _field_block(
                "LABEL TAHUN | KATEGORI",
                _text_input(
                    value=ped.year,
                    on_change=lambda v: PortfolioState.update_pedigree_field(
                        idx, "year", v
                    ),
                ),
            ),
            _field_block(
                "JUDUL MILESTONE",
                _text_input(
                    value=ped.title,
                    on_change=lambda v: PortfolioState.update_pedigree_field(
                        idx, "title", v
                    ),
                ),
            ),
            columns=rx.breakpoints(initial="1", md="2"),
            gap="14px",
        ),
        rx.box(
            _field_block(
                "DESKRIPSI MILESTONE",
                _text_area(
                    value=ped.detail,
                    on_change=lambda v: PortfolioState.update_pedigree_field(
                        idx, "detail", v
                    ),
                    min_h="76px",
                ),
            ),
            margin_top="12px",
        ),
        padding="18px",
        background_color=COLORS["surface"],
        border=f"1px solid {COLORS['ink']}",
    )


def _capability_edit_card(cap: CapabilityItem, idx: int) -> rx.Component:
    return rx.box(
        rx.flex(
            rx.text(
                f"CAPABILITY #{cap.num} · {cap.title}",
                style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"},
            ),
            rx.flex(
                interactive_button(
                    "↑",
                    on_click=PortfolioState.move_capability_item(idx, -1),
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
                    on_click=PortfolioState.move_capability_item(idx, 1),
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
                    on_click=PortfolioState.delete_capability_item(cap.id),
                    style={
                        **MONO_LABEL,
                        "padding": "5px 12px",
                        "border": f"1px solid {ACCENT}",
                        "color": ACCENT,
                        "background_color": "transparent",
                        "cursor": "pointer",
                        "border_radius": "0px",
                    },
                ),
                gap="8px",
                align="center",
            ),
            justify="between",
            align="center",
            wrap="wrap",
            gap="10px",
            margin_bottom="14px",
        ),
        rx.grid(
            _field_block(
                "NOMOR (01, 02...)",
                _text_input(
                    value=cap.num,
                    on_change=lambda v: PortfolioState.update_capability_field(
                        idx, "num", v
                    ),
                ),
            ),
            _field_block(
                "DOMAIN TAG",
                _text_input(
                    value=cap.tag,
                    on_change=lambda v: PortfolioState.update_capability_field(
                        idx, "tag", v
                    ),
                    placeholder="DATA & ANALYTICS",
                ),
            ),
            _field_block(
                "JUDUL UTAMA",
                _text_input(
                    value=cap.title,
                    on_change=lambda v: PortfolioState.update_capability_field(
                        idx, "title", v
                    ),
                    placeholder="Statistical Modeling",
                ),
            ),
            _field_block(
                "SUB-JUDUL SERIF ITALIC",
                _text_input(
                    value=cap.italic_sub,
                    on_change=lambda v: PortfolioState.update_capability_field(
                        idx, "italic_sub", v
                    ),
                    placeholder="Inference & Telemetry",
                ),
            ),
            columns=rx.breakpoints(initial="1", sm="2", lg="4"),
            gap="14px",
        ),
        rx.box(
            _field_block(
                "DAFTAR KEAHLIAN / BULLETS (1 BARIS PER ITEM)",
                _text_area(
                    value=cap.bullets.join("\n"),
                    on_change=lambda v: PortfolioState.update_capability_bullets(
                        idx, v
                    ),
                    min_h="104px",
                ),
            ),
            margin_top="14px",
        ),
        padding="20px",
        background_color=COLORS["surface"],
        border=f"1px solid {COLORS['ink']}",
    )


def _tab_about_contact() -> rx.Component:
    cfg = PortfolioState.site_config
    return rx.box(
        rx.flex(
            rx.box(
                rx.text("PROFILE STORYTELLING & DIRECT CHANNELS", style=MONO_LABEL),
                rx.heading(
                    "Halaman About, Pedigree & Kontak", size="6", margin_top="4px"
                ),
            ),
            interactive_button(
                "SIMPAN ABOUT & KONTAK",
                on_click=PortfolioState.save_site_config,
                style={
                    **MONO_LABEL,
                    "padding": "12px 20px",
                    "background_color": ACCENT,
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
            margin_bottom="22px",
        ),
        _section_card(
            "01 | ABOUT NARRATIVE",
            "Headline & Paragraf Profil",
            rx.grid(
                _field_block(
                    "ABOUT HEADLINE BARIS 1",
                    _text_input(
                        value=cfg.about_headline_1,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "about_headline_1", v
                        ),
                    ),
                ),
                _field_block(
                    "ABOUT HEADLINE BARIS 2",
                    _text_input(
                        value=cfg.about_headline_2,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "about_headline_2", v
                        ),
                    ),
                ),
                _field_block(
                    "ABOUT ACCENT WORD",
                    _text_input(
                        value=cfg.about_accent_word,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "about_accent_word", v
                        ),
                    ),
                    hint="Kata pada headline About yang diberi warna aksen",
                ),
                columns=rx.breakpoints(initial="1", md="3"),
                gap="18px",
            ),
            rx.grid(
                _field_block(
                    "PARAGRAF PROFIL 1",
                    _text_area(
                        value=cfg.about_p1,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "about_p1", v
                        ),
                        min_h="120px",
                    ),
                ),
                _field_block(
                    "PARAGRAF PROFIL 2",
                    _text_area(
                        value=cfg.about_p2,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "about_p2", v
                        ),
                        min_h="120px",
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="18px",
                margin_top="18px",
            ),
        ),
        _section_card(
            "02 | ABOUT PEDIGREE TIMELINE",
            "Rekam Jejak & Milestone Halaman About",
            rx.box(
                rx.text(
                    "TAMBAH MILESTONE BARU",
                    style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"},
                ),
                rx.grid(
                    _field_block(
                        "LABEL TAHUN | KATEGORI",
                        _text_input(
                            value=PortfolioState.ped_year,
                            on_change=lambda v: PortfolioState.set_ped_field("year", v),
                            placeholder="2026 | RESEARCH",
                        ),
                    ),
                    _field_block(
                        "JUDUL MILESTONE",
                        _text_input(
                            value=PortfolioState.ped_title,
                            on_change=lambda v: PortfolioState.set_ped_field(
                                "title", v
                            ),
                        ),
                    ),
                    columns=rx.breakpoints(initial="1", md="2"),
                    gap="14px",
                    margin_top="12px",
                ),
                rx.box(
                    _field_block(
                        "DESKRIPSI SINGKAT",
                        _text_area(
                            value=PortfolioState.ped_detail,
                            on_change=lambda v: PortfolioState.set_ped_field(
                                "detail", v
                            ),
                            min_h="76px",
                        ),
                    ),
                    margin_top="12px",
                ),
                interactive_button(
                    "+ TAMBAH MILESTONE",
                    on_click=PortfolioState.add_pedigree_item,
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
                padding="20px",
                background_color=COLORS["surface"],
                border=f"1px solid {COLORS['ink']}",
            ),
            rx.flex(
                rx.foreach(PortfolioState.pedigree_items, _pedigree_edit_card),
                direction="column",
                gap="14px",
                margin_top="18px",
            ),
            margin_top="20px",
        ),
        _section_card(
            "03 | TECHNICAL CAPABILITIES (ABOUT CARDS)",
            "Kartu Kapabilitas Teknis Halaman About",
            rx.flex(
                rx.text(
                    "Kelola 3 kartu kapabilitas utama yang tampil di bagian bawah halaman /about.",
                    font_size="0.88rem",
                    color=COLORS["muted"],
                ),
                interactive_button(
                    "+ TAMBAH KARTU CAPABILITY",
                    on_click=PortfolioState.add_capability_item,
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
                gap="12px",
                margin_bottom="18px",
            ),
            rx.flex(
                rx.foreach(PortfolioState.capabilities, _capability_edit_card),
                direction="column",
                gap="16px",
            ),
            margin_top="20px",
        ),
        _section_card(
            "04 | CONTACT PAGE & SOCIAL ENDPOINTS",
            "Teks Halaman Kontak, Email & 5 Tautan Sosial Media",
            rx.grid(
                _field_block(
                    "CONTACT HEADLINE",
                    _text_input(
                        value=cfg.contact_headline,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "contact_headline", v
                        ),
                    ),
                ),
                _field_block(
                    "AVAILABILITY BADGE",
                    _text_input(
                        value=cfg.availability_badge,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "availability_badge", v
                        ),
                    ),
                    hint="Satu sumber untuk /contact & status curtain navbar",
                ),
                _field_block(
                    "CONTACT ACCENT WORD",
                    _text_input(
                        value=cfg.contact_accent_word,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "contact_accent_word", v
                        ),
                    ),
                    hint="Kata pada headline Contact yang diberi warna aksen",
                ),
                columns=rx.breakpoints(initial="1", md="3"),
                gap="18px",
            ),
            rx.box(
                _field_block(
                    "CONTACT INTRO PARAGRAPH",
                    _text_area(
                        value=cfg.contact_intro,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "contact_intro", v
                        ),
                        min_h="88px",
                    ),
                ),
                margin_top="16px",
            ),
            rx.box(
                _field_block(
                    "EMAIL ADDRESS",
                    _text_input(
                        value=cfg.email_address,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "email_address", v
                        ),
                    ),
                    hint="Kosongkan URL sosial media di bawah jika ingin menyembunyikan tombolnya di HUD curtain dan halaman Contact.",
                ),
                margin_top="16px",
            ),
            rx.grid(
                _field_block(
                    "SOCIAL 01 | GITHUB LABEL",
                    _text_input(
                        value=cfg.github_handle,
                        placeholder="GITHUB | MADZAMM",
                        on_change=lambda v: PortfolioState.update_site_field(
                            "github_handle", v
                        ),
                    ),
                ),
                _field_block(
                    "SOCIAL 01 | GITHUB URL",
                    _text_input(
                        value=cfg.github_url,
                        placeholder="https://github.com/...",
                        on_change=lambda v: PortfolioState.update_site_field(
                            "github_url", v
                        ),
                    ),
                ),
                _field_block(
                    "SOCIAL 02 | LINKEDIN LABEL",
                    _text_input(
                        value=cfg.linkedin_handle,
                        placeholder="LINKEDIN | MADZAMM",
                        on_change=lambda v: PortfolioState.update_site_field(
                            "linkedin_handle", v
                        ),
                    ),
                ),
                _field_block(
                    "SOCIAL 02 | LINKEDIN URL",
                    _text_input(
                        value=cfg.linkedin_url,
                        placeholder="https://linkedin.com/in/...",
                        on_change=lambda v: PortfolioState.update_site_field(
                            "linkedin_url", v
                        ),
                    ),
                ),
                _field_block(
                    "SOCIAL 03 | KAGGLE LABEL",
                    _text_input(
                        value=cfg.kaggle_handle,
                        placeholder="KAGGLE | MADZAMM",
                        on_change=lambda v: PortfolioState.update_site_field(
                            "kaggle_handle", v
                        ),
                    ),
                ),
                _field_block(
                    "SOCIAL 03 | KAGGLE URL",
                    _text_input(
                        value=cfg.kaggle_url,
                        placeholder="https://www.kaggle.com/...",
                        on_change=lambda v: PortfolioState.update_site_field(
                            "kaggle_url", v
                        ),
                    ),
                ),
                _field_block(
                    "SOCIAL 04 | HUGGING FACE LABEL",
                    _text_input(
                        value=cfg.huggingface_handle,
                        placeholder="HUGGING FACE | MADZAMM",
                        on_change=lambda v: PortfolioState.update_site_field(
                            "huggingface_handle", v
                        ),
                    ),
                ),
                _field_block(
                    "SOCIAL 04 | HUGGING FACE URL",
                    _text_input(
                        value=cfg.huggingface_url,
                        placeholder="https://huggingface.co/...",
                        on_change=lambda v: PortfolioState.update_site_field(
                            "huggingface_url", v
                        ),
                    ),
                ),
                _field_block(
                    "SOCIAL 05 | INSTAGRAM LABEL",
                    _text_input(
                        value=cfg.instagram_handle,
                        placeholder="INSTAGRAM | @username",
                        on_change=lambda v: PortfolioState.update_site_field(
                            "instagram_handle", v
                        ),
                    ),
                ),
                _field_block(
                    "SOCIAL 05 | INSTAGRAM URL",
                    _text_input(
                        value=cfg.instagram_url,
                        placeholder="https://instagram.com/...",
                        on_change=lambda v: PortfolioState.update_site_field(
                            "instagram_url", v
                        ),
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="18px",
                margin_top="16px",
            ),
            margin_top="20px",
        ),
    )


# TAB 06: CURRICULUM VITAE & CREDENTIALS
def _cv_entry_edit_card(item: CvEntryItem, idx: int, entry_group: str) -> rx.Component:
    delete_handler = (
        PortfolioState.delete_cv_project(item.id)
        if entry_group == "project"
        else PortfolioState.delete_cv_education(item.id)
    )
    return rx.box(
        rx.flex(
            rx.text(
                f"{item.period} · {item.role}",
                style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"},
            ),
            interactive_button(
                "HAPUS",
                on_click=delete_handler,
                style={
                    **MONO_LABEL,
                    "padding": "5px 11px",
                    "border": f"1px solid {ACCENT}",
                    "color": ACCENT,
                    "background_color": "transparent",
                    "cursor": "pointer",
                    "border_radius": "0px",
                },
            ),
            justify="between",
            align="center",
            wrap="wrap",
            gap="10px",
            margin_bottom="12px",
        ),
        rx.grid(
            _field_block(
                "PERIODE",
                _text_input(
                    value=item.period,
                    on_change=lambda v: PortfolioState.update_cv_item_field(
                        entry_group, idx, "period", v
                    ),
                ),
            ),
            _field_block(
                "PERAN / GELAR",
                _text_input(
                    value=item.role,
                    on_change=lambda v: PortfolioState.update_cv_item_field(
                        entry_group, idx, "role", v
                    ),
                ),
            ),
            columns=rx.breakpoints(initial="1", md="2"),
            gap="12px",
        ),
        rx.box(
            _field_block(
                "INSTITUSI / TECH STACK",
                _text_input(
                    value=item.organization,
                    on_change=lambda v: PortfolioState.update_cv_item_field(
                        entry_group, idx, "organization", v
                    ),
                ),
            ),
            margin_top="12px",
        ),
        rx.box(
            _field_block(
                "POIN PENCAPAIAN (1 BARIS PER POIN)",
                _text_area(
                    value=item.bullets.join("\n"),
                    on_change=lambda v: PortfolioState.update_cv_item_bullets(
                        entry_group, idx, v
                    ),
                    min_h="92px",
                ),
            ),
            margin_top="12px",
        ),
        padding="18px",
        background_color=COLORS["surface"],
        border=f"1px solid {COLORS['ink']}",
    )


def _tab_cv() -> rx.Component:
    cfg = PortfolioState.site_config
    return rx.box(
        rx.flex(
            rx.box(
                rx.text("CURRICULUM VITAE DOCUMENT MANAGER", style=MONO_LABEL),
                rx.heading(
                    "Identitas CV, Ringkasan & Riwayat", size="6", margin_top="4px"
                ),
            ),
            interactive_button(
                "SIMPAN DOKUMEN CV",
                on_click=PortfolioState.save_site_config,
                style={
                    **MONO_LABEL,
                    "padding": "12px 20px",
                    "background_color": ACCENT,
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
            margin_bottom="22px",
        ),
        _section_card(
            "01 | CV HEADER & TECHNICAL STACKS",
            "Informasi Pribadi & Keahlian Utama",
            rx.grid(
                _field_block(
                    "CV EDITION LABEL",
                    _text_input(
                        value=cfg.cv_edition,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "cv_edition", v
                        ),
                    ),
                ),
                _field_block(
                    "CV FULL NAME",
                    _text_input(
                        value=cfg.cv_full_name,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "cv_full_name", v
                        ),
                    ),
                ),
                _field_block(
                    "CV SUBTITLE / TAGLINE",
                    _text_input(
                        value=cfg.cv_subtitle,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "cv_subtitle", v
                        ),
                    ),
                ),
                _field_block(
                    "CV LOCATION",
                    _text_input(
                        value=cfg.cv_location,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "cv_location", v
                        ),
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="18px",
            ),
            rx.box(
                _field_block(
                    "EXECUTIVE SUMMARY (CV)",
                    _text_area(
                        value=cfg.cv_summary,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "cv_summary", v
                        ),
                        min_h="112px",
                    ),
                ),
                margin_top="18px",
            ),
            rx.grid(
                _field_block(
                    "DATA & ANALYTICS STACK",
                    _text_area(
                        value=cfg.cv_stack_data,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "cv_stack_data", v
                        ),
                        min_h="84px",
                    ),
                ),
                _field_block(
                    "WEB & INFRASTRUCTURE STACK",
                    _text_area(
                        value=cfg.cv_stack_web,
                        on_change=lambda v: PortfolioState.update_site_field(
                            "cv_stack_web", v
                        ),
                        min_h="84px",
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="18px",
                margin_top="18px",
            ),
        ),
        _section_card(
            "02 | TAMBAH ENTRI CV BARU",
            "Tambahkan Pengalaman Projek atau Pendidikan",
            rx.grid(
                _field_block(
                    "TIPE ENTRI",
                    _select_input(
                        ["project", "education"],
                        value=PortfolioState.cv_entry_type,
                        on_change=lambda v: PortfolioState.set_cv_entry_field(
                            "entry_type", v
                        ),
                    ),
                ),
                _field_block(
                    "PERIODE / TAHUN",
                    _text_input(
                        value=PortfolioState.cv_period,
                        on_change=lambda v: PortfolioState.set_cv_entry_field(
                            "period", v
                        ),
                        placeholder="2026 atau GRADUATED",
                    ),
                ),
                _field_block(
                    "PERAN / GELAR / JUDUL PROJEK",
                    _text_input(
                        value=PortfolioState.cv_role,
                        on_change=lambda v: PortfolioState.set_cv_entry_field(
                            "role", v
                        ),
                    ),
                ),
                _field_block(
                    "INSTITUSI / TECH STACK",
                    _text_input(
                        value=PortfolioState.cv_org,
                        on_change=lambda v: PortfolioState.set_cv_entry_field("org", v),
                    ),
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                gap="16px",
            ),
            rx.box(
                _field_block(
                    "POIN PENCAPAIAN (1 BARIS PER POIN)",
                    _text_area(
                        value=PortfolioState.cv_bullets_raw,
                        on_change=lambda v: PortfolioState.set_cv_entry_field(
                            "bullets_raw", v
                        ),
                        min_h="96px",
                    ),
                ),
                margin_top="16px",
            ),
            interactive_button(
                "+ TAMBAHKAN KE CV",
                on_click=PortfolioState.add_cv_entry,
                style={
                    **MONO_LABEL,
                    "margin_top": "16px",
                    "padding": "11px 18px",
                    "background_color": COLORS["ink"],
                    "color": COLORS["bg"],
                    "border": f"1px solid {COLORS['ink']}",
                    "border_radius": "0px",
                    "cursor": "pointer",
                },
            ),
            margin_top="20px",
        ),
        _section_card(
            "03 | EDIT ENTRI PROJEK CV",
            "Daftar Projek di Dokumen CV",
            rx.flex(
                rx.foreach(
                    PortfolioState.cv_projects,
                    lambda item, idx: _cv_entry_edit_card(item, idx, "project"),
                ),
                direction="column",
                gap="14px",
            ),
            margin_top="20px",
        ),
        _section_card(
            "04 | EDIT ENTRI PENDIDIKAN & SERTIFIKASI CV",
            "Daftar Riwayat Akademik & Kredensial",
            rx.flex(
                rx.foreach(
                    PortfolioState.cv_education,
                    lambda item, idx: _cv_entry_edit_card(item, idx, "education"),
                ),
                direction="column",
                gap="14px",
            ),
            margin_top="20px",
        ),
    )


# TAB 07: INBOX & SYSTEM SECURITY
def _message_card(msg: ContactMessageItem) -> rx.Component:
    return rx.box(
        rx.flex(
            rx.flex(
                rx.text(
                    rx.cond(msg.read, "READ", "● NEW BRIEF"),
                    style={
                        **MONO_LABEL,
                        "color": rx.cond(msg.read, COLORS["muted"], ACCENT),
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
                        "padding": "6px 11px",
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
                        "padding": "6px 11px",
                        "border": f"1px solid {ACCENT}",
                        "background_color": "transparent",
                        "color": ACCENT,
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
            font_size="0.95rem",
        ),
        padding="22px",
        background_color=COLORS["bg"],
        border=f"1px solid {COLORS['ink']}",
    )


def _tab_inbox_system() -> rx.Component:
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
                padding="28px",
                border=f"1px solid {COLORS['ink']}",
                background_color=COLORS["bg"],
            ),
            rx.flex(
                rx.foreach(PortfolioState.contact_messages, _message_card),
                direction="column",
                gap="14px",
            ),
        ),
        rx.grid(
            rx.box(
                rx.text("AUTHENTICATION CREDENTIALS", style=MONO_LABEL),
                rx.heading("Ubah Passcode Admin", size="5", margin_top="6px"),
                rx.box(
                    _field_block(
                        "PASSCODE BARU (MIN. 6 KARAKTER)",
                        _text_input(
                            value=PortfolioState.admin_new_passcode,
                            on_change=PortfolioState.set_admin_new_passcode,
                            placeholder="Masukkan passcode baru...",
                            input_type="password",
                        ),
                    ),
                    margin_top="16px",
                ),
                interactive_button(
                    "PERBARUI PASSCODE",
                    on_click=PortfolioState.update_admin_passcode,
                    style={
                        **MONO_LABEL,
                        "margin_top": "16px",
                        "padding": "11px 18px",
                        "background_color": COLORS["ink"],
                        "color": COLORS["bg"],
                        "border": f"1px solid {COLORS['ink']}",
                        "border_radius": "0px",
                        "cursor": "pointer",
                    },
                ),
                padding="26px",
                background_color=COLORS["bg"],
                border=f"1px solid {COLORS['ink']}",
            ),
            rx.box(
                rx.text("STORAGE & RECOVERY", style=MONO_LABEL),
                rx.heading("Reset Konten ke Bawaan", size="5", margin_top="6px"),
                rx.text(
                    "Mengembalikan konfigurasi halaman, warna, menu navigasi, dan daftar projek ke bawaan "
                    "(pesan inbox dan passcode tetap dipertahankan).",
                    color=COLORS["muted"],
                    font_size="0.92rem",
                    line_height="1.65",
                    margin_top="10px",
                ),
                interactive_button(
                    "RESTORE FACTORY CONTENT",
                    on_click=PortfolioState.reset_all_cms,
                    style={
                        **MONO_LABEL,
                        "margin_top": "20px",
                        "padding": "11px 18px",
                        "background_color": "transparent",
                        "color": ACCENT,
                        "border": f"1px solid {ACCENT}",
                        "border_radius": "0px",
                        "cursor": "pointer",
                        "font_weight": "700",
                    },
                ),
                padding="26px",
                background_color=COLORS["bg"],
                border=f"1px solid {COLORS['ink']}",
            ),
            columns=rx.breakpoints(initial="1", md="2"),
            gap="20px",
            margin_top="28px",
        ),
    )


# WORKSPACE SHELL
def _admin_workspace() -> rx.Component:
    return rx.box(
        # Continuous unbroken PCB circuit with glowing accent nodes
        page_circuit_overlay(accent_color=ACCENT),
        # Sticky Top Console Header
        rx.box(
            rx.flex(
                rx.flex(
                    rx.text(
                        "CMS STUDIO | PORTFOLIO MANAGER",
                        style={
                            **MONO_LABEL,
                            "color": ACCENT,
                            "font_weight": "700",
                        },
                    ),
                    rx.text("JSON SYNC: ACTIVE", style=MONO_LABEL),
                    gap="14px",
                    align="center",
                    wrap="wrap",
                ),
                rx.flex(
                    rx.box(
                        rx.el.button(
                            "◐ LIGHT / DARK",
                            type="button",
                            on_click=rx.call_script(THEME_TOGGLE_SCRIPT),
                            class_name="proj-cf-in admin-util-btn",
                            style={
                                **MONO_LABEL,
                                "padding": "8px 13px",
                                "background_color": COLORS["surface"],
                                "color": COLORS["ink"],
                                "font_weight": "700",
                            },
                        ),
                        class_name="proj-cf admin-util-cf",
                    ),
                    rolling_link(
                        "VIEW LIVE SITE ↗",
                        href="/",
                        is_external=False,
                        hover_color=ACCENT,
                        style={
                            **MONO_LABEL,
                            "color": COLORS["ink"],
                            "font_weight": "700",
                        },
                    ),
                    rx.box(
                        rx.el.button(
                            "LOCK SESSION",
                            type="button",
                            on_click=PortfolioState.admin_logout,
                            class_name="proj-cf-in admin-util-btn",
                            style={
                                **MONO_LABEL,
                                "padding": "8px 15px",
                                "background_color": COLORS["ink"],
                                "color": COLORS["bg"],
                                "font_weight": "700",
                            },
                        ),
                        class_name="proj-cf admin-util-cf is-solid",
                    ),
                    gap="14px",
                    align="center",
                    wrap="wrap",
                ),
                justify="between",
                align="center",
                wrap="wrap",
                gap="14px",
                style=CONTAINER_STYLE,
                padding_y="14px",
            ),
            class_name="admin-sticky-bar",
            border_bottom=f"1px solid {COLORS['ink']}",
            position="sticky",
            top="0",
            z_index="40",
        ),
        # Content layer omits z-index so fixed pixel hero canvas (z=15) stays visible
        rx.box(
            # Compact CMS Pixel Header aligned with Home / Projects / About / Contact
            rx.box(
                rx.flex(
                    rx.text("PORTFOLIO CMS · 7 MODULES", style=MONO_LABEL),
                    rx.text(
                        "LIVE JSON PERSISTENCE",
                        style={**MONO_LABEL, "color": ACCENT, "font_weight": "700"},
                    ),
                    justify="between",
                    align="center",
                    wrap="wrap",
                    gap="10px",
                ),
                rx.heading(
                    "CMS Studio — Portfolio Manager",
                    as_="h1",
                    class_name="sr-only",
                ),
                rx.box(
                    jumbo_pixel_hero(
                        lines=["CMS STUDIO"],
                        accent_word="STUDIO",
                        accent_color=ACCENT,
                        sub=4,
                        max_height_px=150,
                    ),
                    margin_top="12px",
                ),
                padding_bottom="clamp(14px, 2vh, 22px)",
                margin_bottom="24px",
                border_bottom=f"1px solid {COLORS['border']}",
                custom_attrs={"data-hero-circuit-host": "true"},
            ),
            # Toast Notification Banner
            rx.cond(
                PortfolioState.admin_toast != "",
                rx.box(
                    rx.box(
                        rx.text(
                            f"● {PortfolioState.admin_toast}",
                            style={
                                **MONO_LABEL,
                                "color": ACCENT,
                                "font_weight": "700",
                            },
                        ),
                        class_name="proj-cf-in",
                        padding="14px 18px",
                    ),
                    class_name="proj-cf admin-toast-cf",
                    margin_bottom="22px",
                ),
            ),
            # 7-Module Navigation Bar
            rx.flex(
                _admin_tab_button("01 | IDENTITY & THEME", "identity"),
                _admin_tab_button("02 | PROJECTS & HONORS", "projects"),
                _admin_tab_button("03 | NAVIGATION", "navigation"),
                _admin_tab_button("04 | HOME, SKILLS & FOOTER", "home"),
                _admin_tab_button("05 | ABOUT & CONTACT", "about_contact"),
                _admin_tab_button("06 | CV & CREDENTIALS", "cv"),
                _admin_tab_button(
                    f"07 | INBOX ({PortfolioState.unread_messages_count}) & SYSTEM",
                    "inbox_system",
                ),
                wrap="wrap",
                gap="10px",
                padding_bottom="22px",
                border_bottom=f"1px solid {COLORS['border']}",
                margin_bottom="28px",
            ),
            # Active Tab Router
            rx.cond(
                PortfolioState.admin_active_tab == "identity",
                _tab_identity_theme(),
                rx.cond(
                    PortfolioState.admin_active_tab == "navigation",
                    _tab_navigation(),
                    rx.cond(
                        PortfolioState.admin_active_tab == "home",
                        _tab_home_copy(),
                        rx.cond(
                            PortfolioState.admin_active_tab == "about_contact",
                            _tab_about_contact(),
                            rx.cond(
                                PortfolioState.admin_active_tab == "cv",
                                _tab_cv(),
                                rx.cond(
                                    PortfolioState.admin_active_tab == "inbox_system",
                                    _tab_inbox_system(),
                                    _tab_projects(),
                                ),
                            ),
                        ),
                    ),
                ),
            ),
            position="relative",
            padding_y="clamp(28px, 4.5vh, 44px)",
            style=CONTAINER_STYLE,
        ),
        min_height="100dvh",
        position="relative",
        overflow="clip",
        background_color="var(--theme-bg, #F4F3EF)",
        color=COLORS["ink"],
        custom_attrs={"data-page-circuit-host": "true"},
    )


def admin_page() -> rx.Component:
    return rx.fragment(
        smooth_scroll(
            rx.cond(
                PortfolioState.admin_authenticated,
                _admin_workspace(),
                _admin_login_gate(),
            )
        ),
        rx.cond(
            PortfolioState.admin_authenticated,
            _blueprint_editor_modal(),
        ),
    )
