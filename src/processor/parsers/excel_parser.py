"""Parser para archivos Excel (xlsx, xls)."""

import io
from typing import Any, Dict, List, Optional

import pandas as pd


class ExcelParser:
    """Parser para archivos Excel."""

    def __init__(self, sheet_name: Optional[str] = None, header_row: int = 0) -> None:
        """
        Inicializa el parser Excel.
        
        Args:
            sheet_name: Nombre de la hoja a leer (None para la primera)
            header_row: Fila que contiene los encabezados (0-indexed)
        """
        self.sheet_name = sheet_name
        self.header_row = header_row

    def parse(self, file_content: bytes) -> Dict[str, Any]:
        """
        Parsea el contenido de un archivo Excel.
        
        Args:
            file_content: Contenido del archivo como bytes
            
        Returns:
            Diccionario con los datos parseados en formato estructurado
        """
        try:
            # Lee el archivo Excel
            excel_file = io.BytesIO(file_content)
            
            # Si no se especifica hoja, lee la primera
            df = pd.read_excel(
                excel_file,
                sheet_name=self.sheet_name or 0,
                header=self.header_row,
                engine="openpyxl"
            )

            # Convierte a formato estructurado
            result: Dict[str, Any] = {
                "format": "excel",
                "columns": df.columns.tolist(),
                "row_count": len(df),
                "data": df.to_dict(orient="records"),
                "sample": df.head(10).to_dict(orient="records")  # Primeras 10 filas como muestra
            }

            # Si no se especificó hoja, intenta obtener información de todas las hojas
            if self.sheet_name is None:
                excel_file.seek(0)
                excel_data = pd.ExcelFile(excel_file, engine="openpyxl")
                result["available_sheets"] = excel_data.sheet_names

            return result

        except Exception as e:
            raise ValueError(f"Error al parsear archivo Excel: {str(e)}")

    def get_preview(self, file_content: bytes, num_rows: int = 5) -> str:
        """
        Obtiene una vista previa del archivo Excel.
        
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

