"""Tracking de archivos procesados usando SQLite."""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List

from ..config import Settings, get_settings


class FileTracker:
    """Gestiona el tracking de archivos procesados usando SQLite."""

    def __init__(self, db_path: Optional[str] = None, settings: Optional[Settings] = None) -> None:
        """
        Inicializa el tracker de archivos.
        
        Args:
            db_path: Ruta a la base de datos SQLite (opcional)
            settings: Configuración del sistema (opcional)
        """
        self.settings = settings or get_settings()
        if db_path is None:
            db_path = str(Path(self.settings.log_file).parent / "processed_files.db")
        
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_database()

    def _init_database(self) -> None:
        """Inicializa la base de datos si no existe."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS processed_files (
                    file_id TEXT PRIMARY KEY,
                    file_name TEXT NOT NULL,
                    folder_id TEXT NOT NULL,
                    mime_type TEXT,
                    file_size TEXT,
                    modified_time TEXT NOT NULL,
                    processed_at TEXT NOT NULL,
                    status TEXT DEFAULT 'completed'
                )
            """)
            conn.commit()

    def is_processed(self, file_id: str) -> bool:
        """
        Verifica si un archivo ya fue procesado.
        
        Args:
            file_id: ID del archivo en Google Drive
            
        Returns:
            True si el archivo ya fue procesado, False en caso contrario
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT file_id FROM processed_files WHERE file_id = ?",
                (file_id,)
            )
            return cursor.fetchone() is not None

    def mark_as_processed(
        self,
        file_id: str,
        file_name: str,
        folder_id: str,
        mime_type: Optional[str] = None,
        file_size: Optional[str] = None,
        modified_time: str = "",
        status: str = "completed"
    ) -> None:
        """
        Marca un archivo como procesado.
        
        Args:
            file_id: ID del archivo
            file_name: Nombre del archivo
            folder_id: ID de la carpeta
            mime_type: Tipo MIME del archivo
            file_size: Tamaño del archivo
            modified_time: Fecha de última modificación (ISO format)
            status: Estado del procesamiento
        """
        processed_at = datetime.utcnow().isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO processed_files
                (file_id, file_name, folder_id, mime_type, file_size, modified_time, processed_at, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (file_id, file_name, folder_id, mime_type, file_size, modified_time, processed_at, status))
            conn.commit()

    def get_file_info(self, file_id: str) -> Optional[Dict[str, Any]]:
        """
        Obtiene información de un archivo procesado.
        
        Args:
            file_id: ID del archivo
            
        Returns:
            Diccionario con información del archivo o None si no existe
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM processed_files WHERE file_id = ?",
                (file_id,)
            )
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None

    def get_processed_files(self, folder_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Obtiene lista de archivos procesados.
        
        Args:
            folder_id: ID de la carpeta para filtrar (opcional)
            
        Returns:
            Lista de diccionarios con información de archivos procesados
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            if folder_id:
                cursor = conn.execute(
                    "SELECT * FROM processed_files WHERE folder_id = ? ORDER BY processed_at DESC",
                    (folder_id,)
                )
            else:
                cursor = conn.execute(
                    "SELECT * FROM processed_files ORDER BY processed_at DESC"
                )
            return [dict(row) for row in cursor.fetchall()]

    def update_file_status(self, file_id: str, status: str) -> None:
        """
        Actualiza el estado de procesamiento de un archivo.
        
        Args:
            file_id: ID del archivo
            status: Nuevo estado
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "UPDATE processed_files SET status = ? WHERE file_id = ?",
                (status, file_id)
            )
            conn.commit()

    def remove_file(self, file_id: str) -> None:
        """
        Elimina un archivo del tracking.
        
        Args:
            file_id: ID del archivo a eliminar
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "DELETE FROM processed_files WHERE file_id = ?",
                (file_id,)
            )
            conn.commit()

