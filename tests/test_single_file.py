"""Prueba procesar un archivo específico."""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import get_settings, CredentialsManager
from src.drive import DriveClient, FileTracker
from src.processor import FileProcessor
from src.agent import LLMAgent
from src.repository import DataRepository

# ========================================
# CONFIGURACIÓN: Edita estos valores
# ========================================
# Reemplaza con el ID real de un archivo de tu Drive
FILE_ID = "tu-file-id-aqui"  # Cambia esto por el ID del archivo
FILE_NAME = "test.csv"  # Cambia esto por el nombre del archivo
# ========================================


def main():
    print("=" * 60)
    print("PRUEBA DE PROCESAMIENTO DE ARCHIVO ÚNICO")
    print("=" * 60 + "\n")
    
    if FILE_ID == "tu-file-id-aqui":
        print("⚠ ADVERTENCIA: Debes configurar FILE_ID y FILE_NAME en este script")
        print("   Abre tests/test_single_file.py y edita las variables al inicio del archivo\n")
        return
    
    try:
        # Cargar configuración
        print("1. Cargando configuración...")
        settings = get_settings()
        print("   ✓ Configuración cargada")
        
        # Autenticar con Google
        print("\n2. Autenticando con Google...")
        creds_manager = CredentialsManager(
            settings.google_credentials_path,
            settings.google_token_path
        )
        credentials = creds_manager.get_credentials()
        print("   ✓ Autenticación exitosa")
        
        # Crear cliente de Drive
        print("\n3. Creando cliente de Google Drive...")
        client = DriveClient(credentials, settings)
        print("   ✓ Cliente creado")
        
        # Verificar que el archivo existe
        print(f"\n4. Verificando archivo: {FILE_NAME} ({FILE_ID[:20]}...)")
        try:
            metadata = client.get_file_metadata(FILE_ID)
            print(f"   ✓ Archivo encontrado: {metadata.get('name', 'Unknown')}")
        except Exception as e:
            print(f"   ✗ Error al verificar archivo: {e}")
            return
        
        # Crear componentes
        print("\n5. Inicializando componentes...")
        processor = FileProcessor(client)
        agent = LLMAgent(settings=settings)
        repo = DataRepository(settings=settings)
        tracker = FileTracker(settings=settings)
        print("   ✓ Componentes inicializados")
        
        # Verificar formato soportado
        print(f"\n6. Verificando formato del archivo...")
        mime_type = metadata.get("mimeType")
        if not processor.is_supported_format(FILE_NAME, mime_type):
            print(f"   ✗ Formato no soportado: {mime_type}")
            print("   Formatos soportados: CSV, Excel (.xlsx, .xls)")
            return
        print("   ✓ Formato soportado")
        
        # Procesar archivo
        print(f"\n7. Procesando archivo...")
        parsed_data = processor.process_file(FILE_ID, FILE_NAME, mime_type)
        print(f"   ✓ Archivo parseado: {parsed_data.get('row_count', 0)} filas")
        
        # Extraer información con LLM
        print(f"\n8. Extrayendo información con LLM...")
        print(f"   (Esto puede tomar unos momentos...)")
        extracted_data = agent.extract_information(parsed_data)
        print(f"   ✓ Información extraída")
        
        # Guardar resultados
        print(f"\n9. Guardando resultados...")
        repo.save_extracted_data(extracted_data)
        print(f"   ✓ Resultados guardados en: {repo.get_file_path()}")
        
        # Marcar como procesado
        print(f"\n10. Registrando archivo como procesado...")
        tracker.mark_as_processed(
            file_id=FILE_ID,
            file_name=FILE_NAME,
            folder_id="",  # No sabemos el folder_id en esta prueba
            mime_type=mime_type,
            file_size=metadata.get("size"),
            modified_time=metadata.get("modifiedTime", ""),
            status="completed"
        )
        print("   ✓ Archivo registrado")
        
        # Resumen
        print("\n" + "=" * 60)
        print("✓ PROCESAMIENTO COMPLETADO EXITOSAMENTE")
        print("=" * 60)
        print(f"\nResultados guardados en: {repo.get_file_path()}")
        print("Revisa el archivo para ver los datos extraídos.\n")
        
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

