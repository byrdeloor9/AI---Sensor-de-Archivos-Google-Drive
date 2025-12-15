# Asistente de Google Drive

Sistema automatizado para monitorear carpetas de Google Drive, procesar archivos (CSV, Excel) y extraer información estructurada usando inteligencia artificial (OpenAI).

## 📋 Tabla de Contenidos

- [Características](#características)
- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Configuración](#configuración)
  - [1. Obtener Credenciales de Google Drive](#1-obtener-credenciales-de-google-drive)
  - [2. Obtener API Key de OpenAI](#2-obtener-api-key-de-openai)
  - [3. Configurar Variables de Entorno](#3-configurar-variables-de-entorno)
  - [4. Obtener IDs de Carpetas de Google Drive](#4-obtener-ids-de-carpetas-de-google-drive)
  - [5. Configurar Tiempo de Sensado](#5-configurar-tiempo-de-sensado)
  - [6. Configurar Prompts](#6-configurar-prompts)
- [Uso](#uso)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [Solución de Problemas](#solución-de-problemas)

## ✨ Características

- 🔄 Monitoreo automático de carpetas en Google Drive
- 📊 Procesamiento de archivos CSV y Excel (.xlsx, .xls)
- 🤖 Extracción inteligente de información usando OpenAI
- 📝 Registro de archivos procesados para evitar duplicados
- 🔍 Detección de archivos nuevos y modificados
- 📁 Soporte para múltiples carpetas y búsqueda recursiva

## 📦 Requisitos

- Python 3.10 o superior
- Cuenta de Google con acceso a Google Drive
- Cuenta de OpenAI con API Key
- `uv` (recomendado) o `pip` para gestión de dependencias

## 🚀 Instalación

1. **Clonar o descargar el proyecto**

2. **Instalar dependencias usando `uv` (recomendado):**
   ```bash
   uv sync
   ```

   O usando `pip`:
   ```bash
   pip install -r requirements.txt
   ```

## ⚙️ Configuración

### 1. Obtener Credenciales de Google Drive

#### Paso 1: Crear un Proyecto en Google Cloud Console

1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Crea un nuevo proyecto o selecciona uno existente
3. Asegúrate de que la facturación esté habilitada (aunque el uso básico es gratuito)

#### Paso 2: Habilitar la API de Google Drive

1. En el menú lateral, ve a **APIs y Servicios** > **Biblioteca**
2. Busca "Google Drive API"
3. Haz clic en **Habilitar**

#### Paso 3: Crear Credenciales OAuth 2.0

1. Ve a **APIs y Servicios** > **Credenciales**
2. Haz clic en **+ CREAR CREDENCIALES** > **ID de cliente de OAuth**
3. Si es la primera vez, configura la pantalla de consentimiento de OAuth:
   - Tipo de usuario: **Externo**
   - Información de la aplicación: completa nombre, email de soporte
   - Ámbitos: Agrega `https://www.googleapis.com/auth/drive.readonly`
   - Usuarios de prueba: Agrega tu email de Google
   - Guarda y continúa

4. Configura la aplicación OAuth:
   - Tipo de aplicación: **Aplicación de escritorio**
   - Nombre: "Asistente de Google Drive" (o el que prefieras)
   - Haz clic en **Crear**

5. **Descarga el archivo JSON:**
   - Se descargará un archivo JSON con las credenciales
   - Este archivo contiene `client_id`, `client_secret`, etc.

#### Paso 4: Colocar las Credenciales

1. **Crea la carpeta `credentials` en la raíz del proyecto** (si no existe):
   ```bash
   mkdir credentials
   ```

2. **Copia el archivo JSON descargado** a la carpeta `credentials/`
3. **Renómbralo a `google-credentials.json`**

   La estructura debería quedar así:
   ```
   proyecto/
   └── credentials/
       └── google-credentials.json
   ```

#### Paso 5: Permisos Necesarios

El sistema requiere el siguiente permiso (scope):
- `https://www.googleapis.com/auth/drive.readonly` - Lectura de archivos en Google Drive

Este permiso se solicita automáticamente la primera vez que ejecutes el sistema.

### 2. Obtener API Key de OpenAI

#### Paso 1: Crear una Cuenta en OpenAI

1. Ve a [OpenAI Platform](https://platform.openai.com/)
2. Crea una cuenta o inicia sesión

#### Paso 2: Generar una API Key

1. Ve a [API Keys](https://platform.openai.com/api-keys)
2. Haz clic en **+ Create new secret key**
3. Asigna un nombre a la clave (opcional, ej: "Asistente Google Drive")
4. **Copia la API Key inmediatamente** - solo se muestra una vez
5. Guarda la clave de forma segura

⚠️ **Importante:** La API Key tiene un costo asociado según el uso. Revisa los [precios de OpenAI](https://openai.com/pricing) antes de usar el sistema.

#### Paso 3: Configurar la API Key

La API Key se configurará en el archivo `.env` (ver sección siguiente).

### 3. Configurar Variables de Entorno

Crea un archivo `.env` en la raíz del proyecto con el siguiente contenido:

```env
# Google Drive Configuration
GOOGLE_CREDENTIALS_PATH=credentials/google-credentials.json
GOOGLE_TOKEN_PATH=credentials/token.json

# OpenAI Configuration
OPENAI_API_KEY=sk-tu-api-key-aqui
OPENAI_MODEL=gpt-4o-mini

# Drive Monitoring Configuration
DRIVE_FOLDER_IDS=id-carpeta-1,id-carpeta-2
POLL_INTERVAL=10

# Data Repository Configuration
OUTPUT_FILE_PATH=data/output/extracted_data.txt

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
```

#### Descripción de Variables:

- **GOOGLE_CREDENTIALS_PATH**: Ruta al archivo JSON de credenciales de Google (relativa a la raíz del proyecto)
- **GOOGLE_TOKEN_PATH**: Ruta donde se guardará el token de autenticación (se genera automáticamente)
- **OPENAI_API_KEY**: Tu API Key de OpenAI (obtenida en el paso anterior)
- **OPENAI_MODEL**: Modelo de OpenAI a usar (por defecto: `gpt-4o-mini`, también puedes usar `gpt-4`, `gpt-3.5-turbo`, etc.)
- **DRIVE_FOLDER_IDS**: IDs de las carpetas a monitorear, separadas por comas (ver sección siguiente)
- **POLL_INTERVAL**: Intervalo de tiempo en segundos entre verificaciones (ver sección siguiente)
- **OUTPUT_FILE_PATH**: Ruta donde se guardarán los datos extraídos
- **LOG_LEVEL**: Nivel de logging (`DEBUG`, `INFO`, `WARNING`, `ERROR`)
- **LOG_FILE**: Ruta del archivo de log

### 4. Obtener IDs de Carpetas de Google Drive

El sistema necesita los IDs de las carpetas que quieres monitorear. Hay varias formas de obtenerlos:

#### Método 1: Desde la URL de Google Drive

1. Abre Google Drive en tu navegador
2. Navega a la carpeta que quieres monitorear
3. Abre la carpeta (haz doble clic)
4. Mira la URL en la barra de direcciones:
   ```
   https://drive.google.com/drive/folders/1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p
   ```
   El ID es la parte después de `/folders/`: `1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p`

#### Método 2: Desde las Propiedades de la Carpeta

1. Haz clic derecho en la carpeta en Google Drive
2. Selecciona **Obtener vínculo** o **Compartir**
3. El ID aparece en el vínculo compartido

#### Método 3: Usando el Script de Prueba

Puedes usar el script de prueba del sistema que lista los archivos de una carpeta y muestra información útil.

#### Configurar Múltiples Carpetas

Para monitorear múltiples carpetas, separa los IDs por comas en `DRIVE_FOLDER_IDS`:

```env
DRIVE_FOLDER_IDS=1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p,2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q
```

### 5. Configurar Tiempo de Sensado

El tiempo de sensado (intervalo entre verificaciones) se configura mediante la variable `POLL_INTERVAL` en el archivo `.env`.

#### Ubicación de la Configuración

Edita el archivo `.env` y modifica la variable `POLL_INTERVAL`:

```env
POLL_INTERVAL=10
```

El valor está en **segundos**. Ejemplos:

- `POLL_INTERVAL=5` - Verifica cada 5 segundos (muy frecuente, puede consumir más recursos)
- `POLL_INTERVAL=10` - Verifica cada 10 segundos (recomendado para uso general)
- `POLL_INTERVAL=30` - Verifica cada 30 segundos
- `POLL_INTERVAL=60` - Verifica cada 60 segundos (1 minuto)
- `POLL_INTERVAL=300` - Verifica cada 300 segundos (5 minutos)

#### Consideraciones

- **Intervalos muy cortos (< 5 segundos)**: Pueden generar muchas solicitudes a las APIs y aumentar costos
- **Intervalos muy largos (> 300 segundos)**: Pueden hacer que el sistema tarde más en detectar archivos nuevos
- **Recomendación**: Empieza con 10-30 segundos y ajusta según tus necesidades

### 6. Configurar Prompts

Los prompts determinan cómo el sistema extrae información de los archivos. Puedes personalizarlos según tus necesidades.

#### Ubicación de los Prompts

Los prompts se encuentran en: `src/agent/prompts.py`

#### Función Principal: `get_extraction_prompt()`

Esta función genera el prompt que se envía a OpenAI. Puedes modificarla para cambiar:

- Las instrucciones de extracción
- El formato de respuesta esperado
- Los campos que se deben extraer
- El estilo de análisis

#### Ejemplo de Personalización

```python
def get_extraction_prompt(file_data: Dict[str, Any]) -> str:
    file_name = file_data.get("file_name", "archivo")
    columns = file_data.get("columns", [])
    
    prompt = f"""Eres un asistente experto en extraer información de facturas.

Analiza el siguiente archivo y extrae:
- Número de factura
- Fecha de emisión
- Cliente
- Monto total
- Estado de pago

Archivo: {file_name}
Columnas: {', '.join(columns)}

Responde con un JSON válido con esta estructura:
{{
    "extracted_data": [
        {{
            "numero_factura": "...",
            "fecha": "...",
            "cliente": "...",
            "monto": "...",
            "estado": "..."
        }}
    ]
}}
"""
    return prompt
```

#### Función Alternativa: `get_simple_extraction_prompt()`

Si necesitas un prompt más simple, puedes usar esta función o crear una nueva.

#### Cambiar el Prompt Usado

Para cambiar qué prompt se usa, edita `src/agent/llm_agent.py`:

```python
from .prompts import get_extraction_prompt, get_simple_extraction_prompt

# En el método extract_information():
prompt = get_extraction_prompt(file_data)  # Cambia esta línea
# O usa:
prompt = get_simple_extraction_prompt(file_data)
```

#### Parámetros del Modelo

También puedes ajustar los parámetros del modelo en `src/agent/llm_agent.py`:

```python
response = self.client.chat.completions.create(
    model=self.model,
    messages=[...],
    temperature=0.1,  # Ajusta la creatividad (0.0-2.0)
    response_format={"type": "json_object"}
)
```

- **temperature**: Controla la aleatoriedad (0.0 = determinista, 2.0 = muy creativo)
- **model**: El modelo a usar (configurado en `.env`)

## 🎯 Uso

### Ejecutar el Sistema

Una vez configurado todo, ejecuta el sistema:

```bash
# Usando uv
uv run run.py

# O usando python directamente
python run.py
```

El sistema:
1. Se autenticará con Google Drive (abrirá el navegador la primera vez)
2. Comenzará a monitorear las carpetas configuradas
3. Procesará archivos nuevos automáticamente
4. Guardará los resultados en `data/output/extracted_data.txt`

### Ejecutar Pruebas

Para verificar que todo está configurado correctamente:

```bash
# Prueba rápida de configuración
python tests/test_quick.py

# Prueba completa del sistema
python tests/test_system.py

# Probar procesamiento de un archivo específico
python tests/test_single_file.py
```

## 📁 Estructura del Proyecto

```
proyecto/
├── credentials/              # Credenciales de Google (no versionar)
│   ├── google-credentials.json
│   └── token.json           # Generado automáticamente
├── data/
│   ├── output/              # Datos extraídos
│   └── processed/           # Archivos procesados
├── docs/                    # Documentación adicional
├── logs/                    # Archivos de log
├── src/                     # Código fuente
│   ├── agent/              # Agente LLM
│   │   ├── llm_agent.py
│   │   └── prompts.py      # Configuración de prompts
│   ├── config/             # Configuración
│   │   ├── credentials.py
│   │   └── settings.py
│   ├── drive/              # Cliente de Google Drive
│   │   ├── client.py
│   │   ├── file_tracker.py
│   │   └── monitor.py
│   ├── processor/          # Procesamiento de archivos
│   │   ├── file_processor.py
│   │   └── parsers/
│   └── repository/         # Almacenamiento de datos
│       └── data_repository.py
├── tests/                  # Scripts de prueba
│   ├── test_quick.py
│   ├── test_single_file.py
│   └── test_system.py
├── .env                    # Variables de entorno (no versionar)
├── .env.example           # Ejemplo de configuración
├── pyproject.toml         # Configuración del proyecto
├── requirements.txt       # Dependencias
├── README.md             # Este archivo
└── run.py                # Punto de entrada
```

## 🔧 Solución de Problemas

### Error: "Archivo de credenciales no encontrado"

- Verifica que el archivo `google-credentials.json` esté en `credentials/`
- Verifica que la ruta en `.env` sea correcta: `GOOGLE_CREDENTIALS_PATH=credentials/google-credentials.json`

### Error: "API Key de OpenAI no configurada"

- Verifica que `OPENAI_API_KEY` esté configurada en `.env`
- Asegúrate de que la API Key sea válida y tenga créditos disponibles

### Error: "No se han configurado IDs de carpetas"

- Verifica que `DRIVE_FOLDER_IDS` tenga al menos un ID de carpeta válido
- Los IDs deben estar separados por comas sin espacios adicionales

### Error de Autenticación con Google

- Elimina el archivo `credentials/token.json` y vuelve a ejecutar
- Verifica que las credenciales OAuth estén configuradas correctamente
- Asegúrate de que el scope `drive.readonly` esté habilitado

### El sistema no detecta archivos nuevos

- Verifica que los IDs de carpetas sean correctos
- Revisa los logs en `logs/app.log`
- Asegúrate de que los archivos no hayan sido procesados previamente (revisa `logs/processed_files.db`)

### Error al procesar archivos

- Verifica que los archivos sean CSV o Excel (.xlsx, .xls)
- Revisa que el formato del archivo sea válido
- Consulta los logs para más detalles

## 📝 Notas Adicionales

- El sistema mantiene un registro de archivos procesados en `logs/processed_files.db`
- Los archivos modificados se vuelven a procesar automáticamente
- El sistema soporta búsqueda recursiva en subcarpetas
- Los logs se guardan en `logs/app.log` con el nivel configurado

## 📄 Licencia

Este proyecto es de uso personal/privado.

