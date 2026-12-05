# ObraLab Guard — Centro de Decisiones de Obra con IA Verificable

> **ConstruThon 2026 (AECODE)**  
> **Eje Temático elegido:** **Eje 5 — Uso excesivo de la IA (*"Usar la IA sin perder el criterio profesional"*)**  
> **App en vivo:** `[PEGA_AQUI_TU_URL_STREAMLIT]` · **Canal de campo móvil:** `@ObraLab_bot` (Telegram)

---

## 1. Problema
En la gestión semanal de obras de edificación en Perú (Lookahead / sesiones ICE), los **residentes e ingenieros de producción** reciben reportes críticos dispersos por WhatsApp, correos, fotos y PDFs de laboratorio. Cuando recurren a chats de IA genéricos sin control para ahorrar tiempo, enfrentan tres riesgos graves:
1. **Fuga de información sensible** (DNI, RUC, teléfonos, correos, GPS y credenciales) hacia modelos externos.
2. **Alucinaciones en plazos, costos y normativa**, o respuestas manipulables por texto no confiable (*Prompt Injection*).
3. **Falta de trazabilidad profesional**, derivando en restricciones no liberadas a tiempo, caídas de **PPC** y paralizaciones de cuadrilla con sobrecostos desde **S/ 2,400 por día** por frente detenido.

## 2. Solución
**ObraLab Guard** separa estrictamente lo que hace la IA de lo que decide la ingeniería mediante una **arquitectura híbrida verificable**:
- **Escudo preventivo (DLP + OWASP LLM01):** redacta PII/secretos y bloquea intentos de *Prompt Injection* antes de invocar al modelo, aislando `<normativa_oficial>` de `<datos_obra_no_confiables>`.
- **RAG Normativo en modo solo lectura:** fuerza citas verificables exclusivamente contra 16 fragmentos curados de normativa pública peruana y estándares abiertos (RNE GE.030, E.060, G.050; Manual MTC; Plan BIM Perú MEF; ENIA 2026–2030; Ley N.° 29733; OWASP LLM).
- **Motor determinista (0 % IA en números):** todas las holguras (`Días restantes − Lead Time`), fechas límite, PPC proyectado y exposición económica en Soles (`S/`) se calculan en Python puro y auditable.
- **Human-in-the-Loop + Integridad SHA-256/QR:** el ingeniero edita y aprueba cada RFI antes de despachar alertas por Telegram/WhatsApp o sellar el acta con huella criptográfica verificable.

## 3. Producto
- **Plataforma Web (`app.py` en Streamlit Cloud):** centro operativo en vivo con 3 escenarios sintéticos listos para probar, ajuste interactivo de Lead Times y costo diario, matriz priorizada, verificador de alteración SHA-256 + QR y visor auditable de la base RAG.
- **Bot de Campo (`bot_telegram.py` / `@ObraLab_bot`):** canal móvil sin fricción ni instalación adicional donde el residente envía texto, fotos o PDFs desde obra y recibe el análisis sanitizado por DLP con citas normativas.

---

## 4. Métricas de Valor (3 Niveles)
| Nivel | Indicador | Resultado medible en el producto |
| :--- | :--- | :--- |
| **Nivel 1 · Efecto Directo** | Tiempo de estructuración, privacidad y precisión matemática | De ~45 min manuales a **< 30 s**, con **0 fugas de PII/secretos** y **0 % alucinación en S/ y holguras**. |
| **Nivel 2 · Impacto en Proceso** | Ciclo de detección y emisión de RFIs con sustento normativo | Emisión el mismo día antes de la sesión ICE con citas RNE/MTC/MEF y trazabilidad criptográfica SHA-256. |
| **Nivel 3 · Impacto en Negocio** | Defensa de plazo (PPC) y sobrecostos evitados | Protege entre **S/ 9,600 y S/ 24,000+ semanales** en frentes críticos detenidos (base S/ 2,400/día). |

---

## 5. Transparencia de IA: Dónde se usa IA y dónde NO
| Capa del sistema | ¿Usa IA? | Tecnología / Módulo | Cómo lo verifica el ingeniero |
| :--- | :--- | :--- | :--- |
| Escudo DLP y bloqueo Prompt Injection | **No** | Expresiones regulares deterministas (`cyber_shield.py`) | Visor XML `<datos_obra_no_confiables>` en tiempo real. |
| Recuperación normativa RAG | **No** | Motor léxico en modo solo lectura (`rag_engine.py` + `base_normativa.json`) | Enlace directo al documento oficial de MVCS/MTC/MEF/PCM/OWASP. |
| Extracción multimodal y borrador RFI | **Sí** | Google Gemini (`gemini-4-hydrogen`, rotación automática a `gemini-3.1-flash-lite`) con esquema Pydantic (`ai_auditor.py`) | Cada restricción exige cita `norma_id` y pasa a revisión humana editable. |
| Cálculo de holguras, PPC y riesgo (`S/`) | **No** | Motor determinista Python (`ice_engine.py`) | Fórmula explícita visible en cada tarjeta y KPI. |
| Integridad de actas | **No** | Hash SHA-256 canónico + QR (`cyber_shield.py`) | Simulador interactivo de alteración en la pestaña 2. |

---

## 6. Alcance Real: Qué hace y qué NO hace (Viabilidad de Piloto)
- **Qué SÍ hace:** ordena comunicaciones caóticas de obra en restricciones Lookahead priorizadas, cuantifica exposición económica en Soles, sugiere borradores de RFI citando normativa pública y verifica integridad documental.
- **Qué NO hace:** no reemplaza el criterio ni la firma del Ingeniero Residente/Calculista/Supervisor, no ejecuta aprobaciones autónomas, no reemplaza ensayos de laboratorio ni incluye copias de normas comerciales de pago (NTP/ASTM/ISO 19650).
- **Viabilidad y costos de piloto:** arquitectura ligera (6 dependencias open-source en Python, sin bases vectoriales costosas). Un piloto real en una obra mediana cuesta centavos diarios en tokens de Gemini API y funciona desde el navegador o Telegram sin cambiar la rutina del residente.

---

## 7. Cómo probarlo en 1 minuto
1. Abre la URL en vivo de Streamlit Cloud y baja al **Centro de Decisiones**.
2. Selecciona **01. Obra Edificación (WhatsApp)** o **02. Vaciado + Lluvia y Calidad** y pulsa **Analizar y priorizar con IA + RAG**. Mueve el deslizador de *Costo diario* en la barra lateral para ver el recálculo determinista inmediato.
3. Selecciona **03. Prueba Ataque Prompt Injection** y pulsa **Analizar y priorizar con IA + RAG** para comprobar el bloqueo preventivo **OWASP LLM01**.
4. Vuelve al escenario 01, edita un RFI, pulsa **Sellar Acta SHA-256 + QR** y altera el PPC en la pestaña **2. Escudo Ciber y QR** para ver la alerta de manipulación.

---

## 8. Juego Limpio, Datos y Cumplimiento Legal
- **Datos 100 % sintéticos:** todos los escenarios, RUC, DNI, correos y reportes son ficticios para validación algorítmica. Cero expedientes reales y cero secretos en el repositorio.
- **Fuentes públicas oficiales permitidas:**
  - MVCS — RNE Normas GE.030, E.060 y G.050
  - MTC — Manual de Carreteras: Ensayo de Materiales (R.D. N.° 18-2016-MTC/14)
  - MEF — Guía Nacional BIM (Plan BIM Perú)
  - PCM / ANPD — ENIA 2026–2030 y Ley N.° 29733 (D.S. N.° 016-2024-JUS)
  - OWASP Foundation — Top 10 for LLM & GenAI Applications
- **Componentes de terceros declarados:** `streamlit`, `google-genai`, `pydantic`, `pandas`, `qrcode`, `pillow` (ver `requirements.txt`).

## Despliegue local y en Streamlit Cloud
```bash
pip install -r requirements.txt
streamlit run app.py