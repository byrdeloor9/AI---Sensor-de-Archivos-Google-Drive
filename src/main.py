"""Punto de entrada principal del sistema."""

import logging
import signal
import sys
import time
from pathlib import Path
from typing import Optional

from .config import Settings, get_settings, CredentialsManager
from .drive import DriveClient, DriveMonitor, FileTracker
from .processor import FileProcessor
from .agent import LLMAgent
from .repository import DataRepository


# Configuración de logging
def setup_logging(settings: Settings) -> None:
    """Configura el sistema de logging."""
    log_level = getattr(logging, settings.log_level.upper(), logging.INFO)
    
    # Crea el directorio de logs si no existe
    log_path = Path(settings.log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Configura logging
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(settings.log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout)
        ]
    )


class DriveAssistant:
    """Clase principal que orquesta todos los componentes del sistema."""

    def __init__(self, settings: Optional[Settings] = None) -> None:
        """
        Inicializa el asistente de Google Drive.
        
        Args:
            settings: Configuración del sistema (opcional)
        """
        self.settings = settings or get_settings()
        self.running = False
        
        # Inicializa componentes
        logger = logging.getLogger(__name__)
        logger.info("Inicializando componentes del sistema...")
        
        # Credenciales y cliente de Drive
        credentials_manager = CredentialsManager(
            self.settings.google_credentials_path,
            self.settings.google_token_path
        )
        credentials = credentials_manager.get_credentials()
        self.drive_client = DriveClient(credentials, self.settings)
        
        # File tracker
        self.file_tracker = FileTracker(settings=self.settings)
        
        # Monitor
        self.monitor = DriveMonitor(self.drive_client, self.file_tracker, self.settings)
        
        # File processor
        self.file_processor = FileProcessor(self.drive_client)
        
        # LLM Agent
        self.llm_agent = LLMAgent(settings=self.settings)
        
        # Data Repository
        self.data_repository = DataRepository(settings=self.settings)
        
        logger.info("Componentes inicializados correctamente")

    def process_file(self, file_info: dict) -> None:
        """
        Procesa un archivo detectado.
        
        Args:
            file_info: Diccionario con información del archivo
        """
        logger = logging.getLogger(__name__)
        file_id = file_info.get("id", "")
        file_name = file_info.get("name", "unknown")
        folder_id = file_info.get("folder_id", "")
        mime_type = file_info.get("mimeType")
        
        try:
            logger.info(f"Procesando archivo: {file_name} ({file_id})")
            
            # Verifica si el formato es soportado
            if not self.file_processor.is_supported_format(file_name, mime_type):
                logger.warning(
                    f"Formato no soportado para archivo: {file_name} "
                    f"(mime_type: {mime_type})"
                )
                # Marca como procesado aunque no se pueda procesar
                self.file_tracker.mark_as_processed(
                    file_id=file_id,
                    file_name=file_name,
                    folder_id=folder_id,
                    mime_type=mime_type,
                    modified_time=file_info.get("modifiedTime", ""),
                    status="skipped_unsupported_format"
                )
                return
            
            # Procesa el archivo
            parsed_data = self.file_processor.process_file(file_id, file_name, mime_type)
            
            # Extrae información con el agente LLM
            extracted_data = self.llm_agent.extract_information(parsed_data)
            
            # Guarda los datos extraídos
            self.data_repository.save_extracted_data(extracted_data)
            
            # Marca el archivo como procesado
            self.file_tracker.mark_as_processed(
                file_id=file_id,
                file_name=file_name,
                folder_id=folder_id,
                mime_type=mime_type,
                file_size=file_info.get("size"),
                modified_time=file_info.get("modifiedTime", ""),
                status="completed"
            )
            
            logger.info(f"Archivo procesado exitosamente: {file_name}")
            
        except Exception as e:
            logger.error(
                f"Error al procesar archivo {file_name} ({file_id}): {str(e)}",
                exc_info=True
            )
            # Marca el archivo como procesado con error
            try:
                self.file_tracker.mark_as_processed(
                    file_id=file_id,
                    file_name=file_name,
                    folder_id=folder_id,
                    mime_type=mime_type,
                    modified_time=file_info.get("modifiedTime", ""),
                    status=f"error: {str(e)[:100]}"
                )
            except Exception:
                pass

    def run_once(self) -> None:
        """Ejecuta una verificación única de archivos nuevos."""
        logger = logging.getLogger(__name__)
        logger.info("Iniciando verificación de archivos...")
        
        new_files = self.monitor.check_for_new_files()
        
        if not new_files:
            logger.info("No se encontraron archivos nuevos")
            return
        
        logger.info(f"Se encontraron {len(new_files)} archivo(s) nuevo(s)")
        
        for file_info in new_files:
            self.process_file(file_info)

    def run_continuous(self) -> None:
        """Ejecuta el monitoreo continuo."""
        logger = logging.getLogger(__name__)
        self.running = True
        
        logger.info(f"Iniciando monitoreo continuo (intervalo: {self.settings.poll_interval}s)")
        
        try:
            while self.running:
                self.run_once()
                
                if self.running:
                    logger.debug(f"Esperando {self.settings.poll_interval} segundos...")
                    time.sleep(self.settings.poll_interval)
        
        except KeyboardInterrupt:
            logger.info("Interrupción recibida, deteniendo monitoreo...")
            self.stop()
        except Exception as e:
            logger.error(f"Error en el bucle principal: {str(e)}", exc_info=True)
            raise

    def stop(self) -> None:
        """Detiene el monitoreo."""
        logger = logging.getLogger(__name__)
        logger.info("Deteniendo el sistema...")
        self.running = False


def main() -> None:
    """Función principal de entrada."""
    # Carga configuración
    settings = get_settings()
    
    # Configura logging
    setup_logging(settings)
    logger = logging.getLogger(__name__)
    
    logger.info("=== Iniciando Asistente de Google Drive ===")
    
    try:
        # Crea el asistente
        assistant = DriveAssistant(settings)
        
        # Configura manejador de señales para cierre limpio
        def signal_handler(sig: int, frame: Optional[object]) -> None:
            logger.info("Señal de interrupción recibida")
            assistant.stop()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # Inicia el monitoreo continuo
        assistant.run_continuous()
    
    except Exception as e:
        logger.error(f"Error fatal: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

