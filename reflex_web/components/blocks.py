from typing import Any
import reflex as rx
from reflex_web.state import PortfolioState
from reflex_web.styles import COLORS, MONO_LABEL
from reflex_web.components.motion import interactive_button

cfg = PortfolioState.site_config


def kpi_tile(
    label: str,
    value: rx.Var | str,
    sub: str,
    accent: bool = False,
) -> rx.Component:
    return rx.box(
        rx.text(label, style=MONO_LABEL),
        rx.heading(
            value,
            size="7",
            letter_spacing="-0.03em",
            color=cfg.accent_color if accent else COLORS["ink"],
            margin_top="10px",
        ),
        rx.text(
            sub,
            font_size="0.82rem",
            color=COLORS["muted"],
            margin_top="6px",
        ),
        padding="22px",
        background_color=COLORS["surface"],
        border=f"1px solid {COLORS['ink']}",
        border_radius="0px",
    )


def filter_chip(
    label: str,
    active: rx.Var | bool,
    on_click: Any,
    accent: bool = False,
) -> rx.Component:
    active_bg = cfg.accent_color if accent else COLORS["ink"]
    return interactive_button(
        label,
        on_click=on_click,
        style={
            **MONO_LABEL,
            "padding": "7px 12px",
            "cursor": "pointer",
            "background_color": rx.cond(active, active_bg, "transparent"),
            "color": rx.cond(active, COLORS["bg"], COLORS["ink"]),
            "border": f"1px solid {COLORS['ink']}",
            "border_radius": "0px",
        },
    )
