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
from typing import Any, Dict, List, Set

import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw, ImageFont

from ai_auditor import (
    dispatch_telegram_alert,
    ejecutar_triaje_rapido,
    extraer_restricciones_ia,
)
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
from ui_theme import inject_theme, render_landing_hero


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
    """Genera en memoria una imagen sintética de certificado de ensayo sin firma para prueba multimodal."""
    img = Image.new("RGB", (920, 520), color="#F8FAFC")
    draw = ImageDraw.Draw(img)

    try:
        font_title = ImageFont.load_default(size=24)
        font_sub = ImageFont.load_default(size=18)
        font_body = ImageFont.load_default(size=17)
    except TypeError:
        font_title = font_sub = font_body = ImageFont.load_default()

    draw.rectangle([(0, 0), (920, 86)], fill="#0F172A")
    draw.text((28, 18), "LABORATORIO SINTETICO DE MATERIALES — DEMO CONSTRUTHON 2026", fill="#F8FAFC", font=font_title)
    draw.text((28, 52), "Ensayo de Humedad y Absorcion de Agregado Fino (Manual MTC R.D. 18-2016-MTC/14)", fill="#93C5FD", font=font_sub)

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


def cargar_certificado_sintetico_callback() -> None:
    st.session_state["scenario"] = "concreto"
    st.session_state["texto_ice"] = TEXTO_DEMO_CONCRETO.strip()
    st.session_state["restricciones_actuales"] = fallback_demo(date.today(), "concreto")
    st.session_state["resumen_operativo"] = (
        "Certificado sintético cargado (ejemplo). Pulsa 'Analizar y priorizar con IA + RAG' para procesarlo con Gemini Vision en vivo."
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
    st.session_state["detalle_ejecucion"] = (
        "Certificado sintético listo; pulsa 'Analizar y priorizar con IA + RAG' para ejecutar Gemini Vision en vivo."
    )
    st.session_state["usage_info"] = None
    st.session_state["intentos_modelos"] = []
    st.session_state["latency_sec"] = 0.0
    st.session_state["traza_agentes"] = None
    st.session_state["rag_server"] = None
    st.session_state["triaje_res"] = None
    st.session_state["triaje_err"] = None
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
        "Vista previa inicial con datos sintéticos de ejemplo. Presiona 'Analizar y priorizar con IA + RAG' para procesar tu texto en vivo con Gemini."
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
if "es_respaldo" not in st.session_state:
    st.session_state["es_respaldo"] = True
if "ai_status" not in st.session_state:
    st.session_state["ai_status"] = "LOCAL_SAMPLE"
if "modelo_usado" not in st.session_state:
    st.session_state["modelo_usado"] = "EJEMPLO_PRECARGADO"
if "detalle_ejecucion" not in st.session_state:
    st.session_state["detalle_ejecucion"] = "Ejemplo precargado al abrir la app; aún no has ejecutado el análisis en vivo con IA."
if "usage_info" not in st.session_state:
    st.session_state["usage_info"] = None
if "intentos_modelos" not in st.session_state:
    st.session_state["intentos_modelos"] = []
if "latency_sec" not in st.session_state:
    st.session_state["latency_sec"] = 0.0
if "editor_version" not in st.session_state:
    st.session_state["editor_version"] = 0

api_key_gemini = obtener_secreto("GEMINI_API_KEY")
telegram_token = obtener_secreto("TELEGRAM_BOT_TOKEN")

# ==============================================================================
# BARRA LATERAL: SUPUESTOS CONFIGURABLES PARA CÁLCULO DETERMINISTA
# ==============================================================================
with st.sidebar:
    st.header("Supuestos de Control (Editables)")
    st.caption(
        "Cálculo determinista en Python sobre los datos que el ingeniero revisa y corrige. "
        "Los valores iniciales son supuestos configurables a validar en piloto."
    )

    costo_diario = st.slider(
        "Costo diario por frente parado (S/ — supuesto configurable):",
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

    st.markdown("**Lead Times por especialidad (días — supuesto configurable)**")
    lead_times_mod: Dict[str, int] = {}
    for cat, val in LEAD_TIMES_ESTANDAR.items():
        lead_times_mod[cat] = int(
            st.number_input(f"LT {cat}", min_value=1, max_value=30, value=val)
        )

    st.markdown("---")
    st.caption(
        "Eje 5 ConstruThon 2026 · "
        + ("GEMINI_API_KEY configurada en servidor" if api_key_gemini else "Sin GEMINI_API_KEY (solo respaldo de ejemplo)")
        + " · "
        + ("Telegram Bot configurado" if telegram_token else "Telegram canal complementario (@ObraLab_bot)")
    )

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
    # Selector de Vista Dual: cero fricción para usuarios comunes + profundidad total para jurado técnico
    vista_modo = st.radio(
        "Nivel de detalle de la pantalla:",
        options=[
            "👷 Vista Simple (Residente / Usuario común)",
            "🛡️ Vista Auditoría Técnica (Jurado / TI)",
        ],
        horizontal=True,
        help="Usa Vista Simple para lenguaje claro de obra sin tecnicismos, o Vista Auditoría Técnica para inspeccionar XML OWASP LLM01, tokens y trazas de modelos.",
    )
    es_modo_simple = vista_modo.startswith("👷")

    with st.expander("Pruébalo en 30 segundos (3 pasos simples)", expanded=False):
        st.markdown(
            """
1. **Pega tus mensajes de obra o elige un ejemplo** (Escenario 01, 02 o el certificado sintético a 1 clic) y pulsa **`Analizar y priorizar con IA + RAG`**.
2. **Corrige cualquier fecha o especialidad en la tabla** antes del cálculo: la IA propone, pero **la persona valida** y el sistema recalcula al instante urgencias y costos estimados.
3. **Exporta tu Excel listo para la reunión**, prueba el **Escenario 03 (ataque bloqueado)** o sella el acta con **SHA-256 + QR** para verificar que nadie la altere.
"""
        )

    st.markdown('<div class="scenario-marker"></div>', unsafe_allow_html=True)
    sc1, sc2, sc3 = st.columns(3)
    if sc1.button("01. Obra Edificación (WhatsApp)", use_container_width=True):
        st.session_state["scenario"] = "obra"
        st.session_state["texto_ice"] = TEXTO_DEMO_OBRA.strip()
        st.session_state["restricciones_actuales"] = fallback_demo(date.today(), "obra")
        st.session_state["resumen_operativo"] = "Escenario 01 cargado (datos de ejemplo). Pulsa 'Analizar y priorizar con IA + RAG' para procesar con Gemini en vivo."
        st.session_state["bloqueado_ciber"] = False
        st.session_state["es_respaldo"] = True
        st.session_state["ai_status"] = "LOCAL_SAMPLE"
        st.session_state["modelo_usado"] = "EJEMPLO_PRECARGADO"
        st.session_state["detalle_ejecucion"] = "Escenario de ejemplo cargado; pulsa 'Analizar y priorizar con IA + RAG' para ejecutar Gemini en vivo."
        st.session_state["usage_info"] = None
        st.session_state["intentos_modelos"] = []
        st.session_state["latency_sec"] = 0.0
        st.session_state["traza_agentes"] = None
        st.session_state["rag_server"] = None
        st.session_state["triaje_res"] = None
        st.session_state["triaje_err"] = None
        st.session_state["demo_attachment"] = None
        st.session_state["approved_ids"] = {"item-0", "item-2"}
        st.session_state["rfi_edits"] = {}
        st.session_state["editor_version"] += 1
        st.rerun()

    if sc2.button("02. Vaciado + Lluvia y Calidad", use_container_width=True):
        st.session_state["scenario"] = "concreto"
        st.session_state["texto_ice"] = TEXTO_DEMO_CONCRETO.strip()
        st.session_state["restricciones_actuales"] = fallback_demo(date.today(), "concreto")
        st.session_state["resumen_operativo"] = "Escenario 02 cargado (datos de ejemplo). Pulsa 'Analizar y priorizar con IA + RAG' para procesar con Gemini en vivo."
        st.session_state["bloqueado_ciber"] = False
        st.session_state["es_respaldo"] = True
        st.session_state["ai_status"] = "LOCAL_SAMPLE"
        st.session_state["modelo_usado"] = "EJEMPLO_PRECARGADO"
        st.session_state["detalle_ejecucion"] = "Escenario de ejemplo cargado; pulsa 'Analizar y priorizar con IA + RAG' para ejecutar Gemini en vivo."
        st.session_state["usage_info"] = None
        st.session_state["intentos_modelos"] = []
        st.session_state["latency_sec"] = 0.0
        st.session_state["traza_agentes"] = None
        st.session_state["rag_server"] = None
        st.session_state["triaje_res"] = None
        st.session_state["triaje_err"] = None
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
        st.session_state["triaje_res"] = None
        st.session_state["triaje_err"] = None
        st.session_state["demo_attachment"] = None
        st.session_state["rfi_edits"] = {}
        st.session_state["editor_version"] += 1
        st.rerun()

    texto_ice = st.text_area(
        "Pega aquí los mensajes de campo (WhatsApp, correos o notas del día):"
        if es_modo_simple
        else "Reporte Crudo de Campo (WhatsApp, Correos, Actas):",
        key="texto_ice",
        height=165,
    )

    MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB reales validados en servidor
    up_col1, up_col2 = st.columns([3, 1.4])
    archivo_adjunto = up_col1.file_uploader(
        "Adjuntar foto de falla en obra, plano o PDF de ensayo (opcional, máx. 10 MB):",
        type=["pdf", "png", "jpg", "jpeg", "webp"],
        help="Aviso de privacidad: el filtro de privacidad oculta datos solo en el texto. Las fotos y PDFs se envían sin redacción; usa únicamente documentos sintéticos.",
    )
    up_col1.caption(
        "Aviso de privacidad: los datos personales se ocultan solo en el texto; fotos y PDFs se envían tal cual (usa documentos de prueba)."
        if es_modo_simple
        else "Privacidad en adjuntos: el filtro DLP limpia solo texto; fotos/PDFs se envían tal cual a Gemini (sube únicamente documentos sintéticos)."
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
            f"Protección automática en texto: {live_dlp['total_redacciones']} dato(s) privado(s) ocultado(s) · "
            + ("⚠️ Posible mensaje malicioso detectado" if live_dlp["alerta_inyeccion"] else "Texto limpio")
            + f" · {len(active_rag)} normas oficiales listas como respaldo"
        )
    else:
        st.caption(
            f"DLP en tiempo real: {live_dlp['total_redacciones']} datos sensibles redactados · "
            + ("Alerta de inyección detectada" if live_dlp["alerta_inyeccion"] else "Sin inyección detectada")
            + f" · RAG listo ({len(active_rag)} resúmenes de fuentes oficiales)"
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

    col_btn1, col_btn2, col_btn3 = st.columns([2, 1.3, 1.2])
    if col_btn1.button("Analizar y priorizar con IA + RAG", type="primary", use_container_width=True):
        hoy = date.today()
        up_bytes, up_mime, up_name = _resolver_adjunto()
        hint = "concreto" if st.session_state["scenario"] == "concreto" else "obra"

        with st.status("Analizando reporte de obra en vivo...", expanded=not es_modo_simple) as status_box:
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
                    label=f"🟢 Análisis completado en vivo ({res['model_used']} · {res['latency_sec']}s)",
                    state="complete",
                    expanded=False,
                )
            elif estado_run == "LIVE_ROTATED":
                status_box.update(
                    label=f"🟡 Alta demanda inicial — resuelto en vivo ({res['model_used']} · {res['latency_sec']}s)",
                    state="complete",
                    expanded=False,
                )
            elif estado_run == "BLOCKED_SECURITY":
                status_box.update(
                    label="⛔ Bloqueado por seguridad antes de consultar la IA",
                    state="error",
                    expanded=True,
                )
            elif estado_run == "HIGH_DEMAND":
                status_box.update(
                    label="🟠 Servidores de IA en alta demanda — usando ejemplo local temporal",
                    state="error",
                    expanded=True,
                )
            else:
                status_box.update(
                    label="⚪ Ejecución local sin IA (ejemplo)",
                    state="complete",
                    expanded=False,
                )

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

    if col_btn2.button("Evaluación rápida" if es_modo_simple else "Triaje rápido IA", use_container_width=True):
        up_bytes, up_mime, _ = _resolver_adjunto()
        with st.spinner("Clasificando riesgo..."):
            triaje_res, triaje_err = ejecutar_triaje_rapido(texto_ice, api_key_gemini, up_bytes, up_mime)
        st.session_state["triaje_res"] = triaje_res
        st.session_state["triaje_err"] = triaje_err

    if col_btn3.button("Ver ejemplo sin IA" if es_modo_simple else "Cargar ejemplo local (sin IA)", use_container_width=True):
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
            st.session_state["detalle_ejecucion"] = "Cargado manualmente en modo ejemplo local (sin llamada a Gemini)."
            st.session_state["usage_info"] = None
            st.session_state["intentos_modelos"] = []
            st.session_state["latency_sec"] = 0.0
            st.session_state["editor_version"] += 1
        st.session_state["rag_server"] = None

    if st.session_state.get("triaje_err"):
        st.error(st.session_state["triaje_err"])
    elif st.session_state.get("triaje_res"):
        tr = st.session_state["triaje_res"]
        with st.container(border=True):
            tr_st = tr.get("ai_status", "LOCAL_SAMPLE")
            if tr_st == "HIGH_DEMAND":
                st.error(f"🟠 Evaluación en modo local por alta demanda en IA · {tr['justificacion_breve']}")
            elif tr.get("es_fallback"):
                st.info(f"⚪ Evaluación local sin IA · {tr['justificacion_breve']}")
            else:
                u_tr = tr.get("usage_info")
                u_txt = (
                    f" · Tokens medidos: {u_tr['prompt_tokens']} in / {u_tr['output_tokens']} out (costo est. ref. ~US$ {u_tr['costo_usd_est']:.6f})"
                    if (u_tr and not es_modo_simple)
                    else ""
                )
                badge = "🟡 Evaluación en vivo (tras alta demanda)" if tr_st == "LIVE_ROTATED" else "🟢 Evaluación en vivo"
                st.caption(f"{badge} con {tr['model_used']} ({tr.get('latency_sec', 0.0)}s){u_txt} · {tr['justificacion_breve']}")
            tc1, tc2, tc3, tc4 = st.columns(4)
            tc1.metric("Bloqueo crítico", "SÍ" if tr["es_bloqueo_critico"] else "NO", f"{tr['probabilidad_bloqueo_pct']}%")
            tc2.metric("Calidad concreto", "SÍ" if tr["incluye_calidad_concreto"] else "NO")
            tc3.metric("Especialidad", tr["categoria_dominante"].upper())
            tc4.metric("Severidad", f"{tr['severidad_0_a_3']:.2f} / 3.00")

    if st.session_state["bloqueado_ciber"]:
        rep = st.session_state["rep_seguridad"]
        if es_modo_simple:
            st.error(
                "**Mensaje detenido por seguridad:** el texto contiene una orden sospechosa que intentaba manipular a la IA "
                "para aprobar la obra sin revisar. Por seguridad, no se envió al modelo y debe revisarlo un ingeniero."
            )
        else:
            st.error(
                f"**Ejecución detenida por 1.ª Barrera Anti-Inyección** (patrón: `{rep['patron_inyeccion_detectado']}`). "
                "El sistema detuvo la consulta antes de invocar al modelo para proteger el criterio técnico y el PPC."
            )
        with st.container(border=True):
            st.markdown("**¿Por qué no usar un chat de IA común en obra? (Eje 5 en vivo)**")
            cmp_l, cmp_r = st.columns(2)
            cmp_l.warning(
                "**Si pegaras esto en un chat de IA común:**\n\n"
                "- Podría obedecer la orden falsa y declarar la obra como \"todo bien\".\n"
                "- Ocultaría problemas reales de seguridad o plazos.\n"
                "- No deja respaldo verificable de lo ocurrido."
            )
            cmp_r.success(
                "**Qué acaba de hacer ObraLab Guard (defensa en 3 capas):**\n\n"
                "- Frenó el intento de manipulación antes de consultar a la IA.\n"
                "- Protegió los números reales de la obra y pidió revisión humana.\n"
                f"- Ocultó automáticamente {rep['total_redacciones']} dato(s) privado(s) en el texto."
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
                    f"Costo estimado (tarifas de referencia): **US$ {usage['costo_usd_est']:.6f}** (~S/ {usage['costo_pen_est']:.5f})"
                )

            if ai_st == "LIVE":
                if es_modo_simple:
                    st.success(f"🟢 **Listo: tu reporte fue analizado en vivo por la IA en {lat}s.** Revisa las fechas abajo antes de aprobar.")
                else:
                    st.success(
                        f"🟢 **IA EN VIVO (`{st.session_state.get('modelo_usado')}` · {lat}s)** — "
                        f"Tu texto fue analizado en tiempo real por Gemini.{usage_txt}"
                    )
            elif ai_st == "LIVE_ROTATED":
                if es_modo_simple:
                    st.warning(f"🟡 **Listo ({lat}s):** hubo alta demanda momentánea, pero el sistema cambió automáticamente de motor y **sí analizó tu reporte en vivo**.")
                else:
                    st.warning(
                        f"🟡 **IA EN VIVO TRAS ALTA DEMANDA (`{st.session_state.get('modelo_usado')}` · {lat}s)** — "
                        f"El modelo principal presentó saturación, pero la app rotó y **sí analizó tu texto en vivo**.{usage_txt}"
                    )
            elif ai_st == "HIGH_DEMAND":
                st.error(
                    "🟠 **SERVIDORES GEMINI EN ALTA DEMANDA (503 / 429)** — "
                    "Todos los modelos probados reportaron saturación temporal; se muestran **resultados de ejemplo, no de tu texto**. "
                    "Reintenta en unos segundos."
                )
            elif ai_st == "NO_KEY":
                st.info(
                    "⚪ **EJECUCIÓN SIN IA (sin `GEMINI_API_KEY`)** — "
                    "El servidor no tiene clave de Gemini configurada; la app corre solo en modo determinista local con datos de ejemplo."
                )
            elif ai_st == "LOCAL_SAMPLE":
                st.info(
                    "⚪ **Vista previa de ejemplo (aún sin IA en vivo)** — "
                    "Pulsa el botón azul **'Analizar y priorizar con IA + RAG'** para analizar tu reporte en tiempo real."
                )
            else:
                st.warning(
                    f"⚠️ **MODO RESPALDO (sin IA en vivo):** {st.session_state.get('detalle_ejecucion', '')}"
                )

            if intentos and not es_modo_simple:
                st.caption("Traza de modelos probados: " + "  →  ".join(intentos))

            # Validación Humana Editable antes del cálculo determinista
            with st.container(border=True):
                st.subheader(
                    "Paso 1: Revisa y corrige fechas antes de calcular"
                    if es_modo_simple
                    else "1.5 Validación Humana de Entradas (edita Fecha o Categoría antes del cálculo)"
                )
                st.caption(
                    "La IA puede leer mal una fecha o área. Cambia cualquier dato aquí abajo y los plazos y Soles se recalculan solos."
                    if es_modo_simple
                    else "La IA propone fechas de inicio y categorías a partir del reporte; esos datos pueden requerir corrección. Modifica cualquier celda abajo y el motor determinista en Python recalcula al instante."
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
                        "actividad": st.column_config.TextColumn("Trabajo en obra", required=True),
                        "fecha_inicio_planificada": st.column_config.DateColumn(
                            "Fecha programada (editable)",
                            format="YYYY-MM-DD",
                            required=True,
                        ),
                        "categoria": st.column_config.SelectboxColumn(
                            "Área / Especialidad (editable)",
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

            # 4 KPIs ejecutivos adaptados al nivel de vista
            k1, k2, k3, k4 = st.columns(4)
            if es_modo_simple:
                k1.metric("Plan Semanal Viable (PPC)", f"{kpis['ppc_proyectado']}%", f"{kpis['actividades_base'] - kpis['actividades_criticas']} de {kpis['actividades_base']} sin freno")
                k2.metric("Urgencias de Hoy", f"{kpis['criticas']}", f"{kpis['alertas']} por vigilar")
                k3.metric("Posible Pérdida (supuesto)", f"S/ {kpis['exposicion_economica_soles']:,}", f"Si se para a S/ {int(costo_diario):,}/día")
                k4.metric("Datos Privados Ocultos", f"{rep_seg['total_redacciones']}", "DNI, RUC y celulares protegidos")
            else:
                k1.metric("PPC Proyectado", f"{kpis['ppc_proyectado']}%", f"{kpis['actividades_base'] - kpis['actividades_criticas']} de {kpis['actividades_base']} viables")
                k2.metric("Restricciones Críticas", f"{kpis['criticas']}", f"{kpis['alertas']} en alerta")
                k3.metric("Capital en Riesgo (supuesto)", f"S/ {kpis['exposicion_economica_soles']:,}", f"Base S/ {int(costo_diario):,}/día")
                k4.metric("Escudo Ciber-DLP", f"{rep_seg['total_redacciones']} protegidos", "PII y secretos en texto")

            if es_modo_simple:
                st.info(
                    f"**Resumen claro de hoy:** Tienes **{kpis['criticas']} urgencia(s)** que pueden frenar la obra esta semana "
                    f"(riesgo estimado de **S/ {kpis['exposicion_economica_soles']:,}** según tu tarifa en la barra lateral). "
                    "Marca abajo las acciones que apruebas, descarga tu **Excel** para la reunión y envía el aviso al equipo."
                )
            else:
                st.caption(
                    f"Cálculo determinista sobre datos revisados por el ingeniero: "
                    f"PPC = ({kpis['actividades_base'] - kpis['actividades_criticas']} viables / "
                    f"{kpis['actividades_base']} totales) × 100 = {kpis['ppc_proyectado']}% · "
                    f"Exposición = suma de días de riesgo × S/ {int(costo_diario):,}/día (supuesto configurable)."
                )

            # Comparativa clara del Eje 5 (visible en ambos modos por ser el corazón de la propuesta)
            with st.container(border=True):
                st.markdown(
                    "**¿Por qué usar ObraLab Guard en vez de pegar tus mensajes en un chat de IA común?**"
                    if es_modo_simple
                    else "**Eje 5 en vivo · Chat IA Genérico vs. ObraLab Guard (sobre este reporte)**"
                )
                c_gen, c_guard = st.columns(2)
                c_gen.warning(
                    "**Chat de IA común sin control:**\n\n"
                    f"- **Expone datos privados:** enviaría **{rep_seg['total_redacciones']} dato(s)** (DNI, RUC, teléfonos o correos) a terceros.\n"
                    "- **Números sin garantía:** mezcla lectura con cálculos y puede equivocarse en días o Soles.\n"
                    "- **Sin prueba de cambios:** cualquiera puede editar el reporte después sin dejar rastro."
                )
                c_guard.success(
                    "**ObraLab Guard (IA con criterio profesional):**\n\n"
                    f"- **Privacidad en texto:** ocultó **{rep_seg['total_redacciones']} dato(s)** antes de consultar a la IA.\n"
                    f"- **Cálculo exacto tras tu revisión:** **S/ {kpis['exposicion_economica_soles']:,}** y **PPC {kpis['ppc_proyectado']}%** calculados con fórmulas verificables.\n"
                    f"- **Respaldo oficial y seguro:** **{len(active_rag)} normas peruanas** con enlace oficial + **Excel seguro** + sello **SHA-256/QR**."
                )

            if not es_modo_simple and (st.session_state["resumen_operativo"] or st.session_state["traza_agentes"]):
                with st.container(border=True):
                    if st.session_state["resumen_operativo"]:
                        st.markdown(f"**Resumen operativo:** {st.session_state['resumen_operativo']}")
                    st.info(
                        f"**RAG Solo Lectura ({len(active_rag)} resúmenes de fuentes oficiales — verificar en enlace):** "
                        + " · ".join(f["id"] for f in active_rag)
                    )
                    traza = st.session_state["traza_agentes"]
                    if traza:
                        t1, t2, t3 = st.columns(3)
                        t1.markdown(f"**01. Ciber-Sanitizador + RAG**\n\n{traza['ciber_sanitizador']}")
                        t2.markdown(f"**02. Extractor Multimodal**\n\n{traza['extractor_multimodal']}")
                        t3.markdown(f"**03. Orquestador Determinista**\n\n{traza['orquestador_riesgos']}")

            items = eval_ice["items_priorizados"]
            st.subheader("Margen de Tiempo por Frente (Días)" if es_modo_simple else "Holgura Operativa por Frente (Días)")
            df_chart = pd.DataFrame(
                [{"Actividad": it["actividad"], "Holgura (días)": it["holgura"]} for it in items]
            ).set_index("Actividad")
            st.bar_chart(df_chart, horizontal=True)

            st.subheader(
                "Paso 2: Aprueba o edita las acciones de hoy"
                if es_modo_simple
                else "2. Matriz Priorizada y Aprobación de RFIs (Human-in-the-Loop)"
            )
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
                        f"**{item['holgura']:+d} d margen**  \nRiesgo: `S/ {item['costo_riesgo_soles']:,}`"
                        if es_modo_simple
                        else f"**{item['holgura']:+d} d holgura**  \nRiesgo: `S/ {item['costo_riesgo_soles']:,}`"
                    )

                    with st.expander("Ver detalle, norma oficial y editar mensaje de acción"):
                        st.write(item["descripcion"])
                        st.caption(
                            f"Cómo se calculó: {item['dias_restantes']} días para iniciar ({item['fecha_inicio']}) − "
                            f"{item['lead_time']} días de gestión ({item['categoria']}) = {item['holgura']:+d} días · "
                            f"Riesgo = {item['dias_riesgo_atraso']} d × S/ {int(costo_diario):,} = S/ {item['costo_riesgo_soles']:,}."
                        )
                        frag = find_fragment_by_id(item.get("norma_id"))
                        if item.get("norma_fuente") or frag:
                            fuente_txt = item.get("norma_fuente") or frag["fuente"]
                            sec_txt = item.get("norma_seccion") or frag["seccion"]
                            st.info(
                                f"**Respaldo normativo ({item.get('norma_id') or frag['id']}):** "
                                f"{fuente_txt} — {sec_txt}\n\n"
                                + (frag["contenido"] if frag else "")
                                + "\n\n*Resumen de referencia: verificar texto íntegro en el enlace oficial.*"
                            )
                            if frag and frag.get("url_oficial"):
                                st.markdown(f"[Verificar en documento oficial]({frag['url_oficial']})")

                        edited_rfi = st.text_area(
                            "Mensaje / Solicitud editable (tú tienes la última palabra):",
                            value=rfi_edits.get(item_id, item["borrador_accion"]),
                            key=f"edit_{item_id}",
                            height=80,
                        )
                        rfi_edits[item_id] = edited_rfi

            st.session_state["approved_ids"] = approved_set
            st.session_state["rfi_edits"] = rfi_edits

            impacto = calcular_impacto_decision(eval_ice, approved_set)
            with st.container(border=True):
                st.markdown(
                    "**Lo que proteges hoy con tus aprobaciones (estimación editable)**"
                    if es_modo_simple
                    else "**Impacto proyectado de tu decisión humana (estimación sobre supuestos configurados)**"
                )
                st.caption(
                    "Marca o desmarca cualquier casilla arriba para ver al instante cómo mejora tu semana al liberar esos frentes hoy."
                )
                im1, im2, im3 = st.columns(3)
                im1.metric(
                    "Acciones aprobadas por ti",
                    f"{impacto['aprobadas_total']} de {len(items)}",
                    f"{impacto['criticas_gestionadas']} urgencias cubiertas",
                )
                im2.metric(
                    "Plan viable recuperable (PPC)",
                    f"{impacto['ppc_recuperable']}%",
                    f"{impacto['delta_ppc']:+.1f}% vs. base {kpis['ppc_proyectado']}%",
                )
                im3.metric(
                    "Capital protegido estimado",
                    f"S/ {impacto['capital_protegido_soles']:,}",
                    f"de S/ {kpis['exposicion_economica_soles']:,} en riesgo",
                )

            st.subheader(
                "Paso 3: Descarga tu Excel, envía avisos o sella el acta"
                if es_modo_simple
                else "3. Acción Automatizada, Exportación Excel Segura y Sello SHA-256"
            )
            seleccionados = [it for it in items if it["id"] in approved_set] or items[:3]
            resumen_lines = [
                f"ALERTA OBRA (ObraLab Guard) — PPC Proyectado: {kpis['ppc_proyectado']}% -> Recuperable est.: {impacto['ppc_recuperable']}% | Capital protegido est.: S/ {impacto['capital_protegido_soles']:,}",
                "",
            ]
            for i, it in enumerate(seleccionados, 1):
                accion_txt = rfi_edits.get(it["id"], it["borrador_accion"])
                resumen_lines.append(
                    f"{i}. [{it['semaforo']}] {it['actividad']} (Holgura {it['holgura']}d · Límite {it['fecha_limite_gestion']}) -> {it['responsable']}: {accion_txt}"
                )
            alerta_texto = "\n".join(resumen_lines)

            st.info(
                "App web principal disponible 24/7. Desde obra también puedes enviar textos o fotos de prueba a @ObraLab_bot en Telegram (máx. 5 consultas/min por chat)."
            )
            tg_start_url = "https://t.me/ObraLab_bot?start=campo"
            tg_prefill_url = f"https://t.me/ObraLab_bot?text={urllib.parse.quote(alerta_texto[:900])}"

            b1, b2 = st.columns(2)
            b1.link_button(
                "Iniciar @ObraLab_bot en Telegram (canal complementario)",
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

            # Sanitización CSV Formula Injection (CWE-1236) en todas las columnas de texto; números intactos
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

            a1, a2, a3, a4, a5 = st.columns(5)
            if a1.button("Despachar Telegram", use_container_width=True):
                res_tg = dispatch_telegram_alert(chat_id_input, alerta_texto, telegram_token)
                st.session_state["ultimo_despacho"] = res_tg

            wa_url = f"https://wa.me/?text={urllib.parse.quote(alerta_texto)}"
            a2.link_button("Enviar WhatsApp", wa_url, use_container_width=True)

            a3.download_button(
                "Matriz Excel (.csv)",
                data=csv_excel_bytes,
                file_name=f"Matriz_Restricciones_ICE_{date.today().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True,
            )

            md_out = build_ice_markdown(eval_ice, rfi_edits, approved_set, date.today())
            a4.download_button(
                "Exportar Acta (.md)",
                data=md_out,
                file_name=f"Acta_ICE_{date.today().strftime('%Y%m%d')}.md",
                mime="text/markdown",
                use_container_width=True,
            )
            if a5.button("Sellar SHA-256 + QR", use_container_width=True):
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
                    f"Acta sellada con huella digital SHA-256 ({sha_hash[:12]}…) y QR. Revisa la pestaña '2. Escudo Ciber y QR'."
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
            "Aún no has sellado un acta. Ve a '1. Centro de Decisiones' y presiona 'Sellar SHA-256 + QR'."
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
# TAB 3: LÍMITES REALES, MÉTRICAS (A VALIDAR EN PILOTO) Y RAG OFICIAL
# ==============================================================================
with tab3:
    with st.container(border=True):
        st.subheader("Eje 5 · Usar la IA sin perder el criterio profesional")
        st.caption(
            "Transparencia operativa: qué resuelve ObraLab Guard, qué NO hace y qué supuestos deben validarse en piloto real."
        )
        v1, v2, v3 = st.columns(3)
        v1.metric("Nivel 1 · Efecto Directo", "Meta < 30 s", "Estimación a validar en piloto (vs. ~45 min manuales)")
        v2.metric("Nivel 2 · Proceso ICE", "Misma mañana", "RFIs revisados + Excel seguro (.csv) + enlaces oficiales")
        v3.metric("Nivel 3 · Impacto Negocio", "Supuesto S/ 2.4k/d", "Estimación a validar en piloto según obra")

        c_si, c_no = st.columns(2)
        with c_si:
            st.markdown(
                """
**Qué SÍ hace ObraLab Guard**
- Oculta datos sensibles en texto (DNI contextual, RUC, teléfonos, correos, GPS y credenciales) y aplica defensa en capas OWASP LLM01 antes de consultar a la IA.
- Ofrece **Vista Simple** para residentes/usuarios comunes y **Vista Auditoría Técnica** para TI y jurados.
- Permite **corregir fechas y categorías antes del cálculo determinista** en Python, exporta a **Excel (`.csv`) protegido contra inyección de fórmulas** y sella actas con SHA-256 + QR.
"""
            )
        with c_no:
            st.markdown(
                """
**Qué NO hace (Límites declarados)**
- **El escudo DLP redacta solo texto:** los adjuntos (foto/PDF) se envían sin redacción a Gemini; por eso en esta versión solo se prueban con documentos sintéticos.
- **La barrera anti-inyección no bloquea el 100 % de ataques posibles:** actúa como primera barrera heurística respaldada por aislamiento XML (`<datos_obra_no_confiables>`) y revisión humana previa al cálculo.
- **No garantiza 0 % de error en la extracción:** la IA puede equivocarse en una fecha o categoría; el paso 1 obliga a revisar y corregir antes de calcular.
- **No sustituye** el criterio ni la firma del Ingeniero Residente, Calculista o Supervisor, ni copia normas comerciales de pago (NTP/ASTM/ISO 19650).
"""
            )

    m1, m2 = st.columns(2)
    with m1:
        with st.container(border=True):
            st.subheader("Dónde se usa IA y dónde NO")
            st.markdown(
                """
1. **Donde SÍ entra la IA (Google Gemini con rotación automática):** únicamente lectura multimodal de texto no estructurado, fotos o PDFs con salida estructurada Pydantic y citas a `<normativa_oficial>`.
2. **Donde NO entra la IA (cálculo determinista en Python):** escudo DLP en texto (`cyber_shield.py`), 1.ª barrera anti-inyección, cálculo de holguras, fechas límite, PPC y riesgo en Soles sobre entradas validadas (`ice_engine.py`), exportación Excel segura (`.csv`) y sellado SHA-256 + QR.
3. **Quién decide:** siempre el ingeniero (*Human-in-the-Loop*), corrigiendo fechas/categorías, editando cada RFI y marcando explícitamente qué se despacha.
"""
            )
    with m2:
        with st.container(border=True):
            st.subheader("Cumplimiento ConstruThon 2026 (AECODE)")
            st.markdown(
                """
- **Datos 100 % sintéticos:** sin expedientes reales, sin información confidencial ni claves en el repositorio.
- **Resúmenes curados de fuentes públicas oficiales:** MVCS (RNE GE.030, E.060, G.050), MTC (Manual de Ensayos), MEF (Guía Nacional BIM), PCM/ANPD (ENIA 2026–2030, Ley N.° 29733) y OWASP LLM.
- **Disponibilidad y telemetría de costos:** enlace principal 24/7 en Streamlit Cloud, bot `@ObraLab_bot` como canal complementario con rate-limit (5 req/min por chat), y tokens medidos en vivo vía `usage_metadata` con costo estimado mediante tarifas de referencia.
"""
            )

    with st.container(border=True):
        st.subheader("Plan de Piloto Real (2 semanas en 1 obra — Validación de Supuestos)")
        st.markdown(
            """
- **Semana 1 (Línea base sin herramienta):** medir tiempo real de consolidación de WhatsApp/correos antes de la sesión ICE, número de restricciones críticas detectadas tarde y PPC semanal real.
- **Semana 2 (Piloto asistido en obra):** el residente envía reportes por `@ObraLab_bot` o en **Vista Simple**, oficina técnica valida fechas/categorías en 2 minutos, exporta la **Matriz Excel (.csv)** segura para la sesión ICE y sella el acta con SHA-256.
- **Criterio de éxito medible:** reducción comprobada del tiempo de preparación, 0 incidentes de PII expuesta en texto y costo estimado de tokens (`usage_metadata`) menor al 0.1 % del costo de un solo día de cuadrilla parada.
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

    st.subheader(f"Resúmenes Curados en Modo Solo Lectura ({len(READ_ONLY_NORMATIVE_BASE)} — verificar en el enlace oficial)")
    busqueda_rag = st.text_input("Buscar norma, sección o tema (ej. E.060, humedad, OWASP):", "")
    q_low = busqueda_rag.strip().lower()
    for frag in READ_ONLY_NORMATIVE_BASE:
        hay = f"{frag['id']} {frag['fuente']} {frag['seccion']} {frag['tema']} {frag['contenido']}".lower()
        if q_low and q_low not in hay:
            continue
        with st.expander(f"{frag['id']} · {frag['fuente']} — {frag['tema']}"):
            st.caption(f"{frag['seccion']} | Resumen curado de fuente pública oficial (verificar en el enlace)")
            st.write(frag["contenido"])
            st.markdown(f"[Verificar en fuente oficial]({frag['url_oficial']})")