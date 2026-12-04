
# Dashboard interactivo de rotación de empleados IBM HR

## 1. Descripción del proyecto

Este proyecto presenta un dashboard interactivo desarrollado en Python mediante la biblioteca Streamlit. Su propósito es comunicar los resultados del análisis exploratorio de datos del conjunto IBM HR Analytics Employee Attrition and Performance.

El análisis permite explorar diferentes características de los empleados y observar su relación con la permanencia o retiro de la organización.

## 2. Objetivo

Desarrollar una herramienta interactiva que facilite la consulta y comprensión de los principales resultados del análisis de rotación de empleados mediante filtros, indicadores estadísticos y visualizaciones.

## 3. Herramientas utilizadas

- Python 3.11.9
- Streamlit
- Pandas
- NumPy
- Matplotlib
- Seaborn
- SciPy
- GitHub

## 4. Archivos del proyecto

- `app.py`: código fuente del dashboard.
- `requirements.txt`: dependencias necesarias para ejecutar la aplicación.
- `WA_Fn-UseC_-HR-Employee-Attrition.csv`: conjunto de datos utilizado.

## 5. Características del dashboard

- Filtro por departamento.
- Filtro por realización de horas extra.
- Filtro por ingreso mensual.
- Indicadores estadísticos del grupo seleccionado.
- Tabla interactiva de empleados.
- Visualizaciones sobre permanencia y retiro.
- Análisis de la relación entre antigüedad e ingreso mensual.
- Comparación de la rotación según la realización de horas extra.

## 6. Hallazgos principales

1. El conjunto de datos contiene 1.470 registros de empleados.
2. El ingreso mensual promedio observado en el conjunto completo es de aproximadamente 6.502,93.
3. La desviación estándar del ingreso mensual es de aproximadamente 4.707,96.
4. Las visualizaciones permiten comparar la permanencia y el retiro de empleados según diferentes características laborales.
5. El dashboard facilita explorar los resultados mediante filtros interactivos.

## 7. Ejecución del proyecto

Para ejecutar el dashboard localmente:

```bash
pip install -r requirements.txt
```

Luego:

```bash
python -m streamlit run app.py
```

## 8. Autor

Juan Luis Acosta Pérez  
Grupo 1  
Universidad Nacional Abierta y a Distancia - UNAD

## 9. Fecha

Diciembre de 2026
