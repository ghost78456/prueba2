# ObraLab Guard

> **Reto:** Eje 5 — Uso excesivo de la IA (*"Usar la IA sin perder el criterio profesional"*).  
> **Entrega escrita oficial:** Problema, cómo probarla, uso de IA, viabilidad, privacidad (solo datos sintéticos y públicos; cero secretos en el repositorio) e historial de desarrollo.

---

## 1. Problema, Solución y Producto
- **Problema:** En obra, los reportes diarios (WhatsApp, correos, actas, fotos y PDFs de calidad) llegan dispersos y sin estructura. Si se pegan directamente en chats de IA genéricos, se exponen datos sensibles en texto, se pueden aceptar sin revisión fechas o categorías erróneas (o instrucciones maliciosas ocultas en el texto) y se pierde trazabilidad de quién aprobó cada acción.
- **Solución:** Flujo controlado con herramientas y compuerta humana obligatoria:
  `DLP en texto` → `RAG solo lectura` → `Extracción IA` → `Edición humana (fechas y categorías)` → `Cálculo determinista en Python` → `Exportación / Despacho / Sello SHA-256`.  
  **El cálculo no lo hace la IA:** todas las holguras, alertas, proxy de PPC y exposición económica se calculan de forma determinista en Python sobre entradas revisadas por el ingeniero.
- **Producto:**
  - **Aplicación web principal (Streamlit Cloud):** `Vista Simple (Residente / Usuario común)` y `Vista Auditoría Técnica (Jurado / TI)`, con exportación Excel (`.csv`) protegida contra CSV/Excel Formula Injection, descarga de acta sellada (`.json`) y verificador de integridad JSON + SHA-256 + QR.
  - **Canal móvil complementario (`@ObraLab_bot` en Telegram):** procesamiento en hilos con validación de adjuntos (`<= 10 MB`, PDF/JPG/PNG/WEBP) y límite de 5 consultas/min por chat.

---

## 2. Cómo probarlo en 1 minuto
- **Aplicación web en vivo:** https://prueba2git-dem5gsbpohpuufw76tsxum.streamlit.app/
- **Repositorio oficial del equipo:** https://github.com/ghost78456/ct-111-chicas-fieles-serias-y-enfocadas
- **Pasos rápidos de validación:**
  1. **Extracción + Revisión humana + Cálculo determinista:** elige **Escenario 01**, **Escenario 02** o **Cargar certificado sintético (1 clic)** y pulsa **`Analizar y priorizar con IA + RAG`**. Luego edita una fecha o categoría en la tabla del *Paso 1* y observa cómo Python recalcula instantáneamente las holguras, el *Plan liberable proyectado (proxy de PPC)* y la exposición estimada.
  2. **Seguridad OWASP LLM01 (Prompt Injection):** selecciona **Escenario 03 (Prueba Ataque Prompt Injection)** y pulsa **`Analizar y priorizar con IA + RAG`** para comprobar que la 1.ª barrera heurística detiene la consulta antes de enviar el texto al modelo.
  3. **Integridad criptográfica (SHA-256 + QR):** aprueba acciones en el *Paso 2*, pulsa **`Sellar SHA-256 + QR`**, ve a la pestaña **`2. Escudo Ciber y QR`**, descarga `Acta_sellada.json` y comprueba su verificación íntegra (y cómo cambia el hash si alteras cualquier dato).
- **Canal móvil complementario:** `@ObraLab_bot` en Telegram (admite texto o documentos/fotos sintéticas de prueba; el DLP redacta solo texto).

---

## 3. Uso de IA (Dónde se usa, dónde NO se usa y límites)
- **Por qué IA aquí y no solo reglas:** la entrada de campo es **no estructurada** (mensajes informales de WhatsApp, notas, fotos de ensayos o PDFs técnicos) y requiere comprensión multimodal para extraer restricciones y borradores de RFI. En cambio, la protección de texto, el cálculo numérico y la verificación de integridad deben ser deterministas.
- **Dónde SÍ se usa IA:**
  - Extracción estructurada (`Pydantic` JSON schema) de restricciones propuestas, responsables sugeridos y borradores de RFI desde texto sanitizado, imágenes o PDFs, citando resúmenes de normativa pública oficial provistos en `<normativa_oficial>`.
  - Rotación controlada entre modelos activos mediante clasificador de errores con límites de palabra (`\b429\b`, `\b503\b`, etc.) y tope de **6 análisis por sesión web** para proteger la cuota compartida.
- **Dónde NO se usa IA:**
  - **Filtro DLP en texto y 1.ª barrera anti-inyección (`cyber_shield.py`):** expresiones regulares y limpieza de caracteres invisibles deterministas.
  - **Motor de cálculo (`ice_engine.py`):** holguras (`días_restantes − lead_time`), regla de alertas (`0 ≤ holgura ≤ 3` con `max(0, 2 − holgura) × 0.5`), *Plan liberable proyectado (proxy de PPC)* y exposición económica calculados 100 % en Python.
  - **Sanitización CSV y sellado (`cyber_shield.py`):** neutralización contra CSV Formula Injection y hash `SHA-256` + código QR.
- **Qué NO hace (límites declarados):**
  - El filtro DLP redacta **únicamente texto** (las fotos y PDFs adjuntos no se redactan; usar solo documentos sintéticos).
  - La 1.ª barrera heurística anti-inyección no es infalible; se complementa con aislamiento XML (`<datos_obra_no_confiables>`) y revisión humana previa al cálculo.
  - No es un agente autónomo ni reemplaza la firma del ingeniero residente.
  - `SHA-256` prueba **integridad** (que el JSON no fue alterado respecto al acta emitida), no autoría ni firma digital legal.
  - No incluye normas comerciales de pago (NTP, ASTM o ISO 19650 completas).

---

## 4. Viabilidad, costos y plan de piloto
- **Costo operativo de referencia:** `~US$ 0.004` por análisis típico (estimación de referencia; no incluye tokens de razonamiento; la aplicación mide y muestra los tokens reales de cada llamada mediante `usage_metadata`).
- **Supuestos configurables en barra lateral:**
  - Costo diario por frente parado: supuesto editable (`S/ 2,400/día` por defecto; el resultado mostrado en Escenario 01 corresponde al cálculo bajo los parámetros configurados, no a una cifra externa de mercado).
  - Lead Times por especialidad y regla de alertas (`0 ≤ holgura ≤ 3 días`) editables según el proyecto.
- **Plan de piloto real (2 semanas en 1 obra):**
  - **Semana 1 (línea base):** medir con cronómetro el tiempo manual de consolidación de restricciones y registrar el plan liberable semanal real.
  - **Semana 2 (adopción asistida):** usar ObraLab Guard + `@ObraLab_bot` en las reuniones semanales de producción (ICE / Last Planner) para comparar tiempos reales, tasa de restricciones levantadas a tiempo y sobrecostos evitados.

---

## 5. Privacidad, datos sintéticos y seguridad de credenciales
- **Solo datos de prueba o públicos:** todos los reportes de WhatsApp, certificados de laboratorio, RUC, DNI, correos y teléfonos incluidos en los escenarios son **100 % sintéticos**.
- **Fuentes públicas oficiales (RAG en modo solo lectura):** los fragmentos normativos son resúmenes curados de documentos públicos oficiales con enlace verificable (MVCS — RNE GE.030, E.060, G.050; MTC; MEF; PCM/ANPD; OWASP LLM Top 10).
- **Cero claves ni contraseñas en el repositorio:** `.env` y `.streamlit/secrets.toml` están excluidos en `.gitignore`. Las credenciales (`GEMINI_API_KEY`, `TELEGRAM_BOT_TOKEN`) se inyectan únicamente en tiempo de ejecución vía variables de entorno o *Secrets* de Streamlit Cloud.

---

## 6. Componentes previos vs. trabajo realizado hoy
- **Base previa de práctica:** estructura inicial de prototipo previo (`ICE-Pilot` / `prueba2`: patrones base de DLP, cálculo inicial de holguras, estructura RAG y conexión básica de Telegram) y librerías abiertas (`streamlit`, `google-genai`, `pydantic`, `pandas`, `qrcode`, `pillow`).
- **Trabajo realizado el sábado 5 de diciembre de 2026 (ConstruThon — Eje 5):**
  - Reenfoque al **Eje 5** con compuerta humana editable previa al cálculo (`st.data_editor`), `Vista Simple` y `Vista Auditoría Técnica`.
  - Clasificador de errores con límites de palabra (`\b429\b`, `\b503\b`, etc.), modelo configurable (`GEMINI_MODEL`) y tope de 6 análisis por sesión web.
  - Canal complementario `@ObraLab_bot` en hilos (`threading.Thread`) con validación de adjuntos, manejo de errores por hilo y rate-limit de 5 consultas/min por chat.
  - Exportación Excel (`.csv`) con protección CWE-1236, descarga de `Acta_sellada.json` sincronizada con el hash emitido y verificador JSON + SHA-256 + QR con trazabilidad de `fuente_datos` (`EN_VIVO` / `RESPALDO`) y `modelo`.
  - Suite de 10 pruebas unitarias automatizadas en `tests/test_verificacion.py`.

---

## 7. Ejecución local y pruebas automatizadas
```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
streamlit run app.py