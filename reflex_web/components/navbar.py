import reflex as rx
from reflex_web.styles import GRAIN_OVERLAY
from reflex_web.components.motion import (
    cursor_heat_trail,
    hud_navbar,
    pixel_preloader,
)
from reflex_web.state import PortfolioState


def navbar(active_path: str = "/") -> rx.Component:
    cfg = PortfolioState.site_config
    return rx.fragment(
        rx.cond(
            cfg.enable_preloader,
            pixel_preloader(accent_color=cfg.accent_color),
        ),
        rx.box(style=GRAIN_OVERLAY),
        rx.cond(
            cfg.enable_cursor_trail,
            cursor_heat_trail(accent_color=cfg.accent_color),
        ),
        hud_navbar(
            active_path=active_path,
            items=PortfolioState.visible_nav_items,
            brand_name=PortfolioState.site_config.brand_name,
            location_code=PortfolioState.site_config.location_code,
            cta_label=PortfolioState.site_config.nav_cta_label,
            cta_href=PortfolioState.site_config.nav_cta_href,
            accent_color=cfg.accent_color,
            social_links=PortfolioState.social_links,
            status_text=cfg.availability_badge,
        ),
    )
