# ObraLab Guard — Centro de Decisiones de Obra con IA Verificable

> **ConstruThon 2026 (AECODE)**  
> **Eje Temático elegido:** **Eje 5 — Uso excesivo de la IA (*"Usar la IA sin perder el criterio profesional"*)**  
> **Enlace principal en línea (24/7 — Streamlit Cloud):** [https://prueba2git-dem5gsbpohpuufw76tsxum.streamlit.app/](https://prueba2git-dem5gsbpohpuufw76tsxum.streamlit.app/)  
> **Canal móvil complementario de campo:** `@ObraLab_bot` en Telegram (límite operativo: 5 consultas/min por chat)
>  
> **Viabilidad y plan de adopción:** ver sección 7.1

---

## 1. Problema
En la gestión semanal de obras de edificación en Perú (Lookahead / sesiones ICE), los **residentes e ingenieros de producción** reciben reportes críticos dispersos por WhatsApp, correos, fotos y PDFs de laboratorio. Cuando pegan esos reportes en chats de IA genéricos sin control para ahorrar tiempo, enfrentan tres riesgos concretos:
1. **Fuga de datos sensibles** (DNI, RUC, teléfonos, correos, GPS y credenciales) hacia modelos externos.
2. **Errores silenciosos en fechas, categorías, plazos o normativa**, además de vulnerabilidad frente a *Prompt Injection* cuando se copian textos externos no confiables.
3. **Pérdida de trazabilidad profesional**, lo que impide auditar de dónde salió cada cálculo o verificar si un acta fue alterada después de emitida.

## 2. Solución
**ObraLab Guard** separa estrictamente la asistencia de IA del criterio del ingeniero y del cálculo matemático mediante defensa en capas:
- **Defensa en capas (DLP en texto + OWASP LLM01 + CWE-1236):** limpia caracteres invisibles (*zero-width*) antes de redactar PII en texto (DNI contextual, RUC, emails, teléfonos, GPS, credenciales), aplica primera barrera heurística normalizada, escapa etiquetas XML, aísla en `<datos_obra_no_confiables>` separado de `<normativa_oficial>` y neutraliza **CSV Formula Injection** al exportar a Excel.
- **RAG en modo solo lectura con resúmenes de fuentes oficiales:** consulta 16 resúmenes curados de normativa pública peruana y estándares abiertos con enlace directo al documento oficial para verificación humana.
- **Cálculo determinista sobre entradas revisables por el ingeniero:** la IA propone restricciones (fecha de inicio y categoría), el ingeniero **las revisa y corrige en una tabla editable antes del cálculo**, y Python calcula de forma determinista holguras (`Días hasta inicio − Lead Time`), fechas límite, PPC y exposición en Soles (`S/`).
- **Acción operativa e integridad SHA-256 + QR:** tras aprobar RFIs, el ingeniero exporta la **Matriz Excel (`.csv`) segura**, despacha alertas por Telegram/WhatsApp y sella el acta con SHA-256 + QR.

## 3. Producto
- **Aplicación Web Principal (Streamlit Cloud — 24/7):**
  - **Vista Dual:** **Vista Simple** (lenguaje claro y sin tecnicismos para residentes y usuarios comunes en obra) y **Vista Auditoría Técnica** (para jurados y TI, con visor XML OWASP LLM01, tokens medidos y traza de modelos).
  - Incluye guía *Pruébalo en 30 segundos*, 3 escenarios sintéticos, botón de certificado multimodal sintético a 1 clic, tabla editable de fechas/categorías previa al cálculo, semáforo de estado IA (en vivo / alta demanda / respaldo), tokens medidos (`usage_metadata`) con costo estimado por tarifas de referencia, simulador de impacto por decisión humana, descarga **Matriz Excel (`.csv`) protegida contra CSV Formula Injection** y verificador SHA-256/QR.
- **Bot de Campo Complementario (`@ObraLab_bot`):** canal móvil en Telegram para enviar texto, fotos o PDFs sintéticos desde obra con sanitización DLP en texto, citas RAG y límite de **5 consultas/min por chat**.

---

## 4. Componentes previos vs. trabajado hoy (Declaración Art. 6.6 y Art. 13.1)
En estricto cumplimiento de las bases de ConstruThon 2026, declaramos de forma transparente qué existía previamente y qué se construyó, corrigió o amplió hoy, **sábado 5 de diciembre de 2026** (respaldado en el historial de commits del repositorio):

- **Librerías abiertas de terceros (`requirements.txt`):** `streamlit`, `google-genai`, `pydantic`, `pandas`, `qrcode`, `pillow`.
- **Componentes propios previos reutilizados (base de práctica):**
  - Base técnica previa de práctica (`ICE-Pilot` / repositorio inicial `prueba2`): esquema base de redacción DLP (`cyber_shield.py`), cálculo base Lookahead (`ice_engine.py`), estructura inicial de `rag_engine.py`, `base_normativa.json`, `ai_auditor.py`, `app.py` y conectividad inicial con Telegram (`bot_telegram.py`).
- **Construido, corregido e integrado hoy (sábado 5 de diciembre de 2026):**
  - Alineación al **Eje 5 (Uso excesivo de la IA)**, **Vista Simple / Vista Auditoría Técnica**, guía *Pruébalo en 30 segundos*, bloque de límites reales (*Qué SÍ hace / Qué NO hace*) y **Plan de Piloto Real (2 semanas)**.
  - Paso obligatorio de **validación humana editable (fecha y categoría) antes del cálculo determinista** y exportación **Matriz Excel (`.csv`) protegida contra CSV Formula Injection** (`app.py`, `cyber_shield.py`).
  - **Telemetría de ejecución y resiliencia (`ai_auditor.py`, `app.py`):** rotación automática ante `503`/`ServerError`/`429`/`404`, semáforo de estado IA en vivo / alta demanda / respaldo, paso a paso con `st.status` y lectura de `resp.usage_metadata`.
  - **Refuerzo de seguridad y privacidad (`cyber_shield.py`, `app.py`, `bot_telegram.py`, `base_normativa.json`):** limpieza de caracteres invisibles antes del DLP, corrección de falsos positivos, escape de etiquetas XML, protección **CSV Formula Injection (CWE-1236)**, límite real de 10 MB en adjuntos, aviso de DLP solo en texto y rate-limit de 5 consultas/min por chat en Telegram.
  - **Comparativa en vivo** *Chat IA Genérico vs. ObraLab Guard*, **simulador de impacto por decisión humana**, **certificado multimodal sintético a 1 clic**, **suite de 10 pruebas unitarias** (`tests/test_verificacion.py`) y ajustes finales de interfaz (`ui_theme.py`, `assets/styles.css`).

---

## 5. Supuestos configurables, métricas a validar en piloto y telemetría de API
| Nivel | Indicador | Estado / Naturaleza del dato |
| :--- | :--- | :--- |
| **Nivel 1 · Efecto Directo** | Tiempo de estructuración (meta `< 30 s` vs. `~45 min` manuales) y uso de API | Tiempo: **estimación a validar en piloto**. API: **tokens medidos en vivo (`usage_metadata`); costo estimado con tarifas de referencia** (aprox. US$ 0.10–0.30/1M entrada y US$ 0.40–2.50/1M salida). |
| **Nivel 2 · Proceso ICE** | Emisión de RFIs revisados + Matriz Excel (`.csv`) segura con enlaces oficiales y sello SHA-256 | **Funcional y verificable hoy** en el producto. |
| **Nivel 3 · Impacto Negocio** | Defensa de PPC y sobrecostos evitados (base configurable `S/ 2,400/día`, referencia `S/ 9,600–24,000/sem`) | **Supuesto configurable en la barra lateral** y **estimación a validar en piloto** según la estructura de costos de cada obra. |

**Plan de Piloto (2 semanas en 1 obra):**
- **Semana 1 (Línea base):** medir tiempo real de consolidación de reportes antes de la sesión ICE, restricciones detectadas tarde y PPC semanal real.
- **Semana 2 (Piloto asistido):** el residente envía reportes por `@ObraLab_bot` o en **Vista Simple**, oficina técnica valida fechas/categorías, exporta la **Matriz Excel (`.csv`) segura** y sella actas con SHA-256.

---

## 6. Transparencia de IA: Dónde se usa IA y dónde NO
| Capa del sistema | ¿Usa IA? | Tecnología / Módulo | Cómo lo verifica y corrige el ingeniero |
| :--- | :--- | :--- | :--- |
| Escudo DLP (solo texto), 1.ª barrera anti-inyección y protección CSV | **No** | Limpieza *zero-width* + regex + escape XML + sanitización CSV Formula Injection (`cyber_shield.py`) | Visor XML `<datos_obra_no_confiables>` en **Vista Auditoría Técnica** y pruebas unitarias. |
| Recuperación normativa RAG | **No** | Motor léxico en modo solo lectura (`rag_engine.py` + `base_normativa.json`) | Resúmenes de fuentes oficiales con enlace directo al documento original. |
| Extracción multimodal y borrador RFI | **Sí** | Google Gemini (`gemini-4-hydrogen` / rotación a `gemini-3.1-flash-lite` y `gemini-2.5-flash`) con esquema Pydantic (`ai_auditor.py`) | Tabla editable de fechas/categorías previa al cálculo + semáforo de estado IA y tokens medidos (`usage_metadata`). |
| Cálculo de holguras, PPC, riesgo (`S/`) y Excel | **No** | Motor determinista Python (`ice_engine.py`, `app.py`) | Fórmulas explícitas visibles en cada tarjeta y KPI. |
| Integridad de actas | **No** | Hash SHA-256 canónico + QR (`cyber_shield.py`) | Simulador interactivo de alteración en la pestaña 2. |

---

## 7. Alcance Real: Qué hace y qué NO hace
- **Qué SÍ hace:** sanitiza PII/secretos en texto, aplica primera barrera heurística + aislamiento XML (OWASP LLM01), ofrece **Vista Simple** para usuarios comunes y **Vista Auditoría Técnica** para TI/jurados, extrae restricciones propuestas desde texto/fotos/PDFs sintéticos, permite corregir fechas y categorías antes del cálculo determinista, exporta a **Excel (`.csv`) protegido contra CSV Formula Injection**, vincula resúmenes de fuentes oficiales verificables y sella actas con SHA-256 + QR.
- **Qué NO hace:**
  - **El escudo DLP redacta solo texto:** los adjuntos (foto/PDF) se envían sin redacción a Gemini; por eso en esta versión solo se prueban con documentos sintéticos.
  - **La barrera anti-inyección no bloquea el 100 % de ataques posibles:** actúa como primera capa heurística complementada por aislamiento XML y revisión humana obligatoria antes de calcular.
  - **No garantiza 0 % de error en la extracción de IA** ni sustituye el criterio/firma del ingeniero residente, calculista o supervisor, ni copia normas comerciales de pago (NTP/ASTM/ISO 19650).

---

## 7.1 Viabilidad y plan de adopción
**Estado honesto:** hoy ObraLab Guard es un prototipo funcional probado con datos sintéticos. **Todavía no hay un piloto con una obra real ni clientes.** Lo que sigue es el plan para validarlo; las cifras son supuestos configurables, no resultados.

| Pregunta | Respuesta |
| :--- | :--- |
| **¿Quién lo usa?** | Residentes de obra e ingenieros de producción de edificación que ya llevan sesiones semanales Lookahead/ICE y reciben reportes dispersos por WhatsApp, correo, fotos y PDFs. |
| **¿Quién lo adopta y paga?** | Hipótesis a validar: constructoras medianas que ya aplican Lean Construction, como complemento a su reunión semanal. **El modelo de cobro (por ejemplo, suscripción por obra activa) y su precio se definirán en el piloto**; no se asume uno todavía. |
| **¿Por qué es más fácil de adoptar?** | No reemplaza ningún sistema: se usa por la web o por Telegram, el canal que ya usan en campo. El ingeniero conserva el criterio y la firma, porque revisa y corrige antes del cálculo. |
| **¿Cuánto cuesta operarlo?** | La app mide los tokens reales de cada análisis (`usage_metadata`). Con las tarifas de referencia de la sección 5 y suponiendo un análisis típico de ~5 000 tokens de entrada y ~1 000 de salida, el costo de API queda por debajo de **US$ 0.01 por análisis** (cota alta: ~US$ 0.004). Es un supuesto a confirmar con la telemetría en vivo. |
| **¿Qué valor aporta?** | Con la base configurable de **S/ 2,400 por día de retraso** (sección 5), evitar **un solo día** de retraso por mes ya supera, por orden de magnitud, el costo de la API. El ahorro real depende de cada obra y se medirá en el piloto. |

**Riesgos principales y cómo se mitigan**

| Riesgo | Mitigación actual | Siguiente paso |
| :--- | :--- | :--- |
| Errores de extracción de la IA | Tabla editable de fechas y categorías antes del cálculo; el cálculo lo hace Python, no la IA | Medir la tasa de corrección humana en el piloto |
| Datos sensibles en fotos y PDFs | DLP en texto; adjuntos solo con documentos sintéticos (ver 7) | Redacción de adjuntos antes de enviarlos a la IA |
| Dependencia de un solo proveedor de IA | Rotación automática entre modelos ante errores 503/429/404 y modo respaldo | Evaluar un segundo proveedor |
| Normativa desactualizada | Resúmenes con enlace al documento oficial y lectura solo de consulta | Cargar texto oficial con artículo y fecha de vigencia |
| Resistencia al cambio en campo | Bot de Telegram para enviar reportes desde la obra | Entrevistas con residentes durante el piloto |

**Ruta propuesta**
1. **Piloto de 4 semanas en 1 obra de edificación (por conseguir):** medir tiempo de estructuración (hoy una estimación de ~45 min manual vs. meta de menos de 30 s), PPC y porcentaje de campos que el ingeniero corrige.
2. **Meses 1–3:** importar cronogramas exportados (por ejemplo, desde hojas de cálculo) para no digitar restricciones, y redactar datos sensibles en adjuntos.
3. **Después del piloto:** definir precio y modelo de cobro con los datos medidos, y ampliar la base normativa con texto oficial verificado.

---

## 8. Pruébalo en 1 minuto
1. Abre la URL principal en Streamlit Cloud (funciona en ventana de incógnito sin login).
2. Recorre la **👷 Vista Simple** (para ver el flujo claro de residente) o cambia a **🛡️ Vista Auditoría Técnica** (para ver XML, tokens y trazas). Elige **01. Obra Edificación** o pulsa **Cargar certificado de prueba (1 clic)** y haz clic en **Analizar y priorizar con IA + RAG**.
3. En la tabla editable de validación humana, cambia una **Fecha** o **Especialidad** y confirma el recálculo inmediato de holguras, PPC y Soles.
4. Descarga **Matriz Excel (.csv)**, prueba **03. Prueba Ataque Prompt Injection** (1.ª barrera OWASP LLM01) y luego vuelve al 01 para presionar **Sellar SHA-256 + QR** y simular manipulación en la pestaña 2.

---

## 9. Fuentes públicas oficiales (Resúmenes curados — verificar en el enlace)
Todos los textos de `base_normativa.json` son **resúmenes curados de fuentes públicas oficiales** (verificar el texto íntegro en cada enlace oficial) y todos los reportes/certificados de prueba son **100 % sintéticos**:
- MVCS — RNE Normas GE.030, E.060 y G.050
- MTC — Manual de Carreteras: Ensayo de Materiales (R.D. N.° 18-2016-MTC/14)
- MEF — Guía Nacional BIM (Plan BIM Perú)
- ANPD / MINJUSDH — Ley N.° 29733 y su Reglamento (D.S. N.° 016-2024-JUS); PCM — ENIA 2026–2030 (referencia; verificar el documento en el enlace oficial)
- OWASP Foundation — Top 10 for LLM & GenAI Applications

## Ejecución local y pruebas verificables (10 tests)
```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
streamlit run app.py
