from fastapi import FastAPI, UploadFile, File, Form, Request, HTTPException
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates
import pandas as pd
import io
import requests

from app.analytics import process_analysis_from_df, simulate_improvement
from app.llm import generate_process_recommendations, generate_automation_blueprint
from app.pdf_generator import create_pdf_report
from app.db import init_db, save_analysis, get_previous_analysis, get_all_history
from pydantic import BaseModel

app = FastAPI(title="FlowPilot")
templates = Jinja2Templates(directory="templates")
class WebhookRequest(BaseModel):
    webhook_url: str
    stage: str

# Inicializar Base de Datos SQLite
init_db()

last_analysis = {}

@app.get("/", response_class=HTMLResponse)
async def read_index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"metrics": None}
    )

@app.post("/analyze-ui", response_class=HTMLResponse)
async def analyze_ui(
    request: Request,
    file: UploadFile = File(...),
    process_name: str = Form("Proceso Operativo")
):
    global last_analysis
    contents = await file.read()
    df = pd.read_csv(io.BytesIO(contents))
    
    metrics = process_analysis_from_df(df)
    metrics["total_events"] = sum(b["count"] for b in metrics["bottlenecks_summary"])
    insights = generate_process_recommendations(metrics, process_name=process_name)
    
    # 1. Obtener análisis anterior antes de guardar el nuevo
    previous_analysis = get_previous_analysis(process_name=process_name)
    
    # 2. Guardar en SQLite
    save_analysis(file.filename, process_name, metrics)
    
    # 3. Calcular la comparativa histórica
    comparison = None
    if previous_analysis:
        prev_days = previous_analysis["avg_bottleneck_days"]
        curr_days = metrics["avg_bottleneck_days"]
        days_saved = round(prev_days - curr_days, 2)
        pct_improvement = round((days_saved / prev_days) * 100, 1) if prev_days > 0 else 0
        
        comparison = {
            "prev_date": previous_analysis["created_at"],
            "prev_bottleneck": previous_analysis["main_bottleneck"],
            "prev_days": prev_days,
            "days_saved": days_saved,
            "pct_improvement": pct_improvement
        }

    last_analysis["df"] = df
    last_analysis["filename"] = file.filename
    last_analysis["metrics"] = metrics
    last_analysis["insights"] = insights

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "filename": file.filename,
            "process_name": process_name,
            "metrics": metrics,
            "insights": insights,
            "comparison": comparison
        }
    )

@app.post("/api/v1/simulate")
async def run_simulation(threshold_amount: float = 1000.0, automated_approval_hours: float = 0.1):
    if "df" not in last_analysis:
        raise HTTPException(status_code=400, detail="Primero sube un archivo CSV.")
    
    # Ejecuta la simulación usando el DataFrame en memoria
    return simulate_improvement(
        df=last_analysis["df"],
        threshold=threshold_amount,
        target_approval_hours=automated_approval_hours
    )
    
@app.get("/api/v1/export-workflow")
def export_workflow(stage: str = "Aprobación", threshold: float = 1000.0):
    process_name = last_analysis.get("process_name", "General")
    return generate_automation_blueprint(stage, threshold, process_name)
    
@app.get("/download-pdf")
def download_pdf():
    if "metrics" not in last_analysis:
        raise HTTPException(status_code=400, detail="No hay datos para generar el PDF.")
    pdf_bytes = create_pdf_report(last_analysis["metrics"], last_analysis["insights"])
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=FlowPilot_Informe.pdf"}
    )


@app.post("/api/v1/trigger-webhook")
def trigger_webhook(payload: WebhookRequest):
    if not payload.webhook_url.startswith("http"):
        raise HTTPException(status_code=400, detail="URL de Webhook no válida.")
        
    process_name = last_analysis.get("process_name", "General")
    blueprint = generate_automation_blueprint(payload.stage, 1000.0, process_name)
    
    try:
        response = requests.post(payload.webhook_url, json=blueprint, timeout=5)
        return {
            "status": "success",
            "http_code": response.status_code,
            "message": "Blueprint enviado con éxito al Webhook."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al conectar con la plataforma No-Code: {str(e)}")


@app.get("/api/v1/history")
def read_history():
    """Devuelve todo el historial guardado en SQLite."""
    history = get_all_history()
    return {"history": history}
