import React, {
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useLayoutEffect,
  useState,
} from 'react';

import { createPortal } from 'react-dom';
import {
  AnimatePresence,
  motion,
  useMotionValue,
  useMotionValueEvent,
  useScroll,
  useSpring,
  useTransform,
  useVelocity,
} from 'framer-motion';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import Lenis from 'lenis';

if (typeof window !== 'undefined') {
  gsap.registerPlugin(ScrollTrigger);
}

const EDITORIAL_EASE = [0.16, 1, 0.3, 1];

/**
 * PERCEPTUAL LIGHT-TO-DARK INTENSITY ENGINE (0 = Warm Paper, 100 = Deep Obsidian)
 * Uses a high-contrast sigmoid ink crossover around 48% so text never turns muddy gray in the middle.
 */

let currentCmsAccent = '#D94E28';

function computePerceptualTheme(intensity, accentColor = currentCmsAccent) {
  const t = Math.max(0, Math.min(100, Number(intensity) || 0)) / 100;

  const easeBg = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  const bgL = 95.5 - easeBg * 88.0;
  const bgS = 15 * (1 - t) + 4 * t;
  const bgH = 44;

  const surfL = t < 0.48 ? bgL - 4.2 : bgL + 4.5;
  const borderL = t < 0.48 ? bgL - 12.5 : bgL + 12.5;

  const sigmoid = 1 / (1 + Math.exp(-26 * (t - 0.48)));
  const inkL = 7.5 + sigmoid * 87.5;
  const mutedL = 34.0 + sigmoid * 32.0;

  // Gunakan warna aksen dari CMS; jika masih default terracotta, cerahkan sedikit saat mode gelap
  const normalizedAccent = (accentColor || '#D94E28').trim();
  const isDefaultTerracotta = normalizedAccent.toUpperCase() === '#D94E28';
  const accentHex =
    isDefaultTerracotta && t >= 0.48 ? '#F0643B' : normalizedAccent;

  const bg = `hsl(${bgH}, ${bgS.toFixed(1)}%, ${bgL.toFixed(1)}%)`;
  const surface = `hsl(${bgH}, ${bgS.toFixed(1)}%, ${surfL.toFixed(1)}%)`;
  const ink = `hsl(${bgH}, 6%, ${inkL.toFixed(1)}%)`;
  const muted = `hsl(${bgH}, 5%, ${mutedL.toFixed(1)}%)`;
  const border = `hsl(${bgH}, 8%, ${borderL.toFixed(1)}%)`;
  const navbarBg = `hsla(${bgH}, ${bgS.toFixed(1)}%, ${bgL.toFixed(1)}%, 0.90)`;
  const dot = t < 0.48 ? 'rgba(18, 18, 18, 0.14)' : 'rgba(244, 243, 239, 0.11)';

  return {
    t,
    bg,
    surface,
    ink,
    muted,
    border,
    accent: accentHex,
    navbarBg,
    dot,
  };
}

function applyThemeIntensity(intensity, accentColor = currentCmsAccent) {
  const rawAccent = typeof accentColor === 'string' ? accentColor.trim() : '';
  if (
    /^#([0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$/.test(
      rawAccent,
    ) ||
    /^(rgb|hsl)a?\(/i.test(rawAccent)
  ) {
    currentCmsAccent = rawAccent;
  }
  if (typeof document === 'undefined') {
    return computePerceptualTheme(0, currentCmsAccent);
  }
  const theme = computePerceptualTheme(intensity, currentCmsAccent);
  const root = document.documentElement;
  root.style.setProperty('--theme-intensity', String(Number(intensity) || 0));
  root.style.setProperty('--theme-bg', theme.bg);
  root.style.setProperty('--theme-surface', theme.surface);
  root.style.setProperty('--theme-ink', theme.ink);
  root.style.setProperty('--theme-muted', theme.muted);
  root.style.setProperty('--theme-border', theme.border);
  root.style.setProperty('--theme-accent', theme.accent);
  root.style.setProperty('--theme-navbar-bg', theme.navbarBg);
  root.style.setProperty('--theme-dot', theme.dot);
  window.dispatchEvent(
    new CustomEvent('mhd-theme-change', { detail: { intensity, theme } }),
  );
  return theme;
}

/**
- SHARED SPA NAVIGATION HELPER (TANPA HARD RELOAD & TANPA VIEW-TRANSITION FLICKER)
 */
function isInternalPath(href) {
  return (
    typeof href === 'string' &&
    href.startsWith('/') &&
    !href.startsWith('//') &&
    !href.startsWith('/#')
  );
}

function navigateSpa(href, onBeforeNavigate) {
  if (typeof window === 'undefined') return;
  if (onBeforeNavigate) onBeforeNavigate();

  if (window.location.pathname !== href) {
    window.history.pushState({}, '', href);
    window.dispatchEvent(new PopStateEvent('popstate'));
  }
}

/**
- LENIS INERTIA SMOOTH SCROLL + PERSISTED THEME + GLOBAL SPA ROUTER
 */
export function SmoothScrollProvider({ children, accentColor = '' }) {
  useEffect(() => {
    if (typeof window === 'undefined' || !accentColor) return;
    const saved = localStorage.getItem('mhd_theme_intensity');
    applyThemeIntensity(saved !== null ? Number(saved) : 0, accentColor);
  }, [accentColor]);

  useEffect(() => {
    if (typeof window === 'undefined') return;
    window.scrollTo(0, 0);

    window.__applyMhdTheme = (raw) =>
      applyThemeIntensity(raw, currentCmsAccent);
    const saved = localStorage.getItem('mhd_theme_intensity');
    applyThemeIntensity(
      saved !== null ? Number(saved) : 0,
      accentColor || currentCmsAccent,
    );

    const shouldPreventLenis = (node) => {
      if (!node || node.nodeType !== 1) return false;
      if (window.location.pathname.startsWith('/admin')) return true;
      if (
        node.hasAttribute('data-lenis-prevent') ||
        node.hasAttribute('data-lenis-prevent-wheel') ||
        node.hasAttribute('data-lenis-prevent-touch')
      ) {
        return true;
      }
      const tag = node.tagName;
      if (tag === 'TEXTAREA' || tag === 'SELECT' || node.isContentEditable) {
        return true;
      }
      const role = node.getAttribute('role');
      if (role === 'listbox' || role === 'menu' || role === 'dialog') {
        return true;
      }
      if (
        typeof node.matches === 'function' &&
        node.matches(
          '[data-radix-popper-content-wrapper], [data-radix-select-viewport], [data-radix-scroll-area-viewport], .rt-SelectContent, .rt-SelectViewport, .rt-PopoverContent, .rt-DropdownMenuContent, .rt-DialogContent, [data-bp-modal], [data-bp-modal-body], [data-bp-modal-tabs], [data-admin-scroll]',
        )
      ) {
        return true;
      }
      return false;
    };

    const lenis = new Lenis({
      duration: 1.15,
      easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
      smoothWheel: true,
      prevent: shouldPreventLenis,
    });
    window.__mhdLenis = lenis;

    lenis.on('scroll', ScrollTrigger.update);
    const updateTicker = (time) => lenis.raf(time * 1000);
    gsap.ticker.add(updateTicker);
    gsap.ticker.lagSmoothing(0);

    // 2) Di dalam SmoothScrollProvider -> handleRouteSync: hapus scrollTo ganda
    const handleRouteSync = () => {
      lenis.start();
      requestAnimationFrame(() => {
        setTimeout(() => ScrollTrigger.refresh(), 160);
      });
    };
    window.addEventListener('popstate', handleRouteSync);

    const handleGlobalAnchorClick = (e) => {
      if (
        e.defaultPrevented ||
        e.button !== 0 ||
        e.metaKey ||
        e.altKey ||
        e.ctrlKey ||
        e.shiftKey
      ) {
        return;
      }
      const anchor = e.target.closest('a[href]');
      if (!anchor) return;
      if (
        anchor.target === '_blank' ||
        anchor.hasAttribute('download') ||
        anchor.hasAttribute('data-no-spa')
      ) {
        return;
      }
      const rawHref = anchor.getAttribute('href');
      if (!isInternalPath(rawHref)) return;

      e.preventDefault();
      navigateSpa(rawHref);
    };
    document.addEventListener('click', handleGlobalAnchorClick);

    const refreshId = setTimeout(() => ScrollTrigger.refresh(), 240);

    return () => {
      clearTimeout(refreshId);
      window.removeEventListener('popstate', handleRouteSync);
      document.removeEventListener('click', handleGlobalAnchorClick);
      gsap.ticker.remove(updateTicker);
      lenis.destroy();
      delete window.__mhdLenis;
    };
  }, []);

  return <>{children}</>;
}

/**
 * PIXEL MATRIX PRELOADER (000 / 100 + CURTAIN LIFT)
 */
export function PixelPreloader({ accentColor = '#D94E28' }) {
  const [visible, setVisible] = useState(() => {
    if (typeof window === 'undefined') return false;
    if (sessionStorage.getItem('mhd_preloader_done')) return false;
    window.__mhdPreloaderActive = true;
    return true;
  });
  const [percent, setPercent] = useState(0);

  useLayoutEffect(() => {
    if (typeof window === 'undefined') return;
    if (!sessionStorage.getItem('mhd_preloader_done')) {
      window.__mhdPreloaderActive = true;
      setVisible(true);
      window.dispatchEvent(new CustomEvent('mhd-preloader-start'));
    }
  }, []);

  useEffect(() => {
    if (typeof window === 'undefined') return;
    if (sessionStorage.getItem('mhd_preloader_done')) {
      window.__mhdPreloaderActive = false;
      return;
    }

    window.__mhdPreloaderActive = true;
    setVisible(true);
    let current = 0;
    let finishTimer = null;

    const timer = setInterval(() => {
      current += Math.floor(Math.random() * 15) + 10;
      if (current >= 100) {
        current = 100;
        setPercent(100);
        clearInterval(timer);
        finishTimer = setTimeout(() => {
          sessionStorage.setItem('mhd_preloader_done', '1');
          window.__mhdPreloaderActive = false;
          window.dispatchEvent(new CustomEvent('mhd-preloader-done'));
          setVisible(false);
        }, 280);
      } else {
        setPercent(current);
      }
    }, 48);

    return () => {
      clearInterval(timer);
      if (finishTimer) clearTimeout(finishTimer);
    };
  }, []);

  const cells = [0, 1, 2, 3, 4, 5, 6, 7, 8];

  return (
    <AnimatePresence>
      {visible && (
        <motion.div
          initial={{ y: '0%' }}
          exit={{ y: '-100%' }}
          transition={{ duration: 0.75, ease: EDITORIAL_EASE }}
          style={{
            position: 'fixed',
            inset: 0,
            backgroundColor: '#121212',
            color: '#F4F3EF',
            zIndex: 200,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            gap: '18px',
          }}>
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(3, 12px)',
              gap: '4px',
            }}>
            {cells.map((idx) => {
              const threshold = (idx + 1) * 11;
              const isLit = percent >= threshold;
              const isCenterAccent = idx === 7 && percent >= 45;
              return (
                <div
                  key={idx}
                  style={{
                    width: '12px',
                    height: '12px',
                    backgroundColor: isCenterAccent
                      ? accentColor
                      : isLit
                        ? '#F4F3EF'
                        : '#262624',
                    transition: 'background-color 0.12s ease',
                  }}
                />
              );
            })}
          </div>
          <div
            style={{
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: '11px',
              letterSpacing: '0.14em',
              color: '#A8A8A2',
            }}>
            {String(percent).padStart(3, '0')} / 100 — SAPERE AUDE
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}

/**
 * CURSOR HALFTONE HEAT-TRAIL + CONTEXTUAL PILL BADGE
 */
export function CursorHeatTrail({ accentColor = '#D94E28' }) {
  const [cursorLabel, setCursorLabel] = useState('');
  const [isVisible, setIsVisible] = useState(false);
  const [isPointerFine, setIsPointerFine] = useState(false);
  const visibleRef = useRef(false);

  const mouseX = useMotionValue(-300);
  const mouseY = useMotionValue(-300);

  const pillX = useSpring(mouseX, { stiffness: 460, damping: 32, mass: 0.35 });
  const pillY = useSpring(mouseY, { stiffness: 460, damping: 32, mass: 0.35 });

  const glowX = useSpring(mouseX, { stiffness: 95, damping: 24, mass: 0.9 });
  const glowY = useSpring(mouseY, { stiffness: 95, damping: 24, mass: 0.9 });

  useEffect(() => {
    if (typeof window === 'undefined') return;
    const mq = window.matchMedia('(pointer: fine)');
    setIsPointerFine(mq.matches);
    if (!mq.matches) return;

    const onMove = (e) => {
      mouseX.set(e.clientX);
      mouseY.set(e.clientY);
      if (!visibleRef.current) {
        visibleRef.current = true;
        setIsVisible(true);
      }

      const target = e.target.closest('[data-cursor]');
      setCursorLabel(target ? target.getAttribute('data-cursor') || '' : '');
    };

    const onLeave = () => {
      visibleRef.current = false;
      setIsVisible(false);
    };

    window.addEventListener('mousemove', onMove, { passive: true });
    document.addEventListener('mouseleave', onLeave);
    return () => {
      window.removeEventListener('mousemove', onMove);
      document.removeEventListener('mouseleave', onLeave);
    };
  }, [mouseX, mouseY]);

  if (!isPointerFine) return null;
  const hasLabel = cursorLabel.length > 0;

  return (
    <>
      <motion.div
        animate={{ opacity: isVisible ? 0.25 : 0 }}
        transition={{ duration: 0.3 }}
        style={{
          position: 'fixed',
          top: 0,
          left: 0,
          x: glowX,
          y: glowY,
          translateX: '-50%',
          translateY: '-50%',
          width: '260px',
          height: '260px',
          borderRadius: '9999px',
          background: `radial-gradient(circle, var(--theme-accent, ${accentColor}) 0%, color-mix(in srgb, var(--theme-accent, ${accentColor}) 16%, transparent) 42%, transparent 72%)`,
          filter: 'blur(18px)',
          pointerEvents: 'none',
          zIndex: 5,
        }}
      />

      <motion.div
        animate={{
          opacity: isVisible ? 1 : 0,
          scale: isVisible ? 1 : 0.6,
        }}
        transition={{ duration: 0.2, ease: EDITORIAL_EASE }}
        style={{
          position: 'fixed',
          top: 0,
          left: 0,
          x: pillX,
          y: pillY,
          translateX: hasLabel ? '14px' : '-50%',
          translateY: hasLabel ? '14px' : '-50%',
          pointerEvents: 'none',
          zIndex: 140,
        }}>
        <motion.div
          layout
          transition={{ type: 'spring', stiffness: 420, damping: 30 }}
          style={{
            backgroundColor: hasLabel
              ? '#121212'
              : `var(--theme-accent, ${accentColor})`,
            color: '#F4F3EF',
            border: hasLabel
              ? `1px solid var(--theme-accent, ${accentColor})`
              : 'none',
            borderRadius: hasLabel ? '2px' : '9999px',
            padding: hasLabel ? '5px 10px' : '0px',
            width: hasLabel ? 'auto' : '8px',
            height: hasLabel ? 'auto' : '8px',
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: '10px',
            letterSpacing: '0.09em',
            textTransform: 'uppercase',
            whiteSpace: 'nowrap',
          }}>
          {hasLabel ? cursorLabel : null}
        </motion.div>
      </motion.div>
    </>
  );
}

/**
 * ROLLING-SLOT DUAL-LAYER TEXT
 */
export function RollingText({
  children,
  hovered = false,
  hoverColor = null,
  charStagger = true,
}) {
  if (typeof children === 'string' && charStagger) {
    const chars = children.split('');
    return (
      <span
        style={{
          position: 'relative',
          display: 'inline-flex',
          overflow: 'hidden',
          lineHeight: 1.15,
          verticalAlign: 'bottom',
        }}>
        <span style={{ display: 'inline-flex' }}>
          {chars.map((ch, idx) => (
            <span
              key={`t-${idx}`}
              style={{
                display: 'inline-block',
                whiteSpace: ch === ' ' ? 'pre' : 'normal',
                transform: hovered ? 'translateY(-112%)' : 'translateY(0%)',
                transition: `transform 0.42s cubic-bezier(0.16, 1, 0.3, 1) ${
                  idx * 14
                }ms`,
              }}>
              {ch}
            </span>
          ))}
        </span>

        <span
          aria-hidden='true'
          style={{
            position: 'absolute',
            left: 0,
            top: 0,
            display: 'inline-flex',
            color: hoverColor || 'inherit',
          }}>
          {chars.map((ch, idx) => (
            <span
              key={`b-${idx}`}
              style={{
                display: 'inline-block',
                whiteSpace: ch === ' ' ? 'pre' : 'normal',
                transform: hovered ? 'translateY(0%)' : 'translateY(112%)',
                transition: `transform 0.42s cubic-bezier(0.16, 1, 0.3, 1) ${
                  idx * 14
                }ms`,
              }}>
              {ch}
            </span>
          ))}
        </span>
      </span>
    );
  }

  return (
    <span
      style={{
        position: 'relative',
        display: 'inline-block',
        overflow: 'hidden',
        lineHeight: 1.15,
        verticalAlign: 'bottom',
      }}>
      <span
        style={{
          display: 'block',
          transform: hovered ? 'translateY(-112%)' : 'translateY(0%)',
          transition: 'transform 0.38s cubic-bezier(0.16, 1, 0.3, 1)',
        }}>
        {children}
      </span>
      <span
        aria-hidden='true'
        style={{
          position: 'absolute',
          left: 0,
          top: 0,
          display: 'block',
          width: '100%',
          color: hoverColor || 'inherit',
          transform: hovered ? 'translateY(0%)' : 'translateY(112%)',
          transition: 'transform 0.38s cubic-bezier(0.16, 1, 0.3, 1)',
        }}>
        {children}
      </span>
    </span>
  );
}

/**
 * ROLLING LINK
 */
export function RollingLink({
  children,
  href = '#',
  isExternal = false,
  hoverColor = 'var(--theme-accent, #D94E28)',
  cursorLabel = '',
  color = '',
  className = '',
  style = {},
}) {
  const [hovered, setHovered] = useState(false);

  const handleClick = (e) => {
    if (
      isExternal ||
      !isInternalPath(href) ||
      e.defaultPrevented ||
      e.button !== 0 ||
      e.metaKey ||
      e.altKey ||
      e.ctrlKey ||
      e.shiftKey
    ) {
      return;
    }
    e.preventDefault();
    navigateSpa(href);
  };

  return (
    <a
      href={href}
      target={isExternal ? '_blank' : undefined}
      rel={isExternal ? 'noopener noreferrer' : undefined}
      onClick={handleClick}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
      data-cursor={cursorLabel || undefined}
      className={className}
      style={{
        textDecoration: 'none',
        display: 'inline-flex',
        alignItems: 'center',
        ...style,
        ...(color ? { color } : {}),
      }}>
      <RollingText
        hovered={hovered}
        hoverColor={hoverColor}>
        {children}
      </RollingText>
    </a>
  );
}

/**
 * TEXT-FREE CONTINUOUS LIGHT-DARK INTENSITY SLIDER (INSIDE HAMBURGER MENU)
 */
function AmbientLuminanceSlider({ value, onChange, accentColor = '#D94E28' }) {
  const trackRef = useRef(null);
  const draggingRef = useRef(false);

  const updateFromClientX = useCallback(
    (clientX) => {
      if (!trackRef.current) return;
      const rect = trackRef.current.getBoundingClientRect();
      const ratio = (clientX - rect.left) / Math.max(1, rect.width);
      const clamped = Math.round(Math.max(0, Math.min(1, ratio)) * 100);
      onChange(clamped);
    },
    [onChange],
  );

  useEffect(() => {
    const onPointerMove = (e) => {
      if (!draggingRef.current) return;
      updateFromClientX(e.clientX);
    };
    const onPointerUp = () => {
      draggingRef.current = false;
    };
    window.addEventListener('pointermove', onPointerMove);
    window.addEventListener('pointerup', onPointerUp);
    return () => {
      window.removeEventListener('pointermove', onPointerMove);
      window.removeEventListener('pointerup', onPointerUp);
    };
  }, [updateFromClientX]);

  const ticks = Array.from({ length: 21 }, (_, i) => i);

  return (
    <div
      data-cursor='AMBIENCE'
      style={{
        marginTop: '16px',
        border: '1px solid #2A2A27',
        backgroundColor: 'rgba(18, 18, 18, 0.88)',
        padding: '16px 20px',
        display: 'flex',
        alignItems: 'center',
        gap: '16px',
        userSelect: 'none',
      }}>
      {/* Left: Crisp Geometric Sun Button (Snap to 0% Light) */}
      <button
        type='button'
        onClick={() => onChange(0)}
        aria-label='Light mode'
        style={{
          width: '28px',
          height: '28px',
          border: 'none',
          backgroundColor: 'transparent',
          color: value < 35 ? '#F4F3EF' : '#7A7A72',
          cursor: 'pointer',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          padding: 0,
          transition: 'color 0.25s ease, transform 0.25s ease',
          transform: value < 35 ? 'scale(1.1)' : 'scale(0.95)',
        }}>
        <svg
          width='16'
          height='16'
          viewBox='0 0 24 24'
          fill='none'>
          <circle
            cx='12'
            cy='12'
            r='4.5'
            stroke='currentColor'
            strokeWidth='2'
          />
          <path
            d='M12 2V4.5M12 19.5V22M2 12H4.5M19.5 12H22M4.9 4.9L6.7 6.7M17.3 17.3L19.1 19.1M19.1 4.9L17.3 6.7M6.7 17.3L4.9 19.1'
            stroke='currentColor'
            strokeWidth='2'
            strokeLinecap='square'
          />
        </svg>
      </button>

      {/* Center: Notched Spectrum Track + Tactile Thumb (No Text) */}
      <div
        ref={trackRef}
        onPointerDown={(e) => {
          draggingRef.current = true;
          updateFromClientX(e.clientX);
        }}
        style={{
          position: 'relative',
          flex: 1,
          height: '30px',
          display: 'flex',
          alignItems: 'center',
          cursor: 'ew-resize',
        }}>
        {/* Continuous Warm-Paper to Deep-Obsidian Gradient Bar */}
        <div
          style={{
            position: 'relative',
            width: '100%',
            height: '6px',
            background:
              'linear-gradient(90deg, #F4F3EF 0%, #C7C3B8 38%, #474642 62%, #141413 100%)',
            border: '1px solid #3A3A36',
          }}>
          {/* Ruler Micro-Ticks */}
          <div
            style={{
              position: 'absolute',
              inset: '-6px 0',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              pointerEvents: 'none',
            }}>
            {ticks.map((idx) => (
              <span
                key={idx}
                style={{
                  width: '1px',
                  height: idx % 5 === 0 ? '12px' : '6px',
                  backgroundColor:
                    idx % 5 === 0
                      ? 'rgba(244, 243, 239, 0.32)'
                      : 'rgba(244, 243, 239, 0.14)',
                }}
              />
            ))}
          </div>
        </div>

        {/* Precision Architectural Thumb */}
        <div
          style={{
            position: 'absolute',
            left: `${value}%`,
            top: '50%',
            transform: 'translate(-50%, -50%)',
            width: '14px',
            height: '22px',
            backgroundColor: accentColor,
            border: '1.5px solid #F4F3EF',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            pointerEvents: 'none',
            transition: draggingRef.current ? 'none' : 'left 0.14s ease-out',
          }}>
          <span
            style={{
              width: '1.5px',
              height: '10px',
              backgroundColor: '#F4F3EF',
            }}
          />
        </div>
      </div>

      {/* Right: Crisp Geometric Crescent Moon Button (Snap to 100% Dark) */}
      <button
        type='button'
        onClick={() => onChange(100)}
        aria-label='Dark mode'
        style={{
          width: '28px',
          height: '28px',
          border: 'none',
          backgroundColor: 'transparent',
          color: value > 65 ? accentColor : '#7A7A72',
          cursor: 'pointer',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          padding: 0,
          transition: 'color 0.25s ease, transform 0.25s ease',
          transform: value > 65 ? 'scale(1.1)' : 'scale(0.95)',
        }}>
        <svg
          width='15'
          height='15'
          viewBox='0 0 24 24'
          fill='none'>
          <path
            d='M20.5 14.5A8.5 8.5 0 0 1 9.5 3.5a8.5 8.5 0 1 0 11 11Z'
            stroke='currentColor'
            strokeWidth='2'
            strokeLinejoin='miter'
          />
        </svg>
      </button>
    </div>
  );
}

/**
 * HUD TOP NAVBAR + UNIFIED PROGRESS RULER + DYNAMIC CURTAIN MENU
 */
export function HudNavbar({
  activePath = '/',
  items = [],
  brandName = 'MUHAMMAD',
  locationCode = 'JKT',
  ctaLabel = '',
  ctaHref = '',
  accentColor = '#D94E28',
  socialLinks = [],
  statusText = '',
}) {
  const [menuOpen, setMenuOpen] = useState(false);
  const [hoveredIdx, setHoveredIdx] = useState(null);
  const [brandHovered, setBrandHovered] = useState(false);
  const [briefHovered, setBriefHovered] = useState(false);
  const [scrollPct, setScrollPct] = useState(0);
  const [clockStr, setClockStr] = useState('--:--');
  const [themeIntensity, setThemeIntensity] = useState(0);

  const { scrollYProgress } = useScroll();
  const smoothProgress = useSpring(scrollYProgress, {
    stiffness: 240,
    damping: 32,
  });

  useMotionValueEvent(scrollYProgress, 'change', (latest) => {
    setScrollPct(Math.round(latest * 100));
  });

  useEffect(() => {
    if (typeof window === 'undefined' || !window.__mhdLenis) return;
    if (menuOpen) {
      window.__mhdLenis.stop();
    } else {
      window.__mhdLenis.start();
    }
  }, [menuOpen]);

  useEffect(() => {
    applyThemeIntensity(themeIntensity, accentColor);
  }, [accentColor, themeIntensity]);

  useEffect(() => {
    if (typeof window !== 'undefined') {
      const saved = localStorage.getItem('mhd_theme_intensity');
      if (saved !== null) {
        const val = Number(saved);
        setThemeIntensity(val);
        applyThemeIntensity(val, accentColor);
      }
    }
  }, [accentColor]);

  const cleanCtaLabel = String(ctaLabel ?? '').trim();
  const cleanCtaHref = String(ctaHref ?? '').trim();
  const showCta =
    cleanCtaLabel.length > 0 && cleanCtaHref.length > 0 && cleanCtaHref !== '#';

  const handleIntensityChange = useCallback(
    (nextVal) => {
      setThemeIntensity(nextVal);
      applyThemeIntensity(nextVal, accentColor);
      if (typeof window !== 'undefined') {
        localStorage.setItem('mhd_theme_intensity', String(nextVal));
      }
    },
    [accentColor],
  );

  useEffect(() => {
    const tick = () => {
      const formatted = new Intl.DateTimeFormat('en-GB', {
        timeZone: 'Asia/Jakarta',
        hour: '2-digit',
        minute: '2-digit',
        hour12: false,
      }).format(new Date());
      setClockStr(formatted);
    };
    tick();
    const id = setInterval(tick, 10000);
    return () => clearInterval(id);
  }, []);

  const fallbackLinks = [
    {
      num: '01',
      label: 'HOME',
      sub: 'INDEX & TELEMETRY',
      desc: 'Ringkasan sistem, studi kasus interaktif, dan urutan eksekusi.',
      href: '/',
    },
    {
      num: '02',
      label: 'PROJECTS',
      sub: 'CASE ARCHIVE',
      desc: 'Arsip lengkap audit data nasional dan aplikasi web full-stack.',
      href: '/projects',
    },
    {
      num: '03',
      label: 'ABOUT',
      sub: 'PROFILE & METHOD',
      desc: 'Metodologi analisis, rekam jejak akademik, dan kapabilitas teknis.',
      href: '/about',
    },
    {
      num: '04',
      label: 'CV',
      sub: 'CURRICULUM VITAE',
      desc: 'Dokumen riwayat akademik, riset data, sertifikasi, dan kapabilitas.',
      href: '/cv',
    },
    {
      num: '05',
      label: 'CONTACT',
      sub: 'START A BRIEF',
      desc: 'Komunikasi langsung untuk kolaborasi produk data dan rekayasa web.',
      href: '/contact',
    },
  ];

  const navLinks = items && items.length > 0 ? items : fallbackLinks;
  const cleanStatusText = String(statusText || '')
    .replace(/^[●•\s]+/, '')
    .trim();
  const totalPagesStr = String(navLinks.length).padStart(2, '0');
  const currentMatchIdx = navLinks.findIndex((it) => it.href === activePath);
  const currentNav =
    currentMatchIdx >= 0
      ? navLinks[currentMatchIdx]
      : {
          num: '01',
          label: activePath.replace('/', '').toUpperCase() || 'HOME',
        };

  const activeNavMeta =
    hoveredIdx !== null && navLinks[hoveredIdx]
      ? navLinks[hoveredIdx]
      : navLinks[Math.max(0, currentMatchIdx)] || navLinks[0];
  const inspectorSizerItems =
    navLinks && navLinks.length > 0 ? navLinks : [activeNavMeta];
  const activeInspectorKey = `${activeNavMeta?.num || ''}-${activeNavMeta?.href || activeNavMeta?.label || ''}`;
  const inspectorEyebrowStyle = {
    fontFamily: "'JetBrains Mono', monospace",
    fontSize: '11px',
    color: accentColor,
    letterSpacing: '0.1em',
    lineHeight: 1.4,
    display: 'flex',
    alignItems: 'center',
    gap: '0.35em',
  };
  const inspectorTitleStyle = {
    fontFamily: "'Instrument Serif', Georgia, serif",
    fontStyle: 'italic',
    fontSize: 'clamp(1.45rem, 3vw, 2.2rem)',
    color: '#F4F3EF',
    lineHeight: 1.1,
  };
  const inspectorDescStyle = {
    fontSize: '0.9rem',
    color: '#A8A8A2',
    lineHeight: 1.6,
    margin: 0,
  };

  return (
    <>
      <header
        style={{
          position: 'sticky',
          top: 0,
          zIndex: 110,
          backgroundColor: 'var(--theme-navbar-bg, rgba(244, 243, 239, 0.92))',
          backdropFilter: 'blur(10px)',
          borderBottom: '1px solid var(--theme-ink, #121212)',
          transition: 'background-color 0.25s ease, border-color 0.25s ease',
        }}>
        <div
          className='hud-nav-inner'
          style={{
            maxWidth: '1160px',
            margin: '0 auto',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}>
          <a
            href='/'
            onMouseEnter={() => setBrandHovered(true)}
            onMouseLeave={() => setBrandHovered(false)}
            data-cursor='INDEX'
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '12px',
              textDecoration: 'none',
              color: 'var(--theme-ink, #121212)',
              minWidth: 0,
            }}>
            <span
              style={{
                width: '9px',
                height: '9px',
                flexShrink: 0,
                backgroundColor: `var(--theme-accent, ${accentColor})`,
                display: 'inline-block',
              }}
            />
            <span
              style={{
                fontFamily: "'Plus Jakarta Sans', sans-serif",
                fontWeight: 800,
                fontSize: '0.95rem',
                letterSpacing: '-0.03em',
                whiteSpace: 'nowrap',
              }}>
              <RollingText
                hovered={brandHovered}
                hoverColor={`var(--theme-accent, ${accentColor})`}>
                {brandName}
              </RollingText>
            </span>
            <span
              className='hud-clock'
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '10px',
                color: 'var(--theme-muted, #5A5A54)',
                letterSpacing: '0.08em',
                whiteSpace: 'nowrap',
              }}>
              {locationCode} | {clockStr} WIB
            </span>
          </a>

          <div
            className='hud-page-pill'
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '10px',
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: '11px',
              letterSpacing: '0.1em',
            }}>
            <span
              style={{
                color: `var(--theme-accent, ${accentColor})`,
                fontWeight: 700,
              }}>
              {currentNav.num}
            </span>
            <span style={{ color: 'var(--theme-muted, #5A5A54)' }}>
              | {totalPagesStr}
            </span>
            <span
              style={{
                color: 'var(--theme-ink, #121212)',
                fontWeight: 700,
                borderLeft: '1px solid var(--theme-border, #D6D3C9)',
                paddingLeft: '10px',
              }}>
              {currentNav.label}
            </span>
          </div>

          <div className='hud-actions'>
            {showCta && (
              <a
                href={cleanCtaHref}
                className='hud-cta-btn'
                data-cursor='OPEN'
                onMouseEnter={() => setBriefHovered(true)}
                onMouseLeave={() => setBriefHovered(false)}
                style={{
                  fontFamily: '"JetBrains Mono", monospace',
                  fontSize: '11px',
                  letterSpacing: '0.08em',
                  color: 'var(--theme-ink, #121212)',
                  textDecoration: 'none',
                  border: '1px solid var(--theme-ink, #121212)',
                  padding: '5px 11px',
                  whiteSpace: 'nowrap',
                }}>
                <RollingText
                  hovered={briefHovered}
                  hoverColor={`var(--theme-accent, ${accentColor})`}>
                  {cleanCtaLabel}
                </RollingText>
              </a>
            )}

            <span
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '13px',
                fontWeight: 700,
                color: 'var(--theme-ink, #121212)',
                minWidth: '42px',
                textAlign: 'right',
              }}>
              {String(scrollPct).padStart(3, '0')}%
            </span>

            <button
              type='button'
              onClick={() => setMenuOpen((prev) => !prev)}
              aria-label={
                menuOpen ? 'Close navigation menu' : 'Open navigation menu'
              }
              data-cursor={menuOpen ? 'CLOSE' : 'MENU'}
              style={{
                width: '36px',
                height: '32px',
                flexShrink: 0,
                backgroundColor: menuOpen
                  ? `var(--theme-accent, ${accentColor})`
                  : 'var(--theme-ink, #121212)',
                color: 'var(--theme-bg, #F4F3EF)',
                border: 'none',
                cursor: 'pointer',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '5px',
                transition: 'background-color 0.25s ease',
              }}>
              <span
                style={{
                  width: '16px',
                  height: '1.5px',
                  backgroundColor: 'var(--theme-bg, #F4F3EF)',
                  transform: menuOpen
                    ? 'translateY(3.2px) rotate(45deg)'
                    : 'none',
                  transition: 'transform 0.25s ease',
                }}
              />
              <span
                style={{
                  width: '16px',
                  height: '1.5px',
                  backgroundColor: 'var(--theme-bg, #F4F3EF)',
                  transform: menuOpen
                    ? 'translateY(-3.2px) rotate(-45deg)'
                    : 'none',
                  transition: 'transform 0.25s ease',
                }}
              />
            </button>
          </div>
        </div>

        {/* Unified Scroll Progress Ruler */}
        <div
          style={{
            position: 'relative',
            height: '7px',
            width: '100%',
            backgroundColor: 'transparent',
            borderTop: '1px solid var(--theme-border, rgba(18, 18, 18, 0.14))',
            backgroundImage:
              'repeating-linear-gradient(to right, var(--theme-dot, rgba(18,18,18,0.28)) 0px, var(--theme-dot, rgba(18,18,18,0.28)) 1px, transparent 1px, transparent 14px)',
          }}>
          <motion.div
            style={{
              scaleX: smoothProgress,
              transformOrigin: '0% 50%',
              height: '100%',
              backgroundColor: `var(--theme-accent, ${accentColor})`,
            }}
          />
        </div>
      </header>

      {/* Fullscreen Curtain Menu */}
      <AnimatePresence>
        {menuOpen && (
          <motion.div
            className='hud-curtain-shell'
            initial={{ clipPath: 'inset(0% 0% 100% 0%)' }}
            animate={{ clipPath: 'inset(0% 0% 0% 0%)' }}
            exit={{ clipPath: 'inset(0% 0% 100% 0%)' }}
            transition={{ duration: 0.72, ease: EDITORIAL_EASE }}
            style={{
              position: 'fixed',
              inset: 0,
              backgroundColor: '#121212',
              color: '#F4F3EF',
              zIndex: 105,
              paddingTop: 'clamp(64px, 10vh, 84px)',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              backgroundImage:
                'radial-gradient(rgba(244,243,239,0.08) 1px, transparent 1px)',
              backgroundSize: '18px 18px',
            }}>
            <div
              className='hud-curtain-grid'
              style={{
                maxWidth: '1160px',
                width: '100%',
                margin: '0 auto',
                padding: '16px 0',
              }}>
              <div onMouseLeave={() => setHoveredIdx(null)}>
                {navLinks.map((item, idx) => {
                  const isHovered = hoveredIdx === idx;
                  return (
                    <div
                      key={`${item.href}-${idx}`}
                      style={{
                        overflow: 'hidden',
                        borderBottom: '1px solid #2A2A27',
                      }}>
                      <motion.a
                        href={item.href}
                        className='hud-curtain-row'
                        onMouseEnter={() => setHoveredIdx(idx)}
                        onClick={(e) => {
                          if (isInternalPath(item.href)) {
                            e.preventDefault();
                            if (window.location.pathname === item.href) {
                              setMenuOpen(false);
                              return;
                            }
                            navigateSpa(item.href);
                          } else {
                            setMenuOpen(false);
                          }
                        }}
                        initial={{ y: '105%', rotateZ: 1.5, opacity: 0 }}
                        animate={{ y: '0%', rotateZ: 0, opacity: 1 }}
                        exit={{ y: '105%', opacity: 0 }}
                        transition={{
                          delay: 0.1 + idx * 0.06,
                          duration: 0.6,
                          ease: EDITORIAL_EASE,
                        }}
                        style={{
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          gap: '12px',
                          textDecoration: 'none',
                          color: '#F4F3EF',
                        }}>
                        <div
                          style={{
                            display: 'flex',
                            alignItems: 'baseline',
                            gap: 'clamp(12px, 2vw, 20px)',
                            minWidth: 0,
                          }}>
                          <span
                            style={{
                              fontFamily: "'JetBrains Mono', monospace",
                              fontSize: '12px',
                              color: accentColor,
                              flexShrink: 0,
                            }}>
                            {item.num}
                          </span>
                          <span
                            className='hud-curtain-link-title'
                            style={{
                              fontFamily: "'Plus Jakarta Sans', sans-serif",
                              fontWeight: 800,
                              letterSpacing: '-0.04em',
                            }}>
                            <RollingText
                              hovered={isHovered}
                              hoverColor={accentColor}>
                              {item.label}
                            </RollingText>
                          </span>
                        </div>
                        <span
                          style={{
                            fontFamily: "'JetBrains Mono', monospace",
                            fontSize: '11px',
                            color: isHovered ? accentColor : '#8C8C84',
                            textAlign: 'right',
                            flexShrink: 0,
                          }}>
                          {item.sub}
                        </span>
                      </motion.a>
                    </div>
                  );
                })}
              </div>

              {/* Right Column: Directory Inspector + Continuous Light-Dark Slider */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{
                  delay: 0.32,
                  duration: 0.55,
                  ease: EDITORIAL_EASE,
                }}>
                <div
                  style={{
                    border: '1px solid #2A2A27',
                    backgroundColor: 'rgba(18, 18, 18, 0.88)',
                    padding: 'clamp(16px, 3vw, 30px)',
                    minHeight: 'clamp(190px, 26vh, 250px)',
                    display: 'flex',
                    flexDirection: 'column',
                  }}>
                  <div
                    style={{
                      display: 'grid',
                      minWidth: 0,
                      width: '100%',
                    }}>
                    {/* Ghost sizers: mengunci tinggi kotak berdasarkan item nav terpanjang */}
                    {inspectorSizerItems.map((item, sIdx) => (
                      <div
                        key={`inspector-sizer-${item.href || sIdx}-${item.num || sIdx}`}
                        aria-hidden='true'
                        style={{
                          gridArea: '1 / 1',
                          display: 'flex',
                          flexDirection: 'column',
                          visibility: 'hidden',
                          pointerEvents: 'none',
                          userSelect: 'none',
                          minWidth: 0,
                          width: '100%',
                        }}>
                        <div style={inspectorEyebrowStyle}>
                          <span style={{ flexShrink: 0 }}>
                            DIRECTORY INSPECTOR |
                          </span>
                          <span>{item.num}</span>
                        </div>
                        <div
                          style={{
                            marginTop: '10px',
                            paddingBottom: '0.12em',
                            paddingRight: '0.08em',
                          }}>
                          <div style={inspectorTitleStyle}>
                            {item.label} — {item.sub}
                          </div>
                        </div>
                        <div
                          style={{
                            marginTop: '10px',
                            marginBottom: '16px',
                            paddingBottom: '0.08em',
                          }}>
                          <p style={inspectorDescStyle}>
                            {item.desc ||
                              'Navigasi langsung ke bagian terkait.'}
                          </p>
                        </div>
                      </div>
                    ))}

                    {/* Active wave-masked content (selaras dengan Case Inspector di Home) */}
                    <div
                      style={{
                        gridArea: '1 / 1',
                        display: 'flex',
                        flexDirection: 'column',
                        minWidth: 0,
                        width: '100%',
                      }}>
                      <div
                        style={{
                          ...inspectorEyebrowStyle,
                          overflow: 'hidden',
                        }}>
                        <span style={{ flexShrink: 0 }}>
                          DIRECTORY INSPECTOR |
                        </span>
                        <span
                          style={{
                            display: 'inline-block',
                            overflow: 'hidden',
                            verticalAlign: 'bottom',
                          }}>
                          <AnimatePresence mode='wait' initial={false}>
                            <motion.span
                              key={`nav-num-${activeInspectorKey}`}
                              initial={{ y: '115%', skewY: 2.5, opacity: 0 }}
                              animate={{ y: '0%', skewY: 0, opacity: 1 }}
                              exit={{
                                y: '-110%',
                                opacity: 0,
                                transition: {
                                  duration: 0.18,
                                  ease: EDITORIAL_EASE,
                                },
                              }}
                              transition={{
                                duration: 0.42,
                                ease: EDITORIAL_EASE,
                              }}
                              style={{ display: 'inline-block' }}>
                              {activeNavMeta.num}
                            </motion.span>
                          </AnimatePresence>
                        </span>
                      </div>

                      <AnimatePresence mode='wait' initial={false}>
                        <motion.div
                          key={`nav-inspector-${activeInspectorKey}`}
                          style={{
                            display: 'flex',
                            flexDirection: 'column',
                            minWidth: 0,
                            width: '100%',
                          }}>
                          <div
                            style={{
                              overflow: 'hidden',
                              marginTop: '10px',
                              paddingBottom: '0.12em',
                              paddingRight: '0.08em',
                            }}>
                            <motion.div
                              initial={{ y: '115%', skewY: 2.5, opacity: 0 }}
                              animate={{ y: '0%', skewY: 0, opacity: 1 }}
                              exit={{
                                y: '-110%',
                                opacity: 0,
                                transition: {
                                  duration: 0.18,
                                  ease: EDITORIAL_EASE,
                                },
                              }}
                              transition={{
                                duration: 0.48,
                                delay: 0.06,
                                ease: EDITORIAL_EASE,
                              }}
                              style={inspectorTitleStyle}>
                              {activeNavMeta.label} — {activeNavMeta.sub}
                            </motion.div>
                          </div>

                          <div
                            style={{
                              overflow: 'hidden',
                              marginTop: '10px',
                              marginBottom: '16px',
                              paddingBottom: '0.08em',
                            }}>
                            <motion.p
                              initial={{ y: '115%', skewY: 2, opacity: 0 }}
                              animate={{ y: '0%', skewY: 0, opacity: 1 }}
                              exit={{
                                y: '-110%',
                                opacity: 0,
                                transition: {
                                  duration: 0.18,
                                  ease: EDITORIAL_EASE,
                                },
                              }}
                              transition={{
                                duration: 0.52,
                                delay: 0.12,
                                ease: EDITORIAL_EASE,
                              }}
                              style={inspectorDescStyle}>
                              {activeNavMeta.desc ||
                                'Navigasi langsung ke bagian terkait.'}
                            </motion.p>
                          </div>
                        </motion.div>
                      </AnimatePresence>
                    </div>
                  </div>
                  <div
                    style={{
                      marginTop: 'auto',
                      paddingTop: '12px',
                      borderTop: '1px solid #2A2A27',
                      display: 'flex',
                      justifyContent: 'space-between',
                      flexWrap: 'wrap',
                      gap: '8px',
                      fontFamily: "'JetBrains Mono', monospace",
                      fontSize: '11px',
                      color: '#8C8C84',
                    }}>
                    <span>{locationCode} | WIB</span>
                    <span>PYTHON · DATA · WEB</span>
                  </div>
                </div>

                <AmbientLuminanceSlider
                  value={themeIntensity}
                  onChange={handleIntensityChange}
                  accentColor={accentColor}
                />
              </motion.div>
            </div>

            <div
              style={{
                maxWidth: '1160px',
                width: '100%',
                margin: '0 auto',
                padding: '14px 0 max(20px, env(safe-area-inset-bottom))',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                flexWrap: 'wrap',
                gap: '12px',
                borderTop: '1px solid #2A2A27',
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '11px',
                color: '#8C8C84',
              }}>
              {cleanStatusText ? (
                <span>● {cleanStatusText}</span>
              ) : (
                <span aria-hidden='true' />
              )}
              {Array.isArray(socialLinks) &&
                socialLinks.filter(
                  (s) => s && typeof s.url === 'string' && s.url.trim(),
                ).length > 0 && (
                  <div
                    style={{
                      display: 'flex',
                      gap: '18px',
                      flexWrap: 'wrap',
                      alignItems: 'center',
                    }}>
                    {socialLinks
                      .filter(
                        (s) => s && typeof s.url === 'string' && s.url.trim(),
                      )
                      .map((s, idx) => (
                        <RollingLink
                          key={s.key || s.url || idx}
                          href={s.url.trim()}
                          isExternal={true}
                          hoverColor={accentColor}
                          style={{ color: idx === 0 ? '#F4F3EF' : '#B8B8B0' }}>
                          {s.short_label || s.label || 'LINK'}
                        </RollingLink>
                      ))}
                  </div>
                )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}

/**
-OUTER FRAMER: RESPONSIVE SQUARE PIXEL-MATRIX CURTAIN + ANIMATED ROUTE STAMP
 */
const MINI_PIXEL_SPIRAL = [0, 1, 2, 5, 8, 7, 6, 3, 4];

function getResponsiveSquareGrid() {
  if (typeof window === 'undefined') {
    return { cols: 10, rows: 6 };
  }
  const w = window.innerWidth || 390;
  const h = window.innerHeight || 844;
  const targetTilePx = Math.max(76, Math.min(130, Math.min(w, h) / 5.5));
  return {
    cols: Math.max(4, Math.round(w / targetTilePx)),
    rows: Math.max(4, Math.round(h / targetTilePx)),
  };
}

export function PageTransition({
  children,
  pageKey,
  curtainColor = '#121212',
  className = '',
  style = {},
}) {
  const [grid, setGrid] = useState(() => getResponsiveSquareGrid());
  const hadPreloaderRef = useRef(
    typeof window !== 'undefined' && Boolean(window.__mhdPreloaderActive),
  );
  const initialPreloadKeyRef = useRef(
    typeof window !== 'undefined' &&
      window.__mhdPreloaderActive &&
      String(pageKey || '').trim()
      ? pageKey
      : null,
  );
  const [suppressedKey, setSuppressedKey] = useState(
    () => initialPreloadKeyRef.current,
  );
  const [preloaderRunning, setPreloaderRunning] = useState(() =>
    typeof window !== 'undefined'
      ? Boolean(window.__mhdPreloaderActive)
      : false,
  );

  useLayoutEffect(() => {
    if (typeof window === 'undefined') return;
    if (!String(pageKey || '').trim()) return;

    if (window.__mhdLenis) {
      window.__mhdLenis.scrollTo(0, { immediate: true });
    } else {
      window.scrollTo({ top: 0, behavior: 'instant' });
    }
  }, [pageKey]);

  useEffect(() => {
    if (typeof window === 'undefined') return;

    const onPreloaderStart = () => {
      const pending = !String(pageKey || '').trim();
      hadPreloaderRef.current = true;
      setPreloaderRunning(true);
      if (!pending) {
        if (initialPreloadKeyRef.current === null) {
          initialPreloadKeyRef.current = pageKey;
        }
        setSuppressedKey(pageKey);
      }
    };
    const onPreloaderDone = () => {
      setPreloaderRunning(false);
    };

    window.addEventListener('mhd-preloader-start', onPreloaderStart);
    window.addEventListener('mhd-preloader-done', onPreloaderDone);
    return () => {
      window.removeEventListener('mhd-preloader-start', onPreloaderStart);
      window.removeEventListener('mhd-preloader-done', onPreloaderDone);
    };
  }, [pageKey]);

  useEffect(() => {
    if (typeof window === 'undefined') return;
    const syncGrid = () => setGrid(getResponsiveSquareGrid());
    syncGrid();
    window.addEventListener('resize', syncGrid, { passive: true });
    window.addEventListener('orientationchange', syncGrid);
    return () => {
      window.removeEventListener('resize', syncGrid);
      window.removeEventListener('orientationchange', syncGrid);
    };
  }, []);

  const isPreloadActive =
    preloaderRunning ||
    (typeof window !== 'undefined' && Boolean(window.__mhdPreloaderActive));
  const isPendingKey = !String(pageKey || '').trim();
  const skipTransition =
    isPendingKey || isPreloadActive || suppressedKey === pageKey;

  useEffect(() => {
    if (
      !isPreloadActive &&
      suppressedKey !== null &&
      String(pageKey || '').trim() &&
      pageKey !== suppressedKey
    ) {
      setSuppressedKey(null);
    }
  }, [isPreloadActive, pageKey, suppressedKey]);

  const rawRoute = String(pageKey || '').replace(/^\/+|\/+$/g, '');
  const routeLabel = rawRoute
    ? rawRoute.split('/').pop().replace(/-/g, ' ').toUpperCase()
    : 'INDEX';

  const totalCells = grid.cols * grid.rows;
  const cells = Array.from({ length: totalCells }, (_, idx) => {
    const row = Math.floor(idx / grid.cols);
    const col = idx % grid.cols;

    const upwardWave =
      grid.rows > 1 ? (grid.rows - 1 - row) / (grid.rows - 1) : 0;
    const centerSpread =
      grid.cols > 1
        ? Math.abs(col - (grid.cols - 1) / 2) / ((grid.cols - 1) / 2)
        : 0;

    const pseudoJitter = ((row * 7 + col * 13) % 11) * 0.015;
    const delay = 0.05 + upwardWave * 0.24 + centerSpread * 0.06 + pseudoJitter;
    const isAccentSpark = (row * grid.cols + col) % 13 === 4;

    return { id: idx, delay, isAccentSpark };
  });

  return (
    <div
      style={{
        position: 'relative',
        minHeight: '100dvh',
        backgroundColor: 'var(--theme-bg, #F4F3EF)',
        color: 'var(--theme-ink, #121212)',
      }}>
      {/* Hanya tampil saat perpindahan halaman di luar sesi preload */}
      {!skipTransition && (
        <div
          key={`pixel-curtain-${pageKey}`}
          aria-hidden='true'
          style={{
            position: 'fixed',
            inset: 0,
            zIndex: 120,
            pointerEvents: 'none',
            display: 'grid',
            gridTemplateColumns: `repeat(${grid.cols}, 1fr)`,
            gridTemplateRows: `repeat(${grid.rows}, 1fr)`,
            overflow: 'hidden',
          }}>
          {cells.map((cell) => (
            <motion.div
              key={cell.id}
              initial={{ scale: 1.05 }}
              animate={{ scale: 0 }}
              transition={{
                duration: 0.44,
                delay: cell.delay,
                ease: EDITORIAL_EASE,
              }}
              style={{
                position: 'relative',
                width: '100%',
                height: '100%',
                backgroundColor: curtainColor,
                transformOrigin: 'center center',
                willChange: 'transform',
              }}>
              {cell.isAccentSpark && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: [0, 1, 1] }}
                  transition={{
                    duration: 0.28,
                    delay: Math.max(0, cell.delay - 0.06),
                    ease: 'linear',
                  }}
                  style={{
                    position: 'absolute',
                    inset: 0,
                    backgroundColor: 'var(--theme-accent, #D94E28)',
                  }}
                />
              )}
            </motion.div>
          ))}

          {/* Animated 3x3 Pixel Loader + Route Telemetry Label */}
          <motion.div
            initial={{ opacity: 1, y: 0 }}
            animate={{ opacity: [1, 1, 0], y: [0, 0, -10] }}
            transition={{
              duration: 0.48,
              times: [0, 0.58, 1],
              ease: EDITORIAL_EASE,
            }}
            style={{
              position: 'fixed',
              inset: 0,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '12px',
              pointerEvents: 'none',
            }}></motion.div>
        </div>
      )}

      <motion.main
        key={`content-${pageKey}`}
        initial={skipTransition ? false : { opacity: 0, y: 14 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{
          duration: skipTransition ? 0 : 0.62,
          delay: skipTransition ? 0 : 0.16,
          ease: EDITORIAL_EASE,
        }}
        className={className}
        style={style}>
        {children}
      </motion.main>
    </div>
  );
}

/**
 * INNER GSAP: HAIRLINE DRAW (.gsap-line), REVEAL (.gsap-reveal) & OPTICAL FOCUS (.gsap-blur-focus)
 */
export function EditorialSection({
  children,
  enableScroll = false,
  className = '',
  style = {},
}) {
  const containerRef = useRef(null);

  useEffect(() => {
    if (!containerRef.current) return;

    const preloaderActive =
      typeof window !== 'undefined' &&
      !sessionStorage.getItem('mhd_preloader_done');
    const mountDelay = preloaderActive ? 1.25 : 0.2;

    const ctx = gsap.context(() => {
      const scrollConfig = enableScroll
        ? {
            scrollTrigger: {
              trigger: containerRef.current,
              start: 'top 82%',
              once: true,
            },
          }
        : {};

      const lines = containerRef.current.querySelectorAll('.gsap-line');
      if (lines.length > 0) {
        gsap.fromTo(
          lines,
          { scaleX: 0, transformOrigin: 'left center' },
          {
            scaleX: 1,
            duration: 0.9,
            ease: 'expo.out',
            stagger: 0.08,
            delay: enableScroll ? 0 : mountDelay,
            ...scrollConfig,
          },
        );
      }

      const reveals = containerRef.current.querySelectorAll('.gsap-reveal');
      if (reveals.length > 0) {
        gsap.fromTo(
          reveals,
          { y: 24, opacity: 0 },
          {
            y: 0,
            opacity: 1,
            duration: 0.8,
            ease: 'expo.out',
            stagger: 0.08,
            delay: enableScroll ? 0 : mountDelay,
            ...scrollConfig,
          },
        );
      }

      const blurFocus =
        containerRef.current.querySelectorAll('.gsap-blur-focus');
      if (blurFocus.length > 0) {
        gsap.fromTo(
          blurFocus,
          {
            y: 16,
            opacity: 0.04,
            filter: 'blur(14px)',
            willChange: 'filter, opacity, transform',
          },
          {
            y: 0,
            opacity: 1,
            filter: 'blur(0px)',
            duration: 1.05,
            ease: 'power2.out',
            stagger: 0.18,
            delay: enableScroll ? 0 : mountDelay + 0.12,
            clearProps: 'willChange',
            ...scrollConfig,
          },
        );
      }
    }, containerRef);

    return () => ctx.revert();
  }, [enableScroll]);

  return (
    <section
      ref={containerRef}
      className={className}
      style={style}>
      {children}
    </section>
  );
}

/**
 * LINE-BY-LINE BLUR-TO-SHARP + WAVE REVEAL (HOME HERO DESC & ABOUT PAGE)
 */

function splitIntoVisualLines(text, maxChars = 68) {
  if (!text) return [];
  const words = String(text).trim().split(/\s+/);
  const out = [];
  let line = '';
  for (const w of words) {
    if (!line) {
      line = w;
    } else if ((line + ' ' + w).length <= maxChars) {
      line += ' ' + w;
    } else {
      out.push(line);
      line = w;
    }
  }
  if (line) out.push(line);
  return out;
}

/**
 *LINE-BY-LINE BLUR-TO-SHARP SCROLL SCRUB REVEAL
 */
export function LineBlurWaveText({
  lines = [],
  text = '',
  maxChars = 68,
  triggerMode = 'scroll', // "scroll" | "mount"
  delay = 0.25,
  fontSize = '1.08rem',
  lineHeight = 1.65,
  color = 'var(--theme-muted, #5A5A54)',
  letterSpacing = 'normal',
  maxWidth = '640px',
  enableUnderline = false,
  underlineColor = '',
}) {
  const wrapRef = useRef(null);
  const [dynamicMaxChars, setDynamicMaxChars] = useState(maxChars);

  useEffect(() => {
    const el = wrapRef.current;
    if (!el || typeof ResizeObserver === 'undefined') return;
    const updateChars = () => {
      const w = el.getBoundingClientRect().width;
      if (w > 0) {
        const estimated = Math.max(26, Math.min(maxChars, Math.floor(w / 9.5)));
        setDynamicMaxChars((prev) => (prev === estimated ? prev : estimated));
      }
    };
    updateChars();
    const ro = new ResizeObserver(updateChars);
    ro.observe(el);
    return () => ro.disconnect();
  }, [maxChars]);

  const rawText =
    text && text.trim().length > 0
      ? text
      : Array.isArray(lines)
        ? lines.join(' ')
        : '';

  const resolvedLines =
    Array.isArray(lines) && lines.length > 0 && dynamicMaxChars >= maxChars - 6
      ? lines
      : splitIntoVisualLines(rawText, dynamicMaxChars);
  const linesKey = resolvedLines.join('|');
  const resolvedUnderlineColor =
    underlineColor && underlineColor.trim().length > 0
      ? underlineColor
      : 'var(--theme-accent, #D94E28)';

  useEffect(() => {
    if (!wrapRef.current) return;

    const prefersReduced =
      typeof window !== 'undefined' &&
      window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;

    const ctx = gsap.context(() => {
      const lineEls = wrapRef.current.querySelectorAll('.blur-wave-line');
      const underlineEls = enableUnderline
        ? wrapRef.current.querySelectorAll('.blur-wave-underline-text')
        : [];
      if (lineEls.length === 0) return;

      if (prefersReduced) {
        gsap.set(lineEls, { y: 0, filter: 'blur(0px)', opacity: 1 });
        if (underlineEls.length > 0) {
          gsap.set(underlineEls, { '--ul-p': '100%' });
        }
        return;
      }

      if (triggerMode === 'scroll') {
        const heroHost = enableUnderline
          ? wrapRef.current.closest('[data-hero-circuit-host]')
          : null;

        const tl = gsap.timeline({
          scrollTrigger: heroHost
            ? {
                trigger: heroHost,
                start: 'top top',
                end: 'bottom 18%',
                scrub: 0.55,
                invalidateOnRefresh: true,
              }
            : {
                trigger: wrapRef.current,
                start: 'top 80%',
                end: 'top 34%',
                scrub: 0.65,
                invalidateOnRefresh: true,
              },
        });

        if (enableUnderline && underlineEls.length > 0) {
          const blurDur = 0.36;
          const blurStagger = 0.09;
          const blurTotal =
            blurDur + Math.max(0, lineEls.length - 1) * blurStagger;
          const ulStart = blurTotal + 0.1;

          tl.fromTo(
            lineEls,
            {
              y: 12,
              filter: 'blur(11px)',
              opacity: 0.18,
            },
            {
              y: 0,
              filter: 'blur(0px)',
              opacity: 1,
              duration: blurDur,
              stagger: blurStagger,
              ease: 'power1.out',
            },
            0,
          );

          tl.fromTo(
            underlineEls,
            { '--ul-p': '0%' },
            {
              '--ul-p': '100%',
              duration: 0.52,
              stagger: 0.28,
              ease: 'power2.inOut',
            },
            ulStart,
          );
        } else {
          tl.fromTo(
            lineEls,
            {
              y: 14,
              filter: 'blur(12px)',
              opacity: 0.14,
            },
            {
              y: 0,
              filter: 'blur(0px)',
              opacity: 1,
              duration: 1,
              stagger: 0.45,
              ease: 'none',
            },
            0,
          );
        }
      } else {
        gsap.fromTo(
          lineEls,
          {
            y: 14,
            filter: 'blur(12px)',
            opacity: 0.08,
          },
          {
            y: 0,
            filter: 'blur(0px)',
            opacity: 1,
            delay,
            duration: 0.95,
            ease: 'power2.out',
            stagger: 0.15,
          },
        );

        if (underlineEls.length > 0) {
          gsap.fromTo(
            underlineEls,
            { '--ul-p': '0%' },
            {
              '--ul-p': '100%',
              delay: delay + 0.18,
              duration: 0.85,
              ease: 'power3.out',
              stagger: 0.15,
            },
          );
        }
      }
    }, wrapRef);

    scheduleScrollTriggerRefresh(180);

    return () => {
      ctx.revert();
    };
  }, [triggerMode, delay, linesKey, enableUnderline]);

  return (
    <div
      ref={wrapRef}
      style={{
        display: 'flex',
        flexDirection: 'column',
        gap: enableUnderline ? '7px' : '4px',
        width: '100%',
        maxWidth,
      }}>
      {resolvedLines.map((line, idx) => (
        <div
          key={idx}
          style={{
            paddingBottom: enableUnderline ? '4px' : '3px',
          }}>
          <div
            className='blur-wave-line'
            style={{
              fontSize,
              lineHeight,
              color,
              letterSpacing,
              transformOrigin: 'left bottom',
              willChange: 'transform, filter, opacity',
            }}>
            {enableUnderline ? (
              <span
                className='blur-wave-underline-text'
                style={{
                  '--ul-p': '0%',
                  '--ul-color': resolvedUnderlineColor,
                }}>
                {line}
              </span>
            ) : (
              line
            )}
          </div>
        </div>
      ))}
    </div>
  );
}
/**
 * PIXEL-MATRIX 5x7 GLYPH DICTIONARY
 */
const PIXEL_GLYPHS = {
  A: [
    [0, 1, 1, 1, 0],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
  ],
  B: [
    [1, 1, 1, 1, 0],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 1, 1, 1, 0],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 1, 1, 1, 0],
  ],
  C: [
    [0, 1, 1, 1, 1],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [0, 1, 1, 1, 1],
  ],
  D: [
    [1, 1, 1, 1, 0],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 1, 1, 1, 0],
  ],
  E: [
    [1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [1, 1, 1, 1, 0],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [1, 1, 1, 1, 1],
  ],
  F: [
    [1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [1, 1, 1, 1, 0],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
  ],
  G: [
    [0, 1, 1, 1, 1],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [1, 0, 1, 1, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [0, 1, 1, 1, 1],
  ],
  H: [
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
  ],
  I: [
    [1, 1, 1, 1, 1],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [1, 1, 1, 1, 1],
  ],
  J: [
    [0, 0, 1, 1, 1],
    [0, 0, 0, 1, 0],
    [0, 0, 0, 1, 0],
    [0, 0, 0, 1, 0],
    [1, 0, 0, 1, 0],
    [1, 0, 0, 1, 0],
    [0, 1, 1, 0, 0],
  ],
  K: [
    [1, 0, 0, 0, 1],
    [1, 0, 0, 1, 0],
    [1, 0, 1, 0, 0],
    [1, 1, 0, 0, 0],
    [1, 0, 1, 0, 0],
    [1, 0, 0, 1, 0],
    [1, 0, 0, 0, 1],
  ],
  L: [
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [1, 1, 1, 1, 1],
  ],
  M: [
    [1, 0, 0, 0, 1],
    [1, 1, 0, 1, 1],
    [1, 0, 1, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
  ],
  N: [
    [1, 0, 0, 0, 1],
    [1, 1, 0, 0, 1],
    [1, 0, 1, 0, 1],
    [1, 0, 0, 1, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
  ],
  O: [
    [0, 1, 1, 1, 0],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [0, 1, 1, 1, 0],
  ],
  P: [
    [1, 1, 1, 1, 0],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 1, 1, 1, 0],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
  ],
  Q: [
    [0, 1, 1, 1, 0],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 1, 0, 1],
    [1, 0, 0, 1, 0],
    [0, 1, 1, 0, 1],
  ],
  R: [
    [1, 1, 1, 1, 0],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 1, 1, 1, 0],
    [1, 0, 1, 0, 0],
    [1, 0, 0, 1, 0],
    [1, 0, 0, 0, 1],
  ],
  S: [
    [0, 1, 1, 1, 1],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [0, 1, 1, 1, 0],
    [0, 0, 0, 0, 1],
    [0, 0, 0, 0, 1],
    [1, 1, 1, 1, 0],
  ],
  T: [
    [1, 1, 1, 1, 1],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
  ],
  U: [
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [0, 1, 1, 1, 0],
  ],
  V: [
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [0, 1, 0, 1, 0],
    [0, 0, 1, 0, 0],
  ],
  W: [
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 1, 0, 1],
    [1, 1, 0, 1, 1],
    [1, 0, 0, 0, 1],
  ],
  X: [
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [0, 1, 0, 1, 0],
    [0, 0, 1, 0, 0],
    [0, 1, 0, 1, 0],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
  ],
  Y: [
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [0, 1, 0, 1, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
  ],
  Z: [
    [1, 1, 1, 1, 1],
    [0, 0, 0, 0, 1],
    [0, 0, 0, 1, 0],
    [0, 0, 1, 0, 0],
    [0, 1, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [1, 1, 1, 1, 1],
  ],
  0: [
    [0, 1, 1, 1, 0],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 1, 1],
    [1, 0, 1, 0, 1],
    [1, 1, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [0, 1, 1, 1, 0],
  ],
  1: [
    [0, 0, 1, 0, 0],
    [0, 1, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 1, 1, 1, 0],
  ],
  2: [
    [0, 1, 1, 1, 0],
    [1, 0, 0, 0, 1],
    [0, 0, 0, 0, 1],
    [0, 0, 1, 1, 0],
    [0, 1, 0, 0, 0],
    [1, 0, 0, 0, 0],
    [1, 1, 1, 1, 1],
  ],
  3: [
    [1, 1, 1, 1, 0],
    [0, 0, 0, 0, 1],
    [0, 0, 0, 0, 1],
    [0, 1, 1, 1, 0],
    [0, 0, 0, 0, 1],
    [0, 0, 0, 0, 1],
    [1, 1, 1, 1, 0],
  ],
  4: [
    [0, 0, 0, 1, 0],
    [0, 0, 1, 1, 0],
    [0, 1, 0, 1, 0],
    [1, 0, 0, 1, 0],
    [1, 1, 1, 1, 1],
    [0, 0, 0, 1, 0],
    [0, 0, 0, 1, 0],
  ],
  5: [
    [1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0],
    [1, 1, 1, 1, 0],
    [0, 0, 0, 0, 1],
    [0, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [0, 1, 1, 1, 0],
  ],
  6: [
    [0, 1, 1, 1, 0],
    [1, 0, 0, 0, 0],
    [1, 1, 1, 1, 0],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [0, 1, 1, 1, 0],
  ],
  7: [
    [1, 1, 1, 1, 1],
    [0, 0, 0, 0, 1],
    [0, 0, 0, 1, 0],
    [0, 0, 1, 0, 0],
    [0, 1, 0, 0, 0],
    [0, 1, 0, 0, 0],
    [0, 1, 0, 0, 0],
  ],
  8: [
    [0, 1, 1, 1, 0],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [0, 1, 1, 1, 0],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [0, 1, 1, 1, 0],
  ],
  9: [
    [0, 1, 1, 1, 0],
    [1, 0, 0, 0, 1],
    [1, 0, 0, 0, 1],
    [0, 1, 1, 1, 1],
    [0, 0, 0, 0, 1],
    [0, 0, 0, 0, 1],
    [0, 1, 1, 1, 0],
  ],
  '-': [
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [1, 1, 1, 1, 1],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
  ],
  '.': [
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 1, 1, 0, 0],
    [0, 1, 1, 0, 0],
  ],
  '&': [
    [0, 1, 1, 0, 0],
    [1, 0, 0, 1, 0],
    [1, 0, 1, 0, 0],
    [0, 1, 0, 0, 0],
    [1, 0, 1, 0, 1],
    [1, 0, 0, 1, 0],
    [0, 1, 1, 0, 1],
  ],
  ' ': [
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
  ],
  ',': [
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 1, 0, 0, 0],
  ],
  '!': [
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 1, 0, 0],
  ],
  '?': [
    [0, 1, 1, 1, 0],
    [1, 0, 0, 0, 1],
    [0, 0, 0, 0, 1],
    [0, 0, 1, 1, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 1, 0, 0],
  ],
  "'": [
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 1, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
  ],
  ':': [
    [0, 0, 0, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0],
  ],
  '/': [
    [0, 0, 0, 0, 1],
    [0, 0, 0, 1, 0],
    [0, 0, 0, 1, 0],
    [0, 0, 1, 0, 0],
    [0, 1, 0, 0, 0],
    [0, 1, 0, 0, 0],
    [1, 0, 0, 0, 0],
  ],
  '+': [
    [0, 0, 0, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [1, 1, 1, 1, 1],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0],
  ],
};

/**
 * HIGH-DENSITY JUMBO PIXEL HERO ("SAPERE AUDE" — 10-PIXEL STROKE THICKNESS + 3D CURSOR WAVE)
 * Subdivides each 5x7 glyph by 10x10 -> 50x70 grid per character (10 micro-pixels thick per stroke!)
 */
export function JumboPixelHero({
  lines = ['SAPERE', 'AUDE'],
  accentWord = 'AUDE',
  accentColor = '#D94E28',
  enableScroll = true,
  sub = 10,
  maxHeightPx = 0,
  autoWrap = false,
}) {
  const wrapRef = useRef(null);
  const canvasRef = useRef(null);
  const pointerRef = useRef({ x: -9999, y: -9999, active: false });
  const colorsRef = useRef({ ink: '#121212', accent: accentColor });
  const scrollTargetRef = useRef(0);
  const [portalTarget, setPortalTarget] = useState(null);

  useEffect(() => {
    if (typeof document === 'undefined') return;
    const findPortalTarget = () => {
      const wrap = wrapRef.current;
      const navHeader =
        document.querySelector('.hud-nav-inner')?.closest('header') ||
        document.querySelector('header');
      if (navHeader && navHeader.parentElement && wrap) {
        let node = navHeader.parentElement;
        while (node && node !== document.body && !node.contains(wrap)) {
          node = node.parentElement;
        }
        if (node && node !== document.body) return node;
      }
      return document.querySelector('.radix-themes') || document.body;
    };
    setPortalTarget(findPortalTarget());
  }, []);

  // Sync canvas colors whenever theme intensity slider OR CMS accent changes
  useEffect(() => {
    const syncColors = (e) => {
      if (typeof window === 'undefined') return;
      const detailTheme = e && e.detail && e.detail.theme;
      const styles = getComputedStyle(document.documentElement);
      const inkVal =
        (detailTheme && detailTheme.ink) ||
        styles.getPropertyValue('--theme-ink').trim() ||
        '#121212';
      const accVal =
        (detailTheme && detailTheme.accent) ||
        styles.getPropertyValue('--theme-accent').trim() ||
        accentColor;
      colorsRef.current = { ink: inkVal, accent: accVal };
    };
    syncColors();
    window.addEventListener('mhd-theme-change', syncColors);
    return () => window.removeEventListener('mhd-theme-change', syncColors);
  }, [accentColor]);

  // Precompute 10x subdivided micro-pixel coordinates (stroke thickness = 10 micro-pixels)
  const effSub = Math.max(3, Math.min(12, Math.round(Number(sub) || 10)));
  const effMaxH = Math.max(0, Number(maxHeightPx) || 0);
  const linesKey = Array.isArray(lines)
    ? lines.map((l) => String(l ?? '')).join('\u0000')
    : String(lines ?? '');

  const matrixData = useMemo(() => {
    const SUB = effSub; // subdivided micro-pixels per base glyph cell
    const CHAR_COLS = 5 * SUB;
    const CHAR_ROWS = 7 * SUB;
    const CHAR_GAP_UNITS = SUB;
    const LINE_GAP_UNITS = Math.round(SUB * 1.6);

    const rawLines = linesKey
      ? linesKey
          .split('\u0000')
          .map((s) => s.trim().replace(/\s+/g, ' ').toUpperCase())
          .filter(Boolean)
      : [];

    let renderLines = rawLines;
    if (autoWrap && rawLines.length === 1) {
      const full = rawLines[0];
      const words = full.split(' ');
      if (words.length >= 2 && full.length > 10) {
        if (full.length <= 24 || words.length === 2) {
          let best = [full];
          let bestScore = Infinity;
          for (let k = 1; k < words.length; k++) {
            const l1 = words.slice(0, k).join(' ');
            const l2 = words.slice(k).join(' ');
            const score =
              Math.max(l1.length, l2.length) * 100 +
              Math.abs(l1.length - l2.length);
            if (score < bestScore) {
              bestScore = score;
              best = [l1, l2];
            }
          }
          renderLines = best;
        } else {
          const targetRows = Math.min(3, Math.ceil(full.length / 13));
          const targetLen = Math.ceil(full.length / targetRows);
          const wrapped = [];
          let cur = '';
          words.forEach((w) => {
            if (!cur) {
              cur = w;
            } else if (
              cur.length + 1 + w.length <= targetLen + 2 ||
              wrapped.length >= targetRows - 1
            ) {
              cur += ` ${w}`;
            } else {
              wrapped.push(cur);
              cur = w;
            }
          });
          if (cur) wrapped.push(cur);
          renderLines = wrapped;
        }
      }
    }

    // Word-level accent mask when autoWrap is active (Home & /projects stay line-exact)
    let accentMask = null;
    if (autoWrap && renderLines.length > 0) {
      const joined = renderLines.join(' ');
      const target = String(accentWord || '')
        .trim()
        .replace(/\s+/g, ' ')
        .toUpperCase();
      accentMask = new Array(joined.length).fill(false);
      if (target) {
        const isWordChar = (c) => /[A-Z0-9]/.test(c);
        let searchFrom = 0;
        let matched = false;
        while (searchFrom <= joined.length - target.length) {
          const idx = joined.indexOf(target, searchFrom);
          if (idx === -1) break;
          const endIdx = idx + target.length;
          const beforeOk =
            idx === 0 || !isWordChar(target[0]) || !isWordChar(joined[idx - 1]);
          const afterOk =
            endIdx === joined.length ||
            !isWordChar(target[target.length - 1]) ||
            !isWordChar(joined[endIdx]);
          if (beforeOk && afterOk) {
            for (let k = idx; k < endIdx; k++) accentMask[k] = true;
            matched = true;
          }
          searchFrom = idx + 1;
        }
        if (!matched) {
          const idx = joined.indexOf(target);
          if (idx !== -1) {
            for (let k = idx; k < idx + target.length; k++) accentMask[k] = true;
          }
        }
      }
    }

    const activePixels = [];
    let maxCols = 0;

    renderLines.forEach((word) => {
      const chars = word.split('');
      const lineWidthUnits =
        chars.length * CHAR_COLS +
        Math.max(0, chars.length - 1) * CHAR_GAP_UNITS;
      if (lineWidthUnits > maxCols) maxCols = lineWidthUnits;
    });

    const totalRows =
      renderLines.length * CHAR_ROWS +
      Math.max(0, renderLines.length - 1) * LINE_GAP_UNITS;

    let idCounter = 0;
    let charCursor = 0;
    renderLines.forEach((word, lineIdx) => {
      const chars = word.split('');
      const isAccentLine =
        word.trim().toUpperCase() ===
        String(accentWord || '')
          .trim()
          .toUpperCase();
      const yOffsetUnits = lineIdx * (CHAR_ROWS + LINE_GAP_UNITS);

      chars.forEach((ch, charIdx) => {
        const isAccentChar = accentMask
          ? Boolean(accentMask[charCursor + charIdx])
          : isAccentLine;
        const glyph = PIXEL_GLYPHS[ch] || PIXEL_GLYPHS[' '];
        if (!glyph) return;
        const xOffsetUnits = charIdx * (CHAR_COLS + CHAR_GAP_UNITS);

        for (let r = 0; r < 7; r++) {
          for (let c = 0; c < 5; c++) {
            const isOn = glyph[r][c] === 1;
            for (let sr = 0; sr < SUB; sr++) {
              for (let sc = 0; sc < SUB; sc++) {
                const gx = xOffsetUnits + c * SUB + sc;
                const gy = yOffsetUnits + r * SUB + sr;
                if (!isOn) {
                  continue;
                }

                // Deterministic uniform hash (hindari pola garis diagonal)
                const h1 = (((idCounter + 1) * 2654435761) >>> 0) / 4294967295;
                const h2 = (((idCounter + 17) * 1597334677) >>> 0) / 4294967295;
                const angle = h1 * Math.PI * 2;
                const scatterDist = 110 + h2 * 240;

                // Normalized position relative to title center (-0.5 .. 0.5)
                const nx = gx / Math.max(1, maxCols) - 0.5;
                const ny = gy / Math.max(1, totalRows) - 0.5;
                const centerDist = Math.sqrt(nx * nx + ny * ny);

                // Radial exit direction biased outward + slightly upward like embers
                const radialAngle = Math.atan2(ny, nx) + (h1 - 0.5) * 1.45;
                const exitDist = 115 + h2 * 240 + centerDist * 155;
                const edgeBias = Math.min(1, centerDist * 1.45);

                // Sebagian besar piksel langsung ikut pecah di awal scroll (0 .. 0.18)
                const breakStart = Math.max(
                  0,
                  Math.min(
                    0.18,
                    (1 - edgeBias) * 0.09 + h1 * 0.07 + (ny + 0.5) * 0.03,
                  ),
                );

                activePixels.push({
                  gx,
                  gy,
                  isAccent: isAccentChar,
                  scatterX: Math.cos(angle) * scatterDist,
                  scatterY: Math.sin(angle) * scatterDist,
                  delayFactor: centerDist * 0.42 + h1 * 0.14,
                  exitX: Math.cos(radialAngle) * exitDist,
                  exitY: Math.sin(radialAngle) * exitDist - (28 + h2 * 64),
                  breakStart,
                  isEmber: isAccentChar || h2 > 0.36,
                  isGlow: h1 > 0.74, // ~26% piksel jadi halo berpendar (tetap ringan 60fps)
                  flickerPhase: h2 * Math.PI * 2,
                  flickerSpeed: 2.2 + h1 * 2.6,
                });
                idCounter++;
              }
            }
          }
        }
      });
      charCursor += chars.length + 1;
    });

    return { activePixels, maxCols, totalRows };
  }, [linesKey, accentWord, effSub, autoWrap]);

  // Bind ScrollTrigger dua arah (pecah saat keluar hero, regroup saat balik)
  useEffect(() => {
    const wrap = wrapRef.current;
    if (!wrap || typeof window === 'undefined') return undefined;

    const prefersReduced = window.matchMedia?.(
      '(prefers-reduced-motion: reduce)',
    ).matches;

    if (
      !enableScroll ||
      prefersReduced ||
      typeof ScrollTrigger === 'undefined'
    ) {
      scrollTargetRef.current = 0;
      return undefined;
    }

    const heroHost = wrap.closest('[data-hero-circuit-host]');
    const triggerEl = heroHost || wrap;

    const st = ScrollTrigger.create({
      trigger: triggerEl,
      start: () => {
        const topDoc = triggerEl.getBoundingClientRect().top + window.scrollY;
        const clamped = Math.max(
          0,
          Math.min(Math.round(window.innerHeight * 0.25), Math.round(topDoc)),
        );
        return `top ${clamped}px`;
      },
      end: 'bottom top',
      scrub: true,
      invalidateOnRefresh: true,
      onUpdate: (self) => {
        scrollTargetRef.current = self.progress;
      },
      onRefresh: (self) => {
        scrollTargetRef.current = self.progress;
      },
    });
    scrollTargetRef.current = st.progress || 0;

    let refreshTimer = null;
    const scheduleRefresh = () => {
      if (refreshTimer) window.clearTimeout(refreshTimer);
      refreshTimer = window.setTimeout(() => {
        if (typeof ScrollTrigger !== 'undefined') ScrollTrigger.refresh();
      }, 160);
    };
    window.addEventListener('resize', scheduleRefresh, { passive: true });
    window.addEventListener('orientationchange', scheduleRefresh, {
      passive: true,
    });
    scheduleRefresh();

    return () => {
      if (refreshTimer) window.clearTimeout(refreshTimer);
      window.removeEventListener('resize', scheduleRefresh);
      window.removeEventListener('orientationchange', scheduleRefresh);
      st.kill();
    };
  }, [enableScroll, matrixData]);

  useEffect(() => {
    const canvas = canvasRef.current;
    const wrap = wrapRef.current;
    if (!portalTarget || !canvas || !wrap || typeof window === 'undefined') {
      return undefined;
    }

    const ctx = canvas.getContext('2d');
    const prefersReduced = window.matchMedia?.(
      '(prefers-reduced-motion: reduce)',
    ).matches;

    let width = 0;
    let height = 0;
    let canvasW = 0;
    let canvasH = 0;
    let pitch = 3;
    let pxSize = 2.15;
    let padX = 4;
    let padY = 10;
    let smoothScroll = scrollTargetRef.current;
    let clearedWhenOut = false;

    const resize = () => {
      const rect = wrap.getBoundingClientRect();
      width = Math.max(200, rect.width);

      const maxByWidth = (width - 8) / Math.max(1, matrixData.maxCols);
      const isShortLandscape =
        window.innerHeight < 540 && window.innerWidth > window.innerHeight;
      const maxByHeight =
        effMaxH > 0
          ? Math.max(
              88,
              (isShortLandscape
                ? Math.min(effMaxH, window.innerHeight * 0.36)
                : effMaxH) - 20,
            ) / Math.max(1, matrixData.totalRows)
          : isShortLandscape
            ? Math.max(130, window.innerHeight * 0.44 - 20) /
              Math.max(1, matrixData.totalRows)
            : maxByWidth;

      pitch = Math.max(0.72, Math.min(maxByWidth, maxByHeight));
      pxSize = Math.max(0.65, pitch * 0.74);
      height = Math.ceil(matrixData.totalRows * pitch + 20);
      padX = 4;
      padY = 10;

      const hKey = String(height);
      if (wrap.dataset.h !== hKey) {
        wrap.style.height = `${height}px`;
        wrap.dataset.h = hKey;
      }

      canvasW = Math.max(
        1,
        document.documentElement.clientWidth || window.innerWidth,
      );
      canvasH = Math.max(1, window.innerHeight);

      const dpr = Math.min(
        canvasW * canvasH > 1000000 ? 1.5 : 2,
        window.devicePixelRatio || 1,
      );
      canvas.width = Math.floor(canvasW * dpr);
      canvas.height = Math.floor(canvasH * dpr);
      canvas.style.width = `${canvasW}px`;
      canvas.style.height = `${canvasH}px`;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      clearedWhenOut = false;
    };

    const drawStatic = () => {
      const rect = wrap.getBoundingClientRect();
      ctx.clearRect(0, 0, canvasW, canvasH);
      if (rect.bottom < -40 || rect.top > canvasH + 40) return;

      const originX = rect.left + padX;
      const originY = rect.top + padY;
      const { ink, accent } = colorsRef.current;

      ctx.globalAlpha = 1;
      for (let i = 0; i < matrixData.activePixels.length; i++) {
        const p = matrixData.activePixels[i];
        const drawX = originX + p.gx * pitch;
        const drawY = originY + p.gy * pitch;
        if (
          drawX < -pxSize ||
          drawX > canvasW + pxSize ||
          drawY < -pxSize ||
          drawY > canvasH + pxSize
        ) {
          continue;
        }
        ctx.fillStyle = p.isAccent ? accent : ink;
        ctx.fillRect(drawX, drawY, pxSize, pxSize);
      }
    };

    resize();
    const vv = window.visualViewport;
    const onWinResize = () => {
      resize();
      if (prefersReduced) drawStatic();
    };
    const ro = new ResizeObserver(onWinResize);
    ro.observe(wrap);
    window.addEventListener('resize', onWinResize, { passive: true });
    window.addEventListener('orientationchange', onWinResize, {
      passive: true,
    });
    if (vv) vv.addEventListener('resize', onWinResize, { passive: true });
    const settleId = window.setTimeout(onWinResize, 220);

    const cleanupResize = () => {
      window.clearTimeout(settleId);
      ro.disconnect();
      window.removeEventListener('resize', onWinResize);
      window.removeEventListener('orientationchange', onWinResize);
      if (vv) vv.removeEventListener('resize', onWinResize);
    };

    if (prefersReduced) {
      let staticRaf = 0;
      const onStaticScroll = () => {
        if (staticRaf) return;
        staticRaf = requestAnimationFrame(() => {
          staticRaf = 0;
          drawStatic();
        });
      };
      const onThemeStatic = (e) => {
        const detailTheme = e && e.detail && e.detail.theme;
        const styles = getComputedStyle(document.documentElement);
        colorsRef.current = {
          ink:
            (detailTheme && detailTheme.ink) ||
            styles.getPropertyValue('--theme-ink').trim() ||
            '#121212',
          accent:
            (detailTheme && detailTheme.accent) ||
            styles.getPropertyValue('--theme-accent').trim() ||
            accentColor,
        };
        drawStatic();
      };
      drawStatic();
      window.addEventListener('scroll', onStaticScroll, { passive: true });
      window.addEventListener('mhd-theme-change', onThemeStatic);
      return () => {
        if (staticRaf) cancelAnimationFrame(staticRaf);
        cleanupResize();
        window.removeEventListener('scroll', onStaticScroll);
        window.removeEventListener('mhd-theme-change', onThemeStatic);
      };
    }

    const startTime = performance.now();
    let rafId;

    const render = (now) => {
      const elapsed = (now - startTime) / 1000;
      const t = now * 0.0042;
      const ptr = pointerRef.current;
      const { ink, accent } = colorsRef.current;

      const target = enableScroll ? scrollTargetRef.current : 0;
      const diff = target - smoothScroll;
      if (Math.abs(diff) < 0.0008) {
        smoothScroll = target;
      } else {
        smoothScroll += diff * 0.24;
      }

      const burstP =
        smoothScroll <= 0 ? 0 : Math.min(1, Math.pow(smoothScroll, 0.62));

      const isFullyOut = burstP > 0.992 && target > 0.992 && !ptr.active;
      if (isFullyOut) {
        if (!clearedWhenOut) {
          ctx.clearRect(0, 0, canvasW, canvasH);
          clearedWhenOut = true;
        }
        rafId = requestAnimationFrame(render);
        return;
      }
      clearedWhenOut = false;

      const rect = wrap.getBoundingClientRect();
      const originX = rect.left + padX;
      const originY = rect.top + padY;

      const scatterScale = Math.max(0.45, Math.min(1.15, width / 1100));
      const hasScrollScatter = burstP > 0.004;

      ctx.clearRect(0, 0, canvasW, canvasH);

      const radius = Math.max(95, width * 0.17);
      const radiusSq = radius * radius;
      const edgePad = Math.max(
        12,
        Math.min(28, Math.min(canvasW, canvasH) * 0.03),
      );
      const cullPad = 24;

      for (let i = 0; i < matrixData.activePixels.length; i++) {
        const p = matrixData.activePixels[i];
        const baseX = originX + p.gx * pitch;
        const baseY = originY + p.gy * pitch;

        const localT = Math.max(
          0,
          Math.min(1, (elapsed - p.delayFactor) / 0.85),
        );
        const ease = localT === 1 ? 1 : 1 - Math.pow(2, -10 * localT);

        let drawX = baseX + p.scatterX * (1 - ease);
        let drawY = baseY + p.scatterY * (1 - ease);
        let size = pxSize * (0.35 + 0.65 * ease);
        let alpha = 0.15 + 0.85 * ease;
        let fill = p.isAccent ? accent : ink;

        if (ptr.active && ease > 0.85 && burstP < 0.35) {
          const dx = drawX - ptr.x;
          const dy = drawY - ptr.y;
          const distSq = dx * dx + dy * dy;

          if (distSq < radiusSq) {
            const dist = Math.sqrt(distSq);
            const falloff = 1 - dist / radius;
            const smoothFalloff = falloff * falloff * (3 - 2 * falloff);
            const rippleFade = 1 - burstP / 0.35;
            const wave = Math.sin(dist * 0.075 - t * 2.6);

            const lift = smoothFalloff * rippleFade * (14 + wave * 8);
            const invDist = 1 / (dist + 1);
            drawX += dx * invDist * smoothFalloff * rippleFade * (7 + wave * 3);
            drawY +=
              dy * invDist * smoothFalloff * rippleFade * (7 + wave * 3) -
              lift * 0.65;
            size =
              pxSize * (1 + smoothFalloff * rippleFade * (0.45 + wave * 0.12));

            if (smoothFalloff > 0.36) {
              fill = accent;
            }
          }
        }

        if (hasScrollScatter) {
          const localBreak = Math.max(
            0,
            Math.min(1, (burstP - p.breakStart) / 0.62),
          );
          if (localBreak > 0) {
            const breakEase = Math.pow(localBreak, 0.72);
            const shimmer =
              0.5 + 0.5 * Math.sin(t * p.flickerSpeed + p.flickerPhase);

            drawX += p.exitX * breakEase * scatterScale;
            drawY += p.exitY * breakEase * scatterScale;

            const exitFade = Math.max(0, 1 - Math.pow(localBreak, 2.8));
            alpha *= exitFade * (0.82 + 0.18 * shimmer);

            // Fade halus hanya di tepi viewport, tidak lagi terpotong batas Hero
            const edgeMin = Math.min(
              drawX,
              canvasW - drawX,
              drawY,
              canvasH - drawY,
            );
            if (edgeMin < edgePad) {
              const edgeRaw = Math.max(0, edgeMin / edgePad);
              const blend = Math.min(1, localBreak * 2.2);
              alpha *= 1 - (1 - edgeRaw) * blend;
            }
            if (alpha <= 0.015) continue;

            if (
              drawX < -cullPad ||
              drawX > canvasW + cullPad ||
              drawY < -cullPad ||
              drawY > canvasH + cullPad
            ) {
              continue;
            }

            size *= 1 + breakEase * (0.38 + shimmer * 0.28) - localBreak * 0.38;

            if (p.isEmber && localBreak > 0.08) {
              fill = accent;
            }

            if (p.isGlow && localBreak > 0.04 && localBreak < 0.96) {
              const glowPulse = 0.62 + 0.38 * shimmer;
              const glowSize = size * (2.6 + breakEase * 2.1 * glowPulse);
              const gOff = (glowSize - size) * 0.5;
              ctx.globalAlpha = Math.min(
                0.36,
                (0.16 + breakEase * 0.24) * glowPulse * (1 - localBreak * 0.62),
              );
              ctx.fillStyle = accent;
              ctx.fillRect(drawX - gOff, drawY - gOff, glowSize, glowSize);
            }
          }
        } else if (
          drawX < -cullPad ||
          drawX > canvasW + cullPad ||
          drawY < -cullPad ||
          drawY > canvasH + cullPad
        ) {
          continue;
        }

        ctx.globalAlpha = alpha;
        ctx.fillStyle = fill;
        ctx.fillRect(drawX, drawY, size, size);
      }

      ctx.globalAlpha = 1;
      rafId = requestAnimationFrame(render);
    };

    rafId = requestAnimationFrame(render);
    return () => {
      cleanupResize();
      cancelAnimationFrame(rafId);
    };
  }, [matrixData, enableScroll, portalTarget, effMaxH]);

  const updatePointer = (clientX, clientY) => {
    pointerRef.current = {
      x: clientX,
      y: clientY,
      active: true,
    };
  };

  return (
    <>
      <div
        ref={wrapRef}
        onMouseMove={(e) => updatePointer(e.clientX, e.clientY)}
        onMouseLeave={() => {
          pointerRef.current = { x: -9999, y: -9999, active: false };
        }}
        onTouchStart={(e) => {
          if (e.touches && e.touches[0]) {
            updatePointer(e.touches[0].clientX, e.touches[0].clientY);
          }
        }}
        onTouchMove={(e) => {
          if (e.touches && e.touches[0]) {
            updatePointer(e.touches[0].clientX, e.touches[0].clientY);
          }
        }}
        onTouchEnd={() => {
          pointerRef.current = { x: -9999, y: -9999, active: false };
        }}
        data-cursor='3D PIXEL FIELD'
        style={{
          position: 'relative',
          width: '100%',
          overflow: 'visible',
          padding: '6px 0',
          cursor: 'crosshair',
          userSelect: 'none',
        }}
      />
      {portalTarget
        ? createPortal(
            <canvas
              ref={canvasRef}
              aria-hidden='true'
              style={{
                position: 'fixed',
                left: 0,
                top: 0,
                display: 'block',
                pointerEvents: 'none',
                zIndex: 15,
              }}
            />,
            portalTarget,
          )
        : null}
    </>
  );
}
/**
 * WAVE-MASKED HEADLINE REVEAL + INTERACTIVE WORD HOVER
 */
export function WaveTextReveal({
  lines = [],
  accentWord = '',
  accentColor = '#D94E28',
  delay = 0.18,
  interactive = true,
}) {
  const containerRef = useRef(null);
  const [hoveredWordKey, setHoveredWordKey] = useState(null);
  const linesKey = Array.isArray(lines) ? lines.join('|') : '';

  useEffect(() => {
    if (!containerRef.current) return;
    const ctx = gsap.context(() => {
      const rows = containerRef.current.querySelectorAll('.wave-line');
      if (rows.length === 0) return;
      gsap.fromTo(
        rows,
        {
          yPercent: 118,
          skewY: 3.2,
          rotateZ: 1.4,
          opacity: 0,
        },
        {
          yPercent: 0,
          skewY: 0,
          rotateZ: 0,
          opacity: 1,
          duration: 0.95,
          delay,
          ease: 'expo.out',
          stagger: 0.13,
        },
      );
    }, containerRef);

    return () => ctx.revert();
  }, [linesKey, delay]);

  return (
    <div
      ref={containerRef}
      style={{ display: 'flex', flexDirection: 'column', gap: '2px' }}>
      {lines.map((line, lineIdx) => {
        const words = line.split(' ');
        return (
          <div
            key={lineIdx}
            style={{
              overflow: 'hidden',
              paddingBottom: '8px',
            }}>
            <div
              className='wave-line'
              style={{
                transformOrigin: 'left bottom',
                fontFamily: "'Plus Jakarta Sans', sans-serif",
                fontSize: 'clamp(2.4rem, 5.6vw, 4.9rem)',
                fontWeight: 700,
                letterSpacing: '-0.04em',
                lineHeight: 1.02,
                color: 'var(--theme-ink, #121212)',
                display: 'flex',
                flexWrap: 'wrap',
                gap: '0.26em',
              }}>
              {words.map((word, wIdx) => {
                const key = `${lineIdx}-${wIdx}`;
                const cleanWord = word.replace(/[.,!?]/g, '');
                const isAccent =
                  accentWord &&
                  cleanWord.toLowerCase() === accentWord.toLowerCase();
                const isHovered = interactive && hoveredWordKey === key;

                return (
                  <motion.span
                    key={key}
                    className={isAccent ? 'wave-word is-accent' : 'wave-word'}
                    onMouseEnter={() => interactive && setHoveredWordKey(key)}
                    onMouseLeave={() => interactive && setHoveredWordKey(null)}
                    animate={
                      isHovered ? { y: -6, skewX: -4 } : { y: 0, skewX: 0 }
                    }
                    transition={{ type: 'spring', stiffness: 360, damping: 22 }}
                    style={{
                      display: 'inline-block',
                      cursor: interactive ? 'default' : 'inherit',
                      color: isHovered
                        ? accentColor || 'var(--theme-accent, #D94E28)'
                        : isAccent
                          ? accentColor || 'var(--theme-accent, #D94E28)'
                          : 'var(--theme-ink, #121212)',
                      fontFamily: isAccent
                        ? "'Instrument Serif', Georgia, serif"
                        : "'Plus Jakarta Sans', sans-serif",
                      fontStyle: isAccent ? 'italic' : 'normal',
                      fontWeight: isAccent ? 400 : 700,
                      fontSize: isAccent
                        ? 'clamp(2.8rem, 6.4vw, 5.5rem)'
                        : 'inherit',
                      transition: 'color 0.22s ease',
                    }}>
                    {word}
                  </motion.span>
                );
              })}
            </div>
          </div>
        );
      })}
    </div>
  );
}

/**
 * CASE INSPECTOR MEDIA & INFINITE ANIMATED CHART SUITE
 * Supports Image, Video (direct file or YouTube/Vimeo), and 8 selectable infinite-loop SVG charts.
 */
export const DEFAULT_CHART_PRESETS = [
  { value: 'telemetry_line', label: '01 | Telemetry Wave & Drift Line' },
  { value: 'cluster_scatter', label: '02 | Dynamic Cluster Scatter' },
  { value: 'equalizer_bar', label: '03 | Harmonic Distribution Bars' },
  { value: 'radar_matrix', label: '04 | 6-Axis Capability Radar' },
  { value: 'sankey_flow', label: '05 | Pipeline Stream Flow' },
  { value: 'heatmap_grid', label: '06 | Correlation Heatmap Matrix' },
  {
    value: 'candlestick_volatility',
    label: '07 | Range & Volatility Candles',
  },
  { value: 'neural_topology', label: '08 | Layered Inference Graph' },
];

function resolvePresetKey(item) {
  const explicit = (item?.chart_preset || '').trim().toLowerCase();
  if (explicit) return explicit;

  // Backward-compatible fallback based on existing project id/category
  const hint = `${item?.id || ''} ${item?.category || ''}`.toLowerCase();
  if (
    hint.includes('scatter') ||
    hint.includes('cluster') ||
    hint.includes('ml')
  ) {
    return 'cluster_scatter';
  }
  if (
    hint.includes('bar') ||
    hint.includes('salary') ||
    hint.includes('score')
  ) {
    return 'equalizer_bar';
  }
  if (
    hint.includes('radar') ||
    hint.includes('skill') ||
    hint.includes('audit')
  ) {
    return 'radar_matrix';
  }
  if (
    hint.includes('flow') ||
    hint.includes('pipeline') ||
    hint.includes('etl')
  ) {
    return 'sankey_flow';
  }
  if (
    hint.includes('heat') ||
    hint.includes('matrix') ||
    hint.includes('regional')
  ) {
    return 'heatmap_grid';
  }
  if (
    hint.includes('candle') ||
    hint.includes('cost') ||
    hint.includes('finance')
  ) {
    return 'candlestick_volatility';
  }
  if (
    hint.includes('neural') ||
    hint.includes('graph') ||
    hint.includes('ai')
  ) {
    return 'neural_topology';
  }
  return 'telemetry_line';
}

function getEmbedVideoUrl(url) {
  if (!url) return null;
  const ytMatch = url.match(
    /(?:youtube\.com\/(?:watch\?v=|embed\/|shorts\/)|youtu\.be\/)([A-Za-z0-9_-]{6,})/,
  );
  if (ytMatch) {
    const id = ytMatch[1];
    return `https://www.youtube.com/embed/${id}?autoplay=1&mute=1&loop=1&playlist=${id}&controls=0&modestbranding=1&rel=0`;
  }
  const vimeoMatch = url.match(/vimeo\.com\/(?:video\/)?(\d+)/);
  if (vimeoMatch) {
    return `https://player.vimeo.com/video/${vimeoMatch[1]}?autoplay=1&muted=1&loop=1&background=1`;
  }
  return null;
}

const CHART_KEYFRAMES_CSS = `
  @keyframes mhdFlowDash {
    to { stroke-dashoffset: -120; }
  }
  @keyframes mhdFlowDashReverse {
    to { stroke-dashoffset: 120; }
  }
  @keyframes mhdScanSweepX {
    0%, 100% { transform: translateX(0px); }
    50% { transform: translateX(268px); }
  }
  @keyframes mhdBeaconPulse {
    0%, 100% { transform: scale(0.85); opacity: 0.9; }
    50% { transform: scale(1.75); opacity: 0.2; }
  }
  @keyframes mhdLineFloat {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-7px); }
  }
  @keyframes mhdScatterOrbitA {
    0%, 100% { transform: translate(0px, 0px) scale(1); }
    33% { transform: translate(5px, -6px) scale(1.18); }
    66% { transform: translate(-4px, 4px) scale(0.92); }
  }
  @keyframes mhdScatterOrbitB {
    0%, 100% { transform: translate(0px, 0px) scale(1); }
    40% { transform: translate(-6px, -4px) scale(1.22); }
    75% { transform: translate(4px, 5px) scale(0.9); }
  }
  @keyframes mhdSonarRing {
    0% { transform: scale(0.5); opacity: 0.75; }
    100% { transform: scale(2.35); opacity: 0; }
  }
  @keyframes mhdBarEqualizer {
    0%, 100% { transform: scaleY(0.42); }
    35% { transform: scaleY(1.08); }
    70% { transform: scaleY(0.68); }
  }
  @keyframes mhdCapHover {
    0%, 100% { transform: translateY(0px); }
    35% { transform: translateY(-18px); }
    70% { transform: translateY(-7px); }
  }
  @keyframes mhdRadarSpin {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
  }
  @keyframes mhdPolyBreathe {
    0%, 100% { transform: scale(0.94); }
    50% { transform: scale(1.06); }
  }
  @keyframes mhdHeatCell {
    0%, 100% { opacity: 0.16; }
    50% { opacity: 0.92; }
  }
  @keyframes mhdReticleGlide {
    0% { transform: translate(0px, 0px); }
    25% { transform: translate(102px, 28px); }
    50% { transform: translate(170px, 56px); }
    75% { transform: translate(68px, 84px); }
    100% { transform: translate(0px, 0px); }
  }
  @keyframes mhdCandleStretch {
    0%, 100% { transform: scaleY(0.76); }
    50% { transform: scaleY(1.24); }
  }
  @keyframes mhdSynapsePulse {
    0%, 100% { opacity: 0.25; transform: scale(0.9); }
    50% { opacity: 1; transform: scale(1.35); }
  }

  .mhd-anim-box {
    transform-box: fill-box;
    transform-origin: center;
  }
  .mhd-anim-bar {
    transform-box: fill-box;
    transform-origin: 50% 100%;
  }

  @media (prefers-reduced-motion: reduce) {
    .mhd-chart-svg * {
      animation: none !important;
    }
  }
`;

const ProjectChartCanvas = React.memo(function ProjectChartCanvas({
  item,
  accentColor = '#D94E28',
  inkColor = '#F4F3EF',
  mutedColor = '#9E9E96',
  borderColor = '#2E2E2B',
  surfaceColor = '#1B1B19',
}) {
  const preset = resolvePresetKey(item);
  const uid = `${item?.id || 'node'}-${preset}`.replace(/[^a-zA-Z0-9_-]/g, '_');

  return (
    <div
      style={{
        position: 'relative',
        width: '100%',
        height: '100%',
        backgroundColor: surfaceColor,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        overflow: 'hidden',
      }}>
      <style>{CHART_KEYFRAMES_CSS}</style>

      <svg
        className='mhd-chart-svg'
        viewBox='0 0 360 220'
        style={{ width: '100%', height: '100%', display: 'block' }}>
        <defs>
          <pattern
            id={`mhd-grid-${uid}`}
            width='24'
            height='24'
            patternUnits='userSpaceOnUse'>
            <path
              d='M 24 0 L 0 0 0 24'
              fill='none'
              stroke={borderColor}
              strokeWidth='0.7'
              strokeOpacity='0.65'
            />
          </pattern>
          <linearGradient
            id={`mhd-accent-grad-${uid}`}
            x1='0'
            y1='0'
            x2='0'
            y2='1'>
            <stop
              offset='0%'
              stopColor={accentColor}
              stopOpacity='0.34'
            />
            <stop
              offset='100%'
              stopColor={accentColor}
              stopOpacity='0.0'
            />
          </linearGradient>
        </defs>

        {/* Subtle Architectural Grid Backdrop */}
        <rect
          width='360'
          height='220'
          fill={`url(#mhd-grid-${uid})`}
        />

        {/* 1. TELEMETRY LINE */}
        {preset === 'telemetry_line' && (
          <g>
            <path
              d='M 24 148 Q 78 96, 126 118 T 228 74 T 336 52 L 336 176 L 24 176 Z'
              fill={`url(#mhd-accent-grad-${uid})`}
              style={{ animation: 'mhdLineFloat 4.8s ease-in-out infinite' }}
            />
            <path
              d='M 24 156 C 85 142, 130 165, 185 130 C 240 96, 285 124, 336 98'
              fill='none'
              stroke={mutedColor}
              strokeWidth='1.5'
              strokeDasharray='5 5'
              style={{ animation: 'mhdFlowDashReverse 6s linear infinite' }}
            />
            <path
              d='M 24 148 Q 78 96, 126 118 T 228 74 T 336 52'
              fill='none'
              stroke={accentColor}
              strokeWidth='2.8'
              strokeLinecap='round'
              strokeDasharray='18 6'
              style={{ animation: 'mhdFlowDash 2.8s linear infinite' }}
            />
            <g style={{ animation: 'mhdScanSweepX 5.4s ease-in-out infinite' }}>
              <line
                x1='44'
                y1='24'
                x2='44'
                y2='190'
                stroke={inkColor}
                strokeWidth='1'
                strokeDasharray='3 3'
                strokeOpacity='0.55'
              />
              <circle
                className='mhd-anim-box'
                cx='44'
                cy='112'
                r='6'
                fill={accentColor}
                style={{
                  animation: 'mhdBeaconPulse 1.8s ease-in-out infinite',
                }}
              />
              <circle
                cx='44'
                cy='112'
                r='3'
                fill={inkColor}
              />
            </g>
            <circle
              className='mhd-anim-box'
              cx='228'
              cy='74'
              r='8'
              fill='none'
              stroke={accentColor}
              strokeWidth='1.5'
              style={{ animation: 'mhdSonarRing 2.2s ease-out infinite' }}
            />
            <circle
              cx='228'
              cy='74'
              r='3.5'
              fill={accentColor}
            />
          </g>
        )}

        {/* 2. CLUSTER SCATTER */}
        {preset === 'cluster_scatter' && (
          <g>
            <line
              x1='36'
              y1='178'
              x2='324'
              y2='44'
              stroke={mutedColor}
              strokeWidth='1.2'
              strokeDasharray='6 6'
              style={{ animation: 'mhdFlowDash 5s linear infinite' }}
            />
            {[
              { cx: 102, cy: 138, delay: '0s' },
              { cx: 194, cy: 102, delay: '0.8s' },
              { cx: 274, cy: 66, delay: '1.6s' },
            ].map((c, idx) => (
              <g key={idx}>
                <circle
                  className='mhd-anim-box'
                  cx={c.cx}
                  cy={c.cy}
                  r='14'
                  fill='none'
                  stroke={accentColor}
                  strokeWidth='1.3'
                  style={{
                    animation: `mhdSonarRing 2.8s ease-out ${c.delay} infinite`,
                  }}
                />
                <circle
                  cx={c.cx}
                  cy={c.cy}
                  r='4'
                  fill={accentColor}
                />
              </g>
            ))}
            {[
              [84, 126, 3.2, '0s', 'A'],
              [116, 152, 4.0, '0.4s', 'B'],
              [92, 156, 2.8, '0.9s', 'A'],
              [122, 124, 3.6, '1.2s', 'B'],
              [76, 144, 3.1, '0.2s', 'B'],
              [176, 88, 3.5, '0.5s', 'A'],
              [210, 116, 2.9, '1.1s', 'B'],
              [184, 118, 3.8, '0.3s', 'A'],
              [214, 86, 3.3, '1.4s', 'B'],
              [198, 76, 4.1, '0.7s', 'A'],
              [256, 54, 3.0, '0.6s', 'B'],
              [292, 78, 3.7, '1.0s', 'A'],
              [262, 82, 2.7, '1.5s', 'B'],
              [296, 52, 3.4, '0.2s', 'A'],
              [280, 44, 3.9, '0.9s', 'B'],
            ].map(([x, y, r, delay, mode], i) => (
              <circle
                key={i}
                className='mhd-anim-box'
                cx={x}
                cy={y}
                r={r}
                fill={i % 3 === 0 ? accentColor : inkColor}
                fillOpacity={i % 3 === 0 ? 0.92 : 0.72}
                style={{
                  animation: `mhdScatterOrbit${mode} ${3.2 + (i % 4) * 0.45}s ease-in-out ${delay} infinite`,
                }}
              />
            ))}
          </g>
        )}

        {/* 3. EQUALIZER BAR */}
        {preset === 'equalizer_bar' && (
          <g>
            <line
              x1='28'
              y1='182'
              x2='332'
              y2='182'
              stroke={borderColor}
              strokeWidth='1.5'
            />
            <line
              x1='28'
              y1='104'
              x2='332'
              y2='104'
              stroke={accentColor}
              strokeWidth='1.2'
              strokeDasharray='5 5'
              style={{ animation: 'mhdFlowDash 4s linear infinite' }}
            />
            {[46, 68, 92, 118, 134, 122, 96, 74, 110, 138, 126, 88, 62].map(
              (h, idx) => {
                const x = 36 + idx * 22.5;
                const y = 182 - h;
                const isPeak = idx === 3 || idx === 9;
                const dur = `${1.9 + (idx % 5) * 0.28}s`;
                const delay = `${idx * 0.14}s`;
                return (
                  <g key={idx}>
                    <rect
                      className='mhd-anim-bar'
                      x={x}
                      y={y}
                      width='14'
                      height={h}
                      rx='1.5'
                      fill={isPeak ? accentColor : inkColor}
                      fillOpacity={isPeak ? 0.95 : 0.75}
                      style={{
                        animation: `mhdBarEqualizer ${dur} ease-in-out ${delay} infinite`,
                      }}
                    />
                    <rect
                      className='mhd-anim-box'
                      x={x}
                      y={y - 7}
                      width='14'
                      height='2.5'
                      fill={accentColor}
                      style={{
                        animation: `mhdCapHover ${dur} ease-in-out ${delay} infinite`,
                      }}
                    />
                  </g>
                );
              },
            )}
          </g>
        )}

        {/* 4. RADAR MATRIX */}
        {preset === 'radar_matrix' && (
          <g transform='translate(180, 110)'>
            {[26, 52, 78].map((rad, idx) => (
              <polygon
                key={idx}
                points={[0, 1, 2, 3, 4, 5]
                  .map((k) => {
                    const ang = (Math.PI / 3) * k - Math.PI / 2;
                    return `${(Math.cos(ang) * rad).toFixed(1)},${(Math.sin(ang) * rad).toFixed(1)}`;
                  })
                  .join(' ')}
                fill='none'
                stroke={borderColor}
                strokeWidth='1'
              />
            ))}
            {[0, 1, 2, 3, 4, 5].map((k) => {
              const ang = (Math.PI / 3) * k - Math.PI / 2;
              return (
                <line
                  key={k}
                  x1='0'
                  y1='0'
                  x2={(Math.cos(ang) * 82).toFixed(1)}
                  y2={(Math.sin(ang) * 82).toFixed(1)}
                  stroke={borderColor}
                  strokeWidth='1'
                />
              );
            })}
            <g style={{ animation: 'mhdRadarSpin 6s linear infinite' }}>
              <line
                x1='0'
                y1='0'
                x2='0'
                y2='-82'
                stroke={accentColor}
                strokeWidth='2'
              />
              <circle
                cx='0'
                cy='-82'
                r='3'
                fill={accentColor}
              />
            </g>
            <g
              style={{ animation: 'mhdPolyBreathe 3.4s ease-in-out infinite' }}>
              <polygon
                points='0,-66 56,-28 48,38 0,62 -58,30 -44,-34'
                fill={accentColor}
                fillOpacity='0.24'
                stroke={accentColor}
                strokeWidth='2'
              />
              {[
                [0, -66],
                [56, -28],
                [48, 38],
                [0, 62],
                [-58, 30],
                [-44, -34],
              ].map(([vx, vy], i) => (
                <circle
                  key={i}
                  cx={vx}
                  cy={vy}
                  r='3.2'
                  fill={inkColor}
                />
              ))}
            </g>
          </g>
        )}

        {/* 5. SANKEY FLOW */}
        {preset === 'sankey_flow' && (
          <g>
            {[
              {
                d: 'M 42 54 C 115 54, 115 84, 180 84',
                w: 3.2,
                accent: true,
                dur: '2.2s',
              },
              {
                d: 'M 42 110 C 115 110, 115 84, 180 84',
                w: 2,
                accent: false,
                dur: '2.9s',
              },
              {
                d: 'M 42 110 C 115 110, 115 144, 180 144',
                w: 2.6,
                accent: true,
                dur: '2.5s',
              },
              {
                d: 'M 42 166 C 115 166, 115 144, 180 144',
                w: 2,
                accent: false,
                dur: '3.2s',
              },
              {
                d: 'M 180 84 C 245 84, 245 58, 318 58',
                w: 3,
                accent: true,
                dur: '2.0s',
              },
              {
                d: 'M 180 84 C 245 84, 245 114, 318 114',
                w: 2,
                accent: false,
                dur: '2.7s',
              },
              {
                d: 'M 180 144 C 245 144, 245 114, 318 114',
                w: 2.5,
                accent: true,
                dur: '2.4s',
              },
              {
                d: 'M 180 144 C 245 144, 245 168, 318 168',
                w: 2,
                accent: false,
                dur: '3.1s',
              },
            ].map((pipe, idx) => (
              <g key={idx}>
                <path
                  d={pipe.d}
                  fill='none'
                  stroke={borderColor}
                  strokeWidth={pipe.w + 2}
                  strokeOpacity='0.5'
                />
                <path
                  d={pipe.d}
                  fill='none'
                  stroke={pipe.accent ? accentColor : inkColor}
                  strokeWidth={pipe.w}
                  strokeDasharray='12 12'
                  style={{
                    animation: `mhdFlowDash ${pipe.dur} linear infinite`,
                  }}
                />
              </g>
            ))}
            {[
              [42, 54],
              [42, 110],
              [42, 166],
              [180, 84],
              [180, 144],
              [318, 58],
              [318, 114],
              [318, 168],
            ].map(([nx, ny], i) => (
              <g key={i}>
                <circle
                  className='mhd-anim-box'
                  cx={nx}
                  cy={ny}
                  r='6'
                  fill={surfaceColor}
                  stroke={i === 3 || i === 4 ? accentColor : inkColor}
                  strokeWidth='2'
                  style={{
                    animation: `mhdSynapsePulse 2.4s ease-in-out ${i * 0.25}s infinite`,
                  }}
                />
              </g>
            ))}
          </g>
        )}

        {/* 6. HEATMAP GRID */}
        {preset === 'heatmap_grid' && (
          <g>
            {Array.from({ length: 5 }).map((_, r) =>
              Array.from({ length: 8 }).map((__, c) => {
                const x = 44 + c * 34;
                const y = 36 + r * 28;
                const hot = (r + c) % 3 === 0;
                return (
                  <rect
                    key={`${r}-${c}`}
                    x={x}
                    y={y}
                    width='28'
                    height='22'
                    rx='2'
                    fill={hot ? accentColor : inkColor}
                    style={{
                      animation: `mhdHeatCell ${2.4 + ((r + c) % 4) * 0.45}s ease-in-out ${(r * 0.22 + c * 0.15).toFixed(2)}s infinite`,
                    }}
                  />
                );
              }),
            )}
            <rect
              x='42'
              y='34'
              width='32'
              height='26'
              rx='3'
              fill='none'
              stroke={inkColor}
              strokeWidth='2'
              style={{ animation: 'mhdReticleGlide 6.5s ease-in-out infinite' }}
            />
          </g>
        )}

        {/* 7. CANDLESTICK VOLATILITY */}
        {preset === 'candlestick_volatility' && (
          <g>
            <path
              d='M 32 150 Q 110 128, 180 106 T 328 66'
              fill='none'
              stroke={mutedColor}
              strokeWidth='1.6'
              strokeDasharray='6 4'
              style={{ animation: 'mhdFlowDash 3.6s linear infinite' }}
            />
            {[
              [44, 118, 42, true],
              [72, 108, 36, false],
              [100, 96, 48, true],
              [128, 104, 32, false],
              [156, 84, 46, true],
              [184, 78, 38, true],
              [212, 90, 34, false],
              [240, 68, 50, true],
              [268, 62, 36, true],
              [296, 72, 32, false],
              [324, 50, 44, true],
            ].map(([x, top, len, up], idx) => (
              <g
                key={idx}
                className='mhd-anim-box'
                style={{
                  animation: `mhdCandleStretch ${2.2 + (idx % 4) * 0.35}s ease-in-out ${idx * 0.16}s infinite`,
                }}>
                <line
                  x1={x}
                  y1={top - 12}
                  x2={x}
                  y2={top + len + 12}
                  stroke={up ? accentColor : inkColor}
                  strokeWidth='1.4'
                />
                <rect
                  x={x - 6}
                  y={top}
                  width='12'
                  height={len}
                  rx='1.5'
                  fill={up ? accentColor : surfaceColor}
                  stroke={up ? accentColor : inkColor}
                  strokeWidth='1.6'
                />
              </g>
            ))}
          </g>
        )}

        {/* 8. NEURAL TOPOLOGY */}
        {preset === 'neural_topology' && (
          <g>
            {(() => {
              const l1 = [48, 88, 128, 168];
              const l2 = [38, 74, 110, 146, 182];
              const l3 = [68, 110, 152];
              return (
                <>
                  {l1.map((y1, i) =>
                    l2.map((y2, j) => (
                      <line
                        key={`a-${i}-${j}`}
                        x1='74'
                        y1={y1}
                        x2='180'
                        y2={y2}
                        stroke={(i + j) % 3 === 0 ? accentColor : borderColor}
                        strokeWidth={(i + j) % 3 === 0 ? '1.4' : '0.9'}
                        strokeDasharray={(i + j) % 3 === 0 ? '8 8' : 'none'}
                        style={
                          (i + j) % 3 === 0
                            ? { animation: 'mhdFlowDash 2.4s linear infinite' }
                            : undefined
                        }
                      />
                    )),
                  )}
                  {l2.map((y2, i) =>
                    l3.map((y3, j) => (
                      <line
                        key={`b-${i}-${j}`}
                        x1='180'
                        y1={y2}
                        x2='286'
                        y2={y3}
                        stroke={(i + j) % 2 === 0 ? accentColor : borderColor}
                        strokeWidth={(i + j) % 2 === 0 ? '1.4' : '0.9'}
                        strokeDasharray={(i + j) % 2 === 0 ? '8 8' : 'none'}
                        style={
                          (i + j) % 2 === 0
                            ? { animation: 'mhdFlowDash 2.1s linear infinite' }
                            : undefined
                        }
                      />
                    )),
                  )}
                  {l1.map((y, i) => (
                    <circle
                      key={`n1-${i}`}
                      className='mhd-anim-box'
                      cx='74'
                      cy={y}
                      r='5.5'
                      fill={surfaceColor}
                      stroke={inkColor}
                      strokeWidth='2'
                      style={{
                        animation: `mhdSynapsePulse 2.4s ease-in-out ${i * 0.2}s infinite`,
                      }}
                    />
                  ))}
                  {l2.map((y, i) => (
                    <circle
                      key={`n2-${i}`}
                      className='mhd-anim-box'
                      cx='180'
                      cy={y}
                      r='6'
                      fill={surfaceColor}
                      stroke={accentColor}
                      strokeWidth='2'
                      style={{
                        animation: `mhdSynapsePulse 2.4s ease-in-out ${0.4 + i * 0.18}s infinite`,
                      }}
                    />
                  ))}
                  {l3.map((y, i) => (
                    <circle
                      key={`n3-${i}`}
                      className='mhd-anim-box'
                      cx='286'
                      cy={y}
                      r='6.5'
                      fill={accentColor}
                      style={{
                        animation: `mhdSynapsePulse 2.4s ease-in-out ${0.8 + i * 0.25}s infinite`,
                      }}
                    />
                  ))}
                </>
              );
            })()}
          </g>
        )}

        {/* Corner Telemetry Watermark */}
        <text
          x='16'
          y='206'
          fill={mutedColor}
          fontFamily="'JetBrains Mono', monospace"
          fontSize='8.5'
          letterSpacing='0.12em'>
          {`LIVE | ${preset.toUpperCase()}`}
        </text>
      </svg>
    </div>
  );
});

function CaseInspectorMediaFrame({
  item,
  accentColor,
  deckInk,
  deckMuted,
  deckBorder,
  deckSurface,
}) {
  const [mediaError, setMediaError] = useState(false);

  useEffect(() => {
    setMediaError(false);
  }, [item?.id, item?.media_type, item?.media_url]);

  const mode = (item?.media_type || 'chart').trim().toLowerCase();
  const url = (item?.media_url || '').trim();
  const hasValidMedia =
    Boolean(url) && !mediaError && (mode === 'image' || mode === 'video');
  const embedUrl = mode === 'video' ? getEmbedVideoUrl(url) : null;

  if (hasValidMedia && mode === 'image') {
    return (
      <img
        src={url}
        alt={item?.title || 'Case preview'}
        loading='lazy'
        onError={() => setMediaError(true)}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          display: 'block',
        }}
      />
    );
  }

  if (hasValidMedia && mode === 'video') {
    if (embedUrl) {
      return (
        <iframe
          src={embedUrl}
          title={item?.title || 'Case video'}
          allow='autoplay; fullscreen; picture-in-picture'
          style={{
            width: '100%',
            height: '100%',
            border: 'none',
            display: 'block',
            pointerEvents: 'none',
          }}
        />
      );
    }

    return (
      <video
        key={url}
        src={url}
        autoPlay
        loop
        muted
        playsInline
        preload='metadata'
        onError={() => setMediaError(true)}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          display: 'block',
        }}
      />
    );
  }

  return (
    <ProjectChartCanvas
      item={item}
      accentColor={accentColor}
      inkColor={deckInk}
      mutedColor={deckMuted}
      borderColor={deckBorder}
      surfaceColor={deckSurface}
    />
  );
}

export const ProjectVisualArtwork = React.memo(function ProjectVisualArtwork({
  item,
  projectId,
  project_id,
  index = '01',
  title = '',
  category = '',
  mediaType,
  media_type,
  mediaUrl,
  media_url,
  chartPreset,
  chart_preset,
  accentColor = '#D94E28',
  inkColor = '#F4F3EF',
  mutedColor = '#9E9E96',
  borderColor = '#2E2E2B',
  surfaceColor = '#1B1B19',
}) {
  const resolvedItem = item || {
    id: projectId || project_id || 'proj-mbg-telemetry',
    index,
    title: title || `Case ${index}`,
    category,
    media_type: mediaType || media_type || 'chart',
    media_url: mediaUrl || media_url || '',
    chart_preset: chartPreset || chart_preset || '',
  };

  return (
    <CaseInspectorMediaFrame
      item={resolvedItem}
      accentColor={accentColor}
      deckInk={inkColor}
      deckMuted={mutedColor}
      deckBorder={borderColor}
      deckSurface={surfaceColor}
    />
  );
});
/*
- HANGEUL PIXEL PORTAL GATES ("무함마드" ZOOM-IN APERTURE & CLOSING LIFT)
- Responsive across mobile portrait/landscape, desktop, 4K ultrawide, reduced-motion,
- and continuous dark/light theme intensity interpolation (0..100).
 */
const HANGEUL_MUHAMMAD_GLYPHS = [
  // 무 (Mu) — 9x12 symmetric around col 4
  [
    [0, 1, 1, 1, 1, 1, 1, 1, 0],
    [0, 1, 0, 0, 0, 0, 0, 1, 0],
    [0, 1, 0, 0, 0, 0, 0, 1, 0],
    [0, 1, 0, 0, 0, 0, 0, 1, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 1],
    [0, 0, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 0, 0, 0, 0],
  ],
  // 함 (Ham) — 9x12 balanced ㅎ + ㅏ over 7-col batchim ㅁ
  [
    [0, 0, 1, 0, 0, 0, 1, 0, 0],
    [1, 1, 1, 1, 1, 0, 1, 0, 0],
    [0, 0, 0, 0, 0, 0, 1, 0, 0],
    [0, 1, 1, 1, 0, 0, 1, 1, 1],
    [0, 1, 0, 1, 0, 0, 1, 0, 0],
    [0, 1, 1, 1, 0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 0],
    [0, 1, 0, 0, 0, 0, 0, 1, 0],
    [0, 1, 0, 0, 0, 0, 0, 1, 0],
    [0, 1, 0, 0, 0, 0, 0, 1, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 0],
  ],
  // 마 (Ma) — 9x12 proportional 5x7 ㅁ beside full-height ㅏ
  [
    [0, 0, 0, 0, 0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0, 0, 1, 0, 0],
    [1, 1, 1, 1, 1, 0, 1, 0, 0],
    [1, 0, 0, 0, 1, 0, 1, 0, 0],
    [1, 0, 0, 0, 1, 0, 1, 0, 0],
    [1, 0, 0, 0, 1, 0, 1, 1, 1],
    [1, 0, 0, 0, 1, 0, 1, 0, 0],
    [1, 0, 0, 0, 1, 0, 1, 0, 0],
    [1, 1, 1, 1, 1, 0, 1, 0, 0],
    [0, 0, 0, 0, 0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0, 0, 1, 0, 0],
  ],
  // 드 (Deu) — 9x12 7-col ㄷ aligned over full-width ㅡ
  [
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 0],
    [0, 1, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 1],
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
  ],
];

// 420x guarantees 100% viewport coverage from 320px phones up to 3840px 4K ultrawide displays
const HANGEUL_MAX_ZOOM = 420;

// 8 jamo-level assembly groups (2 per syllable) — low DOM overhead, crisp SVG user-space motion
const HANGEUL_PART_SPECS = [
  { id: '0a', initX: -4.2, initY: -3.6, start: 0.0, dur: 0.16 }, // 무: top ㅁ
  { id: '0b', initX: -2.4, initY: 4.2, start: 0.05, dur: 0.16 }, // 무: bottom ㅜ
  { id: '1a', initX: 0.0, initY: -4.8, start: 0.07, dur: 0.17 }, // 함: top ㅎ+ㅏ
  { id: '1b', initX: 0.0, initY: 4.8, start: 0.12, dur: 0.16 }, // 함: batchim ㅁ
  { id: '2a', initX: -3.0, initY: -1.6, start: 0.11, dur: 0.16 }, // 마: left ㅁ
  { id: '2b', initX: 5.2, initY: 0.0, start: 0.15, dur: 0.17 }, // 마: right ㅏ (zoom origin)
  { id: '3a', initX: 3.6, initY: -3.4, start: 0.16, dur: 0.16 }, // 드: top ㄷ
  { id: '3b', initX: 3.2, initY: 3.8, start: 0.18, dur: 0.14 }, // 드: bottom ㅡ
];

function getHangeulPartId(gIdx, r, c) {
  if (gIdx === 0) return r <= 4 ? '0a' : '0b';
  if (gIdx === 1) return r <= 6 ? '1a' : '1b';
  if (gIdx === 2) return c <= 4 ? '2a' : '2b';
  return r <= 7 ? '3a' : '3b';
}

const HANGEUL_PIXELS = (() => {
  const glyphCols = 9;
  const glyphRows = 12;
  const charGap = 2;
  const active = [];
  const ghost = [];
  const partsMap = {};

  HANGEUL_PART_SPECS.forEach((spec) => {
    partsMap[spec.id] = [];
  });

  HANGEUL_MUHAMMAD_GLYPHS.forEach((matrix, gIdx) => {
    const xOffset = gIdx * (glyphCols + charGap);
    for (let r = 0; r < glyphRows; r++) {
      for (let c = 0; c < glyphCols; c++) {
        const x = xOffset + c;
        if (matrix[r][c] === 1) {
          const pt = { x, y: r, key: `${gIdx}-${r}-${c}` };
          active.push(pt);
          partsMap[getHangeulPartId(gIdx, r, c)].push(pt);
        } else {
          ghost.push({ x, y: r, key: `g-${gIdx}-${r}-${c}` });
        }
      }
    }
  });

  const totalCols = glyphCols * 4 + charGap * 3;
  // Exact center of solid junction pixel on ㅏ of 마 (x = 28, y = 5)
  const originX = (((28 + 0.5) / totalCols) * 100).toFixed(3);
  const originY = (((5 + 0.5) / glyphRows) * 100).toFixed(3);

  return {
    active,
    ghost,
    partsMap,
    cols: totalCols,
    rows: glyphRows,
    originPct: `${originX}% ${originY}%`,
  };
})();

// Calibrated to frame 무함마드 cleanly on 4:3 iPad, 16:10 laptop, 16:9 desktop, & 21:9 ultrawide
const PORTAL_OUTER_LANDSCAPE_TRACES = [
  { id: 'ol-top-l', d: 'M 190 0 V 196 L 276 282 H 490 V 338', dir: 1, ps: 60 },
  {
    id: 'ol-top-r',
    d: 'M 1250 0 V 176 L 1160 266 H 950 V 338',
    dir: 1,
    ps: -80,
  },
  { id: 'ol-mid-l', d: 'M 0 450 H 176 L 216 404 H 366', dir: 1, ps: 0 },
  { id: 'ol-mid-r', d: 'M 1440 450 H 1264 L 1224 496 H 1074', dir: -1, ps: 40 },
  { id: 'ol-bot-l', d: 'M 0 680 H 236 L 296 620 H 520 V 562', dir: 1, ps: -40 },
  {
    id: 'ol-bot-r',
    d: 'M 1440 660 H 1204 L 1140 600 H 920 V 562',
    dir: -1,
    ps: 90,
  },
  {
    id: 'ol-trunk-l',
    d: 'M 410 900 V 742 L 466 686 H 616 V 562',
    dir: -1,
    ps: 20,
  },
  {
    id: 'ol-trunk-r',
    d: 'M 1030 900 V 726 L 968 664 H 824 V 562',
    dir: 1,
    ps: -60,
  },
];

const PORTAL_OUTER_LANDSCAPE_NODES = [
  { cx: 490, cy: 338, r: 4 },
  { cx: 950, cy: 338, r: 4 },
  { cx: 366, cy: 404, r: 4.5 },
  { cx: 1074, cy: 496, r: 4.5 },
  { cx: 520, cy: 562, r: 3.5 },
  { cx: 920, cy: 562, r: 3.5 },
  { cx: 616, cy: 562, r: 4 },
  { cx: 824, cy: 562, r: 4 },
];

// Calibrated to frame 무함마드 cleanly on 320px phones, 390px phones, & 3:4 iPad portrait
const PORTAL_OUTER_PORTRAIT_TRACES = [
  { id: 'op-top-l', d: 'M 68 0 V 214 L 108 254 V 364', dir: 1, ps: 40 },
  { id: 'op-top-r', d: 'M 362 0 V 196 L 322 236 V 364', dir: 1, ps: -60 },
  { id: 'op-edge-l', d: 'M 22 140 V 356 L 44 378', dir: 1, ps: 0 },
  { id: 'op-edge-r', d: 'M 408 760 V 544 L 386 522', dir: -1, ps: 30 },
  { id: 'op-bot-l', d: 'M 54 900 V 660 L 106 608 V 536', dir: -1, ps: -30 },
  { id: 'op-bot-r', d: 'M 376 900 V 682 L 324 630 V 536', dir: 1, ps: 50 },
];

const PORTAL_OUTER_PORTRAIT_NODES = [
  { cx: 108, cy: 364, r: 3.8 },
  { cx: 322, cy: 364, r: 3.8 },
  { cx: 44, cy: 378, r: 3.6 },
  { cx: 386, cy: 522, r: 3.6 },
  { cx: 106, cy: 536, r: 3.8 },
  { cx: 324, cy: 536, r: 3.8 },
];

const PORTAL_INNER_LANDSCAPE_TRACES = [
  {
    id: 'il-top-l',
    d: 'M 0 132 H 264 L 316 184 H 558 L 604 230 V 342',
    dir: 1,
    ps: 20,
  },
  {
    id: 'il-top-r',
    d: 'M 1440 132 H 1176 L 1124 184 H 882 L 836 230 V 342',
    dir: -1,
    ps: -40,
  },
  {
    id: 'il-bus-c',
    d: 'M 720 0 V 268 L 760 308 V 560 L 720 600 V 900',
    dir: 1,
    ps: -90,
  },
  {
    id: 'il-mid-l',
    d: 'M 0 468 H 214 L 266 416 H 512 L 560 464 V 690 L 490 760 V 900',
    dir: 1,
    ps: 40,
  },
  {
    id: 'il-mid-r',
    d: 'M 1440 468 H 1226 L 1174 416 H 928 L 880 464 V 690 L 950 760 V 900',
    dir: 1,
    ps: -20,
  },
  {
    id: 'il-low-l',
    d: 'M 136 900 V 660 L 188 608 H 416 L 456 648 V 900',
    dir: -1,
    ps: 70,
  },
  {
    id: 'il-low-r',
    d: 'M 1304 900 V 660 L 1252 608 H 1024 L 984 648 V 900',
    dir: -1,
    ps: -60,
  },
];

const PORTAL_INNER_LANDSCAPE_NODES = [
  { cx: 604, cy: 342, r: 4.5 },
  { cx: 836, cy: 342, r: 4.5 },
  { cx: 760, cy: 450, r: 5 },
  { cx: 512, cy: 416, r: 3.5 },
  { cx: 928, cy: 416, r: 3.5 },
  { cx: 490, cy: 760, r: 4 },
  { cx: 950, cy: 760, r: 4 },
  { cx: 720, cy: 742, r: 4.5 },
];

const PORTAL_INNER_PORTRAIT_TRACES = [
  { id: 'ip-top-l', d: 'M 0 144 H 96 L 136 184 V 330', dir: 1, ps: 20 },
  { id: 'ip-top-r', d: 'M 430 144 H 334 L 294 184 V 330', dir: -1, ps: -40 },
  {
    id: 'ip-center',
    d: 'M 215 0 V 250 L 238 273 V 590 L 215 613 V 900',
    dir: 1,
    ps: -70,
  },
  {
    id: 'ip-side-l',
    d: 'M 38 280 V 530 L 82 574 V 740 L 116 774 V 900',
    dir: 1,
    ps: 40,
  },
  {
    id: 'ip-side-r',
    d: 'M 392 280 V 530 L 348 574 V 740 L 314 774 V 900',
    dir: 1,
    ps: -30,
  },
];

const PORTAL_INNER_PORTRAIT_NODES = [
  { cx: 136, cy: 330, r: 4 },
  { cx: 294, cy: 330, r: 4 },
  { cx: 238, cy: 450, r: 4.5 },
  { cx: 82, cy: 574, r: 3.5 },
  { cx: 348, cy: 574, r: 3.5 },
  { cx: 215, cy: 760, r: 4 },
];

const PORTAL_HUD_INSET_STYLE = {
  position: 'absolute',
  top: 'max(clamp(14px, 3.5vw, 44px), env(safe-area-inset-top, 0px))',
  bottom: 'max(clamp(14px, 3.5vw, 44px), env(safe-area-inset-bottom, 0px))',
  left: 'max(clamp(14px, 3.5vw, 44px), env(safe-area-inset-left, 0px))',
  right: 'max(clamp(14px, 3.5vw, 44px), env(safe-area-inset-right, 0px))',
  display: 'flex',
  flexDirection: 'column',
  justifyContent: 'space-between',
  pointerEvents: 'none',
};

function clamp01(v) {
  return v <= 0 ? 0 : v >= 1 ? 1 : v;
}

function easeOutQuart(t) {
  return 1 - Math.pow(1 - t, 4);
}

function useThemeIntensity() {
  const [intensity, setIntensity] = useState(() => {
    if (typeof window === 'undefined') return 0;
    const raw = Number(localStorage.getItem('mhd_theme_intensity') || 0);
    return Number.isFinite(raw) ? Math.min(100, Math.max(0, raw)) : 0;
  });

  useEffect(() => {
    const onTheme = (e) => {
      const val = e?.detail?.intensity;
      if (typeof val === 'number' && Number.isFinite(val)) {
        setIntensity(Math.min(100, Math.max(0, val)));
      }
    };
    window.addEventListener('mhd-theme-change', onTheme);
    return () => window.removeEventListener('mhd-theme-change', onTheme);
  }, []);

  return intensity;
}

const PortalCircuitLayer = React.memo(function PortalCircuitLayer({
  variant = 'outer', // 'outer' | 'inner'
  strokeColor = 'var(--theme-ink, #121212)',
  accentColor = '#D94E28',
  zIndex = 1,
  layerRef = null,
  stateRef = null,
}) {
  const localRef = useRef(null);
  const resolvedRef = layerRef || localRef;
  const resolvedAccent = `var(--theme-accent, ${accentColor})`;

  const isInner = variant === 'inner';
  const landTraces = isInner
    ? PORTAL_INNER_LANDSCAPE_TRACES
    : PORTAL_OUTER_LANDSCAPE_TRACES;
  const landNodes = isInner
    ? PORTAL_INNER_LANDSCAPE_NODES
    : PORTAL_OUTER_LANDSCAPE_NODES;
  const portTraces = isInner
    ? PORTAL_INNER_PORTRAIT_TRACES
    : PORTAL_OUTER_PORTRAIT_TRACES;
  const portNodes = isInner
    ? PORTAL_INNER_PORTRAIT_NODES
    : PORTAL_OUTER_PORTRAIT_NODES;

  useLayoutEffect(() => {
    const root = resolvedRef.current;
    if (!root || !stateRef) return;
    stateRef.current = {
      draws: Array.from(root.querySelectorAll('.portal-circuit-draw')),
      pulses: Array.from(root.querySelectorAll('.portal-circuit-pulse')),
      nodes: Array.from(root.querySelectorAll('.portal-circuit-node')),
    };
  }, [resolvedRef, stateRef]);

  const renderSvg = (cls, viewBox, traces, nodes, strokeW) => (
    <svg
      className={`portal-circuit-svg ${cls}`}
      viewBox={viewBox}
      preserveAspectRatio='xMidYMid slice'
      fill='none'
      aria-hidden='true'>
      {traces.map((t) => (
        <g key={t.id}>
          <path
            className='portal-circuit-rail'
            d={t.d}
            stroke={strokeColor}
            strokeWidth={strokeW}
            strokeLinecap='square'
            strokeLinejoin='round'
            vectorEffect='non-scaling-stroke'
          />
          <path
            className='portal-circuit-draw'
            d={t.d}
            pathLength='1000'
            strokeDasharray='1000'
            strokeDashoffset='1000'
            stroke={strokeColor}
            strokeWidth={strokeW + 0.35}
            strokeLinecap='square'
            strokeLinejoin='round'
            vectorEffect='non-scaling-stroke'
          />
          <path
            className='portal-circuit-pulse'
            d={t.d}
            pathLength='1000'
            strokeDasharray='105 895'
            strokeDashoffset={t.ps}
            data-dir={t.dir}
            data-ps={t.ps}
            stroke={resolvedAccent}
            strokeWidth={strokeW + 1.05}
            strokeLinecap='round'
            strokeLinejoin='round'
            vectorEffect='non-scaling-stroke'
          />
        </g>
      ))}
      {nodes.map((n, idx) => (
        <g key={`${cls}-n-${idx}`}>
          <circle
            cx={n.cx}
            cy={n.cy}
            r={n.r + 3.4}
            stroke={strokeColor}
            strokeWidth={0.95}
            strokeOpacity={isInner ? 0.28 : 0.22}
            vectorEffect='non-scaling-stroke'
            fill='none'
          />
          <circle
            className='portal-circuit-node'
            cx={n.cx}
            cy={n.cy}
            r={n.r}
            fill={resolvedAccent}
            style={{
              transformBox: 'fill-box',
              transformOrigin: 'center',
              opacity: 0.35,
            }}
          />
        </g>
      ))}
    </svg>
  );

  return (
    <div
      ref={resolvedRef}
      className={`portal-circuit-overlay ${
        isInner ? 'portal-circuit-inner' : 'portal-circuit-outer'
      }`}
      style={{ zIndex }}
      aria-hidden='true'>
      {renderSvg(
        'portal-circuit-landscape',
        '0 0 1440 900',
        landTraces,
        landNodes,
        1.1,
      )}
      {renderSvg(
        'portal-circuit-portrait',
        '0 0 430 900',
        portTraces,
        portNodes,
        1.1,
      )}
    </div>
  );
});

function applyCircuitProgress(stateRef, drawP, pulseP, nodeP) {
  const cache = stateRef?.current;
  if (!cache) return;
  const dashVal = String(((1 - drawP) * 1000).toFixed(1));
  for (let i = 0; i < cache.draws.length; i++) {
    cache.draws[i].style.strokeDashoffset = dashVal;
  }
  for (let i = 0; i < cache.pulses.length; i++) {
    const el = cache.pulses[i];
    const dir = Number(el.getAttribute('data-dir')) || 1;
    const ps = Number(el.getAttribute('data-ps')) || 0;
    el.style.strokeDashoffset = String((ps - dir * pulseP * 920).toFixed(1));
  }
  const nodeScale = (0.72 + nodeP * 0.48).toFixed(3);
  const nodeOp = (0.28 + nodeP * 0.72).toFixed(3);
  for (let i = 0; i < cache.nodes.length; i++) {
    const n = cache.nodes[i];
    n.style.transform = `scale(${nodeScale})`;
    n.style.opacity = nodeOp;
  }
}

const PixelHangeulSvg = React.memo(function PixelHangeulSvg({
  fillColor = '#121212',
  accentColor = '#D94E28',
  ghostGroupRef = null,
  partRefs = null,
  showLockGuides = false,
  lockOverlayRef = null,
  focalNodeRef = null,
}) {
  const tileSize = 0.84;
  const inset = (1 - tileSize) / 2;
  const resolvedAccent = `var(--theme-accent, ${accentColor})`;

  return (
    <svg
      viewBox={`0 0 ${HANGEUL_PIXELS.cols} ${HANGEUL_PIXELS.rows}`}
      shapeRendering='crispEdges'
      style={{
        width: '100%',
        height: 'auto',
        display: 'block',
        overflow: 'visible',
      }}>
      <g ref={ghostGroupRef}>
        {HANGEUL_PIXELS.ghost.map((pt) => (
          <rect
            key={pt.key}
            x={pt.x + 0.39}
            y={pt.y + 0.39}
            width={0.22}
            height={0.22}
            fill='var(--theme-ink, #121212)'
            fillOpacity={0.13}
          />
        ))}
      </g>

      <g>
        {HANGEUL_PART_SPECS.map((spec) => (
          <g
            key={spec.id}
            ref={(el) => {
              if (partRefs?.current) partRefs.current[spec.id] = el;
            }}>
            {HANGEUL_PIXELS.partsMap[spec.id].map((pt) => (
              <rect
                key={pt.key}
                x={pt.x + inset}
                y={pt.y + inset}
                width={tileSize}
                height={tileSize}
                fill={fillColor}
              />
            ))}
          </g>
        ))}
      </g>

      {showLockGuides && (
        <g
          ref={lockOverlayRef}
          className='portal-lock-guide'
          shapeRendering='geometricPrecision'
          style={{ opacity: 0, pointerEvents: 'none' }}>
          {/* Horizontal alignment hairlines */}
          <line
            x1={-1.4}
            y1={-0.95}
            x2={HANGEUL_PIXELS.cols + 1.4}
            y2={-0.95}
            stroke={fillColor}
            strokeOpacity={0.26}
            strokeWidth={0.08}
          />
          <line
            x1={-1.4}
            y1={HANGEUL_PIXELS.rows + 0.95}
            x2={HANGEUL_PIXELS.cols + 1.4}
            y2={HANGEUL_PIXELS.rows + 0.95}
            stroke={fillColor}
            strokeOpacity={0.26}
            strokeWidth={0.08}
          />

          {/* 4 minimal registration corner brackets */}
          <path
            d={`M -1.4 0.8 V -0.95 H 0.4 M ${HANGEUL_PIXELS.cols - 0.4} -0.95 H ${
              HANGEUL_PIXELS.cols + 1.4
            } V 0.8 M -1.4 ${HANGEUL_PIXELS.rows - 0.8} V ${
              HANGEUL_PIXELS.rows + 0.95
            } H 0.4 M ${HANGEUL_PIXELS.cols - 0.4} ${
              HANGEUL_PIXELS.rows + 0.95
            } H ${HANGEUL_PIXELS.cols + 1.4} V ${HANGEUL_PIXELS.rows - 0.8}`}
            fill='none'
            stroke={resolvedAccent}
            strokeWidth={0.14}
          />

          {/* Syllable lock dots + emphasized focal node at zoom origin (28.5, 5.5) */}
          <circle
            cx={4.5}
            cy={-0.95}
            r={0.24}
            fill={resolvedAccent}
          />
          <circle
            cx={15.5}
            cy={-0.95}
            r={0.24}
            fill={resolvedAccent}
          />
          <circle
            cx={26.5}
            cy={-0.95}
            r={0.24}
            fill={resolvedAccent}
          />
          <circle
            cx={37.5}
            cy={-0.95}
            r={0.24}
            fill={resolvedAccent}
          />

          <g
            ref={focalNodeRef}
            style={{ transformBox: 'fill-box', transformOrigin: 'center' }}>
            <circle
              cx={28.5}
              cy={5.5}
              r={0.85}
              fill='none'
              stroke={resolvedAccent}
              strokeWidth={0.12}
              strokeOpacity={0.85}
            />
            <circle
              cx={28.5}
              cy={5.5}
              r={0.34}
              fill={resolvedAccent}
            />
          </g>
        </g>
      )}
    </svg>
  );
});

/**
 * PORTAL A: PCB Lock-In Assembly -> Hold -> Pure geometric zoom into "무함마드"
 * with dual-state PCB circuit overlays (outer light canvas + inner dark chamber).
 */
export function PixelHangeulPortalEnter({
  accentColor = '#D94E28',
  chamberBg = '#121212',
}) {
  const sectionRef = useRef(null);
  const glyphWrapRef = useRef(null);
  const ghostGroupRef = useRef(null);
  const partRefs = useRef({});
  const lockOverlayRef = useRef(null);
  const focalNodeRef = useRef(null);
  const outerCircuitRef = useRef(null);
  const outerCircuitState = useRef(null);
  const innerCircuitRef = useRef(null);
  const innerCircuitState = useRef(null);
  const hudFadeRef = useRef(null);
  const hudStatusRef = useRef(null);
  const lastLockedRef = useRef(null);
  const innerPromptRef = useRef(null);
  const innerHudRef = useRef(null);
  const themeIntensity = useThemeIntensity();

  const isDarkTheme = themeIntensity >= 50;
  const effectiveFill = isDarkTheme ? '#F4F3EF' : chamberBg;
  const effectivePromptInk = isDarkTheme ? '#121212' : '#F4F3EF';

  const applyFrame = useCallback((p) => {
    // Phase 1 (0.00 -> 0.32): Staggered jamo pick-and-place assembly
    for (let i = 0; i < HANGEUL_PART_SPECS.length; i++) {
      const spec = HANGEUL_PART_SPECS[i];
      const el = partRefs.current[spec.id];
      if (!el) continue;
      const localT = clamp01((p - spec.start) / spec.dur);
      const ease = easeOutQuart(localT);
      const dx = spec.initX * (1 - ease);
      const dy = spec.initY * (1 - ease);
      el.setAttribute(
        'transform',
        dx === 0 && dy === 0
          ? ''
          : `translate(${dx.toFixed(3)} ${dy.toFixed(3)})`,
      );
      el.style.opacity = (0.44 + 0.56 * ease).toFixed(3);
    }

    // Phase 2 (0.28 -> 0.48): Lock-in alignment hairlines + focal junction pulse
    const lockIn = clamp01((p - 0.28) / 0.08);
    const lockOut = p <= 0.43 ? 0 : clamp01((p - 0.43) / 0.06);
    const lockOp = lockIn * (1 - lockOut);
    if (lockOverlayRef.current) {
      lockOverlayRef.current.style.opacity = lockOp.toFixed(3);
    }
    if (focalNodeRef.current) {
      const holdBeat = Math.sin(clamp01((p - 0.32) / 0.11) * Math.PI);
      const fScale = 0.72 + lockIn * 0.28 + holdBeat * 0.32;
      focalNodeRef.current.style.transform = `scale(${fScale.toFixed(3)})`;
    }

    // Outer PCB circuit draws inward during assembly & holds, fades out as portal dives
    const outerFade = p <= 0.44 ? 1 : 1 - clamp01((p - 0.44) / 0.22);
    if (outerCircuitRef.current) {
      outerCircuitRef.current.style.opacity = outerFade.toFixed(3);
    }
    applyCircuitProgress(
      outerCircuitState,
      clamp01(p / 0.34),
      clamp01(p / 0.65),
      clamp01((p - 0.18) / 0.2),
    );

    // Phase 3 (0.42 -> 0.86): Exponential geometric zoom into junction pixel (28, 5)
    const zoomT = clamp01((p - 0.42) / 0.44);
    const easedZoom =
      zoomT < 0.5 ? 2 * zoomT * zoomT : 1 - Math.pow(-2 * zoomT + 2, 2) / 2;
    const scale = Math.pow(HANGEUL_MAX_ZOOM, easedZoom);
    if (glyphWrapRef.current) {
      gsap.set(glyphWrapRef.current, {
        scale,
        transformOrigin: HANGEUL_PIXELS.originPct,
      });
    }

    // Ghost dots brighten into sockets during assembly, then vanish on zoom
    if (ghostGroupRef.current) {
      const ghostOp =
        p < 0.42
          ? 0.58 + 0.42 * clamp01(p / 0.3)
          : Math.max(0, 1 - zoomT * 4.5);
      ghostGroupRef.current.style.opacity = ghostOp.toFixed(3);
    }

    // Outer HUD fade + lock status label switch (zero React re-renders)
    if (hudFadeRef.current) {
      const hudOp = Math.max(0, 1 - zoomT * 4.2);
      gsap.set(hudFadeRef.current, {
        opacity: hudOp,
        y: -zoomT * 26,
      });
    }
    const isLocked = p >= 0.31;
    if (hudStatusRef.current && lastLockedRef.current !== isLocked) {
      lastLockedRef.current = isLocked;
      hudStatusRef.current.textContent = isLocked
        ? 'LOCKED // ENTERING ↓'
        : 'SCROLL TO ALIGN ↓';
    }

    // Phase 4 (0.82 -> 1.00): Solid chamber already covers 100% viewport -> bring inner PCB blueprint alive
    const innerVis = p <= 0.82 ? 0 : clamp01((p - 0.82) / 0.06);
    if (innerCircuitRef.current) {
      innerCircuitRef.current.style.opacity = innerVis.toFixed(3);
    }
    const innerDraw = p <= 0.82 ? 0 : clamp01((p - 0.82) / 0.14);
    const innerPulse = p <= 0.83 ? 0 : clamp01((p - 0.83) / 0.17);
    applyCircuitProgress(innerCircuitState, innerDraw, innerPulse, innerDraw);

    const promptOp = p <= 0.84 ? 0 : clamp01((p - 0.84) / 0.12);
    if (innerPromptRef.current) {
      gsap.set(innerPromptRef.current, {
        opacity: promptOp,
        y: (1 - promptOp) * 12,
      });
    }
    if (innerHudRef.current) {
      innerHudRef.current.style.opacity = (promptOp * 0.85).toFixed(3);
    }
  }, []);

  useLayoutEffect(() => {
    applyFrame(0);
  }, [applyFrame]);

  useEffect(() => {
    if (!sectionRef.current || !glyphWrapRef.current) return undefined;

    const mm = gsap.matchMedia();
    mm.add(
      {
        isDesktop:
          '(min-width: 1024px) and (prefers-reduced-motion: no-preference)',
        isTouch:
          '(max-width: 1023px) and (prefers-reduced-motion: no-preference)',
        reduceMotion: '(prefers-reduced-motion: reduce)',
      },
      (context) => {
        const { isDesktop, reduceMotion } = context.conditions;

        if (reduceMotion) {
          applyFrame(0.36);
          if (lockOverlayRef.current)
            lockOverlayRef.current.style.opacity = '0.55';
          if (innerCircuitRef.current)
            innerCircuitRef.current.style.opacity = '0';
          if (innerPromptRef.current) {
            gsap.set(innerPromptRef.current, { opacity: 0 });
          }
          return;
        }

        ScrollTrigger.create({
          trigger: sectionRef.current,
          start: 'top top',
          end: isDesktop ? '+=210%' : '+=160%',
          pin: true,
          anticipatePin: 1,
          scrub: 0.65,
          invalidateOnRefresh: true,
          onUpdate: (self) => applyFrame(self.progress),
          onRefresh: (self) => applyFrame(self.progress),
        });
      },
    );

    return () => mm.revert();
  }, [applyFrame]);

  return (
    <section
      ref={sectionRef}
      style={{
        position: 'relative',
        width: '100%',
        height: '100dvh',
        minHeight: '100vh',
        overflow: 'hidden',
        backgroundColor: 'var(--theme-bg, #F4F3EF)',
        color: 'var(--theme-ink, #121212)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}>
      <PortalCircuitLayer
        variant='outer'
        strokeColor='var(--theme-ink, #121212)'
        accentColor={accentColor}
        zIndex={1}
        layerRef={outerCircuitRef}
        stateRef={outerCircuitState}
      />

      <div
        ref={hudFadeRef}
        style={{
          ...PORTAL_HUD_INSET_STYLE,
          zIndex: 2,
        }}>
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            gap: '8px',
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 'clamp(9.5px, 1.1vw, 11px)',
            letterSpacing: '0.1em',
          }}>
          <span
            style={{
              color: `var(--theme-accent, ${accentColor})`,
              fontWeight: 700,
            }}>
            APERTURE
          </span>
          <span
            ref={hudStatusRef}
            style={{ color: 'var(--theme-muted, #5A5A54)' }}>
            SCROLL TO ALIGN ↓
          </span>
        </div>

        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: '10px',
            letterSpacing: '0.12em',
            color: 'var(--theme-muted, #5A5A54)',
          }}>
          <span>SAPERE</span>
          <span>AUDE</span>
        </div>
      </div>

      <div
        ref={glyphWrapRef}
        style={{
          width: 'min(82vw, 560px, 128vh)',
          imageRendering: 'pixelated',
          zIndex: 3,
          pointerEvents: 'none',
        }}>
        <PixelHangeulSvg
          fillColor={effectiveFill}
          accentColor={accentColor}
          ghostGroupRef={ghostGroupRef}
          partRefs={partRefs}
          showLockGuides={true}
          lockOverlayRef={lockOverlayRef}
          focalNodeRef={focalNodeRef}
        />
      </div>

      <PortalCircuitLayer
        variant='inner'
        strokeColor={effectivePromptInk}
        accentColor={accentColor}
        zIndex={4}
        layerRef={innerCircuitRef}
        stateRef={innerCircuitState}
      />

      <div
        ref={innerHudRef}
        style={{
          ...PORTAL_HUD_INSET_STYLE,
          zIndex: 5,
          opacity: 0,
          fontFamily: "'JetBrains Mono', monospace",
          fontSize: 'clamp(9.5px, 1.05vw, 10.5px)',
          letterSpacing: '0.12em',
          color: effectivePromptInk,
        }}>
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
          }}>
          <span style={{ opacity: 0.72 }}>CHAMBER // 01</span>
          <span style={{ color: `var(--theme-accent, ${accentColor})` }}>
            SYS.LOCKED
          </span>
        </div>
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            opacity: 0.48,
          }}>
          <span>무함마드</span>
          <span>BUS.READY</span>
        </div>
      </div>

      <div
        ref={innerPromptRef}
        style={{
          position: 'absolute',
          bottom:
            'max(clamp(22px, 4.5vh, 38px), env(safe-area-inset-bottom, 0px))',
          left: '50%',
          transform: 'translateX(-50%)',
          zIndex: 5,
          display: 'flex',
          alignItems: 'center',
          gap: '10px',
          fontFamily: "'JetBrains Mono', monospace",
          fontSize: '11px',
          letterSpacing: '0.14em',
          color: effectivePromptInk,
          whiteSpace: 'nowrap',
          pointerEvents: 'none',
        }}>
        <span
          style={{
            width: '7px',
            height: '7px',
            backgroundColor: `var(--theme-accent, ${accentColor})`,
            display: 'inline-block',
          }}
        />
        <span>ENTERING CASE INSPECTOR</span>
      </div>
    </section>
  );
}

/**
 * PORTAL B: Continues dark-chamber PCB blueprint -> contracts back into "무함마드",
 * then lifts upward off-screen to reveal Selected Work.
 */
export function PixelHangeulPortalExit({
  accentColor = '#D94E28',
  chamberBg = '#121212',
}) {
  const sectionRef = useRef(null);
  const liftStageRef = useRef(null);
  const glyphWrapRef = useRef(null);
  const ghostGroupRef = useRef(null);
  const captionRef = useRef(null);
  const backdropCueRef = useRef(null);
  const outerCircuitRef = useRef(null);
  const outerCircuitState = useRef(null);
  const innerCircuitRef = useRef(null);
  const innerCircuitState = useRef(null);
  const themeIntensity = useThemeIntensity();

  const isDarkTheme = themeIntensity >= 50;
  const effectiveFill = isDarkTheme ? '#F4F3EF' : chamberBg;
  const effectivePromptInk = isDarkTheme ? '#121212' : '#F4F3EF';

  const applyFrame = useCallback((p) => {
    // Phase 0 (0.00 -> 0.17): Inner chamber PCB blueprint stays alive right out of SplitScreenDeck
    const innerOp = p <= 0.08 ? 1 : 1 - clamp01((p - 0.08) / 0.09);
    if (innerCircuitRef.current) {
      innerCircuitRef.current.style.opacity = innerOp.toFixed(3);
    }
    applyCircuitProgress(
      innerCircuitState,
      p <= 0.06 ? 1 : 1 - clamp01((p - 0.06) / 0.12),
      clamp01(1 - p / 0.18),
      innerOp,
    );

    // Phase 1 (0.14 -> 0.62): Contract pure geometry from 420x down to 1x "무함마드"
    const closeT = clamp01((p - 0.14) / 0.48);
    const easedClose =
      closeT < 0.5 ? 2 * closeT * closeT : 1 - Math.pow(-2 * closeT + 2, 2) / 2;
    const scale = Math.pow(HANGEUL_MAX_ZOOM, 1 - easedClose);

    if (glyphWrapRef.current) {
      gsap.set(glyphWrapRef.current, {
        scale,
        transformOrigin: HANGEUL_PIXELS.originPct,
      });
    }

    if (ghostGroupRef.current) {
      const ghostVis = closeT <= 0.72 ? 0 : Math.min(1, (closeT - 0.72) / 0.28);
      ghostGroupRef.current.style.opacity = ghostVis.toFixed(3);
    }

    // Phase 2 (0.62 -> 1.00): Lift the closed "무함마드" gate upward off-screen
    const liftT = p <= 0.62 ? 0 : (p - 0.62) / 0.38;
    const easedLift = liftT * liftT * (3 - 2 * liftT);
    const liftY = -easedLift * 62;
    const gateOpacity = liftT > 0.55 ? 1 - (liftT - 0.55) / 0.45 : 1;

    if (liftStageRef.current) {
      gsap.set(liftStageRef.current, {
        y: `${liftY}vh`,
        opacity: Math.max(0, gateOpacity),
      });
    }

    // Outer light-canvas PCB traces emerge while shrinking & settle gently during lift
    // Outer PCB traces stay alive after gate lifts to join seamlessly into Honors
    const outerIn = closeT <= 0.42 ? 0 : clamp01((closeT - 0.42) / 0.38);
    if (outerCircuitRef.current) {
      outerCircuitRef.current.style.opacity = outerIn.toFixed(3);
    }
    applyCircuitProgress(
      outerCircuitState,
      clamp01((closeT - 0.4) / 0.45),
      clamp01((p - 0.35) / 0.55),
      outerIn,
    );

    if (captionRef.current) {
      const capVis =
        closeT > 0.82
          ? Math.min(1, (closeT - 0.82) / 0.18) * Math.max(0, gateOpacity)
          : 0;
      gsap.set(captionRef.current, {
        opacity: capVis,
        y: (1 - capVis) * 10,
      });
    }

    if (backdropCueRef.current) {
      const cueVis = p > 0.66 ? Math.min(1, (p - 0.66) / 0.26) : 0;
      gsap.set(backdropCueRef.current, {
        opacity: cueVis,
        y: (1 - cueVis) * 18,
      });
    }
  }, []);

  useLayoutEffect(() => {
    applyFrame(0);
  }, [applyFrame]);

  useEffect(() => {
    if (!sectionRef.current || !glyphWrapRef.current || !liftStageRef.current) {
      return undefined;
    }

    const mm = gsap.matchMedia();
    mm.add(
      {
        isDesktop:
          '(min-width: 1024px) and (prefers-reduced-motion: no-preference)',
        isTouch:
          '(max-width: 1023px) and (prefers-reduced-motion: no-preference)',
        reduceMotion: '(prefers-reduced-motion: reduce)',
      },
      (context) => {
        const { isDesktop, reduceMotion } = context.conditions;

        if (reduceMotion) {
          applyFrame(0.62);
          if (innerCircuitRef.current)
            innerCircuitRef.current.style.opacity = '0';
          if (captionRef.current) {
            gsap.set(captionRef.current, { opacity: 1, y: 0 });
          }
          return;
        }

        ScrollTrigger.create({
          trigger: sectionRef.current,
          start: 'top top',
          end: isDesktop ? '+=155%' : '+=115%',
          pin: true,
          anticipatePin: 1,
          scrub: 0.7,
          invalidateOnRefresh: true,
          onUpdate: (self) => applyFrame(self.progress),
          onRefresh: (self) => applyFrame(self.progress),
        });
      },
    );

    return () => mm.revert();
  }, [applyFrame]);

  return (
    <section
      ref={sectionRef}
      style={{
        position: 'relative',
        width: '100%',
        height: '100dvh',
        minHeight: '100vh',
        overflow: 'hidden',
        backgroundColor: 'var(--theme-bg, #F4F3EF)',
        color: 'var(--theme-ink, #121212)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}>
      <PortalCircuitLayer
        variant='outer'
        strokeColor='var(--theme-ink, #121212)'
        accentColor={accentColor}
        zIndex={1}
        layerRef={outerCircuitRef}
        stateRef={outerCircuitState}
      />

      <div
        ref={backdropCueRef}
        style={{
          position: 'absolute',
          bottom:
            'max(clamp(22px, 5vh, 56px), env(safe-area-inset-bottom, 0px))',
          left: '50%',
          transform: 'translateX(-50%)',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: '8px',
          fontFamily: "'JetBrains Mono', monospace",
          fontSize: '11px',
          letterSpacing: '0.14em',
          color: 'var(--theme-muted, #5A5A54)',
          pointerEvents: 'none',
          zIndex: 2,
        }}>
        <span
          style={{
            color: `var(--theme-accent, ${accentColor})`,
            fontWeight: 700,
          }}>
          03 | CREDENTIALS
        </span>
        <span>CONTINUE SCROLL ↓</span>
      </div>

      <div
        ref={liftStageRef}
        style={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 'clamp(10px, 2vh, 18px)',
          zIndex: 3,
          pointerEvents: 'none',
        }}>
        <div
          ref={glyphWrapRef}
          style={{
            width: 'min(82vw, 560px, 128vh)',
            imageRendering: 'pixelated',
          }}>
          <PixelHangeulSvg
            fillColor={effectiveFill}
            accentColor={accentColor}
            ghostGroupRef={ghostGroupRef}
          />
        </div>

        <div
          ref={captionRef}
          style={{
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: '10px',
            letterSpacing: '0.16em',
            color: 'var(--theme-muted, #5A5A54)',
          }}>
          ARCHIVE SEALED | 무함마드
        </div>
      </div>

      <PortalCircuitLayer
        variant='inner'
        strokeColor={effectivePromptInk}
        accentColor={accentColor}
        zIndex={4}
        layerRef={innerCircuitRef}
        stateRef={innerCircuitState}
      />
    </section>
  );
}

// Calibrated to join cleanly into PortalCircuitLayer (inner):
// Top entries match PortalEnter bottom (x = 456, 720, 984);
// Bottom converges into center spine x = 720 -> PortalExit il-bus-c (720, 0)
// invariant across 4:3, 16:10, 16:9, and 21:9 aspect crops.
const DECK_LANDSCAPE_TRACES = [
  {
    id: 'dl-spine',
    d: 'M 720 0 V 220 L 748 248 V 520 L 720 548 V 900',
    dir: 1,
    ps: -20,
  },
  {
    id: 'dl-top-l',
    d: 'M 456 0 V 96 L 412 140 H 64 L 24 180 V 420',
    dir: 1,
    ps: 30,
  },
  {
    id: 'dl-top-r',
    d: 'M 984 0 V 96 L 1028 140 H 1376 L 1416 180 V 440',
    dir: 1,
    ps: -40,
  },
  {
    id: 'dl-side-l',
    d: 'M 24 520 V 736 L 68 780 H 644 L 686 822 H 720',
    dir: 1,
    ps: -20,
  },
  {
    id: 'dl-side-r',
    d: 'M 1416 540 V 736 L 1372 780 H 796 L 754 822 H 720',
    dir: 1,
    ps: -20,
  },
  { id: 'dl-tap-l', d: 'M 748 316 H 790', dir: 1, ps: 10 },
  { id: 'dl-tap-r', d: 'M 720 628 H 676', dir: -1, ps: 40 },
];

const DECK_LANDSCAPE_NODES = [
  { cx: 748, cy: 316, r: 4.2 },
  { cx: 720, cy: 628, r: 4.2 },
  { cx: 720, cy: 822, r: 4.5 }, // collector junction feeding PixelHangeulPortalExit (720, 0)
  { cx: 24, cy: 420, r: 3.6 },
  { cx: 24, cy: 520, r: 3.6 },
  { cx: 1416, cy: 440, r: 3.6 },
  { cx: 1416, cy: 540, r: 3.6 },
  { cx: 644, cy: 780, r: 3.6 },
  { cx: 796, cy: 780, r: 3.6 },
];

// Portrait: top entries match PortalEnter (x = 116, 215, 314);
// Bottom converges into center spine x = 215 -> PortalExit ip-center (215, 0)
const DECK_PORTRAIT_TRACES = [
  { id: 'dp-spine-top', d: 'M 215 0 V 188', dir: 1, ps: -20 },
  {
    id: 'dp-side-l',
    d: 'M 116 0 V 72 L 88 100 V 760 L 116 788 H 185 L 215 818',
    dir: 1,
    ps: -20,
  },
  {
    id: 'dp-side-r',
    d: 'M 314 0 V 72 L 342 100 V 760 L 314 788 H 245 L 215 818',
    dir: 1,
    ps: -20,
  },
  { id: 'dp-spine-bot', d: 'M 215 700 V 900', dir: 1, ps: -20 },
];

const DECK_PORTRAIT_NODES = [
  { cx: 215, cy: 188, r: 3.6 },
  { cx: 88, cy: 420, r: 3.4 },
  { cx: 342, cy: 420, r: 3.4 },
  { cx: 215, cy: 818, r: 4.2 }, // collector junction feeding PixelHangeulPortalExit (215, 0)
];

function parseMarqueeSegments(rawText) {
  const fallback = [
    'SELECTED AUDITS',
    'TELEMETRY SYSTEMS',
    'PYTHON & DATA ENGINEERING',
  ];
  if (!rawText || typeof rawText !== 'string') return fallback;
  const parts = rawText
    .split(/\s*[•·*|/—]\s*|\s+-\s+/)
    .map((s) => s.trim())
    .filter(Boolean);
  return parts.length > 0 ? parts : fallback;
}

const DeckCircuitOverlay = React.memo(function DeckCircuitOverlay({
  strokeColor = '#F4F3EF',
  accentColor = '#D94E28',
  stateRef = null,
}) {
  const rootRef = useRef(null);
  const resolvedAccent = `var(--theme-accent, ${accentColor})`;

  useLayoutEffect(() => {
    const root = rootRef.current;
    if (!root || !stateRef) return;
    stateRef.current = {
      draws: Array.from(root.querySelectorAll('.portal-circuit-draw')),
      pulses: Array.from(root.querySelectorAll('.portal-circuit-pulse')),
      nodes: Array.from(root.querySelectorAll('.portal-circuit-node')),
    };
  }, [stateRef]);

  const renderSvg = (cls, viewBox, traces, nodes, strokeW) => (
    <svg
      className={`portal-circuit-svg ${cls}`}
      viewBox={viewBox}
      preserveAspectRatio='xMidYMid slice'
      fill='none'
      aria-hidden='true'>
      {traces.map((t) => (
        <g key={t.id}>
          <path
            className='portal-circuit-rail'
            d={t.d}
            stroke={strokeColor}
            strokeWidth={strokeW}
            strokeLinecap='square'
            strokeLinejoin='round'
            vectorEffect='non-scaling-stroke'
          />
          <path
            className='portal-circuit-draw'
            d={t.d}
            pathLength='1000'
            strokeDasharray='1000'
            strokeDashoffset='1000'
            stroke={strokeColor}
            strokeWidth={strokeW + 0.35}
            strokeLinecap='square'
            strokeLinejoin='round'
            vectorEffect='non-scaling-stroke'
          />
          <path
            className='portal-circuit-pulse'
            d={t.d}
            pathLength='1000'
            strokeDasharray='105 895'
            strokeDashoffset={t.ps}
            data-dir={t.dir}
            data-ps={t.ps}
            stroke={resolvedAccent}
            strokeWidth={strokeW + 1.05}
            strokeLinecap='round'
            strokeLinejoin='round'
            vectorEffect='non-scaling-stroke'
          />
        </g>
      ))}
      {nodes.map((n, idx) => (
        <g key={`${cls}-dn-${idx}`}>
          <circle
            cx={n.cx}
            cy={n.cy}
            r={n.r + 3.4}
            stroke={strokeColor}
            strokeWidth={0.9}
            strokeOpacity={0.28}
            vectorEffect='non-scaling-stroke'
            fill='none'
          />
          <circle
            className='portal-circuit-node'
            cx={n.cx}
            cy={n.cy}
            r={n.r}
            fill={resolvedAccent}
            style={{
              transformBox: 'fill-box',
              transformOrigin: 'center',
              opacity: 0.32,
            }}
          />
        </g>
      ))}
    </svg>
  );

  return (
    <div
      ref={rootRef}
      className='portal-circuit-overlay deck-circuit-overlay'
      style={{ zIndex: 0 }}
      aria-hidden='true'>
      {renderSvg(
        'portal-circuit-landscape',
        '0 0 1440 900',
        DECK_LANDSCAPE_TRACES,
        DECK_LANDSCAPE_NODES,
        1.1,
      )}
      {renderSvg(
        'portal-circuit-portrait',
        '0 0 430 900',
        DECK_PORTRAIT_TRACES,
        DECK_PORTRAIT_NODES,
        1.1,
      )}
    </div>
  );
});

export function SplitScreenDeck({
  items = [],
  marqueeText = 'SELECTED AUDITS * TELEMETRY SYSTEMS * PYTHON & DATA ENGINEERING *',
  accentColor = '#D94E28',
  darkChamber = false,
}) {
  const [activeIndex, setActiveIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [hoveredRow, setHoveredRow] = useState(null);

  const deckRef = useRef(null);
  const stRef = useRef(null);
  const wheelLockRef = useRef(0);
  const marqueeTrackRef = useRef(null);
  const marqueePosRef = useRef(0);
  const marqueeHoveredRef = useRef(false);
  const marqueeSpeedFactorRef = useRef(1);
  const scrollDirRef = useRef(1);
  const scrollBoostRef = useRef(0);
  const lastScrollYRef = useRef(0);
  const circuitStateRef = useRef(null);
  const circuitPhaseRef = useRef({ entry: 0, pin: 0 });

  const themeIntensity = useThemeIntensity();
  const isInvertedLightChamber = darkChamber && themeIntensity >= 50;
  const isDarkChamberActive = darkChamber && themeIntensity < 50;

  const deckBg = isDarkChamberActive
    ? '#121212'
    : isInvertedLightChamber
      ? '#F4F3EF'
      : 'var(--theme-bg, #F4F3EF)';
  const deckInk = isDarkChamberActive
    ? '#F4F3EF'
    : isInvertedLightChamber
      ? '#121212'
      : 'var(--theme-ink, #121212)';
  const deckMuted = isDarkChamberActive
    ? '#9E9E96'
    : isInvertedLightChamber
      ? '#5A5A54'
      : 'var(--theme-muted, #5A5A54)';
  const deckBorder = isDarkChamberActive
    ? '#2E2E2B'
    : isInvertedLightChamber
      ? '#D6D3C9'
      : 'var(--theme-border, #D6D3C9)';
  const deckSurface = isDarkChamberActive
    ? '#1B1B19'
    : isInvertedLightChamber
      ? '#EAE7DF'
      : 'var(--theme-surface, #EAE7DF)';
  const total = items.length;
  const resolvedAccent = `var(--theme-accent, ${accentColor})`;

  // Parse marqueeText into individual chamfered PCB frame modules
  const marqueeSegments = useMemo(
    () => parseMarqueeSegments(marqueeText),
    [marqueeText],
  );
  const marqueeHalfItems = useMemo(() => {
    const repeatCount = Math.max(2, Math.ceil(8 / marqueeSegments.length));
    const list = [];
    for (let r = 0; r < repeatCount; r++) {
      for (let i = 0; i < marqueeSegments.length; i++) {
        list.push({
          key: `mq-${r}-${i}`,
          label: marqueeSegments[i],
          idx: String(i + 1).padStart(2, '0'),
        });
      }
    }
    return list;
  }, [marqueeSegments]);

  // 1. Scroll-Direction Reversing Kinetic Marquee (smooth brake on hover + reduced-motion safe)
  useEffect(() => {
    if (typeof window === 'undefined') return undefined;
    const prefersReduced =
      window.matchMedia &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (prefersReduced) return undefined;

    lastScrollYRef.current = window.scrollY;

    const onScroll = () => {
      const currentY = window.scrollY;
      const delta = currentY - lastScrollYRef.current;
      if (Math.abs(delta) > 1) {
        scrollDirRef.current = delta > 0 ? 1 : -1;
        scrollBoostRef.current = Math.min(26, Math.abs(delta) * 0.42);
      }
      lastScrollYRef.current = currentY;
    };

    window.addEventListener('scroll', onScroll, { passive: true });

    let rafId;
    let lastTime = performance.now();
    const tick = (now) => {
      const dt = Math.min(0.05, (now - lastTime) / 1000);
      lastTime = now;

      const targetFactor = marqueeHoveredRef.current ? 0.14 : 1;
      marqueeSpeedFactorRef.current +=
        (targetFactor - marqueeSpeedFactorRef.current) * 0.1;

      const baseSpeed = 3.6;
      const speed =
        (baseSpeed + scrollBoostRef.current) * marqueeSpeedFactorRef.current;
      scrollBoostRef.current *= 0.92;

      marqueePosRef.current -= scrollDirRef.current * speed * dt;
      if (marqueePosRef.current <= -50) marqueePosRef.current += 50;
      if (marqueePosRef.current > 0) marqueePosRef.current -= 50;

      if (marqueeTrackRef.current) {
        marqueeTrackRef.current.style.transform = `translate3d(${marqueePosRef.current}%, 0, 0)`;
      }
      rafId = requestAnimationFrame(tick);
    };

    rafId = requestAnimationFrame(tick);
    return () => {
      window.removeEventListener('scroll', onScroll);
      cancelAnimationFrame(rafId);
    };
  }, []);

  // 2. GSAP MatchMedia Pinning + Scroll-Synced PCB Circuit across all viewports/orientations
  useEffect(() => {
    if (!deckRef.current) return undefined;

    const syncPinnedCircuit = () => {
      const { entry, pin } = circuitPhaseRef.current;
      const drawP = clamp01(entry * 0.28 + pin * 0.72);
      const pulseP = clamp01(entry * 0.14 + pin * 0.86);
      const nodeP = clamp01(entry * 0.35 + pin * 0.65);
      applyCircuitProgress(circuitStateRef, drawP, pulseP, nodeP);
    };

    const mm = gsap.matchMedia();
    mm.add(
      {
        isPinnedDesktop:
          '(min-width: 1024px) and (min-height: 620px) and (prefers-reduced-motion: no-preference)',
        isUnpinnedMotion:
          '(max-width: 1023px) and (prefers-reduced-motion: no-preference), (max-height: 619px) and (prefers-reduced-motion: no-preference)',
        reduceMotion: '(prefers-reduced-motion: reduce)',
      },
      (context) => {
        const { isPinnedDesktop, isUnpinnedMotion, reduceMotion } =
          context.conditions;

        if (reduceMotion) {
          applyCircuitProgress(circuitStateRef, 1, 0.22, 0.75);
          return undefined;
        }

        if (isPinnedDesktop) {
          const entryST = ScrollTrigger.create({
            trigger: deckRef.current,
            start: 'top 92%',
            end: 'top top',
            scrub: 0.45,
            invalidateOnRefresh: true,
            onUpdate: (self) => {
              circuitPhaseRef.current.entry = self.progress;
              syncPinnedCircuit();
            },
            onRefresh: (self) => {
              circuitPhaseRef.current.entry = self.progress;
              syncPinnedCircuit();
            },
          });

          if (total > 1) {
            stRef.current = ScrollTrigger.create({
              trigger: deckRef.current,
              start: 'top top',
              end: () => `+=${(total - 1) * 520}`,
              pin: true,
              anticipatePin: 1,
              scrub: 0.75,
              invalidateOnRefresh: true,
              snap: {
                snapTo: 1 / (total - 1),
                duration: { min: 0.35, max: 0.7 },
                delay: 0.18,
                ease: 'power1.inOut',
              },
              onUpdate: (self) => {
                circuitPhaseRef.current.pin = self.progress;
                syncPinnedCircuit();
                const idx = Math.min(
                  total - 1,
                  Math.max(0, Math.round(self.progress * (total - 1))),
                );
                setActiveIndex((prev) => (prev !== idx ? idx : prev));
              },
              onRefresh: (self) => {
                circuitPhaseRef.current.pin = self.progress;
                syncPinnedCircuit();
              },
            });
          } else {
            circuitPhaseRef.current.pin = 1;
            syncPinnedCircuit();
          }

          return () => {
            entryST.kill();
            stRef.current = null;
          };
        }

        if (isUnpinnedMotion) {
          const mobileST = ScrollTrigger.create({
            trigger: deckRef.current,
            start: 'top 88%',
            end: 'bottom 18%',
            scrub: 0.55,
            invalidateOnRefresh: true,
            onUpdate: (self) => {
              const p = self.progress;
              applyCircuitProgress(
                circuitStateRef,
                clamp01(p * 1.15),
                p,
                clamp01(p * 1.25),
              );
            },
            onRefresh: (self) => {
              const p = self.progress;
              applyCircuitProgress(
                circuitStateRef,
                clamp01(p * 1.15),
                p,
                clamp01(p * 1.25),
              );
            },
          });
          return () => mobileST.kill();
        }

        return undefined;
      },
    );

    return () => mm.revert();
  }, [total]);

  // 3. Working AUTO Play Timer
  useEffect(() => {
    if (!isPlaying || total <= 1) return undefined;
    const interval = setInterval(() => {
      setActiveIndex((prev) => (prev + 1) % total);
    }, 3400);
    return () => clearInterval(interval);
  }, [isPlaying, total]);

  if (!items || total === 0) return null;
  const active = items[activeIndex] || items[0];

  const handleSelectIndex = (idx, pauseAuto = true) => {
    if (pauseAuto) setIsPlaying(false);
    setActiveIndex(idx);
  };

  const handlePrev = () => {
    handleSelectIndex((activeIndex - 1 + total) % total, true);
  };

  const handleNext = () => {
    handleSelectIndex((activeIndex + 1) % total, true);
  };

  // Direct wheel scroll handler on right stacking deck
  const handleStackWheel = (e) => {
    const now = performance.now();
    if (now - wheelLockRef.current < 260) return;
    if (Math.abs(e.deltaY) < 12) return;

    if (e.deltaY > 0 && activeIndex < total - 1) {
      e.stopPropagation();
      wheelLockRef.current = now;
      handleSelectIndex(activeIndex + 1, true);
    } else if (e.deltaY < 0 && activeIndex > 0) {
      e.stopPropagation();
      wheelLockRef.current = now;
      handleSelectIndex(activeIndex - 1, true);
    }
  };

  const onMarqueeEnter = () => {
    if (
      typeof window !== 'undefined' &&
      window.matchMedia &&
      window.matchMedia('(hover: hover)').matches
    ) {
      marqueeHoveredRef.current = true;
    }
  };

  const onMarqueeLeave = () => {
    marqueeHoveredRef.current = false;
  };

  const stackHeaderOffset = 15;
  const activeTop = Math.min(activeIndex, 4) * stackHeaderOffset;
  const activeCardHeight = 136;

  return (
    <div
      ref={deckRef}
      className='stage-pinned-shell deck-chamber-shell'
      style={{
        position: 'relative',
        overflow: 'hidden',
        width: '100%',
        minHeight: '100dvh',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        backgroundColor: deckBg,
        color: deckInk,
      }}>
      {/* Scroll-Synced Dual-Orientation PCB Circuit Backdrop */}
      <DeckCircuitOverlay
        strokeColor={deckInk}
        accentColor={accentColor}
        stateRef={circuitStateRef}
      />

      {/* Full-Bleed Scroll-Reversing Marquee with Chamfered PCB Frame Modules */}
      <div
        className='deck-marquee-band'
        onMouseEnter={onMarqueeEnter}
        onMouseLeave={onMarqueeLeave}
        style={{
          position: 'relative',
          zIndex: 3,
          width: '100%',
          overflow: 'hidden',
          backgroundColor: resolvedAccent,
          color: '#121212',
          borderBottom: `1px solid ${deckBorder}`,
          flexShrink: 0,
        }}>
        <div
          ref={marqueeTrackRef}
          className='deck-marquee-track'>
          {[0, 1].map((half) => (
            <div
              key={`mq-half-${half}`}
              className='deck-marquee-half'
              aria-hidden={half === 1 ? 'true' : undefined}>
              {marqueeHalfItems.map((seg) => (
                <div
                  key={`${half}-${seg.key}`}
                  className='deck-marquee-slot'>
                  <span
                    className='chamfer-frame deck-marquee-chip'
                    style={{
                      '--ch-border-color': 'rgba(18, 18, 18, 0.92)',
                      '--ch-bg': '#121212',
                    }}>
                    <span className='chamfer-inner deck-marquee-chip-inner'>
                      <span
                        className='deck-marquee-dot'
                        style={{ backgroundColor: resolvedAccent }}
                      />
                      <span
                        className='deck-marquee-idx'
                        style={{ color: resolvedAccent }}>
                        {seg.idx}
                      </span>
                      <span className='deck-marquee-label'>{seg.label}</span>
                    </span>
                  </span>
                </div>
              ))}
            </div>
          ))}
        </div>
      </div>

      {/* Main Split-Screen Body */}
      <div
        className='stage-split-grid deck-chamber-grid'
        style={{
          position: 'relative',
          zIndex: 2,
          flex: 1,
          width: '100%',
          maxWidth: '1360px',
          margin: '0 auto',
          alignItems: 'center',
        }}>
        {/* LEFT PANEL: Chamfered Preview Frame + Wave-Masked Text + Chamfered Controls */}
        <div
          style={{
            display: 'flex',
            flexDirection: 'column',
            gap: 'clamp(10px, 1.8vh, 14px)',
            minWidth: 0,
          }}>
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              gap: '10px',
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: 'clamp(9.5px, 1.05vw, 11px)',
              letterSpacing: '0.08em',
            }}>
            <span
              style={{
                color: resolvedAccent,
                fontWeight: 700,
                minWidth: 0,
                overflow: 'hidden',
                textOverflow: 'ellipsis',
                whiteSpace: 'nowrap',
              }}>
              02 | CASE INSPECTOR — {active.category}
            </span>
            <span
              className='chamfer-frame deck-counter-badge'
              style={{
                '--ch-border-color': deckBorder,
                '--ch-bg': deckSurface,
                flexShrink: 0,
              }}>
              <span
                className='chamfer-inner deck-counter-badge-inner'
                style={{ color: deckInk }}>
                {String(activeIndex + 1).padStart(2, '0')} |{' '}
                {String(total).padStart(2, '0')}
              </span>
            </span>
          </div>

          {/* Chamfered Media Preview Frame (exact unbroken 1px diagonal border) */}
          <div
            className='chamfer-frame deck-preview-frame'
            style={{
              '--ch-border-color': isDarkChamberActive ? '#3D3D38' : deckBorder,
              '--ch-bg': deckSurface,
              position: 'relative',
              width: '100%',
            }}
            data-cursor='PREVIEW'>
            <div className='chamfer-inner-abs deck-preview-inner'>
              <AnimatePresence mode='wait'>
                <motion.div
                  key={active.id || activeIndex}
                  initial={{
                    clipPath: 'inset(100% 0% 0% 0%)',
                    scale: 1.12,
                  }}
                  animate={{
                    clipPath: 'inset(0% 0% 0% 0%)',
                    scale: 1.0,
                  }}
                  exit={{
                    clipPath: 'inset(0% 0% 100% 0%)',
                    scale: 1.04,
                  }}
                  transition={{ duration: 0.5, ease: EDITORIAL_EASE }}
                  style={{ width: '100%', height: '100%' }}>
                  <CaseInspectorMediaFrame
                    item={active}
                    accentColor={accentColor}
                    deckInk={deckInk}
                    deckMuted={deckMuted}
                    deckBorder={deckBorder}
                    deckSurface={deckSurface}
                  />
                </motion.div>
              </AnimatePresence>
            </div>
          </div>

          {/* Wave-Masked Per-Line Entrance Typography */}
          <div style={{ minHeight: 'clamp(92px, 14vh, 108px)' }}>
            <AnimatePresence mode='wait'>
              <motion.div key={`caption-${active.id || activeIndex}`}>
                <div style={{ overflow: 'hidden' }}>
                  <motion.div
                    initial={{ y: '115%', skewY: 2.5, opacity: 0 }}
                    animate={{ y: '0%', skewY: 0, opacity: 1 }}
                    exit={{ y: '-110%', opacity: 0 }}
                    transition={{ duration: 0.42, ease: EDITORIAL_EASE }}
                    style={{
                      fontFamily: "'JetBrains Mono', monospace",
                      fontSize: 'clamp(10px, 1.05vw, 11px)',
                      color: resolvedAccent,
                      fontWeight: 700,
                      letterSpacing: '0.06em',
                    }}>
                    {active.metric}
                  </motion.div>
                </div>

                <div style={{ overflow: 'hidden', marginTop: '4px' }}>
                  <motion.h3
                    initial={{ y: '115%', skewY: 2.5, opacity: 0 }}
                    animate={{ y: '0%', skewY: 0, opacity: 1 }}
                    exit={{ y: '-110%', opacity: 0 }}
                    transition={{
                      duration: 0.48,
                      delay: 0.06,
                      ease: EDITORIAL_EASE,
                    }}
                    style={{
                      fontFamily: "'Plus Jakarta Sans', sans-serif",
                      fontSize: 'clamp(1.2rem, 2.05vw, 1.7rem)',
                      fontWeight: 800,
                      letterSpacing: '-0.03em',
                      color: deckInk,
                      lineHeight: 1.18,
                    }}>
                    {active.title}
                  </motion.h3>
                </div>

                <div style={{ overflow: 'hidden', marginTop: '6px' }}>
                  <motion.p
                    initial={{ y: '115%', skewY: 2, opacity: 0 }}
                    animate={{ y: '0%', skewY: 0, opacity: 1 }}
                    exit={{ y: '-110%', opacity: 0 }}
                    transition={{
                      duration: 0.52,
                      delay: 0.12,
                      ease: EDITORIAL_EASE,
                    }}
                    style={{
                      fontSize: 'clamp(0.84rem, 1.05vw, 0.9rem)',
                      color: deckMuted,
                      lineHeight: 1.55,
                    }}>
                    {active.summary}
                  </motion.p>
                </div>
              </motion.div>
            </AnimatePresence>
          </div>

          {/* Chamfered PCB Controls + Working AUTO Timer */}
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              gap: '10px',
              paddingTop: '12px',
              minWidth: 0,
            }}>
            <div
              style={{
                display: 'flex',
                gap: 'clamp(6px, 1.5vw, 10px)',
                alignItems: 'center',
              }}>
              <motion.button
                type='button'
                className='chamfer-frame deck-chamfer-btn deck-btn-icon'
                onClick={handlePrev}
                whileTap={{ scale: 0.92 }}
                data-cursor='PREV'
                aria-label='Previous case'
                style={{
                  '--ch-border-color': deckInk,
                  '--ch-bg': deckBg,
                  '--ch-fg': deckInk,
                  '--ch-hover-border': resolvedAccent,
                  '--ch-hover-bg': resolvedAccent,
                  '--ch-hover-fg': '#121212',
                }}>
                <span className='chamfer-inner deck-btn-inner'>
                  <svg
                    width='15'
                    height='15'
                    viewBox='0 0 24 24'
                    fill='none'>
                    <path
                      d='M19 12H5M5 12L11 6M5 12L11 18'
                      stroke='currentColor'
                      strokeWidth='2.4'
                      strokeLinecap='square'
                    />
                  </svg>
                </span>
              </motion.button>

              <motion.button
                type='button'
                className='chamfer-frame deck-chamfer-btn deck-btn-auto'
                onClick={() => setIsPlaying((p) => !p)}
                whileTap={{ scale: 0.95 }}
                data-cursor={isPlaying ? 'PAUSE AUTO' : 'START AUTO'}
                style={{
                  '--ch-border-color': isPlaying ? resolvedAccent : deckInk,
                  '--ch-bg': isPlaying ? deckInk : deckBg,
                  '--ch-fg': isPlaying ? deckBg : deckInk,
                  '--ch-hover-border': resolvedAccent,
                  '--ch-hover-bg': isPlaying ? deckInk : deckSurface,
                  '--ch-hover-fg': isPlaying ? deckBg : deckInk,
                }}>
                <span className='chamfer-inner deck-btn-auto-inner'>
                  {isPlaying ? (
                    <svg
                      width='11'
                      height='11'
                      viewBox='0 0 24 24'
                      fill='currentColor'>
                      <rect
                        x='5'
                        y='4'
                        width='5'
                        height='16'
                      />
                      <rect
                        x='14'
                        y='4'
                        width='5'
                        height='16'
                      />
                    </svg>
                  ) : (
                    <svg
                      width='11'
                      height='11'
                      viewBox='0 0 24 24'
                      fill='currentColor'>
                      <polygon points='5,3 20,12 5,21' />
                    </svg>
                  )}
                  <span>{isPlaying ? 'AUTO | ON' : 'AUTO | OFF'}</span>
                  {isPlaying && (
                    <motion.span
                      key={`progress-${activeIndex}`}
                      initial={{ scaleX: 0 }}
                      animate={{ scaleX: 1 }}
                      transition={{ duration: 3.4, ease: 'linear' }}
                      style={{
                        position: 'absolute',
                        left: 0,
                        right: 0,
                        bottom: 0,
                        height: '3px',
                        backgroundColor: resolvedAccent,
                        transformOrigin: 'left center',
                      }}
                    />
                  )}
                </span>
              </motion.button>

              <motion.button
                type='button'
                className='chamfer-frame deck-chamfer-btn deck-btn-icon'
                onClick={handleNext}
                whileTap={{ scale: 0.92 }}
                data-cursor='NEXT'
                aria-label='Next case'
                style={{
                  '--ch-border-color': deckInk,
                  '--ch-bg': deckBg,
                  '--ch-fg': deckInk,
                  '--ch-hover-border': resolvedAccent,
                  '--ch-hover-bg': resolvedAccent,
                  '--ch-hover-fg': '#121212',
                }}>
                <span className='chamfer-inner deck-btn-inner'>
                  <svg
                    width='15'
                    height='15'
                    viewBox='0 0 24 24'
                    fill='none'>
                    <path
                      d='M5 12H19M19 12L13 6M19 12L13 18'
                      stroke='currentColor'
                      strokeWidth='2.4'
                      strokeLinecap='square'
                    />
                  </svg>
                </span>
              </motion.button>
            </div>

            <div
              className='deck-eq-bars'
              aria-hidden='true'>
              {[10, 18, 13, 20, 12, 16, 9, 15].map((h, i) => (
                <motion.span
                  key={i}
                  animate={
                    isPlaying
                      ? { height: [4, h, 7, Math.max(8, h - 4), 4] }
                      : { height: 4 }
                  }
                  transition={{
                    duration: 0.85 + (i % 3) * 0.25,
                    repeat: Infinity,
                    ease: 'easeInOut',
                  }}
                  style={{
                    width: '2.5px',
                    backgroundColor: resolvedAccent,
                    display: 'inline-block',
                  }}
                />
              ))}
            </div>
          </div>
        </div>

        {/* RIGHT PANEL: True Physical Chamfered Stacking Card Deck */}
        <div
          onWheel={handleStackWheel}
          style={{
            display: 'flex',
            flexDirection: 'column',
            gap: '12px',
            minWidth: 0,
          }}>
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              gap: '8px',
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: 'clamp(9.5px, 1.05vw, 11px)',
              color: deckMuted,
              letterSpacing: '0.08em',
            }}>
            <span>STACKED CASE DECK</span>
            <span
              style={{
                color: resolvedAccent,
                fontWeight: 700,
                flexShrink: 0,
              }}>
              {String(activeIndex + 1).padStart(2, '0')} |{' '}
              {String(total).padStart(2, '0')} STACKED
            </span>
          </div>

          <div
            style={{
              position: 'relative',
              height: '440px',
              width: '100%',
            }}>
            {items.map((item, idx) => {
              const isSelected = idx === activeIndex;
              const isPassed = idx < activeIndex;
              const isHovered = hoveredRow === idx;
              const showSweep = isSelected || isHovered;

              let targetY = 0;
              let targetScale = 1;
              let zIndex = 10;
              let cardHeight = 62;
              let opacity = 1;

              if (isPassed) {
                const visibleSlot = Math.min(idx, 3);
                targetY = visibleSlot * stackHeaderOffset;
                const depthBehind = activeIndex - idx;
                targetScale = Math.max(0.91, 1 - depthBehind * 0.024);
                zIndex = 10 + idx;
                cardHeight = 64;
                opacity = Math.max(0.45, 0.9 - depthBehind * 0.14);
              } else if (isSelected) {
                targetY = activeTop;
                targetScale = 1;
                zIndex = 40;
                cardHeight = activeCardHeight;
                opacity = 1;
              } else {
                const aheadIdx = idx - activeIndex - 1;
                targetY = activeTop + activeCardHeight + 10 + aheadIdx * 64;
                targetScale = Math.max(0.95, 1 - (aheadIdx + 1) * 0.012);
                zIndex = 30 - aheadIdx;
                cardHeight = 58;
                opacity =
                  targetY > 395 ? 0 : Math.max(0.65, 1 - aheadIdx * 0.1);
              }

              const cardBorderColor = isSelected
                ? isDarkChamberActive
                  ? '#F4F3EF'
                  : '#121212'
                : isHovered
                  ? resolvedAccent
                  : deckBorder;

              return (
                <motion.div
                  key={item.id || idx}
                  className='chamfer-frame deck-stack-card'
                  animate={{
                    y: targetY,
                    scale: targetScale,
                    height: cardHeight,
                    opacity,
                  }}
                  transition={{
                    type: 'spring',
                    stiffness: 320,
                    damping: 30,
                    mass: 0.75,
                  }}
                  onMouseEnter={() => setHoveredRow(idx)}
                  onMouseLeave={() => setHoveredRow(null)}
                  onClick={() => handleSelectIndex(idx, true)}
                  data-cursor={
                    isPassed ? 'UNSTACK' : isSelected ? 'ACTIVE' : 'SELECT'
                  }
                  style={{
                    '--ch-border-color': cardBorderColor,
                    '--ch-bg': deckSurface,
                    position: 'absolute',
                    top: 0,
                    left: 0,
                    right: 0,
                    cursor: 'pointer',
                    zIndex,
                    transformOrigin: 'top center',
                    pointerEvents: opacity === 0 ? 'none' : 'auto',
                  }}>
                  <div
                    className={`chamfer-inner-abs deck-stack-card-inner ${
                      isSelected ? 'is-selected' : ''
                    }`}>
                    {/* Left-to-Right Directional Accent Wipe (clipped cleanly by chamfer) */}
                    <div
                      style={{
                        position: 'absolute',
                        inset: 0,
                        backgroundColor: resolvedAccent,
                        transform: showSweep ? 'scaleX(1)' : 'scaleX(0)',
                        transformOrigin: 'left center',
                        transition:
                          'transform 0.48s cubic-bezier(0.16, 1, 0.3, 1)',
                        zIndex: 0,
                      }}
                    />

                    <div
                      style={{
                        position: 'relative',
                        zIndex: 1,
                        display: 'flex',
                        flexDirection: 'column',
                        justifyContent: 'space-between',
                        height: '100%',
                        minWidth: 0,
                      }}>
                      <div
                        style={{
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          gap: '12px',
                          minWidth: 0,
                        }}>
                        <div
                          style={{
                            display: 'flex',
                            alignItems: 'baseline',
                            gap: 'clamp(8px, 1.4vw, 14px)',
                            minWidth: 0,
                          }}>
                          <span
                            style={{
                              fontFamily: "'JetBrains Mono', monospace",
                              fontSize: '12px',
                              fontWeight: 700,
                              color: showSweep ? '#121212' : resolvedAccent,
                              transition: 'color 0.25s ease',
                              flexShrink: 0,
                            }}>
                            {item.index || String(idx + 1).padStart(2, '0')}
                          </span>
                          <span
                            style={{
                              fontFamily: "'Plus Jakarta Sans', sans-serif",
                              fontWeight: 700,
                              fontSize: 'clamp(0.92rem, 1.3vw, 1.02rem)',
                              letterSpacing: '-0.02em',
                              color: showSweep ? '#121212' : deckInk,
                              whiteSpace: 'nowrap',
                              overflow: 'hidden',
                              textOverflow: 'ellipsis',
                            }}>
                            <RollingText
                              hovered={isHovered}
                              hoverColor='#F4F3EF'
                              charStagger={false}>
                              {item.title}
                            </RollingText>
                          </span>
                        </div>

                        <div
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: 'clamp(6px, 1.1vw, 10px)',
                            flexShrink: 0,
                          }}>
                          <span
                            className='deck-card-cat'
                            style={{
                              fontFamily: "'JetBrains Mono', monospace",
                              fontSize: '10px',
                              fontWeight: 600,
                              color: showSweep ? '#121212' : deckMuted,
                              textTransform: 'uppercase',
                            }}>
                            {item.category}
                          </span>
                          <a
                            href='/projects'
                            className='chamfer-frame deck-chamfer-btn deck-btn-mini'
                            onClick={(e) => e.stopPropagation()}
                            aria-label={`Open ${item.title}`}
                            style={{
                              '--ch-border-color': showSweep
                                ? '#121212'
                                : deckInk,
                              '--ch-bg': showSweep ? '#F4F3EF' : deckBg,
                              '--ch-fg': showSweep ? '#121212' : deckInk,
                              '--ch-hover-border': '#121212',
                              '--ch-hover-bg': '#121212',
                              '--ch-hover-fg': '#F4F3EF',
                              textDecoration: 'none',
                            }}>
                            <span className='chamfer-inner deck-btn-inner'>
                              <svg
                                width='12'
                                height='12'
                                viewBox='0 0 24 24'
                                fill='none'>
                                <path
                                  d='M7 17L17 7M17 7H8M17 7V16'
                                  stroke='currentColor'
                                  strokeWidth='2.4'
                                  strokeLinecap='square'
                                />
                              </svg>
                            </span>
                          </a>
                        </div>
                      </div>

                      {/* Expanded Detail Strip Visible on Active Stacked Card */}
                      {isSelected && (
                        <div
                          style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            gap: '12px',
                            paddingTop: '10px',
                            borderTop: '1px solid rgba(18, 18, 18, 0.22)',
                            fontFamily: "'JetBrains Mono', monospace",
                            fontSize: '10px',
                            fontWeight: 700,
                            color: '#121212',
                          }}>
                          <span
                            style={{
                              minWidth: 0,
                              overflow: 'hidden',
                              textOverflow: 'ellipsis',
                              whiteSpace: 'nowrap',
                            }}>
                            {item.metric}
                          </span>
                          <span style={{ flexShrink: 0 }}>
                            YEAR | {item.year}
                          </span>
                        </div>
                      )}
                    </div>
                  </div>
                </motion.div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
/**
 * Plakat Visual Sertifikat & Penghargaan (Image jika ada, atau Typographic Plaque)
 */
function CredentialPlaqueArtwork({
  item,
  accentColor = '#D94E28',
  compact = false,
}) {
  const hasImage = Boolean(item?.image_url && item.image_url.trim() !== '');

  if (hasImage) {
    return (
      <div
        style={{
          position: 'relative',
          width: '100%',
          height: '100%',
          backgroundColor: '#EAE7DF',
        }}>
        <img
          src={item.image_url}
          alt={item.title || 'Credential'}
          loading='lazy'
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            display: 'block',
          }}
        />
        {!compact && (
          <div
            style={{
              position: 'absolute',
              bottom: '10px',
              right: '10px',
              padding: '4px 8px',
              backgroundColor: 'rgba(18, 18, 18, 0.86)',
              color: '#F4F3EF',
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: '10px',
              letterSpacing: '0.08em',
            }}>
            {item.issuer} · {item.year}
          </div>
        )}
      </div>
    );
  }

  // Fallback: Plakat Sertifikat Tipografi Editorial (Brutalist Seal)
  return (
    <div
      style={{
        position: 'relative',
        width: '100%',
        height: '100%',
        padding: compact ? '10px 12px' : '22px 26px',
        backgroundColor: '#EAE7DF',
        backgroundImage:
          'radial-gradient(rgba(18, 18, 18, 0.14) 1px, transparent 1px)',
        backgroundSize: compact ? '10px 10px' : '16px 16px',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        boxSizing: 'border-box',
        color: '#121212',
      }}>
      {/* Baris Atas: Nomor Arsip & Tahun */}
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          fontFamily: "'JetBrains Mono', monospace",
          fontSize: compact ? '9px' : '11px',
          letterSpacing: '0.08em',
          fontWeight: 700,
          borderBottom: '1px solid rgba(18, 18, 18, 0.2)',
          paddingBottom: compact ? '4px' : '10px',
        }}>
        <span style={{ color: `var(--theme-accent, ${accentColor})` }}>
          CRED | {item.index || '01'}
        </span>
        <span>{item.year || '2026'}</span>
      </div>

      {/* Bagian Tengah: Stempel Geometris & Penerbit */}
      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          gap: compact ? '4px' : '10px',
          my: 'auto',
        }}>
        {!compact && (
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <svg
              width='28'
              height='28'
              viewBox='0 0 28 28'
              fill='none'
              aria-hidden='true'>
              <rect
                x='1'
                y='1'
                width='26'
                height='26'
                stroke='#121212'
                strokeWidth='1.5'
              />
              <circle
                cx='14'
                cy='14'
                r='6'
                stroke={accentColor}
                strokeWidth='2'
              />
              <line
                x1='14'
                y1='2'
                x2='14'
                y2='6'
                stroke='#121212'
                strokeWidth='1.5'
              />
              <line
                x1='14'
                y1='22'
                x2='14'
                y2='26'
                stroke='#121212'
                strokeWidth='1.5'
              />
            </svg>
            <span
              style={{
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '11px',
                fontWeight: 700,
                letterSpacing: '0.06em',
                textTransform: 'uppercase',
              }}>
              {item.issuer || 'VERIFIED INSTITUTION'}
            </span>
          </div>
        )}

        <div
          style={{
            fontFamily: "'Plus Jakarta Sans', sans-serif",
            fontSize: compact ? '11px' : 'clamp(1.05rem, 1.8vw, 1.45rem)',
            fontWeight: 800,
            lineHeight: 1.2,
            letterSpacing: '-0.02em',
            display: '-webkit-box',
            WebkitLineClamp: compact ? 2 : 3,
            WebkitBoxOrient: 'vertical',
            overflow: 'hidden',
          }}>
          {item.title}
        </div>
      </div>

      {/* Baris Bawah: Badge Predikat */}
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          fontFamily: "'JetBrains Mono', monospace",
          fontSize: compact ? '8px' : '10px',
          letterSpacing: '0.07em',
          borderTop: '1px solid rgba(18, 18, 18, 0.2)',
          paddingTop: compact ? '4px' : '8px',
          color: '#5A5A54',
        }}>
        <span
          style={{
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap',
          }}>
          {compact ? item.issuer : item.metric || item.category}
        </span>
        {!compact && (
          <span
            style={{
              width: '8px',
              height: '8px',
              backgroundColor: `var(--theme-accent, ${accentColor})`,
              flexShrink: 0,
            }}
          />
        )}
      </div>
    </div>
  );
}

const HONORS_LANDSCAPE_TRACES = [
  {
    id: 'hl-in-l',
    d: 'M 410 0 V 188 L 368 230 H 312 L 284 258 V 632 L 320 668 H 368 L 410 710 V 900',
    dir: 1,
    ps: -20,
  },
  {
    id: 'hl-in-r',
    d: 'M 1030 0 V 188 L 1072 230 H 1128 L 1156 258 V 632 L 1120 668 H 1072 L 1030 710 V 900',
    dir: 1,
    ps: -60,
  },
  {
    id: 'hl-bus-l',
    d: 'M 0 340 H 188 L 236 388 H 284',
    dir: 1,
    ps: 20,
  },
  {
    id: 'hl-bus-r',
    d: 'M 1440 340 H 1252 L 1204 388 H 1156',
    dir: -1,
    ps: 40,
  },
  {
    id: 'hl-branch-l',
    d: 'M 284 548 H 214 L 166 596 H 52 L 22 626 V 820',
    dir: 1,
    ps: 50,
  },
  {
    id: 'hl-branch-r',
    d: 'M 1156 548 H 1226 L 1274 596 H 1388 L 1418 626 V 820',
    dir: -1,
    ps: -30,
  },
  {
    id: 'hl-cross-top',
    d: 'M 410 116 H 566 L 598 84 H 842 L 874 116 H 1030',
    dir: 1,
    ps: -10,
  },
  {
    id: 'hl-cross-bot',
    d: 'M 410 778 H 584 L 614 808 H 826 L 856 778 H 1030',
    dir: -1,
    ps: 30,
  },
];

const HONORS_LANDSCAPE_NODES = [
  { cx: 410, cy: 116, r: 3.4 },
  { cx: 1030, cy: 116, r: 3.4 },
  { cx: 410, cy: 188, r: 4.2 },
  { cx: 1030, cy: 188, r: 4.2 },
  { cx: 284, cy: 388, r: 3.8 },
  { cx: 1156, cy: 388, r: 3.8 },
  { cx: 284, cy: 548, r: 3.6 },
  { cx: 1156, cy: 548, r: 3.6 },
  { cx: 410, cy: 710, r: 4.2 },
  { cx: 1030, cy: 710, r: 4.2 },
  { cx: 22, cy: 820, r: 3.4 },
  { cx: 1418, cy: 820, r: 3.4 },
];

const HONORS_PORTRAIT_TRACES = [
  {
    id: 'hp-in-l',
    d: 'M 54 0 V 140 L 22 172 V 620 L 54 652 V 900',
    dir: 1,
    ps: -30,
  },
  {
    id: 'hp-in-r',
    d: 'M 376 0 V 140 L 408 172 V 620 L 376 652 V 900',
    dir: 1,
    ps: 50,
  },
  { id: 'hp-tap-l', d: 'M 22 310 H 56', dir: 1, ps: 10 },
  { id: 'hp-tap-r', d: 'M 408 310 H 374', dir: -1, ps: 30 },
  {
    id: 'hp-cross-top',
    d: 'M 54 88 H 128 L 146 70 H 284 L 302 88 H 376',
    dir: 1,
    ps: -20,
  },
  {
    id: 'hp-cross-bot',
    d: 'M 54 764 H 146 L 166 784 H 264 L 284 764 H 376',
    dir: -1,
    ps: 40,
  },
];

const HONORS_PORTRAIT_NODES = [
  { cx: 54, cy: 140, r: 3.8 },
  { cx: 376, cy: 140, r: 3.8 },
  { cx: 56, cy: 310, r: 3.2 },
  { cx: 374, cy: 310, r: 3.2 },
  { cx: 54, cy: 652, r: 3.8 },
  { cx: 376, cy: 652, r: 3.8 },
];

const HonorsCircuitOverlay = React.memo(function HonorsCircuitOverlay({
  accentColor = '#D94E28',
  stateRef = null,
}) {
  const rootRef = useRef(null);
  const [tail, setTail] = useState(null);
  const strokeColor = 'var(--theme-ink, #121212)';
  const resolvedAccent = `var(--theme-accent, ${accentColor})`;

  useLayoutEffect(() => {
    const root = rootRef.current;
    if (!root || !stateRef) return;
    stateRef.current = {
      draws: Array.from(
        root.querySelectorAll('.honors-circuit-svg .portal-circuit-draw'),
      ),
      pulses: Array.from(
        root.querySelectorAll('.honors-circuit-svg .portal-circuit-pulse'),
      ),
      nodes: Array.from(
        root.querySelectorAll('.honors-circuit-svg .portal-circuit-node'),
      ),
    };
    // Match PortalExit fully-drawn state at seam immediately on mount
    applyCircuitProgress(stateRef, 1, 0.25, 0.9);
  }, [stateRef]);

  useLayoutEffect(() => {
    const root = rootRef.current;
    if (!root || typeof window === 'undefined') return undefined;

    let rafId = 0;
    const measureTail = () => {
      const rootRect = root.getBoundingClientRect();
      if (rootRect.width <= 0 || rootRect.height <= 0) return;

      const svgs = root.querySelectorAll('.honors-circuit-svg');
      let activeSvg = null;
      for (const s of svgs) {
        const sr = s.getBoundingClientRect();
        if (
          sr.width > 0 &&
          sr.height > 0 &&
          window.getComputedStyle(s).display !== 'none'
        ) {
          activeSvg = s;
          break;
        }
      }
      if (!activeSvg) return;

      const svgRect = activeSvg.getBoundingClientRect();
      const tailTop = svgRect.bottom - rootRect.top;
      const tailH = rootRect.height - tailTop;
      if (tailH <= 1.5) {
        setTail((prev) => (prev === null ? prev : null));
        return;
      }

      const vb = activeSvg.viewBox && activeSvg.viewBox.baseVal;
      const vw = vb && vb.width > 0 ? vb.width : 1440;
      const vh = vb && vb.height > 0 ? vb.height : 900;
      const isPort = vw < 800;
      const scale = Math.max(svgRect.width / vw, svgRect.height / vh);
      const offX = (svgRect.width - vw * scale) * 0.5;
      const baseX = svgRect.left - rootRect.left + offX;

      const next = {
        w: Math.round(rootRect.width * 10) / 10,
        top: Math.round(tailTop * 10) / 10,
        h: Math.round(tailH * 10) / 10,
        xL: Math.round((baseX + (isPort ? 54 : 410) * scale) * 10) / 10,
        xR: Math.round((baseX + (isPort ? 376 : 1030) * scale) * 10) / 10,
      };
      setTail((prev) => {
        if (
          prev &&
          Math.abs(prev.w - next.w) < 0.4 &&
          Math.abs(prev.top - next.top) < 0.4 &&
          Math.abs(prev.h - next.h) < 0.4 &&
          Math.abs(prev.xL - next.xL) < 0.4 &&
          Math.abs(prev.xR - next.xR) < 0.4
        ) {
          return prev;
        }
        return next;
      });
    };

    const schedule = () => {
      if (rafId) cancelAnimationFrame(rafId);
      rafId = requestAnimationFrame(measureTail);
    };

    measureTail();
    let ro = null;
    if (typeof ResizeObserver !== 'undefined') {
      ro = new ResizeObserver(schedule);
      ro.observe(root);
      root.querySelectorAll('.honors-circuit-svg').forEach((s) => ro.observe(s));
    }
    window.addEventListener('resize', schedule);
    window.addEventListener('orientationchange', schedule);
    return () => {
      if (rafId) cancelAnimationFrame(rafId);
      if (ro) ro.disconnect();
      window.removeEventListener('resize', schedule);
      window.removeEventListener('orientationchange', schedule);
    };
  }, []);

  const renderSvg = (cls, viewBox, traces, nodes, strokeW) => (
    <svg
      className={`portal-circuit-svg honors-circuit-svg ${cls}`}
      viewBox={viewBox}
      preserveAspectRatio='xMidYMid slice'
      fill='none'
      aria-hidden='true'>
      {traces.map((t) => (
        <g key={t.id}>
          <path
            className='portal-circuit-rail'
            d={t.d}
            stroke={strokeColor}
            strokeWidth={strokeW}
            strokeLinecap='square'
            strokeLinejoin='round'
            vectorEffect='non-scaling-stroke'
          />
          <path
            className='portal-circuit-draw'
            d={t.d}
            pathLength='1000'
            strokeDasharray='1000'
            strokeDashoffset='0'
            stroke={strokeColor}
            strokeWidth={strokeW + 0.35}
            strokeLinecap='square'
            strokeLinejoin='round'
            vectorEffect='non-scaling-stroke'
          />
          <path
            className='portal-circuit-pulse'
            d={t.d}
            pathLength='1000'
            strokeDasharray='105 895'
            strokeDashoffset={t.ps}
            data-dir={t.dir}
            data-ps={t.ps}
            stroke={resolvedAccent}
            strokeWidth={strokeW + 1.05}
            strokeLinecap='round'
            strokeLinejoin='round'
            vectorEffect='non-scaling-stroke'
          />
        </g>
      ))}
      {nodes.map((n, idx) => (
        <g key={`${cls}-hn-${idx}`}>
          <circle
            cx={n.cx}
            cy={n.cy}
            r={n.r + 3.4}
            stroke={strokeColor}
            strokeWidth={0.95}
            strokeOpacity={0.22}
            vectorEffect='non-scaling-stroke'
            fill='none'
          />
          <circle
            className='portal-circuit-node'
            cx={n.cx}
            cy={n.cy}
            r={n.r}
            fill={resolvedAccent}
            style={{
              transformBox: 'fill-box',
              transformOrigin: 'center',
              opacity: 0.9,
            }}
          />
        </g>
      ))}
    </svg>
  );

  return (
    <div
      ref={rootRef}
      className='portal-circuit-overlay honors-circuit-overlay'
      style={{ zIndex: 0 }}
      aria-hidden='true'>
      {renderSvg(
        'portal-circuit-landscape',
        '0 0 1440 900',
        HONORS_LANDSCAPE_TRACES,
        HONORS_LANDSCAPE_NODES,
        1.1,
      )}
      {renderSvg(
        'portal-circuit-portrait',
        '0 0 430 900',
        HONORS_PORTRAIT_TRACES,
        HONORS_PORTRAIT_NODES,
        1.1,
      )}
      {tail && (
        <svg
          className='honors-circuit-tail'
          viewBox={`0 0 ${tail.w} ${tail.h + 1}`}
          style={{
            top: `${tail.top - 0.5}px`,
            height: `${tail.h + 1}px`,
          }}
          fill='none'
          aria-hidden='true'>
          {[tail.xL, tail.xR].map((tx, idx) => {
            const d = `M ${tx} 0 V ${tail.h + 1}`;
            return (
              <g key={idx}>
                <path
                  className='portal-circuit-rail'
                  d={d}
                  stroke={strokeColor}
                  strokeWidth={1.1}
                  strokeLinecap='round'
                  vectorEffect='non-scaling-stroke'
                />
                <path
                  className='portal-circuit-draw'
                  d={d}
                  stroke={strokeColor}
                  strokeWidth={1.45}
                  strokeLinecap='round'
                  vectorEffect='non-scaling-stroke'
                />
                <path
                  className='portal-circuit-pulse honors-tail-pulse'
                  d={d}
                  stroke={resolvedAccent}
                  strokeWidth={2.15}
                  strokeLinecap='round'
                  pathLength='1000'
                  strokeDasharray='105 895'
                  vectorEffect='non-scaling-stroke'
                />
              </g>
            );
          })}
        </svg>
      )}
    </div>
  );
});

export function CoverflowStage({ items = [], accentColor = '#D94E28' }) {
  const stageRef = useRef(null);
  const stRef = useRef(null);
  const honorsCircuitState = useRef(null);
  const previewTiltRef = useRef(null);
  const touchStartXRef = useRef(null);
  const [activeIndex, setActiveIndex] = useState(0);
  const [scrollProgress, setScrollProgress] = useState(0);

  const total = items.length;

  useEffect(() => {
    if (!stageRef.current || total === 0) return;

    const mm = gsap.matchMedia();
    mm.add(
      {
        isDesktop:
          '(min-width: 1024px) and (min-height: 620px) and (prefers-reduced-motion: no-preference)',
        isTouch:
          '(max-width: 1023px) and (prefers-reduced-motion: no-preference), (max-height: 619px) and (prefers-reduced-motion: no-preference)',
        reduceMotion: '(prefers-reduced-motion: reduce)',
      },
      (context) => {
        const { isDesktop, reduceMotion } = context.conditions;

        if (reduceMotion) {
          applyCircuitProgress(honorsCircuitState, 1, 0.28, 0.9);
          return;
        }

        if (isDesktop) {
          // Entry scrub as Honors enters below PortalExit
          ScrollTrigger.create({
            trigger: stageRef.current,
            start: 'top bottom',
            end: 'top top',
            scrub: 0.6,
            invalidateOnRefresh: true,
            onUpdate: (self) => {
              if (!stRef.current || stRef.current.progress <= 0.001) {
                applyCircuitProgress(
                  honorsCircuitState,
                  1,
                  self.progress * 0.28,
                  0.78 + self.progress * 0.14,
                );
              }
            },
          });

          // Pinned deck scrub driving counterweight parallax + live circuit pulse
          stRef.current = ScrollTrigger.create({
            trigger: stageRef.current,
            start: 'top top',
            end: () => `+=${Math.max(1, total - 1) * 720}`,
            pin: true,
            anticipatePin: 1,
            scrub: 0.85,
            snap:
              total > 1
                ? {
                    snapTo: 1 / (total - 1),
                    duration: { min: 0.38, max: 0.78 },
                    delay: 0.22,
                    ease: 'power1.inOut',
                  }
                : undefined,
            onUpdate: (self) => {
              setScrollProgress(self.progress);
              const idx = Math.min(
                total - 1,
                Math.max(0, Math.round(self.progress * (total - 1))),
              );
              setActiveIndex(idx);
              applyCircuitProgress(
                honorsCircuitState,
                1,
                0.28 + self.progress * 0.72,
                0.88 + self.progress * 0.12,
              );
            },
            onRefresh: (self) => {
              applyCircuitProgress(
                honorsCircuitState,
                1,
                0.28 + self.progress * 0.72,
                0.88 + self.progress * 0.12,
              );
            },
          });

          return () => {
            stRef.current = null;
          };
        }

        // Touch / unpinned viewport: gentle scroll-scrubbed circuit pulse
        ScrollTrigger.create({
          trigger: stageRef.current,
          start: 'top bottom',
          end: 'bottom top',
          scrub: 0.6,
          invalidateOnRefresh: true,
          onUpdate: (self) => {
            applyCircuitProgress(
              honorsCircuitState,
              1,
              self.progress,
              0.76 + self.progress * 0.24,
            );
          },
        });
      },
    );

    return () => mm.revert();
  }, [total]);

  const handleStagePointerMove = useCallback((e) => {
    const el = previewTiltRef.current;
    if (!el || typeof window === 'undefined') return;
    if (
      !window.matchMedia(
        '(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)',
      ).matches
    ) {
      return;
    }
    const rect = el.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    const mx = Math.max(
      -0.5,
      Math.min(0.5, (e.clientX - rect.left) / rect.width - 0.5),
    );
    const my = Math.max(
      -0.5,
      Math.min(0.5, (e.clientY - rect.top) / rect.height - 0.5),
    );
    el.style.setProperty('--tilt-x', `${(-my * 4.2).toFixed(2)}deg`);
    el.style.setProperty('--tilt-y', `${(mx * 5.2).toFixed(2)}deg`);
    el.style.setProperty('--pan-x', `${(-mx * 14).toFixed(2)}px`);
    el.style.setProperty('--pan-y', `${(-my * 6.5).toFixed(2)}px`);
  }, []);

  const handleStagePointerLeave = useCallback(() => {
    const el = previewTiltRef.current;
    if (!el) return;
    el.style.setProperty('--tilt-x', '0deg');
    el.style.setProperty('--tilt-y', '0deg');
    el.style.setProperty('--pan-x', '0px');
    el.style.setProperty('--pan-y', '0px');
  }, []);

  if (!items || total === 0) return null;

  const safeActiveIndex = Math.min(activeIndex, Math.max(0, total - 1));

  const jumpToSlide = (targetIdx) => {
    const clamped = Math.max(0, Math.min(total - 1, targetIdx));
    if (!stRef.current || total <= 1) {
      setActiveIndex(clamped);
      setScrollProgress(total > 1 ? clamped / (total - 1) : 0);
      return;
    }
    const targetProgress = clamped / (total - 1);
    const targetY =
      stRef.current.start +
      targetProgress * (stRef.current.end - stRef.current.start);
    window.scrollTo({ top: targetY, behavior: 'smooth' });
  };

  const current = items[safeActiveIndex] || items[0];
  const continuousIdx = scrollProgress * Math.max(1, total - 1);
  const localFraction = continuousIdx - safeActiveIndex;

  // Counterweight Depth Parallax Contact Sheet (left glides UP, right glides DOWN)
  const renderParallaxRail = (side) => {
    const isLeft = side === 'left';
    const sideDir = isLeft ? 1 : -1;

    return (
      <div
        className={`coverflow-rail honors-rail-track ${
          isLeft ? 'is-left' : 'is-right'
        }`}
        aria-label={isLeft ? 'Credential reel left' : 'Credential reel right'}>
        {items.map((item, idx) => {
          const rawOffset = idx - continuousIdx;
          const signedOffset = isLeft ? rawOffset : -rawOffset;
          const absOffset = Math.abs(rawOffset);
          const isCenterMatch = idx === safeActiveIndex;
          const isVisible = absOffset <= 2.65;

          const xPull = isCenterMatch
            ? sideDir * 14
            : sideDir * Math.max(-14, 2 - absOffset * 7.5);
          const scaleVal = isCenterMatch
            ? 1.05
            : Math.max(0.76, 0.94 - absOffset * 0.08);
          const opacityVal = isCenterMatch
            ? 1
            : isVisible
              ? Math.max(0.18, 0.72 - absOffset * 0.21)
              : 0;
          const blurPx = isCenterMatch ? 0 : Math.min(1.5, absOffset * 0.55);
          const grayVal = isCenterMatch ? 0 : Math.min(0.85, absOffset * 0.4);

          return (
            <button
              key={`${side}-${item.id || idx}`}
              type='button'
              tabIndex={isVisible ? 0 : -1}
              aria-hidden={!isVisible}
              aria-label={`View credential ${item.index}: ${item.title}`}
              onClick={() => jumpToSlide(idx)}
              data-cursor={`VIEW ${item.index}`}
              className={`honors-chamfer-frame honors-rail-card${
                isCenterMatch ? ' is-active' : ''
              }`}
              style={{
                '--hc-y-off': signedOffset.toFixed(4),
                '--hc-x': `${xPull.toFixed(2)}px`,
                '--hc-scale': scaleVal.toFixed(4),
                '--hc-opacity': opacityVal.toFixed(3),
                '--hc-blur': `${blurPx.toFixed(2)}px`,
                '--hc-gray': grayVal.toFixed(2),
                '--hc-border-color': isCenterMatch
                  ? `var(--theme-accent, ${accentColor})`
                  : 'var(--theme-border, #D6D3C9)',
                '--hc-b': isCenterMatch ? '1.5px' : '1px',
                zIndex: isCenterMatch
                  ? 6
                  : Math.max(1, 5 - Math.round(absOffset)),
                pointerEvents: isVisible ? 'auto' : 'none',
              }}>
              <div className='honors-chamfer-inner'>
                <CredentialPlaqueArtwork
                  item={item}
                  accentColor={accentColor}
                  compact={true}
                />
              </div>
            </button>
          );
        })}
      </div>
    );
  };

  return (
    <div
      ref={stageRef}
      className='stage-pinned-shell honors-stage-shell'
      style={{
        position: 'relative',
        isolation: 'isolate',
        width: '100%',
        backgroundColor: 'var(--theme-bg, #F4F3EF)',
        color: 'var(--theme-ink, #121212)',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        gap: '18px',
        padding: '24px clamp(16px, 3.5vw, 48px)',
      }}>
      <HonorsCircuitOverlay
        accentColor={accentColor}
        stateRef={honorsCircuitState}
      />

      <div
        style={{
          position: 'relative',
          zIndex: 2,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '8px',
          fontFamily: "'JetBrains Mono', monospace",
          fontSize: '11px',
          letterSpacing: '0.08em',
        }}>
        <span
          style={{
            color: `var(--theme-accent, ${accentColor})`,
            fontWeight: 700,
          }}>
          03 | HONORS & CREDENTIALS
        </span>
        <span style={{ color: 'var(--theme-muted, #5A5A54)' }}>
          SWIPE, TAP OR SCROLL ↓
        </span>
        <span style={{ fontWeight: 700, fontSize: '13px' }}>
          {String(safeActiveIndex + 1).padStart(2, '0')} |{' '}
          {String(total).padStart(2, '0')}
        </span>
      </div>

      <div
        className='coverflow-grid'
        style={{
          position: 'relative',
          zIndex: 2,
          flex: 1,
          alignItems: 'center',
          justifyContent: 'space-between',
          width: '100%',
        }}>
        {renderParallaxRail('left')}

        {/* Center Chamfered Credential Plaque + Window Parallax */}
        <div
          onTouchStart={(e) => {
            if (e.touches && e.touches[0]) {
              touchStartXRef.current = e.touches[0].clientX;
            }
          }}
          onTouchEnd={(e) => {
            if (
              touchStartXRef.current !== null &&
              e.changedTouches &&
              e.changedTouches[0]
            ) {
              const deltaX =
                e.changedTouches[0].clientX - touchStartXRef.current;
              if (Math.abs(deltaX) > 36) {
                jumpToSlide(
                  deltaX < 0
                    ? (safeActiveIndex + 1) % total
                    : (safeActiveIndex - 1 + total) % total,
                );
              }
            }
            touchStartXRef.current = null;
          }}
          style={{
            display: 'flex',
            flexDirection: 'column',
            gap: '16px',
            width: '100%',
            maxWidth: '600px',
          }}>
          <div
            ref={previewTiltRef}
            className='honors-preview-wrap'
            onPointerMove={handleStagePointerMove}
            onPointerLeave={handleStagePointerLeave}>
            <div
              className='honors-chamfer-frame honors-preview-frame'
              style={{
                '--hc-border-color': 'var(--theme-ink, #121212)',
              }}
              data-cursor='SCROLL STAGE'>
              <div className='honors-chamfer-inner honors-preview-inner'>
                <div
                  className='honors-preview-parallax'
                  style={{
                    '--scroll-shift-y': `${(localFraction * -10).toFixed(2)}px`,
                  }}>
                  <AnimatePresence mode='wait'>
                    <motion.div
                      key={`stage-media-${current.id || safeActiveIndex}`}
                      initial={{
                        clipPath: 'inset(100% 0% 0% 0%)',
                        scale: 1.08,
                      }}
                      animate={{ clipPath: 'inset(0% 0% 0% 0%)', scale: 1.0 }}
                      exit={{ clipPath: 'inset(0% 0% 100% 0%)', scale: 1.04 }}
                      transition={{ duration: 0.5, ease: EDITORIAL_EASE }}
                      style={{
                        width: '100%',
                        height: '100%',
                      }}>
                      <CredentialPlaqueArtwork
                        item={current}
                        accentColor={accentColor}
                        compact={false}
                      />
                    </motion.div>
                  </AnimatePresence>
                </div>
              </div>
            </div>
          </div>

          {/* Touch & Quick-Step Bar (Chamfered Buttons + Angled Ticks) */}
          {total > 1 && (
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: '10px',
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: '11px',
              }}>
              <button
                type='button'
                className='honors-chamfer-btn'
                onClick={() =>
                  jumpToSlide((safeActiveIndex - 1 + total) % total)
                }>
                <span className='honors-chamfer-btn-inner'>← PREV</span>
              </button>
              <div
                style={{ display: 'flex', gap: '6px', alignItems: 'center' }}>
                {items.map((it, dotIdx) => (
                  <button
                    key={it.id || dotIdx}
                    type='button'
                    aria-label={`Slide ${dotIdx + 1}`}
                    onClick={() => jumpToSlide(dotIdx)}
                    className={`honors-step-tick${
                      dotIdx === safeActiveIndex ? ' is-active' : ''
                    }`}
                  />
                ))}
              </div>
              <button
                type='button'
                className='honors-chamfer-btn'
                onClick={() => jumpToSlide((safeActiveIndex + 1) % total)}>
                <span className='honors-chamfer-btn-inner'>NEXT →</span>
              </button>
            </div>
          )}

          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'minmax(0, 1fr)',
              minHeight: '100px',
            }}>
            {items.map((it, gIdx) => (
              <div
                key={`ghost-text-${it.id || gIdx}`}
                aria-hidden='true'
                style={{
                  gridArea: '1 / 1',
                  visibility: 'hidden',
                  pointerEvents: 'none',
                  userSelect: 'none',
                  minWidth: 0,
                }}>
                <div style={{ overflow: 'hidden' }}>
                  <div
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      flexWrap: 'wrap',
                      gap: '6px',
                      fontFamily: "'JetBrains Mono', monospace",
                      fontSize: '11px',
                      fontWeight: 700,
                    }}>
                    <span>{it.metric}</span>
                    <span>
                      {it.issuer} · {it.year}
                    </span>
                  </div>
                </div>
                <div style={{ overflow: 'hidden', marginTop: '6px' }}>
                  <h3
                    style={{
                      fontFamily: "'Plus Jakarta Sans', sans-serif",
                      fontSize: 'clamp(1.35rem, 2.5vw, 1.95rem)',
                      fontWeight: 800,
                      letterSpacing: '-0.03em',
                      lineHeight: 1.15,
                    }}>
                    {it.title}
                  </h3>
                </div>
                <div style={{ overflow: 'hidden', marginTop: '6px' }}>
                  <p
                    style={{
                      fontSize: '0.92rem',
                      lineHeight: 1.55,
                    }}>
                    {it.summary}
                  </p>
                </div>
              </div>
            ))}
            <div style={{ gridArea: '1 / 1', minWidth: 0 }}>
            <AnimatePresence mode='wait'>
              <motion.div key={`stage-text-${current.id || safeActiveIndex}`}>
                <div style={{ overflow: 'hidden' }}>
                  <motion.div
                    initial={{ y: '115%', skewY: 2.5, opacity: 0 }}
                    animate={{ y: '0%', skewY: 0, opacity: 1 }}
                    exit={{ y: '-110%', opacity: 0 }}
                    transition={{ duration: 0.42, ease: EDITORIAL_EASE }}
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      flexWrap: 'wrap',
                      gap: '6px',
                      fontFamily: "'JetBrains Mono', monospace",
                      fontSize: '11px',
                      color: `var(--theme-accent, ${accentColor})`,
                      fontWeight: 700,
                    }}>
                    <span>{current.metric}</span>
                    <span>
                      {current.issuer} · {current.year}
                    </span>
                  </motion.div>
                </div>

                <div style={{ overflow: 'hidden', marginTop: '6px' }}>
                  <motion.h3
                    initial={{ y: '115%', skewY: 2.5, opacity: 0 }}
                    animate={{ y: '0%', skewY: 0, opacity: 1 }}
                    exit={{ y: '-110%', opacity: 0 }}
                    transition={{
                      duration: 0.48,
                      delay: 0.06,
                      ease: EDITORIAL_EASE,
                    }}
                    style={{
                      fontFamily: "'Plus Jakarta Sans', sans-serif",
                      fontSize: 'clamp(1.35rem, 2.5vw, 1.95rem)',
                      fontWeight: 800,
                      letterSpacing: '-0.03em',
                      lineHeight: 1.15,
                    }}>
                    {current.title}
                  </motion.h3>
                </div>

                <div style={{ overflow: 'hidden', marginTop: '6px' }}>
                  <motion.p
                    initial={{ y: '115%', skewY: 2, opacity: 0 }}
                    animate={{ y: '0%', skewY: 0, opacity: 1 }}
                    exit={{ y: '-110%', opacity: 0 }}
                    transition={{
                      duration: 0.52,
                      delay: 0.12,
                      ease: EDITORIAL_EASE,
                    }}
                    style={{
                      fontSize: '0.92rem',
                      color: 'var(--theme-muted, #5A5A54)',
                      lineHeight: 1.55,
                    }}>
                    {current.summary}
                  </motion.p>
                </div>
              </motion.div>
            </AnimatePresence>
            </div>
          </div>
        </div>

        {renderParallaxRail('right')}
      </div>

      <div
        style={{
          position: 'relative',
          zIndex: 2,
          overflow: 'hidden',
          paddingTop: '8px',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '12px',
        }}>
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'minmax(0, 1fr)',
            flex: '1 1 auto',
            minWidth: 0,
            overflow: 'hidden',
          }}>
          {items.map((it, gIdx) => (
            <div
              key={`ghost-cat-${it.id || gIdx}`}
              aria-hidden='true'
              style={{
                gridArea: '1 / 1',
                visibility: 'hidden',
                pointerEvents: 'none',
                userSelect: 'none',
                fontFamily: "'Instrument Serif', Georgia, serif",
                fontStyle: 'italic',
                fontSize: 'clamp(1.35rem, 3vw, 2.4rem)',
                lineHeight: 1.1,
              }}>
              {it.index} — {it.category}
            </div>
          ))}
          <div style={{ gridArea: '1 / 1', minWidth: 0, overflow: 'hidden' }}>
            <AnimatePresence mode='wait'>
              <motion.div
                key={`slot-cat-${safeActiveIndex}`}
                initial={{ y: '100%' }}
                animate={{ y: '0%' }}
                exit={{ y: '-100%' }}
                transition={{ duration: 0.38, ease: EDITORIAL_EASE }}
                style={{
                  fontFamily: "'Instrument Serif', Georgia, serif",
                  fontStyle: 'italic',
                  fontSize: 'clamp(1.35rem, 3vw, 2.4rem)',
                  color: 'var(--theme-ink, #121212)',
                  lineHeight: 1.1,
                }}>
                {current.index} — {current.category}
              </motion.div>
            </AnimatePresence>
          </div>
        </div>

        <RollingLink
          href={current.verify_url || '/projects#credentials'}
          hoverColor={`var(--theme-accent, ${accentColor})`}
          cursorLabel='VERIFY'
          style={{
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: '11px',
            fontWeight: 700,
            color: 'var(--theme-ink, #121212)',
          }}>
          VIEW CREDENTIALS
        </RollingLink>
      </div>
    </div>
  );
}

function PixelMatrixWord({ text = 'T-04', accentColor = '#D94E28' }) {
  const chars = text.split('');
  return (
    <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
      {chars.map((ch, cIdx) => {
        const grid = PIXEL_GLYPHS[ch] || PIXEL_GLYPHS['0'];
        const isNumber = cIdx >= 2;
        return (
          <div
            key={`${ch}-${cIdx}`}
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(5, 5px)',
              gap: '2px',
            }}>
            {grid.flat().map((bit, bIdx) => (
              <span
                key={bIdx}
                style={{
                  width: '5px',
                  height: '5px',
                  backgroundColor: bit
                    ? isNumber
                      ? `var(--theme-accent, ${accentColor})`
                      : 'var(--theme-ink, #121212)'
                    : 'var(--theme-dot, rgba(18,18,18,0.08))',
                  transition: 'background-color 0.2s ease',
                }}
              />
            ))}
          </div>
        );
      })}
    </div>
  );
}

const DEFAULT_SKILL_STACK_FALLBACK = [
  { id: 'sk-1', index: '01', name: 'PANDAS', category: 'DATA WRANGLING', detail: 'GroupBy · Telemetry Pipelines', accent: false },
  { id: 'sk-2', index: '02', name: 'NUMPY', category: 'NUMERICAL COMPUTING', detail: 'Vectorized Arrays · Linear Ops', accent: false },
  { id: 'sk-3', index: '03', name: 'MATPLOTLIB', category: 'DATA VISUALIZATION', detail: 'OO API · Diagnostics & KDE', accent: true },
  { id: 'sk-4', index: '04', name: 'SCIPY', category: 'STATISTICAL TESTS', detail: 'Parametric & Non-Parametric', accent: false },
  { id: 'sk-5', index: '05', name: 'STATSMODELS', category: 'INFERENCE ENGINE', detail: 'Regression · Diagnostic Checks', accent: false },
  { id: 'sk-6', index: '06', name: 'SCIKIT-LEARN', category: 'MACHINE LEARNING', detail: 'Pipelines · CV & Feature Ops', accent: true },
  { id: 'sk-7', index: '07', name: 'LIGHTGBM', category: 'GRADIENT BOOSTING', detail: 'Tabular Modeling · Regularized', accent: false },
  { id: 'sk-8', index: '08', name: 'SHAP', category: 'MODEL EXPLAINABILITY', detail: 'Attribution · Bias & Audit', accent: false },
  { id: 'sk-9', index: '09', name: 'PYTORCH', category: 'DEEP LEARNING', detail: 'Tensors · Neural Architectures', accent: true },
  { id: 'sk-10', index: '10', name: 'SQL', category: 'RELATIONAL QUERY', detail: 'CTEs · Window Analytics', accent: false },
];

const EXTRA_SKILL_GLYPHS = {
  '+': [
    [0, 0, 0, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [1, 1, 1, 1, 1],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0],
  ],
  '/': [
    [0, 0, 0, 0, 1],
    [0, 0, 0, 1, 0],
    [0, 0, 0, 1, 0],
    [0, 0, 1, 0, 0],
    [0, 1, 0, 0, 0],
    [0, 1, 0, 0, 0],
    [1, 0, 0, 0, 0],
  ],
  '_': [
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [1, 1, 1, 1, 1],
  ],
  '#': [
    [0, 1, 0, 1, 0],
    [0, 1, 0, 1, 0],
    [1, 1, 1, 1, 1],
    [0, 1, 0, 1, 0],
    [1, 1, 1, 1, 1],
    [0, 1, 0, 1, 0],
    [0, 1, 0, 1, 0],
  ],
  ':': [
    [0, 0, 0, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0],
  ],
  '(': [
    [0, 0, 0, 1, 0],
    [0, 0, 1, 0, 0],
    [0, 1, 0, 0, 0],
    [0, 1, 0, 0, 0],
    [0, 1, 0, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 0, 1, 0],
  ],
  ')': [
    [0, 1, 0, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 0, 1, 0],
    [0, 0, 0, 1, 0],
    [0, 0, 0, 1, 0],
    [0, 0, 1, 0, 0],
    [0, 1, 0, 0, 0],
  ],
  '!': [
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 1, 0, 0],
  ],
  ' ': [
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
  ],
};

function _splitSkillLines(rawName, shouldWrap) {
  const clean = String(rawName || '').trim().toUpperCase().replace(/\s+/g, ' ');
  if (!clean) return ['ML'];
  if (clean.includes(' ') && (shouldWrap || clean.length > 13)) {
    const parts = clean.split(' ');
    if (parts.length === 2) return parts;
    const mid = Math.ceil(clean.length / 2);
    let bestSplit = 1;
    let bestDiff = Infinity;
    let acc = 0;
    for (let i = 0; i < parts.length - 1; i++) {
      acc += parts[i].length + (i > 0 ? 1 : 0);
      const diff = Math.abs(acc - mid);
      if (diff < bestDiff) {
        bestDiff = diff;
        bestSplit = i + 1;
      }
    }
    return [parts.slice(0, bestSplit).join(' '), parts.slice(bestSplit).join(' ')];
  }
  if (clean.includes('-') && (shouldWrap ? clean.length >= 8 : clean.length > 14)) {
    const hIdx = clean.indexOf('-');
    if (hIdx > 0 && hIdx < clean.length - 1) {
      return [clean.slice(0, hIdx + 1), clean.slice(hIdx + 1)];
    }
  }
  if (shouldWrap && clean.length >= 10) {
    const mid = Math.ceil(clean.length / 2);
    return [clean.slice(0, mid), clean.slice(mid)];
  }
  return [clean];
}

function _buildSkillMatrix(name, skillIdx, isAccent, isPortrait) {
  const lines = _splitSkillLines(name, isPortrait);
  const maxLen = lines.reduce((m, w) => Math.max(m, w.length), 1);
  // Adaptive micro-pixel subdivision for crisp ~60% hero aesthetic + steady 60fps
  const SUB = maxLen <= 6 ? 5 : maxLen <= 10 ? 4 : 3;
  const CHAR_COLS = 5 * SUB;
  const CHAR_ROWS = 7 * SUB;
  const CHAR_GAP = SUB;
  const LINE_GAP = Math.round(SUB * 2.2);

  let maxCols = 0;
  const lineWidths = lines.map((w) => {
    const lw = w.length * CHAR_COLS + Math.max(0, w.length - 1) * CHAR_GAP;
    if (lw > maxCols) maxCols = lw;
    return lw;
  });
  const totalRows = lines.length * CHAR_ROWS + Math.max(0, lines.length - 1) * LINE_GAP;

  const isHorizontal = skillIdx % 2 === 1;
  const hDir = skillIdx % 4 === 1 ? -1 : 1; // R->L then L->R alternating

  const activePixels = [];
  const ghostPixels = [];
  let idCounter = skillIdx * 997 + 1;

  lines.forEach((word, lineIdx) => {
    const xLineStart = (maxCols - lineWidths[lineIdx]) * 0.5;
    const yLineStart = lineIdx * (CHAR_ROWS + LINE_GAP);
    for (let ci = 0; ci < word.length; ci++) {
      const ch = word[ci];
      const glyph =
        PIXEL_GLYPHS[ch] ||
        EXTRA_SKILL_GLYPHS[ch] ||
        EXTRA_SKILL_GLYPHS[' '];
      const xOffset = xLineStart + ci * (CHAR_COLS + CHAR_GAP);
      for (let r = 0; r < 7; r++) {
        for (let c = 0; c < 5; c++) {
          const isOn = glyph[r][c] === 1;
          for (let sr = 0; sr < SUB; sr++) {
            for (let sc = 0; sc < SUB; sc++) {
              const gx = xOffset + c * SUB + sc;
              const gy = yLineStart + r * SUB + sr;
              if (!isOn) {
                if (ch !== ' ' && sr % Math.max(2, SUB - 1) === 0 && sc % Math.max(2, SUB - 1) === 0) {
                  ghostPixels.push({ gx, gy });
                }
                continue;
              }
              const h1 = (((idCounter + 1) * 2654435761) >>> 0) / 4294967295;
              const h2 = (((idCounter + 17) * 1597334677) >>> 0) / 4294967295;
              const nx = gx / Math.max(1, maxCols) - 0.5;
              const ny = gy / Math.max(1, totalRows) - 0.5;
              const centerDist = Math.sqrt(nx * nx + ny * ny);
              const radialAngle = Math.atan2(ny, nx) + (h1 - 0.5) * 1.35;

              let enterNX;
              let enterNY;
              let exitNX;
              let exitNY;
              let enterDelay;
              let breakStart;

              if (isHorizontal) {
                // Sweep in along X like horizontal scroll, continue out along same X direction
                enterNX = -hDir * (0.44 + h2 * 0.46);
                enterNY = (h1 - 0.5) * 0.24 + ny * 0.14;
                exitNX = hDir * (0.42 + h2 * 0.48) + Math.cos(radialAngle) * 0.12;
                exitNY = (h1 - 0.5) * 0.22 - 0.04 + ny * 0.16;
                const leadOrder = hDir < 0 ? 0.5 - nx : 0.5 + nx;
                enterDelay = Math.max(0, Math.min(0.16, leadOrder * 0.10 + h1 * 0.06));
                breakStart = Math.max(0, Math.min(0.16, (1 - leadOrder) * 0.10 + h2 * 0.06));
              } else {
                // Vertical parallax rush in from bottom (subset from top), blast upward & scatter
                const fromTop = h2 > 0.78 ? -1 : 1;
                enterNX = (h1 - 0.5) * 0.30 + nx * 0.18;
                enterNY = fromTop * (0.36 + h2 * 0.42);
                exitNX = Math.cos(radialAngle) * (0.14 + h2 * 0.18);
                exitNY = -(0.34 + h1 * 0.44);
                enterDelay = Math.max(0, Math.min(0.16, (0.5 - ny) * 0.08 + h1 * 0.08));
                breakStart = Math.max(0, Math.min(0.16, (ny + 0.5) * 0.08 + centerDist * 0.05 + h2 * 0.04));
              }

              activePixels.push({
                gx,
                gy,
                enterNX,
                enterNY,
                exitNX,
                exitNY,
                enterDelay,
                breakStart,
                isGlow: h1 > 0.76,
                isEmber: isAccent || h2 > 0.42,
                flickerPhase: h2 * Math.PI * 2,
                flickerSpeed: 2.0 + h1 * 2.8,
              });
              idCounter++;
            }
          }
        }
      }
    }
  });

  return {
    activePixels,
    ghostPixels,
    maxCols,
    totalRows,
    charRows: CHAR_ROWS,
    lineCount: lines.length,
    isAccent,
    isHorizontal,
    hDir,
  };
}

function _buildNeuralTopology(isPortrait, seamX = null) {
  const _f = (n) => Math.round(n * 10) / 10;
  if (isPortrait) {
    // Portrait 430x900: vertical top -> bottom MLP
    const layers = [
      { label: 'IN', xs: [110, 215, 320], y: 230 },
      { label: 'H1', xs: [64, 140, 215, 290, 366], y: 374 },
      { label: 'H2', xs: [110, 215, 320], y: 518 },
      { label: 'OUT', xs: [215], y: 662 },
    ];
    const nodes = [];
    const layerCoords = [];
    layers.forEach((L, li) => {
      const group = [];
      L.xs.forEach((x, ni) => {
        const node = { id: `p-l${li}-n${ni}`, x, y: L.y, layer: li, isOut: li === 3, isIn: li === 0 };
        nodes.push(node);
        group.push(node);
      });
      layerCoords.push(group);
    });
    const synapses = [];
    for (let li = 0; li < layerCoords.length - 1; li++) {
      const a = layerCoords[li];
      const b = layerCoords[li + 1];
      a.forEach((n1, i1) => {
        b.forEach((n2, i2) => {
          const midY = (n1.y + n2.y) * 0.5;
          const d = `M ${n1.x} ${n1.y} C ${n1.x} ${midY}, ${n2.x} ${midY}, ${n2.x} ${n2.y}`;
          synapses.push({
            id: `ps-${li}-${i1}-${i2}`,
            layer: li,
            d,
            x1: n1.x,
            y1: n1.y,
            x2: n2.x,
            y2: n2.y,
            highlight: (i1 + i2 + li) % 3 === 0,
            phase: ((i1 * 7 + i2 * 13 + li * 5) % 10) / 10,
          });
        });
      });
    }
    const labelPlates = layers.map((L, li) => ({
      id: `pl-${li}`,
      text: `${L.label} · 0${L.xs.length}`,
      x: 215,
      y: li === 0 ? L.y - 54 : li === 3 ? L.y + 52 : L.y - 34,
      align: 'center',
    }));
    return {
      vw: 430,
      vh: 900,
      nodes,
      synapses,
      labelPlates,
      // Exact seam from HonorsCircuitOverlay portrait bottom (default x=54, x=376)
      ...(() => {
        const lX = _f(Math.max(10, Math.min(180, seamX ? seamX.leftX : 54)));
        const rX = _f(Math.max(250, Math.min(420, seamX ? seamX.rightX : 376)));
        const railLeft =
          lX >= 26
            ? `M ${lX} 0 L ${lX} 22 L 26 ${_f(22 + (lX - 26))} L 26 786 L 66 826 L 194 826 L 206 838 L 206 900`
            : `M ${lX} 0 L ${lX} 14 L 26 ${_f(14 + (26 - lX))} L 26 786 L 66 826 L 194 826 L 206 838 L 206 900`;
        const railRight =
          rX <= 404
            ? `M ${rX} 0 L ${rX} 22 L 404 ${_f(22 + (404 - rX))} L 404 786 L 364 826 L 236 826 L 224 838 L 224 900`
            : `M ${rX} 0 L ${rX} 14 L 404 ${_f(14 + (rX - 404))} L 404 786 L 364 826 L 236 826 L 224 838 L 224 900`;
        const spLX = lX >= 26 ? lX : 26;
        const spLY = lX >= 26 ? 22 : 56;
        const spRX = rX <= 404 ? rX : 404;
        const spRY = rX <= 404 ? 22 : 56;
        return {
          railLeft,
          railRight,
          inputSpurs: [
            `M ${spLX} ${spLY} L ${spLX} 102 L 110 158 L 110 230`,
            `M ${spLX} 102 L 185 102 L 215 132 L 215 230`,
            `M ${spRX} ${spRY} L ${spRX} 102 L 320 158 L 320 230`,
          ],
        };
      })(),
      outputSpurs: [
        'M 215 662 L 215 768 L 206 777 L 206 900',
        'M 215 662 L 215 768 L 224 777 L 224 900',
      ],
      centerExit: 'M 215 662 L 215 900',
    };
  }

  // Landscape 1440x900: horizontal left -> right MLP
  const layers = [
    { label: 'INPUT', x: 292, ys: [292, 396, 504, 608] },
    { label: 'HIDDEN 01', x: 572, ys: [212, 307, 402, 498, 593, 688] },
    { label: 'HIDDEN 02', x: 868, ys: [292, 396, 504, 608] },
    { label: 'OUTPUT', x: 1148, ys: [396, 504] },
  ];
  const nodes = [];
  const layerCoords = [];
  layers.forEach((L, li) => {
    const group = [];
    L.ys.forEach((y, ni) => {
      const node = { id: `l-l${li}-n${ni}`, x: L.x, y, layer: li, isOut: li === 3, isIn: li === 0 };
      nodes.push(node);
      group.push(node);
    });
    layerCoords.push(group);
  });
  const synapses = [];
  for (let li = 0; li < layerCoords.length - 1; li++) {
    const a = layerCoords[li];
    const b = layerCoords[li + 1];
    a.forEach((n1, i1) => {
      b.forEach((n2, i2) => {
        const midX = (n1.x + n2.x) * 0.5;
        const d = `M ${n1.x} ${n1.y} C ${midX} ${n1.y}, ${midX} ${n2.y}, ${n2.x} ${n2.y}`;
        synapses.push({
          id: `ls-${li}-${i1}-${i2}`,
          layer: li,
          d,
          x1: n1.x,
          y1: n1.y,
          x2: n2.x,
          y2: n2.y,
          highlight: (i1 + i2 + li) % 3 === 0,
          phase: ((i1 * 7 + i2 * 13 + li * 5) % 10) / 10,
        });
      });
    });
  }
  const labelPlates = layers.map((L, li) => ({
    id: `ll-${li}`,
    text: `${L.label} · 0${L.ys.length}`,
    x: L.x,
    y: 742,
    align: 'center',
  }));
  return {
    vw: 1440,
    vh: 900,
    nodes,
    synapses,
    labelPlates,
    // Exact seam from HonorsCircuitOverlay landscape bottom (default x=410, x=1030)
    ...(() => {
      const lX = _f(Math.max(20, Math.min(680, seamX ? seamX.leftX : 410)));
      const rX = _f(Math.max(760, Math.min(1420, seamX ? seamX.rightX : 1030)));
      const railLeft =
        lX >= 170
          ? `M ${lX} 0 L ${lX} 28 L ${_f(lX - 42)} 70 L 128 70 L 88 110 L 88 746 L 128 786 L 660 786 L 700 826 L 700 900`
          : lX >= 88
            ? `M ${lX} 0 L ${lX} 70 L 88 ${_f(70 + (lX - 88))} L 88 746 L 128 786 L 660 786 L 700 826 L 700 900`
            : `M ${lX} 0 L ${lX} 28 L 88 ${_f(28 + (88 - lX))} L 88 746 L 128 786 L 660 786 L 700 826 L 700 900`;
      const railRight =
        rX <= 1270
          ? `M ${rX} 0 L ${rX} 28 L ${_f(rX + 42)} 70 L 1312 70 L 1352 110 L 1352 746 L 1312 786 L 780 786 L 740 826 L 740 900`
          : rX <= 1352
            ? `M ${rX} 0 L ${rX} 70 L 1352 ${_f(70 + (1352 - rX))} L 1352 746 L 1312 786 L 780 786 L 740 826 L 740 900`
            : `M ${rX} 0 L ${rX} 28 L 1352 ${_f(28 + (rX - 1352))} L 1352 746 L 1312 786 L 780 786 L 740 826 L 740 900`;
      return { railLeft, railRight };
    })(),
    inputSpurs: [
      'M 88 252 L 128 292 L 292 292',
      'M 88 356 L 128 396 L 292 396',
      'M 88 464 L 128 504 L 292 504',
      'M 88 568 L 128 608 L 292 608',
    ],
    outputSpurs: [
      'M 1148 396 L 1312 396 L 1352 436',
      'M 1148 504 L 1312 504 L 1352 544',
      'M 1148 396 L 1218 396 L 1218 450 L 1188 756 L 758 756 L 720 794 L 720 900',
      'M 1148 504 L 1218 504 L 1218 450',
    ],
    centerExit: 'M 720 794 L 720 900',
  };
}

export function PinnedPipelineSequence({
  skills = [],
  accentColor = '#D94E28',
}) {
  const trackRef = useRef(null);
  const stageRef = useRef(null);
  const canvasRef = useRef(null);
  const parallaxRailRef = useRef(null);
  const networkWrapRef = useRef(null);
  const skillMetaRef = useRef(null);
  const railLeftRef = useRef(null);
  const railRightRef = useRef(null);
  const pulseLeftRef = useRef(null);
  const pulseRightRef = useRef(null);
  const centerExitRef = useRef(null);
  const spurRefs = useRef([]);
  const outSpurRefs = useRef([]);
  const synDrawRefs = useRef([]);
  const synPulseRefs = useRef([]);
  const nodeRefs = useRef([]);
  const labelPlateRefs = useRef([]);
  const finaleBadgeRef = useRef(null);

  const progressTargetRef = useRef(0);
  const colorsRef = useRef({
    bg: '#F4F3EF',
    ink: '#121212',
    accent: accentColor,
    border: 'rgba(18,18,18,0.22)',
  });
  const activeIdxRef = useRef(-1);
  const activeModeRef = useRef('skill');

  const [isPortrait, setIsPortrait] = useState(false);
  const [reducedMotion, setReducedMotion] = useState(false);
  const [hudState, setHudState] = useState({ idx: 0, mode: 'skill' });
  const [seamX, setSeamX] = useState(null);

  useLayoutEffect(() => {
    const stageEl = stageRef.current;
    if (!stageEl || typeof window === 'undefined') return undefined;

    let ro = null;
    let rafId = 0;

    const measure = () => {
      const honorsOverlay = document.querySelector('.honors-circuit-overlay');
      if (!honorsOverlay) {
        setSeamX((prev) => (prev === null ? prev : null));
        return;
      }
      const svgs = honorsOverlay.querySelectorAll('.honors-circuit-svg');
      let activeSvg = null;
      for (const s of svgs) {
        const sr = s.getBoundingClientRect();
        if (
          sr.width > 0 &&
          sr.height > 0 &&
          window.getComputedStyle(s).display !== 'none'
        ) {
          activeSvg = s;
          break;
        }
      }
      const stageRect = stageEl.getBoundingClientRect();
      if (!activeSvg || stageRect.width <= 0) return;

      const hRect = activeSvg.getBoundingClientRect();
      const vb = activeSvg.viewBox && activeSvg.viewBox.baseVal;
      const hVw = vb && vb.width > 0 ? vb.width : isPortrait ? 430 : 1440;
      const hVh = vb && vb.height > 0 ? vb.height : 900;
      const hIsPortrait = hVw < 800;
      const vxL = hIsPortrait ? 54 : 410;
      const vxR = hIsPortrait ? 376 : 1030;

      const hScale = Math.max(hRect.width / hVw, hRect.height / hVh);
      const hOffX = (hRect.width - hVw * hScale) * 0.5;
      const pxL = hRect.left + hOffX + vxL * hScale;
      const pxR = hRect.left + hOffX + vxR * hScale;

      const tVw = isPortrait ? 430 : 1440;
      const leftX = Math.round(((pxL - stageRect.left) / stageRect.width) * tVw * 10) / 10;
      const rightX = Math.round(((pxR - stageRect.left) / stageRect.width) * tVw * 10) / 10;
      if (!Number.isFinite(leftX) || !Number.isFinite(rightX)) return;

      setSeamX((prev) => {
        if (
          prev &&
          prev.isPortrait === isPortrait &&
          Math.abs(prev.leftX - leftX) < 0.25 &&
          Math.abs(prev.rightX - rightX) < 0.25
        ) {
          return prev;
        }
        return { isPortrait, leftX, rightX };
      });
    };

    const schedule = () => {
      if (rafId) cancelAnimationFrame(rafId);
      rafId = requestAnimationFrame(measure);
    };

    measure();
    const honorsEl = document.querySelector('.honors-circuit-overlay');
    if (typeof ResizeObserver !== 'undefined') {
      ro = new ResizeObserver(schedule);
      ro.observe(stageEl);
      if (honorsEl) {
        ro.observe(honorsEl);
        honorsEl.querySelectorAll('.honors-circuit-svg').forEach((s) => ro.observe(s));
      }
    }
    window.addEventListener('resize', schedule);
    window.addEventListener('orientationchange', schedule);
    return () => {
      if (rafId) cancelAnimationFrame(rafId);
      if (ro) ro.disconnect();
      window.removeEventListener('resize', schedule);
      window.removeEventListener('orientationchange', schedule);
    };
  }, [isPortrait]);

  const normalizedSkills = useMemo(() => {
    const src =
      Array.isArray(skills) && skills.length > 0
        ? skills
        : DEFAULT_SKILL_STACK_FALLBACK;
    return src
      .filter((s) => s && s.visible !== false && String(s.name || '').trim() !== '')
      .map((s, idx) => {
        const rawAccent = s.accent;
        const isAcc =
          rawAccent === true ||
          rawAccent === 1 ||
          String(rawAccent).toLowerCase() === 'true' ||
          String(rawAccent) === '1';
        return {
          id: String(s.id || `sk-${idx + 1}`),
          index: String(s.index || String(idx + 1).padStart(2, '0')),
          name: String(s.name || '').trim().toUpperCase(),
          category: String(s.category || 'ML / DATA SCIENCE').trim().toUpperCase(),
          detail: String(s.detail || '').trim(),
          accent: isAcc,
        };
      });
  }, [skills]);

  const effectiveSkills =
    normalizedSkills.length > 0 ? normalizedSkills : DEFAULT_SKILL_STACK_FALLBACK;

  // Dynamic scroll budget proportional to skill count (still includes generous neural finale)
  const skillCount = effectiveSkills.length;
  const skillEnd = skillCount / (skillCount + 1.85);
  const trackVh = Math.max(
    300,
    Math.round(
      (isPortrait ? skillCount * 58 + 150 : skillCount * 74 + 205),
    ),
  );

  // Sync theme variables live with Theme Slider (0..100)
  useEffect(() => {
    if (typeof window === 'undefined') return undefined;
    const syncColors = () => {
      const styles = getComputedStyle(document.documentElement);
      colorsRef.current = {
        bg: styles.getPropertyValue('--theme-bg').trim() || '#F4F3EF',
        ink: styles.getPropertyValue('--theme-ink').trim() || '#121212',
        accent: styles.getPropertyValue('--theme-accent').trim() || accentColor,
        border:
          styles.getPropertyValue('--theme-border').trim() ||
          'rgba(18,18,18,0.22)',
      };
    };
    syncColors();
    window.addEventListener('mhd-theme-change', syncColors);
    return () => window.removeEventListener('mhd-theme-change', syncColors);
  }, [accentColor]);

  // Track viewport orientation + reduced motion
  useEffect(() => {
    if (typeof window === 'undefined') return undefined;
    const mq = window.matchMedia?.('(prefers-reduced-motion: reduce)');
    const syncMeta = () => {
      setIsPortrait(window.innerWidth < window.innerHeight);
      setReducedMotion(Boolean(mq?.matches));
    };
    syncMeta();
    window.addEventListener('resize', syncMeta, { passive: true });
    window.addEventListener('orientationchange', syncMeta, { passive: true });
    mq?.addEventListener?.('change', syncMeta);
    return () => {
      window.removeEventListener('resize', syncMeta);
      window.removeEventListener('orientationchange', syncMeta);
      mq?.removeEventListener?.('change', syncMeta);
    };
  }, []);

  // Precompute pixel matrices per skill
  const matrices = useMemo(
    () =>
      effectiveSkills.map((sk, idx) =>
        _buildSkillMatrix(sk.name, idx, sk.accent, isPortrait),
      ),
    [effectiveSkills, isPortrait],
  );

  const activeSeamX = seamX && seamX.isPortrait === isPortrait ? seamX : null;
  const topology = useMemo(() => _buildNeuralTopology(isPortrait, activeSeamX), [isPortrait, activeSeamX]);

  // Reset dynamic ref arrays when topology changes
  useEffect(() => {
    spurRefs.current = spurRefs.current.slice(0, topology.inputSpurs.length);
    outSpurRefs.current = outSpurRefs.current.slice(0, topology.outputSpurs.length);
    synDrawRefs.current = synDrawRefs.current.slice(0, topology.synapses.length);
    synPulseRefs.current = synPulseRefs.current.slice(0, topology.synapses.length);
    nodeRefs.current = nodeRefs.current.slice(0, topology.nodes.length);
    labelPlateRefs.current = labelPlateRefs.current.slice(0, topology.labelPlates.length);
  }, [topology]);

  // ScrollTrigger driver (sticky CSS viewport avoids React pin-spacer conflicts)
  useEffect(() => {
    if (reducedMotion || typeof window === 'undefined') return undefined;
    const track = trackRef.current;
    if (!track) return undefined;

    let st = null;
    const fallbackUpdate = () => {
      const rect = track.getBoundingClientRect();
      const total = Math.max(1, rect.height - window.innerHeight);
      const p = Math.max(0, Math.min(1, -rect.top / total));
      progressTargetRef.current = p;
    };

    if (typeof ScrollTrigger !== 'undefined') {
      st = ScrollTrigger.create({
        trigger: track,
        start: 'top top',
        end: 'bottom bottom',
        scrub: true,
        invalidateOnRefresh: true,
        onUpdate: (self) => {
          progressTargetRef.current = self.progress;
        },
        onRefresh: (self) => {
          progressTargetRef.current = self.progress;
        },
      });
      progressTargetRef.current = st.progress || 0;
    } else {
      fallbackUpdate();
      window.addEventListener('scroll', fallbackUpdate, { passive: true });
    }

    scheduleScrollTriggerRefresh(220);

    return () => {
      if (st) st.kill();
      else window.removeEventListener('scroll', fallbackUpdate);
    };
  }, [reducedMotion, trackVh, skillCount, isPortrait]);

  // 60fps Canvas + Direct SVG/DOM Neural Convergence Loop
  useEffect(() => {
    if (reducedMotion || typeof window === 'undefined') return undefined;
    const canvas = canvasRef.current;
    const stage = stageRef.current;
    const track = trackRef.current;
    if (!canvas || !stage || !track) return undefined;

    const ctx = canvas.getContext('2d');
    let stageW = 1280;
    let stageH = 720;
    let smoothP = progressTargetRef.current;
    let rafId = 0;
    let clearedWhenOut = false;

    const resize = () => {
      const rect = stage.getBoundingClientRect();
      stageW = Math.max(280, Math.round(rect.width));
      stageH = Math.max(280, Math.round(rect.height));
      const dpr = Math.min(
        stageW * stageH > 1000000 ? 1.5 : 2,
        window.devicePixelRatio || 1,
      );
      canvas.width = Math.floor(stageW * dpr);
      canvas.height = Math.floor(stageH * dpr);
      canvas.style.width = `${stageW}px`;
      canvas.style.height = `${stageH}px`;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      clearedWhenOut = false;
    };

    resize();
    const ro = new ResizeObserver(resize);
    ro.observe(stage);
    window.addEventListener('resize', resize, { passive: true });
    window.addEventListener('orientationchange', resize, { passive: true });

    const clamp01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);

    const drawConvergePackets = (nf, nowSec, colors) => {
      if (nf <= 0 || nf >= 0.42) return;
      const inNodes = topology.nodes.filter((n) => n.isIn);
      const t = clamp01(nf / 0.36);
      const e = 1 - Math.pow(1 - t, 3);
      const fade = nf < 0.28 ? 1 : clamp01(1 - (nf - 0.28) / 0.14);
      ctx.globalAlpha = fade * 0.92;
      inNodes.forEach((node, ni) => {
        const tx = (node.x / topology.vw) * stageW;
        const ty = (node.y / topology.vh) * stageH;
        for (let k = 0; k < 14; k++) {
          const h1 = (((ni * 97 + k * 31 + 3) * 2654435761) >>> 0) / 4294967295;
          const h2 = (((ni * 43 + k * 17 + 9) * 1597334677) >>> 0) / 4294967295;
          const sx = isPortrait
            ? stageW * (0.1 + h1 * 0.8)
            : h1 < 0.5
              ? stageW * (0.04 + h2 * 0.16)
              : stageW * (0.28 + h2 * 0.52);
          const sy = isPortrait
            ? stageH * (0.08 + h2 * 0.18)
            : stageH * (0.18 + h2 * 0.64);
          const px = sx + (tx - sx) * e + Math.sin(nowSec * 3 + k) * (1 - e) * 8;
          const py = sy + (ty - sy) * e + Math.cos(nowSec * 3 + k) * (1 - e) * 8;
          const sz = Math.max(2, (1 - e * 0.35) * 4.2);
          ctx.fillStyle = k % 3 === 0 ? colors.accent : colors.ink;
          ctx.fillRect(px - sz * 0.5, py - sz * 0.5, sz, sz);
        }
      });
      ctx.globalAlpha = 1;
    };

    const drawSkill = (mat, u, nowSec, colors) => {
      const isShortLand = stageH < 540 && stageW > stageH;
      const availW = stageW * (isPortrait ? 0.78 : 0.72);
      // Target ~55-65% of hero letter scale while remaining well balanced on every screen
      const targetLetterH = isShortLand
        ? Math.min(82, stageH * 0.25)
        : isPortrait
          ? Math.min(96, stageH * 0.16)
          : Math.min(168, stageH * 0.26);

      const maxByWidth = availW / Math.max(1, mat.maxCols);
      const maxByLetter = targetLetterH / Math.max(1, mat.charRows);
      const maxByStack = (stageH * (isShortLand ? 0.44 : 0.48)) / Math.max(1, mat.totalRows);
      const pitch = Math.max(0.85, Math.min(maxByWidth, maxByLetter, maxByStack));
      const pxSize = Math.max(1.0, pitch * 0.76);

      const wordW = mat.maxCols * pitch;
      const wordH = mat.totalRows * pitch;
      const originX = (stageW - wordW) * 0.5;
      const originY = (stageH - wordH) * (isShortLand ? 0.47 : 0.46);

      // Subtle ghost matrix during enter/hold
      const ghostFade =
        u < 0.16
          ? u / 0.16
          : u > 0.72
            ? clamp01(1 - (u - 0.72) / 0.24)
            : 1;
      if (ghostFade > 0.02) {
        ctx.fillStyle = colors.ink;
        ctx.globalAlpha = 0.055 * ghostFade;
        for (let i = 0; i < mat.ghostPixels.length; i++) {
          const g = mat.ghostPixels[i];
          ctx.fillRect(
            originX + g.gx * pitch,
            originY + g.gy * pitch,
            pxSize,
            pxSize,
          );
        }
      }

      const active = mat.activePixels;
      const spreadW = stageW * 0.92;
      const spreadH = stageH * 0.92;

      for (let i = 0; i < active.length; i++) {
        const p = active[i];
        let dx = 0;
        let dy = 0;
        let alpha = 1;
        let sizeMul = 1;

        if (u < 0.34) {
          // Enter & Regroup phase
          const t = clamp01((u - p.enterDelay) / 0.24);
          const e = 1 - Math.pow(1 - t, 3);
          dx = p.enterNX * spreadW * (1 - e);
          dy = p.enterNY * spreadH * (1 - e);
          alpha = Math.min(1, t * 1.45);
          sizeMul = 0.8 + e * 0.2;
        } else if (u > 0.62) {
          // Ambyar / Shatter phase
          const t = clamp01((u - (0.62 + p.breakStart)) / 0.28);
          const e = Math.pow(t, 1.85);
          dx = p.exitNX * spreadW * e;
          dy = p.exitNY * spreadH * e;
          alpha = Math.max(0, 1 - Math.pow(e, 1.2));
          sizeMul = 1 - e * 0.38;
        } else {
          // Locked signal hold with subtle shimmer
          if (p.isGlow) {
            alpha = 0.82 + 0.18 * Math.sin(nowSec * p.flickerSpeed + p.flickerPhase);
          }
        }

        if (alpha <= 0.02) continue;

        const px = originX + p.gx * pitch + dx;
        const py = originY + p.gy * pitch + dy;
        const drawSz = Math.max(0.8, pxSize * sizeMul);

        // Ember halo on highlight particles (consistent with hero)
        if (p.isGlow && p.isEmber && alpha > 0.25) {
          ctx.fillStyle = colors.accent;
          ctx.globalAlpha = alpha * (mat.isAccent ? 0.34 : 0.18);
          ctx.fillRect(px - drawSz * 0.65, py - drawSz * 0.65, drawSz * 2.3, drawSz * 2.3);
        }

        const useAccent =
          mat.isAccent ||
          (p.isEmber && (u > 0.68 || u < 0.18) && p.isGlow);
        ctx.fillStyle = useAccent ? colors.accent : colors.ink;
        ctx.globalAlpha = alpha;
        ctx.fillRect(px, py, drawSz, drawSz);
      }
      ctx.globalAlpha = 1;
    };

    const tick = (nowMs) => {
      rafId = window.requestAnimationFrame(tick);
      const rect = track.getBoundingClientRect();
      const inView = rect.bottom > -120 && rect.top < window.innerHeight + 120;
      if (!inView) {
        if (!clearedWhenOut) {
          ctx.clearRect(0, 0, stageW, stageH);
          clearedWhenOut = true;
        }
        return;
      }
      clearedWhenOut = false;

      const target = progressTargetRef.current;
      smoothP += (target - smoothP) * 0.14;
      if (Math.abs(target - smoothP) < 0.00025) smoothP = target;

      const nowSec = nowMs * 0.001;
      const colors = colorsRef.current;
      const N = effectiveSkills.length;
      const slot = skillEnd / N;

      // Clear canvas
      ctx.clearRect(0, 0, stageW, stageH);

      // Update continuous PCB perimeter pulse dashes
      if (pulseLeftRef.current) {
        const dashOff = -smoothP * 1400 - nowSec * 14;
        pulseLeftRef.current.setAttribute('stroke-dashoffset', String(dashOff));
      }
      if (pulseRightRef.current) {
        const dashOff = -smoothP * 1400 - nowSec * 14;
        pulseRightRef.current.setAttribute('stroke-dashoffset', String(dashOff));
      }

      const isFinale = smoothP >= skillEnd - 0.015;
      if (!isFinale) {
        const rawIdx = Math.floor(smoothP / slot);
        const idx = Math.max(0, Math.min(N - 1, rawIdx));
        const u = clamp01((smoothP - idx * slot) / slot);
        const mat = matrices[idx];

        drawSkill(mat, u, nowSec, colors);

        // Background parallax guide shift (reinforces vertical vs horizontal scroll illusion)
        if (parallaxRailRef.current) {
          if (mat.isHorizontal) {
            const tx = mat.hDir * (u - 0.5) * -120;
            parallaxRailRef.current.style.transform = `translate3d(${tx.toFixed(1)}px, 0px, 0)`;
          } else {
            const ty = (u - 0.5) * -90;
            parallaxRailRef.current.style.transform = `translate3d(0px, ${ty.toFixed(1)}px, 0)`;
          }
        }

        // Skill metadata plate fades cleanly during hold
        if (skillMetaRef.current) {
          const metaAlpha =
            u < 0.22
              ? 0
              : u < 0.34
                ? (u - 0.22) / 0.12
                : u > 0.62
                  ? clamp01(1 - (u - 0.62) / 0.14)
                  : 1;
          const shiftX = mat.isHorizontal ? mat.hDir * (1 - metaAlpha) * 24 : 0;
          const shiftY = mat.isHorizontal ? 0 : (1 - metaAlpha) * 14;
          skillMetaRef.current.style.opacity = metaAlpha.toFixed(3);
          skillMetaRef.current.style.transform = `translate3d(${shiftX.toFixed(1)}px, ${shiftY.toFixed(1)}px, 0)`;
        }

        if (networkWrapRef.current) {
          networkWrapRef.current.style.opacity = '0';
        }
        if (finaleBadgeRef.current) {
          finaleBadgeRef.current.style.opacity = '0';
        }

        if (activeIdxRef.current !== idx || activeModeRef.current !== 'skill') {
          activeIdxRef.current = idx;
          activeModeRef.current = 'skill';
          setHudState({ idx, mode: 'skill' });
        }
      } else {
        // Neural Network Convergence Finale
        const nf = clamp01((smoothP - skillEnd) / Math.max(0.01, 1 - skillEnd));

        // Keep tail embers of last skill fading into input nodes
        drawConvergePackets(nf, nowSec, colors);

        if (skillMetaRef.current) {
          skillMetaRef.current.style.opacity = '0';
        }
        if (parallaxRailRef.current) {
          parallaxRailRef.current.style.transform = 'translate3d(0px, 0px, 0)';
        }
        if (networkWrapRef.current) {
          const netAlpha = clamp01(nf / 0.18);
          networkWrapRef.current.style.opacity = netAlpha.toFixed(3);
        }

        // Input spurs draw
        spurRefs.current.forEach((el, i) => {
          if (!el) return;
          const p = clamp01((nf - (0.04 + i * 0.03)) / 0.22);
          el.setAttribute('stroke-dashoffset', String((1 - p) * 1000));
        });

        // Synapses progressive draw + traveling forward-pass pulse
        const layerStart = [0.14, 0.30, 0.46];
        topology.synapses.forEach((syn, si) => {
          const ls = layerStart[syn.layer] || 0.14;
          const drawP = clamp01((nf - ls) / 0.26);
          const dEl = synDrawRefs.current[si];
          if (dEl) {
            dEl.setAttribute('stroke-dashoffset', String((1 - drawP) * 1000));
            const baseAlpha = syn.highlight ? 0.56 : 0.24;
            dEl.style.opacity = String((drawP * baseAlpha).toFixed(3));
          }
          const pEl = synPulseRefs.current[si];
          if (pEl) {
            if (drawP > 0.65 && (syn.highlight || nf > 0.72)) {
              const wave = ((nowSec * 0.65 + nf * 1.8 - syn.layer * 0.22 + syn.phase) % 1) * 1000;
              pEl.setAttribute('stroke-dashoffset', String(1000 - wave));
              pEl.style.opacity = String(
                (clamp01((drawP - 0.65) / 0.35) * (syn.highlight ? 0.92 : 0.48)).toFixed(3),
              );
            } else {
              pEl.style.opacity = '0';
            }
          }
        });

        // Nodes illuminate sequentially layer by layer
        const nodeStart = [0.10, 0.28, 0.46, 0.64];
        topology.nodes.forEach((node, ni) => {
          const el = nodeRefs.current[ni];
          if (!el) return;
          const ns = nodeStart[node.layer] || 0.1;
          const rawOn = clamp01((nf - ns) / 0.18);
          const breathe = rawOn > 0.85 ? 0.88 + 0.12 * Math.sin(nowSec * 3.2 + ni * 0.7) : rawOn;
          el.style.setProperty('--node-on', breathe.toFixed(3));
        });

        // Output spurs & bottom exit bus directly above "Signal. over. noise."
        outSpurRefs.current.forEach((el, i) => {
          if (!el) return;
          const p = clamp01((nf - (0.64 + i * 0.04)) / 0.24);
          el.setAttribute('stroke-dashoffset', String((1 - p) * 1000));
        });
        if (centerExitRef.current) {
          const ep = clamp01((nf - 0.72) / 0.22);
          centerExitRef.current.setAttribute('stroke-dashoffset', String((1 - ep) * 1000));
        }

        // Layer chamfer tags
        labelPlateRefs.current.forEach((el, li) => {
          if (!el) return;
          const lp = clamp01((nf - (0.20 + li * 0.12)) / 0.18);
          el.style.opacity = lp.toFixed(3);
          el.style.transform = `translate(-50%, ${((1 - lp) * 10).toFixed(1)}px)`;
        });

        if (finaleBadgeRef.current) {
          const bp = clamp01((nf - 0.74) / 0.20);
          finaleBadgeRef.current.style.opacity = bp.toFixed(3);
          finaleBadgeRef.current.style.transform = `translate(-50%, ${((1 - bp) * 10).toFixed(1)}px)`;
        }

        if (activeModeRef.current !== 'finale') {
          activeModeRef.current = 'finale';
          setHudState({ idx: N - 1, mode: 'finale' });
        }
      }
    };

    rafId = window.requestAnimationFrame(tick);

    return () => {
      window.cancelAnimationFrame(rafId);
      ro.disconnect();
      window.removeEventListener('resize', resize);
      window.removeEventListener('orientationchange', resize);
    };
  }, [effectiveSkills, matrices, topology, skillEnd, isPortrait, reducedMotion]);

  // Accessible / Reduced Motion fallback (Chamfered Grid + Lit Static Network)
  if (reducedMotion) {
    return (
      <section
        id="neural-stack"
        data-skill-neural-host="true"
        style={{
          position: 'relative',
          width: '100%',
          backgroundColor: 'var(--theme-bg, #F4F3EF)',
          color: 'var(--theme-ink, #121212)',
          padding: 'clamp(48px, 7vh, 88px) clamp(20px, 5vw, 64px)',
        }}
      >
        <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
          <div className="skill-chamfer-frame" style={{ '--sk-cut': '8px', marginBottom: '24px' }}>
            <div
              className="skill-chamfer-inner"
              style={{
                padding: '7px 16px',
                fontFamily: "'IBM Plex Mono', monospace",
                fontSize: '0.72rem',
                letterSpacing: '0.16em',
                fontWeight: 700,
              }}
            >
              04 | NEURAL STACK · {String(effectiveSkills.length).padStart(2, '0')} MODULES
            </div>
          </div>
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fill, minmax(190px, 1fr))',
              gap: '14px',
            }}
          >
            {effectiveSkills.map((sk) => (
              <div
                key={sk.id}
                className="skill-chamfer-frame"
                style={{
                  '--sk-cut': '10px',
                  '--sk-border': sk.accent
                    ? accentColor
                    : 'var(--theme-border, rgba(18,18,18,0.24))',
                  display: 'block',
                }}
              >
                <div className="skill-chamfer-inner" style={{ padding: '16px' }}>
                  <div
                    style={{
                      fontFamily: "'IBM Plex Mono', monospace",
                      fontSize: '0.68rem',
                      opacity: 0.65,
                      marginBottom: '6px',
                    }}
                  >
                    {sk.index} · {sk.category}
                  </div>
                  <div
                    style={{
                      fontFamily: "'IBM Plex Mono', monospace",
                      fontSize: '1.1rem',
                      fontWeight: 700,
                      color: sk.accent ? accentColor : 'var(--theme-ink, #121212)',
                    }}
                  >
                    {sk.name}
                  </div>
                  {sk.detail && (
                    <div style={{ fontSize: '0.78rem', opacity: 0.72, marginTop: '6px' }}>
                      {sk.detail}
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>
    );
  }

  const currentSkill = effectiveSkills[Math.min(hudState.idx, effectiveSkills.length - 1)];
  const isFinaleHud = hudState.mode === 'finale';
  const currentIsHoriz = hudState.idx % 2 === 1;
  const nodeSizePx = isPortrait
    ? 'clamp(16px, 5vw, 24px)'
    : 'clamp(18px, 2.2vw, 30px)';

  return (
    <section
      ref={trackRef}
      id="neural-stack"
      data-skill-neural-host="true"
      aria-label="Data Science and Machine Learning Skills Neural Convergence"
      style={{
        position: 'relative',
        width: '100%',
        height: `${trackVh}vh`,
        backgroundColor: 'var(--theme-bg, #F4F3EF)',
        color: 'var(--theme-ink, #121212)',
      }}
    >
      <div
        ref={stageRef}
        style={{
          position: 'sticky',
          top: 0,
          width: '100%',
          height: '100dvh',
          minHeight: '320px',
          overflow: 'clip',
          backgroundColor: 'var(--theme-bg, #F4F3EF)',
        }}
      >
        {/* Subtle parallax axis ticks (vertical vs horizontal scroll feel) */}
        <div
          ref={parallaxRailRef}
          aria-hidden="true"
          style={{
            position: 'absolute',
            inset: '-16%',
            pointerEvents: 'none',
            backgroundImage:
              'linear-gradient(to right, color-mix(in srgb, var(--theme-ink, #121212) 4%, transparent) 1px, transparent 1px), linear-gradient(to bottom, color-mix(in srgb, var(--theme-ink, #121212) 4%, transparent) 1px, transparent 1px)',
            backgroundSize: isPortrait ? '42px 42px' : '64px 64px',
            willChange: 'transform',
            maskImage:
              'radial-gradient(ellipse 68% 68% at 50% 50%, black 22%, transparent 96%)',
            WebkitMaskImage:
              'radial-gradient(ellipse 68% 68% at 50% 50%, black 22%, transparent 96%)',
          }}
        />

        {/* Layer 1: Exact-continuity PCB Outer Rails (preserveAspectRatio="none") */}
        <svg
          aria-hidden="true"
          viewBox={`0 0 ${topology.vw} ${topology.vh}`}
          preserveAspectRatio="none"
          style={{
            position: 'absolute',
            inset: 0,
            width: '100%',
            height: '100%',
            pointerEvents: 'none',
            zIndex: 2,
          }}
        >
          {/* Base dim perimeter rails continuing seamlessly from HonorsCircuitOverlay */}
          <path
            ref={railLeftRef}
            d={topology.railLeft}
            fill="none"
            stroke="var(--theme-border, rgba(18,18,18,0.28))"
            strokeWidth="1.45"
            vectorEffect="non-scaling-stroke"
          />
          <path
            ref={railRightRef}
            d={topology.railRight}
            fill="none"
            stroke="var(--theme-border, rgba(18,18,18,0.28))"
            strokeWidth="1.45"
            vectorEffect="non-scaling-stroke"
          />
          {/* Continuously lit traveling pulses matching HonorsCircuitOverlay dash rhythm */}
          <path
            ref={pulseLeftRef}
            d={topology.railLeft}
            fill="none"
            stroke="var(--theme-accent, #D94E28)"
            strokeWidth="2.15"
            pathLength="1000"
            strokeDasharray="105 895"
            strokeDashoffset="0"
            vectorEffect="non-scaling-stroke"
            style={{ opacity: 0.86 }}
          />
          <path
            ref={pulseRightRef}
            d={topology.railRight}
            fill="none"
            stroke="var(--theme-accent, #D94E28)"
            strokeWidth="2.15"
            pathLength="1000"
            strokeDasharray="105 895"
            strokeDashoffset="0"
            vectorEffect="non-scaling-stroke"
            style={{ opacity: 0.86 }}
          />

          {/* Neural Network input spurs, synapses & output bus */}
          {topology.inputSpurs.map((d, i) => (
            <path
              key={`in-spur-${i}`}
              ref={(el) => {
                spurRefs.current[i] = el;
              }}
              d={d}
              fill="none"
              stroke="var(--theme-accent, #D94E28)"
              strokeWidth="1.25"
              pathLength="1000"
              strokeDasharray="1000"
              strokeDashoffset="1000"
              vectorEffect="non-scaling-stroke"
              style={{ opacity: 0.72 }}
            />
          ))}

          {topology.synapses.map((syn, si) => (
            <g key={syn.id}>
              <path
                ref={(el) => {
                  synDrawRefs.current[si] = el;
                }}
                d={syn.d}
                fill="none"
                stroke={
                  syn.highlight
                    ? 'var(--theme-accent, #D94E28)'
                    : 'var(--theme-ink, #121212)'
                }
                strokeWidth={syn.highlight ? '1.15' : '0.85'}
                pathLength="1000"
                strokeDasharray="1000"
                strokeDashoffset="1000"
                vectorEffect="non-scaling-stroke"
                style={{ opacity: 0 }}
              />
              <path
                ref={(el) => {
                  synPulseRefs.current[si] = el;
                }}
                d={syn.d}
                fill="none"
                stroke="var(--theme-accent, #D94E28)"
                strokeWidth="1.65"
                pathLength="1000"
                strokeDasharray="115 885"
                strokeDashoffset="1000"
                vectorEffect="non-scaling-stroke"
                style={{ opacity: 0 }}
              />
            </g>
          ))}

          {topology.outputSpurs.map((d, i) => (
            <path
              key={`out-spur-${i}`}
              ref={(el) => {
                outSpurRefs.current[i] = el;
              }}
              d={d}
              fill="none"
              stroke="var(--theme-accent, #D94E28)"
              strokeWidth="1.35"
              pathLength="1000"
              strokeDasharray="1000"
              strokeDashoffset="1000"
              vectorEffect="non-scaling-stroke"
              style={{ opacity: 0.85 }}
            />
          ))}

          {/* Final center spine pointing directly into "Signal. over. noise." */}
          <path
            ref={centerExitRef}
            d={topology.centerExit}
            fill="none"
            stroke="var(--theme-accent, #D94E28)"
            strokeWidth="2"
            pathLength="1000"
            strokeDasharray="1000"
            strokeDashoffset="1000"
            vectorEffect="non-scaling-stroke"
          />
        </svg>

        {/* Layer 2: Pixel Scrollytelling Particle Canvas */}
        <canvas
          ref={canvasRef}
          aria-hidden="true"
          style={{
            position: 'absolute',
            inset: 0,
            width: '100%',
            height: '100%',
            pointerEvents: 'none',
            zIndex: 3,
          }}
        />

        {/* Layer 3: Un-distorted Chamfered HTML Neuron Nodes & Layer Plates */}
        <div
          ref={networkWrapRef}
          aria-hidden="true"
          style={{
            position: 'absolute',
            inset: 0,
            pointerEvents: 'none',
            opacity: 0,
            zIndex: 4,
          }}
        >
          {topology.nodes.map((node, ni) => {
            const isEmphasis = node.isOut || node.isIn;
            return (
              <div
                key={node.id}
                ref={(el) => {
                  nodeRefs.current[ni] = el;
                }}
                className="neural-node-shell"
                style={{
                  left: `${(node.x / topology.vw) * 100}%`,
                  top: `${(node.y / topology.vh) * 100}%`,
                  width: isEmphasis ? `calc(${nodeSizePx} * 1.24)` : nodeSizePx,
                  height: isEmphasis ? `calc(${nodeSizePx} * 1.24)` : nodeSizePx,
                  '--node-color':
                    node.isOut || node.layer === 2
                      ? 'var(--theme-accent, #D94E28)'
                      : 'var(--theme-ink, #121212)',
                }}
              >
                <div className="neural-node-cavity">
                  <div className="neural-node-core" />
                </div>
              </div>
            );
          })}

          {topology.labelPlates.map((lp, li) => (
            <div
              key={lp.id}
              ref={(el) => {
                labelPlateRefs.current[li] = el;
              }}
              className="skill-chamfer-frame skill-hud-compact-hide"
              style={{
                position: 'absolute',
                left: `${(lp.x / topology.vw) * 100}%`,
                top: `${(lp.y / topology.vh) * 100}%`,
                transform: 'translate(-50%, 0)',
                '--sk-cut': '6px',
                '--sk-border': 'var(--theme-border, rgba(18,18,18,0.28))',
                opacity: 0,
              }}
            >
              <div
                className="skill-chamfer-inner"
                style={{
                  padding: '4px 10px',
                  fontFamily: "'IBM Plex Mono', monospace",
                  fontSize: 'clamp(0.55rem, 0.85vw, 0.68rem)',
                  letterSpacing: '0.14em',
                  whiteSpace: 'nowrap',
                  fontWeight: 600,
                }}
              >
                {lp.text}
              </div>
            </div>
          ))}

          {/* Converged Neural Network Banner */}
          <div
            ref={finaleBadgeRef}
            className="skill-chamfer-frame"
            style={{
              position: 'absolute',
              left: '50%',
              top: isPortrait ? '10%' : '12.5%',
              transform: 'translate(-50%, 0)',
              '--sk-cut': '9px',
              '--sk-border': 'var(--theme-accent, #D94E28)',
              opacity: 0,
            }}
          >
            <div
              className="skill-chamfer-inner"
              style={{
                padding: '7px 18px',
                fontFamily: "'IBM Plex Mono', monospace",
                fontSize: 'clamp(0.6rem, 1vw, 0.74rem)',
                letterSpacing: '0.16em',
                fontWeight: 700,
                whiteSpace: 'nowrap',
                color: 'var(--theme-accent, #D94E28)',
              }}
            >
              NEURAL CONVERGENCE · {String(effectiveSkills.length).padStart(2, '0')} NODES → SIGNAL
            </div>
          </div>
        </div>

        {/* Layer 4: Chamfered Top HUD */}
        <div
          className="skill-hud-bar"
          style={{
            position: 'absolute',
            top: isPortrait ? 'clamp(14px, 3vh, 26px)' : 'clamp(18px, 3.2vh, 32px)',
            left: isPortrait ? 'clamp(34px, 9vw, 68px)' : 'clamp(88px, 8.2vw, 150px)',
            right: isPortrait ? 'clamp(34px, 9vw, 68px)' : 'clamp(88px, 8.2vw, 150px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: '10px',
            pointerEvents: 'none',
            zIndex: 6,
          }}
        >
          <div className="skill-chamfer-frame" style={{ '--sk-cut': '7px' }}>
            <div
              className="skill-chamfer-inner"
              style={{
                padding: '6px 12px',
                fontFamily: "'IBM Plex Mono', monospace",
                fontSize: 'clamp(0.58rem, 0.9vw, 0.7rem)',
                letterSpacing: '0.15em',
                fontWeight: 700,
                whiteSpace: 'nowrap',
              }}
            >
              {isFinaleHud ? '04 | NEURAL NETWORK' : '04 | ML & DA STACK'}
            </div>
          </div>

          <div
            className="skill-chamfer-frame skill-hud-axis-hide-xs skill-hud-compact-hide"
            style={{
              '--sk-cut': '7px',
              '--sk-border': isFinaleHud
                ? 'var(--theme-accent, #D94E28)'
                : 'var(--theme-border, rgba(18,18,18,0.24))',
            }}
          >
            <div
              className="skill-chamfer-inner"
              style={{
                padding: '6px 12px',
                fontFamily: "'IBM Plex Mono', monospace",
                fontSize: '0.66rem',
                letterSpacing: '0.14em',
                whiteSpace: 'nowrap',
                color: isFinaleHud
                  ? 'var(--theme-accent, #D94E28)'
                  : 'var(--theme-ink, #121212)',
              }}
            >
              {isFinaleHud
                ? '◈ FORWARD PASS'
                : currentIsHoriz
                  ? '↔ HORIZONTAL PASS'
                  : '↕ VERTICAL PASS'}
            </div>
          </div>

          <div
            className="skill-chamfer-frame"
            style={{
              '--sk-cut': '7px',
              '--sk-border': 'var(--theme-accent, #D94E28)',
            }}
          >
            <div
              className="skill-chamfer-inner"
              style={{
                padding: '6px 12px',
                fontFamily: "'IBM Plex Mono', monospace",
                fontSize: 'clamp(0.58rem, 0.9vw, 0.7rem)',
                letterSpacing: '0.14em',
                fontWeight: 700,
                whiteSpace: 'nowrap',
                color: 'var(--theme-accent, #D94E28)',
              }}
            >
              {isFinaleHud
                ? 'NET · ON'
                : `${String(hudState.idx + 1).padStart(2, '0')} / ${String(
                    effectiveSkills.length,
                  ).padStart(2, '0')}`}
            </div>
          </div>
        </div>

        {/* Layer 5: Active Skill Chamfered Metadata Badge & Step Progress Bar */}
        <div
          className="skill-hud-bar"
          style={{
            position: 'absolute',
            bottom: isPortrait ? 'clamp(18px, 4vh, 36px)' : 'clamp(20px, 4vh, 40px)',
            left: '50%',
            transform: 'translateX(-50%)',
            width: isPortrait ? 'min(82vw, 340px)' : 'min(76vw, 720px)',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: '14px',
            pointerEvents: 'none',
            zIndex: 6,
          }}
        >
          <div
            ref={skillMetaRef}
            className="skill-chamfer-frame"
            style={{
              '--sk-cut': '10px',
              '--sk-border': currentSkill?.accent
                ? 'var(--theme-accent, #D94E28)'
                : 'var(--theme-border, rgba(18,18,18,0.28))',
              maxWidth: '100%',
              opacity: 0,
              willChange: 'transform, opacity',
            }}
          >
            <div
              className="skill-chamfer-inner"
              style={{
                padding: '8px 18px',
                display: 'flex',
                flexWrap: 'wrap',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '8px 14px',
                textAlign: 'center',
              }}
            >
              <span
                style={{
                  fontFamily: "'IBM Plex Mono', monospace",
                  fontSize: 'clamp(0.58rem, 0.85vw, 0.7rem)',
                  letterSpacing: '0.16em',
                  fontWeight: 700,
                  color: currentSkill?.accent
                    ? 'var(--theme-accent, #D94E28)'
                    : 'var(--theme-ink, #121212)',
                }}
              >
                {currentSkill?.category}
              </span>
              {currentSkill?.detail && (
                <span
                  className="skill-hud-compact-hide"
                  style={{
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: 'clamp(0.58rem, 0.82vw, 0.68rem)',
                    letterSpacing: '0.06em',
                    opacity: 0.72,
                  }}
                >
                  {currentSkill.detail}
                </span>
              )}
            </div>
          </div>

          {/* Chamfered Progress Step Octagons */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              flexWrap: 'wrap',
              gap: '7px',
            }}
          >
            {effectiveSkills.map((sk, idx) => {
              const passed = isFinaleHud || idx < hudState.idx;
              const isActive = !isFinaleHud && idx === hudState.idx;
              return (
                <div
                  key={`step-${sk.id}`}
                  className="skill-chamfer-step"
                  style={{
                    width: isActive ? '20px' : '9px',
                    height: '9px',
                    backgroundColor: isActive
                      ? 'var(--theme-accent, #D94E28)'
                      : passed
                        ? 'var(--theme-ink, #121212)'
                        : 'var(--theme-border, rgba(18,18,18,0.22))',
                    opacity: isActive ? 1 : passed ? 0.68 : 0.45,
                  }}
                />
              );
            })}
            <div
              className="skill-chamfer-step"
              title="Neural Convergence"
              style={{
                width: isFinaleHud ? '24px' : '11px',
                height: '11px',
                marginLeft: '4px',
                backgroundColor: isFinaleHud
                  ? 'var(--theme-accent, #D94E28)'
                  : 'transparent',
                border: isFinaleHud
                  ? 'none'
                  : '1.5px solid var(--theme-accent, #D94E28)',
                opacity: isFinaleHud ? 1 : 0.75,
              }}
            />
          </div>
        </div>
      </div>
    </section>
  );
}


/* =========================================================================
 * 05 | NEURAL SOFTMAX PIXEL CLASSIFIER (CAT 0.50 · FISH 0.10 · FOX 0.40)
 *      + REUSABLE 2-CORNER CHAMFERED MAGNETIC BORDER-DRAW BUTTON
 * ========================================================================= */

const NN_DIGIT_GLYPHS = {
  '0': [
    '.11111.',
    '1111111',
    '11...11',
    '11...11',
    '11...11',
    '11...11',
    '11...11',
    '11...11',
    '11...11',
    '1111111',
    '.11111.'
  ],
  '1': [
    '..111..',
    '.1111..',
    '11.11..',
    '...11..',
    '...11..',
    '...11..',
    '...11..',
    '...11..',
    '...11..',
    '.111111',
    '.111111'
  ],
  '2': [
    '.11111.',
    '1111111',
    '11...11',
    '.....11',
    '....11.',
    '...11..',
    '..11...',
    '.11....',
    '11.....',
    '1111111',
    '1111111'
  ],
  '3': [
    '.11111.',
    '1111111',
    '11...11',
    '.....11',
    '..1111.',
    '..1111.',
    '.....11',
    '.....11',
    '11...11',
    '1111111',
    '.11111.'
  ],
  '4': [
    '...111.',
    '..1111.',
    '.11.11.',
    '11..11.',
    '11..11.',
    '11..11.',
    '1111111',
    '1111111',
    '....11.',
    '....11.',
    '....11.'
  ],
  '5': [
    '1111111',
    '1111111',
    '11.....',
    '11.....',
    '111111.',
    '1111111',
    '.....11',
    '.....11',
    '11...11',
    '1111111',
    '.11111.'
  ],
  '6': [
    '..1111.',
    '.111111',
    '11.....',
    '11.....',
    '111111.',
    '1111111',
    '11...11',
    '11...11',
    '11...11',
    '1111111',
    '.11111.'
  ],
  '7': [
    '1111111',
    '1111111',
    '11...11',
    '....11.',
    '...11..',
    '...11..',
    '..11...',
    '..11...',
    '..11...',
    '..11...',
    '..11...'
  ],
  '8': [
    '.11111.',
    '1111111',
    '11...11',
    '11...11',
    '.11111.',
    '.11111.',
    '11...11',
    '11...11',
    '11...11',
    '1111111',
    '.11111.'
  ],
  '9': [
    '.11111.',
    '1111111',
    '11...11',
    '11...11',
    '11...11',
    '1111111',
    '.111111',
    '.....11',
    '.....11',
    '111111.',
    '.1111..'
  ],
  '.': [
    '..',
    '..',
    '..',
    '..',
    '..',
    '..',
    '..',
    '..',
    '..',
    '11',
    '11'
  ]
};

const NN_PREDICTION_ITEMS = [
  {
    id: 'cat',
    code: 'CLS-00',
    label: 'CAT',
    prob: 0.5,
    display: '0.50',
    isWinner: true,
    rankTag: 'ARGMAX · TOP-1',
    rows: [
      '........................',
      '..22............22......',
      '.2112..........2112.....',
      '.21312........21312.....',
      '.213312222222213312.....',
      '.213311211211213312.....',
      '.211111211211211112.....',
      '.211111111111111112.....',
      '.211441111111144112.....',
      '.211541111111154112.....',
      '42111111144111111124....',
      '.211133333333331112..22.',
      '42111333322333311124.212',
      '..2111133333311112..2132',
      '...22111111111122..2112.',
      '....211133331112...2112.',
      '...21112333321112..212..',
      '...21111333311112.2112..',
      '...21211133111212.2112..',
      '...211111221111122112...',
      '...21111122111111112....',
      '...213312..21331122.....',
      '....2222....222222......',
      '........................'
    ],
  },
  {
    id: 'fish',
    code: 'CLS-01',
    label: 'FISH',
    prob: 0.1,
    display: '0.10',
    isWinner: false,
    rankTag: 'RANK 03',
    rows: [
      '........................',
      '..33....................',
      '.3553...................',
      '..33.....22222..........',
      '........2112112.........',
      '...33..211121112.....22.',
      '......211111111122..212.',
      '....2211111121111122112.',
      '...21111111211121111112.',
      '..211441112111121111112.',
      '.2111541112111112111112.',
      '.211111111211111211112..',
      '.222111111213311211112..',
      '..211333112133121111112.',
      '...21333312111211111112.',
      '....2133331121111112112.',
      '.....221333111111122112.',
      '.......22111111112..212.',
      '.........22111122....22.',
      '..........212212........',
      '...........2..2.........',
      '........................',
      '........................',
      '........................'
    ],
  },
  {
    id: 'fox',
    code: 'CLS-02',
    label: 'FOX',
    prob: 0.4,
    display: '0.40',
    isWinner: false,
    rankTag: 'RANK 02',
    rows: [
      '........................',
      '.22........22...........',
      '.212......212...........',
      '.2132....2132...........',
      '.213122221312...........',
      '.213311113312...........',
      '.211111111112........33.',
      '.214411114412.......3333',
      '21145111145112.....33332',
      '23311111111332....333112',
      '23333122133332...3311112',
      '.233332233332...21111112',
      '..2233333322...21111112.',
      '....213312....211111112.',
      '...21133112..211111112..',
      '...21133112.211111112...',
      '...21133112211111112....',
      '...2113311211111112.....',
      '...211111121111112......',
      '...22111111111122.......',
      '...2222.22222222........',
      '...222...2222...........',
      '........................',
      '........................'
    ],
  },
];

function _nnHexToRgb(input, fallback) {
  const raw = String(input || fallback || '#121212').trim();
  const hex = raw.replace('#', '');
  if (/^[0-9a-fA-F]{3}$/.test(hex)) {
    return [
      parseInt(hex[0] + hex[0], 16),
      parseInt(hex[1] + hex[1], 16),
      parseInt(hex[2] + hex[2], 16),
    ];
  }
  if (/^[0-9a-fA-F]{6}$/.test(hex)) {
    return [
      parseInt(hex.slice(0, 2), 16),
      parseInt(hex.slice(2, 4), 16),
      parseInt(hex.slice(4, 6), 16),
    ];
  }
  const m = raw.match(/rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)/i);
  if (m) return [Number(m[1]), Number(m[2]), Number(m[3])];
  return _nnHexToRgb(fallback, '#121212');
}

function _nnMixRgb(c1, c2, t) {
  const a = _nnHexToRgb(c1, '#121212');
  const b = _nnHexToRgb(c2, '#F4F3EF');
  const k = Math.max(0, Math.min(1, t));
  const r = Math.round(a[0] + (b[0] - a[0]) * k);
  const g = Math.round(a[1] + (b[1] - a[1]) * k);
  const bl = Math.round(a[2] + (b[2] - a[2]) * k);
  return `rgb(${r}, ${g}, ${bl})`;
}

function _nnHash(a, b, c) {
  const n = Math.sin(a * 127.1 + b * 311.7 + c * 74.7) * 43758.5453123;
  return n - Math.floor(n);
}

function _nnEaseOutCubic(t) {
  const k = Math.max(0, Math.min(1, t));
  return 1 - Math.pow(1 - k, 3);
}

function _nnEaseInCubic(t) {
  const k = Math.max(0, Math.min(1, t));
  return k * k * k;
}

function _buildNnSpriteParticles(item, seedOffset) {
  const pixels = [];
  const N = 24;
  for (let r = 0; r < N; r++) {
    const row = item.rows[r] || '';
    for (let c = 0; c < N; c++) {
      const ch = row[c];
      if (!ch || ch === '.') continue;
      const h1 = _nnHash(r, c, seedOffset + 1.3);
      const h2 = _nnHash(c, r, seedOffset + 5.7);
      const h3 = _nnHash(r + c, r * 2, seedOffset + 9.1);
      const horiz = (r + c + seedOffset) % 2 === 0;
      const sx = horiz
        ? (h1 > 0.5 ? 1 : -1) * (10 + h2 * 22)
        : (h1 - 0.5) * 14;
      const sy = horiz
        ? (h2 - 0.5) * 14
        : (h1 > 0.5 ? 1 : -1) * (10 + h3 * 22);
      const ex = (h2 > 0.5 ? 1 : -1) * (9 + h3 * 24);
      const ey = (h1 > 0.5 ? 1 : -1) * (9 + h2 * 24);
      const delay = h3 * 0.34;
      pixels.push({ r, c, tone: ch, sx, sy, ex, ey, delay });
    }
  }
  return pixels;
}

const NN_SPRITE_PARTICLES = NN_PREDICTION_ITEMS.map((item, idx) =>
  _buildNnSpriteParticles(item, idx * 17 + 3),
);

function _svgGlyphRects(ch) {
  const grid = NN_DIGIT_GLYPHS[ch] || NN_DIGIT_GLYPHS['0'];
  const rects = [];
  for (let r = 0; r < grid.length; r++) {
    const row = grid[r];
    for (let c = 0; c < row.length; c++) {
      if (row[c] === '1') {
        rects.push({ x: c, y: r });
      }
    }
  }
  return {
    rows: grid.length,
    cols: grid[0].length,
    rects,
  };
}

const NN_GLYPH_CACHE = Object.keys(NN_DIGIT_GLYPHS).reduce((acc, k) => {
  acc[k] = _svgGlyphRects(k);
  return acc;
}, {});

const PixelSvgGlyph = React.memo(function PixelSvgGlyph({ ch, color }) {
  const data = NN_GLYPH_CACHE[ch] || NN_GLYPH_CACHE['0'];
  const isDot = ch === '.';
  return (
    <svg
      className={isDot ? 'nn-px-svg is-dot' : 'nn-px-svg'}
      viewBox={`0 0 ${data.cols} ${data.rows}`}
      fill={color}
      shapeRendering='crispEdges'
      aria-hidden='true'>
      {data.rects.map((pt, i) => (
        <rect
          key={i}
          x={pt.x + 0.05}
          y={pt.y + 0.05}
          width={0.9}
          height={0.9}
        />
      ))}
    </svg>
  );
});

function PixelRollingFloat({
  valueStr = '0.50',
  progress = 1,
  color = '#121212',
  rollKey = 0,
}) {
  const chars = String(valueStr).split('');
  const digits = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9'];
  const reel = digits.concat(digits);

  return (
    <span className='nn-px-float' aria-label={valueStr}>
      {chars.map((ch, idx) => {
        if (ch === '.') {
          return (
            <span key={`dot-${idx}`} className='nn-px-dot-wrap'>
              <PixelSvgGlyph ch='.' color={color} />
            </span>
          );
        }
        const targetDigit = Math.max(0, Math.min(9, Number(ch) || 0));
        const localP = _nnEaseOutCubic(
          (progress - idx * 0.06) / (1 - Math.min(0.24, idx * 0.06)),
        );
        const spin = rollKey > 0 ? (idx + 1) * 10 * (rollKey % 2) : 0;
        const baseStep = idx === 0 ? targetDigit : targetDigit + 10;
        const liveVal = baseStep * localP;
        const stripIndex =
          rollKey > 0 && localP >= 0.999 ? targetDigit + spin : liveVal;
        const offsetPct = -((stripIndex % 20) * (100 / 20));
        const safeOffset = Number.isFinite(offsetPct) ? offsetPct : 0;

        return (
          <span key={`d-${idx}`} className='nn-px-drum'>
            <span
              className='nn-px-drum-strip'
              style={{
                transform: `translate3d(0, ${safeOffset.toFixed(3)}%, 0)`,
                transition:
                  rollKey > 0
                    ? `transform ${420 + idx * 95}ms cubic-bezier(0.22, 1, 0.36, 1)`
                    : 'none',
              }}>
              {reel.map((d, di) => (
                <span key={di} className='nn-px-drum-cell'>
                  <PixelSvgGlyph ch={d} color={color} />
                </span>
              ))}
            </span>
          </span>
        );
      })}
    </span>
  );
}

function NeuralPixelCanvas({
  itemIdx,
  progressRef,
  colorsRef,
  isWinner,
  isRunnerUp,
  isHovered,
}) {
  const canvasRef = useRef(null);
  const rafRef = useRef(0);
  const hoverBoostRef = useRef(0);
  hoverBoostRef.current = isHovered ? 1 : 0;

  useLayoutEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return undefined;
    const ctx = canvas.getContext('2d');
    if (!ctx) return undefined;

    const particles = NN_SPRITE_PARTICLES[itemIdx] || [];
    let w = 0;
    let h = 0;
    let lastSig = '';
    let alive = true;

    const resize = () => {
      const rect = canvas.getBoundingClientRect();
      if (rect.width <= 0 || rect.height <= 0) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      w = rect.width;
      h = rect.height;
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      lastSig = '';
    };

    const draw = (ts) => {
      if (!alive) return;
      if (w > 0 && h > 0) {
        const p = progressRef.current;
        const c = colorsRef.current;
        const hover = hoverBoostRef.current;
        const pulsePhase = ((ts || 0) * 0.0022) % (Math.PI * 2);
        const sig = `${p.toFixed(3)}|${c.bg}|${c.ink}|${c.accent}|${hover}|${
          isWinner || hover ? Math.floor(pulsePhase * 5) : 0
        }`;

        if (sig !== lastSig) {
          lastSig = sig;
          ctx.clearRect(0, 0, w, h);

          const gridStep = Math.max(4, Math.min(w, h) / 26);
          const N = 24;
          const cell = Math.floor(Math.min(w, h) / (N + 2));
          const step = Math.max(2, cell);
          const board = step * N;
          const ox = Math.floor((w - board) * 0.5);
          const oy = Math.floor((h - board) * 0.5);
          const gap = step >= 5 ? 0.65 : 0.35;
          const pxSize = Math.max(1.4, step - gap);

          ctx.fillStyle = _nnMixRgb(c.ink, c.bg, 0.94);
          for (let gy = 0; gy <= N; gy += 6) {
            for (let gx = 0; gx <= N; gx += 6) {
              ctx.fillRect(
                Math.round(ox + gx * step - 0.75),
                Math.round(oy + gy * step - 0.75),
                1.5,
                1.5,
              );
            }
          }

          const palette = isWinner
            ? {
                '1': c.accent,
                '2': _nnMixRgb(c.accent, '#121212', 0.44),
                '3': _nnMixRgb(c.accent, c.bg, 0.58),
                '4': c.ink,
                '5': '#FFFFFF',
              }
            : isRunnerUp
              ? {
                  '1': _nnMixRgb(c.ink, c.bg, 0.34),
                  '2': c.ink,
                  '3': _nnMixRgb(c.ink, c.bg, 0.72),
                  '4': c.ink,
                  '5': c.bg,
                }
              : {
                  '1': _nnMixRgb(c.ink, c.bg, 0.54),
                  '2': _nnMixRgb(c.ink, c.bg, 0.28),
                  '3': _nnMixRgb(c.ink, c.bg, 0.78),
                  '4': c.ink,
                  '5': c.bg,
                };

          const winnerLag = isWinner ? 0.03 : isRunnerUp ? 0.01 : 0.0;
          const enterBase = (p - 0.10) / 0.36;
          const exitBase = (p - (0.78 + winnerLag)) / (0.22 - winnerLag);

          for (let i = 0; i < particles.length; i++) {
            const pt = particles[i];
            const enterT = Math.max(
              0,
              Math.min(1, (enterBase - pt.delay * 0.55) / (1 - pt.delay * 0.55)),
            );
            const exitT = Math.max(
              0,
              Math.min(1, (exitBase - pt.delay * 0.45) / (1 - pt.delay * 0.45)),
            );
            const eIn = _nnEaseOutCubic(enterT);
            const eOut = _nnEaseInCubic(exitT);

            const targetX = ox + pt.c * step;
            const targetY = oy + pt.r * step;
            const scatterX = (1 - eIn) * pt.sx * step * 0.46 + eOut * pt.ex * step * 0.5;
            const scatterY = (1 - eIn) * pt.sy * step * 0.46 + eOut * pt.ey * step * 0.5;
            const hoverRipple =
              hover > 0 && eIn > 0.9 && eOut < 0.08
                ? Math.sin(pulsePhase * 2 + pt.c * 0.45 + pt.r * 0.35) * 0.65
                : 0;

            const alpha = Math.max(
              0.08,
              Math.min(1, (0.22 + 0.78 * eIn) * (1 - 0.82 * eOut)),
            );
            ctx.globalAlpha = alpha;
            ctx.fillStyle = palette[pt.tone] || c.ink;
            ctx.fillRect(
              targetX + scatterX,
              targetY + scatterY + hoverRipple,
              pxSize,
              pxSize,
            );
          }

          const lockAmt = Math.max(
            0,
            Math.min(
              1,
              _nnEaseOutCubic((p - 0.38) / 0.16) * (1 - _nnEaseInCubic((p - 0.80) / 0.14)),
            ),
          );
          if (isWinner && lockAmt > 0.05) {
            const brLen = Math.max(7, step * 2.2);
            const pad = Math.max(3, gridStep * 0.35);
            const blink = 0.62 + 0.38 * Math.sin(pulsePhase);
            ctx.globalAlpha = lockAmt * blink;
            ctx.strokeStyle = c.accent;
            ctx.lineWidth = 1.6;
            ctx.beginPath();
            ctx.moveTo(pad, pad + brLen);
            ctx.lineTo(pad, pad);
            ctx.lineTo(pad + brLen, pad);
            ctx.moveTo(w - pad - brLen, pad);
            ctx.lineTo(w - pad, pad);
            ctx.lineTo(w - pad, pad + brLen);
            ctx.moveTo(pad, h - pad - brLen);
            ctx.lineTo(pad, h - pad);
            ctx.lineTo(pad + brLen, h - pad);
            ctx.moveTo(w - pad - brLen, h - pad);
            ctx.lineTo(w - pad, h - pad);
            ctx.lineTo(w - pad, h - pad - brLen);
            ctx.stroke();
          }
          ctx.globalAlpha = 1;
        }
      }
      rafRef.current = requestAnimationFrame(draw);
    };

    resize();
    let ro = null;
    if (typeof ResizeObserver !== 'undefined') {
      ro = new ResizeObserver(resize);
      ro.observe(canvas);
    }
    window.addEventListener('resize', resize);
    rafRef.current = requestAnimationFrame(draw);
    return () => {
      alive = false;
      cancelAnimationFrame(rafRef.current);
      if (ro) ro.disconnect();
      window.removeEventListener('resize', resize);
    };
  }, [itemIdx, progressRef, colorsRef, isWinner, isRunnerUp]);

  return (
    <canvas
      ref={canvasRef}
      aria-label={`Pixel art prediction for ${NN_PREDICTION_ITEMS[itemIdx].label}`}
      style={{
        width: '100%',
        height: '100%',
        display: 'block',
        imageRendering: 'pixelated',
      }}
    />
  );
}

export function NeuralPredictionShowcase({ accentColor = '#D94E28' }) {
  const trackRef = useRef(null);
  const stageRef = useRef(null);
  const cardRefs = useRef([]);
  const canvasBoxRefs = useRef([]);
  const telemetryRef = useRef(null);
  const progressRef = useRef(0.55);
  const colorsRef = useRef({
    bg: '#F4F3EF',
    ink: '#121212',
    accent: accentColor || '#D94E28',
  });

  const [isStacked, setIsStacked] = useState(false);
  const [reducedMotion, setReducedMotion] = useState(false);
  const [rollProgress, setRollProgress] = useState(1);
  const [hoveredIdx, setHoveredIdx] = useState(-1);
  const [rollKeys, setRollKeys] = useState([0, 0, 0]);
  const [pcbGeom, setPcbGeom] = useState(null);
  const [activePhase, setActivePhase] = useState('locked');

  useLayoutEffect(() => {
    if (typeof window === 'undefined') return undefined;
    const mqReduce = window.matchMedia('(prefers-reduced-motion: reduce)');
    const sync = () => {
      const vw = window.innerWidth;
      const vh = window.innerHeight;
      setIsStacked(vw <= 767 || (vh > vw && vw <= 1024));
      setReducedMotion(Boolean(mqReduce.matches));
    };
    sync();
    window.addEventListener('resize', sync);
    window.addEventListener('orientationchange', sync);
    mqReduce.addEventListener?.('change', sync);
    return () => {
      window.removeEventListener('resize', sync);
      window.removeEventListener('orientationchange', sync);
      mqReduce.removeEventListener?.('change', sync);
    };
  }, []);

  useLayoutEffect(() => {
    if (typeof window === 'undefined') return undefined;
    const syncColors = () => {
      const cs = getComputedStyle(document.documentElement);
      const bg = cs.getPropertyValue('--theme-bg').trim() || '#F4F3EF';
      const ink = cs.getPropertyValue('--theme-ink').trim() || '#121212';
      const accent =
        cs.getPropertyValue('--theme-accent').trim() || accentColor || '#D94E28';
      colorsRef.current = { bg, ink, accent };
    };
    syncColors();
    const id = window.setInterval(syncColors, 220);
    return () => window.clearInterval(id);
  }, [accentColor]);

  // Measure full-stage PCB wiring straight from PinnedPipelineSequence exit -> EACH image canvas
  useLayoutEffect(() => {
    const stageEl = stageRef.current;
    if (!stageEl || typeof window === 'undefined') return undefined;

    let rafId = 0;
    const _r1 = (n) => Math.round(n * 10) / 10;

    const measurePcb = () => {
      const sr = stageEl.getBoundingClientRect();
      if (sr.width <= 0 || sr.height <= 0) return;

      const imgs = [0, 1, 2].map((i) => {
        const el = canvasBoxRefs.current[i];
        if (!el) return null;
        const r = el.getBoundingClientRect();
        return {
          l: _r1(r.left - sr.left),
          r: _r1(r.right - sr.left),
          t: _r1(r.top - sr.top),
          b: _r1(r.bottom - sr.top),
          cx: _r1(r.left - sr.left + r.width * 0.5),
          cy: _r1(r.top - sr.top + r.height * 0.5),
        };
      });
      const cards = [0, 1, 2].map((i) => {
        const el = cardRefs.current[i];
        if (!el) return null;
        const r = el.getBoundingClientRect();
        return {
          l: _r1(r.left - sr.left),
          r: _r1(r.right - sr.left),
          t: _r1(r.top - sr.top),
          b: _r1(r.bottom - sr.top),
          cx: _r1(r.left - sr.left + r.width * 0.5),
        };
      });
      if (imgs.some((x) => !x) || cards.some((x) => !x)) return;

      const telEl = telemetryRef.current;
      const telRect = telEl ? telEl.getBoundingClientRect() : null;
      const tel = telRect
        ? {
            cx: _r1(telRect.left - sr.left + telRect.width * 0.5),
            t: _r1(telRect.top - sr.top),
          }
        : null;

      // Exact seam coordinates exiting PinnedPipelineSequence bottom
      const isPipePortrait = window.innerHeight > window.innerWidth;
      const tVw = isPipePortrait ? 430 : 1440;
      const srcCoords = isPipePortrait ? [206, 215, 224] : [700, 720, 740];
      const topXs = srcCoords.map((sx) => _r1((sx / tVw) * sr.width));

      const traces = [];
      const pads = [];
      const collectorTraces = [];

      if (isStacked) {
        // Mathematically 0-crossing left-gutter PCB bus:
        // lane 0 (innermost, x=28) -> CAT image left-center
        // lane 1 (middle,    x=19) -> FISH image left-center
        // lane 2 (outermost, x=10) -> FOX image left-center
        const gutterW = Math.max(30, cards[0].l);
        const lanes = [
          _r1(Math.max(22, gutterW - 10)),
          _r1(Math.max(14, gutterW - 19)),
          _r1(Math.max(6, gutterW - 28)),
        ];
        const minCardTop = Math.max(38, cards[0].t);
        const turnYs = [
          _r1(Math.max(10, minCardTop * 0.28)),
          _r1(Math.max(20, minCardTop * 0.56)),
          _r1(Math.max(30, minCardTop * 0.84)),
        ];
        const miter = 6;

        [0, 1, 2].forEach((i) => {
          const tx = topXs[i];
          const lx = lanes[i];
          const ty = turnYs[i];
          const img = imgs[i];
          const mx = tx > lx + miter * 2 ? miter : 0;
          const my = ty > miter * 1.5 ? miter : 0;
          const d =
            `M ${tx} -1 ` +
            `L ${tx} ${_r1(ty - my)} ` +
            `L ${_r1(tx - mx)} ${ty} ` +
            `L ${_r1(lx + mx)} ${ty} ` +
            `L ${lx} ${_r1(ty + my)} ` +
            `L ${lx} ${_r1(img.cy - miter)} ` +
            `L ${_r1(lx + miter)} ${img.cy} ` +
            `L ${img.l} ${img.cy}`;
          traces.push({
            id: `mob-in-${i}`,
            d,
            isWinner: i === 0,
            isRunnerUp: i === 2,
            prob: NN_PREDICTION_ITEMS[i].prob,
          });
          // Pin dot right on the image frame left border
          pads.push({
            id: `pad-mob-${i}`,
            x: img.l,
            y: img.cy,
            isWinner: i === 0,
            isRunnerUp: i === 2,
          });
          // Small collar dot where wire enters the card outer left edge
          pads.push({
            id: `pin-mob-${i}`,
            x: cards[i].l,
            y: img.cy,
            isWinner: i === 0,
            isRunnerUp: i === 2,
            small: true,
          });
        });
      } else {
        // Desktop / Landscape: 3 clean 45-degree PCB traces entering the top-center of EACH image
        const cardTopMin = Math.min(cards[0].t, cards[1].t, cards[2].t);
        const busY = _r1(Math.max(18, cardTopMin * 0.56));
        [0, 1, 2].forEach((i) => {
          const tx = topXs[i];
          const img = imgs[i];
          const card = cards[i];
          const dx = img.cx - tx;
          let d;
          if (Math.abs(dx) < 3) {
            d = `M ${tx} -1 L ${img.cx} ${img.t}`;
          } else {
            const sign = dx > 0 ? 1 : -1;
            const diag = _r1(Math.min(Math.abs(dx) * 0.35, busY * 0.58, cardTopMin - busY - 4, 24));
            const knee1Y = _r1(Math.max(4, busY - diag));
            const knee2X = _r1(img.cx - sign * diag);
            d =
              `M ${tx} -1 ` +
              `L ${tx} ${knee1Y} ` +
              `L ${_r1(tx + sign * diag)} ${busY} ` +
              `L ${knee2X} ${busY} ` +
              `L ${img.cx} ${_r1(busY + diag)} ` +
              `L ${img.cx} ${img.t}`;
          }
          traces.push({
            id: `desk-in-${i}`,
            d,
            isWinner: i === 0,
            isRunnerUp: i === 2,
            prob: NN_PREDICTION_ITEMS[i].prob,
          });
          // Terminal pad seated directly on the image frame top border
          pads.push({
            id: `pad-desk-${i}`,
            x: img.cx,
            y: img.t,
            isWinner: i === 0,
            isRunnerUp: i === 2,
          });
          // Entry collar pad on outer chamfered card top border
          pads.push({
            id: `pin-desk-${i}`,
            x: img.cx,
            y: card.t,
            isWinner: i === 0,
            isRunnerUp: i === 2,
            small: true,
          });
        });

        // Bottom collector wires from bottom of all 3 cards converging into telemetry bar
        if (tel && tel.t > cards[0].b + 8) {
          const midCollectY = _r1(cards[0].b + (tel.t - cards[0].b) * 0.5);
          [0, 1, 2].forEach((i) => {
            const card = cards[i];
            const dx = tel.cx - card.cx;
            const offsetTarget = i === 0 ? -16 : i === 2 ? 16 : 0;
            const endX = _r1(tel.cx + offsetTarget);
            let cd;
            if (Math.abs(endX - card.cx) < 4) {
              cd = `M ${card.cx} ${card.b} L ${endX} ${tel.t}`;
            } else {
              const s = endX > card.cx ? 1 : -1;
              const dDiag = _r1(Math.min(Math.abs(endX - card.cx) * 0.25, (tel.t - card.b) * 0.36, 16));
              cd =
                `M ${card.cx} ${card.b} ` +
                `L ${card.cx} ${_r1(midCollectY - dDiag)} ` +
                `L ${_r1(card.cx + s * dDiag)} ${midCollectY} ` +
                `L ${_r1(endX - s * dDiag)} ${midCollectY} ` +
                `L ${endX} ${_r1(midCollectY + dDiag)} ` +
                `L ${endX} ${tel.t}`;
            }
            collectorTraces.push({
              id: `desk-out-${i}`,
              d: cd,
              isWinner: i === 0,
              isRunnerUp: i === 2,
              prob: NN_PREDICTION_ITEMS[i].prob,
            });
          });
        }
      }

      setPcbGeom({
        w: _r1(sr.width),
        h: _r1(sr.height),
        traces,
        collectorTraces,
        pads,
      });
    };

    const schedule = () => {
      if (rafId) cancelAnimationFrame(rafId);
      rafId = requestAnimationFrame(measurePcb);
    };

    measurePcb();
    const timer = window.setTimeout(schedule, 120);
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(schedule);
    }

    let ro = null;
    if (typeof ResizeObserver !== 'undefined') {
      ro = new ResizeObserver(schedule);
      ro.observe(stageEl);
      cardRefs.current.forEach((el) => el && ro.observe(el));
      canvasBoxRefs.current.forEach((el) => el && ro.observe(el));
      if (telemetryRef.current) ro.observe(telemetryRef.current);
    }
    window.addEventListener('resize', schedule);
    window.addEventListener('orientationchange', schedule);
    return () => {
      window.clearTimeout(timer);
      if (rafId) cancelAnimationFrame(rafId);
      if (ro) ro.disconnect();
      window.removeEventListener('resize', schedule);
      window.removeEventListener('orientationchange', schedule);
    };
  }, [isStacked]);

  useLayoutEffect(() => {
    if (reducedMotion) {
      progressRef.current = 0.6;
      setRollProgress(1);
      setActivePhase('locked');
      return undefined;
    }
    const trackEl = trackRef.current;
    if (!trackEl || typeof window === 'undefined') return undefined;

    let rafId = 0;
    let currentP = progressRef.current;
    let targetP = 0;
    let lastRoll = -1;
    let lastPhase = '';

    const computeTarget = () => {
      const rect = trackEl.getBoundingClientRect();
      const scrollLen = Math.max(1, rect.height - window.innerHeight);
      targetP = Math.max(0, Math.min(1, -rect.top / scrollLen));
    };

    const tick = () => {
      currentP += (targetP - currentP) * 0.14;
      if (Math.abs(targetP - currentP) < 0.001) currentP = targetP;
      progressRef.current = currentP;

      const rProg = Math.max(0, Math.min(1, (currentP - 0.12) / 0.34));
      if (
        Math.abs(rProg - lastRoll) > 0.015 ||
        (rProg === 1 && lastRoll !== 1) ||
        (rProg === 0 && lastRoll !== 0)
      ) {
        lastRoll = rProg;
        setRollProgress(rProg);
      }

      const ph =
        currentP < 0.14
          ? 'shatter'
          : currentP < 0.48
            ? 'regroup'
            : currentP < 0.80
              ? 'locked'
              : 'exit';
      if (ph !== lastPhase) {
        lastPhase = ph;
        setActivePhase(ph);
      }
      rafId = requestAnimationFrame(tick);
    };

    computeTarget();
    currentP = targetP;
    progressRef.current = targetP;
    window.addEventListener('scroll', computeTarget, { passive: true });
    window.addEventListener('resize', computeTarget);
    rafId = requestAnimationFrame(tick);
    return () => {
      cancelAnimationFrame(rafId);
      window.removeEventListener('scroll', computeTarget);
      window.removeEventListener('resize', computeTarget);
    };
  }, [reducedMotion]);

  const triggerCardRoll = (idx) => {
    setHoveredIdx(idx);
    setRollKeys((prev) => {
      const next = prev.slice();
      next[idx] = (next[idx] || 0) + 1;
      return next;
    });
  };

  const trackVh = reducedMotion ? 100 : isStacked ? 175 : 205;
  const resolvedAccent = `var(--theme-accent, ${accentColor})`;

  return (
    <section
      ref={trackRef}
      className='nn-pred-section'
      style={{
        position: 'relative',
        width: '100%',
        height: reducedMotion ? 'auto' : `${trackVh}vh`,
        backgroundColor: 'var(--theme-bg, #F4F3EF)',
        color: 'var(--theme-ink, #121212)',
      }}
      aria-label='Softmax Neural Network Classification Output'>
      <div
        ref={stageRef}
        className={`nn-pred-sticky${isStacked ? ' is-stacked' : ''}`}
        style={{
          position: reducedMotion ? 'relative' : 'sticky',
          top: 0,
          width: '100%',
          minHeight: reducedMotion ? 'auto' : '100svh',
          height: reducedMotion ? 'auto' : '100svh',
          boxSizing: 'border-box',
        }}>
        {/* Unobstructed full-stage PCB traces + pin pads connecting straight to EACH image */}
        {pcbGeom && (
          <svg
            className='nn-pred-pcb-svg'
            viewBox={`0 0 ${pcbGeom.w} ${pcbGeom.h}`}
            width={pcbGeom.w}
            height={pcbGeom.h}
            fill='none'
            aria-hidden='true'>
            {pcbGeom.traces.map((tr) => (
              <g key={tr.id}>
                <path
                  d={tr.d}
                  stroke={
                    tr.isWinner
                      ? `color-mix(in srgb, ${resolvedAccent} 36%, var(--theme-border, rgba(18,18,18,0.22)))`
                      : tr.isRunnerUp
                        ? 'color-mix(in srgb, var(--theme-ink, #121212) 28%, transparent)'
                        : 'var(--theme-border, rgba(18,18,18,0.20))'
                  }
                  strokeWidth={tr.isWinner ? 2.1 : tr.isRunnerUp ? 1.55 : 1.3}
                  strokeLinejoin='round'
                  vectorEffect='non-scaling-stroke'
                />
                <path
                  d={tr.d}
                  className='nn-bus-pulse'
                  stroke={
                    tr.isWinner
                      ? resolvedAccent
                      : tr.isRunnerUp
                        ? 'var(--theme-ink, #121212)'
                        : 'color-mix(in srgb, var(--theme-ink, #121212) 55%, transparent)'
                  }
                  strokeWidth={tr.isWinner ? 2.6 : tr.isRunnerUp ? 1.85 : 1.45}
                  pathLength='1000'
                  strokeDasharray={tr.isWinner ? '160 840' : tr.isRunnerUp ? '115 885' : '85 915'}
                  style={{
                    opacity: tr.isWinner ? 0.96 : tr.isRunnerUp ? 0.56 : 0.34,
                    animationDuration: tr.isWinner ? '2.2s' : tr.isRunnerUp ? '3.8s' : '5.6s',
                  }}
                  vectorEffect='non-scaling-stroke'
                />
              </g>
            ))}

            {pcbGeom.collectorTraces.map((tr) => (
              <g key={tr.id}>
                <path
                  d={tr.d}
                  stroke={
                    tr.isWinner
                      ? `color-mix(in srgb, ${resolvedAccent} 45%, transparent)`
                      : 'var(--theme-border, rgba(18,18,18,0.22))'
                  }
                  strokeWidth={tr.isWinner ? 1.8 : 1.25}
                  strokeLinejoin='round'
                  vectorEffect='non-scaling-stroke'
                />
                <path
                  d={tr.d}
                  className='nn-bus-pulse'
                  stroke={tr.isWinner ? resolvedAccent : 'var(--theme-ink, #121212)'}
                  strokeWidth={tr.isWinner ? 2.2 : 1.4}
                  pathLength='1000'
                  strokeDasharray={tr.isWinner ? '180 820' : '110 890'}
                  style={{
                    opacity: tr.isWinner ? 0.92 : tr.isRunnerUp ? 0.45 : 0.25,
                    animationDuration: tr.isWinner ? '2.5s' : '4.6s',
                  }}
                  vectorEffect='non-scaling-stroke'
                />
              </g>
            ))}

            {pcbGeom.pads.map((pd) => (
              <circle
                key={pd.id}
                cx={pd.x}
                cy={pd.y}
                r={pd.small ? (pd.isWinner ? 2.8 : 2.2) : pd.isWinner ? 4.4 : 3.4}
                fill={
                  pd.isWinner
                    ? resolvedAccent
                    : pd.isRunnerUp
                      ? 'var(--theme-ink, #121212)'
                      : 'var(--theme-bg, #F4F3EF)'
                }
                stroke={
                  pd.isWinner
                    ? resolvedAccent
                    : pd.isRunnerUp
                      ? 'var(--theme-ink, #121212)'
                      : 'var(--theme-muted, #6A6A64)'
                }
                strokeWidth='1.4'
              />
            ))}
          </svg>
        )}

        {/* Cards grid — positioned strictly below the clear incoming PCB fan-out zone */}
        <div className={`nn-pred-inner${isStacked ? ' is-stacked' : ''}`}>
          <div className={`nn-pred-grid${isStacked ? ' is-stacked' : ''}`}>
            {NN_PREDICTION_ITEMS.map((item, idx) => {
              const isWinner = item.isWinner;
              const isRunnerUp = item.id === 'fox';
              const isHovered = hoveredIdx === idx;
              const barPct = Math.round(item.prob * 100 * rollProgress * 10) / 10;
              const numColor = isWinner
                ? resolvedAccent
                : isRunnerUp
                  ? 'var(--theme-ink, #121212)'
                  : 'color-mix(in srgb, var(--theme-ink, #121212) 64%, var(--theme-bg, #F4F3EF))';

              return (
                <div
                  key={item.id}
                  ref={(el) => {
                    cardRefs.current[idx] = el;
                  }}
                  className={`nn-pred-card${isWinner ? ' is-winner' : ''}${isHovered ? ' is-hovered' : ''}`}
                  onMouseEnter={() => triggerCardRoll(idx)}
                  onMouseLeave={() => setHoveredIdx(-1)}
                  onClick={() => triggerCardRoll(idx)}
                  role='button'
                  tabIndex={0}
                  onFocus={() => triggerCardRoll(idx)}
                  onBlur={() => setHoveredIdx(-1)}
                  aria-label={`${item.label} softmax probability ${item.display}${isWinner ? ' (predicted winner)' : ''}`}>
                  <div className='nn-pred-card-inner'>
                    <div
                      ref={(el) => {
                        canvasBoxRefs.current[idx] = el;
                      }}
                      className='nn-pred-canvas-box'>
                      <NeuralPixelCanvas
                        itemIdx={idx}
                        progressRef={progressRef}
                        colorsRef={colorsRef}
                        isWinner={isWinner}
                        isRunnerUp={isRunnerUp}
                        isHovered={isHovered}
                      />
                      <span className='nn-pred-code'>{item.code}</span>
                    </div>

                    <div className='nn-pred-meta'>
                      <div className='nn-pred-top-row'>
                        <span className='nn-pred-class'>{item.label}</span>
                        <span className={`nn-pred-badge${isWinner ? ' is-winner' : ''}`}>
                          {item.rankTag}
                        </span>
                      </div>

                      <div className='nn-pred-prob-row'>
                        <PixelRollingFloat
                          valueStr={item.display}
                          progress={rollProgress}
                          color={numColor}
                          rollKey={rollKeys[idx] || 0}
                        />
                        <span className='nn-pred-prob-unit'>p</span>
                      </div>

                      <div className='nn-pred-bar-track' aria-hidden='true'>
                        <div
                          className='nn-pred-bar-fill'
                          style={{
                            width: `${Math.max(0, Math.min(100, barPct))}%`,
                            backgroundColor: isWinner
                              ? resolvedAccent
                              : isRunnerUp
                                ? 'var(--theme-ink, #121212)'
                                : 'color-mix(in srgb, var(--theme-ink, #121212) 48%, var(--theme-bg, #F4F3EF))',
                          }}
                        />
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Repositioned Softmax Telemetry Bar cleanly beneath all 3 cards */}
          <div ref={telemetryRef} className='nn-pred-telemetry-bar'>
            <span className='nn-pred-chip'>
              <span className='nn-pred-chip-dot' />
              ARGMAX → CAT · 0.50
            </span>
            <span className='nn-pred-meta-sep' aria-hidden='true'>/</span>
            <span className='nn-pred-meta-sub'>
              Σp = 1.00 · SOFTMAX
            </span>
            <span className='nn-pred-meta-sep nn-hide-compact' aria-hidden='true'>/</span>
            <span className='nn-pred-meta-sub nn-hide-compact'>
              {activePhase.toUpperCase()}
            </span>
          </div>
        </div>
      </div>
    </section>
  );
}

export function ChamferMagneticButton({
  label = '',
  children,
  href = '',
  variant = 'solid',
  corners = 'tl-br',
  chamfer = 14,
  borderWidth = 1.25,
  drawWidth = 3.5,
  strength = 0.24,
  accentColor = '#D94E28',
  cursorLabel = '',
  fullWidth = false,
  size = 'md',
  showArrow = true,
  className = '',
  style = {},
  onClick,
  type = 'button',
}) {
  const wrapRef = useRef(null);
  const btnRef = useRef(null);
  const [dims, setDims] = useState({ w: 0, h: 0 });
  const [active, setActive] = useState(false);
  const [sweep, setSweep] = useState('idle');

  const x = useMotionValue(0);
  const y = useMotionValue(0);
  const springX = useSpring(x, { stiffness: 320, damping: 22 });
  const springY = useSpring(y, { stiffness: 320, damping: 22 });

  useLayoutEffect(() => {
    const el = btnRef.current;
    if (!el || typeof window === 'undefined') return undefined;
    const measure = () => {
      const r = el.getBoundingClientRect();
      const nextW =
        el.offsetWidth > 0 && Math.abs(el.offsetWidth - r.width) > 1
          ? el.offsetWidth
          : r.width;
      const nextH =
        el.offsetHeight > 0 && Math.abs(el.offsetHeight - r.height) > 1
          ? el.offsetHeight
          : r.height;
      if (nextW <= 0 || nextH <= 0) return;
      setDims((prev) =>
        Math.abs(prev.w - nextW) < 0.5 && Math.abs(prev.h - nextH) < 0.5
          ? prev
          : { w: Math.round(nextW * 10) / 10, h: Math.round(nextH * 10) / 10 },
      );
    };
    measure();
    let ro = null;
    if (typeof ResizeObserver !== 'undefined') {
      ro = new ResizeObserver(measure);
      ro.observe(el);
    }
    window.addEventListener('resize', measure);
    return () => {
      if (ro) ro.disconnect();
      window.removeEventListener('resize', measure);
    };
  }, [label, size, fullWidth, corners, chamfer]);

  const handleMove = (e) => {
    if (
      typeof window !== 'undefined' &&
      !window.matchMedia('(hover: hover) and (pointer: fine)').matches
    ) {
      return;
    }
    const el = btnRef.current || wrapRef.current;
    if (!el) return;
    const rect = el.getBoundingClientRect();
    x.set((e.clientX - (rect.left + rect.width * 0.5)) * strength);
    y.set((e.clientY - (rect.top + rect.height * 0.5)) * strength);
  };

  const handleEnter = () => {
    setActive(true);
    setSweep('in');
  };

  const handleBlur = () => {
    setActive(false);
    setSweep((prev) => (prev === 'in' ? 'out' : prev));
  };

  const handleLeave = () => {
    x.set(0);
    y.set(0);
    handleBlur();
  };

  const resolvedLabel =
    label || (typeof children === 'string' ? children : '');
  const trimmedHref = typeof href === 'string' ? href.trim() : '';
  const isExternalLink =
    Boolean(trimmedHref) && /^(https?:\/\/|mailto:|tel:)/i.test(trimmedHref);
  const isHttpExternal =
    Boolean(trimmedHref) && /^https?:\/\//i.test(trimmedHref);
  const isInternalLink = Boolean(trimmedHref) && !isExternalLink;
  const baseT = Math.max(1, Number(borderWidth) || 1.25);
  const drawT = Math.max(2.2, Number(drawWidth) || 3.5);
  const safeW = dims.w;
  const safeH = dims.h;
  const effCut = Math.max(
    6,
    Math.min(
      Number(chamfer) || 14,
      safeH > 0 ? safeH * 0.44 : 14,
      safeW > 0 ? safeW * 0.28 : 14,
    ),
  );

  // Build exact 45-degree polygon vertices for tl-br (default), tr-bl, or all 4 corners
  const makePoly = (w, h, c, inset) => {
    const d = inset;
    const ci = c + 0.41421 * d;
    if (corners === 'all') {
      return [
        `${ci},${d}`,
        `${w - ci},${d}`,
        `${w - d},${ci}`,
        `${w - d},${h - ci}`,
        `${w - ci},${h - d}`,
        `${ci},${h - d}`,
        `${d},${h - ci}`,
        `${d},${ci}`,
      ].join(' ');
    }
    if (corners === 'tr-bl') {
      return [
        `${d},${d}`,
        `${w - ci},${d}`,
        `${w - d},${ci}`,
        `${w - d},${h - d}`,
        `${ci},${h - d}`,
        `${d},${h - ci}`,
      ].join(' ');
    }
    // Default: 2 opposite corners (top-left & bottom-right chamfered, other 2 crisp 90°)
    return [
      `${ci},${d}`,
      `${w - d},${d}`,
      `${w - d},${h - ci}`,
      `${w - ci},${h - d}`,
      `${d},${h - d}`,
      `${d},${ci}`,
    ].join(' ');
  };

  const makeClip = (c) => {
    if (corners === 'all') {
      return `polygon(${c}px 0, calc(100% - ${c}px) 0, 100% ${c}px, 100% calc(100% - ${c}px), calc(100% - ${c}px) 100%, ${c}px 100%, 0 calc(100% - ${c}px), 0 ${c}px)`;
    }
    if (corners === 'tr-bl') {
      return `polygon(0 0, calc(100% - ${c}px) 0, 100% ${c}px, 100% 100%, ${c}px 100%, 0 calc(100% - ${c}px))`;
    }
    return `polygon(${c}px 0, 100% 0, 100% calc(100% - ${c}px), calc(100% - ${c}px) 100%, 0 100%, 0 ${c}px)`;
  };

  const fillInset = Math.max(0.5, baseT * 0.5);
  const innerCut = Math.max(0, effCut - 0.58579 * fillInset);
  const clipPath = makeClip(innerCut);
  const basePolyPoints = safeW > 4 && safeH > 4 ? makePoly(safeW, safeH, effCut, baseT * 0.5) : '';
  const drawPolyPoints = safeW > 4 && safeH > 4 ? makePoly(safeW, safeH, effCut, drawT * 0.5) : '';

  const content = (
    <>
      <span
        className='chamfer-mag-fill'
        style={{
          inset: `${fillInset}px`,
          clipPath,
          WebkitClipPath: clipPath,
        }}
        aria-hidden='true'>
        <span
          className={`chamfer-mag-fill-sweep is-sweep-${sweep}`}
          onTransitionEnd={(e) => {
            if (e.propertyName === 'transform' && sweep === 'out') {
              setSweep('idle');
            }
          }}
        />
      </span>
      {drawPolyPoints && (
        <svg
          className='chamfer-mag-border-svg'
          viewBox={`0 0 ${safeW} ${safeH}`}
          width={safeW}
          height={safeH}
          fill='none'
          aria-hidden='true'>
          <polygon
            className='chamfer-mag-border-base'
            points={basePolyPoints}
            strokeWidth={baseT}
          />
          <polygon
            className='chamfer-mag-border-draw'
            points={drawPolyPoints}
            strokeWidth={drawT}
            pathLength='1000'
          />
        </svg>
      )}
      <span className='chamfer-mag-content'>
        {resolvedLabel ? (
          <span className='chamfer-mag-roll'>
            <span className='chamfer-mag-roll-line is-front'>{resolvedLabel}</span>
            <span className='chamfer-mag-roll-line is-back' aria-hidden='true'>
              {resolvedLabel}
            </span>
          </span>
        ) : (
          children
        )}
        {showArrow && (
          <span
            className={`chamfer-mag-arrow${isInternalLink ? ' is-internal' : ''}`}
            aria-hidden='true'>
            {isInternalLink ? '→' : '↗'}
          </span>
        )}
      </span>
    </>
  );

  const rootClass = `chamfer-mag-btn is-${variant}${
    size === 'sm' ? ' is-sm' : ''
  }${active ? ' is-active' : ''}${
    fullWidth ? ' is-full' : ''
  }${className ? ` ${className}` : ''}`;

  const wrapperMargin = {};
  const buttonStyle = {};
  Object.entries(style || {}).forEach(([k, v]) => {
    if (k.startsWith('margin')) {
      wrapperMargin[k] = v;
    } else {
      buttonStyle[k] = v;
    }
  });

  const commonStyle = {
    '--cm-accent': `var(--theme-accent, ${accentColor})`,
    ...buttonStyle,
  };

  const motionProps = {
    ref: wrapRef,
    onMouseMove: handleMove,
    onMouseEnter: handleEnter,
    onMouseLeave: handleLeave,
    style: {
      x: springX,
      y: springY,
      display: fullWidth ? 'block' : 'inline-block',
      width: fullWidth ? '100%' : 'auto',
      ...wrapperMargin,
    },
  };

  return (
    <motion.div {...motionProps}>
      {href ? (
        <a
          ref={btnRef}
          href={href}
          target={isHttpExternal ? '_blank' : undefined}
          rel={isHttpExternal ? 'noopener noreferrer' : undefined}
          className={rootClass}
          style={commonStyle}
          data-cursor-label={cursorLabel || undefined}
          onFocus={handleEnter}
          onBlur={handleBlur}>
          {content}
        </a>
      ) : (
        <button
          ref={btnRef}
          type={type}
          onClick={onClick}
          className={rootClass}
          style={commonStyle}
          data-cursor-label={cursorLabel || undefined}
          onFocus={handleEnter}
          onBlur={handleBlur}>
          {content}
        </button>
      )}
    </motion.div>
  );
}

export function MagneticElement({ children, strength = 0.26 }) {
  const ref = useRef(null);
  const x = useMotionValue(0);
  const y = useMotionValue(0);

  const springX = useSpring(x, { stiffness: 320, damping: 22 });
  const springY = useSpring(y, { stiffness: 320, damping: 22 });

  const handleMove = (e) => {
    if (
      typeof window !== 'undefined' &&
      !window.matchMedia('(hover: hover) and (pointer: fine)').matches
    ) {
      return;
    }
    if (!ref.current) return;
    const rect = ref.current.getBoundingClientRect();
    const centerX = rect.left + rect.width / 2;
    const centerY = rect.top + rect.height / 2;
    x.set((e.clientX - centerX) * strength);
    y.set((e.clientY - centerY) * strength);
  };

  const handleLeave = () => {
    x.set(0);
    y.set(0);
  };

  return (
    <motion.div
      ref={ref}
      onMouseMove={handleMove}
      onMouseLeave={handleLeave}
      style={{ x: springX, y: springY, display: 'inline-block' }}>
      {children}
    </motion.div>
  );
}

/**
 * INTERACTIVE BUTTON (NO SHADOWS + ROLLING-SLOT TEXT)
 */
export function InteractiveButton({
  children,
  onClick,
  type = 'button',
  className = '',
  style = {},
}) {
  const [hovered, setHovered] = useState(false);

  return (
    <motion.button
      type={type}
      onClick={onClick}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
      whileHover={{ y: -1 }}
      whileTap={{ scale: 0.98, y: 0 }}
      transition={{ duration: 0.18, ease: EDITORIAL_EASE }}
      className={className}
      style={style}>
      <RollingText hovered={hovered}>{children}</RollingText>
    </motion.button>
  );
}

/**
 * MOTION LAYOUT CARD
 */
export function MotionCard({ children, layoutId, className = '', style = {} }) {
  return (
    <motion.article
      layout
      layoutId={layoutId}
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: 12 }}
      transition={{ duration: 0.45, ease: EDITORIAL_EASE }}
      className={className}
      style={style}>
      {children}
    </motion.article>
  );
}

/**
 * KINETIC BROKEN-LINE STATEMENT WITH MAGNETIC WORD HOVER ("Signal. over. noise.")
 */
function MagneticStatementWord({ text, isAccent, accentColor }) {
  const wordRef = useRef(null);
  const [hovered, setHovered] = useState(false);
  const x = useMotionValue(0);
  const y = useMotionValue(0);

  const springX = useSpring(x, { stiffness: 260, damping: 20 });
  const springY = useSpring(y, { stiffness: 260, damping: 20 });

  const handleMove = (e) => {
    if (!wordRef.current) return;
    const rect = wordRef.current.getBoundingClientRect();
    x.set((e.clientX - (rect.left + rect.width / 2)) * 0.14);
    y.set((e.clientY - (rect.top + rect.height / 2)) * 0.18);
  };

  const handleLeave = () => {
    setHovered(false);
    x.set(0);
    y.set(0);
  };

  return (
    <motion.div
      ref={wordRef}
      onMouseEnter={() => setHovered(true)}
      onMouseMove={handleMove}
      onMouseLeave={handleLeave}
      style={{
        x: springX,
        y: springY,
        display: 'inline-block',
        cursor: 'default',
      }}>
      <div
        className='kinetic-word'
        style={{
          fontSize: 'clamp(3.2rem, 8.5vw, 7.2rem)',
          fontWeight: 700,
          lineHeight: 0.94,
          letterSpacing: hovered ? '-0.02em' : '-0.045em',
          color:
            hovered || isAccent
              ? `var(--theme-accent, ${accentColor})`
              : 'var(--theme-ink, #121212)',
          fontStyle: isAccent || hovered ? 'italic' : 'normal',
          fontFamily:
            isAccent || hovered
              ? "'Instrument Serif', Georgia, serif"
              : "'Plus Jakarta Sans', sans-serif",
          transition: 'letter-spacing 0.35s ease, color 0.25s ease',
        }}>
        {text}
      </div>
    </motion.div>
  );
}

export function KineticStatement({
  lines = [],
  accentIndex = 1,
  accentColor = '#D94E28',
}) {
  const wrapRef = useRef(null);
  const linesKey = Array.isArray(lines) ? lines.join('|') : '';

  useEffect(() => {
    if (!wrapRef.current) return;
    const ctx = gsap.context(() => {
      const items = wrapRef.current.querySelectorAll('.kinetic-word');
      if (items.length === 0) return;
      gsap.fromTo(
        items,
        { yPercent: 112, skewY: 2.5, opacity: 0 },
        {
          yPercent: 0,
          skewY: 0,
          opacity: 1,
          duration: 0.9,
          ease: 'expo.out',
          stagger: 0.14,
          scrollTrigger: {
            trigger: wrapRef.current,
            start: 'top 80%',
            once: true,
          },
        },
      );
    }, wrapRef);

    return () => ctx.revert();
  }, [linesKey]);
  return (
    <div
      ref={wrapRef}
      style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
      {lines.map((line, idx) => (
        <div
          key={idx}
          style={{ overflow: 'hidden', paddingBottom: '8px' }}>
          <MagneticStatementWord
            text={line}
            isAccent={idx === accentIndex}
            accentColor={accentColor}
          />
        </div>
      ))}
    </div>
  );
}

/**
 * CLIP-PATH + SCALE MEDIA / BLUEPRINT REVEAL
 */
export function ClipRevealFrame({ children, enableScroll = true, style = {} }) {
  const frameRef = useRef(null);
  const innerRef = useRef(null);

  useEffect(() => {
    if (!frameRef.current || !innerRef.current) return;
    const ctx = gsap.context(() => {
      const triggerCfg = enableScroll
        ? {
            scrollTrigger: {
              trigger: frameRef.current,
              start: 'top 85%',
              once: true,
            },
          }
        : {};

      gsap.fromTo(
        frameRef.current,
        { clipPath: 'inset(100% 0% 0% 0%)' },
        {
          clipPath: 'inset(0% 0% 0% 0%)',
          duration: 1.05,
          ease: 'power4.out',
          ...triggerCfg,
        },
      );

      gsap.fromTo(
        innerRef.current,
        { scale: 1.14 },
        {
          scale: 1.0,
          duration: 1.2,
          ease: 'power4.out',
          ...triggerCfg,
        },
      );
    }, frameRef);

    return () => ctx.revert();
  }, [enableScroll]);

  return (
    <div
      ref={frameRef}
      style={{
        overflow: 'hidden',
        clipPath: 'inset(100% 0% 0% 0%)',
        ...style,
      }}>
      <div
        ref={innerRef}
        style={{
          width: '100%',
          height: '100%',
          transition: 'transform 0.45s cubic-bezier(0.16, 1, 0.3, 1)',
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.transform = 'scale(1.03)';
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.transform = 'scale(1.0)';
        }}>
        {children}
      </div>
    </div>
  );
}

const CRED_PREVIEW_ASPECT = 1.555;

function calcCredPreviewSize() {
  if (typeof window === 'undefined') return { w: 392, h: 252 };
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  const maxByWidth = Math.min(520, vw * 0.32, Math.max(220, vw - 32));
  const maxByHeight = vh * 0.62 * CRED_PREVIEW_ASPECT;
  const w = Math.max(220, Math.round(Math.min(maxByWidth, maxByHeight)));
  const h = Math.round(w / CRED_PREVIEW_ASPECT);
  return { w, h };
}

function CredentialVisual({
  item,
  idx,
  activeAccent,
  isActive = true,
  isBroken = false,
  onImgError,
  compact = false,
  showSummary = true,
}) {
  const imgUrl = String(item.image_url || '').trim();
  const hasValidImg = Boolean(imgUrl) && !isBroken;
  const indexLabel = item.index || String(idx + 1).padStart(2, '0');

  if (hasValidImg) {
    return (
      <div
        style={{
          position: 'relative',
          width: '100%',
          height: '100%',
          padding: compact ? '10px' : '14px',
          backgroundColor: '#10100F',
          backgroundImage:
            'radial-gradient(circle at 20% 0%, #242321 0%, #10100F 72%)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}>
        <motion.img
          src={imgUrl}
          alt={item.title || 'Credential'}
          loading='lazy'
          onError={onImgError}
          animate={{ scale: isActive ? 1 : 1.07 }}
          transition={{ duration: 0.72, ease: [0.22, 1, 0.36, 1] }}
          style={{
            maxWidth: '100%',
            maxHeight: '100%',
            width: '100%',
            height: '100%',
            objectFit: 'contain',
            display: 'block',
          }}
        />
      </div>
    );
  }

  return (
    <div
      className='cred-specimen-card'
      style={{
        position: 'relative',
        width: '100%',
        height: '100%',
        padding: compact ? '14px' : '22px',
        backgroundColor: '#121210',
        backgroundImage: `radial-gradient(circle at 86% 12%, color-mix(in srgb, ${activeAccent} 24%, transparent) 0%, transparent 48%), repeating-linear-gradient(0deg, rgba(255,255,255,0.03) 0px, rgba(255,255,255,0.03) 1px, transparent 1px, transparent 28px)`,
        color: '#F4F2EC',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        gap: compact ? '8px' : '10px',
      }}>
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          gap: '8px',
          fontFamily: '"JetBrains Mono", monospace',
          fontSize: compact ? '9px' : '10px',
          letterSpacing: '0.12em',
          color: 'rgba(244,242,236,0.68)',
        }}>
        <span
          style={{
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap',
          }}>
          {`${item.category || 'CREDENTIAL'} // ${indexLabel}`}
        </span>
        <span style={{ flexShrink: 0 }}>{item.year || '2026'}</span>
      </div>

      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          gap: compact ? '5px' : '8px',
          minWidth: 0,
        }}>
        <span
          style={{
            fontFamily: '"JetBrains Mono", monospace',
            fontSize: compact ? '9px' : '10px',
            letterSpacing: '0.1em',
            color: activeAccent,
            textTransform: 'uppercase',
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap',
          }}>
          {item.issuer || 'VERIFIED ISSUER'}
        </span>
        <div
          style={{
            fontSize: compact ? '15px' : '19px',
            lineHeight: 1.18,
            fontWeight: 600,
            letterSpacing: '-0.02em',
            color: '#FAF9F5',
            display: '-webkit-box',
            WebkitLineClamp: 2,
            WebkitBoxOrient: 'vertical',
            overflow: 'hidden',
          }}>
          {item.title}
        </div>
        {showSummary && item.summary && (
          <div
            style={{
              fontSize: compact ? '10.5px' : '11.5px',
              lineHeight: 1.45,
              color: 'rgba(244,242,236,0.62)',
              display: '-webkit-box',
              WebkitLineClamp: 2,
              WebkitBoxOrient: 'vertical',
              overflow: 'hidden',
            }}>
            {item.summary}
          </div>
        )}
      </div>

      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          borderTop: '1px solid rgba(255,255,255,0.12)',
          paddingTop: compact ? '8px' : '10px',
          paddingRight: compact ? '66px' : '82px',
          fontFamily: '"JetBrains Mono", monospace',
          fontSize: compact ? '9px' : '10px',
          letterSpacing: '0.09em',
          color: 'rgba(244,242,236,0.72)',
          whiteSpace: 'nowrap',
          overflow: 'hidden',
          textOverflow: 'ellipsis',
        }}>
        <span>{item.metric || 'VERIFIED RECORD'}</span>
      </div>
    </div>
  );
}

/**
 * AWWWARDS-GRADE CREDENTIAL INDEX LIST + ROLLING FLOATING PREVIEW REEL
 * Desktop/Pointer: rolling preview mengikuti kursor & velocity tilt.
 * Touch/Tablet/Mobile: tap-to-expand accordion yang proporsional.
 */
export function CredentialListShowcase({
  items = [],
  accentColor = '#D94E28',
}) {
  const [mounted, setMounted] = useState(false);
  const [canHover, setCanHover] = useState(true);
  const [reducedMotion, setReducedMotion] = useState(false);
  const [previewSize, setPreviewSize] = useState({ w: 392, h: 252 });
  const [hoveredIdx, setHoveredIdx] = useState(null);
  const [lastIdx, setLastIdx] = useState(0);
  const [isOpen, setIsOpen] = useState(false);
  const [expandedIdx, setExpandedIdx] = useState(null);
  const [brokenImgs, setBrokenImgs] = useState({});

  const rawX = useMotionValue(0);
  const rawY = useMotionValue(0);
  const smoothX = useSpring(rawX, { stiffness: 260, damping: 28, mass: 0.55 });
  const smoothY = useSpring(rawY, { stiffness: 260, damping: 28, mass: 0.55 });
  const smoothVelX = useVelocity(smoothX);
  const tiltRotate = useTransform(smoothVelX, [-1600, 0, 1600], [-6, 0, 6]);
  const rootRef = useRef(null);
  const pointerRef = useRef({ x: 0, y: 0, hasPos: false });
  const inputModeRef = useRef('pointer');
  const isOpenRef = useRef(false);
  const hoveredIdxRef = useRef(null);
  const itemsLenRef = useRef(items?.length || 0);
  const syncRafRef = useRef(null);

  useEffect(() => {
    itemsLenRef.current = items?.length || 0;
  }, [items?.length]);

  useEffect(() => {
    setMounted(true);
    if (typeof window === 'undefined') return undefined;

    const mqHover = window.matchMedia
      ? window.matchMedia('(hover: hover) and (pointer: fine)')
      : null;
    const mqMotion = window.matchMedia
      ? window.matchMedia('(prefers-reduced-motion: reduce)')
      : null;

    let orientTimer = null;

    const syncViewport = () => {
      const next = calcCredPreviewSize();
      setPreviewSize((prev) =>
        prev.w === next.w && prev.h === next.h ? prev : next,
      );
      if (mqHover) {
        const hoverCapable = mqHover.matches;
        setCanHover(hoverCapable);
        if (!hoverCapable) {
          isOpenRef.current = false;
          hoveredIdxRef.current = null;
          setIsOpen(false);
          setHoveredIdx(null);
          setIsOpen(false);
          setHoveredIdx(null);
        } else {
          setExpandedIdx(null);
        }
      }
      if (mqMotion) {
        setReducedMotion(mqMotion.matches);
      }
    };

    const onOrientationChange = () => {
      isOpenRef.current = false;
      hoveredIdxRef.current = null;
      setIsOpen(false);
      setHoveredIdx(null);
      setIsOpen(false);
      setHoveredIdx(null);
      syncViewport();
      if (orientTimer) window.clearTimeout(orientTimer);
      orientTimer = window.setTimeout(syncViewport, 120);
    };

    syncViewport();
    window.addEventListener('resize', syncViewport, { passive: true });
    window.addEventListener('orientationchange', onOrientationChange, {
      passive: true,
    });
    mqHover?.addEventListener?.('change', syncViewport);
    mqMotion?.addEventListener?.('change', syncViewport);

    return () => {
      if (orientTimer) window.clearTimeout(orientTimer);
      window.removeEventListener('resize', syncViewport);
      window.removeEventListener('orientationchange', onOrientationChange);
      mqHover?.removeEventListener?.('change', syncViewport);
      mqMotion?.removeEventListener?.('change', syncViewport);
    };
  }, []);

  const calcPos = useCallback(
    (clientX, clientY) => {
      const vw = typeof window !== 'undefined' ? window.innerWidth : 1280;
      const vh = typeof window !== 'undefined' ? window.innerHeight : 800;
      const padX = Math.max(12, Math.min(24, vw * 0.02));
      const padTop = vh < 500 ? 12 : 68;
      const padBottom = vh < 500 ? 12 : 20;
      const offsetX = vw < 1100 ? 22 : 36;

      let x = clientX + offsetX;
      if (x + previewSize.w + padX > vw) {
        x = clientX - previewSize.w - offsetX;
      }
      x = Math.min(
        Math.max(padX, x),
        Math.max(padX, vw - previewSize.w - padX),
      );

      const y = Math.min(
        Math.max(padTop, clientY - previewSize.h / 2),
        Math.max(padTop, vh - previewSize.h - padBottom),
      );
      return { x, y };
    },
    [previewSize.w, previewSize.h],
  );

  const jumpTo = useCallback(
    (x, y) => {
      if (rawX.jump) rawX.jump(x);
      else rawX.set(x);
      if (rawY.jump) rawY.jump(y);
      else rawY.set(y);
      if (smoothX.jump) smoothX.jump(x);
      else smoothX.set(x);
      if (smoothY.jump) smoothY.jump(y);
      else smoothY.set(y);
    },
    [rawX, rawY, smoothX, smoothY],
  );

  const openPreviewAt = useCallback(
    (idx, clientX, clientY, mode = 'pointer') => {
      const { x, y } = calcPos(clientX, clientY);
      inputModeRef.current = mode;

      if (!isOpenRef.current) {
        jumpTo(x, y);
        isOpenRef.current = true;
        setIsOpen(true);
      } else {
        rawX.set(x);
        rawY.set(y);
      }

      if (hoveredIdxRef.current !== idx) {
        hoveredIdxRef.current = idx;
        setLastIdx(idx);
        setHoveredIdx(idx);
      }
    },
    [calcPos, jumpTo, rawX, rawY],
  );

  const closePreview = useCallback(() => {
    if (!isOpenRef.current && hoveredIdxRef.current === null) return;
    isOpenRef.current = false;
    hoveredIdxRef.current = null;
    setIsOpen(false);
    setHoveredIdx(null);
  }, []);

  const syncUnderPointer = useCallback(() => {
    if (!canHover || typeof document === 'undefined' || !rootRef.current)
      return;

    // Mode fokus keyboard: tetap ikuti baris aktif sampai keluar viewport
    if (inputModeRef.current === 'focus') {
      const focused = document.activeElement;
      if (
        focused &&
        rootRef.current.contains(focused) &&
        focused.hasAttribute?.('data-cred-idx')
      ) {
        const rect = focused.getBoundingClientRect();
        const vh = window.innerHeight || 800;
        if (rect.bottom < 0 || rect.top > vh) {
          closePreview();
          return;
        }
        const nextIdx = Number(focused.getAttribute('data-cred-idx'));
        if (
          Number.isInteger(nextIdx) &&
          nextIdx >= 0 &&
          nextIdx < itemsLenRef.current
        ) {
          openPreviewAt(
            nextIdx,
            Math.min(
              rect.right - previewSize.w - 48,
              rect.left + rect.width * 0.52,
            ),
            rect.top + rect.height / 2,
            'focus',
          );
          return;
        }
      }
      closePreview();
      return;
    }

    if (!pointerRef.current.hasPos) return;
    const { x, y } = pointerRef.current;
    if (x < 0 || y < 0 || x >= window.innerWidth || y >= window.innerHeight) {
      closePreview();
      return;
    }

    const hit = document.elementFromPoint(x, y);
    if (!hit || !rootRef.current.contains(hit)) {
      closePreview();
      return;
    }

    const hitRow = hit.closest?.('[data-cred-idx]');
    if (!hitRow || !rootRef.current.contains(hitRow)) {
      // Masih berada tepat di border 1px root — tahan state agar tidak kedip
      return;
    }

    const nextIdx = Number(hitRow.getAttribute('data-cred-idx'));
    if (
      !Number.isInteger(nextIdx) ||
      nextIdx < 0 ||
      nextIdx >= itemsLenRef.current
    ) {
      closePreview();
      return;
    }

    openPreviewAt(nextIdx, x, y, 'pointer');
  }, [canHover, closePreview, openPreviewAt, previewSize.w]);

  useEffect(() => {
    if (!canHover || typeof window === 'undefined') return undefined;

    const onPointerMove = (e) => {
      pointerRef.current = { x: e.clientX, y: e.clientY, hasPos: true };
      inputModeRef.current = 'pointer';
    };

    const onScroll = () => {
      if (syncRafRef.current !== null) return;
      syncRafRef.current = window.requestAnimationFrame(() => {
        syncRafRef.current = null;
        syncUnderPointer();
      });
    };

    window.addEventListener('mousemove', onPointerMove, { passive: true });
    window.addEventListener('scroll', onScroll, {
      passive: true,
      capture: true,
    });
    window.addEventListener('blur', closePreview);

    return () => {
      if (syncRafRef.current !== null) {
        window.cancelAnimationFrame(syncRafRef.current);
        syncRafRef.current = null;
      }
      window.removeEventListener('mousemove', onPointerMove);
      window.removeEventListener('scroll', onScroll, { capture: true });
      window.removeEventListener('blur', closePreview);
    };
  }, [canHover, closePreview, syncUnderPointer]);

  const handleRowEnter = useCallback(
    (idx, e) => {
      if (!canHover) return;
      pointerRef.current = { x: e.clientX, y: e.clientY, hasPos: true };
      openPreviewAt(idx, e.clientX, e.clientY, 'pointer');
    },
    [canHover, openPreviewAt],
  );

  const handleListMove = useCallback(
    (e) => {
      if (!canHover) return;
      pointerRef.current = { x: e.clientX, y: e.clientY, hasPos: true };
      inputModeRef.current = 'pointer';
      if (!isOpenRef.current) return;
      const { x, y } = calcPos(e.clientX, e.clientY);
      rawX.set(x);
      rawY.set(y);
    },
    [canHover, calcPos, rawX, rawY],
  );

  const handleListLeave = useCallback(() => {
    closePreview();
  }, [closePreview]);

  const handleRowFocus = useCallback(
    (idx, e) => {
      if (!canHover) return;
      const rect = e.currentTarget.getBoundingClientRect();
      openPreviewAt(
        idx,
        Math.min(
          rect.right - previewSize.w - 48,
          rect.left + rect.width * 0.52,
        ),
        rect.top + rect.height / 2,
        'focus',
      );
    },
    [canHover, openPreviewAt, previewSize.w],
  );

  const handleRowBlur = useCallback(
    (e) => {
      if (e.relatedTarget && rootRef.current?.contains(e.relatedTarget)) return;
      closePreview();
    },
    [closePreview],
  );

  const markBroken = useCallback((key) => {
    setBrokenImgs((prev) => (prev[key] ? prev : { ...prev, [key]: true }));
  }, []);

  if (!items || items.length === 0) return null;

  const safeIdx = Math.min(Math.max(0, lastIdx), items.length - 1);
  const currentCounter = `${String(safeIdx + 1).padStart(2, '0')} / ${String(
    items.length,
  ).padStart(2, '0')}`;
  const activeAccent = `var(--theme-accent, ${accentColor})`;
  const isCompactPreview = previewSize.w < 340;
  const showPreviewSummary = previewSize.h >= 210;
  const previewCut = isCompactPreview ? 12 : 16;
  const previewSvgSz = previewCut + 14;
  const previewBevelTl = `M ${previewCut + 12} 0.9 L ${previewCut + 0.35} 0.9 L 0.9 ${previewCut + 0.35} L 0.9 ${previewCut + 12}`;
  const previewBevelBr = `M 2 ${previewSvgSz - 0.9} L ${previewSvgSz - previewCut - 0.35} ${previewSvgSz - 0.9} L ${previewSvgSz - 0.9} ${previewSvgSz - previewCut - 0.35} L ${previewSvgSz - 0.9} 2`;
  const accCut = 12;
  const accSvgSz = accCut + 14;
  const accBevelTl = `M ${accCut + 12} 0.9 L ${accCut + 0.35} 0.9 L 0.9 ${accCut + 0.35} L 0.9 ${accCut + 12}`;
  const accBevelBr = `M 2 ${accSvgSz - 0.9} L ${accSvgSz - accCut - 0.35} ${accSvgSz - 0.9} L ${accSvgSz - 0.9} ${accSvgSz - accCut - 0.35} L ${accSvgSz - 0.9} 2`;

  const floatingPreview = (
    <motion.div
      aria-hidden='true'
      style={{
        position: 'fixed',
        top: 0,
        left: 0,
        width: `${previewSize.w}px`,
        height: `${previewSize.h}px`,
        x: smoothX,
        y: smoothY,
        rotate: reducedMotion ? 0 : tiltRotate,
        pointerEvents: 'none',
        zIndex: 70,
        transformOrigin: 'center center',
        willChange: 'transform, opacity, clip-path',
      }}
      initial={false}
      animate={{
        opacity: isOpen ? 1 : 0,
        scale: isOpen ? 1 : 0.88,
        clipPath: isOpen ? 'inset(0% 0% 0% 0%)' : 'inset(12% 0% 12% 0%)',
      }}
      transition={{
        duration: reducedMotion ? 0.01 : 0.34,
        ease: [0.22, 1, 0.36, 1],
      }}>
      <div
        className='proj-cf cred-preview-chamfer'
        style={{
          '--pc-cut': `${previewCut}px`,
          '--pc-b': '1.25px',
          '--pc-border-color': 'rgba(255, 255, 255, 0.24)',
          '--pc-bg': '#111110',
          width: '100%',
          height: '100%',
        }}>
      <div
        className='proj-cf-in cred-preview-frame'
        style={{
          position: 'relative',
          width: '100%',
          height: '100%',
          overflow: 'hidden',
          backgroundColor: '#111110',
        }}>
        <motion.div
          animate={{ y: -safeIdx * previewSize.h }}
          transition={{
            duration: reducedMotion ? 0.01 : 0.56,
            ease: [0.76, 0, 0.24, 1],
          }}
          style={{
            width: '100%',
            display: 'flex',
            flexDirection: 'column',
            willChange: 'transform',
          }}>
          {items.map((item, idx) => {
            const key = item.id || `cred-slide-${idx}`;
            return (
              <div
                key={key}
                style={{
                  width: '100%',
                  height: `${previewSize.h}px`,
                  flexShrink: 0,
                  position: 'relative',
                  overflow: 'hidden',
                }}>
                <CredentialVisual
                  item={item}
                  idx={idx}
                  activeAccent={activeAccent}
                  isActive={idx === safeIdx}
                  isBroken={Boolean(brokenImgs[key])}
                  onImgError={() => markBroken(key)}
                  compact={isCompactPreview}
                  showSummary={showPreviewSummary}
                />
              </div>
            );
          })}
        </motion.div>

        <svg
          className='cred-bevel-svg is-tl'
          width={previewSvgSz}
          height={previewSvgSz}
          viewBox={`0 0 ${previewSvgSz} ${previewSvgSz}`}
          fill='none'
          aria-hidden='true'>
          <path d={previewBevelTl} stroke={activeAccent} strokeWidth='1.75' strokeLinecap='square' />
        </svg>
        <svg
          className='cred-bevel-svg is-br'
          width={previewSvgSz}
          height={previewSvgSz}
          viewBox={`0 0 ${previewSvgSz} ${previewSvgSz}`}
          fill='none'
          aria-hidden='true'>
          <path d={previewBevelBr} stroke={activeAccent} strokeWidth='1.75' strokeLinecap='square' />
        </svg>

        <div
          className='proj-cf cred-badge-chamfer'
          style={{
            position: 'absolute',
            right: isCompactPreview ? '14px' : '18px',
            bottom: isCompactPreview ? '12px' : '14px',
            '--pc-cut': '6px',
            '--pc-b': '1px',
            '--pc-border-color': 'rgba(255,255,255,0.22)',
            '--pc-bg': 'rgba(17,17,16,0.88)',
          }}>
          <div
            className='proj-cf-in'
            style={{
              padding: isCompactPreview ? '4px 8px' : '5px 10px',
              backdropFilter: 'blur(8px)',
              fontFamily: '"JetBrains Mono", monospace',
              fontSize: isCompactPreview ? '9px' : '10px',
              letterSpacing: '0.1em',
              color: '#F4F2EC',
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
            }}>
            <span
              style={{
                width: '5px',
                height: '5px',
                borderRadius: '0px',
                backgroundColor: activeAccent,
                display: 'inline-block',
              }}
            />
            <span>{currentCounter}</span>
          </div>
        </div>
      </div>
      </div>
    </motion.div>
  );

  return (
    <div
      className='cred-index-root'
      ref={rootRef}
      onMouseMove={handleListMove}
      onMouseLeave={handleListLeave}
      style={{
        position: 'relative',
        width: '100%',
        borderTop: '1px solid var(--theme-border, #D6D3C9)',
      }}>
      {items.map((item, idx) => {
        const key = item.id || `cred-row-${idx}`;
        const isHovered = canHover && hoveredIdx === idx;
        const isExpanded = !canHover && expandedIdx === idx;
        const isActiveRow = isHovered || isExpanded;
        const isDimmed = canHover && hoveredIdx !== null && hoveredIdx !== idx;
        const rawUrl = String(item.verify_url || '').trim();
        const hasLink = rawUrl.length > 0 && rawUrl !== '#';
        const isExternal = /^https?:\/\//i.test(rawUrl);
        const indexLabel = item.index || String(idx + 1).padStart(2, '0');

        const rowInner = (
          <>
            <motion.span
              aria-hidden='true'
              initial={false}
              animate={{ scaleX: isActiveRow ? 1 : 0 }}
              transition={{
                duration: reducedMotion ? 0.01 : 0.42,
                ease: [0.22, 1, 0.36, 1],
              }}
              style={{
                position: 'absolute',
                left: 0,
                right: 0,
                bottom: '-1px',
                height: '2px',
                backgroundColor: activeAccent,
                transformOrigin: 'left center',
                pointerEvents: 'none',
              }}
            />

            <span
              className='cred-index-num'
              style={{
                fontFamily: '"JetBrains Mono", monospace',
                fontSize: '12px',
                letterSpacing: '0.08em',
                color: isActiveRow
                  ? activeAccent
                  : 'var(--theme-muted, #6E6A61)',
                transition: 'color 0.25s ease',
              }}>
              {indexLabel}
            </span>

            <motion.div
              animate={{ x: isHovered && !reducedMotion ? 12 : 0 }}
              transition={{ duration: 0.36, ease: [0.22, 1, 0.36, 1] }}
              style={{
                minWidth: 0,
                display: 'flex',
                flexDirection: 'column',
                gap: '4px',
              }}>
              <span
                className='cred-index-title'
                style={{
                  color: 'var(--theme-ink, #121212)',
                  fontWeight: 500,
                  lineHeight: 1.2,
                  letterSpacing: '-0.025em',
                }}>
                {item.title}
              </span>
              {item.metric && (
                <span
                  style={{
                    fontFamily: '"JetBrains Mono", monospace',
                    fontSize: '10px',
                    letterSpacing: '0.09em',
                    color: isActiveRow
                      ? activeAccent
                      : 'var(--theme-muted, #6E6A61)',
                    textTransform: 'uppercase',
                    transition: 'color 0.25s ease',
                  }}>
                  {item.metric}
                </span>
              )}
            </motion.div>

            <motion.span
              className='cred-index-issuer'
              animate={{ x: isHovered && !reducedMotion ? -6 : 0 }}
              transition={{ duration: 0.36, ease: [0.22, 1, 0.36, 1] }}
              style={{
                fontFamily: '"JetBrains Mono", monospace',
                fontSize: '11px',
                letterSpacing: '0.06em',
                color: 'var(--theme-ink, #121212)',
                opacity: 0.82,
                minWidth: 0,
              }}>
              {item.issuer}
            </motion.span>

            <span
              className='cred-index-meta'
              style={{
                fontFamily: '"JetBrains Mono", monospace',
                fontSize: '11px',
                letterSpacing: '0.08em',
                color: 'var(--theme-muted, #6E6A61)',
                textAlign: 'right',
                whiteSpace: 'nowrap',
              }}>
              {item.year}
            </span>

            <motion.span
              className='cred-index-arrow'
              animate={{
                x: isHovered && !reducedMotion ? 4 : 0,
                y: isHovered && isExternal && !reducedMotion ? -4 : 0,
              }}
              transition={{ duration: 0.28, ease: [0.22, 1, 0.36, 1] }}
              style={{
                fontFamily: '"JetBrains Mono", monospace',
                fontSize: canHover ? '16px' : '18px',
                textAlign: 'right',
                color: isActiveRow
                  ? activeAccent
                  : 'var(--theme-muted, #6E6A61)',
                opacity: canHover && !hasLink ? 0.25 : 1,
                transition: 'color 0.25s ease',
              }}>
              {canHover ? (isExternal ? '↗' : '→') : isExpanded ? '−' : '+'}
            </motion.span>
          </>
        );

        if (!canHover) {
          return (
            <div
              key={key}
              className='cred-index-item'>
              <button
                type='button'
                aria-expanded={isExpanded}
                className={`cred-index-row cred-index-btn${
                  isExpanded ? ' is-expanded' : ''
                }`}
                onClick={() =>
                  setExpandedIdx((prev) => (prev === idx ? null : idx))
                }>
                {rowInner}
              </button>

              <AnimatePresence initial={false}>
                {isExpanded && (
                  <motion.div
                    className='cred-accordion-panel'
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{
                      duration: reducedMotion ? 0.01 : 0.38,
                      ease: [0.22, 1, 0.36, 1],
                    }}
                    style={{ overflow: 'hidden' }}>
                    <div className='cred-accordion-grid'>
                      <div className='proj-cf cred-accordion-chamfer'>
                        <div className='proj-cf-in cred-accordion-visual'>
                          <CredentialVisual
                            item={item}
                            idx={idx}
                            activeAccent={activeAccent}
                            isActive={true}
                            isBroken={Boolean(brokenImgs[key])}
                            onImgError={() => markBroken(key)}
                            compact={true}
                            showSummary={false}
                          />
                          <svg
                            className='cred-bevel-svg is-tl'
                            width={accSvgSz}
                            height={accSvgSz}
                            viewBox={`0 0 ${accSvgSz} ${accSvgSz}`}
                            fill='none'
                            aria-hidden='true'>
                            <path d={accBevelTl} stroke={activeAccent} strokeWidth='1.6' strokeLinecap='square' />
                          </svg>
                          <svg
                            className='cred-bevel-svg is-br'
                            width={accSvgSz}
                            height={accSvgSz}
                            viewBox={`0 0 ${accSvgSz} ${accSvgSz}`}
                            fill='none'
                            aria-hidden='true'>
                            <path d={accBevelBr} stroke={activeAccent} strokeWidth='1.6' strokeLinecap='square' />
                          </svg>
                        </div>
                      </div>

                      <div className='cred-accordion-body'>
                        <div className='cred-accordion-meta'>
                          <span>{item.category || 'CREDENTIAL'}</span>
                          <span>{item.year}</span>
                        </div>
                        {item.summary && (
                          <p className='cred-accordion-summary'>
                            {item.summary}
                          </p>
                        )}
                        {hasLink && (
                          <a
                            href={rawUrl}
                            target={isExternal ? '_blank' : undefined}
                            rel={isExternal ? 'noopener noreferrer' : undefined}
                            className='cred-accordion-cta'
                            style={{ color: activeAccent }}>
                            {isExternal ? 'VERIFY ↗' : 'PROFILE →'}
                          </a>
                        )}
                      </div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          );
        }

        const commonProps = {
          className: 'cred-index-row',
          'data-cursor': hasLink ? 'OPEN' : 'VIEW',
          'data-cred-idx': idx,
          onMouseEnter: (e) => handleRowEnter(idx, e),
          onFocus: (e) => handleRowFocus(idx, e),
          onBlur: handleRowBlur,
          style: {
            opacity: isDimmed ? 0.32 : 1,
            transition: 'opacity 0.28s ease',
          },
        };

        return hasLink ? (
          <a
            key={key}
            href={rawUrl}
            target={isExternal ? '_blank' : undefined}
            rel={isExternal ? 'noopener noreferrer' : undefined}
            {...commonProps}>
            {rowInner}
          </a>
        ) : (
          <div
            key={key}
            tabIndex={0}
            {...commonProps}>
            {rowInner}
          </div>
        );
      })}

      {mounted && typeof document !== 'undefined' && canHover
        ? createPortal(floatingPreview, document.body)
        : null}
    </div>
  );
}

const HERO_CIRCUIT_LANDSCAPE_TRACES = [
  {
    id: 'l-top-left',
    d: 'M 0 96 H 138 L 176 134 H 286 L 314 106 H 410',
    startDraw: 800,
    pulseDir: 1,
    pulseStart: 40,
  },
  {
    id: 'l-top-right-a',
    d: 'M 1440 120 H 1260 L 1218 162 H 1110 L 1072 124 H 960',
    startDraw: 760,
    pulseDir: -1,
    pulseStart: -120,
  },
  {
    id: 'l-top-right-b',
    d: 'M 1440 144 H 1272 L 1228 188 H 1126',
    startDraw: 860,
    pulseDir: -1,
    pulseStart: 80,
  },
  {
    id: 'l-left-trunk',
    d: 'M 54 0 V 218 L 96 260 V 456 L 138 498 H 320',
    startDraw: 780,
    pulseDir: 1,
    pulseStart: -60,
  },
  {
    id: 'l-right-trunk',
    d: 'M 1396 0 V 256 L 1346 306 V 488 L 1288 546 H 1090',
    startDraw: 820,
    pulseDir: 1,
    pulseStart: 100,
  },
  {
    id: 'l-mid-bus',
    d: 'M 0 546 H 260 L 296 510 H 520 L 552 542 H 848 L 882 508 H 1140 L 1180 548 H 1440',
    startDraw: 700,
    pulseDir: 1,
    pulseStart: -20,
  },
  {
    id: 'l-bot-left',
    d: 'M 192 760 V 646 L 236 602 H 496 L 528 634 H 660',
    startDraw: 840,
    pulseDir: -1,
    pulseStart: 60,
  },
  {
    id: 'l-bot-right',
    d: 'M 1244 760 V 628 L 1200 584 H 980 L 948 616 H 820',
    startDraw: 840,
    pulseDir: 1,
    pulseStart: -80,
  },
];

const HERO_CIRCUIT_LANDSCAPE_NODES = [
  { cx: 410, cy: 106, r: 4, at: 0.25 },
  { cx: 960, cy: 124, r: 4.5, at: 0.2 },
  { cx: 1126, cy: 188, r: 3.5, at: 0.35 },
  { cx: 320, cy: 498, r: 4.5, at: 0.48 },
  { cx: 1090, cy: 546, r: 4.5, at: 0.5 },
  { cx: 520, cy: 510, r: 3.5, at: 0.42 },
  { cx: 882, cy: 508, r: 3.5, at: 0.58 },
  { cx: 660, cy: 634, r: 4, at: 0.72 },
  { cx: 820, cy: 616, r: 4, at: 0.76 },
];

const HERO_CIRCUIT_PORTRAIT_TRACES = [
  {
    id: 'p-top-left',
    d: 'M 0 64 H 96 L 122 90 H 214',
    startDraw: 780,
    pulseDir: 1,
    pulseStart: 20,
  },
  {
    id: 'p-top-right',
    d: 'M 386 0 V 134 L 356 164 V 252',
    startDraw: 820,
    pulseDir: -1,
    pulseStart: -40,
  },
  {
    id: 'p-left-edge',
    d: 'M 28 0 V 274 L 54 300 V 454 L 30 478 V 680',
    startDraw: 740,
    pulseDir: 1,
    pulseStart: -20,
  },
  {
    id: 'p-right-edge',
    d: 'M 404 196 V 426 L 378 452 V 618 L 404 644 V 820',
    startDraw: 780,
    pulseDir: -1,
    pulseStart: 60,
  },
  {
    id: 'p-mid-bus',
    d: 'M 0 518 H 116 L 142 492 H 294 L 320 518 H 430',
    startDraw: 720,
    pulseDir: 1,
    pulseStart: 0,
  },
  {
    id: 'p-bot-branch',
    d: 'M 118 820 V 718 L 152 684 H 286 L 318 716 V 768',
    startDraw: 840,
    pulseDir: -1,
    pulseStart: 40,
  },
];

const HERO_CIRCUIT_PORTRAIT_NODES = [
  { cx: 214, cy: 90, r: 3.5, at: 0.2 },
  { cx: 356, cy: 252, r: 3.5, at: 0.3 },
  { cx: 30, cy: 680, r: 4, at: 0.56 },
  { cx: 142, cy: 492, r: 3.5, at: 0.45 },
  { cx: 294, cy: 492, r: 3.5, at: 0.52 },
  { cx: 318, cy: 768, r: 4, at: 0.72 },
];

/**
 * ARCHITECTURAL PCB CIRCUIT OVERLAY (SCROLL-SCRUBBED)
 * Dua viewBox terpisah (landscape & portrait) via CSS agar presisi di semua device & orientasi.
 */
export function HeroCircuitOverlay({ accentColor = '#D94E28' }) {
  const overlayRef = useRef(null);
  const lastKeyRef = useRef('');
  const [geom, setGeom] = useState(null);
  const resolvedAccent = `var(--theme-accent, ${accentColor})`;

  useLayoutEffect(() => {
    const el = overlayRef.current;
    if (!el || typeof window === 'undefined') return undefined;

    const host = el.closest('[data-hero-circuit-host]') || el.parentElement;
    if (!host) return undefined;

    const r1 = (n) => Math.round(n * 10) / 10;
    const cl = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
    let rafId = 0;

    const findPortalOuter = () => {
      const heroSection = host.parentElement;
      const next = heroSection ? heroSection.nextElementSibling : null;
      return (
        (next && next.querySelector && next.querySelector('.portal-circuit-outer')) ||
        document.querySelector('.portal-circuit-outer')
      );
    };

    const measure = () => {
      const hRect = el.getBoundingClientRect();
      const W = r1(hRect.width);
      const H = r1(hRect.height);
      if (W < 10 || H < 10) return;

      const isPort = window.matchMedia('(orientation: portrait)').matches;
      const portalEl = findPortalOuter();
      const pRect = portalEl ? portalEl.getBoundingClientRect() : null;
      const pW = pRect && pRect.width > 0 ? pRect.width : W;
      const pH = pRect && pRect.height > 0 ? pRect.height : window.innerHeight;
      const pOffX = pRect ? pRect.left - hRect.left : 0;

      // Exact coordinate projection matching PortalCircuitLayer preserveAspectRatio="xMidYMid slice"
      const vbW = isPort ? 430 : 1440;
      const vbH = 900;
      const pScale = Math.max(pW / vbW, pH / vbH);
      const pDrawX = pOffX + (pW - vbW * pScale) * 0.5;
      const vxL = isPort ? 68 : 190;
      const vxR = isPort ? 362 : 1250;
      const botL = r1(pDrawX + vxL * pScale);
      const botR = r1(pDrawX + vxR * pScale);

      const key = `${W}|${H}|${botL}|${botR}|${isPort ? 1 : 0}`;
      if (key === lastKeyRef.current) return;
      lastKeyRef.current = key;

      const botDropL = r1(cl(H * 0.14, 22, 92));
      const botDropR = r1(cl(H * 0.17, 26, 110));
      const jogCap = isPort ? Math.min(52, W * 0.08) : Math.min(128, W * 0.085);
      const jogL = r1(cl(jogCap, 0, Math.max(0, Math.min(botL - 14, H - botDropL - 28))));
      const jogR = r1(cl(jogCap, 0, Math.max(0, Math.min(W - botR - 14, H - botDropR - 28))));
      const topLX = r1(botL - jogL);
      const topRX = r1(botR + jogR);
      const bendLY = r1(H - botDropL - jogL);
      const bendRY = r1(H - botDropR - jogR);
      const botEndY = r1(H + 2);

      const traces = [
        {
          id: 'h-trunk-l',
          d: `M ${topLX} 0 V ${bendLY} L ${botL} ${r1(H - botDropL)} V ${botEndY}`,
          startDraw: 640,
          pulseDir: 1,
          pulseStart: 120,
        },
        {
          id: 'h-trunk-r',
          d: `M ${topRX} 0 V ${bendRY} L ${botR} ${r1(H - botDropR)} V ${botEndY}`,
          startDraw: 640,
          pulseDir: 1,
          pulseStart: -60,
        },
      ];
      const nodes = [];

      const tlY = r1(cl(H * 0.16, 26, 94));
      const tlStep = r1(cl(H * 0.055, 10, 30));
      const tlKneeX = r1(cl(topLX + (isPort ? 18 : 54), 16, W * 0.24));
      const tlEndX = r1(Math.min(W * 0.34, tlKneeX + tlStep + (isPort ? 44 : 138)));
      if (tlEndX > tlKneeX + tlStep + 8) {
        traces.push({
          id: 'h-top-l',
          d: `M 0 ${tlY} H ${tlKneeX} L ${r1(tlKneeX + tlStep)} ${r1(tlY + tlStep)} H ${tlEndX}`,
          startDraw: 780,
          pulseDir: 1,
          pulseStart: 40,
        });
        nodes.push({ cx: tlEndX, cy: r1(tlY + tlStep), r: isPort ? 3.2 : 3.8, at: 0.24 });
      }

      const trY = r1(cl(H * 0.2, 34, 118));
      const trStep = r1(cl(H * 0.055, 10, 30));
      const trKneeX = r1(cl(topRX - (isPort ? 18 : 54), W * 0.76, W - 16));
      const trEndX = r1(Math.max(W * 0.66, trKneeX - trStep - (isPort ? 44 : 138)));
      if (trKneeX - trStep - 8 > trEndX) {
        traces.push({
          id: 'h-top-r',
          d: `M ${W} ${trY} H ${trKneeX} L ${r1(trKneeX - trStep)} ${r1(trY + trStep)} H ${trEndX}`,
          startDraw: 780,
          pulseDir: -1,
          pulseStart: -80,
        });
        nodes.push({ cx: trEndX, cy: r1(trY + trStep), r: isPort ? 3.2 : 3.8, at: 0.28 });
      }

      const sideLY = r1(cl(H * 0.56, tlY + 34, bendLY - 12));
      const sideRY = r1(cl(H * 0.52, trY + 34, bendRY - 12));
      if (topLX >= 20 && sideLY > tlY + 24 && sideLY < bendLY - 6) {
        traces.push({
          id: 'h-side-l',
          d: `M 0 ${sideLY} H ${topLX}`,
          startDraw: 760,
          pulseDir: 1,
          pulseStart: -20,
        });
        nodes.push({ cx: topLX, cy: sideLY, r: isPort ? 2.6 : 3.2, at: 0.44 });
      }
      if (W - topRX >= 20 && sideRY > trY + 24 && sideRY < bendRY - 6) {
        traces.push({
          id: 'h-side-r',
          d: `M ${W} ${sideRY} H ${topRX}`,
          startDraw: 760,
          pulseDir: -1,
          pulseStart: 20,
        });
        nodes.push({ cx: topRX, cy: sideRY, r: isPort ? 2.6 : 3.2, at: 0.46 });
      }

      const tapLY = r1(H - Math.max(10, botDropL * 0.45));
      const tapRY = r1(H - Math.max(10, botDropR * 0.48));
      const fStepL = r1(cl(H * 0.06, 10, 34));
      const fStepR = r1(cl(H * 0.06, 10, 34));
      const fEndL = r1(Math.min(W * 0.36, botL + fStepL + (isPort ? 48 : 150)));
      const fEndR = r1(Math.max(W * 0.64, botR - fStepR - (isPort ? 48 : 150)));
      if (fEndL > botL + fStepL + 10) {
        traces.push({
          id: 'h-feed-l',
          d: `M ${botL} ${tapLY} L ${r1(botL + fStepL)} ${r1(tapLY - fStepL)} H ${fEndL}`,
          startDraw: 820,
          pulseDir: 1,
          pulseStart: -40,
        });
        nodes.push({ cx: botL, cy: tapLY, r: isPort ? 2.6 : 3.0, at: 0.52 });
        nodes.push({ cx: fEndL, cy: r1(tapLY - fStepL), r: isPort ? 3.4 : 4.0, at: 0.68 });
      }
      if (botR - fStepR - 10 > fEndR) {
        traces.push({
          id: 'h-feed-r',
          d: `M ${botR} ${tapRY} L ${r1(botR - fStepR)} ${r1(tapRY - fStepR)} H ${fEndR}`,
          startDraw: 820,
          pulseDir: -1,
          pulseStart: 60,
        });
        nodes.push({ cx: botR, cy: tapRY, r: isPort ? 2.6 : 3.0, at: 0.55 });
        nodes.push({ cx: fEndR, cy: r1(tapRY - fStepR), r: isPort ? 3.4 : 4.0, at: 0.72 });
      }

      setGeom({ w: W, h: H, traces, nodes });
    };

    const sched = () => {
      if (rafId) cancelAnimationFrame(rafId);
      rafId = requestAnimationFrame(measure);
    };

    measure();
    const t1 = window.setTimeout(sched, 160);
    const t2 = window.setTimeout(sched, 480);

    let ro = null;
    if (typeof ResizeObserver !== 'undefined') {
      ro = new ResizeObserver(sched);
      ro.observe(el);
      ro.observe(host);
      const portalEl = findPortalOuter();
      if (portalEl) ro.observe(portalEl);
    }

    const mqPort = window.matchMedia('(orientation: portrait)');
    mqPort.addEventListener?.('change', sched);
    window.addEventListener('resize', sched, { passive: true });
    window.addEventListener('orientationchange', sched, { passive: true });

    return () => {
      if (rafId) cancelAnimationFrame(rafId);
      window.clearTimeout(t1);
      window.clearTimeout(t2);
      if (ro) ro.disconnect();
      mqPort.removeEventListener?.('change', sched);
      window.removeEventListener('resize', sched);
      window.removeEventListener('orientationchange', sched);
    };
  }, []);

  useEffect(() => {
    const el = overlayRef.current;
    if (!el || !geom || typeof window === 'undefined') return undefined;

    const host = el.closest('[data-hero-circuit-host]') || el.parentElement;
    if (!host) return undefined;

    const prefersReduced = window.matchMedia?.(
      '(prefers-reduced-motion: reduce)',
    ).matches;

    const ctx = gsap.context(() => {
      const draws = el.querySelectorAll('.hero-circuit-draw');
      const pulses = el.querySelectorAll('.hero-circuit-pulse');
      const nodes = el.querySelectorAll('.hero-circuit-node');

      if (prefersReduced) {
        gsap.set(draws, { strokeDashoffset: 320, opacity: 0.28 });
        gsap.set(pulses, { strokeDashoffset: -180, opacity: 0.45 });
        gsap.set(nodes, { scale: 1, opacity: 0.55 });
        return;
      }

      const tl = gsap.timeline({
        scrollTrigger: {
          trigger: host,
          start: 'top top',
          end: 'bottom top',
          scrub: 0.55,
          invalidateOnRefresh: true,
        },
      });

      draws.forEach((path, i) => {
        const startOffset = Number(path.getAttribute('data-start-draw')) || 800;
        tl.fromTo(
          path,
          { strokeDashoffset: startOffset },
          { strokeDashoffset: 0, duration: 1, ease: 'none' },
          (i % 4) * 0.04,
        );
      });

      pulses.forEach((path, i) => {
        const dir = Number(path.getAttribute('data-pulse-dir')) || 1;
        const startOffset = Number(path.getAttribute('data-pulse-start')) || 0;
        const endOffset = startOffset - dir * 920;
        tl.fromTo(
          path,
          { strokeDashoffset: startOffset },
          { strokeDashoffset: endOffset, duration: 1.05, ease: 'none' },
          (i % 3) * 0.03,
        );
      });

      nodes.forEach((node) => {
        const at = Number(node.getAttribute('data-at')) || 0.3;
        tl.fromTo(
          node,
          { scale: 0.72, opacity: 0.38 },
          {
            scale: 1.18,
            opacity: 1,
            duration: 0.24,
            ease: 'power2.out',
          },
          Math.min(0.82, Math.max(0.05, at - 0.14)),
        );
      });
    }, el);

    scheduleScrollTriggerRefresh(180);

    return () => {
      ctx.revert();
    };
  }, [geom]);

  const strokeBase = 1.1;

  return (
    <div
      ref={overlayRef}
      className='hero-circuit-overlay'
      aria-hidden='true'>
      {geom && (
        <svg
          className='hero-circuit-svg'
          viewBox={`0 0 ${geom.w} ${geom.h}`}
          width={geom.w}
          height={geom.h}
          fill='none'
          aria-hidden='true'>
          {geom.traces.map((t) => (
            <g key={t.id}>
              <path
                className='hero-circuit-rail'
                d={t.d}
                stroke='var(--theme-ink, #121212)'
                strokeWidth={strokeBase}
                strokeLinecap='square'
                strokeLinejoin='round'
                vectorEffect='non-scaling-stroke'
              />
              <path
                className='hero-circuit-draw'
                d={t.d}
                pathLength='1000'
                strokeDasharray='1000'
                strokeDashoffset={t.startDraw}
                data-start-draw={t.startDraw}
                stroke='var(--theme-ink, #121212)'
                strokeWidth={strokeBase + 0.35}
                strokeLinecap='square'
                strokeLinejoin='round'
                vectorEffect='non-scaling-stroke'
              />
              <path
                className='hero-circuit-pulse'
                d={t.d}
                pathLength='1000'
                strokeDasharray='105 895'
                strokeDashoffset={t.pulseStart}
                data-pulse-dir={t.pulseDir}
                data-pulse-start={t.pulseStart}
                stroke={resolvedAccent}
                strokeWidth={strokeBase + 1.05}
                strokeLinecap='round'
                strokeLinejoin='round'
                vectorEffect='non-scaling-stroke'
              />
            </g>
          ))}
          {geom.nodes.map((n, idx) => (
            <g key={`hc-node-${idx}`}>
              <circle
                cx={n.cx}
                cy={n.cy}
                r={n.r + 3.4}
                stroke='var(--theme-ink, #121212)'
                strokeWidth={0.95}
                strokeOpacity='0.22'
                vectorEffect='non-scaling-stroke'
                fill='var(--theme-bg, #F4F3EF)'
              />
              <circle
                className='hero-circuit-node'
                cx={n.cx}
                cy={n.cy}
                r={n.r}
                data-at={n.at}
                fill={resolvedAccent}
                style={{
                  transformBox: 'fill-box',
                  transformOrigin: 'center',
                }}
              />
            </g>
          ))}
        </svg>
      )}
    </div>
  );
}



/**
 * CONTINUOUS FULL-PAGE PCB CIRCUIT OVERLAY (for /projects and sub-pages)
 * Single unbroken SVG spanning Header -> Filters -> Grid -> Credentials.
 */
export function PageCircuitOverlay({ accentColor = '#D94E28' }) {
  const overlayRef = useRef(null);
  const lastKeyRef = useRef('');
  const [geom, setGeom] = useState(null);
  const resolvedAccent = `var(--theme-accent, ${accentColor})`;

  useLayoutEffect(() => {
    const el = overlayRef.current;
    if (!el || typeof window === 'undefined') return undefined;

    const host = el.closest('[data-page-circuit-host]') || el.parentElement;
    if (!host) return undefined;

    const r1 = (n) => Math.round(n * 10) / 10;
    const cl = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
    let rafId = 0;
    let mutTimer = 0;

    const measure = () => {
      const hRect = host.getBoundingClientRect();
      const W = r1(hRect.width);
      const H = r1(Math.max(host.scrollHeight || 0, hRect.height));
      if (W < 10 || H < 10) return;

      const isPort = window.matchMedia('(orientation: portrait)').matches;
      const credEl = host.querySelector('#credentials');
      let credY = -1;
      if (credEl) {
        const cr = credEl.getBoundingClientRect();
        if (cr.height > 8) {
          credY = r1(cr.top - hRect.top);
        }
      }

      const key = `${W}|${H}|${credY}|${isPort ? 1 : 0}`;
      if (key === lastKeyRef.current) return;
      lastKeyRef.current = key;

      // Align vertical trunks harmoniously outside CONTAINER_STYLE (max 1160px)
      const innerMax = Math.min(W, 1160);
      const innerPad = cl(W * 0.03, 16, 36);
      const cLeft = (W - innerMax) * 0.5 + innerPad;
      const hasWideGutter = cLeft >= 68;

      const topLX = r1(hasWideGutter ? cLeft * 0.36 : isPort ? 7 : 12);
      const topRX = r1(W - topLX);
      const trunkLX = r1(hasWideGutter ? cLeft * 0.62 : isPort ? 12 : 20);
      const trunkRX = r1(W - trunkLX);
      const jogDX = r1(Math.max(0, trunkLX - topLX));

      const heroBendTop = r1(cl(Math.min(H * 0.12, 160), 56, 168));
      const heroBendBot = r1(heroBendTop + jogDX);
      const endY = r1(H + 2);

      // Build continuous unbroken trunks from y=0 straight through y=H
      const hasMidJog = H > 960 && hasWideGutter;
      const midJogTop = r1(credY > 420 && credY < H - 180 ? credY - 96 : H * 0.56);
      const midJogDX = r1(Math.min(18, Math.max(8, (cLeft - trunkLX) * 0.32)));
      const midInnerLX = r1(trunkLX + midJogDX);
      const midInnerRX = r1(W - midInnerLX);
      const midReturnTop = r1(Math.min(H - 110, midJogTop + Math.min(260, H * 0.2)));

      let dLeft = `M ${topLX} 0`;
      let dRight = `M ${topRX} 0`;
      if (jogDX >= 3 && heroBendBot < H - 60) {
        dLeft += ` V ${heroBendTop} L ${trunkLX} ${heroBendBot}`;
        dRight += ` V ${heroBendTop} L ${trunkRX} ${heroBendBot}`;
      } else {
        dLeft = `M ${trunkLX} 0`;
        dRight = `M ${trunkRX} 0`;
      }
      if (hasMidJog && midJogTop > heroBendBot + 80 && midReturnTop > midJogTop + 80) {
        dLeft += ` V ${midJogTop} L ${midInnerLX} ${r1(midJogTop + midJogDX)} V ${midReturnTop} L ${trunkLX} ${r1(midReturnTop + midJogDX)}`;
        dRight += ` V ${midJogTop} L ${midInnerRX} ${r1(midJogTop + midJogDX)} V ${midReturnTop} L ${trunkRX} ${r1(midReturnTop + midJogDX)}`;
      }
      dLeft += ` V ${endY}`;
      dRight += ` V ${endY}`;

      const pulseDash = cl(Math.round(92 * (1000 / Math.max(H, 680))), 26, 105);
      const pulseGap = 1000 - pulseDash;

      const traces = [
        {
          id: 'p-trunk-l',
          d: dLeft,
          startDraw: 260,
          pulseDir: 1,
          pulseStart: 120,
          dash: `${pulseDash} ${pulseGap}`,
        },
        {
          id: 'p-trunk-r',
          d: dRight,
          startDraw: 260,
          pulseDir: 1,
          pulseStart: -80,
          dash: `${pulseDash} ${pulseGap}`,
        },
      ];
      const nodes = [];

      // Header ambient PCB branches (echo Home's hero circuit)
      const tlY = r1(cl(Math.min(H * 0.08, 84), 34, 88));
      const tlStep = r1(isPort ? 16 : 26);
      const tlKneeX = r1(cl(topLX + (isPort ? 22 : 58), 22, W * 0.24));
      const tlEndX = r1(Math.min(W * 0.32, tlKneeX + tlStep + (isPort ? 36 : 120)));
      if (tlEndX > tlKneeX + tlStep + 8) {
        traces.push({
          id: 'p-top-l',
          d: `M 0 ${tlY} H ${tlKneeX} L ${r1(tlKneeX + tlStep)} ${r1(tlY + tlStep)} H ${tlEndX}`,
          startDraw: 520,
          pulseDir: 1,
          pulseStart: 40,
          dash: '110 890',
        });
        nodes.push({ cx: tlEndX, cy: r1(tlY + tlStep), r: isPort ? 3.0 : 3.6, at: 0.14 });
      }

      const trY = r1(cl(Math.min(H * 0.1, 106), 44, 110));
      const trStep = r1(isPort ? 16 : 26);
      const trKneeX = r1(cl(topRX - (isPort ? 22 : 58), W * 0.76, W - 22));
      const trEndX = r1(Math.max(W * 0.66, trKneeX - trStep - (isPort ? 36 : 140)));
      if (trKneeX - trStep - 8 > trEndX) {
        traces.push({
          id: 'p-top-r',
          d: `M ${W} ${trY} H ${trKneeX} L ${r1(trKneeX - trStep)} ${r1(trY + trStep)} H ${trEndX}`,
          startDraw: 520,
          pulseDir: -1,
          pulseStart: -60,
          dash: '110 890',
        });
        nodes.push({ cx: trEndX, cy: r1(trY + trStep), r: isPort ? 3.0 : 3.6, at: 0.18 });
      }

      // Header mid side taps connecting viewport edges directly into trunks
      const sideTapLY = r1(cl(heroBendBot + 24, 96, H - 140));
      const sideTapRY = r1(cl(heroBendBot + 64, 128, H - 120));
      if (trunkLX >= 18) {
        traces.push({
          id: 'p-side-l',
          d: `M 0 ${sideTapLY} H ${trunkLX}`,
          startDraw: 580,
          pulseDir: 1,
          pulseStart: -20,
          dash: '140 860',
        });
        nodes.push({ cx: trunkLX, cy: sideTapLY, r: isPort ? 2.5 : 3.1, at: 0.24 });
      }
      if (W - trunkRX >= 18) {
        traces.push({
          id: 'p-side-r',
          d: `M ${W} ${sideTapRY} H ${trunkRX}`,
          startDraw: 580,
          pulseDir: -1,
          pulseStart: 20,
          dash: '140 860',
        });
        nodes.push({ cx: trunkRX, cy: sideTapRY, r: isPort ? 2.5 : 3.1, at: 0.28 });
      }

      // Subtle periodic junction nodes along the continuous trunks
      [0.34, 0.56, 0.78].forEach((ratio, idx) => {
        const ny = r1(H * ratio);
        if (ny <= heroBendBot + 80 || ny >= H - 90) return;
        const onMidL =
          hasMidJog && ny >= midJogTop + midJogDX && ny <= midReturnTop;
        const onMidR =
          hasMidJog && ny >= midJogTop + midJogDX && ny <= midReturnTop;
        const lx = onMidL ? midInnerLX : trunkLX;
        const rx = onMidR ? midInnerRX : trunkRX;
        if (credY > 0 && Math.abs(ny - credY) < 90) return;
        nodes.push({
          cx: idx % 2 === 0 ? lx : rx,
          cy: ny,
          r: isPort ? 2.6 : 3.3,
          at: ratio,
        });
        if (hasWideGutter) {
          const edgeX = idx % 2 === 0 ? 0 : W;
          const tX = idx % 2 === 0 ? lx : rx;
          traces.push({
            id: `p-rib-${idx}`,
            d: `M ${edgeX} ${ny} H ${tX}`,
            startDraw: 640,
            pulseDir: idx % 2 === 0 ? 1 : -1,
            pulseStart: idx * 30 - 30,
            dash: '140 860',
          });
        }
      });

      // Synchronized junction taps locked to #credentials divider position
      if (credY > 180 && credY < H - 80) {
        const cStep = r1(isPort ? 12 : 22);
        const reach = r1(hasWideGutter ? Math.min(82, cLeft - trunkLX + 34) : isPort ? 18 : 34);
        const credFrac = cl(credY / Math.max(1, H), 0.12, 0.88);
        traces.push({
          id: 'p-cred-l',
          d: `M ${trunkLX} ${r1(credY + cStep)} L ${r1(trunkLX + cStep)} ${credY} H ${r1(trunkLX + reach)}`,
          startDraw: 620,
          pulseDir: 1,
          pulseStart: -40,
          dash: '130 870',
        });
        traces.push({
          id: 'p-cred-r',
          d: `M ${trunkRX} ${r1(credY + cStep)} L ${r1(trunkRX - cStep)} ${credY} H ${r1(trunkRX - reach)}`,
          startDraw: 620,
          pulseDir: -1,
          pulseStart: 40,
          dash: '130 870',
        });
        nodes.push({ cx: trunkLX, cy: r1(credY + cStep), r: isPort ? 2.6 : 3.2, at: credFrac });
        nodes.push({ cx: r1(trunkLX + reach), cy: credY, r: isPort ? 3.2 : 3.9, at: cl(credFrac + 0.06, 0.15, 0.92) });
        nodes.push({ cx: trunkRX, cy: r1(credY + cStep), r: isPort ? 2.6 : 3.2, at: credFrac });
        nodes.push({ cx: r1(trunkRX - reach), cy: credY, r: isPort ? 3.2 : 3.9, at: cl(credFrac + 0.06, 0.15, 0.92) });
      }

      // Bottom termination taps
      const fStep = r1(isPort ? 16 : 28);
      const fBaseY = r1(H - cl(Math.min(H * 0.05, 58), 28, 60));
      const fEndL = r1(Math.min(W * 0.34, trunkLX + fStep + (isPort ? 44 : 130)));
      const fEndR = r1(Math.max(W * 0.66, trunkRX - fStep - (isPort ? 44 : 130)));
      if (fBaseY > heroBendBot + 60 && fEndL > trunkLX + fStep + 10) {
        traces.push({
          id: 'p-foot-l',
          d: `M ${trunkLX} ${fBaseY} L ${r1(trunkLX + fStep)} ${r1(fBaseY - fStep)} H ${fEndL}`,
          startDraw: 660,
          pulseDir: 1,
          pulseStart: -30,
          dash: '120 880',
        });
        nodes.push({ cx: trunkLX, cy: fBaseY, r: isPort ? 2.6 : 3.1, at: 0.84 });
        nodes.push({ cx: fEndL, cy: r1(fBaseY - fStep), r: isPort ? 3.2 : 3.8, at: 0.92 });
      }
      if (fBaseY > heroBendBot + 60 && trunkRX - fStep - 10 > fEndR) {
        traces.push({
          id: 'p-foot-r',
          d: `M ${trunkRX} ${fBaseY} L ${r1(trunkRX - fStep)} ${r1(fBaseY - fStep)} H ${fEndR}`,
          startDraw: 660,
          pulseDir: -1,
          pulseStart: 50,
          dash: '120 880',
        });
        nodes.push({ cx: trunkRX, cy: fBaseY, r: isPort ? 2.6 : 3.1, at: 0.84 });
        nodes.push({ cx: fEndR, cy: r1(fBaseY - fStep), r: isPort ? 3.2 : 3.8, at: 0.92 });
      }

      setGeom({ w: W, h: H, traces, nodes });
    };

    const sched = () => {
      if (rafId) cancelAnimationFrame(rafId);
      rafId = requestAnimationFrame(measure);
    };
    const schedMut = () => {
      if (mutTimer) window.clearTimeout(mutTimer);
      mutTimer = window.setTimeout(sched, 110);
    };

    measure();
    const t1 = window.setTimeout(sched, 180);
    const t2 = window.setTimeout(sched, 540);

    let ro = null;
    if (typeof ResizeObserver !== 'undefined') {
      ro = new ResizeObserver(sched);
      ro.observe(host);
    }

    let mo = null;
    if (typeof MutationObserver !== 'undefined') {
      mo = new MutationObserver(schedMut);
      mo.observe(host, { childList: true, subtree: true });
    }

    const mqPort = window.matchMedia('(orientation: portrait)');
    mqPort.addEventListener?.('change', sched);
    window.addEventListener('resize', sched, { passive: true });
    window.addEventListener('orientationchange', sched, { passive: true });

    return () => {
      if (rafId) cancelAnimationFrame(rafId);
      if (mutTimer) window.clearTimeout(mutTimer);
      window.clearTimeout(t1);
      window.clearTimeout(t2);
      if (ro) ro.disconnect();
      if (mo) mo.disconnect();
      mqPort.removeEventListener?.('change', sched);
      window.removeEventListener('resize', sched);
      window.removeEventListener('orientationchange', sched);
    };
  }, []);

  useEffect(() => {
    const el = overlayRef.current;
    if (!el || !geom || typeof window === 'undefined') return undefined;

    const host = el.closest('[data-page-circuit-host]') || el.parentElement;
    if (!host) return undefined;

    const prefersReduced = window.matchMedia?.(
      '(prefers-reduced-motion: reduce)',
    ).matches;

    const ctx = gsap.context(() => {
      const draws = el.querySelectorAll('.hero-circuit-draw');
      const pulses = el.querySelectorAll('.hero-circuit-pulse');
      const nodes = el.querySelectorAll('.page-circuit-node-core');

      if (prefersReduced) {
        gsap.set(draws, { strokeDashoffset: 160, opacity: 0.28 });
        gsap.set(pulses, { strokeDashoffset: -180, opacity: 0.45 });
        gsap.set(nodes, { opacity: 0.92 });
        return;
      }

      const tl = gsap.timeline({
        scrollTrigger: {
          trigger: host,
          start: 'top top',
          end: () =>
            host.scrollHeight > window.innerHeight + 40
              ? 'bottom bottom'
              : 'bottom top',
          scrub: 0.55,
          invalidateOnRefresh: true,
        },
      });

      draws.forEach((path, i) => {
        const startOffset = Number(path.getAttribute('data-start-draw')) || 520;
        tl.fromTo(
          path,
          { strokeDashoffset: startOffset },
          { strokeDashoffset: 0, duration: 1, ease: 'none' },
          (i % 4) * 0.03,
        );
      });

      pulses.forEach((path, i) => {
        const dir = Number(path.getAttribute('data-pulse-dir')) || 1;
        const startOffset = Number(path.getAttribute('data-pulse-start')) || 0;
        const endOffset = startOffset - dir * 920;
        tl.fromTo(
          path,
          { strokeDashoffset: startOffset },
          { strokeDashoffset: endOffset, duration: 1.05, ease: 'none' },
          (i % 3) * 0.025,
        );
      });

      nodes.forEach((node) => {
        const at = Number(node.getAttribute('data-at')) || 0.3;
        const baseR = Number(node.getAttribute('data-r')) || 3.2;
        tl.fromTo(
          node,
          { attr: { r: Math.max(2.4, baseR * 0.92) }, opacity: 0.85 },
          {
            attr: { r: baseR * 1.24 },
            opacity: 1,
            duration: 0.18,
            ease: 'power2.out',
          },
          Math.min(0.84, Math.max(0.02, at - 0.1)),
        );
      });
    }, el);

    scheduleScrollTriggerRefresh(160);

    return () => {
      ctx.revert();
    };
  }, [geom]);

  const strokeBase = 1.1;

  return (
    <div
      ref={overlayRef}
      className='hero-circuit-overlay page-circuit-overlay'
      aria-hidden='true'>
      {geom && (
        <svg
          className='hero-circuit-svg'
          viewBox={`0 0 ${geom.w} ${geom.h}`}
          width={geom.w}
          height={geom.h}
          fill='none'
          aria-hidden='true'>
          {geom.traces.map((t) => (
            <g key={t.id}>
              <path
                className='hero-circuit-rail'
                d={t.d}
                stroke='var(--theme-ink, #121212)'
                strokeWidth={strokeBase}
                strokeLinecap='square'
                strokeLinejoin='round'
                vectorEffect='non-scaling-stroke'
              />
              <path
                className='hero-circuit-draw'
                d={t.d}
                pathLength='1000'
                strokeDasharray='1000'
                strokeDashoffset={t.startDraw}
                data-start-draw={t.startDraw}
                stroke='var(--theme-ink, #121212)'
                strokeWidth={strokeBase + 0.35}
                strokeLinecap='square'
                strokeLinejoin='round'
                vectorEffect='non-scaling-stroke'
              />
              <path
                className='hero-circuit-pulse'
                d={t.d}
                pathLength='1000'
                strokeDasharray={t.dash || '105 895'}
                strokeDashoffset={t.pulseStart}
                data-pulse-dir={t.pulseDir}
                data-pulse-start={t.pulseStart}
                stroke={resolvedAccent}
                strokeWidth={strokeBase + 1.05}
                strokeLinecap='round'
                strokeLinejoin='round'
                vectorEffect='non-scaling-stroke'
              />
            </g>
          ))}
          {geom.nodes.map((n, idx) => (
            <g key={`pc-node-${idx}`} className='page-circuit-node-group'>
              <circle
                className='page-circuit-pad'
                cx={n.cx}
                cy={n.cy}
                r={n.r + 3.8}
                stroke={resolvedAccent}
                strokeWidth={1.05}
                strokeOpacity='0.52'
                fill='var(--theme-bg, #F4F3EF)'
                style={{ stroke: resolvedAccent }}
              />
              <circle
                cx={n.cx}
                cy={n.cy}
                r={n.r + 2.8}
                fill={resolvedAccent}
                fillOpacity='0.24'
                style={{ fill: resolvedAccent }}
              />
              <circle
                className='page-circuit-node-halo'
                cx={n.cx}
                cy={n.cy}
                r={n.r + 1.4}
                fill='none'
                stroke={resolvedAccent}
                strokeWidth={1.2}
                style={{
                  stroke: resolvedAccent,
                  animationDelay: `${((idx * 0.43) % 2.8).toFixed(2)}s`,
                }}
              />
              <circle
                className='page-circuit-node-core'
                cx={n.cx}
                cy={n.cy}
                r={n.r}
                data-r={n.r}
                data-at={n.at}
                fill={resolvedAccent}
                style={{
                  fill: resolvedAccent,
                  opacity: 0.92,
                }}
              />
            </g>
          ))}
        </svg>
      )}
    </div>
  );
}

let __mhdScrollRefreshTimer = null;
function scheduleScrollTriggerRefresh(delay = 180) {
  if (typeof window === 'undefined') return;
  if (__mhdScrollRefreshTimer) window.clearTimeout(__mhdScrollRefreshTimer);
  __mhdScrollRefreshTimer = window.setTimeout(() => {
    __mhdScrollRefreshTimer = null;
    if (typeof ScrollTrigger !== 'undefined') {
      ScrollTrigger.refresh();
    }
  }, delay);
}

export function DeferredMount({
  children,
  delayMs = 980,
  minHeight = '0px',
  placeholderBg = 'transparent',
}) {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    if (mounted || typeof window === 'undefined') return;
    let done = false;
    let timer = null;
    let idleId = null;

    const cleanup = () => {
      window.removeEventListener('wheel', onIntent);
      window.removeEventListener('touchmove', onIntent);
      window.removeEventListener('scroll', onScroll);
      window.removeEventListener('keydown', onKeyDown);
    };

    const activate = () => {
      if (done) return;
      done = true;
      if (timer) window.clearTimeout(timer);
      if (idleId !== null && typeof window.cancelIdleCallback === 'function') {
        window.cancelIdleCallback(idleId);
      }
      cleanup();
      setMounted(true);
      scheduleScrollTriggerRefresh(220);
    };

    const onIntent = () => activate();
    const onScroll = () => {
      if (window.scrollY > 24) activate();
    };
    const onKeyDown = (e) => {
      if (
        e.key === 'ArrowDown' ||
        e.key === 'PageDown' ||
        e.key === ' ' ||
        e.key === 'End'
      ) {
        activate();
      }
    };

    window.addEventListener('wheel', onIntent, { passive: true });
    window.addEventListener('touchmove', onIntent, { passive: true });
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('keydown', onKeyDown, { passive: true });

    timer = window.setTimeout(() => {
      if (typeof window.requestIdleCallback === 'function') {
        idleId = window.requestIdleCallback(activate, { timeout: 300 });
      } else {
        activate();
      }
    }, delayMs);

    return () => {
      done = true;
      if (timer) window.clearTimeout(timer);
      if (idleId !== null && typeof window.cancelIdleCallback === 'function') {
        window.cancelIdleCallback(idleId);
      }
      cleanup();
    };
  }, [mounted, delayMs]);

  if (mounted) {
    return children;
  }

  return (
    <div
      aria-hidden='true'
      style={{
        minHeight,
        width: '100%',
        backgroundColor: placeholderBg,
      }}
    />
  );
}
