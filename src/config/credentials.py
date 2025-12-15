"""Manejo de credenciales para Google Drive."""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

# Scope necesario para acceder a Google Drive
SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]


class CredentialsManager:
    """Gestiona las credenciales de Google Drive."""

    def __init__(self, credentials_path: str, token_path: str) -> None:
        """
        Inicializa el gestor de credenciales.
        
        Args:
            credentials_path: Ruta al archivo de credenciales JSON de Google
            token_path: Ruta donde se guardará/leerá el token de acceso
        """
        self.credentials_path = Path(credentials_path)
        self.token_path = Path(token_path)

    def get_credentials(self) -> Credentials:
        """
        Obtiene las credenciales válidas, refrescándolas si es necesario.
        
        Returns:
            Credenciales de Google autenticadas
            
        Raises:
            FileNotFoundError: Si el archivo de credenciales no existe
            ValueError: Si las credenciales no son válidas
        """
        creds: Optional[Credentials] = None
        
        # Intenta cargar el token guardado si existe
        if self.token_path.exists():
            try:
                creds = Credentials.from_authorized_user_file(
                    str(self.token_path), SCOPES
                )
            except Exception as e:
                # Si el token es inválido, continúa para obtener uno nuevo
                pass

        # Si no hay credenciales válidas, realiza el flujo OAuth
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                # Intenta refrescar las credenciales expiradas
                try:
                    creds.refresh(Request())
                except Exception:
                    # Si no se puede refrescar, continúa para obtener nuevas
                    creds = None
            
            if not creds:
                # Inicia el flujo OAuth
                if not self.credentials_path.exists():
                    raise FileNotFoundError(
                        f"Archivo de credenciales no encontrado: {self.credentials_path}"
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(self.credentials_path), SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            # Guarda las credenciales para la próxima vez
            self._save_token(creds)

        return creds

    def _save_token(self, creds: Credentials) -> None:
        """Guarda el token en el archivo especificado."""
        # Asegura que el directorio existe
        self.token_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Guarda el token
        with open(self.token_path, "w", encoding="utf-8") as token_file:
            token_file.write(creds.to_json())

    def clear_token(self) -> None:
        """Elimina el token guardado, forzando re-autenticación."""
        if self.token_path.exists():
            self.token_path.unlink()

