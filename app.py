import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from pathlib import Path

st.set_page_config(
    page_title="Análisis de rotación de empleados IBM",
    page_icon="📊",
    layout="wide"
)

st.title("Dashboard de análisis de rotación de empleados")
st.markdown(
    "Análisis exploratorio del conjunto de datos **IBM HR Analytics Employee Attrition "
    "and Performance**, desarrollado para comunicar los principales resultados de la Tarea 4."
)

@st.cache_data
def cargar_datos():
    posibles = [
        Path("WA_Fn-UseC_-HR-Employee-Attrition.csv"),
        Path("IBM-HR-Analytics-Employee-Attrition-and-Performance.csv"),
        Path("IBM-HR-Analytics-Employee-Attrition-and-Performance.txt"),
    ]
    archivo = next((p for p in posibles if p.exists()), None)
    if archivo is None:
        archivos = list(Path(".").glob("*.csv")) + list(Path(".").glob("*.txt"))
        if not archivos:
            raise FileNotFoundError(
                "No se encontró el archivo de datos. Coloca el CSV en la misma carpeta que app.py."
            )
        archivo = archivos[0]

    # El archivo mostrado en la guía usa comas como separador.
    try:
        datos = pd.read_csv(archivo)
    except UnicodeDecodeError:
        datos = pd.read_csv(archivo, encoding="latin-1")

    datos.columns = datos.columns.str.strip()
    return datos, archivo.name

try:
    df, nombre_archivo = cargar_datos()
except Exception as error:
    st.error(f"No fue posible cargar el conjunto de datos: {error}")
    st.info("Verifica que el archivo CSV esté en la misma carpeta que app.py.")
    st.stop()

columnas_requeridas = [
    "Attrition", "Department", "OverTime", "MonthlyIncome",
    "YearsAtCompany", "Age"
]
faltantes = [col for col in columnas_requeridas if col not in df.columns]
if faltantes:
    st.error(
        "El archivo no contiene todas las columnas necesarias para este dashboard: "
        + ", ".join(faltantes)
    )
    st.stop()

for col in ["MonthlyIncome", "YearsAtCompany", "Age"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

st.caption(f"Archivo cargado: {nombre_archivo} | Registros: {len(df):,} | Variables: {df.shape[1]}")

# Filtros
st.sidebar.header("Filtros del análisis")
departamentos = sorted(df["Department"].dropna().astype(str).unique())
departamentos_sel = st.sidebar.multiselect(
    "Departamento",
    options=departamentos,
    default=departamentos
)

horas_extra = sorted(df["OverTime"].dropna().astype(str).unique())
horas_sel = st.sidebar.multiselect(
    "¿Realiza horas extra?",
    options=horas_extra,
    default=horas_extra
)

min_ingreso = int(df["MonthlyIncome"].min())
max_ingreso = int(df["MonthlyIncome"].max())
rango_ingreso = st.sidebar.slider(
    "Ingreso mensual",
    min_value=min_ingreso,
    max_value=max_ingreso,
    value=(min_ingreso, max_ingreso)
)

filtrado = df[
    df["Department"].astype(str).isin(departamentos_sel)
    & df["OverTime"].astype(str).isin(horas_sel)
    & df["MonthlyIncome"].between(rango_ingreso[0], rango_ingreso[1])
].copy()

st.subheader("Indicadores del grupo filtrado")
c1, c2, c3 = st.columns(3)
c1.metric("Empleados incluidos", f"{len(filtrado):,}")
media = filtrado["MonthlyIncome"].mean()
desv = filtrado["MonthlyIncome"].std()
c2.metric("Ingreso mensual promedio", f"${media:,.2f}" if pd.notna(media) else "Sin datos")
c3.metric("Desviación estándar del ingreso", f"${desv:,.2f}" if pd.notna(desv) else "Sin datos")

st.subheader("Tabla de empleados filtrados")
st.dataframe(filtrado, use_container_width=True, hide_index=True)

st.subheader("Visualizaciones")
if filtrado.empty:
    st.warning("Los filtros seleccionados no devuelven registros. Amplía los filtros para ver los gráficos.")
else:
    izquierda, derecha = st.columns(2)

    with izquierda:
        st.markdown("**1. ¿Cuántos empleados permanecen y cuántos se retiran?**")
        conteo = filtrado["Attrition"].value_counts().reindex(["No", "Yes"]).fillna(0)
        fig, ax = plt.subplots()
        sns.barplot(x=conteo.index, y=conteo.values, ax=ax)
        ax.set_xlabel("Situación laboral")
        ax.set_ylabel("Número de empleados")
        ax.set_xticklabels(["Permanecen", "Se retiran"])
        st.pyplot(fig)
        plt.close(fig)

    with derecha:
        st.markdown("**2. ¿Cómo se relacionan la antigüedad y el ingreso mensual?**")
        fig, ax = plt.subplots()
        sns.scatterplot(
            data=filtrado,
            x="YearsAtCompany",
            y="MonthlyIncome",
            hue="Attrition",
            alpha=0.7,
            ax=ax
        )
        ax.set_xlabel("Años en la empresa")
        ax.set_ylabel("Ingreso mensual")
        ax.legend(title="Se retiró")
        st.pyplot(fig)
        plt.close(fig)

    st.markdown("**3. ¿Qué proporción se retira entre quienes realizan horas extra?**")
    tabla = pd.crosstab(filtrado["OverTime"], filtrado["Attrition"], normalize="index") * 100
    if "Yes" not in tabla.columns:
        tabla["Yes"] = 0.0
    tabla = tabla.reindex(columns=["No", "Yes"], fill_value=0)
    tabla = tabla.rename(index={"Yes": "Sí", "No": "No"})
    tabla = tabla.rename(columns={"No": "Permanecen", "Yes": "Se retiran"})
    fig, ax = plt.subplots()
    tabla.plot(kind="bar", stacked=True, ax=ax)
    ax.set_xlabel("Realiza horas extra")
    ax.set_ylabel("Porcentaje de empleados")
    ax.set_ylim(0, 100)
    ax.legend(title="Situación laboral", bbox_to_anchor=(1.02, 1), loc="upper left")
    st.pyplot(fig)
    plt.close(fig)

st.subheader("Validación estadística: comparación del ingreso mensual")
st.write(
    "Se comparó el ingreso mensual de los empleados que permanecieron en la empresa "
    "con el de quienes se retiraron mediante una prueba t de Welch. Esta prueba evalúa "
    "si existe evidencia de una diferencia entre los promedios de ambos grupos; "
    "no demuestra que el ingreso cause la rotación."
)

grupo_no = df.loc[df["Attrition"] == "No", "MonthlyIncome"].dropna()
grupo_si = df.loc[df["Attrition"] == "Yes", "MonthlyIncome"].dropna()

if len(grupo_no) > 1 and len(grupo_si) > 1:
    resultado = stats.ttest_ind(grupo_no, grupo_si, equal_var=False)
    t_stat = resultado.statistic
    p_valor = resultado.pvalue
    a, b, c = st.columns(3)
    a.metric("Promedio: permanecen", f"${grupo_no.mean():,.2f}")
    b.metric("Promedio: se retiran", f"${grupo_si.mean():,.2f}")
    c.metric("Valor p", f"{p_valor:.4g}")

    if p_valor < 0.05:
        st.info(
            "Interpretación: el valor p es inferior a 0,05. Se encontró evidencia "
            "estadística de una diferencia entre los ingresos mensuales promedio de "
            "los dos grupos. El resultado indica asociación/diferencia, no causalidad."
        )
    else:
        st.info(
            "Interpretación: el valor p es igual o superior a 0,05. Con esta prueba "
            "no se encontró evidencia estadística suficiente de una diferencia entre "
            "los ingresos mensuales promedio de los dos grupos."
        )
    st.caption(f"Estadístico t de Welch: {t_stat:.4f} | Prueba calculada con los datos completos, sin filtros.")
else:
    st.warning("No hay suficientes registros en ambos grupos para realizar la prueba t.")

st.subheader("Hallazgos y lectura de los resultados")
st.markdown(
    """
    El análisis describe la rotación de empleados a partir de variables laborales
    y demográficas del conjunto de datos. Los filtros permiten explorar cómo cambia
    la información al seleccionar un departamento, la realización de horas extra
    y un rango de ingreso mensual.

    La primera visualización facilita comparar el número de personas que permanecen
    en la organización con aquellas que se retiran. La segunda permite observar la
    distribución del ingreso mensual frente a los años de permanencia, diferenciando
    los dos grupos. La tercera compara la proporción de retiro según la realización
    de horas extra.

    La prueba t de Welch complementa la exploración al evaluar si los promedios de
    ingreso mensual son diferentes entre quienes permanecen y quienes se retiran.
    Una diferencia estadística no significa que el ingreso sea la causa de la
    decisión de retirarse, pues pueden intervenir otros factores.

    Se recomienda que la organización utilice estos resultados como señales para
    orientar análisis internos más detallados, examine las condiciones de trabajo
    y las cargas asociadas a las horas extra, y complemente los resultados con
    información cualitativa de los empleados antes de tomar decisiones.
    """
)

st.caption("Proyecto académico | Tarea 4 | Análisis exploratorio de datos")
