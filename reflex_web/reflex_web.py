import reflex as rx
from reflex_web.styles import BASE_STYLE, THEME_INIT_SCRIPT, UNIVERSAL_UI_CSS
from reflex_web.state import PortfolioState
from reflex_web.pages.home import index
from reflex_web.pages.projects import projects_page
from reflex_web.pages.project_detail import project_detail_page
from reflex_web.states.project_detail import ProjectDetailState

from reflex_web.pages.about import about_page
from reflex_web.pages.cv import cv_page
from reflex_web.pages.contact import contact_page
from reflex_web.pages.admin import admin_page

FONT_STYLESHEETS = [
    "https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap"
]
app = rx.App(
    style=BASE_STYLE,
    stylesheets=[*FONT_STYLESHEETS, "/custom.css"],
    head_components=[
        rx.el.meta(
            name="viewport",
            content="width=device-width, initial-scale=1, viewport-fit=cover",
        ),
        rx.el.script(THEME_INIT_SCRIPT),
        rx.el.style("""
            html, body, .radix-themes {
              background-color: var(--theme-bg, #F4F3EF) !important;
              color: var(--theme-ink, #121212) !important;
              --color-background: var(--theme-bg, #F4F3EF) !important;
              --gray-12: var(--theme-ink, #121212) !important;
              --gray-11: var(--theme-muted, #5A5A54) !important;
              margin: 0;
            }
            .radix-themes .rt-TextFieldRoot,
            .radix-themes .rt-TextAreaRoot,
            .radix-themes .rt-SelectTrigger {
              background-color: var(--theme-bg, #F4F3EF) !important;
              color: var(--theme-ink, #121212) !important;
              border-color: var(--theme-ink, #121212) !important;
              box-shadow: none !important;
              border-radius: 0px !important;
            }
            .radix-themes .rt-TextFieldInput,
            .radix-themes .rt-TextAreaInput {
              color: var(--theme-ink, #121212) !important;
            }
            .radix-themes .rt-TextFieldInput::placeholder,
            .radix-themes .rt-TextAreaInput::placeholder {
              color: var(--theme-muted, #5A5A54) !important;
              opacity: 0.85;
            }
            .rt-SelectContent {
              background-color: var(--theme-surface, #EAE7DF) !important;
              color: var(--theme-ink, #121212) !important;
              border: 1px solid var(--theme-ink, #121212) !important;
              border-radius: 0px !important;
            }
            .rt-SelectItem {
              color: var(--theme-ink, #121212) !important;
            }
            .rt-SelectItem[data-highlighted] {
              background-color: var(--theme-accent, #D94E28) !important;
              color: #F4F3EF !important;
            }
            """),
        rx.el.style(UNIVERSAL_UI_CSS),
        rx.el.link(
            rel="icon",
            type="image/png",
            href="/favicon.png",
        ),
    ],
)

app.add_page(
    index,
    route="/",
    title="MadzAmm | Case Studies & Portfolio",
    on_load=PortfolioState.sync_cms_from_disk,
)
app.add_page(
    projects_page,
    route="/projects",
    title="Projects & Audits",
    on_load=PortfolioState.sync_cms_from_disk,
)
app.add_page(
    project_detail_page,
    route="/projects/[slug]",
    title="Case Study",
    on_load=[PortfolioState.sync_cms_from_disk, ProjectDetailState.load_project],
)
app.add_page(
    about_page,
    route="/about",
    title="About & Method",
    on_load=PortfolioState.sync_cms_from_disk,
)
app.add_page(
    cv_page,
    route="/cv",
    title="Curriculum Vitae",
    on_load=PortfolioState.sync_cms_from_disk,
)
app.add_page(
    contact_page,
    route="/contact",
    title="Contact",
    on_load=PortfolioState.sync_cms_from_disk,
)
app.add_page(
    admin_page,
    route="/admin",
    title="CMS Console",
    on_load=PortfolioState.sync_cms_from_disk,
)
