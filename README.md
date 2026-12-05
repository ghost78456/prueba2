# ObraLab Guard

## 1. Eje 5
Eje 5 — Uso excesivo de la IA (*"Usar la IA sin perder el criterio profesional"*): flujo con herramientas y compuerta humana para control de restricciones de obra.

## 2. Problema, Solución y Producto
- **Problema:** los reportes de campo llegan dispersos (WhatsApp, correos, fotos, PDFs); si se pegan sin control en chats de IA genéricos, se exponen datos sensibles en texto, se pueden arrastrar errores de fecha/categoría o intentos de manipulación y se pierde trazabilidad de decisiones.
- **Solución:** flujo con herramientas y compuerta humana (`DLP en texto` → `RAG solo lectura` → `extracción IA` → `edición humana` → `cálculo determinista en Python` → `exportación/despacho/sello SHA-256`). El cálculo no lo hace la IA.
- **Producto:** app web en Streamlit Cloud (`Vista Simple` y `Vista Auditoría Técnica`) con exportación Excel (`.csv`) segura, descarga de acta sellada `.json`, verificador JSON + hash SHA-256 + QR, y canal complementario `@ObraLab_bot` en Telegram (en hilos, con validación de adjuntos y límite de 5 consultas/min por chat).

## 3. Cómo probarlo en 1 minuto
- **App web:** `https://prueba2git-dem5gsbpohpuufw76tsxum.streamlit.app/`
- **Pasos:** (1) elige Escenario 01, 02 o certificado a 1 clic y pulsa *Analizar y priorizar con IA + RAG*; (2) edita una fecha o categoría en la tabla y observa el recálculo determinista; (3) prueba Escenario 03 (1.ª barrera OWASP LLM01) o sella el acta con *SHA-256 + QR*, descarga `Acta_sellada.json` y verifica su integridad en la pestaña 2.
- **Bot de campo:** `@ObraLab_bot` en Telegram (canal complementario; envía texto o documentos sintéticos).

## 4. Dónde se usa IA y dónde no
- **Por qué IA aquí y no reglas:** la entrada no estructurada (texto libre de obra, fotos o PDFs) requiere interpretación multimodal y estructuración; el filtro DLP en texto, la 1.ª barrera heurística, el cálculo de holguras/alertas/exposición y el sello SHA-256 son deterministas en Python.
- **Dónde se usa IA:** extracción estructurada de restricciones propuestas y borradores de RFI (con respaldo de resúmenes RAG en modo solo lectura).
- **Dónde NO se usa IA:** DLP en texto, 1.ª barrera anti-inyección, cálculo determinista en Python (el cálculo no lo hace la IA), exportación CSV/JSON y hash SHA-256.

## 5. Qué hace y qué NO hace
- **Qué hace:** oculta datos sensibles en texto (DNI contextual, RUC, emails, teléfonos, GPS Perú ejemplo, credenciales), aísla el contexto en XML, permite editar fechas/categorías/RFIs antes de calcular, exporta Excel (`.csv`) protegido contra CSV Formula Injection y permite verificar integridad con SHA-256 + QR.
- **Qué NO hace:** el DLP redacta solo texto (fotos y PDFs se envían sin redacción; usar solo documentos sintéticos); la barrera heurística no es infalible; no reemplaza el criterio ni la firma del ingeniero; SHA-256 prueba integridad, no autoría ni firma legal; no incluye normas comerciales de pago (NTP/ASTM/ISO 19650).

## 6. Viabilidad, costos y piloto
- **Costo de referencia:** ~US$ 0.004 por análisis típico (estimación; no incluye tokens de razonamiento; tokens reales mostrados vía `usage_metadata`).
- **Supuestos editables:** costo diario por frente parado (supuesto inicial `S/ 2,400/día`; Escenario 01 muestra el resultado del cálculo bajo los parámetros configurados, no una referencia externa) y regla de alertas `0 ≤ holgura ≤ 3` con `max(0, 2 - holgura) * 0.5`.
- **Piloto (2 semanas en 1 obra):** Semana 1 de línea base (tiempos manuales y proxy de PPC real) frente a Semana 2 con la app y `@ObraLab_bot` para validar tiempos y sobrecostos reales.

## 7. Componentes previos vs. hoy
- **Previos (base de práctica):** estructura inicial de `ICE-Pilot` / repositorio previo (patrones base de DLP, cálculo inicial de holguras, estructura RAG y conexión básica de Telegram), más librerías abiertas (`streamlit`, `google-genai`, `pydantic`, `pandas`, `qrcode`, `pillow`). Commit inicial en este repositorio: `[HASH_BASE_PREVIA]`.
- **Trabajado el sábado 5 de diciembre de 2026:** alineación al Eje 5, `Vista Simple` / `Vista Auditoría Técnica`, edición humana previa al cálculo, rotación por códigos de error (`\b429\b`, `\b503\b`, etc.), tope por sesión (6 análisis), bot en hilos con rate-limit (5/min) y manejo de errores por hilo, exportación Excel segura, acta `.json` + verificador JSON/hash con `fuente_datos` y `modelo`, y pruebas unitarias en `tests/`.

## 8. Datos sintéticos y fuentes públicas
- Todos los reportes, certificados y datos de prueba son **100 % sintéticos** (sin secretos en el repo).
- La base RAG contiene **resúmenes curados de fuentes públicas oficiales** (verificar el texto íntegro en cada enlace oficial): MVCS (RNE GE.030, E.060, G.050), MTC, MEF, PCM/ANPD y OWASP.

## 9. Ejecución local y tests
```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
streamlit run app.py