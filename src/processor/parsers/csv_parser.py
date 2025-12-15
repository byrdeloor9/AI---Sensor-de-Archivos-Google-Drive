"""Parser para archivos CSV."""

import io
from typing import Any, Dict, List, Optional

import pandas as pd


class CSVParser:
    """Parser para archivos CSV."""

    def __init__(self, encoding: str = "utf-8", delimiter: Optional[str] = None) -> None:
        """
        Inicializa el parser CSV.
        
        Args:
            encoding: Codificación del archivo (default: utf-8)
            delimiter: Delimitador del CSV (default: auto-detectado)
        """
        self.encoding = encoding
        self.delimiter = delimiter

    def parse(self, file_content: bytes) -> Dict[str, Any]:
        """
        Parsea el contenido de un archivo CSV.
        
        Args:
            file_content: Contenido del archivo como bytes
            
        Returns:
            Diccionario con los datos parseados en formato estructurado
        """
        try:
            # Intenta diferentes encodings si utf-8 falla
            content_str: Optional[str] = None
            for enc in [self.encoding, "utf-8", "latin-1", "iso-8859-1"]:
                try:
                    content_str = file_content.decode(enc)
                    break
                except UnicodeDecodeError:
                    continue
            
            if content_str is None:
                raise ValueError("No se pudo decodificar el archivo con ningún encoding conocido")

            # Lee el CSV con pandas
            df = pd.read_csv(
                io.StringIO(content_str),
                delimiter=self.delimiter,
                encoding=enc
            )

            # Convierte a formato estructurado
            return {
                "format": "csv",
                "columns": df.columns.tolist(),
                "row_count": len(df),
                "data": df.to_dict(orient="records"),
                "sample": df.head(10).to_dict(orient="records")  # Primeras 10 filas como muestra
            }

        except Exception as e:
            raise ValueError(f"Error al parsear archivo CSV: {str(e)}")

    def get_preview(self, file_content: bytes, num_rows: int = 5) -> str:
        """
        Obtiene una vista previa del archivo CSV.
        
        Args:
            file_content: Contenido del archivo como bytes
            num_rows: Número de filas a mostrar
            
        Returns:
            String con vista previa del archivo
        """
        try:
            parsed = self.parse(file_content)
            df = pd.DataFrame(parsed["data"])
            return df.head(num_rows).to_string()
        except Exception:
            return "No se pudo generar la vista previa"

