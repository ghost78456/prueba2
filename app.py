"""
ObraLab Guard + ICE-Pilot (Versión Python / Streamlit Cloud)
Control Técnico AEC (NTP 400.021 / 400.022 / 400.017), Lookahead ICE-Pilot y Escudo Ciber.
"""

import copy
import os
from datetime import date, datetime, timezone
import pandas as pd
import streamlit as st

from ai_auditor import auditar_expediente_ntp_ia, extraer_restricciones_ia
from cyber_shield import compute_sha256, generate_qr_png_bytes, proteger
from ice_engine import (
    ACTIVIDADES_DEMO_TOTAL,
    LEAD_TIMES_ESTANDAR,
    TEXTO_DEMO_INYECCION,
    TEXTO_DEMO_OBRA,
    evaluar_plan_determinista,
)
from ntp_engine import (
    PRESETS,
    CoarseRawInput,
    FineRawInput,
    MixDesignTarget,
    calculate_ntp_analysis,
)


def obtener_api_key() -> str:
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return str(st.secrets["GEMINI_API_KEY"])
    except Exception:
        pass
    return os.getenv("GEMINI_API_KEY", "")


st.set_page_config(
    page_title="ObraLab Guard | AEC + ICE-Pilot + Ciber",
    page_icon="🏗️",
    layout="wide",
)

if "preset_name" not in st.session_state:
    st.session_state["preset_name"] = list(PRESETS.keys())[0]

if "texto_ice" not in st.session_state:
    st.session_state["texto_ice"] = TEXTO_DEMO_OBRA.strip()

# Barra lateral: Escenario NTP y API Key
with st.sidebar:
    st.header("Configuración del Proyecto")
    selected_preset = st.selectbox(
        "Escenario de laboratorio / obra:",
        list(PRESETS.keys()),
        index=list(PRESETS.keys()).index(st.session_state["preset_name"]),
    )
    st.session_state["preset_name"] = selected_preset
    preset_data = PRESETS[selected_preset]

    use_exact_rho = st.checkbox("Compensar densidad real del agua por temperatura", value=False)

    st.markdown("---")
    st.subheader("Lead Times ICE-Pilot (Días)")
    lead_times_mod = {}
    for cat, val in LEAD_TIMES_ESTANDAR.items():
        lead_times_mod[cat] = st.number_input(f"LT {cat}", min_value=1, max_value=30, value=val)
    actividades_totales = st.number_input(
        "Actividades semanales planificadas:",
        min_value=1,
        max_value=100,
        value=ACTIVIDADES_DEMO_TOTAL,
    )

    st.markdown("---")
    key_env = obtener_api_key()
    key_input = st.text_input("Gemini API Key (opcional en local):", type="password", value="")
    api_key_activa = key_input.strip() if key_input.strip() else key_env
    if api_key_activa:
        st.caption("API Key activa detectada.")
    else:
        st.caption("Sin API Key: ICE-Pilot usará respaldo local; para IA en vivo configure Secrets.")

st.title("ObraLab Guard — Control Técnico AEC y Ciber-Integridad")
st.caption(
    "Ensayos NTP 400.021 / 400.022 / 400.017 · Optimizador de Mezcla en Obra · Agenda ICE · Escudo DLP y SHA-256"
)

tab1, tab2, tab3, tab4 = st.tabs([
    "1. Laboratorio NTP",
    "2. Mezcla en Obra",
    "3. Agenda ICE (ICE-Pilot)",
    "4. Escudo Ciber y Auditoría IA",
])

# ==============================================================================
# TAB 1: LABORATORIO NTP
# ==============================================================================
with tab1:
    c_def: CoarseRawInput = preset_data["coarse"]
    f_def: FineRawInput = preset_data["fine"]
    m_def: MixDesignTarget = preset_data["mix"]

    col_in, col_res = st.columns([5, 7])
    with col_in:
        st.subheader("Datos Experimentales")
        st.markdown("**Agregado Grueso (NTP 400.021 / 400.017)**")
        g1, g2, g3 = st.columns(3)
        c_ws = g1.number_input("Ws seco (g)", value=float(c_def.ws), step=0.1, key=f"cws_{selected_preset}")
        c_psss = g2.number_input("Psss (g)", value=float(c_def.psss), step=0.1, key=f"cpsss_{selected_preset}")
        c_psum = g3.number_input("Psum (g)", value=float(c_def.psum), step=0.1, key=f"cpsum_{selected_preset}")
        g4, g5, g6 = st.columns(3)
        c_wms = g4.number_input("Wm suelto (kg)", value=float(c_def.wm_suelto), step=0.01, key=f"cwms_{selected_preset}")
        c_wmc = g5.number_input("Wm comp. (kg)", value=float(c_def.wm_compactado), step=0.01, key=f"cwmc_{selected_preset}")
        c_vr = g6.number_input("Vr (m³)", value=float(c_def.vr), format="%.4f", key=f"cvr_{selected_preset}")

        st.markdown("**Agregado Fino (NTP 400.022 / Fiola 500 mL)**")
        f1, f2, f3 = st.columns(3)
        f_ws = f1.number_input("Ws fino (g)", value=float(f_def.ws), step=0.1, key=f"fws_{selected_preset}")
        f_psss = f2.number_input("Psss fino (g)", value=float(f_def.psss), step=0.1, key=f"fpsss_{selected_preset}")
        f_mt = f3.number_input("Mt total (g)", value=float(f_def.mt), step=0.1, key=f"fmt_{selected_preset}")
        f4, f5, f6 = st.columns(3)
        f_mf = f4.number_input("Mf fiola (g)", value=float(f_def.mf), step=0.1, key=f"fmf_{selected_preset}")
        f_wms = f5.number_input("Wm suelto (kg)", value=float(f_def.wm_suelto), format="%.4f", key=f"fwms_{selected_preset}")
        f_wmc = f6.number_input("Wm comp. (kg)", value=float(f_def.wm_compactado), format="%.4f", key=f"fwmc_{selected_preset}")

    coarse_cur = CoarseRawInput(
        c_ws, c_psss, c_psum, c_vr, c_def.wr, c_wms, c_wmc,
        st.session_state.get("hum_grueso", float(c_def.humedad_obra_pct))
    )
    fine_cur = FineRawInput(
        f_ws, f_psss, f_def.vf, f_mf, f_mt, f_def.vr, f_def.wr, f_wms, f_wmc,
        st.session_state.get("hum_fino", float(f_def.humedad_obra_pct))
    )
    mix_cur = MixDesignTarget(
        st.session_state.get("fc_diseno", float(m_def.fc_kg_cm2)),
        st.session_state.get("cem_m3", float(m_def.cemento_kg_m3)),
        st.session_state.get("agua_sss_m3", float(m_def.agua_diseno_sss_l_m3)),
        m_def.arena_sss_kg_m3,
        m_def.piedra_sss_kg_m3,
        st.session_state.get("bolsas_tanda", float(m_def.bolsas_por_tanda)),
        m_def.agua_temp_c,
    )

    analysis = calculate_ntp_analysis(coarse_cur, fine_cur, mix_cur, use_exact_rho)

    with col_res:
        st.subheader("Resumen de Propiedades Físicas")
        df_res = pd.DataFrame([
            ["Peso específico de masa, Gmb", "—", f"{analysis['fino']['gmb']:.4f}", f"{analysis['grueso']['gmb']:.4f}"],
            ["Peso específico SSS, Gsss", "—", f"{analysis['fino']['gsss']:.4f}", f"{analysis['grueso']['gsss']:.4f}"],
            ["Peso específico aparente, Gsa", "—", f"{analysis['fino']['gsa']:.4f}", f"{analysis['grueso']['gsa']:.4f}"],
            ["Absorción, Ab", "%", f"{analysis['fino']['ab']:.3f}", f"{analysis['grueso']['ab']:.3f}"],
            ["Peso unitario suelto, PUS", "kg/m³", f"{analysis['fino']['pus']:.0f}", f"{analysis['grueso']['pus']:.0f}"],
            ["Peso unitario compactado, PUC", "kg/m³", f"{analysis['fino']['puc']:.0f}", f"{analysis['grueso']['puc']:.0f}"],
            ["Vacíos (Suelto / Compactado)", "%", f"{analysis['fino']['vacios_suelto']:.1f} / {analysis['fino']['vacios_comp']:.1f}", f"{analysis['grueso']['vacios_suelto']:.1f} / {analysis['grueso']['vacios_comp']:.1f}"],
        ], columns=["Parámetro", "Unidad", "Agregado fino", "Agregado grueso"])
        st.dataframe(df_res, use_container_width=True, hide_index=True)

        st.subheader("Validación de Invariantes Físicos y Forenses")
        for inv in analysis["invariants"]:
            icon = "✅" if inv["status"] == "OK" else ("⚠️" if inv["status"] == "ADVERTENCIA" else "⛔")
            st.write(f"{icon} **{inv['label']}** ({inv['norma']}): {inv['detail']}")

# ==============================================================================
# TAB 2: MEZCLA EN OBRA
# ==============================================================================
with tab2:
    st.subheader("Condición Actual de Acopio en Obra")
    c_hum1, c_hum2, c_hum3 = st.columns(3)
    hum_fino = c_hum1.slider(
        "Humedad natural Arena en obra (%)",
        0.0, 10.0, float(f_def.humedad_obra_pct), 0.1,
        key="hum_fino",
    )
    hum_grueso = c_hum2.slider(
        "Humedad natural Piedra en obra (%)",
        0.0, 5.0, float(c_def.humedad_obra_pct), 0.1,
        key="hum_grueso",
    )
    bolsas_tanda = c_hum3.number_input(
        "Bolsas de cemento por tanda (42.5 kg)",
        min_value=0.5, max_value=10.0, value=float(m_def.bolsas_por_tanda), step=0.5,
        key="bolsas_tanda",
    )

    m1, m2, m3 = st.columns(3)
    m1.number_input("f'c diseño (kg/cm²)", value=float(m_def.fc_kg_cm2), step=10.0, key="fc_diseno")
    m2.number_input("Cemento diseño (kg/m³)", value=float(m_def.cemento_kg_m3), step=5.0, key="cem_m3")
    m3.number_input("Agua diseño SSS (L/m³)", value=float(m_def.agua_diseno_sss_l_m3), step=5.0, key="agua_sss_m3")

    # Recalcular con valores actualizados de sliders
    coarse_cur.humedad_obra_pct = hum_grueso
    fine_cur.humedad_obra_pct = hum_fino
    mix_cur.bolsas_por_tanda = bolsas_tanda
    analysis_obra = calculate_ntp_analysis(coarse_cur, fine_cur, mix_cur, use_exact_rho)
    fm = analysis_obra["field_mix"]

    if fm["semaforo"] == "PROCEDER":
        st.success(f"**PROCEDER:** {fm['mensaje']}")
    elif fm["semaforo"] == "AJUSTAR_MEZCLA":
        st.warning(f"**AJUSTAR MEZCLA:** {fm['mensaje']}")
    else:
        st.error(f"**DETENER VACIADO:** {fm['mensaje']}")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Cemento / tanda", f"{fm['cemento_tanda_kg']:.1f} kg")
    k2.metric("Agua real a verter", f"{fm['agua_tanda_l']:.1f} L", f"{fm['agua_real_m3']:.1f} L/m³")
    k3.metric("Arena húmeda (18 L)", f"{fm['arena_latas_18l']:.2f} latas", f"{fm['arena_humeda_tanda_kg']:.1f} kg")
    k4.metric("Piedra húmeda (18 L)", f"{fm['piedra_latas_18l']:.2f} latas", f"{fm['piedra_humeda_tanda_kg']:.1f} kg")

    st.info(
        f"Sin corrección de humedad, la relación a/c pasaría de **{fm['ac_diseno']:.3f}** a **{fm['ac_sin_corregir']:.3f}**, "
        f"reduciendo la resistencia estimada a **{fm['fc_estimado_sin_corregir']} kg/cm²** (pérdida de **{fm['fc_perdida_pct']}%**)."
    )

# ==============================================================================
# TAB 3: AGENDA ICE (ICE-PILOT)
# ==============================================================================
with tab3:
    b1, b2 = st.columns(2)
    if b1.button("Cargar Reporte Demo (datos sintéticos)", use_container_width=True):
        st.session_state["texto_ice"] = TEXTO_DEMO_OBRA.strip()
        st.session_state.pop("ultimo_ice", None)
        st.rerun()
    if b2.button("Probar Barrera de Seguridad (Prompt Injection)", use_container_width=True):
        st.session_state["texto_ice"] = TEXTO_DEMO_INYECCION.strip()
        st.session_state.pop("ultimo_ice", None)
        st.rerun()

    texto_ice = st.text_area("Reporte crudo de obra (WhatsApp, correos, minutas):", key="texto_ice", height=170)

    if st.button("Analizar y Priorizar Agenda ICE", type="primary", use_container_width=True):
        hoy = date.today()
        with st.spinner("Ejecutando escudo DLP y extracción estructurada..."):
            restricciones, es_fb, bloq, rep_seg, detalle = extraer_restricciones_ia(texto_ice, api_key_activa, hoy)
        st.session_state["ultimo_ice"] = {
            "restricciones": restricciones,
            "es_fb": es_fb,
            "bloq": bloq,
            "rep_seg": rep_seg,
            "detalle": detalle,
            "hoy": hoy,
        }

    if "ultimo_ice" in st.session_state:
        d_ice = st.session_state["ultimo_ice"]
        rep_seg = d_ice["rep_seg"]
        if d_ice["bloq"]:
            st.error(
                f"Procesamiento interrumpido por seguridad (patrón detectado: `{rep_seg['patron_inyeccion_detectado']}`)."
            )
            st.caption(rep_seg["nota_transparencia"])
        else:
            if rep_seg["total_redacciones"] > 0:
                resumen = ", ".join(f"{c} {k}" for k, c in rep_seg["dlp_aplicado"].items())
                st.success(f"DLP activo: {rep_seg['total_redacciones']} datos sensibles anonimizados ({resumen}).")
            with st.expander("Ver texto encapsulado enviado a IA"):
                st.code(rep_seg["payload_aislado"], language="xml")
            st.caption(d_ice["detalle"])

            eval_ice = evaluar_plan_determinista(
                d_ice["restricciones"], actividades_totales, lead_times_mod, d_ice["hoy"]
            )
            kpis = eval_ice["kpis"]
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("PPC Proyectado", f"{kpis['ppc_proyectado']}%")
            c2.metric("Restricciones Críticas", f"{kpis['criticas']}")
            c3.metric("En Alerta (<= 3d)", f"{kpis['alertas']}")
            c4.metric("Total Identificadas", f"{kpis['total_restricciones']}")

            items = eval_ice["items_priorizados"]
            if items:
                df_ice = pd.DataFrame(items)[[
                    "semaforo", "actividad", "categoria", "responsable",
                    "fecha_inicio", "fecha_limite_gestion", "holgura"
                ]]
                df_ice.columns = [
                    "Estado", "Actividad", "Categoría", "Responsable",
                    "Inicio Obra", "Límite Gestión", "Holgura (días)"
                ]
                st.dataframe(df_ice, use_container_width=True, hide_index=True)

                md_out = f"# Agenda Sesión ICE - {d_ice['hoy']}\n\n**PPC Proyectado:** {kpis['ppc_proyectado']}%\n\n"
                for idx, it in enumerate(items, 1):
                    with st.expander(f"#{idx} · {it['actividad']} [{it['semaforo']}] — Holgura {it['holgura']} d"):
                        st.write(f"**Detalle:** {it['descripcion']}")
                        st.text_area("Borrador RFI:", value=it["borrador_accion"], key=f"rfi_py_{idx}")
                    md_out += f"## #{idx}: {it['actividad']} [{it['semaforo']}]\n- **RFI:** {it['borrador_accion']}\n\n"

                st.download_button(
                    "Descargar Agenda ICE (.md)",
                    data=md_out,
                    file_name=f"Agenda_ICE_{d_ice['hoy'].strftime('%Y%m%d')}.md",
                    mime="text/markdown",
                )

# ==============================================================================
# TAB 4: ESCUDO CIBER Y AUDITORÍA IA MULTIMODAL
# ==============================================================================
with tab4:
    st.subheader("1. Protección DLP y Auditoría Multimodal NTP con IA")
    notas_ntp = st.text_area("Notas o cabecera del informe:", value=preset_data["notes"], height=100)
    rep_ntp = proteger(notas_ntp)
    st.caption(f"DLP detectó {rep_ntp['total_redacciones']} elementos sensibles antes de salir hacia IA.")

    archivo_pdf = st.file_uploader("Adjuntar informe PDF o foto de obra (opcional):", type=["pdf", "png", "jpg", "jpeg"])
    if st.button("Ejecutar Auditoría IA NTP/RNE", type="primary"):
        bytes_file = archivo_pdf.read() if archivo_pdf else None
        mime_file = archivo_pdf.type if archivo_pdf else None
        with st.spinner("Consultando agente auditor Gemini con verificación de versión..."):
            res_ia, _, model_used, err_ia = auditar_expediente_ntp_ia(
                api_key_activa, analysis_obra, notas_ntp, bytes_file, mime_file
            )
        if err_ia:
            st.error(err_ia)
        elif res_ia:
            st.success(f"Auditoría completada con modelo verificado: `{model_used}` · Semáforo: **{res_ia.semaforo}**")
            st.write(res_ia.resumen_ejecutivo)
            st.info(f"**Acción inmediata:** {res_ia.accion_inmediata}")
            st.dataframe(pd.DataFrame([h.model_dump() for h in res_ia.hallazgos]), use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("2. Sello Criptográfico SHA-256, QR y Verificación Anti-Fraude")
    decision_ing = st.radio(
        "Decisión profesional del ingeniero responsable:",
        ["APROBADO_CON_CRITERIO", "RECHAZADO_REENSAYO"],
        horizontal=True,
    )
    obs_ing = st.text_input(
        "Sustento técnico:",
        value="Verificado conforme NTP 400.021/400.022/400.017. Aplicar corrección de agua en obra.",
    )

    if st.button("Emitir Acta Sellada con QR"):
        dossier = {
            "fino_gmb": round(analysis_obra["fino"]["gmb"], 4),
            "fino_ab": round(analysis_obra["fino"]["ab"], 3),
            "grueso_gmb": round(analysis_obra["grueso"]["gmb"], 4),
            "agua_tanda_l": round(fm["agua_tanda_l"], 2),
            "decision": decision_ing,
            "observacion": proteger(obs_ing)["texto_sanitizado"],
            "issued_at": datetime.now(timezone.utc).isoformat(),
        }
        sha_hash = compute_sha256(dossier)
        qr_bytes = generate_qr_png_bytes({"sistema": "ObraLab-Guard", "sha256": sha_hash})
        st.session_state["sealed_py"] = {"dossier": dossier, "hash": sha_hash, "qr": qr_bytes}

    if "sealed_py" in st.session_state:
        sealed = st.session_state["sealed_py"]
        cs1, cs2 = st.columns([3, 7])
        cs1.image(sealed["qr"], caption="QR de verificación SHA-256", width=190)
        cs2.code(sealed["hash"], language="text")
        tamper_val = cs2.number_input(
            "Probar integridad cambiando Gmb fino en el documento recibido:",
            value=float(sealed["dossier"]["fino_gmb"]),
            step=0.01,
            format="%.4f",
        )
        test_doc = copy.deepcopy(sealed["dossier"])
        test_doc["fino_gmb"] = round(tamper_val, 4)
        recalc = compute_sha256(test_doc)
        if recalc == sealed["hash"]:
            cs2.success("DOCUMENTO ÍNTEGRO — Hash SHA-256 verificado bit a bit.")
        else:
            cs2.error(f"ALERTA DE INTEGRIDAD — Certificado alterado. Hash recalculado: {recalc}")
