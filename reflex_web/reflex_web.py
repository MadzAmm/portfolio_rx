# import reflex as rx
# from reflex_web.styles import BASE_STYLE
# from reflex_web.pages.home import home_page
# from reflex_web.pages.projects import projects_page
# from reflex_web.pages.about import about_page
# from reflex_web.pages.cv import cv_page
# from reflex_web.pages.contact import contact_page

# FONT_STYLESHEETS = [
#     "https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap"
# ]

# app = rx.App(
#     style=BASE_STYLE,
#     stylesheets=FONT_STYLESHEETS,
# )

# app.add_page(home_page, route="/", title="Muhammad — Portfolio")
# app.add_page(projects_page, route="/projects", title="Projects — Muhammad")
# app.add_page(about_page, route="/about", title="About — Muhammad")
# app.add_page(cv_page, route="/cv", title="Curriculum Vitae — Muhammad")
# app.add_page(contact_page, route="/contact", title="Contact — Muhammad")
#
#
import reflex as rx
from reflex_web.styles import BASE_STYLE
from reflex_web.state import PortfolioState
from reflex_web.pages.home import index
from reflex_web.pages.projects import projects_page
from reflex_web.pages.mbg_dashboard import mbg_dashboard_page
from reflex_web.pages.about import about_page
from reflex_web.pages.cv import cv_page
from reflex_web.pages.contact import contact_page
from reflex_web.pages.admin import admin_page

FONT_STYLESHEETS = [
    "https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap"
]
app = rx.App(
    style=BASE_STYLE,
    stylesheets=FONT_STYLESHEETS,
)

app.add_page(
    index,
    route="/",
    title="Muhammad — Data Analyst & Full-Stack Python Engineer",
    on_load=PortfolioState.sync_cms_from_disk,
)
app.add_page(
    projects_page,
    route="/projects",
    title="Projects & Audits — Muhammad",
    on_load=PortfolioState.sync_cms_from_disk,
)
app.add_page(
    mbg_dashboard_page,
    route="/projects/mbg-telemetry",
    title="MBG 2026 Distribution & Waste Telemetry — Interactive XY Dashboard",
    on_load=PortfolioState.sync_cms_from_disk,
)
app.add_page(
    about_page,
    route="/about",
    title="About & Method — Muhammad",
    on_load=PortfolioState.sync_cms_from_disk,
)
app.add_page(
    cv_page,
    route="/cv",
    title="Curriculum Vitae — Muhammad",
    on_load=PortfolioState.sync_cms_from_disk,
)
app.add_page(
    contact_page,
    route="/contact",
    title="Contact — Muhammad",
    on_load=PortfolioState.sync_cms_from_disk,
)
app.add_page(
    admin_page,
    route="/admin",
    title="CMS Console — Muhammad",
    on_load=PortfolioState.sync_cms_from_disk,
)
