"""Configuración del sistema usando variables de entorno."""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import List

from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()


@dataclass
class Settings:
    """Configuración principal del sistema."""

    # Google Drive Configuration
    google_credentials_path: str
    google_token_path: str
    
    # OpenAI Configuration
    openai_api_key: str
    openai_model: str
    
    # Drive Monitoring Configuration
    drive_folder_ids: List[str]
    poll_interval: int
    
    # Data Repository Configuration
    output_file_path: str
    
    # Logging Configuration
    log_level: str
    log_file: str

    @classmethod
    def from_env(cls) -> "Settings":
        """Crea una instancia de Settings desde variables de entorno."""
        return cls(
            google_credentials_path=os.getenv(
                "GOOGLE_CREDENTIALS_PATH", 
                "credentials/google-credentials.json"
            ),
            google_token_path=os.getenv(
                "GOOGLE_TOKEN_PATH",
                "credentials/token.json"
            ),
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            drive_folder_ids=cls._parse_folder_ids(
                os.getenv("DRIVE_FOLDER_IDS", "")
            ),
            poll_interval=cls._parse_poll_interval(os.getenv("POLL_INTERVAL", "10")),
            output_file_path=os.getenv(
                "OUTPUT_FILE_PATH",
                "data/output/extracted_data.txt"
            ),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            log_file=os.getenv("LOG_FILE", "logs/app.log"),
        )

    @staticmethod
    def _parse_folder_ids(folder_ids_str: str) -> List[str]:
        """Parsea una cadena de IDs de carpetas separados por coma."""
        if not folder_ids_str:
            return []
        return [folder_id.strip() for folder_id in folder_ids_str.split(",") if folder_id.strip()]

    @staticmethod
    def _parse_poll_interval(interval_str: str) -> int:
        """
        Parsea el intervalo de polling desde una cadena a entero.
        
        Args:
            interval_str: String con el intervalo en segundos
            
        Returns:
            Entero con el intervalo en segundos
            
        Raises:
            ValueError: Si el valor no es un entero válido
        """
        try:
            interval = int(interval_str)
            if interval <= 0:
                raise ValueError(f"POLL_INTERVAL debe ser mayor que 0, se recibió: {interval}")
            return interval
        except ValueError as e:
            if "invalid literal" in str(e).lower():
                raise ValueError(
                    f"POLL_INTERVAL debe ser un número entero válido, se recibió: '{interval_str}'"
                ) from e
            raise

    def validate(self) -> None:
        """Valida que las configuraciones requeridas estén presentes."""
        errors: List[str] = []
        
        if not self.openai_api_key:
            errors.append("OPENAI_API_KEY no está configurada")
        
        if not Path(self.google_credentials_path).exists():
            errors.append(f"Archivo de credenciales no encontrado: {self.google_credentials_path}")
        
        if not self.drive_folder_ids:
            errors.append("No se han configurado IDs de carpetas en DRIVE_FOLDER_IDS")
        
        if errors:
            raise ValueError(f"Errores de configuración: {', '.join(errors)}")


# Instancia global de configuración
_settings: Settings | None = None


def get_settings() -> Settings:
    """Obtiene la instancia global de configuración."""
    global _settings
    if _settings is None:
        _settings = Settings.from_env()
        _settings.validate()
    return _settings

