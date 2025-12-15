"""Cliente para interactuar con la API de Google Drive."""

import io
from typing import List, Dict, Any, Optional, Set

from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from google.oauth2.credentials import Credentials

from ..config import Settings, get_settings


class DriveClient:
    """Cliente para Google Drive API."""

    def __init__(self, credentials: Credentials, settings: Optional[Settings] = None) -> None:
        """
        Inicializa el cliente de Google Drive.
        
        Args:
            credentials: Credenciales de Google autenticadas
            settings: Configuración del sistema (opcional)
        """
        self.credentials = credentials
        self.settings = settings or get_settings()
        self.service = build("drive", "v3", credentials=credentials)

    def list_files_in_folder(self, folder_id: str, recursive: bool = True) -> List[Dict[str, Any]]:
        """
        Lista todos los archivos en una carpeta de Google Drive.
        
        Args:
            folder_id: ID de la carpeta en Google Drive
            recursive: Si es True, busca también en subcarpetas
            
        Returns:
            Lista de diccionarios con información de los archivos
        """
        all_files: List[Dict[str, Any]] = []
        folders_to_process: List[str] = [folder_id]
        processed_folders: Set[str] = set()
        
        while folders_to_process:
            current_folder_id = folders_to_process.pop(0)
            
            # Evita procesar la misma carpeta dos veces
            if current_folder_id in processed_folders:
                continue
            processed_folders.add(current_folder_id)
            
            files: List[Dict[str, Any]] = []
            page_token: Optional[str] = None

            while True:
                try:
                    # Consulta archivos en la carpeta
                    query = f"'{current_folder_id}' in parents and trashed=false"
                    results = (
                        self.service.files()
                        .list(
                            q=query,
                            pageSize=100,
                            fields="nextPageToken, files(id, name, mimeType, modifiedTime, createdTime, size, parents)",
                            pageToken=page_token,
                        )
                        .execute()
                    )

                    items = results.get("files", [])
                    
                    # Separa archivos y carpetas
                    for item in items:
                        mime_type = item.get("mimeType", "")
                        # Ignora carpetas si no es recursivo
                        if mime_type == "application/vnd.google-apps.folder":
                            if recursive:
                                # Agrega la subcarpeta a la lista para procesar
                                folders_to_process.append(item.get("id", ""))
                        else:
                            # Es un archivo, agrégalo
                            item["folder_id"] = current_folder_id
                            files.append(item)

                    page_token = results.get("nextPageToken")
                    if not page_token:
                        break

                except Exception as e:
                    raise RuntimeError(f"Error al listar archivos en carpeta {current_folder_id}: {str(e)}")
            
            all_files.extend(files)

        return all_files

    def download_file(self, file_id: str, mime_type: Optional[str] = None) -> bytes:
        """
        Descarga un archivo de Google Drive.
        
        Args:
            file_id: ID del archivo en Google Drive
            mime_type: Tipo MIME del archivo. Si es un Google Sheet/Doc, se exporta a formato compatible
            
        Returns:
            Contenido del archivo como bytes
        """
        try:
            # Si es un Google Sheet, exportarlo como Excel
            if mime_type == "application/vnd.google-apps.spreadsheet":
                request = self.service.files().export_media(
                    fileId=file_id,
                    mimeType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            else:
                # Descarga normal
                request = self.service.files().get_media(fileId=file_id)
            
            file_content = io.BytesIO()
            downloader = MediaIoBaseDownload(file_content, request)

            done = False
            while not done:
                status, done = downloader.next_chunk()
            
            return file_content.getvalue()

        except Exception as e:
            raise RuntimeError(f"Error al descargar archivo {file_id}: {str(e)}")

    def get_file_metadata(self, file_id: str) -> Dict[str, Any]:
        """
        Obtiene metadatos de un archivo.
        
        Args:
            file_id: ID del archivo en Google Drive
            
        Returns:
            Diccionario con metadatos del archivo
        """
        try:
            file_metadata = (
                self.service.files()
                .get(fileId=file_id, fields="id, name, mimeType, modifiedTime, createdTime, size")
                .execute()
            )
            return file_metadata
        except Exception as e:
            raise RuntimeError(f"Error al obtener metadatos del archivo {file_id}: {str(e)}")

    def is_file_modified(self, file_id: str, last_modified: str) -> bool:
        """
        Verifica si un archivo ha sido modificado desde una fecha.
        
        Args:
            file_id: ID del archivo
            last_modified: Fecha de última modificación conocida (ISO format)
            
        Returns:
            True si el archivo fue modificado, False en caso contrario
        """
        try:
            metadata = self.get_file_metadata(file_id)
            current_modified = metadata.get("modifiedTime", "")
            return current_modified > last_modified
        except Exception:
            # Si hay error, asumimos que fue modificado para reprocesar
            return True

