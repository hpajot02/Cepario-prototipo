import streamlit as st
import pandas as pd

# 1. Configuración de la interfaz para celulares y PC
st.set_page_config(page_title="Cepario Digital UNT", layout="wide", page_icon="🔬")

st.title("🔬 Sistema de Gestión de Cepario - UNT")
st.markdown("---")

# ==============================================================================
# CONFIGURACIÓN DEL GOOGLE SHEETS EN TIEMPO REAL
# ==============================================================================
# ⚠️ REEMPLAZA EL TEXTO DE ABAJO ENTRE COMILLAS CON EL ID LARGO DE TU ENLACE COPIADO
ID_DE_TU_SHEET = "1NtQMxcO-denkB99Ue2DAPc0weRxrsri21uOlypV42kY"

# Construimos la URL de descarga directa en formato CSV apuntando a la pestaña 'Cepas'
SHEET_URL = f"https://docs.google.com/spreadsheets/d/{ID_DE_TU_SHEET}/export?format=csv&gid=0"

@st.cache_data(ttl=600)  # Guarda los datos en memoria por 10 minutos para que sea ultra rápido
def cargar_datos_desde_sheets():
    # Viaja a internet, lee el Sheets real y lo convierte en una tabla de Python
    return pd.read_csv(SHEET_URL)

try:
    # Cargamos las cepas reales de tu Google Sheets
    df_cepas = cargar_datos_desde_sheets()
    
    # Nos aseguramos de que no queden espacios en blanco invisibles en los textos
    df_cepas = df_cepas.astype(str)

    # Diccionario para traducir números a tus emojis de confianza
    semaforo_emojis = {
        "4": "🟢 Verificado Internamente",
        "3": "🟡 Tercero Confiable",
        "2": "主动 🟠 Declarado (Sin Verificar)",
        "1": "🔴 En Revisión"
    }

    # ==============================================================================
    # INTERFAZ DE USUARIO Y FILTROS
    # ==============================================================================
    # Panel Lateral (Sidebar)
    st.sidebar.header("Filtros de Búsqueda")
    
    # Obtenemos dinámicamente los grupos que existen en tu Sheets (Bacterias, Levaduras, etc.)
    lista_grupos = ["Todos"] + sorted(list(df_cepas['Grupo'].unique()))
    grupo_filtrado = st.sidebar.selectbox("Selecciona Grupo:", lista_grupos)

    # Buscador Principal en la pantalla central (Busca en Género, Especie o ID)
    busqueda = st.text_input("🔍 Buscar por Género, Especie o ID de Cepa:")

    # Aplicar filtros con Pandas
    df_filtrado = df_cepas.copy()

    if grupo_filtrado != "Todos":
        df_filtrado = df_filtrado[df_filtrado['Grupo'] == grupo_filtrado]

    if busqueda:
        df_filtrado = df_filtrado[
            df_filtrado['Género'].str.contains(busqueda, case=False) | 
            df_filtrado['Especie'].str.contains(busqueda, case=False) | 
            df_filtrado['Cepa_I.D.'].str.contains(busqueda)
        ]

    # Desplegar las Fichas Científicas en la pantalla
    st.subheader(f"Resultados encontrados en la base de datos ({len(df_filtrado)})")

    if df_filtrado.empty:
        st.warning("No se encontraron cepas que coincidan con los criterios de búsqueda.")
    else:
        for _, fila in df_filtrado.iterrows():
            # Creamos la tarjeta colapsable con el nombre científico de la cepa
            with st.expander(f"🧬 {fila['Género']} {fila['Especie']} (ID: {fila['Cepa_I.D.']})"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Código Interno (Name Cepa):** `{fila['Name_cepa']}`")
                    st.write(f"**PROIMI ID:** `{fila['PROIMI_ID']}`")
                    st.write(f"**Categoría Biológica:** {fila['Grupo']}")
                    st.write(f"**Nivel de Bioseguridad (Riesgo):** `{fila['Grupo_Riesgo']}`")
                with col2:
                    st.write(f"**Aplicación / Valor de Uso:** {fila['Descripcion_valor_uso']}")
                    st.write(f"**Publicación Asociada:** {fila['Name_publicacion']}")
                    
                    # Semáforo de confianza dinámico leyendo tu celda limpia
                    status_texto = semaforo_emojis.get(fila['Confianza_Taxonomica'], "⚪ N/A")
                    st.write(f"**Certeza Taxonómica:** {status_texto}")

except Exception as e:
    st.error("⚠️ Error de conexión: No se pudo leer el archivo central de Google Sheets.")
    st.info("Verifica que el ID de tu hoja sea correcto y que esté configurado como 'Cualquier persona con el enlace'.")