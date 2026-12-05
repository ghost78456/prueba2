# ObraLab Guard + ICE-Pilot (Versión Python / Streamlit)

Solución integral de IA verificable y ciberseguridad para el sector AEC (ConstruThon AECODE).

## Qué incluye
- **Laboratorio NTP (`ntp_engine.py`):** Cálculos deterministas NTP 400.021, 400.022 y 400.017 + validación de invariantes físicos (`Gmb < Gsss < Gsa`, `Gsss = Gmb*(1 + Ab/100)`).
- **Mezcla en Obra (`ntp_engine.py`):** Corrección automática de agua y conversión a latas de 18 L según humedad real del acopio.
- **Agenda ICE (`ice_engine.py`):** Priorización determinista Lookahead, holguras, PPC Proyectado y borradores de RFI exportables a Markdown.
- **Escudo Ciber (`cyber_shield.py`):** Filtro DLP (RUC, DNI, correos, teléfonos, GPS, credenciales), barrera heurística anti *Prompt Injection*, sellado SHA-256 y QR verificable.
- **Capa IA (`ai_auditor.py`):** Conexión con `google-genai` y verificación dinámica de modelo disponible (`client.models.list()`).

## Despliegue en Streamlit Cloud
1. Sube **todos los archivos dentro de esta carpeta** directamente a la raíz de tu repositorio en GitHub (`app.py`, `requirements.txt`, `ntp_engine.py`, `ice_engine.py`, `cyber_shield.py`, `ai_auditor.py`, `.gitignore`, `README.md`).
2. En Streamlit Cloud selecciona el archivo principal `app.py`.
3. En **App settings → Secrets** agrega:
   ```toml
   GEMINI_API_KEY = "tu_clave_aqui"
   ```
