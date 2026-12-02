# import reflex as rx
# from reflex_web.styles import COLORS, GRAIN_OVERLAY
# from reflex_web.components.motion import (
#     cursor_heat_trail,
#     hud_navbar,
#     pixel_preloader,
# )

# PAGE_META = {
#     "/": ("01", "HOME"),
#     "/projects": ("02", "PROJECTS"),
#     "/about": ("03", "ABOUT"),
#     "/cv": ("04", "CV"),
#     "/contact": ("05", "CONTACT"),
# }


# def navbar(current_path: str) -> rx.Component:
#     page_index, page_title = PAGE_META.get(current_path, ("01", "HOME"))
#     return rx.fragment(
#         pixel_preloader(accent_color=COLORS["accent"]),
#         rx.box(style=GRAIN_OVERLAY),
#         cursor_heat_trail(accent_color=COLORS["accent"]),
#         hud_navbar(
#             page_index=page_index,
#             page_title=page_title,
#             accent_color=COLORS["accent"],
#         ),
#     )
#
#
# import reflex as rx
# from reflex_web.components.motion import hud_navbar, pixel_preloader, cursor_heat_trail
# from reflex_web.state import PortfolioState


# def navbar(active_path: str = "/") -> rx.Component:
#     return hud_navbar(
#         active_path=active_path,
#         items=PortfolioState.visible_nav_items,
#         brand_name=PortfolioState.site_config.brand_name,
#         location_code=PortfolioState.site_config.location_code,
#         cta_label=PortfolioState.site_config.nav_cta_label,
#         cta_href=PortfolioState.site_config.nav_cta_href,
#     )
#
#
import reflex as rx
from reflex_web.styles import COLORS, GRAIN_OVERLAY
from reflex_web.components.motion import (
    cursor_heat_trail,
    hud_navbar,
    pixel_preloader,
)
from reflex_web.state import PortfolioState


def navbar(active_path: str = "/") -> rx.Component:
    return rx.fragment(
        pixel_preloader(accent_color=COLORS["accent"]),
        rx.box(style=GRAIN_OVERLAY),
        cursor_heat_trail(accent_color=COLORS["accent"]),
        hud_navbar(
            active_path=active_path,
            items=PortfolioState.visible_nav_items,
            brand_name=PortfolioState.site_config.brand_name,
            location_code=PortfolioState.site_config.location_code,
            cta_label=PortfolioState.site_config.nav_cta_label,
            cta_href=PortfolioState.site_config.nav_cta_href,
            accent_color=COLORS["accent"],
        ),
    )
