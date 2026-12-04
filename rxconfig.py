import os
import reflex as rx

config = rx.Config(
    app_name="reflex_web",
    api_url=os.environ.get("API_URL", "http://localhost:8000"),
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
        rx.plugins.RadixThemesPlugin(),
    ],
)

# import reflex as rx

# config = rx.Config(
#     app_name="reflex_web",
#     plugins=[
#         rx.plugins.SitemapPlugin(),
#         rx.plugins.TailwindV4Plugin(),
#         rx.plugins.RadixThemesPlugin(),
#     ]
# )
