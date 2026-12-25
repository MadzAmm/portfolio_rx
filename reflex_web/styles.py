COLORS = {
    "bg": "var(--theme-bg, #F4F3EF)",
    "surface": "var(--theme-surface, #EAE7DF)",
    "ink": "var(--theme-ink, #121212)",
    "muted": "var(--theme-muted, #5A5A54)",
    "border": "var(--theme-border, #D6D3C9)",
    "accent": "var(--theme-accent, #D94E28)",
}

BASE_STYLE = {
    ":root": {
        "--theme-bg": "#F4F3EF",
        "--theme-surface": "#EAE7DF",
        "--theme-ink": "#121212",
        "--theme-muted": "#5A5A54",
        "--theme-border": "#D6D3C9",
        "--theme-accent": "#D94E28",
        "--theme-navbar-bg": "rgba(244, 243, 239, 0.92)",
        "--theme-dot": "rgba(18, 18, 18, 0.14)",
    },
    "html, body": {
        "overflow_x": "clip",
        "max_width": "100vw",
        "-webkit-text-size-adjust": "100%",
    },
    "background_color": "var(--theme-bg, #F4F3EF)",
    "color": "var(--theme-ink, #121212)",
    "font_family": "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
    "transition": "background-color 0.25s ease, color 0.25s ease",
    "overflow_x": "clip",
    "& input, & textarea, & .rt-TextFieldInput, & .rt-TextAreaInput": {
        "color": "var(--theme-ink, #121212) !important",
        "caret_color": "var(--theme-accent, #D94E28) !important",
        "background_color": "transparent !important",
    },
    "& input::placeholder, & textarea::placeholder, & .rt-TextFieldInput::placeholder, & .rt-TextAreaInput::placeholder": {
        "color": "var(--theme-muted, #5A5A54) !important",
        "opacity": "0.65 !important",
    },
    # Responsive HUD Navbar & Curtain Overlay (Portrait + Landscape + Notch Safe-Area)
    ".hud-nav-inner": {
        "max_width": "1160px",
        "margin": "0 auto",
        "padding": "12px clamp(16px, 3vw, 28px)",
        "padding_left": "max(clamp(16px, 3vw, 28px), env(safe-area-inset-left))",
        "padding_right": "max(clamp(16px, 3vw, 28px), env(safe-area-inset-right))",
        "display": "flex",
        "align_items": "center",
        "justify_content": "space-between",
        "gap": "12px",
        "@media (max-height: 539px)": {
            "padding_top": "8px",
            "padding_bottom": "8px",
        },
    },
    ".hud-clock": {
        "@media (max-width: 639px)": {"display": "none !important"},
    },
    ".hud-page-pill": {
        "@media (max-width: 859px)": {"display": "none !important"},
    },
    ".hud-cta-btn": {
        "@media (max-width: 519px)": {"display": "none !important"},
    },
    ".hud-actions": {
        "display": "flex",
        "align_items": "center",
        "gap": "18px",
        "@media (max-width: 639px)": {"gap": "10px"},
    },
    ".hud-curtain-shell": {
        "height": "100dvh",
        "max_height": "100dvh",
        "overflow_y": "auto",
        "overscroll_behavior": "contain",
        "padding_left": "max(clamp(16px, 4vw, 36px), env(safe-area-inset-left))",
        "padding_right": "max(clamp(16px, 4vw, 36px), env(safe-area-inset-right))",
    },
    ".hud-curtain-grid": {
        "display": "grid",
        "grid_template_columns": "1.35fr 0.85fr",
        "gap": "40px",
        "align_items": "start",
        "@media (max-width: 899px)": {
            "grid_template_columns": "1fr",
            "gap": "24px",
            "align_items": "start",
        },
        "@media (max-height: 539px)": {
            "grid_template_columns": "1.35fr 1fr",
            "gap": "20px",
            "align_items": "start",
        },
    },
    ".hud-curtain-link-title": {
        "font_size": "clamp(1.65rem, 4.2vw, 3.15rem)",
        "line_height": "1.06",
        "@media (max-height: 539px)": {
            "font_size": "clamp(1.25rem, 3.2vw, 1.75rem)",
            "line_height": "1.12",
        },
    },
    ".hud-curtain-row": {
        "padding": "14px 0",
        "@media (max-width: 639px)": {"padding": "10px 0"},
        "@media (max-height: 539px)": {"padding": "6px 0"},
    },
    # Responsive GSAP Stages (Desktop 100dvh Pin vs Mobile/Tablet/Landscape Unpinned)
    ".stage-pinned-shell": {
        "width": "100%",
        "height": "100dvh",
        "min_height": "100dvh",
        "overflow": "hidden",
        "@media (max-width: 1023px), (max-height: 619px)": {
            "height": "auto !important",
            "min_height": "auto !important",
            "overflow": "visible !important",
        },
    },
    ".stage-split-grid": {
        "display": "grid",
        "grid_template_columns": "repeat(auto-fit, minmax(min(100%, 340px), 1fr))",
        "gap": "44px",
        "@media (max-width: 1023px), (max-height: 619px)": {
            "gap": "24px",
            "padding_top": "18px",
            "padding_bottom": "28px",
        },
    },
    ".coverflow-grid": {
        "display": "grid",
        "grid_template_columns": "auto minmax(280px, 600px) auto",
        "gap": "clamp(16px, 3vw, 40px)",
        "@media (max-width: 899px)": {
            "grid_template_columns": "1fr",
            "justify_items": "center",
        },
    },
    ".coverflow-rail": {
        "@media (max-width: 899px)": {
            "display": "none !important",
        },
        "@media (max-height: 619px)": {
            "height": "auto !important",
            "max_height": "68dvh",
        },
    },
    ".stage-pipeline-grid": {
        "display": "grid",
        "grid_template_columns": "repeat(auto-fit, minmax(min(100%, 320px), 1fr))",
        "gap": "48px",
        "@media (max-width: 1023px), (max-height: 619px)": {
            "gap": "24px",
            "padding_top": "18px",
            "padding_bottom": "24px",
        },
    },
    # Responsive Masonry Column & Row Clamping (Max 3 cols desktop, 2 tablet, 1 mobile)
    ".masonry-span-1": {
        "grid_column": "span 1",
    },
    ".masonry-span-2": {
        "grid_column": "span 1",
        "@media (min-width: 640px)": {"grid_column": "span 2"},
    },
    ".masonry-span-3": {
        "grid_column": "span 1",
        "@media (min-width: 640px)": {"grid_column": "span 2"},
        "@media (min-width: 1024px)": {"grid_column": "span 3"},
    },
    ".masonry-row-1": {
        "grid_row": "span 1",
    },
    ".masonry-row-2": {
        "grid_row": "span 2",
    },
    ".masonry-row-3": {
        "grid_row": "span 2",
        "@media (min-width: 1024px)": {"grid_row": "span 3"},
    },
    "@media print": {
        "header": {"display": "none !important"},
        "background_color": "#FFFFFF !important",
        "color": "#121212 !important",
    },
}


CONTAINER_STYLE = {
    "max_width": "1160px",
    "width": "100%",
    "margin_x": "auto",
    "padding_left": "max(clamp(16px, 3vw, 36px), env(safe-area-inset-left))",
    "padding_right": "max(clamp(16px, 3vw, 36px), env(safe-area-inset-right))",
}

HALFTONE_GRID_BG = {
    "background_color": "var(--theme-bg, #F4F3EF)",
    "background_image": "radial-gradient(var(--theme-dot, rgba(18,18,18,0.14)) 1px, transparent 1px)",
    "background_size": "18px 18px",
}

MONO_LABEL = {
    "font_family": "'JetBrains Mono', monospace",
    "font_size": "0.72rem",
    "letter_spacing": "0.09em",
    "text_transform": "uppercase",
    "color": "var(--theme-muted, #5A5A54)",
}

SERIF_ACCENT = {
    "font_family": "'Instrument Serif', Georgia, serif",
    "font_style": "italic",
    "font_weight": "400",
}

GRAIN_OVERLAY = {
    "position": "fixed",
    "inset": "0",
    "pointer_events": "none",
    "z_index": "120",
    "opacity": "0.025",
    "background_image": (
        "url(\"data:image/svg+xml,%3Csvg viewBox='0 0 200 200' "
        "xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence "
        "type='fractalNoise' baseFrequency='0.85' numOctaves='3' "
        "stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' "
        "height='100%25' filter='url(%23n)'/%3E%3C/svg%3E\")"
    ),
}


THEME_INIT_SCRIPT = """
(function() {
  window.__applyMhdTheme = function(raw) {
    var v = Math.max(0, Math.min(100, Number(raw) || 0));
    var t = v / 100;
    var easeBg = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
    var bgL = 95.5 - easeBg * 88.0;
    var surfL = 91.2 - easeBg * 79.2;
    var bgS = 15 * (1 - t) + 4 * t;
    var inkL = t < 0.48 ? 7.0 + (t / 0.48) * 10.0 : 84.0 + ((t - 0.48) / 0.52) * 11.0;
    var mutedL = t < 0.48 ? 36.0 + (t / 0.48) * 10.0 : 56.0 + ((t - 0.48) / 0.52) * 10.0;
    var borderL = 82.0 - easeBg * 62.0;
    var bg = 'hsl(44, ' + bgS.toFixed(1) + '%, ' + bgL.toFixed(1) + '%)';
    var surface = 'hsl(44, ' + bgS.toFixed(1) + '%, ' + surfL.toFixed(1) + '%)';
    var ink = 'hsl(44, 6%, ' + inkL.toFixed(1) + '%)';
    var muted = 'hsl(44, 5%, ' + mutedL.toFixed(1) + '%)';
    var border = 'hsl(44, 8%, ' + borderL.toFixed(1) + '%)';
    var navbarBg = 'hsla(44, ' + bgS.toFixed(1) + '%, ' + bgL.toFixed(1) + '%, 0.90)';
    var dot = t < 0.48 ? 'rgba(18, 18, 18, 0.14)' : 'rgba(244, 243, 239, 0.11)';
    var r = document.documentElement;
    r.style.setProperty('--theme-intensity', String(v));
    r.style.setProperty('--theme-bg', bg);
    r.style.setProperty('--theme-surface', surface);
    r.style.setProperty('--theme-ink', ink);
    r.style.setProperty('--theme-muted', muted);
    r.style.setProperty('--theme-border', border);
    r.style.setProperty('--theme-navbar-bg', navbarBg);
    r.style.setProperty('--theme-dot', dot);
    try {
      var curAccent = r.style.getPropertyValue('--theme-accent').trim() || '#D94E28';
      window.dispatchEvent(
        new CustomEvent('mhd-theme-change', {
          detail: {
            intensity: v,
            theme: {
              t: t,
              bg: bg,
              surface: surface,
              ink: ink,
              muted: muted,
              border: border,
              accent: curAccent,
              navbarBg: navbarBg,
              dot: dot,
            },
          },
        })
      );
    } catch (e) {}
  };
  try {
    var saved = localStorage.getItem('mhd_theme_intensity');
    window.__applyMhdTheme(saved !== null ? saved : 0);
  } catch (e) {}
})();
"""

THEME_TOGGLE_SCRIPT = """
(function() {
  try {
    var cur = Number(localStorage.getItem('mhd_theme_intensity') || 0);
    var next = cur >= 50 ? 0 : 100;
    localStorage.setItem('mhd_theme_intensity', String(next));
    if (window.__applyMhdTheme) window.__applyMhdTheme(next);
  } catch (e) {}
})();
"""

UNIVERSAL_UI_CSS = """
.radix-themes .rt-SliderRoot.ui-slider,
.radix-themes .ui-slider .rt-SliderRoot {
  min-height: 22px;
  cursor: pointer;
}
.radix-themes .rt-SliderRoot.ui-slider .rt-SliderTrack,
.radix-themes .ui-slider .rt-SliderTrack {
  height: 8px !important;
  box-sizing: border-box !important;
  background-color: color-mix(in srgb, var(--theme-ink, #121212) 16%, var(--theme-bg, #F4F3EF)) !important;
  border: 1px solid var(--theme-ink, #121212) !important;
  border-radius: 0px !important;
  box-shadow: none !important;
  overflow: hidden;
}
.radix-themes .rt-SliderRoot.ui-slider .rt-SliderRange,
.radix-themes .ui-slider .rt-SliderRange {
  background-color: var(--ui-accent, var(--theme-accent, #D94E28)) !important;
  border-radius: 0px !important;
}
.radix-themes .rt-SliderRoot.ui-slider .rt-SliderThumb,
.radix-themes .ui-slider .rt-SliderThumb {
  width: 16px !important;
  height: 16px !important;
  background-color: var(--theme-bg, #F4F3EF) !important;
  border: 2px solid var(--theme-ink, #121212) !important;
  border-radius: 0px !important;
  box-shadow: 2px 2px 0px var(--ui-accent, var(--theme-accent, #D94E28)) !important;
  cursor: grab;
}
.radix-themes .rt-SliderRoot.ui-slider .rt-SliderThumb:active,
.radix-themes .ui-slider .rt-SliderThumb:active {
  cursor: grabbing;
}
.radix-themes .rt-SliderRoot.ui-slider .rt-SliderThumb:focus-visible,
.radix-themes .ui-slider .rt-SliderThumb:focus-visible {
  outline: 2px solid var(--ui-accent, var(--theme-accent, #D94E28)) !important;
  outline-offset: 2px !important;
}
.radix-themes .rt-SliderRoot.ui-slider .rt-SliderThumb::before,
.radix-themes .rt-SliderRoot.ui-slider .rt-SliderThumb::after,
.radix-themes .ui-slider .rt-SliderThumb::before,
.radix-themes .ui-slider .rt-SliderThumb::after {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
}

.ui-table-scroll {
  width: 100%;
  max-width: 100%;
  max-height: clamp(185px, 52dvh, 310px);
  overflow: auto;
  overscroll-behavior: contain;
  scrollbar-width: none;
  -ms-overflow-style: none;
  border-bottom: 1px solid var(--theme-border, #D6D3C9);
  background-color: var(--theme-bg, #F4F3EF);
  background-image:
    linear-gradient(to bottom, var(--theme-bg, #F4F3EF) 35%, color-mix(in srgb, var(--theme-bg, #F4F3EF) 0%, transparent)),
    linear-gradient(to top, var(--theme-bg, #F4F3EF) 35%, color-mix(in srgb, var(--theme-bg, #F4F3EF) 0%, transparent)),
    linear-gradient(to right, var(--theme-bg, #F4F3EF) 35%, color-mix(in srgb, var(--theme-bg, #F4F3EF) 0%, transparent)),
    linear-gradient(to left, var(--theme-bg, #F4F3EF) 35%, color-mix(in srgb, var(--theme-bg, #F4F3EF) 0%, transparent)),
    linear-gradient(to bottom, color-mix(in srgb, var(--theme-ink, #121212) 9%, transparent), transparent),
    linear-gradient(to top, color-mix(in srgb, var(--theme-ink, #121212) 9%, transparent), transparent),
    linear-gradient(to right, color-mix(in srgb, var(--theme-ink, #121212) 9%, transparent), transparent),
    linear-gradient(to left, color-mix(in srgb, var(--theme-ink, #121212) 9%, transparent), transparent);
  background-position:
    0 40px,
    0 100%,
    0 0,
    100% 0,
    0 40px,
    0 100%,
    0 0,
    100% 0;
  background-size:
    100% 26px,
    100% 26px,
    26px 100%,
    26px 100%,
    100% 10px,
    100% 10px,
    10px 100%,
    10px 100%;
  background-repeat:
    repeat-x, repeat-x, repeat-y, repeat-y,
    repeat-x, repeat-x, repeat-y, repeat-y;
  background-attachment:
    local, local, local, local,
    scroll, scroll, scroll, scroll;
}
.ui-table-scroll.is-tall {
  max-height: clamp(210px, 60dvh, 420px);
}
.ui-table-scroll::-webkit-scrollbar {
  display: none;
  width: 0;
  height: 0;
}
.ui-table-scroll .rt-TableRoot,
.ui-table-scroll .rt-ScrollAreaRoot,
.ui-table-scroll .rt-ScrollAreaViewport {
  overflow: visible !important;
  height: auto !important;
  max-height: none !important;
  width: max-content !important;
  min-width: 100% !important;
  background: transparent !important;
}
.ui-table-scroll .rt-ScrollAreaViewport > div {
  display: block !important;
  width: max-content !important;
  min-width: 100% !important;
}
.ui-table-scroll .rt-ScrollAreaScrollbar,
.ui-table-scroll .rt-ScrollAreaCorner {
  display: none !important;
}
.ui-table-scroll .rt-TableRootTable {
  width: max-content !important;
  min-width: 100% !important;
  background: transparent !important;
}
.ui-table-scroll tbody,
.ui-table-scroll tbody tr,
.ui-table-scroll tbody td {
  background: transparent !important;
  background-color: transparent !important;
}
.ui-table-scroll th,
.ui-table-scroll td {
  white-space: nowrap;
}
.ui-table-scroll thead th {
  position: sticky;
  top: 0;
  z-index: 2;
  height: 40px;
  padding: 0 12px;
  vertical-align: middle;
  box-sizing: border-box;
  background-color: var(--theme-bg, #F4F3EF) !important;
  box-shadow: inset 0 -1px 0 var(--theme-ink, #121212);
}
.ui-chart-primary {
  width: 100%;
  min-width: 0;
  height: clamp(240px, 58dvh, 360px);
}
.ui-chart-secondary {
  width: 100%;
  min-width: 0;
  height: clamp(220px, 50dvh, 300px);
}
.ui-chart-compact {
  width: 100%;
  min-width: 0;
  height: clamp(210px, 48dvh, 280px);
}
.ui-embed-frame {
  width: 100%;
  height: clamp(260px, 68dvh, 680px);
  display: block;
}
.ui-diagnostic-img {
  width: 100%;
  height: auto;
  max-height: min(68dvh, 540px);
  object-fit: contain;
}

@media (min-width: 640px) and (max-width: 1023px) {
  .ui-filter-grid > :nth-child(3) {
    grid-column: 1 / -1;
  }
}

@media (max-height: 539px) {
  .ui-table-scroll {
    max-height: clamp(150px, 58dvh, 240px);
  }
  .ui-table-scroll.is-tall {
    max-height: clamp(170px, 64dvh, 270px);
  }
  .ui-chart-primary {
    height: clamp(200px, 64dvh, 270px);
  }
  .ui-chart-secondary {
    height: clamp(190px, 58dvh, 245px);
  }
  .ui-chart-compact {
    height: clamp(185px, 56dvh, 235px);
  }
  .ui-embed-frame {
    height: clamp(220px, 74dvh, 320px);
  }
  .detail-hero-title .wave-line {
    font-size: clamp(1.6rem, 4.2vw, 2.6rem) !important;
    line-height: 1.08 !important;
  }
  .detail-hero-title .wave-word.is-accent {
    font-size: 1.12em !important;
  }
}

@media (max-width: 420px) {
  .detail-hero-title .wave-line {
    font-size: clamp(1.65rem, 8.2vw, 2.25rem) !important;
    line-height: 1.08 !important;
  }
  .detail-hero-title .wave-word.is-accent {
    font-size: 1.12em !important;
  }
}

.project-footer-next,
.project-footer-next-title {
  text-align: left;
  margin-left: 0;
}

@media (min-width: 640px) {
  .project-footer-next {
    text-align: right;
    margin-left: auto;
  }
}
"""
