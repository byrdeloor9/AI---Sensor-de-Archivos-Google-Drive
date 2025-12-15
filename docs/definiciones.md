# Definiciones

## Descripcion

- Un script que este iterando sobre carpetas de google drive, al encontrar un nuevo archivo (Ya sea en una carpeta nueva o en una carpeta ya existente), el script toma el archivo y envia la informacion a un agente de LLM para que extraiga informacion
  - El porque se usa un agente es porque estos archivos suelen tener formatos diferentes
  - Los archivos son tablas que contienen diferentes columnas relacionados a datos, dadas la instrucciones en el prompt el agente debe extraer la informacion correspondiente y ser cargadas en un repositorio(Por el momento simuladremos el endpoint y guardaremos todo en un documento txt que servira para este caso)

## Tecnologias

- Quiero usar python, y un agente de open AI utilizando 4.1 mini