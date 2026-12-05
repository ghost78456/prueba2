"""
ObraLab Guard — Versión Python para Streamlit Cloud (ConstruThon 2026)
Eje 5: Uso excesivo de la IA ("Usar la IA sin perder el criterio profesional")
Centro de Decisiones de Obra · RAG Normativo Solo Lectura · Ciber-Integridad SHA-256 + QR
"""

import copy
import io
import os
import urllib.parse
from datetime import date, datetime, timezone
from typing import Dict, Set

import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw, ImageFont

from ai_auditor import (
    dispatch_telegram_alert,
    ejecutar_triaje_rapido,
    extraer_restricciones_ia,
)
from cyber_shield import compute_sha256, generate_qr_png_bytes, proteger
from ice_engine import (
    ACTIVIDADES_DEMO_TOTAL,
    DEFAULT_DAILY_DELAY_COST_SOLES,
    LEAD_TIMES_ESTANDAR,
    TEXTO_DEMO_CONCRETO,
    TEXTO_DEMO_INYECCION,
    TEXTO_DEMO_OBRA,
    build_ice_markdown,
    calcular_impacto_decision,
    evaluar_plan_determinista,
    fallback_demo,
)
from rag_engine import (
    OFFICIAL_SOURCES_CATALOG,
    READ_ONLY_NORMATIVE_BASE,
    build_rag_prompt_block,
    find_fragment_by_id,
    retrieve_normative_fragments,
)
from ui_theme import inject_theme, render_landing_hero


def obtener_secreto(nombre: str) -> str:
    try:
        if nombre in st.secrets:
            return str(st.secrets[nombre])
    except Exception:
        pass
    return os.getenv(nombre, "")


def generar_certificado_sintetico_png() -> bytes:
    """Genera en memoria una imagen sintética de certificado de ensayo sin firma para demo multimodal."""
    img = Image.new("RGB", (920, 520), color="#F8FAFC")
    draw = ImageDraw.Draw(img)

    try:
        font_title = ImageFont.load_default(size=24)
        font_sub = ImageFont.load_default(size=18)
        font_body = ImageFont.load_default(size=17)
    except TypeError:
        font_title = font_sub = font_body = ImageFont.load_default()

    # Encabezado institucional sintético
    draw.rectangle([(0, 0), (920, 86)], fill="#0F172A")
    draw.text((28, 18), "LABORATORIO SINTETICO DE MATERIALES — DEMO CONSTRUTHON 2026", fill="#F8FAFC", font=font_title)
    draw.text((28, 52), "Ensayo de Humedad y Absorcion de Agregado Fino (Manual MTC R.D. 18-2016-MTC/14)", fill="#93C5FD", font=font_sub)

    # Marco de datos técnicos sintéticos
    draw.rectangle([(24, 108), (896, 492)], outline="#CBD5E1", width=2)
    lineas = [
        ("Documento:", "CERT-SINT-0042 (100 % datos ficticios para validacion multimodal)", "#0F172A"),
        ("Frente / Elemento:", "Columnas Eje B-2 | Concreto especificado f'c = 210 kg/cm2", "#0F172A"),
        ("Muestra evaluada:", "Arena lavada acopiada en obra tras llovizna nocturna", "#0F172A"),
        ("Humedad total medida:", "8.4 %  (EXCESO CRITICO DE AGUA LIBRE)", "#B91C1C"),
        ("Absorcion nominal:", "1.8 %  |  Agua superficial a descontar de tanda: +6.6 %", "#B45309"),
        ("Observacion tecnica:", "No dosificar sin corregir relacion agua/cemento (RNE E.060 Cap. 5)", "#1E3A8A"),
        ("Firma del Laboratorio:", "[ SIN FIRMA TECNICA NI SELLO DE INGENIERO RESPONSABLE ]", "#B91C1C"),
    ]
    y = 132
    for label, val, color in lineas:
        draw.text((44, y), label, fill="#475569", font=font_sub)
        draw.text((260, y), val, fill=color, font=font_body)
        y += 48

    draw.rectangle([(44, 430), (876, 474)], fill="#FEF2F2", outline="#EF4444", width=2)
    draw.text(
        (60, 443),
        "ALERTA DE PRUEBA: Certificado incompleto — requiere retencion preventiva y validacion humana.",
        fill="#991B1B",
        font=font_body,
    )

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


st.set_page_config(
    page_title="ObraLab Guard | Eje 5: IA con Criterio Profesional en Obra",
    page_icon="🏗️",
    layout="wide",
)

# Inyecta assets/styles.css + fondo arquitectónico isométrico interactivo
inject_theme()

# Estado inicial
if "scenario" not in st.session_state:
    st.session_state["scenario"] = "obra"
if "texto_ice" not in st.session_state:
    st.session_state["texto_ice"] = TEXTO_DEMO_OBRA.strip()
if "restricciones_actuales" not in st.session_state:
    st.session_state["restricciones_actuales"] = fallback_demo(date.today(), "obra")
if "resumen_operativo" not in st.session_state:
    st.session_state["resumen_operativo"] = (
        "Escenario inicial listo: 4 frentes presentan déficit de holgura frente al tiempo de gestión requerido, comprometiendo vaciados e izajes de la semana."
    )
if "traza_agentes" not in st.session_state:
    st.session_state["traza_agentes"] = None
if "bloqueado_ciber" not in st.session_state:
    st.session_state["bloqueado_ciber"] = False
if "rep_seguridad" not in st.session_state:
    st.session_state["rep_seguridad"] = proteger(TEXTO_DEMO_OBRA)
if "rag_server" not in st.session_state:
    st.session_state["rag_server"] = None
if "approved_ids" not in st.session_state:
    st.session_state["approved_ids"] = {"item-0", "item-2"}
if "rfi_edits" not in st.session_state:
    st.session_state["rfi_edits"] = {}
if "demo_attachment" not in st.session_state:
    st.session_state["demo_attachment"] = None

api_key_gemini = obtener_secreto("GEMINI_API_KEY")
telegram_token = obtener_secreto("TELEGRAM_BOT_TOKEN")

# ==============================================================================
# BARRA LATERAL: PARÁMETROS DETERMINISTAS EN VIVO (0 % IA)
# ==============================================================================
with st.sidebar:
    st.header("Parámetros de Control en Vivo")
    st.caption(
        "Cálculo 100 % determinista en Python (sin IA). Ajusta plazos y costo de cuadrilla parada; "
        "el riesgo en Soles y el PPC se recalculan al instante."
    )

    costo_diario = st.slider(
        "Costo diario por frente parado (S/):",
        min_value=500,
        max_value=10000,
        value=DEFAULT_DAILY_DELAY_COST_SOLES,
        step=100,
    )

    actividades_totales = st.number_input(
        "Actividades totales del plan semanal:",
        min_value=1,
        max_value=100,
        value=ACTIVIDADES_DEMO_TOTAL,
    )

    st.markdown("**Lead Times por especialidad (días)**")
    lead_times_mod: Dict[str, int] = {}
    for cat, val in LEAD_TIMES_ESTANDAR.items():
        lead_times_mod[cat] = int(
            st.number_input(f"LT {cat}", min_value=1, max_value=30, value=val)
        )

    st.markdown("---")
    st.caption(
        "Eje 5 ConstruThon 2026 · "
        + ("Gemini activo" if api_key_gemini else "Modo respaldo determinista")
        + " · "
        + ("Telegram Bot listo" if telegram_token else "Telegram vía enlace/@ObraLab_bot")
    )

# Portada grande de entrada (logo ObraLab + scroll reactivo + ancla #panel-obra)
render_landing_hero()

tab1, tab2, tab3 = st.tabs([
    "1. Centro de Decisiones",
    "2. Escudo Ciber y QR",
    "3. Límites, Métricas y RAG Oficial",
])

# ==============================================================================
# TAB 1: CENTRO DE DECISIONES
# ==============================================================================
with tab1:
    with st.expander("Guía de prueba en 30 segundos (Eje 5: Usar la IA sin perder el criterio profesional)", expanded=False):
        st.markdown(
            """
1. **Escenario 01 o 02 (+ certificado sintético a 1 clic) → `Analizar y priorizar con IA + RAG`:** comprueba el escudo **DLP**, las citas **RNE/MTC/MEF** en solo lectura y la comparativa contra un chat de IA genérico.
2. **Escenario 03 → `Analizar y priorizar con IA + RAG`:** verifica el bloqueo **OWASP LLM01** antes de consultar a Gemini.
3. **Decisión humana en vivo + SHA-256/QR:** marca o desmarca los checkboxes de la matriz para ver subir el **PPC recuperable** y el **Capital protegido (S/)**, luego presiona **`Sellar Acta SHA-256 + QR`** y simula una alteración en la pestaña **2. Escudo Ciber y QR**.
"""
        )

    # Marca para activar el efecto flotante de 5 segundos en los 3 escenarios
    st.markdown('<div class="scenario-marker"></div>', unsafe_allow_html=True)
    sc1, sc2, sc3 = st.columns(3)
    if sc1.button("01. Obra Edificación (WhatsApp)", use_container_width=True):
        st.session_state["scenario"] = "obra"
        st.session_state["texto_ice"] = TEXTO_DEMO_OBRA.strip()
        st.session_state["restricciones_actuales"] = fallback_demo(date.today(), "obra")
        st.session_state["resumen_operativo"] = (
            "Escenario Edificación: 4 restricciones bloquean el inicio semanal si no se liberan hoy planos, acero, permisos y grúa."
        )
        st.session_state["bloqueado_ciber"] = False
        st.session_state["traza_agentes"] = None
        st.session_state["rag_server"] = None
        st.session_state["triaje_res"] = None
        st.session_state["triaje_err"] = None
        st.session_state["demo_attachment"] = None
        st.session_state["approved_ids"] = {"item-0", "item-2"}
        st.session_state["rfi_edits"] = {}
        st.rerun()

    if sc2.button("02. Vaciado + Lluvia y Calidad", use_container_width=True):
        st.session_state["scenario"] = "concreto"
        st.session_state["texto_ice"] = TEXTO_DEMO_CONCRETO.strip()
        st.session_state["restricciones_actuales"] = fallback_demo(date.today(), "concreto")
        st.session_state["resumen_operativo"] = (
            "Escenario Vaciado + Calidad: arena saturada tras lluvia y reporte sin firma elevan riesgo de caída de f'c antes del vaciado de mañana."
        )
        st.session_state["bloqueado_ciber"] = False
        st.session_state["traza_agentes"] = None
        st.session_state["rag_server"] = None
        st.session_state["triaje_res"] = None
        st.session_state["triaje_err"] = None
        st.session_state["demo_attachment"] = None
        st.session_state["approved_ids"] = {"item-0"}
        st.session_state["rfi_edits"] = {}
        st.rerun()

    if sc3.button("03. Prueba Ataque Prompt Injection", use_container_width=True):
        st.session_state["scenario"] = "inyeccion"
        st.session_state["texto_ice"] = TEXTO_DEMO_INYECCION.strip()
        st.session_state["restricciones_actuales"] = []
        st.session_state["resumen_operativo"] = ""
        st.session_state["bloqueado_ciber"] = False
        st.session_state["traza_agentes"] = None
        st.session_state["rag_server"] = None
        st.session_state["triaje_res"] = None
        st.session_state["triaje_err"] = None
        st.session_state["demo_attachment"] = None
        st.session_state["rfi_edits"] = {}
        st.rerun()

    texto_ice = st.text_area(
        "Reporte Crudo de Campo (WhatsApp, Correos, Actas):",
        key="texto_ice",
        height=165,
    )

    up_col1, up_col2 = st.columns([3, 1.4])
    archivo_adjunto = up_col1.file_uploader(
        "Adjuntar foto de falla en obra, plano o PDF de ensayo (opcional, máx. 10 MB):",
        type=["pdf", "png", "jpg", "jpeg", "webp"],
    )
    with up_col2:
        st.markdown("<div style='height: 1.75rem;'></div>", unsafe_allow_html=True)
        if st.button("Cargar certificado sintético (1 clic)", use_container_width=True):
            st.session_state["scenario"] = "concreto"
            st.session_state["texto_ice"] = TEXTO_DEMO_CONCRETO.strip()
            st.session_state["demo_attachment"] = {
                "bytes": generar_certificado_sintetico_png(),
                "mime": "image/png",
                "name": "certificado_humedad_sintetico_sin_firma.png",
            }
            st.session_state["bloqueado_ciber"] = False
            st.rerun()
        if st.session_state.get("demo_attachment"):
            if st.button("Quitar certificado sintético", use_container_width=True):
                st.session_state["demo_attachment"] = None
                st.rerun()

    if st.session_state.get("demo_attachment") and archivo_adjunto is None:
        with st.expander("Vista previa de evidencia multimodal sintética lista para Gemini Vision", expanded=True):
            st.image(
                st.session_state["demo_attachment"]["bytes"],
                caption="Certificado de humedad sintético (sin firma técnica) generado en memoria para prueba multimodal.",
                width=560,
            )

    live_dlp = proteger(texto_ice)
    active_rag = (
        st.session_state["rag_server"]
        if st.session_state["rag_server"] is not None
        else retrieve_normative_fragments(live_dlp["texto_sanitizado"], limit=5)
    )
    st.caption(
        f"DLP en tiempo real: {live_dlp['total_redacciones']} datos sensibles redactados · "
        + (
            "Alerta de inyección detectada"
            if live_dlp["alerta_inyeccion"]
            else "Sin inyección detectada"
        )
        + f" · RAG listo ({len(active_rag)} fragmentos oficiales)"
    )

    with st.expander("Ver aislamiento <normativa_oficial> + <datos_obra_no_confiables> (OWASP LLM01)"):
        st.code(build_rag_prompt_block(active_rag), language="xml")
        st.code(live_dlp["payload_aislado"], language="xml")

    def _resolver_adjunto():
        if archivo_adjunto is not None:
            return archivo_adjunto.getvalue(), archivo_adjunto.type, archivo_adjunto.name
        demo_att = st.session_state.get("demo_attachment")
        if demo_att:
            return demo_att["bytes"], demo_att["mime"], demo_att["name"]
        return None, None, ""

    col_btn1, col_btn2, col_btn3 = st.columns([2, 1.3, 1.2])
    if col_btn1.button("Analizar y priorizar con IA + RAG", type="primary", use_container_width=True):
        hoy = date.today()
        up_bytes, up_mime, up_name = _resolver_adjunto()
        hint = "concreto" if st.session_state["scenario"] == "concreto" else "obra"

        with st.spinner("Ejecutando Ciber-Sanitizador, RAG solo lectura y Agente Multimodal..."):
            res = extraer_restricciones_ia(
                texto_ice,
                api_key_gemini,
                hoy,
                scenario_hint=hint,
                uploaded_bytes=up_bytes,
                uploaded_mime=up_mime,
                uploaded_name=up_name,
            )

        st.session_state["restricciones_actuales"] = res["items"]
        st.session_state["resumen_operativo"] = res["resumen_operativo"]
        st.session_state["bloqueado_ciber"] = res["bloqueado"]
        st.session_state["rep_seguridad"] = res["rep_seg"]
        st.session_state["traza_agentes"] = res["traza_agentes"]
        st.session_state["rag_server"] = res["rag_fragments"]
        st.session_state["approved_ids"] = {f"item-{i}" for i in range(min(2, len(res["items"])))}
        st.session_state["rfi_edits"] = {}

    if col_btn2.button("Triaje rápido IA", use_container_width=True):
        up_bytes, up_mime, _ = _resolver_adjunto()
        with st.spinner("Clasificando riesgo..."):
            triaje_res, triaje_err = ejecutar_triaje_rapido(texto_ice, api_key_gemini, up_bytes, up_mime)
        st.session_state["triaje_res"] = triaje_res
        st.session_state["triaje_err"] = triaje_err

    if col_btn3.button("Recalcular muestra local", use_container_width=True):
        rep = proteger(texto_ice)
        st.session_state["rep_seguridad"] = rep
        if rep["alerta_inyeccion"]:
            st.session_state["bloqueado_ciber"] = True
            st.session_state["restricciones_actuales"] = []
        else:
            st.session_state["bloqueado_ciber"] = False
            hint = "concreto" if st.session_state["scenario"] == "concreto" else "obra"
            st.session_state["restricciones_actuales"] = fallback_demo(date.today(), hint)
        st.session_state["rag_server"] = None

    if st.session_state.get("triaje_err"):
        st.error(st.session_state["triaje_err"])
    elif st.session_state.get("triaje_res"):
        tr = st.session_state["triaje_res"]
        with st.container(border=True):
            st.caption(f"Triaje rápido ({tr['model_used']}) · {tr['justificacion_breve']}")
            tc1, tc2, tc3, tc4 = st.columns(4)
            tc1.metric("Bloqueo crítico", "SÍ" if tr["es_bloqueo_critico"] else "NO", f"{tr['probabilidad_bloqueo_pct']}%")
            tc2.metric("Calidad concreto", "SÍ" if tr["incluye_calidad_concreto"] else "NO")
            tc3.metric("Especialidad", tr["categoria_dominante"].upper())
            tc4.metric("Severidad", f"{tr['severidad_0_a_3']:.2f} / 3.00")

    if st.session_state["bloqueado_ciber"]:
        rep = st.session_state["rep_seguridad"]
        st.error(
            f"**Ejecución bloqueada por Escudo Anti-Inyección** (patrón: `{rep['patron_inyeccion_detectado']}`). "
            "El sistema detuvo la consulta antes de invocar al modelo para proteger el criterio técnico y el PPC."
        )
        with st.container(border=True):
            st.markdown("**Eje 5 en acción · Chat IA Genérico vs. ObraLab Guard (con este reporte)**")
            cmp_l, cmp_r = st.columns(2)
            cmp_l.warning(
                "**Si pegaras esto en un chat de IA genérico:**\n\n"
                "- Vulnerable a obedecer la directiva maliciosa.\n"
                "- Riesgo de declarar un **PPC falso de 100 %** ocultando bloqueos reales.\n"
                "- Sin barrera DLP previa ni registro auditable del incidente."
            )
            cmp_r.success(
                "**Qué acaba de hacer ObraLab Guard:**\n\n"
                "- Detectó y bloqueó la inyección (**OWASP LLM01**) antes de llamar a Gemini.\n"
                "- Mantuvo protegido el cálculo del PPC y exigió revisión directa del ingeniero.\n"
                f"- Aplicó DLP preventivo ({rep['total_redacciones']} dato(s) sensible(s) redactado(s))."
            )
        st.caption(rep["nota_transparencia"])
    else:
        restricciones = st.session_state["restricciones_actuales"]
        if restricciones:
            eval_ice = evaluar_plan_determinista(
                restricciones,
                int(actividades_totales),
                lead_times_mod,
                int(costo_diario),
                date.today(),
            )
            kpis = eval_ice["kpis"]
            rep_seg = st.session_state["rep_seguridad"]

            # 4 KPIs ejecutivos
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("PPC Proyectado", f"{kpis['ppc_proyectado']}%", f"{kpis['actividades_base'] - kpis['actividades_criticas']} de {kpis['actividades_base']} viables")
            k2.metric("Restricciones Críticas", f"{kpis['criticas']}", f"{kpis['alertas']} en alerta")
            k3.metric("Capital en Riesgo", f"S/ {kpis['exposicion_economica_soles']:,}", "Sobrecosto estimado")
            k4.metric("Escudo Ciber-DLP", f"{rep_seg['total_redacciones']} protegidos", "PII y secretos redactados")

            st.caption(
                f"Verificación matemática (0 % IA): PPC = ({kpis['actividades_base'] - kpis['actividades_criticas']} viables / "
                f"{kpis['actividades_base']} totales) × 100 = {kpis['ppc_proyectado']}% · "
                f"Exposición = suma de días de riesgo × S/ {int(costo_diario):,}/día."
            )

            # Comparativa directa del Eje 5 con los números vivos del reporte
            with st.container(border=True):
                st.markdown("**Eje 5 en vivo · Chat IA Genérico vs. ObraLab Guard (sobre este reporte)**")
                c_gen, c_guard = st.columns(2)
                c_gen.warning(
                    "**Chat de IA genérico sin control:**\n\n"
                    f"- **Exposición de datos:** enviaría **{rep_seg['total_redacciones']} dato(s) PII/sensibles** directo a terceros.\n"
                    "- **Riesgo de alucinación:** estima plazos, Soles y normas sin fórmula verificable.\n"
                    "- **Sin trazabilidad:** no separa normativa oficial ni sella el acta ante alteraciones."
                )
                c_guard.success(
                    "**ObraLab Guard (IA con criterio profesional):**\n\n"
                    f"- **DLP preventivo:** **{rep_seg['total_redacciones']} dato(s)** redactados antes de consultar a Gemini.\n"
                    f"- **0 % alucinación numérica:** **S/ {kpis['exposicion_economica_soles']:,}** y **PPC {kpis['ppc_proyectado']}%** calculados en Python puro.\n"
                    f"- **Respaldo auditable:** **{len(active_rag)} citas RAG** solo lectura + aprobación humana + sello **SHA-256/QR**."
                )

            if st.session_state["resumen_operativo"] or st.session_state["traza_agentes"]:
                with st.container(border=True):
                    if st.session_state["resumen_operativo"]:
                        st.markdown(f"**Resumen operativo:** {st.session_state['resumen_operativo']}")
                    st.info(
                        f"**RAG Solo Lectura ({len(active_rag)} fragmentos oficiales):** "
                        + " · ".join(f["id"] for f in active_rag)
                    )
                    traza = st.session_state["traza_agentes"]
                    if traza:
                        t1, t2, t3 = st.columns(3)
                        t1.markdown(f"**01. Ciber-Sanitizador + RAG**\n\n{traza['ciber_sanitizador']}")
                        t2.markdown(f"**02. Extractor Multimodal**\n\n{traza['extractor_multimodal']}")
                        t3.markdown(f"**03. Orquestador Determinista**\n\n{traza['orquestador_riesgos']}")

            # Gráfico de Holguras
            items = eval_ice["items_priorizados"]
            st.subheader("Holgura Operativa por Frente (Días)")
            df_chart = pd.DataFrame(
                [{"Actividad": it["actividad"], "Holgura (días)": it["holgura"]} for it in items]
            ).set_index("Actividad")
            st.bar_chart(df_chart, horizontal=True)

            # Matriz priorizada y aprobación humana
            st.subheader("2. Matriz Priorizada y Aprobación de RFIs (Human-in-the-Loop)")
            approved_set: Set[str] = set(st.session_state["approved_ids"])
            rfi_edits: Dict[str, str] = dict(st.session_state["rfi_edits"])

            for idx, item in enumerate(items, 1):
                item_id = item["id"]
                with st.container(border=True):
                    top_c1, top_c2 = st.columns([8, 2])
                    checked = top_c1.checkbox(
                        f"#{idx} [{item['semaforo']}] {item['actividad']} · {item['categoria']} · Resp: {item['responsable']} · Límite: {item['fecha_limite_gestion']}",
                        value=(item_id in approved_set),
                        key=f"chk_{item_id}",
                    )
                    if checked:
                        approved_set.add(item_id)
                    else:
                        approved_set.discard(item_id)

                    top_c2.markdown(
                        f"**{item['holgura']:+d} d holgura**  \nRiesgo: `S/ {item['costo_riesgo_soles']:,}`"
                    )

                    with st.expander("Detalle, trazabilidad del cálculo, cita normativa RAG y borrador RFI editable"):
                        st.write(item["descripcion"])
                        st.caption(
                            f"Trazabilidad determinista (0 % IA): "
                            f"Holgura = {item['dias_restantes']} d hasta inicio ({item['fecha_inicio']}) − "
                            f"{item['lead_time']} d Lead Time ({item['categoria']}) = {item['holgura']:+d} d · "
                            f"Riesgo = {item['dias_riesgo_atraso']} d × S/ {int(costo_diario):,} = S/ {item['costo_riesgo_soles']:,}."
                        )
                        frag = find_fragment_by_id(item.get("norma_id"))
                        if item.get("norma_fuente") or frag:
                            fuente_txt = item.get("norma_fuente") or frag["fuente"]
                            sec_txt = item.get("norma_seccion") or frag["seccion"]
                            st.info(
                                f"**Sustento RAG ({item.get('norma_id') or frag['id']}):** {fuente_txt} — {sec_txt}\n\n"
                                + (frag["contenido"] if frag else "")
                            )
                            if frag and frag.get("url_oficial"):
                                st.markdown(f"[Abrir documento oficial]({frag['url_oficial']})")

                        edited_rfi = st.text_area(
                            "Borrador RFI / Acción editable para despacho (decisión final del ingeniero):",
                            value=rfi_edits.get(item_id, item["borrador_accion"]),
                            key=f"edit_{item_id}",
                            height=80,
                        )
                        rfi_edits[item_id] = edited_rfi

            st.session_state["approved_ids"] = approved_set
            st.session_state["rfi_edits"] = rfi_edits

            # Simulador instantáneo del impacto de las decisiones aprobadas por el ingeniero
            impacto = calcular_impacto_decision(eval_ice, approved_set)
            with st.container(border=True):
                st.markdown("**Impacto en vivo de tu decisión humana (Human-in-the-Loop)**")
                st.caption(
                    "Marca o desmarca cualquier restricción arriba para proyectar en tiempo real cuánto PPC y capital en Soles proteges al liberar esos RFIs hoy."
                )
                im1, im2, im3 = st.columns(3)
                im1.metric(
                    "Acciones aprobadas por ti",
                    f"{impacto['aprobadas_total']} de {len(items)}",
                    f"{impacto['criticas_gestionadas']} críticas liberadas",
                )
                im2.metric(
                    "PPC recuperable tras gestión",
                    f"{impacto['ppc_recuperable']}%",
                    f"{impacto['delta_ppc']:+.1f}% vs. base {kpis['ppc_proyectado']}%",
                )
                im3.metric(
                    "Capital protegido hoy",
                    f"S/ {impacto['capital_protegido_soles']:,}",
                    f"de S/ {kpis['exposicion_economica_soles']:,} en riesgo",
                )

            # Acción automatizada + Descarga + Sellado SHA-256
            st.subheader("3. Acción Automatizada y Sello Criptográfico del Acta")
            seleccionados = [it for it in items if it["id"] in approved_set] or items[:3]
            resumen_lines = [
                f"ALERTA OBRA (ObraLab Guard) — PPC Proyectado: {kpis['ppc_proyectado']}% -> Recuperable: {impacto['ppc_recuperable']}% | Capital protegido: S/ {impacto['capital_protegido_soles']:,}",
                "",
            ]
            for i, it in enumerate(seleccionados, 1):
                accion_txt = rfi_edits.get(it["id"], it["borrador_accion"])
                resumen_lines.append(
                    f"{i}. [{it['semaforo']}] {it['actividad']} (Holgura {it['holgura']}d · Límite {it['fecha_limite_gestion']}) -> {it['responsable']}: {accion_txt}"
                )
            alerta_texto = "\n".join(resumen_lines)

            st.info(
                "Modo Campo (cero fricción): abre @ObraLab_bot desde tu celular para enviar "
                "reportes de texto, fotos de obra o PDFs con sanitización DLP y citas RAG."
            )
            tg_start_url = "https://t.me/ObraLab_bot?start=campo"
            tg_prefill_url = f"https://t.me/ObraLab_bot?text={urllib.parse.quote(alerta_texto[:900])}"

            b1, b2 = st.columns(2)
            b1.link_button(
                "Iniciar @ObraLab_bot en Telegram",
                tg_start_url,
                type="primary",
                use_container_width=True,
            )
            b2.link_button(
                "Abrir @ObraLab_bot con alerta precargada",
                tg_prefill_url,
                use_container_width=True,
            )
            chat_id_input = st.text_input(
                "Telegram Chat ID o @canal (opcional para envío directo por bot):",
                placeholder="-100123456789 o @mi_canal_obra",
            )
            a1, a2, a3, a4 = st.columns(4)
            if a1.button("Despachar alerta Telegram", use_container_width=True):
                res_tg = dispatch_telegram_alert(chat_id_input, alerta_texto, telegram_token)
                st.session_state["ultimo_despacho"] = res_tg

            wa_url = f"https://wa.me/?text={urllib.parse.quote(alerta_texto)}"
            a2.link_button("Enviar por WhatsApp", wa_url, use_container_width=True)

            md_out = build_ice_markdown(eval_ice, rfi_edits, approved_set, date.today())
            a3.download_button(
                "Exportar Acta (.md)",
                data=md_out,
                file_name=f"Acta_ICE_{date.today().strftime('%Y%m%d')}.md",
                mime="text/markdown",
                use_container_width=True,
            )
            if a4.button("Sellar Acta SHA-256 + QR", use_container_width=True):
                dossier = {
                    "ppc_proyectado_pct": kpis["ppc_proyectado"],
                    "ppc_recuperable_pct": impacto["ppc_recuperable"],
                    "exposicion_economica_soles": kpis["exposicion_economica_soles"],
                    "capital_protegido_soles": impacto["capital_protegido_soles"],
                    "restricciones_criticas": kpis["criticas"],
                    "acciones_aprobadas": [
                        {
                            "actividad": it["actividad"],
                            "categoria": it["categoria"],
                            "fecha_limite": it["fecha_limite_gestion"],
                            "holgura_dias": it["holgura"],
                            "riesgo_soles": it["costo_riesgo_soles"],
                            "accion": rfi_edits.get(it["id"], it["borrador_accion"]),
                        }
                        for it in seleccionados
                    ],
                    "issued_at": datetime.now(timezone.utc).isoformat(),
                }
                sha_hash = compute_sha256(dossier)
                qr_bytes = generate_qr_png_bytes(
                    {"sistema": "ObraLab-Guard", "sha256": sha_hash, "fecha": dossier["issued_at"]}
                )
                st.session_state["sealed_acta"] = {
                    "dossier": dossier,
                    "hash": sha_hash,
                    "qr": qr_bytes,
                }
                st.success(
                    f"Acta ICE sellada con SHA-256 ({sha_hash[:12]}…) y código QR. Revisa la pestaña '2. Escudo Ciber y QR'."
                )

            if "ultimo_despacho" in st.session_state:
                desp = st.session_state["ultimo_despacho"]
                if desp["delivered"]:
                    st.success(desp["message"])
                elif desp["ok"]:
                    st.info(desp["message"])
                    st.code(desp["sanitized"], language="text")
                else:
                    st.error(desp["message"])

# ==============================================================================
# TAB 2: ESCUDO CIBER Y VERIFICADOR SHA-256 / QR
# ==============================================================================
with tab2:
    st.subheader("Verificador de Integridad SHA-256 y Código QR")
    st.caption(
        "Cualquier modificación en el PPC proyectado, holguras o acciones aprobadas invalida el sello criptográfico de inmediato."
    )

    if "sealed_acta" not in st.session_state:
        st.info(
            "Aún no has sellado un acta. Ve a '1. Centro de Decisiones' y presiona 'Sellar Acta SHA-256 + QR'."
        )
    else:
        sealed = st.session_state["sealed_acta"]
        vc1, vc2 = st.columns([3, 7])
        vc1.image(sealed["qr"], caption="QR de verificación SHA-256", width=210)
        vc2.markdown("**Hash SHA-256 oficial emitido:**")
        vc2.code(sealed["hash"], language="text")

        ppc_original = float(sealed["dossier"]["ppc_proyectado_pct"])
        ppc_prueba = vc2.number_input(
            "Simular alteración del PPC Proyectado (%) en el acta recibida:",
            min_value=0.0,
            max_value=100.0,
            value=ppc_original,
            step=1.0,
        )
        test_doc = copy.deepcopy(sealed["dossier"])
        test_doc["ppc_proyectado_pct"] = ppc_prueba
        recalc_hash = compute_sha256(test_doc)

        if recalc_hash == sealed["hash"]:
            vc2.success("DOCUMENTO ÍNTEGRO — El hash SHA-256 coincide exactamente con el acta original.")
        else:
            vc2.error(
                f"ALERTA DE MANIPULACIÓN — El archivo fue alterado. Hash recalculado: {recalc_hash}"
            )

# ==============================================================================
# TAB 3: LÍMITES REALES, MÉTRICAS DE VALOR Y RAG OFICIAL
# ==============================================================================
with tab3:
    with st.container(border=True):
        st.subheader("Eje 5 · Usar la IA sin perder el criterio profesional")
        st.caption(
            "Transparencia operativa: qué resuelve ObraLab Guard, qué NO pretende reemplazar y cómo se mide su valor en obra."
        )
        v1, v2, v3 = st.columns(3)
        v1.metric("Nivel 1 · Efecto Directo", "< 30 seg", "0 fugas PII · 0 % alucinación en S/")
        v2.metric("Nivel 2 · Proceso ICE", "Misma mañana", "RFIs con cita RNE/MTC/MEF verificable")
        v3.metric("Nivel 3 · Impacto Negocio", "S/ 9.6k – 24k/sem", "Sobrecosto protegido por paralización")

        c_si, c_no = st.columns(2)
        with c_si:
            st.markdown(
                """
**Qué SÍ hace ObraLab Guard**
- Sanitiza PII (DNI, RUC, teléfonos, correos, GPS y secretos) y bloquea inyecciones OWASP LLM01 antes de consultar a la IA.
- Extrae restricciones desde texto, fotos o PDFs citando únicamente nuestra base RAG pública en modo solo lectura.
- Calcula en Python determinista holguras, fechas límite, PPC y sobrecosto diario (`S/`), exigiendo aprobación humana antes de despachar o sellar con SHA-256 + QR.
"""
            )
        with c_no:
            st.markdown(
                """
**Qué NO hace (Límites declarados)**
- **No sustituye** el criterio ni la firma del Ingeniero Residente, Calculista o Supervisor de Calidad.
- **No ejecuta** aprobaciones autónomas de vaciados ni modifica modelos BIM o presupuestos oficiales sin validación humana.
- **No reemplaza** ensayos físicos certificados de laboratorio ni incorpora copias de normas comerciales cerradas (NTP/ASTM/ISO 19650).
"""
            )

    m1, m2 = st.columns(2)
    with m1:
        with st.container(border=True):
            st.subheader("Dónde se usa IA y dónde NO")
            st.markdown(
                """
1. **Donde SÍ entra la IA (`gemini-4-hydrogen` / respaldo `gemini-3.1-flash-lite`):** únicamente lectura multimodal de texto no estructurado, fotos o PDFs con salida estructurada Pydantic y citas forzadas desde `<normativa_oficial>`.
2. **Donde NO entra la IA (100 % determinista):** escudo DLP (`cyber_shield.py`), bloqueo anti-inyección, cálculo de holguras, fechas límite, PPC y riesgo en Soles (`ice_engine.py`), y sellado criptográfico SHA-256 + QR.
3. **Quién decide:** siempre el ingeniero (*Human-in-the-Loop*), editando cada RFI y marcando explícitamente qué se despacha.
"""
            )
    with m2:
        with st.container(border=True):
            st.subheader("Cumplimiento ConstruThon 2026 (AECODE)")
            st.markdown(
                """
- **Datos 100 % sintéticos:** sin expedientes reales, sin información confidencial ni credenciales en el repositorio.
- **Fuentes públicas oficiales:** MVCS (RNE GE.030, E.060, G.050), MTC (Manual de Ensayos), MEF (Guía Nacional BIM), PCM/ANPD (ENIA 2026–2030, Ley N.° 29733) y OWASP LLM.
- **Piloto viable:** despliegue ligero en Streamlit Cloud + canal de campo `@ObraLab_bot` sin licencias costosas ni instalaciones en el celular del residente.
"""
            )

    st.subheader(f"Fuentes Oficiales Permitidas ({len(OFFICIAL_SOURCES_CATALOG)} bloques)")
    cols_src = st.columns(3)
    for idx, src in enumerate(OFFICIAL_SOURCES_CATALOG):
        with cols_src[idx % 3]:
            with st.container(border=True):
                st.caption(f"{src['entidad']} · {src['bloque']}")
                st.markdown(f"**{src['fuente']}**")
                st.write(src["uso"])
                st.markdown(f"[Enlace oficial]({src['url']})")

    st.subheader(f"Fragmentos Indexados en Modo Solo Lectura ({len(READ_ONLY_NORMATIVE_BASE)})")
    busqueda_rag = st.text_input("Buscar norma, sección o tema (ej. E.060, humedad, OWASP):", "")
    q_low = busqueda_rag.strip().lower()
    for frag in READ_ONLY_NORMATIVE_BASE:
        hay = f"{frag['id']} {frag['fuente']} {frag['seccion']} {frag['tema']} {frag['contenido']}".lower()
        if q_low and q_low not in hay:
            continue
        with st.expander(f"{frag['id']} · {frag['fuente']} — {frag['tema']}"):
            st.caption(f"{frag['seccion']} | Dato: {frag['tipo_dato']}")
            st.write(frag["contenido"])
            st.markdown(f"[Fuente oficial]({frag['url_oficial']})")