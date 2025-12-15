"""Script de prueba para verificar que todo funcione correctamente."""

import sys
from pathlib import Path

# Añadir el directorio raíz al path para que Python reconozca src como paquete
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Ahora podemos importar desde src como un paquete
from src.config import get_settings, CredentialsManager
from src.drive import DriveClient, DriveMonitor, FileTracker
from src.processor import FileProcessor
from src.agent import LLMAgent
from src.repository import DataRepository


def test_configuration():
    """Prueba 1: Verificar configuración"""
    print("=" * 60)
    print("PRUEBA 1: Verificando configuración...")
    print("=" * 60)
    
    try:
        settings = get_settings()
        print(f"✓ Configuración cargada correctamente")
        print(f"  - Modelo OpenAI: {settings.openai_model}")
        print(f"  - Carpetas a monitorear: {len(settings.drive_folder_ids)}")
        print(f"  - Intervalo de polling: {settings.poll_interval}s")
        return True, settings
    except Exception as e:
        print(f"✗ Error en configuración: {e}")
        return False, None


def test_google_credentials(settings):
    """Prueba 2: Verificar credenciales de Google"""
    print("\n" + "=" * 60)
    print("PRUEBA 2: Verificando credenciales de Google...")
    print("=" * 60)
    
    try:
        creds_manager = CredentialsManager(
            settings.google_credentials_path,
            settings.google_token_path
        )
        print("✓ Iniciando autenticación de Google...")
        print("  (Se abrirá el navegador si es la primera vez)")
        credentials = creds_manager.get_credentials()
        print("✓ Autenticación exitosa")
        return True, credentials
    except Exception as e:
        print(f"✗ Error en credenciales: {e}")
        return False, None


def test_drive_connection(credentials, settings):
    """Prueba 3: Verificar conexión a Google Drive"""
    print("\n" + "=" * 60)
    print("PRUEBA 3: Verificando conexión a Google Drive...")
    print("=" * 60)
    
    try:
        client = DriveClient(credentials, settings)
        print("✓ Cliente de Google Drive creado")
        
        if settings.drive_folder_ids:
            folder_id = settings.drive_folder_ids[0]
            print(f"✓ Listando archivos en carpeta: {folder_id}")
            files = client.list_files_in_folder(folder_id)
            print(f"✓ Encontrados {len(files)} archivos en la carpeta")
            
            if files:
                print("\n  Primeros 5 archivos:")
                for file in files[:5]:
                    name = file.get("name", "Unknown")
                    file_id = file.get("id", "Unknown")
                    mime_type = file.get("mimeType", "Unknown")
                    print(f"    - {name} ({file_id[:20]}...) [{mime_type}]")
            
            return True, client
        else:
            print("⚠ No hay carpetas configuradas")
            return True, client
    except Exception as e:
        print(f"✗ Error en conexión: {e}")
        import traceback
        traceback.print_exc()
        return False, None


def test_file_tracker(settings):
    """Prueba 4: Verificar file tracker"""
    print("\n" + "=" * 60)
    print("PRUEBA 4: Verificando File Tracker...")
    print("=" * 60)
    
    try:
        tracker = FileTracker(settings=settings)
        print("✓ File Tracker inicializado")
        processed = tracker.get_processed_files()
        print(f"✓ Archivos procesados: {len(processed)}")
        return True, tracker
    except Exception as e:
        print(f"✗ Error en file tracker: {e}")
        return False, None


def test_openai_connection(settings):
    """Prueba 5: Verificar conexión a OpenAI"""
    print("\n" + "=" * 60)
    print("PRUEBA 5: Verificando conexión a OpenAI...")
    print("=" * 60)
    
    try:
        agent = LLMAgent(settings=settings)
        print(f"✓ Cliente OpenAI inicializado (modelo: {settings.openai_model})")
        print("  (La conexión real se probará al procesar un archivo)")
        return True, agent
    except Exception as e:
        print(f"✗ Error en OpenAI: {e}")
        return False, None


def test_file_processor(client):
    """Prueba 6: Verificar file processor"""
    print("\n" + "=" * 60)
    print("PRUEBA 6: Verificando File Processor...")
    print("=" * 60)
    
    try:
        processor = FileProcessor(client)
        print("✓ File Processor inicializado")
        print("  - Formatos soportados: CSV, Excel (.xlsx, .xls)")
        return True, processor
    except Exception as e:
        print(f"✗ Error en file processor: {e}")
        return False, None


def test_data_repository(settings):
    """Prueba 7: Verificar data repository"""
    print("\n" + "=" * 60)
    print("PRUEBA 7: Verificando Data Repository...")
    print("=" * 60)
    
    try:
        repo = DataRepository(settings=settings)
        print(f"✓ Data Repository inicializado")
        print(f"  - Archivo de salida: {repo.get_file_path()}")
        return True, repo
    except Exception as e:
        print(f"✗ Error en data repository: {e}")
        return False, None


def main():
    """Ejecuta todas las pruebas"""
    print("\n" + "=" * 60)
    print("INICIANDO PRUEBAS DEL SISTEMA")
    print("=" * 60 + "\n")
    
    # Prueba 1: Configuración
    success, settings = test_configuration()
    if not success:
        print("\n✗ Falló la verificación de configuración. Revisa tu archivo .env")
        return
    
    # Prueba 2: Credenciales Google
    success, credentials = test_google_credentials(settings)
    if not success:
        print("\n✗ Falló la autenticación con Google")
        return
    
    # Prueba 3: Conexión Drive
    success, client = test_drive_connection(credentials, settings)
    if not success:
        print("\n✗ Falló la conexión a Google Drive")
        return
    
    # Prueba 4: File Tracker
    success, tracker = test_file_tracker(settings)
    if not success:
        print("\n✗ Falló el file tracker")
        return
    
    # Prueba 5: OpenAI
    success, agent = test_openai_connection(settings)
    if not success:
        print("\n✗ Falló la conexión a OpenAI")
        return
    
    # Prueba 6: File Processor
    success, processor = test_file_processor(client)
    if not success:
        print("\n✗ Falló el file processor")
        return
    
    # Prueba 7: Data Repository
    success, repo = test_data_repository(settings)
    if not success:
        print("\n✗ Falló el data repository")
        return
    
    # Resumen
    print("\n" + "=" * 60)
    print("✓ TODAS LAS PRUEBAS PASARON EXITOSAMENTE")
    print("=" * 60)
    print("\nEl sistema está listo para ejecutarse.")
    print("Ejecuta 'python run.py' o 'uv run run.py' para iniciar el monitoreo.\n")


if __name__ == "__main__":
    main()

