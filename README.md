# 🚀 FlowPilot — AI Process Intelligence & Automation Copilot

> **Understand your processes. Find the bottlenecks. Automate what matters.**

**FlowPilot** es una plataforma de Inteligencia de Procesos (*Process Mining*) y automatización activa diseñada para analizar cómo se ejecutan los flujos operativos de una organización, detectar cuellos de botella con evidencia en datos, simular el impacto de mejoras y desplegar reglas de automatización directamente en herramientas No-Code (**n8n**, **Make**, **Zapier**).

---

## 🎯 ¿Qué problema resuelve?

Muchas empresas tienen procesos repartidos entre hojas de Excel, correos electrónicos, formularios y distintas herramientas. Aunque los equipos conocen los pasos teóricos que deberían seguirse, rara vez tienen visibilidad real sobre cuánto tarda cada etapa, dónde se acumula el trabajo o qué tareas merece la pena automatizar primero.

A diferencia de un chatbot genérico que solo da consejos, **FlowPilot analiza registros de eventos reales, calcula métricas operativas y justifica cada recomendación con evidencias** para responder preguntas críticas:
* ¿En qué etapa exacta se pierde más tiempo?
* ¿Qué tareas o segmentos generan los mayores retrasos?
* ¿Qué parte del proceso conviene automatizar primero y cuánto tiempo podríamos ahorrar?
* ¿Qué mejoras deberíamos implementar primero?

---

## ✨ Características Principales

* **Motor Analítico Universal (Estándar IEEE XES):** Compatible con cualquier flujo operativo (Cuentas por Pagar, Soporte TI, Selección RRHH, Logística) a partir de un CSV con solo **3 columnas obligatorias**: `case_id`, `activity` y `timestamp`. Cualquier columna adicional (`amount`, `priority`, `department`, etc.) se detecta automáticamente para segmentar el impacto.
* **Minería Visual de Procesos (Diagramas Sankey):** Renderiza mapas de flujo interactivos mediante **Plotly.js** para visualizar el volumen de transiciones entre etapas y detectar puntos de fricción.
* **Simulador Interactivo *What-If*:** Permite probar reglas de negocio (umbrales de corte y tiempos objetivo automatizados) para calcular en tiempo real el ahorro en días y porcentaje de mejora antes de modificar sistemas reales.
* **Agente Ejecutor via Webhooks:** Convierte el diagnóstico en acción enviando *Blueprints* de automatización en formato JSON directamente a webhooks de **n8n**, **Make** o **Zapier** con un solo clic.
* **Persistencia Histórica y Panel de Tendencias:** Almacena cada análisis en una base de datos **SQLite** local (`flowpilot.db`), calcula comparativas automáticas de mejora frente a ejecuciones anteriores y muestra la evolución temporal con **Chart.js**.
* **Exportación Ejecutiva:** Genera informes ejecutivos limpios en **PDF** (`FPDF2`) y *Blueprints* técnicos en **JSON** listos para descargar o compartir.

---

## 🛠️ Stack Tecnológico

* **Backend:** Python 3, FastAPI, Uvicorn
* **Procesamiento de Datos:** Pandas
* **Base de Datos:** SQLite
* **Frontend & Visualización:** HTML5, CSS3 (Diseño Editorial Minimalista), Jinja2, Plotly.js, Chart.js
* **Reportes e Integraciones:** FPDF2, Requests

---

## 📋 Formato de Datos (CSV)

Para analizar cualquier proceso, sube un archivo `.csv` con al menos estas 3 columnas:

```csv
case_id,activity,timestamp,department,amount
INV-1001,Recepción,2026-10-01 08:00:00,Finanzas,450.00
INV-1001,Validación,2026-10-01 08:30:00,Finanzas,450.00
INV-1001,Aprobación,2026-10-01 09:15:00,Finanzas,450.00
INV-1001,Pago,2026-10-01 11:00:00,Finanzas,450.00
```

---

## 📂 Estructura del Proyecto

```text
flow-pilot/
├── app/
│   ├── main.py              # Endpoints API, vistas HTML y despacho de Webhooks
│   ├── analytics.py         # Motor de minería de procesos, Sankey y simulador What-If
│   ├── llm.py               # Copiloto de recomendaciones y generador de Blueprints JSON
│   ├── db.py                # Persistencia SQLite e historial de comparativas
│   └── pdf_generator.py     # Generador de informes ejecutivos en PDF
├── templates/
│   └── index.html           # Interfaz web editorial e interactiva
├── data/                    # Archivos CSV de ejemplo para pruebas rápidas
├── requirements.txt         # Dependencias del proyecto
└── .gitignore               # Archivos excluidos del control de versiones
```

---

## 🚀 Instalación y Ejecución Local

1. **Clona el repositorio:**
   ```bash
   git clone https://github.com/tu-usuario/flowpilot.git
   cd flowpilot
   ```

2. **Crea un entorno virtual e instala las dependencias:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Inicia el servidor local:**
   ```bash
   python3 -m uvicorn app.main:app --reload
   ```

4. **Abre la aplicación en tu navegador:**
   Entra en `http://127.0.0.1:8000`, sube uno de los archivos de ejemplo de la carpeta `data/` y explora el análisis.