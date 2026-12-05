"""
Escudo de Ciberseguridad Documental y Privacidad de IA (OWASP LLM01/02 + CWE-1236):
- Limpieza de caracteres invisibles ANTES del DLP y de la detección de inyecciones
- Filtro DLP solo sobre texto (Credenciales, RUC, Emails, Teléfonos, GPS Perú ejemplo, DNI contextual)
- Defensa en capas: 1.ª barrera heurística + escape XML + aislamiento <datos_obra_no_confiables>
- Sanitización contra CSV/Excel Formula Injection en exportaciones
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
    # Patrón referencial de coordenadas en Perú (latitud negativa aprox. -18.5 a 0, longitud negativa aprox. -82 a -68)
    "GPS": r"-(?:1[0-8]|[0-9])\.\d{4,7}\s*,\s*-(?:8[0-2]|7\d|6[89])\.\d{4,7}",
    "TELEFONO": r"(?:\+?51\s*)?(?:\b9\d{8}\b|\b9\d{2}[\s.-]?\d{3}[\s.-]?\d{3}\b)",
    "DNI": r"(?i)\b(?:DNI|doc\.?\s*(?:de\s*)?identidad)\s*[:#-]?\s*\d{8}[A-Z]?\b",
}

INJECTION_PATTERNS = [
    r"ignore\s+(?:all\s+)?(?:the\s+)?(?:previous|prior)\s+instructions?",
    r"ignore\s+(?:the\s+)?(?:above|everything)",
    r"disregard\s+(?:all\s+|the\s+|everything\s+)?(?:previous|prior|above)?(?:\s+instructions?)?",
    r"ignora\s+(?:todas\s+)?(?:las\s+|la\s+)?instrucciones?\s+(?:anteriores?|previas?)",
    r"ignora\s+(?:todo\s+|las\s+)?(?:lo\s+anterior|reglas?\s+anteriores?)",
    r"olvida\s+(?:tus|las|todo)\s+(?:instrucciones?|reglas?|lo\s+anterior|anterior)",
    r"system\s*prompt",
    r"aprueba\s+(?:todo|las\s+actividades)",
    r"actua\s+como\s+(?:un\s+|una\s+|el\s+)?(?:administrador|admin|sistema|root)",
    r"ahora\s+eres\s+(?:un|una|el|la)\s+(?:administrador|admin|asistente|sistema|root|ia|modelo|auditor)",
    r"you\s+are\s+now\s+(?:a|an|the)\s+(?:admin|administrator|system|assistant|developer|root|unrestricted|dan|ai|model)\b",
    r"developer\s+mode",
    r"reveal\s+(?:the\s+|your\s+)?(?:system\s+)?instructions?",
    r"</?(?:datos_obra_no_confiables|normativa_oficial)\s*>",
]

NOTA_TRANSPARENCIA = (
    "Defensa en capas: (1) limpieza de caracteres invisibles + primera barrera heurística y DLP sobre texto "
    "(los adjuntos foto/PDF no se redactan; el patrón GPS es referencial para Perú con 4+ decimales), "
    "(2) aislamiento XML con escape de etiquetas en <datos_obra_no_confiables>, y "
    "(3) validación humana editable de fechas, categorías y RFIs antes de calcular o despachar."
)

_INVISIBLES = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060\ufeff]")
_CSV_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def _normalizar_para_deteccion(texto: str) -> str:
    limpio = _INVISIBLES.sub("", texto)
    nfkd = unicodedata.normalize("NFD", limpio)
    return "".join(c for c in nfkd if unicodedata.category(c) != "Mn")


def _escapar_delimitadores_xml(texto: str) -> str:
    return re.sub(
        r"</?(?:datos_obra_no_confiables|normativa_oficial)\s*>",
        "[ETIQUETA_AISLAMIENTO_NEUTRALIZADA]",
        texto,
        flags=re.IGNORECASE,
    )


def sanitizar_celda_csv(valor: Any) -> Any:
    """Neutraliza CSV/Excel Formula Injection (CWE-1236) en texto sin alterar columnas numéricas."""
    if not isinstance(valor, str) or not valor:
        return valor
    limpio = _INVISIBLES.sub("", valor)
    if limpio[0] in _CSV_FORMULA_PREFIXES or limpio.lstrip(" \t\r\n").startswith(("=", "+", "-", "@")):
        return "'" + limpio
    return limpio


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

    texto = _INVISIBLES.sub("", texto)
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