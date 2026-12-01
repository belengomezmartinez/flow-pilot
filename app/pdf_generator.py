from fpdf import FPDF

class PDFReport(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 15)
        self.set_text_color(56, 189, 248) # Azul
        self.cell(0, 10, 'FlowPilot - Informe de Inteligencia de Procesos', ln=1, align='L')
        self.ln(2)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f'Pagina {self.page_no()}', 0, 0, 'C')

def clean_text(text: str) -> str:
    """Limpia caracteres especiales incompatibles con la fuente estándar de FPDF."""
    if not text:
        return ""
    # Reemplazar viñetas Unicode por guiones estándar compatibles con Latin-1
    text = text.replace('•', '-').replace('✨', '*').replace('🚀', '')
    return text.encode('latin-1', 'replace').decode('latin-1')

def create_pdf_report(metrics: dict, insights: dict) -> bytes:
    pdf = PDFReport()
    pdf.set_margins(left=15, top=15, right=15)
    # Margen inferior amplio para evitar que se corte la última línea
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    w = 180 # Ancho útil (210mm - 30mm de márgenes)

    # 1. Diagnóstico del Proceso
    pdf.set_font("Helvetica", 'B', 12)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(w, 7, clean_text("1. Diagnostico del Proceso"), ln=1)
    pdf.ln(1)

    pdf.set_font("Helvetica", size=10)
    pdf.set_text_color(50, 50, 50)
    pdf.cell(w, 6, clean_text(f"- Cuello de Botella Principal: {metrics.get('main_bottleneck', 'N/A')}"), ln=1)
    pdf.cell(w, 6, clean_text(f"- Tiempo Promedio de Demora: {metrics.get('avg_bottleneck_days', 0)} dias"), ln=1)
    pdf.ln(4)

    # 2. Análisis del Copiloto IA
    pdf.set_font("Helvetica", 'B', 12)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(w, 7, clean_text("2. Analisis del Copiloto IA"), ln=1)
    pdf.ln(1)

    pdf.set_font("Helvetica", size=10)
    pdf.set_text_color(50, 50, 50)
    pdf.multi_cell(w, 5, clean_text(insights.get('diagnosis', '')))
    pdf.ln(4)

    # 3. Recomendaciones de Automatización
    pdf.set_font("Helvetica", 'B', 12)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(w, 7, clean_text("3. Recomendaciones de Automatizacion"), ln=1)
    pdf.ln(2)

    for rec in insights.get('recommendations', []):
        # Título de la recomendación en azul
        pdf.set_font("Helvetica", 'B', 10)
        pdf.set_text_color(56, 189, 248)
        pdf.multi_cell(w, 5, clean_text(f"Recomendacion: {rec.get('title', '')}"))
        pdf.ln(1)
        
        # Detalle de la acción
        pdf.set_font("Helvetica", 'B', 9)
        pdf.set_text_color(70, 70, 70)
        pdf.cell(w, 5, clean_text("Accion propuesta:"), ln=1)
        
        pdf.set_font("Helvetica", size=9)
        pdf.set_text_color(50, 50, 50)
        pdf.multi_cell(w, 5, clean_text(rec.get('action', '')))
        pdf.ln(1)

        # Detalle de la justificación
        pdf.set_font("Helvetica", 'B', 9)
        pdf.set_text_color(70, 70, 70)
        pdf.cell(w, 5, clean_text("Evidencia en datos:"), ln=1)

        pdf.set_font("Helvetica", size=9)
        pdf.set_text_color(50, 50, 50)
        pdf.multi_cell(w, 5, clean_text(rec.get('justification', '')))
        pdf.ln(4)

    return bytes(pdf.output())
