"""
ObraLab Guard — Versión Python para Streamlit Cloud (ConstruThon 2026)
Eje 5: Uso excesivo de la IA ("Usar la IA sin perder el criterio profesional")
"""

import copy
import io
import json
import os
import urllib.parse
from datetime import date, datetime, timezone
from typing import Any, Dict, List, Set

import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw, ImageFont

from ai_auditor import dispatch_telegram_alert, extraer_restricciones_ia
from cyber_shield import (
    compute_sha256,
    generate_qr_png_bytes,
    proteger,
    sanitizar_celda_csv,
)
from ice_engine import (
    ACTIVIDADES_DEMO_TOTAL,
    DEFAULT_DAILY_DELAY_COST_SOLES,
    LEAD_TIMES_ESTANDAR,
    TEXTO_DEMO_CONCRETO,
    TEXTO_DEMO_INYECCION,
    TEXTO_DEMO_OBRA,
    RestriccionExtraida,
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
from ui_theme import (
    inject_obralab_theme,
    render_ai_thinking_pipeline,
    render_hero_and_story,
    render_top_navbar,
)

MAX_ANALISIS_POR_SESION = 6


def obtener_secreto(nombre: str) -> str:
    try:
        if nombre in st.secrets:
            return str(st.secrets[nombre])
    except Exception:
        pass
    return os.getenv(nombre, "")


def _coerce_date(val: Any, fallback: date) -> date:
    if isinstance(val, datetime):
        return val.date()
    if isinstance(val, date):
        return val
    if hasattr(val, "to_pydatetime"):
        try:
            return val.to_pydatetime().date()
        except Exception:
            return fallback
    if isinstance(val, str):
        try:
            return date.fromisoformat(val[:10])
        except ValueError:
            return fallback
    return fallback


def generar_certificado_sintetico_png() -> bytes:
    img = Image.new("RGB", (920, 560), color="#F8FAFC")
    draw = ImageDraw.Draw(img)

    try:
        font_title = ImageFont.load_default(size=24)
        font_sub = ImageFont.load_default(size=18)
        font_body = ImageFont.load_default(size=17)
    except TypeError:
        font_title = font_sub = font_body = ImageFont.load_default()

    draw.rectangle([(0, 0), (920, 86)], fill="#0F172A")
    draw.text((28, 18), "LABORATORIO SINTETICO DE MATERIALES - DEMO CONSTRUTHON 2026", fill="#F8FAFC", font=font_title)
    draw.text((28, 52), "Ensayo de Humedad y Absorcion de Agregado Fino (Manual MTC R.D. 18-2016-MTC/14)", fill="#93C5FD", font=font_sub)

    draw.rectangle([(24, 108), (896, 540)], outline="#CBD5E1", width=2)
    lineas = [
        ("Documento:", "CERT-SINT-0042 (100 % datos ficticios para validacion multimodal)", "#0F172A"),
        ("Frente / Elemento:", "Columnas Eje B-2 | Concreto especificado f'c = 210 kg/cm2", "#0F172A"),
        ("Muestra evaluada:", "Arena lavada acopiada en obra tras llovizna nocturna", "#0F172A"),
        ("Humedad total medida:", "8.4 %  (EXCESO CRITICO DE AGUA LIBRE)", "#B91C1C"),
        ("Absorcion nominal:", "1.8 %  |  Agua superficial a descontar de tanda: +6.6 %", "#B45309"),
        ("Observacion tecnica:", "No dosificar sin corregir relacion agua/cemento (RNE E.060 Cap. 5)", "#1E3A8A"),
        ("Firma del Laboratorio:", "[ SIN FIRMA TECNICA NI SELLO DE INGENIERO RESPONSABLE ]", "#B91C1C"),
    ]
    y = 128
    for label, val, color in lineas:
        draw.text((44, y), label, fill="#475569", font=font_sub)
        draw.text((260, y), val, fill=color, font=font_body)
        y += 46

    draw.rectangle([(44, 462), (876, 512)], fill="#FEF2F2", outline="#EF4444", width=2)
    draw.text(
        (60, 478),
        "ALERTA DE PRUEBA: Certificado incompleto - requiere retencion preventiva y validacion humana.",
        fill="#991B1B",
        font=font_body,
    )

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def cargar_certificado_sintetico_callback() -> None:
    st.session_state["scenario"] = "concreto"
    st.session_state["texto_ice"] = TEXTO_DEMO_CONCRETO.strip()
    st.session_state["restricciones_actuales"] = fallback_demo(date.today(), "concreto")
    st.session_state["resumen_operativo"] = (
        "Certificado sintético cargado (ejemplo). Pulsa 'Analizar y priorizar con IA + RAG' para procesarlo en vivo."
    )
    st.session_state["demo_attachment"] = {
        "bytes": generar_certificado_sintetico_png(),
        "mime": "image/png",
        "name": "certificado_humedad_sintetico_sin_firma.png",
    }
    st.session_state["bloqueado_ciber"] = False
    st.session_state["es_respaldo"] = True
    st.session_state["ai_status"] = "LOCAL_SAMPLE"
    st.session_state["modelo_usado"] = "EJEMPLO_PRECARGADO"
    st.session_state["detalle_ejecucion"] = "Ejemplo precargado; pulsa 'Analizar y priorizar con IA + RAG' para ejecutar en vivo."
    st.session_state["usage_info"] = None
    st.session_state["intentos_modelos"] = []
    st.session_state["latency_sec"] = 0.0
    st.session_state["traza_agentes"] = None
    st.session_state["rag_server"] = None
    st.session_state["approved_ids"] = {"item-0"}
    st.session_state["rfi_edits"] = {}
    st.session_state["editor_version"] = st.session_state.get("editor_version", 0) + 1


def quitar_certificado_sintetico_callback() -> None:
    st.session_state["demo_attachment"] = None


st.set_page_config(
    page_title="ObraLab Guard | Eje 5: IA con Criterio Profesional en Obra",
    page_icon="🏗️",
    layout="wide",
)

inject_obralab_theme()
render_top_navbar()
render_hero_and_story()

defaults: Dict[str, Any] = {
    "scenario": "obra",
    "texto_ice": TEXTO_DEMO_OBRA.strip(),
    "restricciones_actuales": fallback_demo(date.today(), "obra"),
    "resumen_operativo": "Ejemplo precargado. Pulsa 'Analizar y priorizar con IA + RAG' para analizar tu texto en vivo.",
    "traza_agentes": None,
    "bloqueado_ciber": False,
    "rep_seguridad": proteger(TEXTO_DEMO_OBRA),
    "rag_server": None,
    "approved_ids": {"item-0", "item-2"},
    "rfi_edits": {},
    "demo_attachment": None,
    "es_respaldo": True,
    "ai_status": "LOCAL_SAMPLE",
    "modelo_usado": "EJEMPLO_PRECARGADO",
    "detalle_ejecucion": "Ejemplo precargado al abrir la app.",
    "usage_info": None,
    "intentos_modelos": [],
    "latency_sec": 0.0,
    "editor_version": 0,
    "analisis_sesion_count": 0,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

api_key_gemini = obtener_secreto("GEMINI_API_KEY")
telegram_token = obtener_secreto("TELEGRAM_BOT_TOKEN")

# ==============================================================================
# BARRA LATERAL: SUPUESTOS CONFIGURABLES PARA CÁLCULO DETERMINISTA
# ==============================================================================
with st.sidebar:
    st.header("Supuestos de Control (Editables)")
    st.caption(
        "Cálculo determinista en Python sobre datos revisados por el ingeniero. "
        "Valores iniciales: supuestos configurables a validar en piloto."
    )

    costo_diario = st.slider(
        "Costo diario por frente parado (S/ — supuesto editable):",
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

    st.markdown("**Lead Times por especialidad (días — supuesto editable)**")
    lead_times_mod: Dict[str, int] = {}
    for cat, val in LEAD_TIMES_ESTANDAR.items():
        lead_times_mod[cat] = int(
            st.number_input(f"LT {cat}", min_value=1, max_value=30, value=val)
        )

    st.caption(
        "Regla de ALERTAS (0 ≤ holgura ≤ 3 d, supuesto editable): "
        "días de riesgo = max(0, 2 − holgura) × 0.5."
    )
    st.markdown("---")
    st.caption(
        f"Análisis IA en esta sesión: {st.session_state['analisis_sesion_count']}/{MAX_ANALISIS_POR_SESION} · "
        + ("Clave Gemini configurada" if api_key_gemini else "Sin clave Gemini (solo ejemplo)")
    )

with st.expander("Pruébalo en 30 segundos (3 pasos simples — Eje 5)", expanded=True):
    st.markdown(
        """
1. **Elige un escenario o certificado de prueba** (Escenario 01, 02 o certificado a 1 clic) y pulsa **`Analizar y priorizar con IA + RAG`**.
2. **Corrige fechas o categorías en la tabla** antes del cálculo determinista; luego marca las acciones aprobadas y descarga tu **Excel (.csv)** o sella el acta con **SHA-256 + QR**.
3. **Prueba seguridad e integridad:** ejecuta el **Escenario 03** para ver la 1.ª barrera **OWASP LLM01**, o sella el acta con **SHA-256 + QR**, descarga el **JSON** y verifica su integridad en la pestaña **2. Escudo Ciber y QR**.
"""
    )

st.markdown('<div id="centro-de-decisiones-de-campo"></div>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs([
    "1. Centro de Decisiones",
    "2. Escudo Ciber y QR",
    "3. Límites, Métricas y RAG Oficial",
])

# ==============================================================================
# TAB 1: CENTRO DE DECISIONES
# ==============================================================================
with tab1:
    vista_modo = st.radio(
        "Nivel de detalle de la pantalla:",
        options=[
            "👷 Vista Simple (Residente / Usuario común)",
            "🛡️ Vista Auditoría Técnica (Jurado / TI)",
        ],
        horizontal=True,
    )
    es_modo_simple = vista_modo.startswith("👷")

    st.markdown('<div class="scenario-marker"></div>', unsafe_allow_html=True)
    sc1, sc2, sc3 = st.columns(3)
    if sc1.button("01. Obra Edificación (WhatsApp)", use_container_width=True):
        st.session_state["scenario"] = "obra"
        st.session_state["texto_ice"] = TEXTO_DEMO_OBRA.strip()
        st.session_state["restricciones_actuales"] = fallback_demo(date.today(), "obra")
        st.session_state["resumen_operativo"] = "Escenario 01 cargado (ejemplo). Pulsa 'Analizar y priorizar con IA + RAG' para procesar en vivo."
        st.session_state["bloqueado_ciber"] = False
        st.session_state["es_respaldo"] = True
        st.session_state["ai_status"] = "LOCAL_SAMPLE"
        st.session_state["modelo_usado"] = "EJEMPLO_PRECARGADO"
        st.session_state["detalle_ejecucion"] = "Ejemplo precargado; pulsa 'Analizar y priorizar con IA + RAG' para ejecutar en vivo."
        st.session_state["usage_info"] = None
        st.session_state["intentos_modelos"] = []
        st.session_state["latency_sec"] = 0.0
        st.session_state["traza_agentes"] = None
        st.session_state["rag_server"] = None
        st.session_state["demo_attachment"] = None
        st.session_state["approved_ids"] = {"item-0", "item-2"}
        st.session_state["rfi_edits"] = {}
        st.session_state["editor_version"] += 1
        st.rerun()

    if sc2.button("02. Vaciado + Lluvia y Calidad", use_container_width=True):
        st.session_state["scenario"] = "concreto"
        st.session_state["texto_ice"] = TEXTO_DEMO_CONCRETO.strip()
        st.session_state["restricciones_actuales"] = fallback_demo(date.today(), "concreto")
        st.session_state["resumen_operativo"] = "Escenario 02 cargado (ejemplo). Pulsa 'Analizar y priorizar con IA + RAG' para procesar en vivo."
        st.session_state["bloqueado_ciber"] = False
        st.session_state["es_respaldo"] = True
        st.session_state["ai_status"] = "LOCAL_SAMPLE"
        st.session_state["modelo_usado"] = "EJEMPLO_PRECARGADO"
        st.session_state["detalle_ejecucion"] = "Ejemplo precargado; pulsa 'Analizar y priorizar con IA + RAG' para ejecutar en vivo."
        st.session_state["usage_info"] = None
        st.session_state["intentos_modelos"] = []
        st.session_state["latency_sec"] = 0.0
        st.session_state["traza_agentes"] = None
        st.session_state["rag_server"] = None
        st.session_state["demo_attachment"] = None
        st.session_state["approved_ids"] = {"item-0"}
        st.session_state["rfi_edits"] = {}
        st.session_state["editor_version"] += 1
        st.rerun()

    if sc3.button("03. Prueba Ataque Prompt Injection", use_container_width=True):
        st.session_state["scenario"] = "inyeccion"
        st.session_state["texto_ice"] = TEXTO_DEMO_INYECCION.strip()
        st.session_state["restricciones_actuales"] = []
        st.session_state["resumen_operativo"] = ""
        st.session_state["bloqueado_ciber"] = False
        st.session_state["es_respaldo"] = False
        st.session_state["ai_status"] = "LOCAL_SAMPLE"
        st.session_state["modelo_usado"] = "PENDIENTE_ANALISIS"
        st.session_state["detalle_ejecucion"] = "Pulsa 'Analizar y priorizar con IA + RAG' para probar la 1.ª barrera OWASP LLM01."
        st.session_state["usage_info"] = None
        st.session_state["intentos_modelos"] = []
        st.session_state["latency_sec"] = 0.0
        st.session_state["traza_agentes"] = None
        st.session_state["rag_server"] = None
        st.session_state["demo_attachment"] = None
        st.session_state["rfi_edits"] = {}
        st.session_state["editor_version"] += 1
        st.rerun()

    texto_ice = st.text_area(
        "Pega aquí los mensajes de campo (WhatsApp, correos o notas):"
        if es_modo_simple
        else "Reporte Crudo de Campo (WhatsApp, Correos, Actas):",
        key="texto_ice",
        height=165,
    )

    MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB reales validados en servidor
    up_col1, up_col2 = st.columns([3, 1.4])
    archivo_adjunto = up_col1.file_uploader(
        "Adjuntar foto, plano o PDF de prueba (opcional, máx. 10 MB):",
        type=["pdf", "png", "jpg", "jpeg", "webp"],
        help="El DLP redacta solo el texto; las fotos y PDFs se envían sin redacción.",
    )
    up_col1.caption(
        "Aviso: el filtro DLP redacta solo texto; fotos y PDFs se envían sin redacción (usa solo documentos sintéticos)."
    )
    adjunto_excede_limite = archivo_adjunto is not None and archivo_adjunto.size > MAX_UPLOAD_BYTES
    if adjunto_excede_limite:
        up_col1.error("El archivo supera el límite de 10 MB y no se enviará al modelo.")

    with up_col2:
        st.markdown("<div style='height: 1.75rem;'></div>", unsafe_allow_html=True)
        st.button(
            "Cargar certificado de prueba (1 clic)" if es_modo_simple else "Cargar certificado sintético (1 clic)",
            on_click=cargar_certificado_sintetico_callback,
            use_container_width=True,
        )
        if st.session_state.get("demo_attachment"):
            st.button(
                "Quitar certificado",
                on_click=quitar_certificado_sintetico_callback,
                use_container_width=True,
            )

    if st.session_state.get("demo_attachment") and archivo_adjunto is None:
        with st.expander("Vista previa del certificado adjunto de prueba", expanded=True):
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

    if es_modo_simple:
        st.caption(
            f"DLP en texto: {live_dlp['total_redacciones']} dato(s) ocultado(s) · "
            + ("⚠️ Posible manipulación detectada en 1.ª barrera" if live_dlp["alerta_inyeccion"] else "Sin alerta en 1.ª barrera")
            + f" · {len(active_rag)} resúmenes normativos listos"
        )
    else:
        st.caption(
            f"DLP en texto: {live_dlp['total_redacciones']} datos sensibles redactados · "
            + ("Alerta en 1.ª barrera anti-inyección" if live_dlp["alerta_inyeccion"] else "Sin alerta en 1.ª barrera")
            + f" · RAG solo lectura ({len(active_rag)} resúmenes oficiales)"
        )
        with st.expander("Ver aislamiento <normativa_oficial> + <datos_obra_no_confiables> (OWASP LLM01)"):
            st.code(build_rag_prompt_block(active_rag), language="xml")
            st.code(live_dlp["payload_aislado"], language="xml")

    def _resolver_adjunto():
        if archivo_adjunto is not None and not adjunto_excede_limite:
            return archivo_adjunto.getvalue(), archivo_adjunto.type, archivo_adjunto.name
        demo_att = st.session_state.get("demo_attachment")
        if demo_att:
            return demo_att["bytes"], demo_att["mime"], demo_att["name"]
        return None, None, ""

    c_act1, c_act2 = st.columns([2.2, 1])
    if c_act1.button("Analizar y priorizar con IA + RAG", type="primary", use_container_width=True):
        if st.session_state["analisis_sesion_count"] >= MAX_ANALISIS_POR_SESION and api_key_gemini:
            st.warning(
                f"Se alcanzó el límite de {MAX_ANALISIS_POR_SESION} análisis con IA por sesión para cuidar la clave compartida. "
                "Puedes seguir editando fechas/categorías en la tabla y recalculando de forma determinista sin gastar cuota de IA."
            )
        else:
            hoy = date.today()
            up_bytes, up_mime, up_name = _resolver_adjunto()
            hint = "concreto" if st.session_state["scenario"] == "concreto" else "obra"
            pipe_slot = st.empty()
            render_ai_thinking_pipeline(pipe_slot)

            try:
                with st.status("Ejecutando flujo (DLP texto → RAG → extracción → revisión humana)...", expanded=not es_modo_simple) as status_box:
                    res = extraer_restricciones_ia(
                        texto_ice,
                        api_key_gemini,
                        hoy,
                        scenario_hint=hint,
                        uploaded_bytes=up_bytes,
                        uploaded_mime=up_mime,
                        uploaded_name=up_name,
                        on_step=status_box.write,
                    )
                    estado_run = res.get("ai_status", "LOCAL_SAMPLE")
                    if estado_run == "LIVE":
                        status_box.update(
                            label=f"🟢 IA en vivo con {res['model_used']} ({res['latency_sec']}s)",
                            state="complete",
                            expanded=False,
                        )
                    elif estado_run == "LIVE_ROTATED":
                        status_box.update(
                            label=f"🟡 Alta demanda inicial — en vivo con {res['model_used']} ({res['latency_sec']}s)",
                            state="complete",
                            expanded=False,
                        )
                    elif estado_run == "BLOCKED_SECURITY":
                        status_box.update(
                            label="⛔ Detenido por 1.ª barrera anti-inyección antes de llamar a la IA",
                            state="error",
                            expanded=True,
                        )
                    elif estado_run == "HIGH_DEMAND":
                        status_box.update(
                            label="🟠 Alta demanda en servidores Gemini — usando ejemplo local",
                            state="error",
                            expanded=True,
                        )
                    else:
                        status_box.update(
                            label="⚪ Ejecución local sin IA (ejemplo)",
                            state="complete",
                            expanded=False,
                        )
            finally:
                pipe_slot.empty()

            if not res.get("es_fallback") and not res.get("bloqueado"):
                st.session_state["analisis_sesion_count"] += 1

            st.session_state["restricciones_actuales"] = res["items"]
            st.session_state["resumen_operativo"] = res["resumen_operativo"]
            st.session_state["bloqueado_ciber"] = res["bloqueado"]
            st.session_state["es_respaldo"] = res["es_fallback"]
            st.session_state["ai_status"] = res.get("ai_status", "LOCAL_SAMPLE")
            st.session_state["modelo_usado"] = res.get("model_used", "DESCONOCIDO")
            st.session_state["detalle_ejecucion"] = res.get("detalle", "")
            st.session_state["usage_info"] = res.get("usage_info")
            st.session_state["intentos_modelos"] = res.get("intentos_modelos", [])
            st.session_state["latency_sec"] = res.get("latency_sec", 0.0)
            st.session_state["rep_seguridad"] = res["rep_seg"]
            st.session_state["traza_agentes"] = res["traza_agentes"]
            st.session_state["rag_server"] = res["rag_fragments"]
            st.session_state["approved_ids"] = {f"item-{i}" for i in range(min(2, len(res["items"])))}
            st.session_state["rfi_edits"] = {}
            st.session_state["editor_version"] += 1

    if c_act2.button("Cargar ejemplo sin IA", use_container_width=True):
        rep = proteger(texto_ice)
        st.session_state["rep_seguridad"] = rep
        if rep["alerta_inyeccion"]:
            st.session_state["bloqueado_ciber"] = True
            st.session_state["restricciones_actuales"] = []
        else:
            st.session_state["bloqueado_ciber"] = False
            hint = "concreto" if st.session_state["scenario"] == "concreto" else "obra"
            st.session_state["restricciones_actuales"] = fallback_demo(date.today(), hint)
            st.session_state["es_respaldo"] = True
            st.session_state["ai_status"] = "LOCAL_SAMPLE"
            st.session_state["modelo_usado"] = "MODO_RESPALDO_EJEMPLO"
            st.session_state["detalle_ejecucion"] = "Cargado manualmente en modo ejemplo (sin llamar a Gemini)."
            st.session_state["usage_info"] = None
            st.session_state["intentos_modelos"] = []
            st.session_state["latency_sec"] = 0.0
            st.session_state["editor_version"] += 1
        st.session_state["rag_server"] = None

    if st.session_state["bloqueado_ciber"]:
        rep = st.session_state["rep_seguridad"]
        st.error(
            f"**Consulta detenida por 1.ª barrera anti-inyección** (patrón: `{rep['patron_inyeccion_detectado']}`). "
            "El texto queda aislado y requiere revisión humana directa."
        )
        with st.container(border=True):
            st.markdown("**Chat de IA común vs. ObraLab Guard (con este texto)**")
            cmp_l, cmp_r = st.columns(2)
            cmp_l.warning(
                "**Chat de IA común sin control:**\n\n"
                "- Sin filtro previo ni aislamiento de contexto.\n"
                "- Riesgo de aceptar órdenes maliciosas dentro del texto."
            )
            cmp_r.success(
                "**ObraLab Guard (flujo con compuerta humana):**\n\n"
                "- Detuvo el envío a la IA en la 1.ª barrera heurística.\n"
                "- Mantiene el aislamiento XML y la revisión humana obligatoria.\n"
                f"- Ocultó {rep['total_redacciones']} dato(s) sensible(s) en el texto."
            )
        st.caption(rep["nota_transparencia"])
    else:
        restricciones_raw: List[RestriccionExtraida] = st.session_state["restricciones_actuales"]
        if restricciones_raw:
            ai_st = st.session_state.get("ai_status", "LOCAL_SAMPLE")
            usage = st.session_state.get("usage_info")
            intentos = st.session_state.get("intentos_modelos", [])
            lat = st.session_state.get("latency_sec", 0.0)

            usage_txt = ""
            if usage and not es_modo_simple:
                usage_txt = (
                    f" · Tokens medidos (`usage_metadata`): **{usage['prompt_tokens']:,}** in + "
                    f"**{usage['output_tokens']:,}** out (**{usage['total_tokens']:,}** total) · "
                    f"Costo est. referencia: **~US$ {usage['costo_usd_est']:.6f}** (~S/ {usage['costo_pen_est']:.5f}, "
                    "estimación; no incluye tokens de razonamiento)"
                )

            if ai_st == "LIVE":
                st.success(
                    f"🟢 **IA EN VIVO (`{st.session_state.get('modelo_usado')}` · {lat}s)** — "
                    f"Extracción realizada en vivo; revisa fechas y categorías abajo antes de calcular.{usage_txt}"
                )
            elif ai_st == "LIVE_ROTATED":
                st.warning(
                    f"🟡 **IA EN VIVO TRAS ALTA DEMANDA (`{st.session_state.get('modelo_usado')}` · {lat}s)** — "
                    f"Hubo alta demanda inicial y el sistema rotó a un modelo activo en vivo.{usage_txt}"
                )
            elif ai_st == "HIGH_DEMAND":
                st.error(
                    "🟠 **ALTA DEMANDA EN SERVIDORES GEMINI** — "
                    "Los modelos consultados reportaron alta demanda/límite temporal; se muestran **resultados de ejemplo, no de tu texto**."
                )
            elif ai_st == "NO_KEY":
                st.info(
                    "⚪ **SIN CLAVE GEMINI CONFIGURADA** — "
                    "Modo ejemplo local activo (resultados de ejemplo, no extraídos de tu texto con IA)."
                )
            elif ai_st == "LOCAL_SAMPLE":
                st.info(
                    "⚪ **EJEMPLO PRECARGADO (sin llamada a IA aún)** — "
                    "Pulsa **'Analizar y priorizar con IA + RAG'** para ejecutar la extracción en vivo."
                )
            else:
                st.warning(f"⚠️ **MODO RESPALDO:** {st.session_state.get('detalle_ejecucion', '')}")

            if intentos and not es_modo_simple:
                st.caption("Intentos de modelo: " + "  →  ".join(intentos))

            with st.container(border=True):
                st.subheader(
                    "Paso 1: Revisa y corrige fechas o categorías antes de calcular"
                    if es_modo_simple
                    else "1.5 Validación Humana de Entradas (edita Fecha o Categoría antes del cálculo)"
                )
                st.caption(
                    "La IA propone fechas y categorías; el ingeniero revisa y corrige aquí antes de que Python calcule holguras y costos."
                )
                df_edit_in = pd.DataFrame(
                    [
                        {
                            "actividad": r.actividad,
                            "fecha_inicio_planificada": r.fecha_inicio_planificada,
                            "categoria": (
                                r.categoria.strip().upper()
                                if r.categoria.strip().upper() in LEAD_TIMES_ESTANDAR
                                else "PRERREQUISITO"
                            ),
                            "responsable_sugerido": r.responsable_sugerido,
                        }
                        for r in restricciones_raw
                    ]
                )
                df_edited = st.data_editor(
                    df_edit_in,
                    key=f"editor_restricciones_{st.session_state['editor_version']}",
                    use_container_width=True,
                    hide_index=True,
                    num_rows="fixed",
                    column_config={
                        "actividad": st.column_config.TextColumn("Actividad impactada", required=True),
                        "fecha_inicio_planificada": st.column_config.DateColumn(
                            "Fecha inicio planificada (editable)",
                            format="YYYY-MM-DD",
                            required=True,
                        ),
                        "categoria": st.column_config.SelectboxColumn(
                            "Categoría (editable)",
                            options=list(LEAD_TIMES_ESTANDAR.keys()),
                            required=True,
                        ),
                        "responsable_sugerido": st.column_config.TextColumn("Responsable"),
                    },
                )

            restricciones_validadas: List[RestriccionExtraida] = []
            for idx_r, orig in enumerate(restricciones_raw):
                row = df_edited.iloc[idx_r]
                restricciones_validadas.append(
                    RestriccionExtraida(
                        actividad=str(row["actividad"] or orig.actividad),
                        fecha_inicio_planificada=_coerce_date(
                            row["fecha_inicio_planificada"], orig.fecha_inicio_planificada
                        ),
                        descripcion=orig.descripcion,
                        categoria=str(row["categoria"] or orig.categoria).strip().upper(),
                        responsable_sugerido=str(row["responsable_sugerido"] or orig.responsable_sugerido),
                        borrador_accion=orig.borrador_accion,
                        norma_id=orig.norma_id,
                        norma_fuente=orig.norma_fuente,
                        norma_seccion=orig.norma_seccion,
                    )
                )

            eval_ice = evaluar_plan_determinista(
                restricciones_validadas,
                int(actividades_totales),
                lead_times_mod,
                int(costo_diario),
                date.today(),
            )
            kpis = eval_ice["kpis"]
            rep_seg = st.session_state["rep_seguridad"]

            k1, k2, k3, k4 = st.columns(4)
            k1.metric(
                "Plan liberable proyectado (proxy de PPC)",
                f"{kpis['ppc_proyectado']}%",
                f"{kpis['actividades_base'] - kpis['actividades_criticas']}/{kpis['actividades_base']} sin holgura negativa",
            )
            k2.metric("Restricciones críticas", f"{kpis['criticas']}", f"{kpis['alertas']} en alerta")
            k3.metric(
                "Exposición estimada (supuesto)",
                f"S/ {kpis['exposicion_economica_soles']:,}",
                f"Base S/ {int(costo_diario):,}/día",
            )
            k4.metric("Datos ocultos por DLP (texto)", f"{rep_seg['total_redacciones']}", "Solo en texto")

            st.caption(
                "Plan liberable proyectado (proxy de PPC): porcentaje de actividades del plan semanal que no quedan "
                "con holgura negativa tras restar el Lead Time a su fecha de inicio revisada. "
                "El cálculo no lo hace la IA (es determinista en Python)."
            )

            with st.container(border=True):
                st.markdown("**Chat de IA común vs. ObraLab Guard (sobre este reporte)**")
                c_gen, c_guard = st.columns(2)
                c_gen.warning(
                    "**Chat de IA común:**\n\n"
                    f"- Enviaría **{rep_seg['total_redacciones']} dato(s)** del texto sin filtro previo.\n"
                    "- Mezcla lectura con estimaciones sin separar la lógica determinista."
                )
                c_guard.success(
                    "**ObraLab Guard:**\n\n"
                    f"- Ocultó **{rep_seg['total_redacciones']} dato(s)** en el texto antes de consultar a Gemini.\n"
                    f"- Calcula **S/ {kpis['exposicion_economica_soles']:,}** y **proxy de PPC {kpis['ppc_proyectado']}%** en Python sobre entradas revisadas.\n"
                    f"- Vincula **{len(active_rag)} resúmenes normativos oficiales** + **Excel seguro** + sello **SHA-256/QR**."
                )

            if not es_modo_simple and (st.session_state["resumen_operativo"] or st.session_state["traza_agentes"]):
                with st.container(border=True):
                    if st.session_state["resumen_operativo"]:
                        st.markdown(f"**Resumen:** {st.session_state['resumen_operativo']}")
                    st.info(
                        f"**RAG solo lectura ({len(active_rag)} resúmenes — verificar en enlace):** "
                        + " · ".join(f["id"] for f in active_rag)
                    )
                    traza = st.session_state["traza_agentes"]
                    if traza:
                        t1, t2, t3 = st.columns(3)
                        t1.markdown(f"**1. DLP + RAG**\n\n{traza['ciber_sanitizador']}")
                        t2.markdown(f"**2. Extracción IA**\n\n{traza['extractor_multimodal']}")
                        t3.markdown(f"**3. Cálculo determinista**\n\n{traza['orquestador_riesgos']}")

            items = eval_ice["items_priorizados"]
            st.subheader("Holgura operativa por frente (días)")
            df_chart = pd.DataFrame(
                [{"Actividad": it["actividad"], "Holgura (días)": it["holgura"]} for it in items]
            ).set_index("Actividad")
            st.bar_chart(df_chart, horizontal=True)

            st.subheader("Paso 2: Revisa y aprueba las acciones (compuerta humana)")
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
                        f"**{item['holgura']:+d} d holgura**  \nSupuesto: `S/ {item['costo_riesgo_soles']:,}`"
                    )

                    with st.expander("Detalle, fórmula determinista, resumen normativo y RFI editable"):
                        st.write(item["descripcion"])
                        st.caption(
                            f"Holgura = {item['dias_restantes']} d hasta inicio ({item['fecha_inicio']}) − "
                            f"{item['lead_time']} d Lead Time ({item['categoria']}) = {item['holgura']:+d} d · "
                            f"Riesgo estimado = {item['dias_riesgo_atraso']} d × S/ {int(costo_diario):,} = S/ {item['costo_riesgo_soles']:,} (supuesto)."
                        )
                        frag = find_fragment_by_id(item.get("norma_id"))
                        if item.get("norma_fuente") or frag:
                            fuente_txt = item.get("norma_fuente") or frag["fuente"]
                            sec_txt = item.get("norma_seccion") or frag["seccion"]
                            st.info(
                                f"**Respaldo normativo ({item.get('norma_id') or frag['id']}):** "
                                f"{fuente_txt} — {sec_txt}\n\n"
                                + (frag["contenido"] if frag else "")
                                + "\n\n*Resumen curado de fuente oficial: verificar texto íntegro en el enlace.*"
                            )
                            if frag and frag.get("url_oficial"):
                                st.markdown(f"[Verificar en fuente oficial]({frag['url_oficial']})")

                        edited_rfi = st.text_area(
                            "Borrador RFI / Acción editable (decisión final del ingeniero):",
                            value=rfi_edits.get(item_id, item["borrador_accion"]),
                            key=f"edit_{item_id}",
                            height=80,
                        )
                        rfi_edits[item_id] = edited_rfi

            st.session_state["approved_ids"] = approved_set
            st.session_state["rfi_edits"] = rfi_edits

            impacto = calcular_impacto_decision(eval_ice, approved_set)
            with st.container(border=True):
                st.markdown("**Simulación de acciones aprobadas (estimación sobre supuestos configurados)**")
                im1, im2, im3 = st.columns(3)
                im1.metric(
                    "Acciones aprobadas",
                    f"{impacto['aprobadas_total']} de {len(items)}",
                    f"{impacto['criticas_gestionadas']} críticas marcadas",
                )
                im2.metric(
                    "Plan liberable proyectado (proxy)",
                    f"{impacto['ppc_recuperable']}%",
                    f"{impacto['delta_ppc']:+.1f}% vs. {kpis['ppc_proyectado']}%",
                )
                im3.metric(
                    "Exposición cubierta (supuesto)",
                    f"S/ {impacto['capital_protegido_soles']:,}",
                    f"de S/ {kpis['exposicion_economica_soles']:,}",
                )

            st.subheader("Paso 3: Exportar Excel, despachar o sellar acta")
            seleccionados = [it for it in items if it["id"] in approved_set] or items[:3]
            resumen_lines = [
                f"AVISO OBRA (ObraLab Guard) — Proxy PPC: {kpis['ppc_proyectado']}% -> {impacto['ppc_recuperable']}% | Supuesto cubierto: S/ {impacto['capital_protegido_soles']:,}",
                "",
            ]
            for i, it in enumerate(seleccionados, 1):
                accion_txt = rfi_edits.get(it["id"], it["borrador_accion"])
                resumen_lines.append(
                    f"{i}. [{it['semaforo']}] {it['actividad']} (Holgura {it['holgura']}d · Límite {it['fecha_limite_gestion']}) -> {it['responsable']}: {accion_txt}"
                )
            alerta_texto = "\n".join(resumen_lines)

            st.info(
                "App web principal en Streamlit Cloud. Canal complementario: @ObraLab_bot en Telegram (máx. 5 consultas/min por chat; DLP solo en texto)."
            )
            tg_start_url = "https://t.me/ObraLab_bot?start=campo"
            tg_prefill_url = f"https://t.me/ObraLab_bot?text={urllib.parse.quote(alerta_texto[:900])}"
            wa_url = f"https://wa.me/?text={urllib.parse.quote(alerta_texto)}"

            b1, b2 = st.columns(2)
            b1.link_button("Abrir @ObraLab_bot (Telegram)", tg_start_url, type="primary", use_container_width=True)
            b2.link_button("Abrir @ObraLab_bot con texto", tg_prefill_url, use_container_width=True)

            chat_id_input = st.text_input(
                "Telegram Chat ID o @canal (opcional para envío directo):",
                placeholder="-100123456789 o @mi_canal_obra",
            )

            df_excel = pd.DataFrame(
                [
                    {
                        "Prioridad": i,
                        "Semaforo": sanitizar_celda_csv(it["semaforo"]),
                        "Actividad": sanitizar_celda_csv(it["actividad"]),
                        "Categoria": sanitizar_celda_csv(it["categoria"]),
                        "Responsable": sanitizar_celda_csv(it["responsable"]),
                        "Fecha_Inicio": sanitizar_celda_csv(it["fecha_inicio"]),
                        "Lead_Time_Dias": it["lead_time"],
                        "Fecha_Limite_Gestion": sanitizar_celda_csv(it["fecha_limite_gestion"]),
                        "Holgura_Dias": it["holgura"],
                        "Riesgo_Soles_Supuesto": it["costo_riesgo_soles"],
                        "Decision_Ingeniero": sanitizar_celda_csv(
                            "APROBADO" if it["id"] in approved_set else "PENDIENTE"
                        ),
                        "Norma_ID": sanitizar_celda_csv(it.get("norma_id") or ""),
                        "RFI_Accion": sanitizar_celda_csv(rfi_edits.get(it["id"], it["borrador_accion"])),
                    }
                    for i, it in enumerate(items, 1)
                ]
            )
            csv_excel_bytes = df_excel.to_csv(index=False).encode("utf-8-sig")

            a1, a2, a3, a4 = st.columns(4)
            if a1.button("Despachar Telegram", use_container_width=True):
                st.session_state["ultimo_despacho"] = dispatch_telegram_alert(chat_id_input, alerta_texto, telegram_token)

            a2.link_button("Enviar WhatsApp", wa_url, use_container_width=True)

            a3.download_button(
                "Matriz Excel (.csv)",
                data=csv_excel_bytes,
                file_name=f"Matriz_Restricciones_{date.today().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True,
            )

            if a4.button("Sellar SHA-256 + QR", use_container_width=True):
                fuente_datos_actual = "RESPALDO" if st.session_state.get("es_respaldo") else "EN_VIVO"
                modelo_actual = str(st.session_state.get("modelo_usado") or "SIN_MODELO")
                dossier_sellado = {
                    "fuente_datos": fuente_datos_actual,
                    "modelo": modelo_actual,
                    "proxy_ppc_proyectado_pct": kpis["ppc_proyectado"],
                    "proxy_ppc_recuperable_pct": impacto["ppc_recuperable"],
                    "exposicion_economica_soles_supuesto": kpis["exposicion_economica_soles"],
                    "restricciones_criticas": kpis["criticas"],
                    "acciones_aprobadas": [
                        {
                            "actividad": it["actividad"],
                            "categoria": it["categoria"],
                            "fecha_limite": it["fecha_limite_gestion"],
                            "holgura_dias": it["holgura"],
                            "riesgo_soles_supuesto": it["costo_riesgo_soles"],
                            "accion": rfi_edits.get(it["id"], it["borrador_accion"]),
                        }
                        for it in seleccionados
                    ],
                    "issued_at": datetime.now(timezone.utc).isoformat(),
                }
                sha_hash = compute_sha256(dossier_sellado)
                json_congelado = json.dumps(dossier_sellado, indent=2, ensure_ascii=False)
                qr_bytes = generate_qr_png_bytes(
                    {
                        "sistema": "ObraLab-Guard",
                        "fuente_datos": fuente_datos_actual,
                        "modelo": modelo_actual,
                        "sha256": sha_hash,
                        "fecha": dossier_sellado["issued_at"],
                    }
                )
                st.session_state["sealed_acta"] = {
                    "dossier": dossier_sellado,
                    "json_str": json_congelado,
                    "hash": sha_hash,
                    "qr": qr_bytes,
                }
                st.success(f"Acta sellada con SHA-256 ({sha_hash[:12]}…) y QR.")

            if not es_modo_simple:
                st.download_button(
                    "Descargar resumen en texto (.md)",
                    data=build_ice_markdown(eval_ice, rfi_edits, approved_set, date.today()),
                    file_name=f"Acta_ICE_{date.today().strftime('%Y%m%d')}.md",
                    mime="text/markdown",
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
        "SHA-256 prueba integridad (si el contenido cambió o no respecto al original), no autoría ni firma legal. "
        "Cualquier cambio en el JSON invalida el hash."
    )

    if "sealed_acta" not in st.session_state:
        st.info("Aún no has sellado un acta. Ve a '1. Centro de Decisiones' y presiona 'Sellar SHA-256 + QR'.")
    else:
        sealed = st.session_state["sealed_acta"]
        vc1, vc2 = st.columns([3, 7])
        vc1.image(sealed["qr"], caption="QR con SHA-256", width=210)
        vc2.markdown("**Hash SHA-256 oficial emitido:**")
        vc2.code(sealed["hash"], language="text")
        vc2.caption(
            f"Origen registrado en el acta: fuente_datos = `{sealed['dossier'].get('fuente_datos')}` · "
            f"modelo = `{sealed['dossier'].get('modelo')}`"
        )
        vc2.download_button(
            "Descargar acta sellada (.json)",
            data=sealed["json_str"],
            file_name="Acta_sellada.json",
            mime="application/json",
        )

        st.markdown("---")
        st.markdown("**Verificar pegando JSON + Hash SHA-256**")
        json_pegar = st.text_area(
            "JSON del acta a verificar:",
            value=sealed["json_str"],
            height=180,
        )
        hash_pegar = st.text_input("Hash SHA-256 esperado:", value=sealed["hash"])

        if st.button("Verificar integridad ahora"):
            try:
                doc_parseado = json.loads(json_pegar)
                hash_calculado = compute_sha256(doc_parseado)
                if hash_calculado == hash_pegar.strip().lower():
                    st.success("ÍNTEGRO: el hash SHA-256 coincide con el JSON ingresado.")
                else:
                    st.error(f"ALTERADO: el hash no coincide. Calculado: {hash_calculado}")
            except Exception as exc:
                st.error(f"JSON inválido: {exc}")

        ppc_original = float(sealed["dossier"]["proxy_ppc_proyectado_pct"])
        ppc_prueba = st.number_input(
            "Prueba rápida: alterar proxy de PPC (%) en el acta sellada:",
            min_value=0.0,
            max_value=100.0,
            value=ppc_original,
            step=1.0,
        )
        test_doc = copy.deepcopy(sealed["dossier"])
        test_doc["proxy_ppc_proyectado_pct"] = ppc_prueba
        if compute_sha256(test_doc) == sealed["hash"]:
            st.success("Sin cambios respecto al acta original.")
        else:
            st.error("Cambio detectado: el hash SHA-256 cambia ante cualquier modificación.")

# ==============================================================================
# TAB 3: LÍMITES REALES, MÉTRICAS Y RAG OFICIAL
# ==============================================================================
with tab3:
    with st.container(border=True):
        st.subheader("Eje 5 · Usar la IA sin perder el criterio profesional")
        v1, v2, v3 = st.columns(3)
        v1.metric("Tiempo de estructuración", "Estimación a validar", "Supuesto configurable en piloto")
        v2.metric("Revisión humana previa", "Obligatoria", "Edita fechas y categorías antes de calcular")
        v3.metric("Exposición en Escenario 01", "Supuesto editable", "Base configurable S/ 2,400/día")

        c_si, c_no = st.columns(2)
        with c_si:
            st.markdown(
                """
**Qué SÍ hace ObraLab Guard**
- Oculta datos sensibles en texto y aplica 1.ª barrera heurística + aislamiento XML (OWASP LLM01) antes de llamar a la IA.
- Extrae restricciones propuestas desde texto, fotos o PDFs citando resúmenes de fuentes públicas oficiales.
- Permite revisar/corregir fechas y categorías antes del cálculo determinista en Python, exportar **Excel (.csv)** seguro y **JSON** con sello **SHA-256 + QR**.
"""
            )
        with c_no:
            st.markdown(
                """
**Qué NO hace (Límites declarados)**
- **DLP solo en texto:** las fotos y PDFs se envían sin redacción; usa solo documentos sintéticos.
- **Barrera heurística no infalible:** complementada por aislamiento XML y revisión humana antes de calcular.
- **No es autónomo ni sustituye al ingeniero:** el cálculo no lo hace la IA, sino reglas en Python sobre entradas revisadas; SHA-256 prueba integridad, no autoría ni firma legal.
- **Sin normas comerciales de pago** (NTP/ASTM/ISO 19650).
"""
            )

    m1, m2 = st.columns(2)
    with m1:
        with st.container(border=True):
            st.subheader("Flujo con herramientas y compuerta humana")
            st.markdown(
                """
`DLP (texto)` → `RAG (resúmenes solo lectura)` → `Extracción IA (entrada no estructurada: texto/foto/PDF)` → `Edición humana (fecha/categoría/RFI)` → `Cálculo determinista en Python (no lo hace la IA)` → `Exportación / Despacho / Sello SHA-256`.
"""
            )
    with m2:
        with st.container(border=True):
            st.subheader("Viabilidad, costos y piloto (2 semanas)")
            st.markdown(
                """
- **Costo de referencia:** ~US$ 0.004 por análisis típico (estimación; no incluye tokens de razonamiento; tokens reales mostrados vía `usage_metadata`).
- **Piloto en 1 obra (2 semanas):** Semana 1 de línea base real (tiempos y proxy de PPC) vs. Semana 2 usando la app y `@ObraLab_bot` para validar tiempos y sobrecostos reales.
"""
            )

    st.subheader(f"Fuentes Públicas Oficiales ({len(OFFICIAL_SOURCES_CATALOG)} bloques)")
    cols_src = st.columns(3)
    for idx, src in enumerate(OFFICIAL_SOURCES_CATALOG):
        with cols_src[idx % 3]:
            with st.container(border=True):
                st.caption(f"{src['entidad']} · {src['bloque']}")
                st.markdown(f"**{src['fuente']}**")
                st.write(src["uso"])
                st.markdown(f"[Abrir fuente oficial]({src['url']})")

    st.subheader(f"Resúmenes Curados en Modo Solo Lectura ({len(READ_ONLY_NORMATIVE_BASE)} — verificar en enlace)")
    busqueda_rag = st.text_input("Buscar norma, sección o tema (ej. E.060, humedad, OWASP):", "")
    q_low = busqueda_rag.strip().lower()
    for frag in READ_ONLY_NORMATIVE_BASE:
        hay = f"{frag['id']} {frag['fuente']} {frag['seccion']} {frag['tema']} {frag['contenido']}".lower()
        if q_low and q_low not in hay:
            continue
        with st.expander(f"{frag['id']} · {frag['fuente']} — {frag['tema']}"):
            st.caption(f"{frag['seccion']} | Resumen curado de fuente oficial (verificar en el enlace)")
            st.write(frag["contenido"])
            st.markdown(f"[Verificar en fuente oficial]({frag['url_oficial']})")