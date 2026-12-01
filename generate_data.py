import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_invoice_process_data(num_cases=200, output_file="data/invoices_process.csv"):
    np.random.seed(42)
    random.seed(42)

    vendors = ["TechCorp", "OfficeSupplies Inc", "CloudServices LLC", "GlobalLogistics", "MarketingPro"]
    departments = ["IT", "Finance", "Operations", "Marketing", "HR"]
    users = ["Alice", "Bob", "Charlie", "Diana", "Evan"]

    records = []
    base_start_date = datetime(2026, 1, 15, 8, 0, 0)

    for case_num in range(1, num_cases + 1):
        case_id = f"INV-{1000 + case_num}"

        # Propiedades de la factura
        vendor = random.choice(vendors)
        department = random.choice(departments)

        # 80% facturas normales, 20% facturas de alto valor
        if random.random() < 0.8:
            amount = round(random.uniform(50, 950), 2)
        else:
            amount = round(random.uniform(1200, 15000), 2)

        # El proceso inicia en un momento aleatorio de los últimos 60 días
        start_time = base_start_date + timedelta(
            days=random.randint(0, 60),
            hours=random.randint(0, 8),
            minutes=random.randint(0, 59)
        )

        current_time = start_time

        # 1. ETAPA: Recepción
        records.append({
            "case_id": case_id,
            "activity": "Recepción",
            "timestamp": current_time.strftime("%Y-%m-%d %H:%M:%S"),
            "amount": amount,
            "vendor": vendor,
            "department": department,
            "user": "System_Auto"
        })

        # 2. ETAPA: Validación (Tarda entre 30 min y 3 horas, salvo 10% con retraso por error de datos)
        if random.random() < 0.10:
            val_hours = random.uniform(24, 48)  # Retraso por pedir corrección
        else:
            val_hours = random.uniform(0.5, 3.0)

        current_time += timedelta(hours=val_hours)
        records.append({
            "case_id": case_id,
            "activity": "Validación",
            "timestamp": current_time.strftime("%Y-%m-%d %H:%M:%S"),
            "amount": amount,
            "vendor": vendor,
            "department": department,
            "user": random.choice(users[:2])  # Alice o Bob
        })

        # 3. ETAPA: Aprobación (CUELLO DE BOTELLA PRINCIPAL si amount > 1000)
        if amount > 1000:
            aprob_days = random.uniform(2.0, 6.0)  # Demora de 2 a 6 días por aprobación manual
        else:
            aprob_days = random.uniform(0.1, 0.5)  # Aprobación rápida (pocas horas)

        current_time += timedelta(days=aprob_days)
        records.append({
            "case_id": case_id,
            "activity": "Aprobación",
            "timestamp": current_time.strftime("%Y-%m-%d %H:%M:%S"),
            "amount": amount,
            "vendor": vendor,
            "department": department,
            "user": random.choice(users[2:])  # Charlie, Diana o Evan
        })

        # 4. ETAPA: Pago (Tarda entre 2 y 12 horas)
        pay_hours = random.uniform(2.0, 12.0)
        current_time += timedelta(hours=pay_hours)
        records.append({
            "case_id": case_id,
            "activity": "Pago",
            "timestamp": current_time.strftime("%Y-%m-%d %H:%M:%S"),
            "amount": amount,
            "vendor": vendor,
            "department": department,
            "user": "Finance_Auto"
        })

    # Crear DataFrame y guardar en CSV
    df = pd.DataFrame(records)
    df.to_csv(output_file, index=False)
    print(f"✅ Archivo generado exitosamente en: '{output_file}' con {len(df)} eventos registrados ({num_cases} casos).")
    return df

if __name__ == "__main__":
    generate_invoice_process_data()