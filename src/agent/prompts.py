"""Plantillas de prompts para el agente LLM."""

from typing import Any, Dict


def get_extraction_prompt(file_data: Dict[str, Any]) -> str:
    """
    Genera el prompt para extraer información de un archivo.
    
    Args:
        file_data: Datos parseados del archivo
        
    Returns:
        String con el prompt completo
    """
    file_name = file_data.get("file_name", "archivo")
    columns = file_data.get("columns", [])
    row_count = file_data.get("row_count", 0)
    sample_data = file_data.get("sample", [])
    
    prompt = f"""Eres un asistente experto en extraer información estructurada de tablas y datos.

Tu tarea es analizar el siguiente archivo y extraer la información relevante siguiendo estas instrucciones:

**Archivo**: {file_name}
**Columnas disponibles**: {', '.join(columns)}
**Total de filas**: {row_count}

**Datos de muestra (primeras filas)**:
{format_sample_data(sample_data)}

**Instrucciones de extracción**:
1. Analiza la estructura de los datos
2. Identifica los campos clave y su significado
3. Extrae la información relevante de cada fila
4. Normaliza los datos cuando sea necesario
5. Estructura la información en un formato JSON consistente

**Formato de respuesta requerido**:
Debes responder ÚNICAMENTE con un objeto JSON válido con la siguiente estructura:
{{
    "extracted_data": [
        {{
            "row_index": 0,
            "fields": {{
                // Aquí van los campos extraídos de esta fila
            }}
        }}
    ],
    "metadata": {{
        "total_rows_processed": <número>,
        "columns_mapped": {{
            // Mapeo de columnas originales a campos extraídos
        }},
        "extraction_notes": "Notas sobre el proceso de extracción"
    }}
}}

IMPORTANTE:
- Responde SOLO con el JSON, sin texto adicional antes o después
- Asegúrate de que el JSON sea válido
- Si hay campos que no puedes mapear o entender, inclúyelos en los notes
- Procesa TODAS las filas del archivo, no solo las de muestra
"""
    
    return prompt


def format_sample_data(sample_data: list) -> str:
    """
    Formatea los datos de muestra para el prompt.
    
    Args:
        sample_data: Lista de diccionarios con datos de muestra
        
    Returns:
        String formateado con los datos
    """
    if not sample_data:
        return "No hay datos disponibles"
    
    formatted_lines = []
    for idx, row in enumerate(sample_data[:10]):  # Máximo 10 filas
        row_str = ", ".join([f"{k}: {v}" for k, v in row.items()])
        formatted_lines.append(f"Fila {idx + 1}: {row_str}")
    
    return "\n".join(formatted_lines)


def get_simple_extraction_prompt(file_data: Dict[str, Any]) -> str:
    """
    Genera un prompt simplificado para extracción básica.
    
    Args:
        file_data: Datos parseados del archivo
        
    Returns:
        String con el prompt simplificado
    """
    file_name = file_data.get("file_name", "archivo")
    columns = file_data.get("columns", [])
    sample_data = file_data.get("sample", [])
    
    prompt = f"""Extrae la información estructurada del siguiente archivo:

Archivo: {file_name}
Columnas: {', '.join(columns)}

Datos:
{format_sample_data(sample_data)}

Extrae todos los datos relevantes y responde con un JSON válido con esta estructura:
{{
    "extracted_data": [
        {{
            "fields": {{/* datos de cada fila */}}
        }}
    ]
}}

Responde SOLO con el JSON, sin texto adicional.
"""
    
    return prompt

