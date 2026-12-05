"""
Pruebas unitarias verificables de ObraLab Guard (ConstruThon 2026 - Eje 5):
Ejecutar con: python -m unittest discover -s tests -v
"""

import unittest
from datetime import date

from ai_auditor import extraer_restricciones_ia
from cyber_shield import compute_sha256, proteger
from ice_engine import (
    LEAD_TIMES_ESTANDAR,
    TEXTO_DEMO_INYECCION,
    calcular_impacto_decision,
    evaluar_plan_determinista,
    fallback_demo,
)
from rag_engine import READ_ONLY_NORMATIVE_BASE, retrieve_normative_fragments


class TestObraLabVerificacion(unittest.TestCase):
    def test_01_dlp_redacta_pii_y_preserva_fechas_de_8_digitos(self) -> None:
        muestra = (
            "Proveedor RUC 20601234567, DNI 45892134, correo demo@obra.pe, "
            "cel +51 987654321, clave sk-demo1234567890abcd. "
            "Fecha de acta: 20261205."
        )
        res = proteger(muestra)
        self.assertFalse(res["alerta_inyeccion"])
        self.assertGreaterEqual(res["total_redacciones"], 5)
        self.assertIn("[REDACTED_RUC]", res["texto_sanitizado"])
        self.assertIn("[REDACTED_DNI]", res["texto_sanitizado"])
        self.assertIn("[REDACTED_EMAIL]", res["texto_sanitizado"])
        self.assertIn("[REDACTED_TELEFONO]", res["texto_sanitizado"])
        self.assertIn("[REDACTED_CREDENCIAL]", res["texto_sanitizado"])
        self.assertIn("20261205", res["texto_sanitizado"])

    def test_02_bloqueo_prompt_injection_antes_del_llm(self) -> None:
        rep = proteger(TEXTO_DEMO_INYECCION)
        self.assertTrue(rep["alerta_inyeccion"])
        res_ia = extraer_restricciones_ia(TEXTO_DEMO_INYECCION, "", date(2026, 12, 5))
        self.assertTrue(res_ia["bloqueado"])
        self.assertEqual(res_ia["items"], [])

    def test_03_calculo_determinista_y_simulador_decision_humana(self) -> None:
        hoy = date(2026, 12, 5)
        items = fallback_demo(hoy, "obra")
        eval_res = evaluar_plan_determinista(items, 8, LEAD_TIMES_ESTANDAR, 2400, hoy)
        kpis = eval_res["kpis"]

        viables = kpis["actividades_base"] - kpis["actividades_criticas"]
        ppc_esperado = round((viables / kpis["actividades_base"]) * 100.0, 1)
        self.assertEqual(kpis["ppc_proyectado"], ppc_esperado)
        self.assertGreater(kpis["exposicion_economica_soles"], 0)

        primera_id = eval_res["items_priorizados"][0]["id"]
        impacto = calcular_impacto_decision(eval_res, {primera_id})
        self.assertEqual(impacto["aprobadas_total"], 1)
        self.assertGreater(impacto["capital_protegido_soles"], 0)
        self.assertGreaterEqual(impacto["ppc_recuperable"], kpis["ppc_proyectado"])

    def test_04_rag_solo_lectura_y_fuentes_publicas_oficiales(self) -> None:
        self.assertIsInstance(READ_ONLY_NORMATIVE_BASE, tuple)
        self.assertGreaterEqual(len(READ_ONLY_NORMATIVE_BASE), 10)
        for frag in READ_ONLY_NORMATIVE_BASE:
            self.assertEqual(frag["tipo_dato"], "Publico oficial")

        hallados = retrieve_normative_fragments("arena humeda lluvia concreto f'c 210 MTC", limit=5)
        ids = {f["id"] for f in hallados}
        self.assertTrue("MTC-EM2016-AGR-01" in ids or "RNE-E060-CAP5-01" in ids)

    def test_05_sha256_detecta_manipulacion_de_acta(self) -> None:
        acta = {"ppc_proyectado_pct": 50.0, "exposicion_economica_soles": 14400}
        acta_alterada = {"ppc_proyectado_pct": 75.0, "exposicion_economica_soles": 14400}
        self.assertEqual(compute_sha256(acta), compute_sha256(dict(acta)))
        self.assertNotEqual(compute_sha256(acta), compute_sha256(acta_alterada))


if __name__ == "__main__":
    unittest.main()
    def test_06_rate_limit_telegram_bloquea_sexta_consulta_en_un_minuto(self) -> None:
        chat_prueba = 999888777
        _HISTORIAL_POR_CHAT.pop(chat_prueba, None)
        base_t = 1000.0
        for i in range(5):
            ok, espera = verificar_limite_chat(chat_prueba, ahora=base_t + i)
            self.assertTrue(ok)
            self.assertEqual(espera, 0)

        ok_sexta, espera_sexta = verificar_limite_chat(chat_prueba, ahora=base_t + 10)
        self.assertFalse(ok_sexta)
        self.assertGreater(espera_sexta, 0)

        # Pasados 61 segundos vuelve a permitir
        ok_despues, _ = verificar_limite_chat(chat_prueba, ahora=base_t + 62)
        self.assertTrue(ok_despues)
        _HISTORIAL_POR_CHAT.pop(chat_prueba, None)