"""Monitor para detectar nuevos archivos en Google Drive."""

import logging
from typing import List, Dict, Any, Optional, Callable

from .client import DriveClient
from .file_tracker import FileTracker
from ..config import Settings, get_settings

logger = logging.getLogger(__name__)


class DriveMonitor:
    """Monitor que detecta archivos nuevos en carpetas de Google Drive."""

    def __init__(
        self,
        drive_client: DriveClient,
        file_tracker: FileTracker,
        settings: Optional[Settings] = None
    ) -> None:
        """
        Inicializa el monitor de Google Drive.
        
        Args:
            drive_client: Cliente de Google Drive
            file_tracker: Tracker de archivos procesados
            settings: Configuración del sistema (opcional)
        """
        self.drive_client = drive_client
        self.file_tracker = file_tracker
        self.settings = settings or get_settings()
        self._new_files_callbacks: List[Callable[[Dict[str, Any]], None]] = []

    def register_new_file_callback(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        """
        Registra un callback que se ejecutará cuando se detecte un archivo nuevo.
        
        Args:
            callback: Función que recibe un diccionario con información del archivo
        """
        self._new_files_callbacks.append(callback)

    def check_for_new_files(self) -> List[Dict[str, Any]]:
        """
        Verifica si hay archivos nuevos en las carpetas configuradas.
        
        Returns:
            Lista de diccionarios con información de archivos nuevos
        """
        new_files: List[Dict[str, Any]] = []
        
        for folder_id in self.settings.drive_folder_ids:
            try:
                logger.info(f"Verificando carpeta (recursivo): {folder_id}")
                files = self.drive_client.list_files_in_folder(folder_id, recursive=True)
                
                for file_info in files:
                    file_id = file_info.get("id", "")
                    mime_type = file_info.get("mimeType", "")
                    
                    if not file_id:
                        continue
                    
                    # Ignora carpetas - solo procesa archivos
                    if mime_type == "application/vnd.google-apps.folder":
                        continue
                    
                    # Verifica si el archivo ya fue procesado
                    if not self.file_tracker.is_processed(file_id):
                        # Es un archivo nuevo (folder_id ya viene en file_info del método recursivo)
                        new_files.append(file_info)
                        logger.info(f"Nuevo archivo detectado: {file_info.get('name', 'Unknown')} ({file_id})")
                    else:
                        # Verifica si el archivo fue modificado
                        tracked_info = self.file_tracker.get_file_info(file_id)
                        if tracked_info:
                            modified_time = file_info.get("modifiedTime", "")
                            last_processed_time = tracked_info.get("modified_time", "")
                            
                            if modified_time > last_processed_time:
                                # Archivo modificado, lo tratamos como nuevo (folder_id ya viene en file_info)
                                new_files.append(file_info)
                                logger.info(
                                    f"Archivo modificado detectado: {file_info.get('name', 'Unknown')} ({file_id})"
                                )

            except Exception as e:
                logger.error(f"Error al verificar carpeta {folder_id}: {str(e)}", exc_info=True)
                continue
        
        # Ejecuta callbacks para archivos nuevos
        for file_info in new_files:
            for callback in self._new_files_callbacks:
                try:
                    callback(file_info)
                except Exception as e:
                    logger.error(
                        f"Error en callback para archivo {file_info.get('id', 'Unknown')}: {str(e)}",
                        exc_info=True
                    )
        
        return new_files

    def get_all_files_in_folders(self) -> List[Dict[str, Any]]:
        """
        Obtiene todos los archivos de las carpetas configuradas.
        
        Returns:
            Lista de diccionarios con información de todos los archivos
        """
        all_files: List[Dict[str, Any]] = []
        
        for folder_id in self.settings.drive_folder_ids:
            try:
                files = self.drive_client.list_files_in_folder(folder_id)
                for file_info in files:
                    file_info_with_folder = {
                        **file_info,
                        "folder_id": folder_id
                    }
                    all_files.append(file_info_with_folder)
            except Exception as e:
                logger.error(f"Error al listar archivos en carpeta {folder_id}: {str(e)}", exc_info=True)
                continue
        
        return all_files

