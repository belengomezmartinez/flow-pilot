import pandas as pd

def get_sankey_data(df: pd.DataFrame) -> dict:
    df = df.sort_values(by=['case_id', 'timestamp'])
    df['next_activity'] = df.groupby('case_id')['activity'].shift(-1)
    
    # Filtrar eventos finales (sin etapa siguiente)
    transitions = df.dropna(subset=['next_activity'])
    
    # Agrupar por origen y destino para contar frecuencias
    flow_counts = transitions.groupby(['activity', 'next_activity']).size().reset_index(name='value')
    
    # Mapeo de actividades a índices numéricos
    labels = list(pd.concat([flow_counts['activity'], flow_counts['next_activity']]).unique())
    label_map = {label: i for i, label in enumerate(labels)}
    
    sources = flow_counts['activity'].map(label_map).tolist()
    targets = flow_counts['next_activity'].map(label_map).tolist()
    values = flow_counts['value'].tolist()
    
    return {
        "labels": labels,
        "sources": sources,
        "targets": targets,
        "values": values
    }

def process_analysis_from_df(df: pd.DataFrame) -> dict:
    df = df.copy()
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values(by=['case_id', 'timestamp'])
    
    # Duraciones entre eventos
    df['prev_timestamp'] = df.groupby('case_id')['timestamp'].shift(1)
    df['duration_hours'] = (df['timestamp'] - df['prev_timestamp']).dt.total_seconds() / 3600.0
    
    # 1. Tiempos por etapa
    summary = df.groupby('activity').agg(
        avg_hours=('duration_hours', 'mean'),
        median_hours=('duration_hours', 'median'),
        count=('case_id', 'count')
    ).reset_index().dropna()
    
    summary = summary.sort_values(by='avg_hours', ascending=False)
    
    main_bottleneck = summary.iloc[0]['activity'] if not summary.empty else "N/A"
    avg_bottleneck_days = round(summary.iloc[0]['avg_hours'] / 24.0, 2) if not summary.empty else 0
    
    # 2. Segmentación automática (Si existe alguna columna numérica adicional ej: amount, priority)
    numeric_cols = [c for c in df.select_dtypes(include=['number']).columns if c not in ['case_id', 'duration_hours']]
    
    high_value_impact = []
    if numeric_cols:
        target_col = numeric_cols[0]
        median_val = df[target_col].median()
        
        df['category'] = df[target_col].apply(lambda x: f"<= {median_val}" if x <= median_val else f"> {median_val}")
        
        impact = df[df['activity'] == main_bottleneck].groupby('category').agg(
            case_count=('case_id', 'nunique'),
            avg_days=('duration_hours', lambda x: round(x.mean() / 24.0, 2))
        ).reset_index()
        
        high_value_impact = impact.to_dict(orient="records")
    else:
        high_value_impact = [
            {"category": "Todos los casos", "case_count": df['case_id'].nunique(), "avg_days": avg_bottleneck_days}
        ]

    # 3. Matriz de transiciones para Diagrama de Sankey / Grafo
    df_transitions = df.dropna(subset=['prev_timestamp'])
    
    # Obtener el paso anterior para cada caso
    df_transitions['prev_activity'] = df.groupby('case_id')['activity'].shift(1)
    df_transitions = df_transitions.dropna(subset=['prev_activity'])
    
    transitions = df_transitions.groupby(['prev_activity', 'activity']).size().reset_index(name='value')
    
    # Crear índice de nodos únicos
    nodes = list(set(transitions['prev_activity']).union(set(transitions['activity'])))
    node_indices = {node: idx for idx, node in enumerate(nodes)}
    
    sankey_data = {
        "nodes": nodes,
        "sources": [node_indices[src] for src in transitions['prev_activity']],
        "targets": [node_indices[tgt] for tgt in transitions['activity']],
        "values": transitions['value'].tolist()
    }
    
    return {
        "main_bottleneck": main_bottleneck,
        "avg_bottleneck_days": avg_bottleneck_days,
        "bottlenecks_summary": summary.to_dict(orient="records"),
        "high_value_impact": high_value_impact,
        "sankey_data": sankey_data
    }
def simulate_improvement(df: pd.DataFrame, threshold: float = 1000.0, target_approval_hours: float = 0.1) -> dict:
    df = df.copy()
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values(by=['case_id', 'timestamp'])
    
    # Duraciones reales
    df['prev_timestamp'] = df.groupby('case_id')['timestamp'].shift(1)
    df['duration_hours'] = (df['timestamp'] - df['prev_timestamp']).dt.total_seconds() / 3600.0
    
    # Cuello de botella principal
    summary = df.groupby('activity')['duration_hours'].mean().reset_index()
    summary = summary.sort_values(by='duration_hours', ascending=False)
    bottleneck_stage = summary.iloc[0]['activity'] if not summary.empty else ""

    # Promedio diario real actual por caso
    current_avg_days = df.groupby('case_id')['duration_hours'].sum().mean() / 24.0

    df['simulated_duration_hours'] = df['duration_hours']
    
    # Detectar la columna numérica para aplicar el umbral (ej. 'amount', 'cost', 'value')
    numeric_cols = [c for c in df.select_dtypes(include=['number']).columns if c not in ['case_id', 'duration_hours']]
    
    if numeric_cols:
        target_col = numeric_cols[0]
        # Máscara: Solo aplicar el tiempo automatizado si la etapa es la crítica Y el valor es <= threshold
        mask = (df['activity'] == bottleneck_stage) & (df[target_col] <= threshold)
    else:
        # Si no hay columna numérica, simula según el porcentaje del umbral (ej. si threshold=1300 en rango 100-5000, 26% de los casos)
        max_val = 5000.0
        pct = min(threshold / max_val, 1.0)
        cases = df['case_id'].unique()
        selected_cases = cases[:int(len(cases) * pct)]
        mask = (df['activity'] == bottleneck_stage) & (df['case_id'].isin(selected_cases))

    df.loc[mask, 'simulated_duration_hours'] = target_approval_hours

    # Promedio diario simulado por caso
    simulated_avg_days = df.groupby('case_id')['simulated_duration_hours'].sum().mean() / 24.0

    time_saved = max(current_avg_days - simulated_avg_days, 0.0)
    pct_improvement = (time_saved / current_avg_days) * 100.0 if current_avg_days > 0 else 0.0

    return {
        "current_avg_total_days": round(current_avg_days, 2),
        "simulated_avg_total_days": round(simulated_avg_days, 2),
        "time_saved_days": round(time_saved, 2),
        "percentage_improvement": round(pct_improvement, 1)
    }
