import reflex as rx
from reflex_web.state import PortfolioState
from typing import Any


class MotionBridgeBase(rx.Component):
    library = "$/public/motion_bridge"
    lib_dependencies: list[str] = ["framer-motion", "gsap", "lenis"]


class SmoothScrollProvider(MotionBridgeBase):
    tag = "SmoothScrollProvider"
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color


class PixelPreloader(MotionBridgeBase):
    tag = "PixelPreloader"
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color


class CursorHeatTrail(MotionBridgeBase):
    tag = "CursorHeatTrail"
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color


class RollingLink(MotionBridgeBase):
    tag = "RollingLink"
    href: rx.Var[str] = "#"
    is_external: rx.Var[bool] = False
    color: rx.Var[str] = ""
    hover_color: rx.Var[str] = "var(--theme-accent, #D94E28)"
    cursor_label: rx.Var[str] = ""


class HudNavbar(MotionBridgeBase):
    tag = "HudNavbar"
    active_path: rx.Var[str] = "/"
    items: rx.Var[list[dict[str, str]]] = []
    brand_name: rx.Var[str] = "MADZ_AMM"
    location_code: rx.Var[str] = "JKT"
    cta_label: rx.Var[str] = ""
    cta_href: rx.Var[str] = ""
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color
    page_index: rx.Var[str] = "01"
    page_title: rx.Var[str] = "HOME"
    social_links: rx.Var[list[dict[str, str]]] = []
    status_text: rx.Var[str] = ""


class PageTransition(MotionBridgeBase):
    tag = "PageTransition"
    page_key: rx.Var[str]
    curtain_color: rx.Var[str] = "#121212"


class EditorialSection(MotionBridgeBase):
    tag = "EditorialSection"
    enable_scroll: rx.Var[bool] = False


class LineBlurWaveText(MotionBridgeBase):
    tag = "LineBlurWaveText"
    lines: rx.Var[list[str]] = []
    text: rx.Var[str] = ""
    max_chars: rx.Var[int] = 68
    trigger_mode: rx.Var[str] = "scroll"
    delay: rx.Var[float] = 0.25
    font_size: rx.Var[str] = "1.08rem"
    line_height: rx.Var[float] = 1.65
    color: rx.Var[str] = "var(--theme-muted, #5A5A54)"
    letter_spacing: rx.Var[str] = "normal"
    max_width: rx.Var[str] = "640px"
    enable_underline: rx.Var[bool] = False
    underline_color: rx.Var[str] = ""


class JumboPixelHero(MotionBridgeBase):
    tag = "JumboPixelHero"
    lines: rx.Var[list[str]]
    accent_word: rx.Var[str] = "AUDE"
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color
    sub: rx.Var[int] = 10
    max_height_px: rx.Var[int] = 0
    auto_wrap: rx.Var[bool] = False


class WaveTextReveal(MotionBridgeBase):
    tag = "WaveTextReveal"
    lines: rx.Var[list[str]]
    accent_word: rx.Var[str] = ""
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color
    delay: rx.Var[float] = 0.18
    interactive: rx.Var[bool] = True


class ProjectVisualArtwork(MotionBridgeBase):
    tag = "ProjectVisualArtwork"
    project_id: rx.Var[str] = "proj-mbg-telemetry"
    index: rx.Var[str] = "01"
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color
    compact: rx.Var[bool] = False
    media_type: rx.Var[str] = "chart"
    media_url: rx.Var[str] = ""
    chart_preset: rx.Var[str] = "telemetry_line"


class PixelHangeulPortalEnter(MotionBridgeBase):
    tag = "PixelHangeulPortalEnter"
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color
    chamber_bg: rx.Var[str] = "#121212"


class PixelHangeulPortalExit(MotionBridgeBase):
    tag = "PixelHangeulPortalExit"
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color
    chamber_bg: rx.Var[str] = "#121212"


class SplitScreenDeck(MotionBridgeBase):
    tag = "SplitScreenDeck"
    items: rx.Var[list[dict[str, Any]]]
    marquee_text: rx.Var[str] = (
        "SELECTED AUDITS * TELEMETRY SYSTEMS * PYTHON & DATA ENGINEERING *"
    )
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color
    dark_chamber: rx.Var[bool] = False


class CoverflowStage(MotionBridgeBase):
    tag = "CoverflowStage"
    items: rx.Var[list[dict[str, Any]]]
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color


class PinnedPipelineSequence(MotionBridgeBase):
    tag = "PinnedPipelineSequence"
    skills: rx.Var[list[dict[str, Any]]]
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color


class MagneticElement(MotionBridgeBase):
    tag = "MagneticElement"
    strength: rx.Var[float] = 0.26


class InteractiveButton(MotionBridgeBase):
    tag = "InteractiveButton"
    type: rx.Var[str] = "button"
    on_click: rx.EventHandler[rx.event.no_args_event_spec]


class MotionCard(MotionBridgeBase):
    tag = "MotionCard"
    layout_id: rx.Var[str]


class KineticStatement(MotionBridgeBase):
    tag = "KineticStatement"
    lines: rx.Var[list[str]]
    accent_index: rx.Var[int] = 1
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color


class ClipRevealFrame(MotionBridgeBase):
    tag = "ClipRevealFrame"
    enable_scroll: rx.Var[bool] = True


class CredentialListShowcase(MotionBridgeBase):
    tag = "CredentialListShowcase"
    items: rx.Var[list[dict[str, str]]] = []
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color


class NeuralPredictionShowcase(MotionBridgeBase):
    tag = "NeuralPredictionShowcase"
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color


class ChamferMagneticButton(MotionBridgeBase):
    tag = "ChamferMagneticButton"
    label: rx.Var[str] = ""
    href: rx.Var[str] = ""
    variant: rx.Var[str] = "solid"
    corners: rx.Var[str] = "tl-br"
    chamfer: rx.Var[int] = 14
    border_width: rx.Var[float] = 1.25
    draw_width: rx.Var[float] = 3.5
    strength: rx.Var[float] = 0.24
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color
    cursor_label: rx.Var[str] = ""
    full_width: rx.Var[bool] = False
    size: rx.Var[str] = "md"
    show_arrow: rx.Var[bool] = True
    type: rx.Var[str] = "button"
    on_click: rx.EventHandler[rx.event.no_args_event_spec]


class HeroCircuitOverlay(MotionBridgeBase):
    tag = "HeroCircuitOverlay"
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color


class PageCircuitOverlay(MotionBridgeBase):
    tag = "PageCircuitOverlay"
    accent_color: rx.Var[str] = PortfolioState.site_config.accent_color


class DeferredMount(MotionBridgeBase):
    tag = "DeferredMount"
    delay_ms: rx.Var[int] = 980
    min_height: rx.Var[str] = "0px"
    placeholder_bg: rx.Var[str] = "transparent"


smooth_scroll = SmoothScrollProvider.create
pixel_preloader = PixelPreloader.create
cursor_heat_trail = CursorHeatTrail.create
rolling_link = RollingLink.create
hud_navbar = HudNavbar.create
page_transition = PageTransition.create
editorial_section = EditorialSection.create
line_blur_wave_text = LineBlurWaveText.create
jumbo_pixel_hero = JumboPixelHero.create
wave_text_reveal = WaveTextReveal.create
project_visual_artwork = ProjectVisualArtwork.create
split_screen_deck = SplitScreenDeck.create
coverflow_stage = CoverflowStage.create
pinned_pipeline_sequence = PinnedPipelineSequence.create
magnetic_element = MagneticElement.create
interactive_button = InteractiveButton.create
motion_card = MotionCard.create
kinetic_statement = KineticStatement.create
clip_reveal_frame = ClipRevealFrame.create
pixel_hangeul_portal_enter = PixelHangeulPortalEnter.create
pixel_hangeul_portal_exit = PixelHangeulPortalExit.create
credential_list_showcase = CredentialListShowcase.create
hero_circuit_overlay = HeroCircuitOverlay.create
page_circuit_overlay = PageCircuitOverlay.create
neural_prediction_showcase = NeuralPredictionShowcase.create
chamfer_magnetic_button = ChamferMagneticButton.create
deferred_mount = DeferredMount.create
