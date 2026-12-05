# ObraLab Guard — Centro de Decisiones de Obra con IA Verificable

> **ConstruThon 2026 (AECODE)**  
> **Eje Temático elegido:** **Eje 5 — Uso excesivo de la IA (*"Usar la IA sin perder el criterio profesional"*)**  
> **Enlace principal en línea (24/7 — Streamlit Cloud):** `https://prueba2git-dem5gsbpohpuufw76tsxum.streamlit.app/`  
> **Canal móvil complementario de campo:** `@ObraLab_bot` en Telegram (límite operativo: 5 consultas/min por chat)

---

## 1. Problema
En la gestión semanal de obras de edificación en Perú (Lookahead / sesiones ICE), los **residentes e ingenieros de producción** reciben reportes críticos dispersos por WhatsApp, correos, fotos y PDFs de laboratorio. Cuando pegan esos reportes en chats de IA genéricos sin control para ahorrar tiempo, enfrentan tres riesgos concretos:
1. **Fuga de datos sensibles** (DNI, RUC, teléfonos, correos, GPS y credenciales) hacia modelos externos.
2. **Errores silenciosos en fechas, categorías, plazos o normativa**, además de vulnerabilidad frente a *Prompt Injection* cuando se copian textos externos no confiables.
3. **Pérdida de trazabilidad profesional**, lo que impide auditar de dónde salió cada cálculo o verificar si un acta fue alterada después de emitida.

## 2. Solución
**ObraLab Guard** separa estrictamente la asistencia de IA del criterio del ingeniero y del cálculo matemático mediante defensa en capas:
- **Defensa en capas (DLP en texto + OWASP LLM01):** aplica redacción DLP sobre texto (DNI contextual, RUC, emails, teléfonos, GPS, credenciales), primera barrera heurística normalizada, escape de etiquetas XML y aislamiento en `<datos_obra_no_confiables>` separado de `<normativa_oficial>`.
- **RAG en modo solo lectura con resúmenes de fuentes oficiales:** consulta 16 resúmenes curados de normativa pública peruana y estándares abiertos con enlace directo al documento oficial para verificación humana.
- **Cálculo determinista sobre entradas revisables por el ingeniero:** la IA propone restricciones (fecha de inicio y categoría), el ingeniero **las revisa y corrige en una tabla editable antes del cálculo**, y Python calcula de forma determinista holguras (`Días hasta inicio − Lead Time`), fechas límite, PPC y exposición en Soles (`S/`).
- **Integridad criptográfica SHA-256 + QR:** tras la aprobación humana de RFIs, el acta se sella con SHA-256 + QR para detectar cualquier alteración posterior.

## 3. Producto
- **Aplicación Web Principal (Streamlit Cloud — 24/7):** incluye guía *Pruébalo en 30 segundos*, 3 escenarios sintéticos, botón de certificado multimodal sintético a 1 clic, tabla editable de fechas/categorías previa al cálculo, semáforo de estado de IA en vivo vs. alta demanda vs. modo respaldo, tokens medidos en vivo (`usage_metadata`) con costo estimado por tarifas de referencia, simulador de impacto por decisión humana y verificador SHA-256/QR.
- **Bot de Campo Complementario (`@ObraLab_bot`):** canal móvil en Telegram para enviar texto, fotos o PDFs sintéticos desde obra con sanitización DLP en texto, citas RAG y límite de **5 consultas/min por chat**.

---

## 4. Componentes previos vs. trabajado hoy (Declaración Art. 6.6 y Art. 13.1)
En estricto cumplimiento de las bases de ConstruThon 2026, declaramos de forma transparente qué existía previamente y qué se construyó o amplió hoy, **sábado 5 de diciembre de 2026** (respaldado en el historial de commits del repositorio):

- **Librerías abiertas de terceros (`requirements.txt`):** `streamlit`, `google-genai`, `pydantic`, `pandas`, `qrcode`, `pillow`.
- **Componentes propios previos reutilizados (base de práctica):**
  - Base técnica previa de práctica (`ICE-Pilot` / repositorio inicial `prueba2`): esquema base de redacción DLP (`cyber_shield.py`), cálculo base Lookahead (`ice_engine.py`), estructura inicial de `rag_engine.py`, `base_normativa.json`, `ai_auditor.py`, `app.py` y conectividad inicial con Telegram (`bot_telegram.py`).
- **Construido, corregido e integrado hoy (sábado 5 de diciembre de 2026):**
  - Alineación al **Eje 5 (Uso excesivo de la IA)** anunciado en la apertura, guía *Pruébalo en 30 segundos* y bloque de límites reales (*Qué SÍ hace / Qué NO hace*).
  - Paso obligatorio de **validación humana editable (fecha y categoría) antes del cálculo determinista** (`app.py`).
  - **Telemetría de ejecución y resiliencia (`ai_auditor.py`, `app.py`):** rotación automática ante errores `503`/`ServerError`/`429`/`404`, semáforo de estado IA en vivo / alta demanda / modo respaldo, paso a paso con `st.status` y lectura de `resp.usage_metadata`.
  - **Refuerzo de seguridad y privacidad (`cyber_shield.py`, `app.py`, `bot_telegram.py`):** normalización anti-evasión, escape de etiquetas XML, ampliación de patrones anti-inyección, límite real de 10 MB en adjuntos, aviso de DLP solo en texto y rate-limit de 5 consultas/min por chat en Telegram.
  - **Comparativa en vivo** *Chat IA Genérico vs. ObraLab Guard*, **simulador de impacto por decisión humana**, **certificado multimodal sintético a 1 clic**, **suite de 7 pruebas unitarias** (`tests/test_verificacion.py`) y ajustes finales de interfaz (`ui_theme.py`, `assets/styles.css`).

---

## 5. Supuestos configurables, métricas a validar en piloto y telemetría de API
| Nivel | Indicador | Estado / Naturaleza del dato |
| :--- | :--- | :--- |
| **Nivel 1 · Efecto Directo** | Tiempo de estructuración (meta `< 30 s` vs. `~45 min` manuales) y uso de API | Tiempo: **estimación a validar en piloto**. API: **tokens medidos en vivo (`usage_metadata`); costo estimado con tarifas de referencia** (aprox. US$ 0.10–0.30/1M entrada y US$ 0.40–2.50/1M salida). |
| **Nivel 2 · Proceso ICE** | Emisión de RFIs revisados con enlaces normativos oficiales y sello SHA-256 | **Funcional y verificable hoy** en el producto. |
| **Nivel 3 · Impacto Negocio** | Defensa de PPC y sobrecostos evitados (base configurable `S/ 2,400/día`, referencia `S/ 9,600–24,000/sem`) | **Supuesto configurable en la barra lateral** y **estimación a validar en piloto** según la estructura de costos de cada obra. |

---

## 6. Transparencia de IA: Dónde se usa IA y dónde NO
| Capa del sistema | ¿Usa IA? | Tecnología / Módulo | Cómo lo verifica y corrige el ingeniero |
| :--- | :--- | :--- | :--- |
| Escudo DLP (solo texto) y 1.ª barrera anti-inyección | **No** | Expresiones regulares + normalización + escape XML (`cyber_shield.py`) | Visor XML `<datos_obra_no_confiables>` en tiempo real. |
| Recuperación normativa RAG | **No** | Motor léxico en modo solo lectura (`rag_engine.py` + `base_normativa.json`) | Resúmenes de fuentes oficiales con enlace directo al documento original. |
| Extracción multimodal y borrador RFI | **Sí** | Google Gemini (`gemini-4-hydrogen` / rotación a `gemini-3.1-flash-lite` y `gemini-2.5-flash`) con esquema Pydantic (`ai_auditor.py`) | Tabla editable de fechas/categorías previa al cálculo + semáforo de estado IA y tokens medidos (`usage_metadata`). |
| Cálculo de holguras, PPC y riesgo (`S/`) | **No** | Motor determinista Python (`ice_engine.py`) | Fórmulas explícitas visibles en cada tarjeta y KPI. |
| Integridad de actas | **No** | Hash SHA-256 canónico + QR (`cyber_shield.py`) | Simulador interactivo de alteración en la pestaña 2. |

---

## 7. Alcance Real: Qué hace y qué NO hace
- **Qué SÍ hace:** sanitiza PII/secretos en texto, aplica primera barrera heurística + aislamiento XML (OWASP LLM01), extrae restricciones propuestas desde texto/fotos/PDFs sintéticos, permite corregir fechas y categorías antes del cálculo determinista, vincula resúmenes de fuentes oficiales verificables y sella actas con SHA-256 + QR.
- **Qué NO hace:**
  - **El escudo DLP redacta solo texto:** los adjuntos (foto/PDF) se envían sin redacción a Gemini; por eso en esta versión solo se prueban con documentos sintéticos.
  - **La barrera anti-inyección no bloquea el 100 % de ataques posibles:** funciona como primera capa heurística complementada por aislamiento XML y revisión humana obligatoria antes de calcular.
  - **No garantiza 0 % de error en la extracción de IA** ni sustituye el criterio/firma del ingeniero residente, calculista o supervisor, ni copia normas comerciales de pago (NTP/ASTM/ISO 19650).

---

## 8. Pruébalo en 1 minuto
1. Abre la URL principal en Streamlit Cloud (funciona en ventana de incógnito sin login).
2. Elige **01. Obra Edificación** o pulsa **Cargar certificado sintético (1 clic)** y haz clic en **Analizar y priorizar con IA + RAG**. Verifica el semáforo de estado (`🟢 IA EN VIVO` o `🟡 IA EN VIVO TRAS ALTA DEMANDA`) y los tokens medidos.
3. En **1.5 Validación Humana de Entradas**, cambia una **Fecha** o **Categoría** y confirma el recálculo inmediato de holguras, PPC y Soles.
4. Prueba **03. Prueba Ataque Prompt Injection** (1.ª barrera OWASP LLM01) y luego vuelve al 01 para presionar **Sellar Acta SHA-256 + QR** y simular manipulación en la pestaña 2.

---

## 9. Fuentes públicas oficiales (Resúmenes curados — verificar en el enlace)
Todos los textos de `base_normativa.json` son **resúmenes curados de fuentes públicas oficiales** (verificar el texto íntegro en cada enlace oficial) y todos los reportes/certificados de prueba son **100 % sintéticos**:
- MVCS — RNE Normas GE.030, E.060 y G.050
- MTC — Manual de Carreteras: Ensayo de Materiales (R.D. N.° 18-2016-MTC/14)
- MEF — Guía Nacional BIM (Plan BIM Perú)
- PCM / ANPD — ENIA 2026–2030 y Ley N.° 29733 (D.S. N.° 016-2024-JUS)
- OWASP Foundation — Top 10 for LLM & GenAI Applications

## Ejecución local y pruebas verificables
```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
streamlit run app.py