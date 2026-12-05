"""
ui_theme.py — Sistema de Diseño UI/UX, Accesibilidad Senior y Motor 3D de Partículas
ObraLab Guard (ConstruThon 2026 — Eje 5)
Paleta oficial: #070B12 (fondo), #0A101C (superficies), #3B82F6 (primario), #F1F5F9 (texto) + acentos ámbar #F59E0B.
"""

import streamlit as st
import streamlit.components.v1 as components


def inject_obralab_theme() -> None:
    """Inyecta el CSS global, el lienzo 3D de pantalla completa y el motor JS en window.parent."""
    st.markdown(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:ital,wght@0,400;0,700;1,400&family=JetBrains+Mono:wght@400;600&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

:root {
    --bg-main: #070B12;
    --bg-surface: #0A101C;
    --bg-surface-hover: #10192B;
    --primary: #3B82F6;
    --primary-glow: rgba(59, 130, 246, 0.35);
    --amber: #F59E0B;
    --amber-soft: #FBBF24;
    --text-main: #F1F5F9;
    --text-body: #DCE5F2;
    --text-muted: #94A3B8;
    --border-subtle: rgba(148, 163, 184, 0.16);
    --font-display: 'Plus Jakarta Sans', sans-serif;
    --font-readable: 'Atkinson Hyperlegible', sans-serif;
    --font-mono: 'JetBrains Mono', monospace;
    --scale-factor: 1;
}

html.obralab-senior-font,
body.obralab-senior-font {
    --scale-factor: 1.16;
    font-size: 18px !important;
}

/* Fondo base y tipografía descansada */
html, body, [data-testid="stAppViewContainer"], .stApp {
    background-color: var(--bg-main) !important;
    color: var(--text-main) !important;
    font-family: var(--font-readable) !important;
}

[data-testid="stHeader"] {
    background: rgba(7, 11, 18, 0.72) !important;
    backdrop-filter: blur(10px);
}

/* Contenedor principal fluido para pantallas de laptop (1366px - 1920px) */
.block-container {
    max-width: min(96vw, 1660px) !important;
    padding-top: 1.2rem !important;
    padding-left: 2.2rem !important;
    padding-right: 2.2rem !important;
    position: relative;
    z-index: 2;
}

/* Lienzo 3D fijo de fondo */
#obralab-3d-canvas {
    position: fixed;
    inset: 0;
    width: 100vw;
    height: 100vh;
    pointer-events: none;
    z-index: 1;
    transition: opacity 0.6s ease;
}

/* Barra superior limpia */
.ol-navbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    padding: 0.75rem 1.25rem;
    margin-bottom: 1rem;
    background: rgba(10, 16, 28, 0.78);
    border: 1px solid var(--border-subtle);
    border-radius: 16px;
    backdrop-filter: blur(14px);
    position: relative;
    z-index: 5;
}

.ol-brand {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    text-decoration: none;
}

.ol-brand-badge {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    background: linear-gradient(135deg, rgba(59, 130, 246, 0.25), rgba(245, 158, 11, 0.22));
    border: 1px solid rgba(59, 130, 246, 0.45);
    display: grid;
    place-items: center;
    color: #93C5FD;
    font-family: var(--font-display);
    font-weight: 800;
    font-size: 1rem;
}

.ol-brand-name {
    font-family: var(--font-display);
    font-weight: 800;
    font-size: 1.15rem;
    color: var(--text-main);
    letter-spacing: -0.02em;
}

.ol-brand-sub {
    font-family: var(--font-mono);
    font-size: 0.68rem;
    color: var(--text-muted);
    letter-spacing: 0.08em;
}

.ol-nav-links {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    flex-wrap: wrap;
}

.ol-nav-pill {
    padding: 0.45rem 0.95rem;
    border-radius: 999px;
    font-size: 0.88rem;
    font-weight: 600;
    color: var(--text-body);
    text-decoration: none;
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid transparent;
    transition: all 0.22s ease;
}

.ol-nav-pill:hover {
    color: #FFFFFF;
    background: rgba(59, 130, 246, 0.14);
    border-color: rgba(59, 130, 246, 0.4);
}

.ol-nav-actions {
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

.ol-util-btn {
    cursor: pointer;
    padding: 0.42rem 0.85rem;
    border-radius: 999px;
    border: 1px solid var(--border-subtle);
    background: rgba(15, 23, 42, 0.85);
    color: var(--text-main);
    font-family: var(--font-display);
    font-size: 0.84rem;
    font-weight: 700;
    transition: all 0.22s ease;
}

.ol-util-btn:hover,
.ol-util-btn.active {
    border-color: var(--primary);
    background: rgba(59, 130, 246, 0.22);
    color: #FFFFFF;
    box-shadow: 0 0 16px rgba(59, 130, 246, 0.28);
}

.ol-bot-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.42rem 0.9rem;
    border-radius: 999px;
    border: 1px solid rgba(16, 185, 129, 0.4);
    background: rgba(16, 185, 129, 0.1);
    color: #6EE7B7;
    font-family: var(--font-mono);
    font-size: 0.8rem;
    font-weight: 600;
    text-decoration: none;
    transition: all 0.22s ease;
}

.ol-bot-pill:hover {
    background: rgba(16, 185, 129, 0.2);
    transform: translateY(-1px);
}

.ol-dot-live {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #10B981;
    box-shadow: 0 0 8px #10B981;
}

/* HERO SECTION — Asimétrico a pantalla de laptop */
.ol-hero {
    min-height: 78vh;
    display: grid;
    grid-template-columns: minmax(340px, 52%) 1fr;
    align-items: center;
    padding: 2rem 0 3rem 0;
    position: relative;
    z-index: 3;
}

.ol-hero-copy {
    max-width: 620px;
}

/* Título ObraLab animado con flujo luminoso y paleta dinámica */
@keyframes obralabTitleFlow {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@keyframes obralabFloat {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-5px); }
}

.ol-hero-title {
    font-family: var(--font-display);
    font-size: clamp(3.6rem, 6.2vw, 5.6rem);
    font-weight: 800;
    line-height: 1.02;
    letter-spacing: -0.035em;
    margin: 0 0 1.15rem 0;
    background: linear-gradient(115deg, #F8FAFC 0%, #93C5FD 28%, #3B82F6 54%, #FBBF24 78%, #E2E8F0 100%);
    background-size: 240% 240%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: obralabTitleFlow 8s ease-in-out infinite, obralabFloat 5.5s ease-in-out infinite;
    filter: drop-shadow(0 10px 28px rgba(59, 130, 246, 0.24));
}

.ol-hero-sub {
    font-family: var(--font-readable);
    font-size: calc(1.22rem * var(--scale-factor));
    line-height: 1.55;
    color: var(--text-body);
    margin: 0 0 1.85rem 0;
    text-shadow: 0 2px 14px rgba(7, 11, 18, 0.95);
}

.ol-hero-sub strong {
    color: #FFFFFF;
    font-weight: 700;
}

/* Botones interactivos del Hero con hover luminoso y shimmer */
.ol-cta-row {
    display: flex;
    align-items: center;
    gap: 1rem;
    flex-wrap: wrap;
    margin-bottom: 2.2rem;
}

.ol-btn-primary,
.ol-btn-secondary {
    position: relative;
    overflow: hidden;
    display: inline-flex;
    align-items: center;
    gap: 0.55rem;
    padding: 0.85rem 1.55rem;
    border-radius: 14px;
    font-family: var(--font-display);
    font-size: calc(0.98rem * var(--scale-factor));
    font-weight: 700;
    text-decoration: none;
    transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.25s ease, border-color 0.25s ease, background 0.25s ease;
}

.ol-btn-primary {
    background: linear-gradient(135deg, #2563EB 0%, #3B82F6 60%, #60A5FA 100%);
    color: #FFFFFF !important;
    border: 1px solid rgba(147, 197, 253, 0.55);
    box-shadow: 0 8px 26px rgba(59, 130, 246, 0.42);
}

.ol-btn-primary::after,
.ol-btn-secondary::after {
    content: "";
    position: absolute;
    top: 0;
    left: -120%;
    width: 90%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.32), transparent);
    transform: skewX(-22deg);
    transition: left 0.55s ease;
}

.ol-btn-primary:hover::after,
.ol-btn-secondary:hover::after {
    left: 140%;
}

.ol-btn-primary:hover {
    transform: translateY(-3px) scale(1.02);
    box-shadow: 0 14px 34px rgba(59, 130, 246, 0.62);
}

.ol-btn-secondary {
    background: rgba(10, 16, 28, 0.82);
    color: #FDE68A !important;
    border: 1px solid rgba(245, 158, 11, 0.45);
    backdrop-filter: blur(10px);
}

.ol-btn-secondary:hover {
    transform: translateY(-3px) scale(1.02);
    background: rgba(245, 158, 11, 0.16);
    border-color: #FBBF24;
    box-shadow: 0 12px 28px rgba(245, 158, 11, 0.28);
}

.ol-btn-arrow {
    display: inline-block;
    transition: transform 0.25s ease;
}

.ol-btn-primary:hover .ol-btn-arrow {
    transform: translateY(3px);
}

.ol-btn-secondary:hover .ol-btn-arrow {
    transform: translateX(4px);
}

.ol-hero-specs {
    display: flex;
    gap: 1.5rem;
    flex-wrap: wrap;
    padding-top: 1.1rem;
    border-top: 1px solid var(--border-subtle);
    font-family: var(--font-mono);
    font-size: 0.8rem;
    color: var(--text-muted);
}

.ol-hero-specs span strong {
    color: var(--text-main);
    font-weight: 600;
}

/* Secciones laterales limpias (sin cajas pesadas detrás del texto) */
.ol-story-section {
    min-height: 76vh;
    display: grid;
    grid-template-columns: 1fr 1fr;
    align-items: center;
    gap: 3rem;
    padding: 3.5rem 0;
    position: relative;
    z-index: 3;
}

.ol-story-right .ol-story-content {
    grid-column: 2;
}

.ol-story-left .ol-story-content {
    grid-column: 1;
}

.ol-story-content {
    padding: 0.5rem 0;
    text-shadow: 0 2px 18px rgba(7, 11, 18, 0.98);
}

.ol-kicker {
    font-family: var(--font-mono);
    font-size: 0.82rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    color: #60A5FA;
    text-transform: uppercase;
    margin-bottom: 0.75rem;
}

.ol-story-title {
    font-family: var(--font-display);
    font-size: clamp(2rem, 3.2vw, 2.85rem);
    font-weight: 800;
    line-height: 1.14;
    letter-spacing: -0.025em;
    color: var(--text-main);
    margin: 0 0 1rem 0;
}

.ol-story-title .accent-blue {
    color: #60A5FA;
}

.ol-story-title .accent-amber {
    color: #FBBF24;
}

.ol-story-desc {
    font-family: var(--font-readable);
    font-size: calc(1.08rem * var(--scale-factor));
    line-height: 1.65;
    color: var(--text-body);
    margin: 0 0 1.6rem 0;
}

.ol-feature-list {
    display: flex;
    flex-direction: column;
    gap: 0.9rem;
}

.ol-feature-item {
    display: flex;
    align-items: flex-start;
    gap: 0.85rem;
    padding: 0.85rem 1rem;
    border-left: 2px solid rgba(59, 130, 246, 0.55);
    background: linear-gradient(90deg, rgba(10, 16, 28, 0.65) 0%, rgba(10, 16, 28, 0.15) 100%);
    border-radius: 0 12px 12px 0;
    transition: transform 0.22s ease, border-color 0.22s ease;
}

.ol-feature-item:hover {
    transform: translateX(6px);
    border-left-color: #FBBF24;
}

.ol-feature-num {
    font-family: var(--font-mono);
    font-size: 0.82rem;
    font-weight: 700;
    color: #FBBF24;
    padding-top: 0.15rem;
}

.ol-feature-text {
    font-size: calc(0.98rem * var(--scale-factor));
    line-height: 1.5;
    color: var(--text-body);
}

.ol-feature-text strong {
    color: #FFFFFF;
}

/* Estilo refinado para contenedores, tablas y métricas de Streamlit */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: rgba(10, 16, 28, 0.86) !important;
    border: 1px solid rgba(59, 130, 246, 0.22) !important;
    border-radius: 16px !important;
    backdrop-filter: blur(12px);
    transition: border-color 0.25s ease, box-shadow 0.25s ease;
}

[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(59, 130, 246, 0.45) !important;
    box-shadow: 0 10px 30px rgba(2, 6, 23, 0.55);
}

[data-testid="stMetric"] {
    background: rgba(10, 16, 28, 0.88);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 0.9rem 1.1rem;
}

[data-testid="stMetricValue"] {
    font-family: var(--font-display) !important;
    color: #F8FAFC !important;
}

/* Tablas y Data Editor */
[data-testid="stDataFrame"],
[data-testid="stDataEditor"] {
    border: 1px solid rgba(59, 130, 246, 0.32) !important;
    border-radius: 14px !important;
    overflow: hidden;
    box-shadow: 0 8px 26px rgba(2, 6, 23, 0.45);
}

/* Botones de Streamlit */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #2563EB, #3B82F6) !important;
    border: 1px solid rgba(147, 197, 253, 0.45) !important;
    border-radius: 12px !important;
    font-family: var(--font-display) !important;
    font-weight: 700 !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease !important;
}

.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 22px rgba(59, 130, 246, 0.45) !important;
}

/* Diagrama de flujo ramificado mientras la IA está pensando */
@keyframes pulseDash {
    to { stroke-dashoffset: -36; }
}

@keyframes nodeGlow {
    0%, 100% { box-shadow: 0 0 0 rgba(59, 130, 246, 0.0); border-color: rgba(59, 130, 246, 0.35); }
    50% { box-shadow: 0 0 22px rgba(59, 130, 246, 0.48); border-color: #60A5FA; }
}

.ol-pipe-card {
    background: rgba(10, 16, 28, 0.94);
    border: 1px solid rgba(59, 130, 246, 0.38);
    border-radius: 18px;
    padding: 1.25rem 1.5rem;
    margin: 0.75rem 0 1.25rem 0;
    box-shadow: 0 14px 36px rgba(2, 6, 23, 0.65);
}

.ol-pipe-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1rem;
    font-family: var(--font-mono);
    font-size: 0.82rem;
    color: #93C5FD;
}

.ol-pipe-grid {
    display: grid;
    grid-template-columns: 1fr 64px 1fr 64px 1.15fr 64px 1fr;
    align-items: center;
    gap: 0.35rem;
}

.ol-node {
    background: #0F172A;
    border: 1px solid rgba(59, 130, 246, 0.38);
    border-radius: 12px;
    padding: 0.7rem 0.85rem;
    animation: nodeGlow 2.4s infinite ease-in-out;
}

.ol-node.amber {
    border-color: rgba(245, 158, 11, 0.48);
}

.ol-node.green {
    border-color: rgba(16, 185, 129, 0.48);
}

.ol-node-title {
    font-family: var(--font-display);
    font-weight: 700;
    font-size: 0.9rem;
    color: #F8FAFC;
}

.ol-node-sub {
    font-family: var(--font-mono);
    font-size: 0.72rem;
    color: #94A3B8;
}

.ol-node-stack {
    display: flex;
    flex-direction: column;
    gap: 0.55rem;
}

.ol-wire-svg {
    width: 100%;
    height: 150px;
    overflow: visible;
}

.ol-wire-base {
    fill: none;
    stroke: rgba(148, 163, 184, 0.22);
    stroke-width: 2;
}

.ol-wire-flow {
    fill: none;
    stroke: #38BDF8;
    stroke-width: 2.5;
    stroke-dasharray: 8 10;
    animation: pulseDash 1.1s linear infinite;
}

.ol-wire-flow.amber {
    stroke: #FBBF24;
}

.ol-wire-flow.green {
    stroke: #34D399;
}

@media (max-width: 980px) {
    .ol-hero,
    .ol-story-section {
        grid-template-columns: 1fr;
        min-height: auto;
    }
    .ol-story-right .ol-story-content,
    .ol-story-left .ol-story-content {
        grid-column: 1;
    }
    .ol-pipe-grid {
        grid-template-columns: 1fr;
    }
    .ol-wire-svg {
        display: none;
    }
}
</style>
<canvas id="obralab-3d-canvas"></canvas>
""",
        unsafe_allow_html=True,
    )

    components.html(
        """
<script>
(function() {
    const win = window.parent;
    const doc = window.parent.document;

    // Limpiar instancias previas al recargar Streamlit
    if (typeof win.__obralabCleanup === "function") {
        try { win.__obralabCleanup(); } catch (e) {}
    }

    let rafId = null;
    let bootInterval = null;

    function initEngine() {
        const canvas = doc.getElementById("obralab-3d-canvas");
        if (!canvas) return false;
        const ctx = canvas.getContext("2d");
        if (!ctx) return false;

        let width = (canvas.width = win.innerWidth);
        let height = (canvas.height = win.innerHeight);

        const mouse = { x: -9999, y: -9999, active: false };
        let scrollY = win.scrollY || 0;

        const onResize = () => {
            width = canvas.width = win.innerWidth;
            height = canvas.height = win.innerHeight;
        };
        const onMouseMove = (e) => {
            mouse.x = e.clientX;
            mouse.y = e.clientY;
            mouse.active = true;
        };
        const onMouseLeave = () => {
            mouse.active = false;
        };
        const onScroll = () => {
            scrollY = win.scrollY || 0;
        };
        const onDocClick = (e) => {
            const target = e.target.closest("[data-ol-action]");
            if (!target) return;
            const action = target.getAttribute("data-ol-action");
            if (action === "toggle-font") {
                doc.documentElement.classList.toggle("obralab-senior-font");
                doc.body.classList.toggle("obralab-senior-font");
                target.classList.toggle("active");
            } else if (action === "toggle-calm") {
                doc.body.classList.toggle("obralab-calm");
                target.classList.toggle("active");
            }
        };

        win.addEventListener("resize", onResize);
        win.addEventListener("mousemove", onMouseMove);
        win.addEventListener("mouseleave", onMouseLeave);
        win.addEventListener("scroll", onScroll, { passive: true });
        doc.addEventListener("click", onDocClick);

        // Generador de silueta 3D: Ingeniero Constructor SIN ROSTRO (casco, chaleco reflectante, plano BIM, brazo saludando)
        const COUNT = 2600;
        function buildEngineerPoints(n) {
            const pts = [];
            for (let i = 0; i < n; i++) {
                const u = Math.random();
                let x = 0, y = 0, z = 0, r = 59, g = 130, b = 246, size = 1.9, part = "body";

                if (u < 0.22) {
                    // Casco de obra ámbar con visera y cresta superior
                    const theta = Math.random() * Math.PI * 2;
                    const phi = Math.random() * Math.PI * 0.52;
                    const rad = 0.44;
                    x = rad * Math.sin(phi) * Math.cos(theta);
                    y = -0.92 - rad * Math.cos(phi) * 0.85;
                    z = rad * Math.sin(phi) * Math.sin(theta);
                    if (Math.abs(x) < 0.06 && y < -1.12) {
                        y -= 0.05; // cresta
                    }
                    if (z > 0.15 && y > -0.98) {
                        z += 0.14; // visera frontal
                    }
                    r = 251; g = 191; b = 36; size = 2.1; part = "hat";
                } else if (u < 0.37) {
                    // Cabeza lisa sin rostro (silueta limpia)
                    const theta = Math.random() * Math.PI * 2;
                    const phi = Math.acos(2 * Math.random() - 1);
                    const rad = 0.34;
                    x = rad * Math.sin(phi) * Math.cos(theta);
                    y = -0.62 + rad * Math.cos(phi) * 0.92;
                    z = rad * Math.sin(phi) * Math.sin(theta);
                    r = 226; g = 232; b = 240; size = 1.75; part = "head";
                } else if (u < 0.64) {
                    // Torso y chaleco de seguridad azul con franjas reflectantes ámbar
                    const t = Math.random();
                    const angle = Math.random() * Math.PI * 2;
                    const rx = 0.38 + t * 0.08;
                    const rz = 0.24 + t * 0.04;
                    x = rx * Math.cos(angle);
                    y = -0.24 + t * 0.68;
                    z = rz * Math.sin(angle);
                    const isStripe = (Math.abs(Math.abs(x) - 0.17) < 0.055) || (Math.abs(y - 0.26) < 0.05);
                    if (isStripe) {
                        r = 251; g = 191; b = 36; size = 2.05;
                    } else {
                        r = 59; g = 130; b = 246; size = 1.9;
                    }
                    part = "torso";
                } else if (u < 0.74) {
                    // Brazo derecho levantado saludando (animado)
                    const t = Math.random();
                    const angle = Math.random() * Math.PI * 2;
                    const rad = 0.11;
                    x = -0.45 - t * 0.34 + rad * Math.cos(angle);
                    y = -0.16 - t * 0.44 + rad * Math.sin(angle);
                    z = 0.08 + rad * Math.sin(angle);
                    r = 96; g = 165; b = 250; size = 1.9; part = "wave";
                } else if (u < 0.86) {
                    // Brazo izquierdo sosteniendo plano arquitectónico BIM
                    if (Math.random() < 0.35) {
                        const t = Math.random();
                        x = 0.42 + t * 0.18;
                        y = -0.14 + t * 0.24;
                        z = 0.15 + t * 0.25;
                        r = 96; g = 165; b = 250; size = 1.85;
                    } else {
                        // Plano BIM con retícula luminosa
                        const pu = (Math.random() - 0.5) * 0.52;
                        const pv = (Math.random() - 0.5) * 0.38;
                        x = 0.56 + pu * 0.75;
                        y = 0.05 + pv;
                        z = 0.42 - pu * 0.45;
                        r = 125; g = 211; b = 252; size = 2.0;
                    }
                    part = "plan";
                } else {
                    // Piernas separadas y botas de seguridad
                    const isLeft = Math.random() < 0.5;
                    const t = Math.random();
                    const angle = Math.random() * Math.PI * 2;
                    const rad = t > 0.84 ? 0.15 : 0.125;
                    x = (isLeft ? -0.19 : 0.19) + rad * Math.cos(angle);
                    y = 0.46 + t * 0.62;
                    z = (t > 0.84 ? 0.06 : 0) + rad * Math.sin(angle);
                    if (t > 0.84) {
                        r = 245; g = 158; b = 11; size = 2.0;
                    } else {
                        r = 59; g = 130; b = 246; size = 1.85;
                    }
                    part = "legs";
                }
                pts.push({ x, y, z, r, g, b, size, part });
            }
            return pts;
        }

        // Etapa 1: Torre BIM + Grúa Torre
        function buildTowerPoints(n) {
            const pts = [];
            for (let i = 0; i < n; i++) {
                const u = Math.random();
                let x = 0, y = 0, z = 0, r = 59, g = 130, b = 246, size = 1.85, part = "tower";
                if (u < 0.68) {
                    // Estructura reticulada de edificio BIM (6 losas + columnas)
                    const floor = Math.floor(Math.random() * 6);
                    const fy = 0.85 - floor * 0.28;
                    if (Math.random() < 0.55) {
                        // Losa
                        const edge = Math.floor(Math.random() * 4);
                        const s = (Math.random() - 0.5) * 0.95;
                        if (edge === 0) { x = s; z = -0.475; }
                        else if (edge === 1) { x = s; z = 0.475; }
                        else if (edge === 2) { x = -0.475; z = s; }
                        else { x = 0.475; z = s; }
                        y = fy;
                        r = 96; g = 165; b = 250;
                    } else {
                        // Columna vertical
                        const cx = (Math.floor(Math.random() * 3) - 1) * 0.46;
                        const cz = (Math.floor(Math.random() * 3) - 1) * 0.46;
                        x = cx; z = cz;
                        y = 0.85 - Math.random() * 1.45;
                        r = 59; g = 130; b = 246;
                    }
                } else {
                    // Grúa torre en ámbar
                    if (Math.random() < 0.45) {
                        // Mástil vertical
                        x = -0.68 + (Math.random() - 0.5) * 0.08;
                        z = -0.25 + (Math.random() - 0.5) * 0.08;
                        y = 0.85 - Math.random() * 1.95;
                    } else {
                        // Pluma horizontal y cable
                        const jt = Math.random();
                        x = -0.85 + jt * 1.65;
                        y = -1.12 + (Math.random() - 0.5) * 0.06;
                        z = -0.25;
                        if (jt > 0.72 && Math.random() < 0.35) {
                            y += Math.random() * 0.55; // cable de izaje
                        }
                    }
                    r = 251; g = 191; b = 36; size = 2.0; part = "crane";
                }
                pts.push({ x, y, z, r, g, b, size, part });
            }
            return pts;
        }

        // Etapa 2: Esfera Geodésica + Anillos Orbitales (Escudo Ciber + RAG)
        function buildSpherePoints(n) {
            const pts = [];
            for (let i = 0; i < n; i++) {
                const u = Math.random();
                let x = 0, y = 0, z = 0, r = 59, g = 130, b = 246, size = 1.9, part = "sphere";
                if (u < 0.72) {
                    const theta = Math.random() * Math.PI * 2;
                    const phi = Math.acos(2 * Math.random() - 1);
                    const rad = 0.74;
                    x = rad * Math.sin(phi) * Math.cos(theta);
                    y = rad * Math.cos(phi);
                    z = rad * Math.sin(phi) * Math.sin(theta);
                    r = 56; g = 189; b = 248;
                } else {
                    const ang = Math.random() * Math.PI * 2;
                    const rad = 1.06 + (Math.random() - 0.5) * 0.05;
                    x = rad * Math.cos(ang);
                    z = rad * Math.sin(ang);
                    y = x * 0.34;
                    r = 251; g = 191; b = 36; size = 2.1; part = "orbit";
                }
                pts.push({ x, y, z, r, g, b, size, part });
            }
            return pts;
        }

        const shape0 = buildEngineerPoints(COUNT);
        const shape1 = buildTowerPoints(COUNT);
        const shape2 = buildSpherePoints(COUNT);

        const particles = shape0.map((p) => ({
            x: (Math.random() - 0.5) * 2.5,
            y: (Math.random() - 0.5) * 2.5,
            z: (Math.random() - 0.5) * 2.5,
            vx: 0, vy: 0, vz: 0,
            r: p.r, g: p.g, b: p.b,
            size: p.size,
            part: p.part
        }));

        let time = 0;
        function animate() {
            const isCalm = doc.body.classList.contains("obralab-calm");
            if (!isCalm) time += 0.022;

            ctx.clearRect(0, 0, width, height);

            // Determinar etapa según progreso de scroll
            const progress = scrollY / Math.max(height * 0.78, 1);
            let targetShape = shape0;
            let cx = width * 0.73;
            let cy = height * 0.52;
            let scale = Math.min(width, height) * 0.36;
            let alphaMult = 0.92;

            if (progress < 0.65) {
                targetShape = shape0;
                cx = width * 0.73;
                cy = height * 0.52;
            } else if (progress < 1.55) {
                targetShape = shape1;
                cx = width * 0.26;
                cy = height * 0.54;
            } else if (progress < 2.45) {
                targetShape = shape2;
                cx = width * 0.74;
                cy = height * 0.54;
            } else {
                targetShape = shape2;
                cx = width * 0.5;
                cy = height * 0.5;
                alphaMult = 0.16;
            }

            canvas.style.opacity = isCalm ? "0.28" : String(alphaMult);

            // Rotación continua suave (el personaje siempre se mueve al inicio)
            const rotY = progress < 0.65
                ? Math.sin(time * 0.85) * 0.42
                : time * 0.45;
            const cosY = Math.cos(rotY);
            const sinY = Math.sin(rotY);
            const waveAngle = Math.sin(time * 3.4) * 0.24;

            for (let i = 0; i < COUNT; i++) {
                const p = particles[i];
                const t = targetShape[i];

                let tx = t.x;
                let ty = t.y;
                let tz = t.z;

                // Animación del brazo saludando desde el segundo 0
                if (progress < 0.65 && t.part === "wave") {
                    const pivotX = -0.45;
                    const pivotY = -0.16;
                    const dx = tx - pivotX;
                    const dy = ty - pivotY;
                    tx = pivotX + dx * Math.cos(waveAngle) - dy * Math.sin(waveAngle);
                    ty = pivotY + dx * Math.sin(waveAngle) + dy * Math.cos(waveAngle);
                }

                // Interpolación suave hacia el objetivo
                p.x += (tx - p.x) * 0.085;
                p.y += (ty - p.y) * 0.085;
                p.z += (tz - p.z) * 0.085;
                p.r += (t.r - p.r) * 0.08;
                p.g += (t.g - p.g) * 0.08;
                p.b += (t.b - p.b) * 0.08;

                // Rotación 3D en eje Y
                const rx = p.x * cosY - p.z * sinY;
                const rz = p.x * sinY + p.z * cosY;
                const fov = 3.1 / (3.1 + rz);

                let sx = cx + rx * scale * fov;
                let sy = cy + p.y * scale * fov;

                // Interacción suave al pasar el mouse
                if (mouse.active && !isCalm) {
                    const mdx = sx - mouse.x;
                    const mdy = sy - mouse.y;
                    const dist = Math.hypot(mdx, mdy);
                    if (dist < 110 && dist > 0.1) {
                        const push = ((110 - dist) / 110) * 18;
                        sx += (mdx / dist) * push;
                        sy += (mdy / dist) * push;
                    }
                }

                const rad = Math.max(0.9, t.size * fov);
                const alpha = Math.min(0.95, Math.max(0.22, (1.2 - rz * 0.45) * 0.78));

                ctx.fillStyle = `rgba(${p.r | 0}, ${p.g | 0}, ${p.b | 0}, ${alpha.toFixed(2)})`;
                ctx.beginPath();
                ctx.arc(sx, sy, rad, 0, Math.PI * 2);
                ctx.fill();
            }

            rafId = win.requestAnimationFrame(animate);
        }

        rafId = win.requestAnimationFrame(animate);

        win.__obralabCleanup = () => {
            if (rafId) win.cancelAnimationFrame(rafId);
            win.removeEventListener("resize", onResize);
            win.removeEventListener("mousemove", onMouseMove);
            win.removeEventListener("mouseleave", onMouseLeave);
            win.removeEventListener("scroll", onScroll);
            doc.removeEventListener("click", onDocClick);
        };
        return true;
    }

    if (!initEngine()) {
        let tries = 0;
        bootInterval = setInterval(() => {
            tries += 1;
            if (initEngine() || tries > 30) {
                clearInterval(bootInterval);
            }
        }, 120);
    }
})();
</script>
""",
        height=0,
        width=0,
    )


def render_top_navbar() -> None:
    """Renderiza la barra superior limpia con controles de accesibilidad para adulto mayor."""
    st.markdown(
        """
<nav class="ol-navbar">
    <a class="ol-brand" href="#obralab-top">
        <div class="ol-brand-badge">OL</div>
        <div>
            <div class="ol-brand-name">ObraLab</div>
            <div class="ol-brand-sub">CONTROL VDC · ESCUDO IA</div>
        </div>
    </a>
    <div class="ol-nav-links">
        <a class="ol-nav-pill" href="#panel-decisiones">Centro de Decisiones</a>
        <a class="ol-nav-pill" href="#seccion-bim">Arquitectura BIM</a>
        <a class="ol-nav-pill" href="#seccion-escudo">Escudo DLP y RAG</a>
    </div>
    <div class="ol-nav-actions">
        <button type="button" class="ol-util-btn" data-ol-action="toggle-font" title="Aumentar tamaño de letra">A+ Letra</button>
        <button type="button" class="ol-util-btn" data-ol-action="toggle-calm" title="Reducir movimiento en pantalla">Calma</button>
        <a class="ol-bot-pill" href="https://t.me/ObraLab_bot" target="_blank" rel="noopener">
            <span class="ol-dot-live"></span>@ObraLab_bot
        </a>
    </div>
</nav>
""",
        unsafe_allow_html=True,
    )


def render_hero_and_story() -> None:
    """Renderiza la portada asimétrica y las secciones laterales para el recorrido 3D."""
    st.markdown(
        """
<div id="obralab-top"></div>
<section class="ol-hero">
    <div class="ol-hero-copy">
        <h1 class="ol-hero-title">ObraLab</h1>
        <p class="ol-hero-sub">Anticipa bloqueos en obra con <strong>normativa RNE</strong> y <strong>escudo DLP</strong>.</p>
        <div class="ol-cta-row">
            <a class="ol-btn-primary" href="#panel-decisiones">Ir al panel <span class="ol-btn-arrow">↓</span></a>
            <a class="ol-btn-secondary" href="#seccion-bim">Ver recorrido 3D <span class="ol-btn-arrow">→</span></a>
        </div>
        <div class="ol-hero-specs">
            <span><strong>DLP</strong> OWASP LLM01</span>
            <span><strong>Cálculo</strong> Determinista PPC</span>
            <span><strong>Acta</strong> SHA-256 + QR</span>
        </div>
    </div>
    <div></div>
</section>

<section id="seccion-bim" class="ol-story-section ol-story-right">
    <div class="ol-story-content">
        <div class="ol-kicker">01 · DETECCIÓN TEMPRANA EN CAMPO</div>
        <h2 class="ol-story-title">Tu obra ordenada <span class="accent-blue">antes de que un bloqueo</span> detenga el vaciado</h2>
        <p class="ol-story-desc">Al costado izquierdo, el ingeniero 3D se despliega en una estructura BIM con grúa torre. ObraLab convierte mensajes sueltos y PDFs en restricciones priorizadas con holgura real.</p>
        <div class="ol-feature-list">
            <div class="ol-feature-item">
                <div class="ol-feature-num">01</div>
                <div class="ol-feature-text"><strong>Lectura cómoda:</strong> contraste equilibrado y botón <strong>A+ Letra</strong> pensado para residentes y directores senior.</div>
            </div>
            <div class="ol-feature-item">
                <div class="ol-feature-num">02</div>
                <div class="ol-feature-text"><strong>Exactitud matemática:</strong> Python calcula holguras, Lead Times y proxy PPC sin alucinaciones de IA.</div>
            </div>
        </div>
    </div>
</section>

<section id="seccion-escudo" class="ol-story-section ol-story-left">
    <div class="ol-story-content">
        <div class="ol-kicker">02 · ESCUDO CIBER DLP · NORMATIVA RAG</div>
        <h2 class="ol-story-title">Privacidad blindada y <span class="accent-amber">trazabilidad criptográfica</span> en cada acta</h2>
        <p class="ol-story-desc">Al costado derecho gira la esfera normativa 3D. Antes de consultar a la IA, el escudo DLP redacta teléfonos, correos y nombres sensibles, y cada decisión queda sellada con SHA-256 + QR.</p>
        <div class="ol-feature-list">
            <div class="ol-feature-item">
                <div class="ol-feature-num">DLP</div>
                <div class="ol-feature-text"><strong>Cero fugas PII:</strong> sanitización local automática antes de invocar al modelo.</div>
            </div>
            <div class="ol-feature-item">
                <div class="ol-feature-num">SHA</div>
                <div class="ol-feature-text"><strong>Acta verificable:</strong> firma criptográfica SHA-256 + código QR listo para auditoría.</div>
            </div>
        </div>
    </div>
</section>
<div id="panel-decisiones"></div>
""",
        unsafe_allow_html=True,
    )


def render_ai_thinking_pipeline(container=None) -> None:
    """Muestra el diagrama de nodos ramificados con pulsos animados mientras la IA procesa."""
    target = container if container is not None else st
    target.markdown(
        """
<div class="ol-pipe-card">
    <div class="ol-pipe-head">
        <span>● Ejecutando flujo DLP → RAG → Validación Determinista...</span>
        <span>Aislamiento OWASP LLM01 activo</span>
    </div>
    <div class="ol-pipe-grid">
        <div class="ol-node amber">
            <div class="ol-node-title">Reporte Campo</div>
            <div class="ol-node-sub">WhatsApp / PDF</div>
        </div>
        <svg class="ol-wire-svg" viewBox="0 0 64 150" preserveAspectRatio="none">
            <path class="ol-wire-base" d="M 0 75 L 64 75" />
            <path class="ol-wire-flow amber" d="M 0 75 L 64 75" />
        </svg>
        <div class="ol-node">
            <div class="ol-node-title">Escudo DLP</div>
            <div class="ol-node-sub">Redacción PII</div>
        </div>
        <svg class="ol-wire-svg" viewBox="0 0 64 150" preserveAspectRatio="none">
            <path class="ol-wire-base" d="M 0 75 C 32 75, 32 25, 64 25" />
            <path class="ol-wire-base" d="M 0 75 L 64 75" />
            <path class="ol-wire-base" d="M 0 75 C 32 75, 32 125, 64 125" />
            <path class="ol-wire-flow" d="M 0 75 C 32 75, 32 25, 64 25" />
            <path class="ol-wire-flow" d="M 0 75 L 64 75" />
            <path class="ol-wire-flow amber" d="M 0 75 C 32 75, 32 125, 64 125" />
        </svg>
        <div class="ol-node-stack">
            <div class="ol-node">
                <div class="ol-node-title">Extractor VDC</div>
                <div class="ol-node-sub">Actividades + Fechas</div>
            </div>
            <div class="ol-node">
                <div class="ol-node-title">Normativa RAG</div>
                <div class="ol-node-sub">RNE · ISO 19650</div>
            </div>
            <div class="ol-node amber">
                <div class="ol-node-title">Barrera OWASP</div>
                <div class="ol-node-sub">Anti Prompt Injection</div>
            </div>
        </div>
        <svg class="ol-wire-svg" viewBox="0 0 64 150" preserveAspectRatio="none">
            <path class="ol-wire-base" d="M 0 25 C 32 25, 32 75, 64 75" />
            <path class="ol-wire-base" d="M 0 75 L 64 75" />
            <path class="ol-wire-base" d="M 0 125 C 32 125, 32 75, 64 75" />
            <path class="ol-wire-flow green" d="M 0 25 C 32 25, 32 75, 64 75" />
            <path class="ol-wire-flow green" d="M 0 75 L 64 75" />
            <path class="ol-wire-flow green" d="M 0 125 C 32 125, 32 75, 64 75" />
        </svg>
        <div class="ol-node green">
            <div class="ol-node-title">Acta SHA-256</div>
            <div class="ol-node-sub">Python + QR</div>
        </div>
    </div>
</div>
""",
        unsafe_allow_html=True,
    )