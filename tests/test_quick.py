"""Prueba rápida de componentes básicos."""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import get_settings

try:
    settings = get_settings()
    print("✓ Configuración OK")
    print(f"  Carpetas: {settings.drive_folder_ids}")
    print(f"  Modelo: {settings.openai_model}")
    print(f"  API Key configurada: {'Sí' if settings.openai_api_key else 'No'}")
except Exception as e:
    print(f"✗ Error: {e}")

