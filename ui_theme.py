"""
Tema visual ObraLab 3D y Accesible para Streamlit (Archivo Completo).

Incluye:
- Paleta oficial ObraLab (#070B12, #0A101C, #3B82F6, #F1F5F9 + acentos ámbar).
- Motor de partículas 3D a pantalla completa de laptop (3,000 partículas + 150 estrellas)
  con personaje constructor SIN rostro en movimiento activo (flotación, giro 3D y saludo
  continuo), morfosis en Torre BIM con Grúa y Esfera Geodésica Normativa al hacer scroll.
- Controles de accesibilidad para adultos mayores (A+ Letra y Calma).
- Secciones editoriales limpias sin cajas pesadas sobre el fondo 3D.
- Animación de flujo ramificado con alineación 1:1 exacta (curvas neón + esferas
  de energía viajando entre nodos) 100 % fluida y sin errores de renderizado Markdown.
"""

from __future__ import annotations

import streamlit as st
import streamlit.components.v1 as components


def _clean_html(raw: str) -> str:
    """Elimina indentaciones y líneas vacías para que st.markdown nunca genere bloques <pre><code>."""
    return "".join(line.strip() for line in raw.splitlines() if line.strip())


OBRALAB_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:ital,wght@0,400;0,700;1,400&family=JetBrains+Mono:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --bg-void: #070B12;
    --bg-surface: rgba(10, 16, 28, 0.86);
    --bg-surface-alt: rgba(13, 21, 38, 0.90);
    --bg-elevated: #0F172A;
    --bg-sidebar: rgba(8, 13, 22, 0.97);

    --border-subtle: rgba(241, 245, 249, 0.10);
    --border-strong: rgba(241, 245, 249, 0.22);
    --border-blue: rgba(59, 130, 246, 0.56);
    --border-amber: rgba(245, 158, 11, 0.52);

    --primary-deep: #2563EB;
    --primary: #3B82F6;
    --primary-bright: #60A5FA;
    --sky-soft: #BAE6FD;
    --amber: #F59E0B;
    --gold-soft: #FDE68A;
    --emerald: #34D399;
    --rose: #FB7185;

    --text-primary: #E8EEF7;
    --text-secondary: #B9C7DA;
    --text-muted: #8FA1B8;

    --font-scale: 1;
    --radius-sm: 12px;
    --radius-md: 18px;
    --radius-lg: 24px;
    --content-max: min(96vw, 1680px);
}

html.ol-large-text,
body.ol-large-text { --font-scale: 1.15; }

/* Fondo oscuro solo en html/body; contenedores de Streamlit transparentes para dejar ver el canvas 3D */
html, body {
    background-color: var(--bg-void) !important;
    color: var(--text-primary) !important;
    font-family: 'Atkinson Hyperlegible', 'Plus Jakarta Sans', system-ui, sans-serif !important;
    -webkit-font-smoothing: antialiased;
}

.stApp,
[data-testid="stAppViewContainer"],
section[data-testid="stMain"],
[data-testid="stMain"],
[data-testid="stBottom"] {
    background: transparent !important;
    background-color: transparent !important;
    color: var(--text-primary) !important;
}

[data-testid="stHeader"] {
    background: rgba(7, 11, 18, 0.65) !important;
    backdrop-filter: blur(12px);
    z-index: 6 !important;
}

section[data-testid="stSidebar"],
[data-testid="stSidebar"] {
    background-color: var(--bg-sidebar) !important;
    border-right: 1px solid var(--border-subtle) !important;
    z-index: 8 !important;
}

/* Evita huecos visuales del iframe invisible de components.html */
[data-testid="stElementContainer"]:has(iframe[height="0"]) {
    display: none !important;
    margin: 0 !important;
    padding: 0 !important;
}

section[data-testid="stMain"] .block-container,
[data-testid="stMainBlockContainer"] {
    position: relative;
    z-index: 2;
    max-width: var(--content-max) !important;
    width: 100% !important;
    margin-left: auto !important;
    margin-right: auto !important;
    padding-top: 1.15rem !important;
    padding-left: clamp(1.5rem, 4vw, 4rem) !important;
    padding-right: clamp(1.5rem, 4vw, 4rem) !important;
    padding-bottom: 5.5rem !important;
}

/* Oculta el icono de enlace automático de Streamlit en el hero y capítulos */
.obralab-hero-section [data-testid="stHeaderActionElements"],
.ol-story-chapter [data-testid="stHeaderActionElements"],
.obralab-scroll-title a,
.ol-story-title a {
    display: none !important;
}

.stApp p, .stApp li {
    font-size: calc(1.05rem * var(--font-scale));
    line-height: 1.72;
    letter-spacing: 0.008em;
    color: var(--text-secondary);
}

.stApp label, .stApp [data-testid="stWidgetLabel"] p {
    font-size: calc(1.02rem * var(--font-scale)) !important;
    font-weight: 700 !important;
    color: var(--text-primary) !important;
}

.stApp h1, .stApp h2, .stApp h3, .stApp h4 {
    font-family: 'Plus Jakarta Sans', 'Atkinson Hyperlegible', system-ui, sans-serif;
    font-weight: 600;
    color: var(--text-primary) !important;
    letter-spacing: -0.025em;
    line-height: 1.2;
}

/* Canvas 3D fijo de fondo */
#ol-3d-canvas {
    position: fixed;
    inset: 0;
    width: 100vw;
    height: 100vh;
    z-index: 0;
    pointer-events: none;
}

#ol-3d-veil {
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    background: radial-gradient(ellipse 88% 80% at 50% 50%, rgba(7, 11, 18, 0.02) 0%, rgba(7, 11, 18, 0.34) 76%, rgba(7, 11, 18, 0.80) 100%);
}

/* Barra superior y botones de accesibilidad */
.ol-navbar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    padding: 0.65rem 1.15rem;
    border-radius: 16px;
    background: rgba(10, 16, 28, 0.80);
    backdrop-filter: blur(18px);
    border: 1px solid var(--border-subtle);
    margin-bottom: 1.15rem;
    position: relative;
    z-index: 5;
}

.ol-brand-wrap {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    text-decoration: none !important;
}

.ol-brand-badge {
    width: 34px;
    height: 34px;
    border-radius: 10px;
    background: linear-gradient(135deg, rgba(59, 130, 246, 0.28), rgba(245, 158, 11, 0.24));
    border: 1px solid rgba(59, 130, 246, 0.48);
    display: grid;
    place-items: center;
    color: #93C5FD;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 800;
    font-size: 0.9rem;
}

.ol-brand-name {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.12rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: var(--text-primary);
    line-height: 1.1;
}

.ol-brand-name span { color: var(--primary-bright); }

.ol-brand-sub {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.08em;
    color: var(--text-muted);
    margin-top: 2px;
}

.ol-nav-center {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    flex-wrap: wrap;
}

.ol-nav-link {
    padding: 0.4rem 0.9rem;
    border-radius: 999px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 0.85rem;
    font-weight: 600;
    color: var(--text-secondary) !important;
    text-decoration: none !important;
    border: 1px solid transparent;
    transition: all 0.22s ease;
}

.ol-nav-link:hover {
    color: #FFFFFF !important;
    background: rgba(59, 130, 246, 0.16);
    border-color: var(--border-blue);
}

.ol-tool-btn {
    background: rgba(15, 23, 42, 0.84);
    color: var(--text-primary);
    border: 1px solid var(--border-subtle);
    border-radius: 999px;
    padding: 0.4rem 0.85rem;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 0.84rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.25s ease;
}

.ol-tool-btn:hover {
    border-color: var(--border-blue);
    background: rgba(59, 130, 246, 0.16);
}

.ol-tool-btn.is-on {
    background: rgba(59, 130, 246, 0.28);
    border-color: var(--primary-bright);
    color: #FFFFFF;
}

.ol-bot-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.4rem 0.88rem;
    border-radius: 999px;
    border: 1px solid rgba(16, 185, 129, 0.42);
    background: rgba(16, 185, 129, 0.11);
    color: #6EE7B7 !important;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8rem;
    font-weight: 600;
    text-decoration: none !important;
    transition: all 0.22s ease;
}

.ol-bot-badge:hover {
    background: rgba(16, 185, 129, 0.22);
    transform: translateY(-1px);
}

.ol-live-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #10B981;
    box-shadow: 0 0 8px #10B981;
}

/* Portada Split a pantalla completa de laptop */
@keyframes olTitleFloat {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-7px); }
}

@keyframes olGradFlow {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

.obralab-hero-section {
    position: relative;
    min-height: 86svh;
    width: 100%;
    display: grid;
    grid-template-columns: minmax(340px, 44%) 1fr;
    align-items: center;
    gap: clamp(1.5rem, 3vw, 3.5rem);
    padding: 1.2rem 0 2rem;
}

.ol-hero-left { position: relative; z-index: 3; }

.obralab-scroll-title {
    display: inline-flex;
    align-items: baseline;
    margin: 0 0 1.2rem 0;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
    font-size: clamp(4.1rem, 7vw, 6.6rem);
    font-weight: 800;
    line-height: 1.02;
    letter-spacing: -0.04em;
    filter: drop-shadow(0 14px 32px rgba(59, 130, 246, 0.28));
    animation: olTitleFloat 5.5s ease-in-out infinite;
}

body.ol-calm .obralab-scroll-title { animation: none; }

.obralab-scroll-title .ol-ch {
    display: inline-block;
    transition: transform 0.25s ease, filter 0.25s ease;
}

.obralab-scroll-title .ol-ch:hover {
    transform: translateY(-8px) scale(1.06);
    filter: brightness(1.2);
}

.obralab-scroll-title .ol-obra {
    background: linear-gradient(120deg, #F8FAFC 0%, #DBEAFE 38%, #93C5FD 70%, #F8FAFC 100%);
    background-size: 240% 240%;
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: olGradFlow 7s ease infinite;
}

.obralab-scroll-title .ol-lab {
    background: linear-gradient(120deg, #60A5FA 0%, #38BDF8 35%, #FDE68A 68%, #3B82F6 100%);
    background-size: 260% 260%;
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: olGradFlow 6s ease infinite;
}

.ol-hero-subtitle {
    max-width: 470px;
    font-family: 'Plus Jakarta Sans', 'Atkinson Hyperlegible', sans-serif;
    font-size: calc(1.16rem * var(--font-scale));
    font-weight: 400;
    line-height: 1.62;
    color: var(--text-secondary);
    margin: 0 0 1.8rem 0;
    text-shadow: 0 2px 18px rgba(7, 11, 18, 0.96);
}

.ol-hero-subtitle strong { color: #F1F5F9; font-weight: 600; }

.ol-hero-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 0.9rem;
    margin-bottom: 1.8rem;
}

.ol-cta {
    position: relative;
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.82rem 1.45rem;
    border-radius: 14px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 0.95rem;
    font-weight: 700;
    text-decoration: none !important;
    overflow: hidden;
    transition: transform 0.25s ease, box-shadow 0.28s ease, border-color 0.25s ease, background 0.25s ease;
}

.ol-cta::after {
    content: "";
    position: absolute;
    top: 0;
    left: -120%;
    width: 85%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.28), transparent);
    transform: skewX(-22deg);
    transition: left 0.55s ease;
}

.ol-cta:hover::after { left: 140%; }

.ol-cta-primary {
    color: #FFFFFF !important;
    background: linear-gradient(135deg, #2563EB 0%, #3B82F6 55%, #0EA5E9 100%);
    border: 1px solid rgba(147, 197, 253, 0.55);
    box-shadow: 0 12px 30px -10px rgba(59, 130, 246, 0.72);
}

.ol-cta-primary:hover {
    transform: translateY(-3px) scale(1.02);
    box-shadow: 0 18px 38px -10px rgba(59, 130, 246, 0.92);
}

.ol-cta-secondary {
    color: var(--gold-soft) !important;
    background: rgba(15, 23, 42, 0.78);
    border: 1px solid rgba(245, 158, 11, 0.44);
}

.ol-cta-secondary:hover {
    transform: translateY(-3px) scale(1.02);
    background: rgba(245, 158, 11, 0.16);
    border-color: var(--amber);
}

.ol-hero-specs {
    display: flex;
    flex-wrap: wrap;
    gap: 1.4rem;
    padding-top: 1rem;
    border-top: 1px solid var(--border-subtle);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8rem;
    color: var(--text-muted);
}

.ol-hero-specs span strong { color: var(--text-primary); }

/* Capítulos alternados sin cuadros pesados: texto flotante sobre el fondo 3D */
.ol-story-chapter {
    min-height: 84svh;
    display: grid;
    grid-template-columns: 1fr 1fr;
    align-items: center;
    gap: clamp(2rem, 5vw, 5.5rem);
    padding: 4rem 0;
}

.ol-story-chapter.is-right .ol-story-card { grid-column: 2; }
.ol-story-chapter.is-left .ol-story-card { grid-column: 1; }

.ol-story-card {
    max-width: 580px;
    padding: 1.2rem 0 1.2rem clamp(1.25rem, 2.2vw, 2rem);
    border-radius: 0;
    background: radial-gradient(ellipse 95% 88% at 45% 50%, rgba(7, 11, 18, 0.62) 0%, rgba(7, 11, 18, 0.18) 65%, transparent 100%);
    border: none;
    border-left: 2px solid rgba(59, 130, 246, 0.45);
    box-shadow: none;
    transition: border-color 0.3s ease;
}

.ol-story-card.is-amber { border-left-color: rgba(245, 158, 11, 0.48); }
.ol-story-card:hover { border-left-color: var(--primary-bright); }
.ol-story-card.is-amber:hover { border-left-color: var(--amber); }

.ol-story-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    color: var(--primary-bright);
    margin-bottom: 0.8rem;
    text-shadow: 0 2px 14px rgba(7, 11, 18, 0.95);
}

.ol-story-card.is-amber .ol-story-kicker { color: var(--gold-soft); }

.ol-story-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: clamp(1.9rem, 3.1vw, 2.75rem);
    font-weight: 600;
    line-height: 1.16;
    letter-spacing: -0.03em;
    color: #F1F5F9;
    margin-bottom: 1.05rem;
    text-shadow: 0 4px 24px rgba(7, 11, 18, 0.95);
}

.ol-story-title .ol-hl-soft {
    background: linear-gradient(120deg, #93C5FD 0%, #BAE6FD 55%, #FDE68A 100%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 700;
}

.ol-story-text {
    font-size: calc(1.05rem * var(--font-scale));
    line-height: 1.74;
    color: var(--text-secondary);
    margin-bottom: 1.45rem;
    text-shadow: 0 2px 18px rgba(7, 11, 18, 0.96);
}

.ol-pillar-grid { display: flex; flex-direction: column; gap: 0.25rem; }

.ol-pillar-row {
    display: flex;
    align-items: flex-start;
    gap: 0.9rem;
    padding: 0.8rem 0.7rem;
    border-radius: 12px;
    background: transparent;
    border: none;
    border-top: 1px solid rgba(241, 245, 249, 0.08);
    font-size: calc(0.97rem * var(--font-scale));
    line-height: 1.65;
    color: var(--text-secondary);
    text-shadow: 0 2px 16px rgba(7, 11, 18, 0.95);
    transition: background-color 0.25s ease, transform 0.25s ease;
}

.ol-pillar-row:hover { background: rgba(59, 130, 246, 0.08); transform: translateX(4px); }
.ol-story-card.is-amber .ol-pillar-row:hover { background: rgba(245, 158, 11, 0.08); }
.ol-pillar-row strong { color: var(--text-primary); }

.ol-pillar-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.76rem;
    font-weight: 600;
    color: var(--gold-soft);
    padding-top: 3px;
    min-width: 28px;
}

/* Tablas, contenedores, métricas y botones nativos de Streamlit */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--bg-surface) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: var(--radius-md) !important;
    backdrop-filter: blur(12px);
}

[data-testid="stDataFrame"],
[data-testid="stDataEditor"] {
    border-radius: var(--radius-md) !important;
    border: 1px solid var(--border-subtle) !important;
    border-top: 3px solid var(--amber) !important;
    background: var(--bg-surface) !important;
    overflow: hidden !important;
}

[data-testid="stMetric"] {
    background: var(--bg-surface) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: var(--radius-md) !important;
    padding: 1rem 1.15rem !important;
}

.stButton > button {
    border-radius: 14px !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 700 !important;
    min-height: 46px !important;
    transition: transform 0.22s ease, box-shadow 0.25s ease !important;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 12px 26px -10px rgba(59, 130, 246, 0.65) !important;
}

/* Flujo de nodos ramificado 1:1 exacto y 100 % fluido (sin barras de scroll) */
@keyframes olDashFlow {
    from { stroke-dashoffset: 190; }
    to { stroke-dashoffset: 0; }
}

@keyframes olNodeAmber {
    0%, 100% { box-shadow: 0 0 14px -6px rgba(245, 158, 11, 0.40); border-color: rgba(245, 158, 11, 0.48); }
    50% { box-shadow: 0 0 28px -4px rgba(245, 158, 11, 0.80); border-color: rgba(251, 191, 36, 0.90); }
}

@keyframes olNodeBlue {
    0%, 100% { box-shadow: 0 0 14px -6px rgba(59, 130, 246, 0.42); border-color: rgba(59, 130, 246, 0.50); }
    50% { box-shadow: 0 0 28px -4px rgba(56, 189, 248, 0.82); border-color: rgba(96, 165, 250, 0.92); }
}

@keyframes olNodeEmerald {
    0%, 100% { box-shadow: 0 0 16px -6px rgba(52, 211, 153, 0.45); border-color: rgba(52, 211, 153, 0.52); }
    50% { box-shadow: 0 0 32px -3px rgba(52, 211, 153, 0.90); border-color: rgba(110, 231, 183, 0.95); }
}

.ol-ai-pipe {
    border-radius: var(--radius-lg);
    background: rgba(10, 16, 28, 0.90);
    border: 1px solid var(--border-subtle);
    padding: 1.15rem 1.35rem 1.35rem;
    margin: 0.75rem 0 1.4rem;
    overflow: hidden;
    width: 100%;
    box-sizing: border-box;
}

.ol-ai-stage {
    position: relative;
    width: 100%;
    aspect-ratio: 960 / 260;
    min-height: 205px;
    max-height: 270px;
}

.ol-ai-svg {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    overflow: visible;
}

.ol-ai-base {
    fill: none;
    stroke: rgba(148, 163, 184, 0.26);
    stroke-width: 2;
}

.ol-ai-flow {
    fill: none;
    stroke-width: 2.8;
    stroke-linecap: round;
    stroke-dasharray: 34 156;
    animation: olDashFlow 2.2s linear infinite;
}

.ol-ai-node {
    position: absolute;
    z-index: 2;
    display: flex;
    align-items: center;
    gap: 0.55rem;
    padding: 0 0.75rem;
    border-radius: 14px;
    background: rgba(13, 21, 38, 0.95);
    border: 1px solid rgba(241, 245, 249, 0.14);
    box-sizing: border-box;
}

.ol-ai-ico {
    width: 30px;
    height: 30px;
    border-radius: 9px;
    display: grid;
    place-items: center;
    font-size: 0.9rem;
    flex-shrink: 0;
}

.ol-ai-nt {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: clamp(0.74rem, 0.92vw, 0.88rem);
    font-weight: 700;
    color: #E8EEF7;
    line-height: 1.18;
    white-space: nowrap;
}

.ol-ai-ns {
    font-family: 'JetBrains Mono', monospace;
    font-size: clamp(0.60rem, 0.70vw, 0.68rem);
    color: #8FA1B8;
    margin-top: 2px;
    white-space: nowrap;
}

@media (max-width: 960px) {
    .obralab-hero-section,
    .ol-story-chapter {
        grid-template-columns: 1fr;
        min-height: auto;
    }
    .ol-story-chapter.is-right .ol-story-card,
    .ol-story-chapter.is-left .ol-story-card {
        grid-column: 1;
    }
}
"""


def _build_pipeline_markup(label: str) -> str:
    """Devuelve el HTML+SVG 100 % fluido sin indentación para evitar bloques de código en Streamlit."""
    raw = f"""
    <div class="ol-ai-pipe">
      <div style="font-family:'JetBrains Mono',monospace;font-size:0.82rem;color:#BAE6FD;margin-bottom:0.85rem;display:flex;justify-content:space-between;flex-wrap:wrap;gap:0.5rem;">
        <span>⚡ {label}</span>
        <span style="color:#8FA1B8;">DLP Local · RAG RNE · Cálculo Determinista</span>
      </div>
      <div class="ol-ai-stage">
        <svg class="ol-ai-svg" viewBox="0 0 960 260" preserveAspectRatio="none">
          <defs>
            <filter id="ol-st-glow" x="-25%" y="-25%" width="150%" height="150%">
              <feGaussianBlur stdDeviation="2.5" result="b" />
              <feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
            </filter>
            <path id="st-p0" d="M 190 130 L 256 130" />
            <path id="st-p1a" d="M 432 130 C 474 130, 474 48, 516 48" />
            <path id="st-p1b" d="M 432 130 L 516 130" />
            <path id="st-p1c" d="M 432 130 C 474 130, 474 212, 516 212" />
            <path id="st-p2a" d="M 712 48 C 744 48, 744 130, 774 130" />
            <path id="st-p2b" d="M 712 130 L 774 130" />
            <path id="st-p2c" d="M 712 212 C 744 212, 744 130, 774 130" />
          </defs>
          <use href="#st-p0" class="ol-ai-base" />
          <use href="#st-p1a" class="ol-ai-base" />
          <use href="#st-p1b" class="ol-ai-base" />
          <use href="#st-p1c" class="ol-ai-base" />
          <use href="#st-p2a" class="ol-ai-base" />
          <use href="#st-p2b" class="ol-ai-base" />
          <use href="#st-p2c" class="ol-ai-base" />
          <use href="#st-p0" class="ol-ai-flow" stroke="#F59E0B" filter="url(#ol-st-glow)" />
          <use href="#st-p1a" class="ol-ai-flow" stroke="#60A5FA" style="animation-delay:0.25s" filter="url(#ol-st-glow)" />
          <use href="#st-p1b" class="ol-ai-flow" stroke="#38BDF8" style="animation-delay:0.45s" filter="url(#ol-st-glow)" />
          <use href="#st-p1c" class="ol-ai-flow" stroke="#F59E0B" style="animation-delay:0.60s" filter="url(#ol-st-glow)" />
          <use href="#st-p2a" class="ol-ai-flow" stroke="#34D399" style="animation-delay:0.85s" filter="url(#ol-st-glow)" />
          <use href="#st-p2b" class="ol-ai-flow" stroke="#34D399" style="animation-delay:0.95s" filter="url(#ol-st-glow)" />
          <use href="#st-p2c" class="ol-ai-flow" stroke="#34D399" style="animation-delay:1.10s" filter="url(#ol-st-glow)" />
          <circle r="4.2" fill="#FDE68A" filter="url(#ol-st-glow)"><animateMotion dur="1.6s" repeatCount="indefinite"><mpath href="#st-p0" /></animateMotion></circle>
          <circle r="4.0" fill="#93C5FD" filter="url(#ol-st-glow)"><animateMotion dur="2.0s" begin="0.3s" repeatCount="indefinite"><mpath href="#st-p1a" /></animateMotion></circle>
          <circle r="4.0" fill="#7DD3FC" filter="url(#ol-st-glow)"><animateMotion dur="1.8s" begin="0.45s" repeatCount="indefinite"><mpath href="#st-p1b" /></animateMotion></circle>
          <circle r="4.0" fill="#FCD34D" filter="url(#ol-st-glow)"><animateMotion dur="2.0s" begin="0.6s" repeatCount="indefinite"><mpath href="#st-p1c" /></animateMotion></circle>
          <circle r="4.2" fill="#6EE7B7" filter="url(#ol-st-glow)"><animateMotion dur="1.9s" begin="0.9s" repeatCount="indefinite"><mpath href="#st-p2a" /></animateMotion></circle>
          <circle r="4.2" fill="#6EE7B7" filter="url(#ol-st-glow)"><animateMotion dur="1.7s" begin="1.05s" repeatCount="indefinite"><mpath href="#st-p2b" /></animateMotion></circle>
          <circle r="4.2" fill="#6EE7B7" filter="url(#ol-st-glow)"><animateMotion dur="1.9s" begin="1.2s" repeatCount="indefinite"><mpath href="#st-p2c" /></animateMotion></circle>
          <circle cx="190" cy="130" r="3.6" fill="#F59E0B" />
          <circle cx="256" cy="130" r="3.6" fill="#60A5FA" />
          <circle cx="432" cy="130" r="3.6" fill="#60A5FA" />
          <circle cx="516" cy="48" r="3.4" fill="#60A5FA" />
          <circle cx="516" cy="130" r="3.4" fill="#38BDF8" />
          <circle cx="516" cy="212" r="3.4" fill="#F59E0B" />
          <circle cx="712" cy="48" r="3.4" fill="#34D399" />
          <circle cx="712" cy="130" r="3.4" fill="#34D399" />
          <circle cx="712" cy="212" r="3.4" fill="#34D399" />
          <circle cx="774" cy="130" r="4.0" fill="#34D399" />
        </svg>
        <div class="ol-ai-node" style="left:1.46%;top:36.92%;width:18.33%;height:26.15%;animation:olNodeAmber 3.2s ease-in-out infinite;">
          <div class="ol-ai-ico" style="background:rgba(245,158,11,0.18);color:#FDE68A;">⚡</div>
          <div><div class="ol-ai-nt">Reporte Campo</div><div class="ol-ai-ns">WhatsApp / PDF</div></div>
        </div>
        <div class="ol-ai-node" style="left:26.67%;top:36.92%;width:18.33%;height:26.15%;animation:olNodeBlue 3.2s ease-in-out 0.5s infinite;">
          <div class="ol-ai-ico" style="background:rgba(59,130,246,0.18);color:#BAE6FD;">🛡</div>
          <div><div class="ol-ai-nt">Escudo DLP</div><div class="ol-ai-ns">Redacción PII</div></div>
        </div>
        <div class="ol-ai-node" style="left:53.75%;top:6.15%;width:20.42%;height:24.62%;animation:olNodeBlue 3.2s ease-in-out 1.0s infinite;">
          <div class="ol-ai-ico" style="background:rgba(59,130,246,0.18);color:#BAE6FD;">📐</div>
          <div><div class="ol-ai-nt">Extractor VDC</div><div class="ol-ai-ns">Actividades + Fechas</div></div>
        </div>
        <div class="ol-ai-node" style="left:53.75%;top:37.69%;width:20.42%;height:24.62%;animation:olNodeBlue 3.2s ease-in-out 1.2s infinite;">
          <div class="ol-ai-ico" style="background:rgba(56,189,248,0.18);color:#BAE6FD;">📚</div>
          <div><div class="ol-ai-nt">Normativa RAG</div><div class="ol-ai-ns">RNE · ISO 19650</div></div>
        </div>
        <div class="ol-ai-node" style="left:53.75%;top:69.23%;width:20.42%;height:24.62%;animation:olNodeAmber 3.2s ease-in-out 1.4s infinite;">
          <div class="ol-ai-ico" style="background:rgba(245,158,11,0.18);color:#FDE68A;">🔒</div>
          <div><div class="ol-ai-nt">Barrera OWASP</div><div class="ol-ai-ns">Anti Prompt Injection</div></div>
        </div>
        <div class="ol-ai-node" style="left:80.63%;top:36.92%;width:17.92%;height:26.15%;animation:olNodeEmerald 3.2s ease-in-out 1.9s infinite;">
          <div class="ol-ai-ico" style="background:rgba(52,211,153,0.18);color:#A7F3D0;">✓</div>
          <div><div class="ol-ai-nt">Acta SHA-256</div><div class="ol-ai-ns">Python + QR</div></div>
        </div>
      </div>
    </div>
    """
    return _clean_html(raw)


OBRALAB_3D_JS = """
<script>
(() => {
  try {
    const parentWin = window.parent;
    const parentDoc = parentWin.document;
    if (!parentDoc) return;

    // Detener instancia previa al recargar Streamlit
    if (typeof parentWin.__olStop3D === "function") {
      try { parentWin.__olStop3D(); } catch (e) {}
    }

    let canvas = parentDoc.getElementById("ol-3d-canvas");
    if (!canvas) {
      canvas = parentDoc.createElement("canvas");
      canvas.id = "ol-3d-canvas";
      parentDoc.body.prepend(canvas);
    }

    let veil = parentDoc.getElementById("ol-3d-veil");
    if (!veil) {
      veil = parentDoc.createElement("div");
      veil.id = "ol-3d-veil";
      parentDoc.body.insertBefore(veil, canvas.nextSibling);
    }

    const ctx = canvas.getContext("2d", { alpha: true });
    let width = parentWin.innerWidth;
    let height = parentWin.innerHeight;
    let dpr = Math.min(parentWin.devicePixelRatio || 1, 2);
    let running = true;
    let rafId = null;

    function resize() {
      width = parentWin.innerWidth;
      height = parentWin.innerHeight;
      dpr = Math.min(parentWin.devicePixelRatio || 1, 2);
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      canvas.style.width = width + "px";
      canvas.style.height = height + "px";
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    resize();

    const SPRITE_COLORS = [
      { core: "#DBEAFE", mid: "rgba(59, 130, 246, 0.92)", edge: "rgba(59, 130, 246, 0)" },
      { core: "#E0F2FE", mid: "rgba(56, 189, 248, 0.94)", edge: "rgba(56, 189, 248, 0)" },
      { core: "#FEF08A", mid: "rgba(245, 158, 11, 0.95)", edge: "rgba(245, 158, 11, 0)" },
      { core: "#FFFBEB", mid: "rgba(251, 191, 36, 0.96)", edge: "rgba(251, 191, 36, 0)" },
      { core: "#FFFFFF", mid: "rgba(241, 245, 249, 0.95)", edge: "rgba(241, 245, 249, 0)" }
    ];

    const sprites = SPRITE_COLORS.map((pal) => {
      const c = parentDoc.createElement("canvas");
      c.width = 20;
      c.height = 20;
      const gctx = c.getContext("2d");
      const grad = gctx.createRadialGradient(10, 10, 1.5, 10, 10, 9.5);
      grad.addColorStop(0, pal.core);
      grad.addColorStop(0.45, pal.mid);
      grad.addColorStop(0.76, pal.edge);
      grad.addColorStop(1, pal.edge);
      gctx.fillStyle = grad;
      gctx.fillRect(0, 0, 20, 20);
      return c;
    });

    function seeded(s) {
      const x = Math.sin(s * 12.9898 + 78.233) * 43758.5453;
      return x - Math.floor(x);
    }

    function lerp(a, b, t) { return a + (b - a) * t; }
    function clamp01(v) { return Math.max(0, Math.min(1, v)); }

    const COUNT = 3000;
    const STAR_COUNT = 150;
    const particles = [];
    const bgStars = [];

    // Personaje Constructor 3D SIN ROSTRO + brazo izquierdo saludando + tableta BIM
    function sampleConstructionCharacter(i) {
      const r1 = seeded(i * 7 + 13), r2 = seeded(i * 11 + 29), r3 = seeded(i * 17 + 47), r4 = seeded(i * 23 + 61);
      let x = 0, y = 0, z = 0, col = 0, animGroup = 0, boost = 1.0;

      if (r1 < 0.30) {
        animGroup = 1;
        if (r2 < 0.56) {
          const u = r3 * Math.PI * 2, v = Math.acos(1 - r4 * 0.90);
          x = Math.cos(u) * Math.sin(v) * 66;
          y = -92 - Math.cos(v) * 56;
          z = Math.sin(u) * Math.sin(v) * 68;
          if (Math.abs(x) < 12 && v < 1.15) { y -= 9 * Math.cos(v * 0.65); boost = 1.24; }
          col = (Math.abs(x) < 12 || r4 > 0.78) ? 3 : 2;
        } else if (r2 < 0.86) {
          const u = r3 * Math.PI * 2, isFront = Math.sin(u) > -0.15;
          const brimW = isFront ? (12 + 28 * Math.max(0, Math.sin(u))) : 10;
          const rad = 65 + (r4 > 0.72 ? 1.0 : r4) * brimW;
          x = Math.cos(u) * rad;
          z = Math.sin(u) * (rad + (isFront ? 6 : 0));
          y = -92 + (isFront ? 4 * Math.sin(u) : 1);
          col = r4 > 0.72 ? 3 : 2;
          if (r4 > 0.72) boost = 1.24;
        } else {
          const u = r3 * Math.PI * 2;
          x = Math.cos(u) * 66; z = Math.sin(u) * 68; y = -90 + (r4 - 0.5) * 3;
          col = 3; boost = 1.16;
        }
      } else if (r1 < 0.48) {
        animGroup = 1;
        const u = r2 * Math.PI * 2, phi = 0.42 * Math.PI + r3 * 0.50 * Math.PI;
        x = Math.cos(u) * Math.sin(phi) * 52;
        y = -84 - Math.cos(phi) * 48;
        z = Math.sin(u) * Math.sin(phi) * 50;
        const rim = Math.abs(Math.cos(u));
        col = rim > 0.76 ? 4 : (r4 > 0.45 ? 1 : 0);
        boost = rim > 0.76 ? 1.15 : 0.92;
      } else if (r1 < 0.70) {
        if (r2 < 0.08) {
          const u = r3 * Math.PI * 2;
          x = Math.cos(u) * 14; y = -32 + r4 * 16; z = Math.sin(u) * 14; col = 1;
        } else {
          const u = r3 * Math.PI * 2, h = r4;
          x = Math.cos(u) * (39 + h * 7);
          y = -16 + h * 80;
          z = Math.sin(u) * (26 + h * 4);
          const isH1 = Math.abs(h - 0.62) < 0.065, isH2 = Math.abs(h - 0.84) < 0.065;
          const isV = Math.abs(Math.abs(x) - 18) < 5.5 && h < 0.62;
          if (isH1 || isH2 || isV) { col = 3; boost = 1.26; }
          else if (h < 0.14 && Math.abs(x) < 22) { col = 4; boost = 1.10; }
          else col = 0;
        }
      } else if (r1 < 0.80) {
        animGroup = 3;
        const t = r2, ang = r3 * Math.PI * 2, rad = t > 0.82 ? 12.5 : 10.5;
        const shX = -42, shY = -8, shZ = 4, elX = -74, elY = -20, elZ = 16, haX = -92, haY = -78, haZ = 28;
        if (t < 0.48) {
          const k = t / 0.48;
          x = lerp(shX, elX, k) + Math.cos(ang) * rad;
          y = lerp(shY, elY, k) + Math.sin(ang) * rad;
          z = lerp(shZ, elZ, k) + Math.sin(ang) * rad;
        } else {
          const k = (t - 0.48) / 0.52;
          x = lerp(elX, haX, k) + Math.cos(ang) * rad;
          y = lerp(elY, haY, k) + Math.sin(ang) * rad;
          z = lerp(elZ, haZ, k) + Math.sin(ang) * rad;
        }
        col = t > 0.80 ? 3 : (r4 > 0.5 ? 1 : 0);
        if (t > 0.80) boost = 1.24;
      } else if (r1 < 0.89) {
        animGroup = 2;
        if (r2 < 0.58) {
          const u = (r3 - 0.5) * 2, v = (r4 - 0.5) * 2;
          const isBorder = Math.abs(u) > 0.86 || Math.abs(v) > 0.85;
          const isGrid = (Math.abs((u * 3) % 1) < 0.10 || Math.abs((v * 2) % 1) < 0.10);
          x = 64 + u * 34; y = 14 + v * 28 - u * 8; z = 44 - v * 16 - u * 10;
          col = isBorder ? 1 : (isGrid ? 4 : 1);
          boost = isBorder ? 1.32 : 1.08;
        } else {
          const t = r3, ang = r4 * Math.PI * 2, rad = t > 0.82 ? 11.5 : 10;
          const elX = 64, elY = 18, elZ = 14, haX = 56, haY = 24, haZ = 38;
          if (t < 0.5) {
            const k = t * 2;
            x = lerp(42, elX, k) + Math.cos(ang) * rad;
            y = lerp(-8, elY, k) + Math.sin(ang) * rad;
            z = lerp(4, elZ, k) + Math.sin(ang) * rad;
          } else {
            const k = (t - 0.5) * 2;
            x = lerp(elX, haX, k) + Math.cos(ang) * rad;
            y = lerp(elY, haY, k) + Math.sin(ang) * rad;
            z = lerp(elZ, haZ, k) + Math.sin(ang) * rad;
          }
          col = t > 0.80 ? 3 : 0;
        }
      } else {
        const side = r2 < 0.5 ? -23 : 23, t = r3, ang = r4 * Math.PI * 2;
        if (t < 0.72) {
          const rad = 14.5 - t * 2;
          x = side + Math.cos(ang) * rad; y = 65 + t * 76; z = Math.sin(ang) * rad; col = 0;
        } else {
          const bt = (t - 0.72) / 0.28;
          x = side + Math.cos(ang) * 16; y = 120 + bt * 20; z = 8 + Math.sin(ang) * 21;
          col = bt > 0.55 ? 3 : 2; boost = 1.15;
        }
      }
      return { x, y, z, col, animGroup, boost };
    }

    function sampleBimTowerCrane(i) {
      const r1 = seeded(i * 13 + 5), r2 = seeded(i * 19 + 11), r3 = seeded(i * 29 + 17);
      let x = 0, y = 0, z = 0, col = 0;
      if (r1 < 0.68) {
        const floor = Math.floor(r2 * 7), edge = Math.floor(r3 * 4), t = seeded(i * 31 + 7);
        const w = 88, d = 66;
        if (seeded(i * 37) < 0.62) {
          y = 128 - floor * 33;
          if (edge === 0) { x = lerp(-w, w, t); z = -d; }
          else if (edge === 1) { x = w; z = lerp(-d, d, t); }
          else if (edge === 2) { x = lerp(w, -w, t); z = d; }
          else { x = -w; z = lerp(d, -d, t); }
          col = floor === 6 ? 2 : (r3 > 0.5 ? 1 : 0);
        } else {
          x = (edge === 0 || edge === 3) ? -w : w;
          z = (edge < 2) ? -d : d;
          y = lerp(128, -70, t);
          col = 0;
        }
      } else if (r1 < 0.84) {
        const side = Math.floor(r3 * 4);
        x = -110 + ((side === 0 || side === 3) ? -9 : 9);
        z = -24 + ((side < 2) ? -9 : 9);
        y = lerp(132, -138, r2);
        col = 2;
      } else if (r1 < 0.95) {
        x = lerp(-158, 126, r2); y = -134 + (r3 - 0.5) * 14; z = -24; col = r2 > 0.25 ? 3 : 2;
      } else {
        x = 46; y = lerp(-132, -32, r2); z = -24; col = 4;
      }
      return { x, y, z, col };
    }

    function sampleNormativeSphere(i) {
      const r1 = seeded(i * 17 + 3), r2 = seeded(i * 23 + 9), r3 = seeded(i * 31 + 19);
      let x = 0, y = 0, z = 0, col = 1;
      if (r1 < 0.68) {
        const u = r2 * Math.PI * 2, v = Math.acos(2 * r3 - 1), R = 112;
        x = Math.sin(v) * Math.cos(u) * R; y = Math.cos(v) * R; z = Math.sin(v) * Math.sin(u) * R;
        col = Math.abs(Math.cos(v)) < 0.16 ? 3 : (r3 > 0.5 ? 1 : 0);
      } else if (r1 < 0.86) {
        const u = r2 * Math.PI * 2, R = 152 + (r3 - 0.5) * 14;
        const rx = Math.cos(u) * R, rz = Math.sin(u) * R;
        x = rx; y = rz * Math.sin(0.52); z = rz * Math.cos(0.52); col = 2;
      } else {
        const u = r2 * Math.PI * 2, R = 136 + (r3 - 0.5) * 10;
        const rx = Math.cos(u) * R, rz = Math.sin(u) * R;
        x = rx * Math.cos(0.35) - rz * Math.sin(0.35);
        y = rz * Math.sin(-0.62);
        z = rx * Math.sin(0.35) + rz * Math.cos(0.35) * Math.cos(-0.62);
        col = 4;
      }
      return { x, y, z, col };
    }

    for (let i = 0; i < COUNT; i++) {
      const s0 = sampleConstructionCharacter(i);
      const s1 = sampleBimTowerCrane(i);
      const s2 = sampleNormativeSphere(i);
      const r1 = seeded(i * 3 + 1), r2 = seeded(i * 5 + 2), r3 = seeded(i * 7 + 3);
      const burstA = r1 * Math.PI * 2, burstR = 90 + r2 * 240;
      particles.push({
        t0: [s0.x, s0.y, s0.z], c0: s0.col, animGroup: s0.animGroup, boost: s0.boost || 1.0,
        t1: [s1.x, s1.y, s1.z], c1: s1.col,
        t2: [s2.x, s2.y, s2.z], c2: s2.col,
        t3: [(r1 - 0.5) * 950, (r2 - 0.5) * 620, (r3 - 0.5) * 420],
        burst: [Math.cos(burstA) * burstR, (r3 - 0.5) * 240, Math.sin(burstA) * burstR],
        size: 1.75 + r2 * 1.65,
        phase: r1 * Math.PI * 2
      });
    }

    for (let i = 0; i < STAR_COUNT; i++) {
      bgStars.push({
        x: seeded(i * 19 + 1) * 2 - 1,
        y: seeded(i * 23 + 2) * 2 - 1,
        r: 0.6 + seeded(i * 29 + 3) * 1.4,
        a: 0.16 + seeded(i * 31 + 4) * 0.45,
        p: seeded(i * 37 + 5) * Math.PI * 2
      });
    }

    let mouseX = width * 0.72, mouseY = height * 0.5, normX = 0, normY = 0;
    let currentScene = 0;

    const onMouseMove = (e) => {
      mouseX = e.clientX; mouseY = e.clientY;
      normX = (e.clientX / Math.max(1, width)) * 2 - 1;
      normY = (e.clientY / Math.max(1, height)) * 2 - 1;
    };

    const onDocClick = (e) => {
      const btn = e.target.closest("[data-ol-action]");
      if (btn) {
        const act = btn.getAttribute("data-ol-action");
        if (act === "font") {
          parentDoc.documentElement.classList.toggle("ol-large-text");
          parentDoc.body.classList.toggle("ol-large-text");
          btn.classList.toggle("is-on");
        } else if (act === "calm") {
          parentDoc.body.classList.toggle("ol-calm");
          btn.classList.toggle("is-on");
        }
        return;
      }

      const anchor = e.target.closest('a[href^="#"]');
      if (anchor) {
        const targetId = anchor.getAttribute("href").slice(1);
        const el = parentDoc.getElementById(targetId);
        if (el) {
          e.preventDefault();
          el.scrollIntoView({ behavior: "smooth", block: "start" });
        }
      }
    };

    parentWin.addEventListener("resize", resize);
    parentWin.addEventListener("mousemove", onMouseMove);
    parentDoc.addEventListener("click", onDocClick);

    // Sincronización exacta con la posición real en viewport (funciona en cualquier versión de Streamlit)
    function computeTargetScene() {
      const vh = Math.max(1, height);
      const bimEl = parentDoc.getElementById("ol-escena-bim");
      const escEl = parentDoc.getElementById("ol-escena-escudo");
      const panEl = parentDoc.getElementById("centro-de-decisiones-de-campo") || parentDoc.querySelector('[data-testid="stTabs"]');

      if (bimEl && escEl) {
        const bimTop = bimEl.getBoundingClientRect().top;
        const escTop = escEl.getBoundingClientRect().top;
        const panTop = panEl ? panEl.getBoundingClientRect().top : (escTop + vh);

        if (bimTop > vh * 0.16) {
          return clamp01(1 - (bimTop - vh * 0.16) / (vh * 0.78));
        }
        if (escTop > vh * 0.16) {
          return 1 + clamp01(1 - (escTop - vh * 0.16) / (vh * 0.78));
        }
        return 2 + clamp01(1 - (panTop - vh * 0.28) / (vh * 0.62));
      }

      const appView = parentDoc.querySelector('[data-testid="stAppViewContainer"]');
      const mainSec = parentDoc.querySelector('section[data-testid="stMain"]');
      const top = Math.max(
        parentWin.scrollY || 0,
        appView ? appView.scrollTop : 0,
        mainSec ? mainSec.scrollTop : 0,
        parentDoc.documentElement ? parentDoc.documentElement.scrollTop : 0
      );
      return Math.min(3, top / (vh * 0.85));
    }

    function render(time) {
      if (!running) return;
      ctx.clearRect(0, 0, width, height);
      const calm = parentDoc.body.classList.contains("ol-calm");
      const targetScene = computeTargetScene();
      currentScene += (targetScene - currentScene) * (calm ? 0.045 : 0.085);

      for (let i = 0; i < bgStars.length; i++) {
        const st = bgStars[i];
        const sx = (st.x * 0.5 + 0.5) * width - normX * 14;
        const sy = (st.y * 0.5 + 0.5) * height - normY * 10;
        const tw = calm ? 0.85 : 0.55 + 0.45 * Math.sin(time * 0.0016 + st.p);
        ctx.globalAlpha = st.a * tw;
        ctx.fillStyle = "#CBD5E1";
        ctx.beginPath();
        ctx.arc(sx, sy, st.r, 0, Math.PI * 2);
        ctx.fill();
      }

      const isMobile = width < 960;
      const unit = Math.min(width * (isMobile ? 0.85 : 0.52), height * 0.90) / 285;

      let centerFracX = 0.5, sceneAlpha = 1;
      if (currentScene <= 1) {
        centerFracX = isMobile ? 0.5 : lerp(0.72, 0.27, currentScene);
        sceneAlpha = 1;
      } else if (currentScene <= 2) {
        centerFracX = isMobile ? 0.5 : lerp(0.27, 0.73, currentScene - 1);
        sceneAlpha = 1;
      } else {
        const t = clamp01(currentScene - 2);
        centerFracX = isMobile ? 0.5 : lerp(0.73, 0.5, t);
        sceneAlpha = lerp(1, 0.16, t);
      }

      const isCharScene = currentScene < 0.75;
      const floatY = (isCharScene && !calm) ? Math.sin(time * 0.0022) * 10 : 0;

      const stageCX = width * centerFracX;
      const stageCY = height * (isMobile ? 0.56 : 0.52) + floatY;

      const rotY = isCharScene
        ? (calm ? 0 : Math.sin(time * 0.00125) * 0.36) + normX * 0.34
        : (calm ? 0 : time * 0.00040) + normX * 0.42;
      const rotX = -normY * 0.20 + (isCharScene ? Math.sin(time * 0.0017) * 0.07 : 0.16);

      const cosY = Math.cos(rotY), sinY = Math.sin(rotY);
      const cosX = Math.cos(rotX), sinX = Math.sin(rotX);
      const frac = currentScene - Math.floor(currentScene);
      const transitionBurst = calm ? 0 : Math.sin(frac * Math.PI) * 0.28;
      const fov = 560;

      const waveAngle = calm ? 0 : Math.sin(time * 0.0044) * 0.28;
      const cosW = Math.cos(waveAngle), sinW = Math.sin(waveAngle);
      const headBob = calm ? 0 : Math.sin(time * 0.0025) * 3.4;
      const planBob = calm ? 0 : Math.cos(time * 0.0026) * 4.2;

      for (let i = 0; i < COUNT; i++) {
        const p = particles[i];
        let px, py, pz, colIdx;
        if (currentScene <= 1) {
          const t = currentScene, e = t * t * (3 - 2 * t);
          px = lerp(p.t0[0], p.t1[0], e); py = lerp(p.t0[1], p.t1[1], e); pz = lerp(p.t0[2], p.t1[2], e);
          colIdx = e < 0.5 ? p.c0 : p.c1;
        } else if (currentScene <= 2) {
          const t = currentScene - 1, e = t * t * (3 - 2 * t);
          px = lerp(p.t1[0], p.t2[0], e); py = lerp(p.t1[1], p.t2[1], e); pz = lerp(p.t1[2], p.t2[2], e);
          colIdx = e < 0.5 ? p.c1 : p.c2;
        } else {
          const t = clamp01(currentScene - 2), e = t * t * (3 - 2 * t);
          px = lerp(p.t2[0], p.t3[0], e); py = lerp(p.t2[1], p.t3[1], e); pz = lerp(p.t2[2], p.t3[2], e);
          colIdx = p.c2;
        }

        if (currentScene < 0.65) {
          if (p.animGroup === 1) py += headBob;
          else if (p.animGroup === 2) py += planBob;
          else if (p.animGroup === 3) {
            const rx = px - (-42), ry = py - (-8);
            px = -42 + (rx * cosW - ry * sinW);
            py = -8 + (rx * sinW + ry * cosW);
          }
        }

        if (transitionBurst > 0.01) {
          px += p.burst[0] * transitionBurst;
          py += p.burst[1] * transitionBurst;
          pz += p.burst[2] * transitionBurst;
        }

        const x1 = px * cosY - pz * sinY;
        const z1 = px * sinY + pz * cosY;
        const y2 = py * cosX - z1 * sinX;
        const z2 = py * sinX + z1 * cosX;

        const depth = fov + z2 * unit;
        if (depth < 40) continue;
        const scale = fov / depth;
        let sx = stageCX + x1 * unit * scale;
        let sy = stageCY + y2 * unit * scale;

        if (!calm) {
          const dx = sx - mouseX, dy = sy - mouseY, d2 = dx * dx + dy * dy;
          if (d2 < 8464 && d2 > 1) {
            const d = Math.sqrt(d2), f = (1 - d / 92) * 20;
            sx += (dx / d) * f; sy += (dy / d) * f;
          }
        }

        const twinkle = calm ? 0.95 : 0.84 + 0.16 * Math.sin(time * 0.0028 + p.phase);
        const featBoost = isCharScene ? p.boost : 1.0;
        const alpha = clamp01(scale * 0.98 * twinkle * sceneAlpha * Math.min(1.25, featBoost));
        if (alpha < 0.04) continue;

        const drawR = Math.max(1.45, p.size * featBoost * scale * Math.max(0.90, unit * 0.80));
        ctx.globalAlpha = alpha;
        ctx.drawImage(sprites[colIdx], sx - drawR, sy - drawR, drawR * 2, drawR * 2);
      }

      ctx.globalAlpha = 1;
      rafId = parentWin.requestAnimationFrame(render);
    }

    rafId = parentWin.requestAnimationFrame(render);

    parentWin.__olStop3D = () => {
      running = false;
      if (rafId) parentWin.cancelAnimationFrame(rafId);
      parentWin.removeEventListener("resize", resize);
      parentWin.removeEventListener("mousemove", onMouseMove);
      parentDoc.removeEventListener("click", onDocClick);
    };
  } catch (err) {
    console.warn("ObraLab 3D init skipped:", err);
  }
})();
</script>
"""


def inject_obralab_theme() -> None:
    """Inyecta el CSS oficial, la accesibilidad senior y el motor de partículas 3D."""
    st.markdown(f"<style>{OBRALAB_CSS}</style>", unsafe_allow_html=True)
    components.html(OBRALAB_3D_JS, height=0, width=0)


def render_top_navbar() -> None:
    """Renderiza la barra superior completa con navegación y controles A+ y Calma."""
    raw = """
    <nav class="ol-navbar">
      <a class="ol-brand-wrap" href="#obralab-inicio">
        <div class="ol-brand-badge">OL</div>
        <div>
          <div class="ol-brand-name">Obra<span>Lab</span></div>
          <div class="ol-brand-sub">CONTROL VDC · ESCUDO IA</div>
        </div>
      </a>
      <div class="ol-nav-center">
        <a class="ol-nav-link" href="#centro-de-decisiones-de-campo">Centro de Decisiones</a>
        <a class="ol-nav-link" href="#ol-escena-bim">Arquitectura BIM</a>
        <a class="ol-nav-link" href="#ol-escena-escudo">Escudo DLP y RAG</a>
      </div>
      <div style="display:flex;align-items:center;gap:0.5rem;flex-wrap:wrap;">
        <button type="button" class="ol-tool-btn" data-ol-action="font" title="Aumentar tamaño de lectura">A+ Letra</button>
        <button type="button" class="ol-tool-btn" data-ol-action="calm" title="Reducir animaciones">Calma</button>
        <a class="ol-bot-badge" href="https://t.me/ObraLab_bot" target="_blank" rel="noopener">
          <span class="ol-live-dot"></span>@ObraLab_bot
        </a>
      </div>
    </nav>
    """
    st.markdown(_clean_html(raw), unsafe_allow_html=True)


def render_hero_and_story() -> None:
    """Renderiza la portada split limpia y los dos capítulos laterales sin cajas pesadas."""
    raw = """
    <div id="obralab-inicio"></div>
    <section class="obralab-hero-section">
      <div class="ol-hero-left">
        <div class="obralab-scroll-title" role="heading" aria-level="1" aria-label="ObraLab">
          <span class="ol-ch ol-obra">O</span><span class="ol-ch ol-obra">b</span><span class="ol-ch ol-obra">r</span><span class="ol-ch ol-obra">a</span><span class="ol-ch ol-lab">L</span><span class="ol-ch ol-lab">a</span><span class="ol-ch ol-lab">b</span>
        </div>
        <p class="ol-hero-subtitle">
          Anticipa bloqueos en obra con <strong>normativa RNE</strong> y <strong>escudo DLP</strong>.
        </p>
        <div class="ol-hero-actions">
          <a class="ol-cta ol-cta-primary" href="#centro-de-decisiones-de-campo">Ir al panel ↓</a>
          <a class="ol-cta ol-cta-secondary" href="#ol-escena-bim">Ver recorrido 3D →</a>
        </div>
        <div class="ol-hero-specs">
          <span><strong>DLP</strong> OWASP LLM01</span>
          <span><strong>Cálculo</strong> Determinista PPC</span>
          <span><strong>Acta</strong> SHA-256 + QR</span>
        </div>
      </div>
    </section>
    <section id="ol-escena-bim" class="ol-story-chapter is-right">
      <div class="ol-story-card">
        <div class="ol-story-kicker">01 · DETECCIÓN TEMPRANA EN CAMPO</div>
        <div class="ol-story-title" role="heading" aria-level="2">Tu obra ordenada <span class="ol-hl-soft">antes de que un bloqueo</span> detenga el vaciado</div>
        <p class="ol-story-text">Al costado izquierdo, el ingeniero 3D se despliega en una torre estructural BIM con grúa torre. ObraLab convierte mensajes sueltos y PDFs en restricciones priorizadas con cálculo determinista.</p>
        <div class="ol-pillar-grid">
          <div class="ol-pillar-row"><span class="ol-pillar-tag">01</span><span><strong>Lectura cómoda:</strong> contraste equilibrado y botón A+ pensado para residentes y directores senior.</span></div>
          <div class="ol-pillar-row"><span class="ol-pillar-tag">02</span><span><strong>Exactitud matemática:</strong> Python calcula holguras, Lead Times y proxy PPC sin alucinaciones.</span></div>
        </div>
      </div>
    </section>
    <section id="ol-escena-escudo" class="ol-story-chapter is-left">
      <div class="ol-story-card is-amber">
        <div class="ol-story-kicker">02 · ESCUDO CIBER DLP + NORMATIVA RAG</div>
        <div class="ol-story-title" role="heading" aria-level="2">Privacidad blindada y <span class="ol-hl-soft">trazabilidad criptográfica</span> en cada acta</div>
        <p class="ol-story-text">Al costado derecho gira la esfera normativa 3D. Antes de consultar a la IA, el escudo DLP redacta teléfonos, correos y nombres sensibles, y cada decisión queda sellada con SHA-256 + QR.</p>
        <div class="ol-pillar-grid">
          <div class="ol-pillar-row"><span class="ol-pillar-tag">DLP</span><span><strong>Cero fugas PII:</strong> sanitización local automática antes de invocar al modelo.</span></div>
          <div class="ol-pillar-row"><span class="ol-pillar-tag">SHA</span><span><strong>Acta verificable:</strong> firma criptográfica SHA-256 + código QR listo para auditoría.</span></div>
        </div>
      </div>
    </section>
    """
    st.markdown(_clean_html(raw), unsafe_allow_html=True)


def render_ai_thinking_pipeline(
    placeholder=None,
    label: str = "Ejecutando Escudo DLP → RAG RNE → Cálculo Determinista...",
) -> None:
    """Muestra el diagrama de nodos ramificado 1:1 y 100 % fluido mientras la IA procesa."""
    target = placeholder if placeholder is not None else st
    target.markdown(_build_pipeline_markup(label), unsafe_allow_html=True)


# Alias de compatibilidad
inject_theme = inject_obralab_theme
render_landing_hero = render_hero_and_story