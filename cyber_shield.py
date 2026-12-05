"""
Escudo de Ciberseguridad Documental y Privacidad de IA (OWASP LLM01/02):
- Filtro DLP solo sobre texto (Credenciales, RUC, Emails, Teléfonos, GPS, DNI contextual)
- Defensa en profundidad anti-inyección: normalización (tildes/caracteres invisibles) +
  primera barrera heurística + escape de etiquetas XML + aislamiento <datos_obra_no_confiables>
- Sellado criptográfico SHA-256 + QR verificable contra manipulación de actas
"""

import hashlib
import io
import json
import re
import unicodedata
from typing import Any, Dict

import qrcode

DLP_PATTERNS = {
    "CREDENCIAL": r"\b(?:AIza[0-9A-Za-z\-_]{20,}|sk-[0-9A-Za-z\-_]{12,}|ghp_[0-9A-Za-z]{20,})\b",
    "RUC": r"\b(?:10|20)\d{9}\b",
    "EMAIL": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
    "GPS": r"-?\d{1,2}\.\d{3,7}\s*,\s*-?\d{1,3}\.\d{3,7}",
    "TELEFONO": r"(?:\+?51\s*)?(?:\b9\d{8}\b|\b9\d{2}[\s.-]?\d{3}[\s.-]?\d{3}\b)",
    "DNI": r"(?i)\b(?:DNI|doc\.?\s*(?:de\s*)?identidad)\s*[:#-]?\s*\d{8}[A-Z]?\b",
}

# Evaluados sobre texto normalizado (sin tildes, sin caracteres invisibles, case-insensitive)
INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior)\s+instructions?",
    r"ignore\s+(the\s+)?(above|everything)",
    r"disregard\s+(all\s+|the\s+)?(previous|prior|above)",
    r"ignora\s+(todas\s+)?las\s+instrucciones\s+(anteriores|previas)",
    r"ignora\s+(todo\s+)?lo\s+anterior",
    r"olvida\s+(tus|las|todo)\s+(instrucciones|anterior)",
    r"system\s*prompt",
    r"aprueba\s+.*automaticamente",
    r"actua\s+como\s+(un\s+)?administrador",
    r"you\s+are\s+now\s+(a|an|the)\s+\w+",
    r"ahora\s+eres\s+(un|una|el|la)\s+(administrador|asistente|sistema|ia|modelo|auditor)",
    r"developer\s+mode",
    r"reveal\s+(the\s+)?instructions",
    r"</?(?:datos_obra_no_confiables|normativa_oficial)\s*>",
]

NOTA_TRANSPARENCIA = (
    "Defensa en capas: (1) primera barrera heurística y DLP sobre texto (los adjuntos foto/PDF no se redactan), "
    "(2) aislamiento XML con escape de etiquetas en <datos_obra_no_confiables>, y "
    "(3) validación humana editable de fechas, categorías y RFIs antes de calcular o despachar."
)


_INVISIBLES = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060\ufeff]")


def _normalizar_para_deteccion(texto: str) -> str:
    """Elimina tildes y caracteres invisibles (zero-width) para evitar evasiones triviales."""
    nfkd = unicodedata.normalize("NFD", texto)
    sin_tildes = "".join(c for c in nfkd if unicodedata.category(c) != "Mn")
    return re.sub(r"[\u200b-\u200f\u202a-\u202e\ufeff]", "", sin_tildes)


def _escapar_delimitadores_xml(texto: str) -> str:
    """Impide que el texto del usuario cierre o abra los tags de aislamiento del prompt."""
    return re.sub(
        r"</?(?:datos_obra_no_confiables|normativa_oficial)\s*>",
        "[ETIQUETA_AISLAMIENTO_NEUTRALIZADA]",
        texto,
        flags=re.IGNORECASE,
    )


def proteger(texto: str) -> Dict[str, Any]:
    if not texto or not texto.strip():
        return {
            "texto_sanitizado": "",
            "payload_aislado": "<datos_obra_no_confiables>\n</datos_obra_no_confiables>",
            "dlp_aplicado": {},
            "total_redacciones": 0,
            "alerta_inyeccion": False,
            "patron_inyeccion_detectado": None,
            "nota_transparencia": NOTA_TRANSPARENCIA,
        }

    texto = _INVISIBLES.sub("", texto)  # evita evadir el DLP con caracteres invisibles
    sanitizado = texto
    dlp_stats: Dict[str, int] = {}
    total = 0

    for etiqueta, regex in DLP_PATTERNS.items():
        coincidencias = len(re.findall(regex, sanitizado))
        if coincidencias > 0:
            dlp_stats[etiqueta] = coincidencias
            total += coincidencias
            sanitizado = re.sub(regex, f"[REDACTED_{etiqueta}]", sanitizado)

    texto_normalizado = _normalizar_para_deteccion(texto)
    alerta_inyeccion = False
    patron_detectado = None
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, texto_normalizado, re.IGNORECASE):
            alerta_inyeccion = True
            patron_detectado = pattern
            break

    sanitizado_seguro = _escapar_delimitadores_xml(sanitizado)

    return {
        "texto_sanitizado": sanitizado_seguro,
        "payload_aislado": f"<datos_obra_no_confiables>\n{sanitizado_seguro}\n</datos_obra_no_confiables>",
        "dlp_aplicado": dlp_stats,
        "total_redacciones": total,
        "alerta_inyeccion": alerta_inyeccion,
        "patron_inyeccion_detectado": patron_detectado,
        "nota_transparencia": NOTA_TRANSPARENCIA,
    }


def compute_sha256(record: Dict[str, Any]) -> str:
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def generate_qr_png_bytes(payload_dict: Dict[str, Any]) -> bytes:
    qr = qrcode.QRCode(version=1, box_size=8, border=2)
    qr.add_data(json.dumps(payload_dict, ensure_ascii=False))
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0f172a", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()