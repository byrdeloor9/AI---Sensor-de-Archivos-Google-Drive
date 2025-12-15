"""Repositorio de datos para almacenar información extraída."""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..config import Settings, get_settings

logger = logging.getLogger(__name__)


class DataRepository:
    """Repositorio para almacenar datos extraídos en formato texto estructurado."""

    def __init__(self, output_path: Optional[str] = None, settings: Optional[Settings] = None) -> None:
        """
        Inicializa el repositorio de datos.
        
        Args:
            output_path: Ruta al archivo de salida (opcional)
            settings: Configuración del sistema (opcional)
        """
        self.settings = settings or get_settings()
        self.output_path = Path(output_path or self.settings.output_file_path)
        
        # Asegura que el directorio existe
        self.output_path.parent.mkdir(parents=True, exist_ok=True)

    def save_extracted_data(self, extracted_data: Dict[str, Any]) -> None:
        """
        Guarda datos extraídos en el archivo de salida.
        
        Args:
            extracted_data: Diccionario con datos extraídos por el agente LLM
        """
        try:
            timestamp = datetime.utcnow().isoformat()
            source_file = extracted_data.get("source_file", {})
            file_name = source_file.get("file_name", "unknown")
            file_id = source_file.get("file_id", "unknown")
            
            # Prepara el bloque de datos a guardar
            entry = {
                "timestamp": timestamp,
                "source_file": {
                    "file_id": file_id,
                    "file_name": file_name,
                    "format": source_file.get("format", "unknown")
                },
                "extracted_data": extracted_data.get("extracted_data", []),
                "metadata": extracted_data.get("metadata", {})
            }
            
            # Formatea como JSON legible
            entry_json = json.dumps(entry, ensure_ascii=False, indent=2)
            
            # Escribe al archivo (append mode)
            with open(self.output_path, "a", encoding="utf-8") as f:
                # Separador visual entre entradas
                f.write("\n" + "=" * 80 + "\n")
                f.write(f"Entry - {timestamp}\n")
                f.write(f"Source: {file_name} ({file_id})\n")
                f.write("=" * 80 + "\n")
                f.write(entry_json)
                f.write("\n\n")
            
            logger.info(f"Datos guardados exitosamente para archivo: {file_name}")
            
        except Exception as e:
            logger.error(f"Error al guardar datos extraídos: {str(e)}", exc_info=True)
            raise RuntimeError(f"Error al guardar datos en repositorio: {str(e)}")

    def save_raw_json(self, data: Dict[str, Any]) -> None:
        """
        Guarda datos en formato JSON raw (una línea por entrada).
        
        Args:
            data: Diccionario con datos a guardar
        """
        try:
            entry = {
                "timestamp": datetime.utcnow().isoformat(),
                **data
            }
            
            with open(self.output_path, "a", encoding="utf-8") as f:
                json.dump(entry, f, ensure_ascii=False)
                f.write("\n")
            
        except Exception as e:
            logger.error(f"Error al guardar JSON raw: {str(e)}", exc_info=True)
            raise

    def get_all_entries(self) -> List[Dict[str, Any]]:
        """
        Lee todas las entradas del archivo de salida.
        
        Returns:
            Lista de diccionarios con todas las entradas guardadas
        """
        entries = []
        
        if not self.output_path.exists():
            return entries
        
        try:
            with open(self.output_path, "r", encoding="utf-8") as f:
                content = f.read()
                
                # Intenta parsear cada bloque JSON separado por el separador
                blocks = content.split("=" * 80)
                
                for block in blocks:
                    block = block.strip()
                    if not block:
                        continue
                    
                    # Busca el JSON en el bloque
                    lines = block.split("\n")
                    json_start = -1
                    for i, line in enumerate(lines):
                        if line.strip().startswith("{"):
                            json_start = i
                            break
                    
                    if json_start >= 0:
                        json_content = "\n".join(lines[json_start:])
                        try:
                            entry = json.loads(json_content)
                            entries.append(entry)
                        except json.JSONDecodeError:
                            continue
        
        except Exception as e:
            logger.error(f"Error al leer entradas del repositorio: {str(e)}", exc_info=True)
        
        return entries

    def clear(self) -> None:
        """Limpia el archivo de salida."""
        if self.output_path.exists():
            self.output_path.unlink()
        logger.info("Repositorio limpiado")

    def get_file_path(self) -> Path:
        """
        Obtiene la ruta del archivo de salida.
        
        Returns:
            Path del archivo de salida
        """
        return self.output_path

