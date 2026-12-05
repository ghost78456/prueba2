"""
Canal móvil complementario de Telegram para ObraLab Guard (@ObraLab_bot).
Reutiliza cyber_shield, rag_engine y ai_auditor en memoria (sin Make ni logs de terceros).
Incluye límite de 5 consultas por minuto por chat para proteger la cuota de Gemini API.
"""

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from typing import Any, Dict, List, Optional, Tuple

from ai_auditor import dispatch_telegram_alert, extraer_restricciones_ia

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "").strip()

MAX_FILE_BYTES = 10 * 1024 * 1024  # 10 MB
MAX_CONSULTAS_POR_MINUTO = 5
VENTANA_SEGUNDOS = 60.0

_HISTORIAL_POR_CHAT: Dict[int, List[float]] = {}


def verificar_limite_chat(chat_id: int, ahora: Optional[float] = None) -> Tuple[bool, int]:
    """Permite máximo 5 consultas por minuto por chat_id; devuelve (permitido, espera_seg)."""
    ts = time.monotonic() if ahora is None else ahora
    previos = [t for t in _HISTORIAL_POR_CHAT.get(chat_id, []) if (ts - t) < VENTANA_SEGUNDOS]
    if len(previos) >= MAX_CONSULTAS_POR_MINUTO:
        espera = max(1, int(VENTANA_SEGUNDOS - (ts - previos[0])) + 1)
        _HISTORIAL_POR_CHAT[chat_id] = previos
        return False, espera

    previos.append(ts)
    _HISTORIAL_POR_CHAT[chat_id] = previos
    return True, 0


def _base_url(token: str) -> str:
    return f"https://api.telegram.org/bot{token}"


def _file_base_url(token: str) -> str:
    return f"https://api.telegram.org/file/bot{token}"


def telegram_api(metodo: str, params: Dict[str, Any], token: str = "") -> Dict[str, Any]:
    tok = (token or TELEGRAM_TOKEN).strip()
    data = urllib.parse.urlencode(params).encode("utf-8")
    req = urllib.request.Request(f"{_base_url(tok)}/{metodo}", data=data)
    with urllib.request.urlopen(req, timeout=35) as resp:
        return json.loads(resp.read().decode("utf-8"))


def descargar_adjunto(msg: Dict[str, Any], token: str = "") -> Tuple[Optional[bytes], Optional[str], str]:
    """Descarga foto o PDF enviado desde Telegram para análisis multimodal."""
    tok = (token or TELEGRAM_TOKEN).strip()
    file_id = None
    mime_type = None
    file_name = ""

    if msg.get("photo"):
        file_id = msg["photo"][-1]["file_id"]
        mime_type = "image/jpeg"
        file_name = "foto_obra.jpg"
    elif msg.get("document"):
        doc = msg["document"]
        mime = doc.get("mime_type", "")
        size = doc.get("file_size", 0)
        if mime in ("application/pdf", "image/jpeg", "image/png", "image/webp") and size <= MAX_FILE_BYTES:
            file_id = doc["file_id"]
            mime_type = mime
            file_name = doc.get("file_name", "adjunto_obra")

    if not file_id:
        return None, None, ""

    info = telegram_api("getFile", {"file_id": file_id}, token=tok)
    file_path = info.get("result", {}).get("file_path")
    if not file_path:
        return None, None, ""

    with urllib.request.urlopen(f"{_file_base_url(tok)}/{file_path}", timeout=25) as resp:
        return resp.read(), mime_type, file_name


def item_a_dict(item: Any) -> Dict[str, Any]:
    if hasattr(item, "model_dump"):
        return item.model_dump()
    if isinstance(item, dict):
        return item
    return {}


def formatear_respuesta(resultado: Dict[str, Any]) -> str:
    rep_seg = resultado.get("rep_seg", {})

    if resultado.get("bloqueado"):
        patron = rep_seg.get("patron_inyeccion_detectado", "patron sospechoso")
        return (
            "BLOQUEADO POR SEGURIDAD (OWASP LLM01)\n"
            f"Se detecto un posible intento de Prompt Injection ({patron}).\n"
            "El mensaje no fue enviado al modelo de IA. Requiere revision manual del ingeniero."
        )

    redacciones = rep_seg.get("total_redacciones", 0)
    num_rag = len(resultado.get("rag_fragments", []))
    resumen = resultado.get("resumen_operativo", "").strip()
    items = resultado.get("items", [])
    es_fallback = bool(resultado.get("es_fallback"))
    model_used = resultado.get("model_used", "desconocido")
    usage = resultado.get("usage_info")

    lineas = ["ANALISIS TECNICO DE CAMPO — ObraLab Guard (DLP + RAG)"]
    if es_fallback:
        lineas.append("AVISO - MODO RESPALDO: resultados de ejemplo sintetico, NO generados desde tu texto con IA en vivo.")
    else:
        meta_txt = f"Procesado en vivo con {model_used}."
        if usage:
            meta_txt += f" Tokens: {usage['prompt_tokens']} in / {usage['output_tokens']} out (costo est. ref. ~US$ {usage['costo_usd_est']:.6f})."
        lineas.append(meta_txt)

    lineas.append(f"Escudo DLP: {redacciones} dato(s) sensible(s) protegidos antes de consultar la IA.")
    lineas.append(f"Resúmenes normativos oficiales consultados (solo lectura): {num_rag}.")

    if resumen:
        lineas.append(f"\nResumen:\n{resumen}")

    if items:
        lineas.append(f"\nRestricciones propuestas ({len(items)}) — validar fechas y categorias:")
        for idx, raw_item in enumerate(items[:5], 1):
            it = item_a_dict(raw_item)
            actividad = (
                it.get("actividad")
                or it.get("restriccion")
                or it.get("descripcion")
                or "Hallazgo detectado"
            )
            categoria = it.get("categoria", "GENERAL")
            norma = it.get("norma_id") or it.get("norma_fuente") or ""
            seccion = it.get("norma_seccion") or ""
            accion = (
                it.get("borrador_accion")
                or it.get("accion_recomendada")
                or it.get("borrador_rfi")
                or ""
            )

            bloque = f"\n{idx}. {actividad} [{categoria}]"
            if norma:
                bloque += f"\n   Referencia normativa (verificar enlace): {norma}" + (f" ({seccion})" if seccion else "")
            if accion:
                bloque += f"\n   Accion sugerida (requiere validacion humana): {accion}"
            lineas.append(bloque)

    lineas.append("\nHuman-in-the-Loop: Este reporte es apoyo tecnico; la persona decide y verifica cada dato.")
    return "\n".join(lineas)


def enviar_seguro(chat_id: int, texto: str, token: str = "") -> None:
    tok = (token or TELEGRAM_TOKEN).strip()
    res = dispatch_telegram_alert(str(chat_id), texto, tok)
    if not res.get("delivered"):
        print(f"Aviso de envio (chat {chat_id}): {res.get('message')}")


def iniciar_bot() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not token:
        print("ERROR: Define TELEGRAM_BOT_TOKEN antes de iniciar el bot.")
        sys.exit(1)

    telegram_api("deleteWebhook", {"drop_pending_updates": "true"}, token=token)
    print(
        f"Bot activo (@ObraLab_bot) con cyber_shield + RAG + soporte multimodal "
        f"(limite: {MAX_CONSULTAS_POR_MINUTO} consultas/min por chat). Ctrl+C para detener."
    )

    offset = 0
    while True:
        try:
            updates = telegram_api("getUpdates", {"offset": offset, "timeout": 25}, token=token)
            for upd in updates.get("result", []):
                offset = upd["update_id"] + 1
                msg = upd.get("message")
                if not msg:
                    continue

                chat_id = msg["chat"]["id"]
                texto = (msg.get("text") or msg.get("caption") or "").strip()
                has_media = bool(msg.get("photo") or msg.get("document"))

                if not texto and not has_media:
                    continue

                if texto.startswith("/start"):
                    enviar_seguro(
                        chat_id,
                        "Hola. Soy el canal movil complementario de ObraLab Guard.\n"
                        "Envia un reporte de obra, una foto de campo o un PDF tecnico "
                        "para analizar restricciones con escudo DLP y resúmenes normativos oficiales.\n"
                        "Nota: el filtro DLP redacta solo texto; las fotos/PDFs no se redactan, envia unicamente archivos sinteticos.\n"
                        f"Limite operativo: {MAX_CONSULTAS_POR_MINUTO} consultas por minuto por chat.",
                        token=token,
                    )
                    continue

                permitido, espera_seg = verificar_limite_chat(chat_id)
                if not permitido:
                    enviar_seguro(
                        chat_id,
                        f"Limite de uso alcanzado ({MAX_CONSULTAS_POR_MINUTO} consultas/min por chat para cuidar cuota API). "
                        f"Intenta nuevamente en {espera_seg} segundos.",
                        token=token,
                    )
                    continue

                enviar_seguro(chat_id, "Procesando con escudo DLP y base normativa oficial...", token=token)

                file_bytes, file_mime, file_name = descargar_adjunto(msg, token=token)
                if not texto and file_bytes:
                    texto = "Analiza esta evidencia tecnica de obra adjunta y reporta hallazgos o incumplimientos normativos."

                print(f"Chat {chat_id} | texto={len(texto)} chars | adjunto={file_name or 'ninguno'}")
                resultado = extraer_restricciones_ia(
                    texto_crudo=texto,
                    api_key=gemini_key,
                    fecha_hoy=date.today(),
                    uploaded_bytes=file_bytes,
                    uploaded_mime=file_mime,
                    uploaded_name=file_name,
                )
                respuesta = formatear_respuesta(resultado)
                enviar_seguro(chat_id, respuesta, token=token)

        except KeyboardInterrupt:
            print("\nBot detenido.")
            break
        except Exception as exc:
            print("Error temporal (reintentando en 3s):", exc)
            time.sleep(3)


if __name__ == "__main__":
    iniciar_bot()