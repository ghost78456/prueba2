"""
Capa visual modular para ObraLab Guard:
- Carga assets/styles.css
- Genera el fondo arquitectónico isométrico 3D (edificios que suben y bajan en CSS puro)
- Renderiza la portada grande con logo y descenso limpio al panel operativo
"""

from pathlib import Path
import streamlit as st

# Matriz de 25 edificios isométricos: (x, y, ancho, fondo, altura, z_min, z_max, duracion_s, delay_s, estilo)
ISOMETRIC_TOWERS = [
    (40,  40,  110, 95,  210, -145, -35, 7.2, -1.2, "blue"),
    (175, 30,  95,  115, 220, -155, -20, 6.4, -3.5, "white"),
    (295, 50,  125, 90,  210, -135, -40, 8.1, -0.8, "blue"),
    (445, 35,  105, 110, 230, -165, -25, 6.8, -4.1, "white"),
    (575, 45,  115, 100, 215, -145, -30, 7.6, -2.2, "blue"),
    (715, 40,  110, 110, 220, -155, -35, 8.4, -5.0, "white"),

    (55,  175, 100, 120, 225, -155, -20, 6.6, -2.7, "white"),
    (180, 180, 125, 105, 230, -160, -10, 7.4, -0.4, "blue"),
    (330, 175, 95,  115, 210, -140, -35, 5.9, -3.9, "white"),
    (455, 185, 120, 105, 235, -165, -15, 7.8, -1.7, "blue"),
    (600, 180, 100, 115, 220, -150, -30, 6.3, -4.6, "white"),
    (725, 185, 120, 100, 225, -155, -25, 7.9, -2.9, "blue"),

    (35,  325, 120, 100, 220, -150, -25, 7.5, -4.2, "blue"),
    (185, 320, 105, 120, 235, -165, -12, 6.2, -1.5, "white"),
    (315, 330, 130, 105, 240, -160,  -5, 8.0, -3.1, "blue"),
    (470, 325, 100, 115, 225, -150, -28, 6.9, -0.6, "white"),
    (595, 330, 125, 105, 235, -165, -18, 7.3, -4.8, "blue"),
    (745, 325, 105, 115, 215, -145, -38, 6.5, -2.0, "white"),

    (60,  475, 105, 115, 215, -145, -32, 6.7, -3.3, "white"),
    (190, 470, 120, 105, 230, -160, -18, 7.7, -5.2, "blue"),
    (340, 475, 100, 120, 220, -150, -26, 6.1, -1.1, "white"),
    (465, 470, 125, 105, 235, -165, -12, 8.2, -3.7, "blue"),
    (615, 475, 105, 115, 220, -150, -30, 7.0, -0.9, "white"),
    (745, 470, 115, 105, 225, -155, -22, 7.4, -4.4, "blue"),

    (260, 625, 130, 105, 220, -150, -30, 7.1, -2.5, "blue"),
]


def inject_theme() -> None:
    """Inyecta assets/styles.css y el fondo de edificios 3D isométricos."""
    css_file = Path(__file__).parent / "assets" / "styles.css"
    if css_file.exists():
        st.markdown(
            f"<style>{css_file.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True,
        )

    towers_html = []
    for x, y, w, d, h, z_min, z_max, dur, delay, kind in ISOMETRIC_TOWERS:
        towers_html.append(
            f'<div class="bldg bldg-{kind}" '
            f'style="--x:{x}px;--y:{y}px;--w:{w}px;--d:{d}px;--h:{h}px;'
            f'--z-min:{z_min}px;--z-max:{z_max}px;--dur:{dur}s;--delay:{delay}s;">'
            '<div class="face f-top"></div>'
            '<div class="face f-front"></div>'
            '<div class="face f-side"></div>'
            "</div>"
        )

    st.markdown(
        f"""
        <div class="obralab-city-bg" aria-hidden="true">
            <div class="iso-city-stage">
                {''.join(towers_html)}
            </div>
            <div class="city-veil"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_landing_hero() -> None:
    """Renderiza la entrada grande de marca + escudo SVG y ancla de descenso al panel."""
    st.markdown(
        """
        <section class="obralab-landing">
            <div class="hero-logo-wrap" aria-label="Logo ObraLab Guard">
                <svg width="52" height="52" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M32 4L56 14V31C56 46.2 45.7 56.5 32 60C18.3 56.5 8 46.2 8 31V14L32 4Z"
                          fill="url(#shieldGrad)" stroke="#BAE6FD" stroke-width="2.4"/>
                    <path d="M22 44V26L32 20L42 26V44" stroke="#F8FAFC" stroke-width="2.4" stroke-linejoin="round"/>
                    <path d="M32 20V44M22 32H42M22 38H42" stroke="#7DD3FC" stroke-width="1.8" stroke-linecap="round"/>
                    <circle cx="32" cy="14" r="2.6" fill="#10B981"/>
                    <defs>
                        <linearGradient id="shieldGrad" x1="8" y1="4" x2="56" y2="60" gradientUnits="userSpaceOnUse">
                            <stop stop-color="#2563EB" stop-opacity="0.72"/>
                            <stop offset="1" stop-color="#0C4A6E" stop-opacity="0.92"/>
                        </linearGradient>
                    </defs>
                </svg>
            </div>
            <div class="hero-kicker">CONSTRUTHON 2026 · INGENIERÍA VDC &amp; CIBER-INTEGRIDAD</div>
            <h1 class="hero-brand-title">ObraLab Guard</h1>
            <p class="hero-subtitle">
                Convierte reportes de campo, fotos y actas en decisiones priorizadas con costo en Soles,
                respaldo normativo oficial y protección preventiva de datos antes de consultar la IA.
            </p>
            <div class="hero-pills">
                <span class="hero-pill cyber"><span class="live-dot"></span>DLP PREVENTIVO ACTIVO</span>
                <span class="hero-pill">RAG SOLO LECTURA · RNE / MTC / MEF</span>
                <span class="hero-pill">SELLO SHA-256 + QR · OWASP LLM01</span>
            </div>
            <a class="hero-scroll-cta" href="#panel-obra">
                Ingresar al Centro de Decisiones <span class="hero-scroll-arrow">↓</span>
            </a>
        </section>
        <div id="panel-obra" class="workspace-anchor"></div>
        """,
        unsafe_allow_html=True,
    )