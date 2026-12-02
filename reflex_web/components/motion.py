# #
# import reflex as rx


# class MotionBridgeBase(rx.Component):
#     library = "$/public/motion_bridge"
#     lib_dependencies: list[str] = ["framer-motion", "gsap", "lenis"]


# class SmoothScrollProvider(MotionBridgeBase):
#     tag = "SmoothScrollProvider"


# class PixelPreloader(MotionBridgeBase):
#     tag = "PixelPreloader"
#     accent_color: rx.Var[str] = "#D94E28"


# class CursorHeatTrail(MotionBridgeBase):
#     tag = "CursorHeatTrail"
#     accent_color: rx.Var[str] = "#D94E28"


# class RollingLink(MotionBridgeBase):
#     tag = "RollingLink"
#     href: rx.Var[str] = "#"
#     is_external: rx.Var[bool] = False
#     hover_color: rx.Var[str] = "var(--theme-accent, #D94E28)"
#     cursor_label: rx.Var[str] = ""


# class HudNavbar(MotionBridgeBase):
#     tag = "HudNavbar"
#     page_index: rx.Var[str] = "01"
#     page_title: rx.Var[str] = "HOME"
#     accent_color: rx.Var[str] = "#D94E28"


# class PageTransition(MotionBridgeBase):
#     tag = "PageTransition"
#     page_key: rx.Var[str]
#     curtain_color: rx.Var[str] = "#121212"


# class EditorialSection(MotionBridgeBase):
#     tag = "EditorialSection"
#     enable_scroll: rx.Var[bool] = False


# class LineBlurWaveText(MotionBridgeBase):
#     tag = "LineBlurWaveText"
#     lines: rx.Var[list[str]]
#     trigger_mode: rx.Var[str] = "mount"
#     delay: rx.Var[float] = 0.25
#     font_size: rx.Var[str] = "1.08rem"
#     line_height: rx.Var[float] = 1.65
#     color: rx.Var[str] = "var(--theme-muted, #5A5A54)"
#     letter_spacing: rx.Var[str] = "normal"
#     max_width: rx.Var[str] = "640px"


# class JumboPixelHero(MotionBridgeBase):
#     tag = "JumboPixelHero"
#     lines: rx.Var[list[str]]
#     accent_word: rx.Var[str] = "AUDE"
#     accent_color: rx.Var[str] = "#D94E28"


# class WaveTextReveal(MotionBridgeBase):
#     tag = "WaveTextReveal"
#     lines: rx.Var[list[str]]
#     accent_word: rx.Var[str] = ""
#     accent_color: rx.Var[str] = "#D94E28"
#     delay: rx.Var[float] = 0.18
#     interactive: rx.Var[bool] = True


# class ProjectVisualArtwork(MotionBridgeBase):
#     tag = "ProjectVisualArtwork"
#     project_id: rx.Var[str] = "proj-mbg-telemetry"
#     index: rx.Var[str] = "01"
#     accent_color: rx.Var[str] = "#D94E28"
#     compact: rx.Var[bool] = False


# class SplitScreenDeck(MotionBridgeBase):
#     tag = "SplitScreenDeck"
#     items: rx.Var[list[dict[str, str]]]
#     marquee_text: rx.Var[str] = (
#         "SELECTED AUDITS * TELEMETRY SYSTEMS * PYTHON & DATA ENGINEERING *"
#     )
#     accent_color: rx.Var[str] = "#D94E28"


# class CoverflowStage(MotionBridgeBase):
#     tag = "CoverflowStage"
#     items: rx.Var[list[dict[str, str]]]
#     accent_color: rx.Var[str] = "#D94E28"


# class PinnedPipelineSequence(MotionBridgeBase):
#     tag = "PinnedPipelineSequence"
#     accent_color: rx.Var[str] = "#D94E28"


# class MagneticElement(MotionBridgeBase):
#     tag = "MagneticElement"
#     strength: rx.Var[float] = 0.26


# class InteractiveButton(MotionBridgeBase):
#     tag = "InteractiveButton"
# type: rx.Var[str] = "button"
#     on_click: rx.EventHandler[rx.event.no_args_event_spec]


# class MotionCard(MotionBridgeBase):
#     tag = "MotionCard"
#     layout_id: rx.Var[str]


# class KineticStatement(MotionBridgeBase):
#     tag = "KineticStatement"
#     lines: rx.Var[list[str]]
#     accent_index: rx.Var[int] = 1
#     accent_color: rx.Var[str] = "#D94E28"


# class ClipRevealFrame(MotionBridgeBase):
#     tag = "ClipRevealFrame"
#     enable_scroll: rx.Var[bool] = True


# smooth_scroll = SmoothScrollProvider.create
# pixel_preloader = PixelPreloader.create
# cursor_heat_trail = CursorHeatTrail.create
# rolling_link = RollingLink.create
# hud_navbar = HudNavbar.create
# page_transition = PageTransition.create
# editorial_section = EditorialSection.create
# line_blur_wave_text = LineBlurWaveText.create
# jumbo_pixel_hero = JumboPixelHero.create
# wave_text_reveal = WaveTextReveal.create
# project_visual_artwork = ProjectVisualArtwork.create
# split_screen_deck = SplitScreenDeck.create
# coverflow_stage = CoverflowStage.create
# pinned_pipeline_sequence = PinnedPipelineSequence.create
# magnetic_element = MagneticElement.create
# interactive_button = InteractiveButton.create
# motion_card = MotionCard.create
# kinetic_statement = KineticStatement.create
# clip_reveal_frame = ClipRevealFrame.create

#
#
import reflex as rx


class MotionBridgeBase(rx.Component):
    library = "$/public/motion_bridge"
    lib_dependencies: list[str] = ["framer-motion", "gsap", "lenis"]


class SmoothScrollProvider(MotionBridgeBase):
    tag = "SmoothScrollProvider"


class PixelPreloader(MotionBridgeBase):
    tag = "PixelPreloader"
    accent_color: rx.Var[str] = "#D94E28"


class CursorHeatTrail(MotionBridgeBase):
    tag = "CursorHeatTrail"
    accent_color: rx.Var[str] = "#D94E28"


class RollingLink(MotionBridgeBase):
    tag = "RollingLink"
    href: rx.Var[str] = "#"
    is_external: rx.Var[bool] = False
    hover_color: rx.Var[str] = "var(--theme-accent, #D94E28)"
    cursor_label: rx.Var[str] = ""


class HudNavbar(MotionBridgeBase):
    tag = "HudNavbar"
    active_path: rx.Var[str] = "/"
    items: rx.Var[list[dict[str, str]]] = []
    brand_name: rx.Var[str] = "MUHAMMAD"
    location_code: rx.Var[str] = "JKT"
    cta_label: rx.Var[str] = "CURRICULUM VITAE"
    cta_href: rx.Var[str] = "/cv"
    accent_color: rx.Var[str] = "#D94E28"
    page_index: rx.Var[str] = "01"
    page_title: rx.Var[str] = "HOME"


# class HudNavbar(MotionBridgeBase):
#     tag = "HudNavbar"
#     page_index: rx.Var[str] = "01"
#     page_title: rx.Var[str] = "HOME"
#     accent_color: rx.Var[str] = "#D94E28"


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


# class LineBlurWaveText(MotionBridgeBase):
#     tag = "LineBlurWaveText"
#     lines: rx.Var[list[str]]
#     trigger_mode: rx.Var[str] = "mount"
#     delay: rx.Var[float] = 0.25
#     font_size: rx.Var[str] = "1.08rem"
#     line_height: rx.Var[float] = 1.65
#     color: rx.Var[str] = "var(--theme-muted, #5A5A54)"
#     letter_spacing: rx.Var[str] = "normal"
#     max_width: rx.Var[str] = "640px"


class JumboPixelHero(MotionBridgeBase):
    tag = "JumboPixelHero"
    lines: rx.Var[list[str]]
    accent_word: rx.Var[str] = "AUDE"
    accent_color: rx.Var[str] = "#D94E28"


class WaveTextReveal(MotionBridgeBase):
    tag = "WaveTextReveal"
    lines: rx.Var[list[str]]
    accent_word: rx.Var[str] = ""
    accent_color: rx.Var[str] = "#D94E28"
    delay: rx.Var[float] = 0.18
    interactive: rx.Var[bool] = True


class ProjectVisualArtwork(MotionBridgeBase):
    tag = "ProjectVisualArtwork"
    project_id: rx.Var[str] = "proj-mbg-telemetry"
    index: rx.Var[str] = "01"
    accent_color: rx.Var[str] = "#D94E28"
    compact: rx.Var[bool] = False


class SplitScreenDeck(MotionBridgeBase):
    tag = "SplitScreenDeck"
    items: rx.Var[list[dict[str, str]]]
    marquee_text: rx.Var[str] = (
        "SELECTED AUDITS * TELEMETRY SYSTEMS * PYTHON & DATA ENGINEERING *"
    )
    accent_color: rx.Var[str] = "#D94E28"


class CoverflowStage(MotionBridgeBase):
    tag = "CoverflowStage"
    items: rx.Var[list[dict[str, str]]]
    accent_color: rx.Var[str] = "#D94E28"


class PinnedPipelineSequence(MotionBridgeBase):
    tag = "PinnedPipelineSequence"
    accent_color: rx.Var[str] = "#D94E28"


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
    accent_color: rx.Var[str] = "#D94E28"


class ClipRevealFrame(MotionBridgeBase):
    tag = "ClipRevealFrame"
    enable_scroll: rx.Var[bool] = True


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
