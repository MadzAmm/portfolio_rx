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
    head_components=[
        rx.el.meta(
            name="viewport",
            content="width=device-width, initial-scale=1, viewport-fit=cover",
        ),
        rx.el.script("""
            (function() {
              try {
                var saved = localStorage.getItem('mhd_theme_intensity');
                var v = saved !== null ? Math.max(0, Math.min(100, Number(saved))) : 0;
                var t = v / 100;
                var easeBg = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
                var bgL = 95.5 - easeBg * 88.0;
                var surfL = 91.2 - easeBg * 79.2;
                var bgS = 15 * (1 - t) + 4 * t;
                var inkL = t < 0.48 ? 7.0 + (t / 0.48) * 10.0 : 84.0 + ((t - 0.48) / 0.52) * 11.0;
                var mutedL = t < 0.48 ? 36.0 + (t / 0.48) * 10.0 : 56.0 + ((t - 0.48) / 0.52) * 10.0;
                var borderL = 82.0 - easeBg * 62.0;
                var r = document.documentElement;
                r.style.setProperty('--theme-intensity', String(v));
                r.style.setProperty('--theme-bg', 'hsl(44, ' + bgS.toFixed(1) + '%, ' + bgL.toFixed(1) + '%)');
                r.style.setProperty('--theme-surface', 'hsl(44, ' + bgS.toFixed(1) + '%, ' + surfL.toFixed(1) + '%)');
                r.style.setProperty('--theme-ink', 'hsl(44, 6%, ' + inkL.toFixed(1) + '%)');
                r.style.setProperty('--theme-muted', 'hsl(44, 5%, ' + mutedL.toFixed(1) + '%)');
                r.style.setProperty('--theme-border', 'hsl(44, 8%, ' + borderL.toFixed(1) + '%)');
              } catch (e) {}
            })();
            """),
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
    ],
    # head_components=[
    #     rx.el.meta(
    #         name="viewport",
    #         content="width=device-width, initial-scale=1, viewport-fit=cover",
    #     ),
    #     rx.el.script("""
    #         (function() {
    #           try {
    #             var saved = localStorage.getItem('mhd_theme_intensity');
    #             var t = saved !== null ? Math.max(0, Math.min(100, Number(saved))) / 100 : 0;
    #             var easeBg = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
    #             var bgL = 95.5 - easeBg * 88.0;
    #             var bgS = 15 * (1 - t) + 4 * t;
    #             document.documentElement.style.setProperty('--theme-bg', 'hsl(44, ' + bgS.toFixed(1) + '%, ' + bgL.toFixed(1) + '%)');
    #           } catch (e) {}
    #         })();
    #         """),
    #     rx.el.style(
    #         "html, body { background-color: #F4F3EF !important; color: #111111; }"
    #     ),
    # ],
)

app.add_page(
    index,
    route="/",
    title="MadzAmm | Portfolio & Case Studies",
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
