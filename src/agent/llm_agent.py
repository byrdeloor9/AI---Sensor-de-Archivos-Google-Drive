"""Agente LLM para extracción de información usando OpenAI."""

import json
import logging
from typing import Any, Dict, List, Optional

from openai import OpenAI

from ..config import Settings, get_settings
from .prompts import get_extraction_prompt

logger = logging.getLogger(__name__)


class LLMAgent:
    """Agente LLM para extraer información estructurada de archivos."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None, settings: Optional[Settings] = None) -> None:
        """
        Inicializa el agente LLM.
        
        Args:
            api_key: API Key de OpenAI (opcional, se obtiene de settings si no se proporciona)
            model: Modelo a usar (opcional, se obtiene de settings si no se proporciona)
            settings: Configuración del sistema (opcional)
        """
        self.settings = settings or get_settings()
        self.api_key = api_key or self.settings.openai_api_key
        self.model = model or self.settings.openai_model
        
        if not self.api_key:
            raise ValueError("API Key de OpenAI no configurada")
        
        self.client = OpenAI(api_key=self.api_key)

    def extract_information(self, file_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extrae información estructurada de un archivo usando el agente LLM.
        
        Args:
            file_data: Datos parseados del archivo
            
        Returns:
            Diccionario con la información extraída estructurada
            
        Raises:
            ValueError: Si hay error en el formato de respuesta
            RuntimeError: Si hay error en la comunicación con OpenAI
        """
        try:
            # Genera el prompt
            prompt = get_extraction_prompt(file_data)
            
            logger.info(f"Enviando solicitud a OpenAI (modelo: {self.model}) para archivo: {file_data.get('file_name', 'Unknown')}")
            
            # Llama a la API de OpenAI
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "Eres un asistente experto en extraer y estructurar información de tablas y archivos de datos. Siempre respondes con JSON válido."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,  # Baja temperatura para respuestas más consistentes
                response_format={"type": "json_object"}  # Fuerza respuesta JSON
            )
            
            # Extrae la respuesta
            content = response.choices[0].message.content
            if not content:
                raise ValueError("La respuesta de OpenAI está vacía")
            
            # Parsea el JSON
            try:
                extracted_data = json.loads(content)
            except json.JSONDecodeError as e:
                logger.error(f"Error al parsear JSON de respuesta: {content[:200]}")
                raise ValueError(f"La respuesta no es un JSON válido: {str(e)}")
            
            logger.info(f"Extracción completada exitosamente para archivo: {file_data.get('file_name', 'Unknown')}")
            
            # Agrega metadatos adicionales
            extracted_data["source_file"] = {
                "file_id": file_data.get("file_id"),
                "file_name": file_data.get("file_name"),
                "format": file_data.get("format"),
            }
            
            return extracted_data

        except Exception as e:
            logger.error(f"Error en extracción con LLM: {str(e)}", exc_info=True)
            if isinstance(e, (ValueError, RuntimeError)):
                raise
            raise RuntimeError(f"Error al extraer información con LLM: {str(e)}")

    def extract_batch(self, files_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extrae información de múltiples archivos.
        
        Args:
            files_data: Lista de datos parseados de archivos
            
        Returns:
            Lista de diccionarios con información extraída
        """
        results = []
        for file_data in files_data:
            try:
                extracted = self.extract_information(file_data)
                results.append(extracted)
            except Exception as e:
                logger.error(
                    f"Error al procesar archivo {file_data.get('file_name', 'Unknown')}: {str(e)}"
                )
                # Continúa con el siguiente archivo
                continue
        return results

