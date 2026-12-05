"""
Motor determinista de ensayos de agregados y dosificación en obra.
Basado en NTP 400.021 (ASTM C127), NTP 400.022 (ASTM C128) y NTP 400.017 (ASTM C29).
"""

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class CoarseRawInput:
    ws: float
    psss: float
    psum: float
    vr: float
    wr: float
    wm_suelto: float
    wm_compactado: float
    humedad_obra_pct: float


@dataclass
class FineRawInput:
    ws: float
    psss: float
    vf: float
    mf: float
    mt: float
    vr: float
    wr: float
    wm_suelto: float
    wm_compactado: float
    humedad_obra_pct: float


@dataclass
class MixDesignTarget:
    fc_kg_cm2: float
    cemento_kg_m3: float
    agua_diseno_sss_l_m3: float
    arena_sss_kg_m3: float
    piedra_sss_kg_m3: float
    bolsas_por_tanda: float
    agua_temp_c: float


PRESETS: Dict[str, dict] = {
    "Informe UNI EC-611 (Base Verificada)": {
        "coarse": CoarseRawInput(2992.8, 3000.0, 1919.5, 0.0094, 4.33, 18.22, 20.07, 0.241),
        "fine": FineRawInput(495.2, 500.0, 500.0, 145.7, 964.9, 0.002832, 1.5707, 6.1821, 6.5949, 0.969),
        "mix": MixDesignTarget(210.0, 365.0, 195.0, 760.0, 1010.0, 1.0, 20.0),
        "notes": (
            "INFORME N°3 UNI FIC EC-611. Docentes: Nombres ejemplo. "
            "Integrantes: Estudiante Prueba (20251248H). Ubicación cantera ref: -12.0171, -77.0503. "
            "Contacto obra: residente@ejemplo-obra.pe / +51 987654321."
        ),
    },
    "Escenario Obra con Arena Húmeda (Lluvia)": {
        "coarse": CoarseRawInput(2992.8, 3000.0, 1919.5, 0.0094, 4.33, 18.22, 20.07, 1.8),
        "fine": FineRawInput(495.2, 500.0, 500.0, 145.7, 964.9, 0.002832, 1.5707, 6.1821, 6.5949, 6.2),
        "mix": MixDesignTarget(210.0, 365.0, 195.0, 760.0, 1010.0, 1.0, 21.0),
        "notes": (
            "Alerta de campo: arena recién lavada acopiada sin cobertura tras llovizna nocturna. "
            "Maestro reporta mezcla muy fluida antes de vaciado de columnas del eje B-3."
        ),
    },
    "Anomalía de Ensayo / Posible Alteración": {
        "coarse": CoarseRawInput(2992.8, 3000.0, 1919.5, 0.0094, 4.33, 18.22, 20.07, 0.241),
        "fine": FineRawInput(495.2, 500.0, 500.0, 145.7, 954.2, 0.002832, 1.5707, 6.1821, 6.5949, 0.5),
        "mix": MixDesignTarget(210.0, 365.0, 195.0, 760.0, 1010.0, 1.0, 27.0),
        "notes": (
            "Certificado recibido de proveedor externo. Revisar consistencia entre peso en fiola (Mt) "
            "y gravedad específica reportada en resumen."
        ),
    },
}


def _safe_div(num: float, den: float) -> float:
    return 0.0 if abs(den) < 1e-9 else num / den


def water_density_at_temp(temp_c: float) -> float:
    if 18.0 <= temp_c <= 26.0:
        return 1.0 - (temp_c - 4.0) * 0.00012
    return 1.0


def calculate_ntp_analysis(
    coarse: CoarseRawInput,
    fine: FineRawInput,
    mix: MixDesignTarget,
    use_exact_water_density: bool = False,
) -> dict:
    rho_w = water_density_at_temp(mix.agua_temp_c) if use_exact_water_density else 1.0

    # Agregado Grueso (NTP 400.021 / 400.017)
    v_grueso = _safe_div(coarse.psss - coarse.psum, rho_w)
    gmb_grueso = _safe_div(coarse.ws, v_grueso)
    gsss_grueso = _safe_div(coarse.psss, v_grueso)
    gsa_grueso = _safe_div(coarse.ws, _safe_div(coarse.ws - coarse.psum, rho_w))
    ab_grueso = _safe_div(coarse.psss - coarse.ws, coarse.ws) * 100.0
    pus_grueso = _safe_div(coarse.wm_suelto - coarse.wr, coarse.vr)
    puc_grueso = _safe_div(coarse.wm_compactado - coarse.wr, coarse.vr)
    vacios_suelto_grueso = _safe_div(gmb_grueso * 1000.0 - pus_grueso, gmb_grueso * 1000.0) * 100.0
    vacios_comp_grueso = _safe_div(gmb_grueso * 1000.0 - puc_grueso, gmb_grueso * 1000.0) * 100.0

    # Agregado Fino (NTP 400.022 / 400.017)
    m_agua_anadida = fine.mt - fine.psss - fine.mf
    v_fino = fine.vf - _safe_div(m_agua_anadida, rho_w)
    gmb_fino = _safe_div(fine.ws, v_fino)
    gsss_fino = _safe_div(fine.psss, v_fino)
    gsa_fino = _safe_div(fine.ws, v_fino - (fine.psss - fine.ws))
    ab_fino = _safe_div(fine.psss - fine.ws, fine.ws) * 100.0
    pus_fino = _safe_div(fine.wm_suelto - fine.wr, fine.vr)
    puc_fino = _safe_div(fine.wm_compactado - fine.wr, fine.vr)
    vacios_suelto_fino = _safe_div(gmb_fino * 1000.0 - pus_fino, gmb_fino * 1000.0) * 100.0
    vacios_comp_fino = _safe_div(gmb_fino * 1000.0 - puc_fino, gmb_fino * 1000.0) * 100.0

    # Invariantes físicos y forenses
    invariants: List[dict] = []

    order_ok = (gmb_grueso < gsss_grueso < gsa_grueso) and (gmb_fino < gsss_fino < gsa_fino)
    invariants.append({
        "label": "Jerarquía física Gmb < Gsss < Gsa",
        "norma": "NTP 400.021 / 400.022",
        "status": "OK" if order_ok else "CRITICO",
        "detail": (
            f"Orden consistente (Fino {gmb_fino:.4f} < {gsss_fino:.4f} < {gsa_fino:.4f})."
            if order_ok
            else "Inconsistencia física: Psss < Ws o error en pesaje sumergido/fiola."
        ),
    })

    diff_fino = abs(gsss_fino - gmb_fino * (1.0 + ab_fino / 100.0))
    diff_grueso = abs(gsss_grueso - gmb_grueso * (1.0 + ab_grueso / 100.0))
    id_ok = diff_fino < 0.001 and diff_grueso < 0.001
    invariants.append({
        "label": "Coherencia interna Gsss = Gmb·(1 + Ab/100)",
        "norma": "Verificación algebraica",
        "status": "OK" if id_ok else "CRITICO",
        "detail": (
            "Identidad exacta verificada (desviación < 0.001). Sin alteración manual."
            if id_ok
            else "Discrepancia entre masa seca, SSS y absorción."
        ),
    })

    range_ok = (2.4 <= gmb_fino <= 2.9) and (2.4 <= gmb_grueso <= 2.9)
    invariants.append({
        "label": "Intervalo de peso normal (2.40 – 2.90)",
        "norma": "RNE E.060 / ASTM C33",
        "status": "OK" if range_ok else "ADVERTENCIA",
        "detail": (
            f"Rocas densas: Fino {gmb_fino:.4f}, Grueso {gmb_grueso:.4f}."
            if range_ok
            else f"Fuera de rango normal (Fino {gmb_fino:.4f}, Grueso {gmb_grueso:.4f}). Posible aire atrapado."
        ),
    })

    max_ab = max(ab_fino, ab_grueso)
    invariants.append({
        "label": "Control de absorción (< 1.0% baja; > 2.5% crítico)",
        "norma": "NTP 400.022 / Diseño ACI",
        "status": "CRITICO" if max_ab > 2.5 else ("ADVERTENCIA" if max_ab > 0.9 else "OK"),
        "detail": f"Fino {ab_fino:.3f}% ({ab_fino * 10:.1f} kg/ton), Grueso {ab_grueso:.3f}% ({ab_grueso * 10:.1f} kg/ton).",
    })

    voids_ok = (puc_grueso > pus_grueso) and (puc_fino > pus_fino) and (vacios_comp_grueso > vacios_comp_fino)
    invariants.append({
        "label": "Esqueleto granular: compactación y vacíos",
        "norma": "NTP 400.017 / ASTM C29",
        "status": "OK" if voids_ok else "ADVERTENCIA",
        "detail": (
            f"Vacíos grueso ({vacios_comp_grueso:.1f}%) > fino ({vacios_comp_fino:.1f}%)."
            if voids_ok
            else "Relación de vacíos atípica; verificar varillado y enrase."
        ),
    })

    # Optimización de Tanda en Obra
    arena_seca_m3 = _safe_div(mix.arena_sss_kg_m3, 1.0 + ab_fino / 100.0)
    piedra_seca_m3 = _safe_div(mix.piedra_sss_kg_m3, 1.0 + ab_grueso / 100.0)
    agua_aporte_fino = arena_seca_m3 * ((fine.humedad_obra_pct - ab_fino) / 100.0)
    agua_aporte_grueso = piedra_seca_m3 * ((coarse.humedad_obra_pct - ab_grueso) / 100.0)

    agua_real_m3 = max(0.0, mix.agua_diseno_sss_l_m3 - agua_aporte_fino - agua_aporte_grueso)
    ac_diseno = _safe_div(mix.agua_diseno_sss_l_m3, mix.cemento_kg_m3)
    ac_sin_corregir = _safe_div(mix.agua_diseno_sss_l_m3 + agua_aporte_fino + agua_aporte_grueso, mix.cemento_kg_m3)
    ratio_ac = _safe_div(ac_diseno, max(0.25, ac_sin_corregir))
    fc_estimado = round(mix.fc_kg_cm2 * (ratio_ac ** 1.35))
    fc_perdida_pct = max(0, round(((mix.fc_kg_cm2 - fc_estimado) / mix.fc_kg_cm2) * 100.0))

    cemento_tanda_kg = mix.bolsas_por_tanda * 42.5
    factor = _safe_div(cemento_tanda_kg, mix.cemento_kg_m3)
    agua_tanda_l = agua_real_m3 * factor
    arena_humeda_tanda_kg = arena_seca_m3 * (1.0 + fine.humedad_obra_pct / 100.0) * factor
    piedra_humeda_tanda_kg = piedra_seca_m3 * (1.0 + coarse.humedad_obra_pct / 100.0) * factor
    arena_latas_18l = _safe_div(arena_humeda_tanda_kg, pus_fino * 0.018)
    piedra_latas_18l = _safe_div(piedra_humeda_tanda_kg, pus_grueso * 0.018)

    has_critical = any(i["status"] == "CRITICO" for i in invariants)
    delta_agua = abs(agua_aporte_fino + agua_aporte_grueso)

    if has_critical or agua_real_m3 <= 40.0:
        semaforo = "DETENER_VACIADO"
        mensaje = (
            "DETENER PARTIDA: Los datos violan invariantes físicos NTP."
            if has_critical
            else "DETENER VACIADO: Humedad excesiva en acopio compromete la relación agua/cemento."
        )
    elif delta_agua >= 12.0 or fc_perdida_pct >= 8:
        semaforo = "AJUSTAR_MEZCLA"
        mensaje = (
            f"AJUSTAR TANDA EN MEZCLADORA: Ajustar a {agua_tanda_l:.1f} L de agua por tanda "
            f"({agua_real_m3:.1f} L/m³). Sin corrección, f'c caería ≈{fc_perdida_pct}%."
        )
    else:
        semaforo = "PROCEDER"
        mensaje = "Agregados cercanos a condición SSS. Dosificar tanda según valores nominales."

    return {
        "rho_w": rho_w,
        "grueso": {
            "gmb": gmb_grueso,
            "gsss": gsss_grueso,
            "gsa": gsa_grueso,
            "ab": ab_grueso,
            "pus": pus_grueso,
            "puc": puc_grueso,
            "vacios_suelto": vacios_suelto_grueso,
            "vacios_comp": vacios_comp_grueso,
        },
        "fino": {
            "gmb": gmb_fino,
            "gsss": gsss_fino,
            "gsa": gsa_fino,
            "ab": ab_fino,
            "pus": pus_fino,
            "puc": puc_fino,
            "vacios_suelto": vacios_suelto_fino,
            "vacios_comp": vacios_comp_fino,
        },
        "invariants": invariants,
        "field_mix": {
            "agua_real_m3": agua_real_m3,
            "agua_aporte_neto_m3": agua_aporte_fino + agua_aporte_grueso,
            "ac_diseno": ac_diseno,
            "ac_sin_corregir": ac_sin_corregir,
            "fc_estimado_sin_corregir": fc_estimado,
            "fc_perdida_pct": fc_perdida_pct,
            "cemento_tanda_kg": cemento_tanda_kg,
            "agua_tanda_l": agua_tanda_l,
            "arena_humeda_tanda_kg": arena_humeda_tanda_kg,
            "piedra_humeda_tanda_kg": piedra_humeda_tanda_kg,
            "arena_latas_18l": arena_latas_18l,
            "piedra_latas_18l": piedra_latas_18l,
            "semaforo": semaforo,
            "mensaje": mensaje,
        },
    }
