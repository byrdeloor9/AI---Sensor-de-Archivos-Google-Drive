"""Procesador de archivos desde Google Drive."""

import logging
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional

from ..drive.client import DriveClient
from .parsers.csv_parser import CSVParser
from .parsers.excel_parser import ExcelParser

logger = logging.getLogger(__name__)


class FileProcessor:
    """Procesa archivos descargados de Google Drive."""

    # Mapeo de tipos MIME a parsers
    MIME_TYPE_PARSERS = {
        "text/csv": CSVParser,
        "application/vnd.ms-excel": ExcelParser,
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ExcelParser,
        "application/vnd.google-apps.spreadsheet": ExcelParser,  # Google Sheets se exporta como Excel
    }

    # Extensiones de archivo y sus parsers
    EXTENSION_PARSERS = {
        ".csv": CSVParser,
        ".xlsx": ExcelParser,
        ".xls": ExcelParser,
    }

    def __init__(self, drive_client: DriveClient) -> None:
        """
        Inicializa el procesador de archivos.
        
        Args:
            drive_client: Cliente de Google Drive para descargar archivos
        """
        self.drive_client = drive_client

    def process_file(self, file_id: str, file_name: str, mime_type: Optional[str] = None) -> Dict[str, Any]:
        """
        Procesa un archivo desde Google Drive.
        
        Args:
            file_id: ID del archivo en Google Drive
            file_name: Nombre del archivo
            mime_type: Tipo MIME del archivo (opcional)
            
        Returns:
            Diccionario con los datos parseados del archivo
            
        Raises:
            ValueError: Si el formato del archivo no es soportado
            RuntimeError: Si hay error al descargar o procesar el archivo
        """
        try:
            # Descarga el archivo (pasa mime_type para que Google Sheets se exporte correctamente)
            logger.info(f"Descargando archivo: {file_name} ({file_id})")
            file_content = self.drive_client.download_file(file_id, mime_type)

            # Determina el parser a usar
            parser_class = self._get_parser(file_name, mime_type)
            if parser_class is None:
                raise ValueError(
                    f"Formato de archivo no soportado: {file_name} "
                    f"(mime_type: {mime_type})"
                )
            
            # Si es Google Sheets, el contenido descargado será Excel, así que actualizamos el formato
            if mime_type == "application/vnd.google-apps.spreadsheet":
                parsed_format = "excel"
            else:
                parsed_format = None

            # Parsea el archivo
            logger.info(f"Parseando archivo: {file_name}")
            parser = parser_class()
            parsed_data = parser.parse(file_content)

            # Agrega metadatos
            parsed_data["file_id"] = file_id
            parsed_data["file_name"] = file_name
            parsed_data["mime_type"] = mime_type
            # Si procesamos un Google Sheet, marcamos el formato original
            if parsed_format:
                parsed_data["original_format"] = "google-sheets"
                parsed_data["format"] = parsed_format

            return parsed_data

        except Exception as e:
            logger.error(f"Error al procesar archivo {file_name} ({file_id}): {str(e)}", exc_info=True)
            raise

    def _get_parser(self, file_name: str, mime_type: Optional[str] = None) -> Optional[type]:
        """
        Determina qué parser usar basado en el nombre del archivo o tipo MIME.
        
        Args:
            file_name: Nombre del archivo
            mime_type: Tipo MIME del archivo
            
        Returns:
            Clase del parser a usar o None si no hay soporte
        """
        # Primero intenta por tipo MIME
        if mime_type and mime_type in self.MIME_TYPE_PARSERS:
            return self.MIME_TYPE_PARSERS[mime_type]

        # Luego intenta por extensión
        file_path = Path(file_name)
        extension = file_path.suffix.lower()
        if extension in self.EXTENSION_PARSERS:
            return self.EXTENSION_PARSERS[extension]

        return None

    def is_supported_format(self, file_name: str, mime_type: Optional[str] = None) -> bool:
        """
        Verifica si un archivo tiene un formato soportado.
        
        Args:
            file_name: Nombre del archivo
            mime_type: Tipo MIME del archivo
            
        Returns:
            True si el formato es soportado, False en caso contrario
        """
        return self._get_parser(file_name, mime_type) is not None

