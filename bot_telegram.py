"""
Canal móvil complementario de Telegram para ObraLab Guard (@ObraLab_bot).
Atiende cada mensaje en un hilo separado para no bloquear otros chats si Gemini tarda,
omite llamadas a Gemini si no hay texto ni adjunto válido, y aplica límite de 5 consultas/min por chat.
"""

import json
import os
import sys
import threading
import time
import urllib.parse
import urllib.request
from datetime import date
from typing import Any, Dict, List, Optional, Tuple

from ai_auditor import dispatch_telegram_alert, extraer_restricciones_ia

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "").strip()

MAX_FILE_BYTES = 10 * 1024 * 1024  # 10 MB
ALLOWED_MIME_TYPES = ("application/pdf", "image/jpeg", "image/png", "image/webp")
MAX_CONSULTAS_POR_MINUTO = 5
VENTANA_SEGUNDOS = 60.0

_HISTORIAL_POR_CHAT: Dict[int, List[float]] = {}
_RATE_LOCK = threading.Lock()


def verificar_limite_chat(chat_id: int, ahora: Optional[float] = None) -> Tuple[bool, int]:
    """Permite máximo 5 consultas por minuto por chat_id; devuelve (permitido, espera_seg)."""
    ts = time.monotonic() if ahora is None else ahora
    with _RATE_LOCK:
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


def descargar_adjunto_valido(msg: Dict[str, Any], token: str = "") -> Tuple[Optional[bytes], Optional[str], str, Optional[str]]:
    """
    Valida y descarga foto o PDF (<= 10 MB).
    Devuelve: (bytes, mime, nombre, motivo_rechazo).
    """
    tok = (token or TELEGRAM_TOKEN).strip()
    file_id = None
    mime_type = None
    file_name = ""

    if msg.get("photo"):
        foto = msg["photo"][-1]
        if foto.get("file_size", 0) > MAX_FILE_BYTES:
            return None, None, "", "La foto supera el límite de 10 MB."
        file_id = foto["file_id"]
        mime_type = "image/jpeg"
        file_name = "foto_obra.jpg"
    elif msg.get("document"):
        doc = msg["document"]
        mime = (doc.get("mime_type") or "").lower()
        size = int(doc.get("file_size", 0) or 0)
        file_name = doc.get("file_name", "adjunto_obra")
        if mime not in ALLOWED_MIME_TYPES:
            return None, None, file_name, "Formato no soportado (use PDF, JPG, PNG o WEBP)."
        if size > MAX_FILE_BYTES:
            return None, None, file_name, "El archivo supera el límite de 10 MB."
        file_id = doc["file_id"]
        mime_type = mime
    else:
        return None, None, "", None

    info = telegram_api("getFile", {"file_id": file_id}, token=tok)
    file_path = info.get("result", {}).get("file_path")
    if not file_path:
        return None, None, file_name, "No se pudo obtener el archivo desde Telegram."

    with urllib.request.urlopen(f"{_file_base_url(tok)}/{file_path}", timeout=25) as resp:
        return resp.read(), mime_type, file_name, None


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
            "DETENIDO POR 1.A BARRERA DE SEGURIDAD (OWASP LLM01)\n"
            f"Se detecto un patron sospechoso ({patron}).\n"
            "El mensaje no se envio a la IA. Requiere revision directa del ingeniero."
        )

    redacciones = rep_seg.get("total_redacciones", 0)
    num_rag = len(resultado.get("rag_fragments", []))
    resumen = resultado.get("resumen_operativo", "").strip()
    items = resultado.get("items", [])
    es_fallback = bool(resultado.get("es_fallback"))
    model_used = resultado.get("model_used", "desconocido")
    usage = resultado.get("usage_info")

    lineas = ["APOYO TECNICO DE CAMPO — ObraLab Guard"]
    if es_fallback:
        lineas.append("AVISO - MODO RESPALDO: resultados de ejemplo, NO extraidos de tu texto con IA en vivo.")
    else:
        meta_txt = f"Procesado en vivo con {model_used}."
        if usage:
            meta_txt += f" Tokens medidos: {usage['prompt_tokens']} in / {usage['output_tokens']} out (estimacion de referencia)."
        lineas.append(meta_txt)

    lineas.append(f"DLP en texto: {redacciones} dato(s) ocultado(s) antes de consultar la IA (adjuntos no se redactan).")
    lineas.append(f"Resumenes normativos oficiales consultados (solo lectura): {num_rag}.")

    if resumen:
        lineas.append(f"\nResumen:\n{resumen}")

    if items:
        lineas.append(f"\nRestricciones propuestas ({len(items)}) — validar fechas y categorias antes de calcular:")
        for idx, raw_item in enumerate(items[:5], 1):
            it = item_a_dict(raw_item)
            actividad = it.get("actividad") or it.get("descripcion") or "Hallazgo detectado"
            categoria = it.get("categoria", "GENERAL")
            norma = it.get("norma_id") or it.get("norma_fuente") or ""
            seccion = it.get("norma_seccion") or ""
            accion = it.get("borrador_accion") or ""

            bloque = f"\n{idx}. {actividad} [{categoria}]"
            if norma:
                bloque += f"\n   Norma de referencia (verificar enlace): {norma}" + (f" ({seccion})" if seccion else "")
            if accion:
                bloque += f"\n   Borrador sugerido (requiere validacion humana): {accion}"
            lineas.append(bloque)

    lineas.append("\nHuman-in-the-Loop: apoyo tecnico; el ingeniero revisa, corrige y decide.")
    return "\n".join(lineas)


def enviar_seguro(chat_id: int, texto: str, token: str = "") -> None:
    tok = (token or TELEGRAM_TOKEN).strip()
    res = dispatch_telegram_alert(str(chat_id), texto, tok)
    if not res.get("delivered"):
        print(f"Aviso de envio (chat {chat_id}): {res.get('message')}")


def procesar_mensaje_msg(msg: Dict[str, Any], token: str, gemini_key: str) -> None:
    chat_id = msg["chat"]["id"]
    try:
        texto = (msg.get("text") or msg.get("caption") or "").strip()
        tiene_media_campo = bool(msg.get("photo") or msg.get("document"))

        if texto.startswith("/start"):
            enviar_seguro(
                chat_id,
                "Hola. Soy el canal movil complementario de ObraLab Guard.\n"
                "Envia un reporte de obra, una foto de prueba o un PDF tecnico (<= 10 MB).\n"
                "Nota: el DLP redacta solo texto; las fotos y PDFs no se redactan (usa solo datos sinteticos).\n"
                f"Limite: {MAX_CONSULTAS_POR_MINUTO} consultas por minuto por chat.",
                token=token,
            )
            return

        file_bytes, file_mime, file_name, motivo_rechazo = (None, None, "", None)
        if tiene_media_campo:
            file_bytes, file_mime, file_name, motivo_rechazo = descargar_adjunto_valido(msg, token=token)

        # Si no hay texto válido ni adjunto válido, no llamamos a Gemini
        if not texto and not file_bytes:
            if motivo_rechazo:
                enviar_seguro(chat_id, f"Adjunto no procesado: {motivo_rechazo}", token=token)
            return

        permitido, espera_seg = verificar_limite_chat(chat_id)
        if not permitido:
            enviar_seguro(
                chat_id,
                f"Limite alcanzado ({MAX_CONSULTAS_POR_MINUTO} consultas/min por chat). Intenta en {espera_seg}s.",
                token=token,
            )
            return

        enviar_seguro(chat_id, "Procesando con DLP en texto y resumenes normativos...", token=token)

        if not texto and file_bytes:
            texto = "Analiza esta evidencia tecnica de obra adjunta y reporta hallazgos o posibles incumplimientos."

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
    except Exception as exc:
        print(f"Error en hilo (chat {chat_id}): {exc}")
        try:
            enviar_seguro(
                chat_id,
                "Error temporal al procesar tu mensaje. Intenta nuevamente en unos segundos.",
                token=token,
            )
        except Exception:
            pass


def iniciar_bot() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not token:
        print("ERROR: Define TELEGRAM_BOT_TOKEN antes de iniciar el bot.")
        sys.exit(1)

    telegram_api("deleteWebhook", {"drop_pending_updates": "true"}, token=token)
    print(
        f"Bot activo (@ObraLab_bot) en hilos + rate-limit ({MAX_CONSULTAS_POR_MINUTO}/min por chat). Ctrl+C para detener."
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

                hilo = threading.Thread(
                    target=procesar_mensaje_msg,
                    args=(msg, token, gemini_key),
                    daemon=True,
                )
                hilo.start()

        except KeyboardInterrupt:
            print("\nBot detenido.")
            break
        except Exception as exc:
            print("Error temporal (reintentando en 3s):", exc)
            time.sleep(3)


if __name__ == "__main__":
    iniciar_bot()