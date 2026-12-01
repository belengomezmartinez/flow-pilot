import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Inicializa el cliente (tomará OPENAI_API_KEY del archivo .env o entorno)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", "tu-api-key-aqui"))

def generate_process_recommendations(metrics: dict, process_name: str = "Proceso Operativo") -> dict:
    bottleneck = metrics.get("main_bottleneck", "N/A")
    avg_days = metrics.get("avg_bottleneck_days", 0)
    
    return {
        "diagnosis": f"En el {process_name}, se detectó que la etapa '{bottleneck}' concentra la mayor demora con un promedio de {avg_days} días de espera.",
        "recommendations": [
            {
                "title": f"Reglas de Automatización y Triaje en '{bottleneck}'",
                "action": f"Implementar reglas de auto-aprobación o enrutamiento automático para los casos de baja complejidad en '{bottleneck}'.",
                "justification": f"La etapa '{bottleneck}' representa el principal cuello de botella del ciclo. Automatizar la revisión inicial reducirá la acumulación de casos y acelerará el flujo global."
            }
        ],
        "summary": f"Optimización prioritaria recomendada en la fase de {bottleneck}."
    }
def generate_automation_blueprint(stage: str = "Aprobación", threshold: float = 1000.0, process_name: str = "General") -> dict:
    # Adaptar eventos y sistemas según el tipo de proceso
    is_ticket = "Soporte" in process_name or "Helpdesk" in process_name
    is_hr = "Recursos Humanos" in process_name or "Selección" in process_name
    
    event_type = "Ticket_Created" if is_ticket else ("Candidate_Applied" if is_hr else "Process_Event_Received")
    system = "Jira/Zendesk" if is_ticket else ("Workday/Greenhouse" if is_hr else "ERP/CRM System")
    msg = f"Caso enrutado / auto-procesado automáticamente en la etapa {stage}"

    return {
        "workflow_name": f"Auto-Triage Rule for {stage}",
        "trigger": {
            "platform": "FlowPilot_Webhook",
            "event": event_type,
            "conditions": [
                {
                    "field": "priority" if is_ticket else "segment",
                    "operator": "==",
                    "value": "Baja" if is_ticket else "Auto-Pass"
                }
            ]
        },
        "actions": [
            {
                "step": 1,
                "action_type": "Data_Validation",
                "status": "AUTO_PASSED"
            },
            {
                "step": 2,
                "action_type": "System_Update",
                "system": system,
                "status": "PROCESSED"
            },
            {
                "step": 3,
                "action_type": "Notification",
                "channel": "Slack",
                "message": msg
            }
        ]
    }
