"""
app.py — DATATEC S.R.L.
Sistema de Optimización de Importaciones Tecnológicas
Streamlit + PuLP + Plotly
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import base64
from io import BytesIO

from optimizacion import resolver_modelo, analisis_sensibilidad
from excel_manager import (
    generar_datos_ejemplo, cargar_excel,
    exportar_excel_resultados, exportar_template_excel
)

# ══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN DE PÁGINA
# ══════════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="DATATEC — Optimización de Importaciones",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Paleta de colores ──────────────────────────────────────────────────────
AZUL_OSCURO = "#0A3D62"
AZUL_TEC = "#0F6E8C"
TURQUESA = "#2AB7CA"
VERDE = "#4CAF50"
BLANCO = "#FFFFFF"
GRIS_CLARO = "#F0F4F8"

# ══════════════════════════════════════════════════════════════════════════════
# CSS PERSONALIZADO
# ══════════════════════════════════════════════════════════════════════════════
with open("styles.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def kpi_card(title: str, value: str, icon: str, color: str = TURQUESA, subtitle: str = ""):
    st.markdown(f"""
    <div class="kpi-card" style="border-top: 4px solid {color};">
        <div class="kpi-icon">{icon}</div>
        <div class="kpi-label">{title}</div>
        <div class="kpi-value" style="color:{color}">{value}</div>
        {f'<div class="kpi-subtitle">{subtitle}</div>' if subtitle else ""}
    </div>
    """, unsafe_allow_html=True)


def section_header(title: str, subtitle: str = ""):
    st.markdown(f"""
    <div class="section-header">
        <h2>{title}</h2>
        {f'<p>{subtitle}</p>' if subtitle else ""}
    </div>
    """, unsafe_allow_html=True)


def fmt_usd(v: float) -> str:
    return f"${v:,.2f}"


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <div class="logo-text">DATA<span>TEC</span></div>
        <div class="logo-sub">S.R.L.</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    pagina = st.radio(
        "Navegación",
        options=[
            "🏠  Inicio",
            "📦  Gestión de Datos",
            "⚙️  Configuración",
            "🚀  Optimización",
            "📊  Resultados",
            "🔬  Análisis de Sensibilidad",
            "📚  Documentación",
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("""
    <div class="sidebar-info">
        <p>🏢 <strong>DATATEC S.R.L.</strong></p>
        <p>Importadora de Tecnología</p>
        <p>La Paz, Bolivia</p>
        <hr/>
        <p>📐 <em>Investigación Operativa</em></p>
        <p>Programación Lineal Entera</p>
        <p>Solver: CBC (PuLP)</p>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# ESTADO DE SESIÓN
# ══════════════════════════════════════════════════════════════════════════════
if "df_productos" not in st.session_state:
    st.session_state.df_productos = None
if "resultado" not in st.session_state:
    st.session_state.resultado = None
if "presupuesto" not in st.session_state:
    st.session_state.presupuesto = 50000.0
if "capacidad" not in st.session_state:
    st.session_state.capacidad = 200.0


# ══════════════════════════════════════════════════════════════════════════════
# PÁGINA: INICIO
# ══════════════════════════════════════════════════════════════════════════════
if pagina == "🏠  Inicio":
    st.markdown("""
    <div class="hero-banner">
        <div class="hero-content">
            <div class="hero-badge">🔬 Investigación Operativa</div>
            <h1>Sistema de Optimización de<br>Importaciones Tecnológicas</h1>
            <p class="hero-sub">Maximizando la utilidad empresarial mediante<br>
            <strong>Programación Lineal Entera</strong></p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Tecnología", "PuLP + CBC", "🧮", TURQUESA, "Solver de PL Entera")
    with c2:
        kpi_card("Visualización", "Plotly", "📊", AZUL_TEC, "Gráficos interactivos")
    with c3:
        kpi_card("Variables", "Enteras ≥ 0", "🔢", VERDE, "Decisión de cantidad")
    with c4:
        kpi_card("Restricciones", "3 Tipos", "⛓️", "#E67E22", "Budget · Stock · Demanda")

    st.markdown("<br>", unsafe_allow_html=True)

    col_a, col_b = st.columns([1, 1])

    with col_a:
        st.markdown("""
        <div class="info-card">
            <h3>🏢 Sobre DATATEC S.R.L.</h3>
            <p>Empresa importadora boliviana especializada en tecnología de consumo. 
            Con operaciones centradas en La Paz, DATATEC distribuye laptops y 
            dispositivos de las principales marcas internacionales al mercado nacional.</p>
            <br>
            <p>El sistema emplea <strong>Programación Lineal Entera Mixta (PLIM)</strong> 
            para determinar la combinación óptima de productos a importar, 
            maximizando la utilidad bajo restricciones operativas reales.</p>
        </div>
        """, unsafe_allow_html=True)

    with col_b:
        st.markdown("""
        <div class="info-card">
            <h3>🎯 Objetivos del Sistema</h3>
            <ul>
                <li>✅ Maximizar la utilidad total de importación</li>
                <li>✅ Respetar el presupuesto de compra disponible</li>
                <li>✅ No exceder la capacidad de almacenamiento</li>
                <li>✅ Considerar la demanda máxima del mercado</li>
                <li>✅ Generar recomendaciones accionables</li>
                <li>✅ Análisis de sensibilidad de recursos</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="model-overview">
        <h3>📐 Formulación Matemática (Resumen)</h3>
        <div class="math-grid">
            <div class="math-block">
                <div class="math-label">Función Objetivo</div>
                <div class="math-formula">Máx Z = Σ gᵢ · xᵢ</div>
                <div class="math-desc">Maximizar suma de ganancias unitarias × cantidades</div>
            </div>
            <div class="math-block">
                <div class="math-label">Restricción Presupuesto</div>
                <div class="math-formula">Σ cᵢ · xᵢ ≤ B</div>
                <div class="math-desc">Costo total ≤ Presupuesto máximo</div>
            </div>
            <div class="math-block">
                <div class="math-label">Restricción Almacenamiento</div>
                <div class="math-formula">Σ vᵢ · xᵢ ≤ S</div>
                <div class="math-desc">Volumen total ≤ Capacidad del almacén</div>
            </div>
            <div class="math-block">
                <div class="math-label">Restricción Demanda</div>
                <div class="math-formula">xᵢ ≤ dᵢ, xᵢ ∈ ℤ⁺</div>
                <div class="math-desc">Cantidad ≤ Demanda máxima, valores enteros</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div class="workflow-steps">
        <h3>🗺️ Flujo de Trabajo</h3>
        <div class="steps-row">
            <div class="step"><div class="step-num">1</div><div class="step-text">Cargar o generar datos de productos</div></div>
            <div class="step-arrow">→</div>
            <div class="step"><div class="step-num">2</div><div class="step-text">Configurar presupuesto y almacenamiento</div></div>
            <div class="step-arrow">→</div>
            <div class="step"><div class="step-num">3</div><div class="step-text">Ejecutar optimización PL Entera</div></div>
            <div class="step-arrow">→</div>
            <div class="step"><div class="step-num">4</div><div class="step-text">Analizar resultados y sensibilidad</div></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PÁGINA: GESTIÓN DE DATOS
# ══════════════════════════════════════════════════════════════════════════════
elif pagina == "📦  Gestión de Datos":
    section_header("📦 Gestión de Datos", "Carga o genera el catálogo de laptops para optimizar")

    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.markdown('<div class="action-card">', unsafe_allow_html=True)
        st.markdown("#### 📂 Cargar desde Excel")
        archivo = st.file_uploader(
            "Sube tu archivo de productos (.xlsx)",
            type=["xlsx", "xls"],
            help="El archivo debe contener las columnas requeridas"
        )
        if archivo:
            df, err = cargar_excel(archivo)
            if err:
                st.error(f"❌ {err}")
            else:
                st.session_state.df_productos = df
                st.success(f"✅ Catálogo cargado: {len(df)} productos")

        st.markdown("---")
        template_bytes = exportar_template_excel()
        st.download_button(
            "⬇️ Descargar Template Excel",
            data=template_bytes,
            file_name="datatec_template.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with col_right:
        st.markdown('<div class="action-card">', unsafe_allow_html=True)
        st.markdown("#### ⚡ Generar Datos de Ejemplo")
        st.info("Genera un catálogo con 10 laptops de marcas reconocidas para demostrar el sistema.")

        if st.button("🎲 Generar Ejemplo Automático", use_container_width=True, type="primary"):
            st.session_state.df_productos = generar_datos_ejemplo()
            st.success("✅ Datos de ejemplo generados exitosamente")
            st.rerun()

        st.markdown("---")
        if st.button("🗑️ Limpiar Datos", use_container_width=True):
            st.session_state.df_productos = None
            st.session_state.resultado = None
            st.warning("⚠️ Datos eliminados del sistema")
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # Mostrar catálogo
    if st.session_state.df_productos is not None:
        df = st.session_state.df_productos
        st.markdown("<br>", unsafe_allow_html=True)
        section_header("📋 Catálogo de Productos", f"{len(df)} productos disponibles")

        # KPIs del catálogo
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            kpi_card("Productos", str(len(df)), "📦", TURQUESA)
        with c2:
            kpi_card("Ganancia Promedio", fmt_usd(df["Ganancia Unitaria (USD)"].mean()), "💰", VERDE)
        with c3:
            kpi_card("Costo Promedio", fmt_usd(df["Costo Landed (USD)"].mean()), "🏷️", AZUL_TEC)
        with c4:
            kpi_card("Demanda Total Max.", f"{int(df['Demanda Máxima'].sum())} u.", "📈", "#E67E22")

        st.markdown("<br>", unsafe_allow_html=True)

        # Formatear tabla
        df_display = df.copy()
        for col in ["Costo Landed (USD)", "Precio de Venta (USD)", "Ganancia Unitaria (USD)"]:
            df_display[col] = df_display[col].apply(lambda x: f"${x:,.2f}")
        df_display["Volumen (m³)"] = df_display["Volumen (m³)"].apply(lambda x: f"{x:.4f}")

        st.dataframe(
            df_display,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Marca": st.column_config.TextColumn("🏷️ Marca", width="medium"),
                "Modelo": st.column_config.TextColumn("💻 Modelo", width="large"),
                "Demanda Máxima": st.column_config.NumberColumn("📈 Demanda Máx.", format="%d u."),
            }
        )

        # Gráfico comparativo
        st.markdown("<br>", unsafe_allow_html=True)
        fig_cat = go.Figure()
        fig_cat.add_trace(go.Bar(
            name="Costo Landed", x=df["Modelo"],
            y=df["Costo Landed (USD)"],
            marker_color=AZUL_TEC, opacity=0.85
        ))
        fig_cat.add_trace(go.Bar(
            name="Precio de Venta", x=df["Modelo"],
            y=df["Precio de Venta (USD)"],
            marker_color=TURQUESA, opacity=0.85
        ))
        fig_cat.add_trace(go.Bar(
            name="Ganancia Unitaria", x=df["Modelo"],
            y=df["Ganancia Unitaria (USD)"],
            marker_color=VERDE, opacity=0.85
        ))
        fig_cat.update_layout(
            title="Comparación de Precios por Producto",
            barmode="group",
            template="plotly_dark",
            paper_bgcolor="#1E2A3A",
            plot_bgcolor="#1E2A3A",
            font=dict(color=BLANCO),
            legend=dict(orientation="h", y=1.05),
            xaxis_tickangle=-35,
            height=420
        )
        st.plotly_chart(fig_cat, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PÁGINA: CONFIGURACIÓN
# ══════════════════════════════════════════════════════════════════════════════
elif pagina == "⚙️  Configuración":
    section_header("⚙️ Configuración del Modelo", "Define los parámetros de restricción del problema de PL")

    if st.session_state.df_productos is None:
        st.warning("⚠️ Primero carga datos en la sección **Gestión de Datos**")
    else:
        df = st.session_state.df_productos

        col1, col2 = st.columns(2)

        with col1:
            st.markdown('<div class="config-card">', unsafe_allow_html=True)
            st.markdown("#### 💵 Restricción de Presupuesto")
            pres_min = float(df["Costo Landed (USD)"].min())
            pres_max = float(df["Costo Landed (USD)"].sum() * 5)

            presupuesto = st.number_input(
                "Presupuesto máximo disponible (USD)",
                min_value=pres_min,
                max_value=pres_max,
                value=st.session_state.presupuesto,
                step=1000.0,
                format="%.2f",
                help="Capital total disponible para inversión en importación"
            )
            st.session_state.presupuesto = presupuesto

            # Indicadores de referencia
            inversion_total_max = float((df["Costo Landed (USD)"] * df["Demanda Máxima"]).sum())
            pct = presupuesto / inversion_total_max * 100
            st.markdown(f"""
            <div class="config-info">
                <p>📌 Inversión si se importa toda la demanda: <strong>{fmt_usd(inversion_total_max)}</strong></p>
                <p>📌 Tu presupuesto cubre el <strong>{pct:.1f}%</strong> de la demanda máxima</p>
            </div>
            """, unsafe_allow_html=True)
            st.progress(min(pct / 100, 1.0))
            st.markdown('</div>', unsafe_allow_html=True)

        with col2:
            st.markdown('<div class="config-card">', unsafe_allow_html=True)
            st.markdown("#### 📦 Restricción de Almacenamiento")

            cap_min = float(df["Volumen (m³)"].min())
            cap_max = float(df["Volumen (m³)"].sum() * df["Demanda Máxima"].sum())

            capacidad = st.number_input(
                "Capacidad de almacenamiento (m³)",
                min_value=cap_min,
                max_value=float(cap_max * 3),
                value=st.session_state.capacidad,
                step=5.0,
                format="%.1f",
                help="Espacio físico disponible en el almacén en metros cúbicos"
            )
            st.session_state.capacidad = capacidad

            volumen_total_max = float((df["Volumen (m³)"] * df["Demanda Máxima"]).sum())
            pct_vol = capacidad / volumen_total_max * 100
            st.markdown(f"""
            <div class="config-info">
                <p>📌 Volumen si se importa toda la demanda: <strong>{volumen_total_max:.2f} m³</strong></p>
                <p>📌 Tu capacidad cubre el <strong>{pct_vol:.1f}%</strong> del volumen total</p>
            </div>
            """, unsafe_allow_html=True)
            st.progress(min(pct_vol / 100, 1.0))
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Resumen del modelo
        st.markdown("""
        <div class="model-summary">
            <h4>📋 Resumen del Modelo de Programación Lineal Entera</h4>
        </div>
        """, unsafe_allow_html=True)

        col_m1, col_m2, col_m3 = st.columns(3)
        with col_m1:
            st.metric("Variables de Decisión", len(df), help="Una variable entera xᵢ por producto")
        with col_m2:
            st.metric("Restricciones", len(df) + 2, help="2 globales + 1 por demanda de producto")
        with col_m3:
            st.metric("Tipo de Problema", "PLIM", help="Programación Lineal Entera Mixta")

        st.success(f"✅ Configuración lista: {len(df)} productos | Presupuesto: {fmt_usd(presupuesto)} | Almacén: {capacidad:.1f} m³")


# ══════════════════════════════════════════════════════════════════════════════
# PÁGINA: OPTIMIZACIÓN
# ══════════════════════════════════════════════════════════════════════════════
elif pagina == "🚀  Optimización":
    section_header("🚀 Motor de Optimización", "Ejecuta el modelo de Programación Lineal Entera")

    if st.session_state.df_productos is None:
        st.warning("⚠️ Primero carga datos en **Gestión de Datos**")
    else:
        df = st.session_state.df_productos

        # Mostrar el modelo
        st.markdown("""
        <div class="math-panel">
            <h4>📐 Modelo Matemático Activo</h4>
            <div class="math-content">
                <p><strong>Función Objetivo:</strong> Máx Z = Σᵢ gᵢ · xᵢ</p>
                <p><strong>Sujeto a:</strong></p>
                <p>&nbsp;&nbsp;&nbsp;Σᵢ cᵢ · xᵢ ≤ B &nbsp;&nbsp;(Presupuesto)</p>
                <p>&nbsp;&nbsp;&nbsp;Σᵢ vᵢ · xᵢ ≤ S &nbsp;&nbsp;(Almacenamiento)</p>
                <p>&nbsp;&nbsp;&nbsp;xᵢ ≤ dᵢ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(Demanda máxima ∀i)</p>
                <p>&nbsp;&nbsp;&nbsp;xᵢ ≥ 0, xᵢ ∈ ℤ &nbsp;(No negatividad, integridad)</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_a, col_b, col_c = st.columns(3)
        with col_a:
            kpi_card("Variables", str(len(df)), "🔢", TURQUESA, "una por producto")
        with col_b:
            kpi_card("Presupuesto", fmt_usd(st.session_state.presupuesto), "💵", VERDE)
        with col_c:
            kpi_card("Almacén", f"{st.session_state.capacidad:.1f} m³", "📦", AZUL_TEC)

        st.markdown("<br>", unsafe_allow_html=True)

        col_btn1, col_btn2, _ = st.columns([2, 2, 4])
        with col_btn1:
            ejecutar = st.button(
                "▶️  Ejecutar Optimización",
                type="primary",
                use_container_width=True
            )
        with col_btn2:
            limpiar = st.button(
                "🗑️  Limpiar Resultados",
                use_container_width=True
            )

        if limpiar:
            st.session_state.resultado = None
            st.warning("Resultados eliminados.")

        if ejecutar:
            with st.spinner("⚙️ Resolviendo modelo PL Entera con solver CBC..."):
                resultado = resolver_modelo(
                    df,
                    st.session_state.presupuesto,
                    st.session_state.capacidad
                )
                st.session_state.resultado = resultado

            if resultado.estado == "Optimal":
                st.success(resultado.mensaje)
                st.balloons()
            else:
                st.error(resultado.mensaje)

        # Mostrar resultado si existe
        if st.session_state.resultado is not None:
            r = st.session_state.resultado
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="result-preview">', unsafe_allow_html=True)
            st.markdown("#### 🏆 Vista Previa del Resultado")
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                kpi_card("Utilidad Máxima", fmt_usd(r.utilidad_total), "🏆", VERDE)
            with c2:
                kpi_card("Presupuesto Usado", fmt_usd(r.presupuesto_utilizado), "💸", TURQUESA)
            with c3:
                kpi_card("Presupuesto Libre", fmt_usd(r.presupuesto_restante), "💰", AZUL_TEC)
            with c4:
                kpi_card("Espacio Usado", f"{r.espacio_utilizado:.2f} m³", "📦", "#E67E22")
            st.markdown('</div>', unsafe_allow_html=True)
            st.info("➡️ Ve a **Resultados** para ver el análisis completo y descargar el informe.")


# ══════════════════════════════════════════════════════════════════════════════
# PÁGINA: RESULTADOS
# ══════════════════════════════════════════════════════════════════════════════
elif pagina == "📊  Resultados":
    section_header("📊 Resultados de la Optimización", "Plan óptimo de importación y visualizaciones")

    if st.session_state.resultado is None:
        st.warning("⚠️ Primero ejecuta la optimización en la sección **Optimización**")
    elif st.session_state.resultado.df_resultados.empty:
        st.error("❌ No se encontraron soluciones factibles con los parámetros actuales.")
    else:
        r = st.session_state.resultado
        df = r.df_resultados

        # KPIs principales
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            kpi_card("Utilidad Total", fmt_usd(r.utilidad_total), "🏆", VERDE, "Máximo alcanzado")
        with c2:
            kpi_card("Presupuesto Usado", fmt_usd(r.presupuesto_utilizado), "💸", TURQUESA)
        with c3:
            kpi_card("Presupuesto Libre", fmt_usd(r.presupuesto_restante), "💰", AZUL_TEC)
        with c4:
            kpi_card("Espacio Usado", f"{r.espacio_utilizado:.2f} m³", "📦", "#E67E22")
        with c5:
            kpi_card("Espacio Libre", f"{r.espacio_libre:.2f} m³", "🏭", "#9B59B6")

        st.markdown("<br>", unsafe_allow_html=True)

        # Tabla de resultados
        st.markdown("#### 📋 Plan Óptimo de Importación")
        st.dataframe(
            df.style.format({
                "Costo Unitario (USD)": "${:,.2f}",
                "Precio Venta (USD)": "${:,.2f}",
                "Ganancia Unit. (USD)": "${:,.2f}",
                "Inversión Total (USD)": "${:,.2f}",
                "Ingreso Total (USD)": "${:,.2f}",
                "Utilidad Total (USD)": "${:,.2f}",
                "Volumen Total (m³)": "{:.4f}",
            }).background_gradient(subset=["Utilidad Total (USD)"], cmap="Greens"),
            use_container_width=True,
            hide_index=True
        )

        st.markdown("<br>", unsafe_allow_html=True)

        # ── GRÁFICOS ──────────────────────────────────────────────────────
        col_g1, col_g2 = st.columns(2)

        with col_g1:
            fig1 = go.Figure(go.Bar(
                x=df["Modelo"],
                y=df["Cant. Óptima"],
                marker=dict(
                    color=df["Utilidad Total (USD)"],
                    colorscale=[[0, AZUL_TEC], [0.5, TURQUESA], [1, VERDE]],
                    showscale=True,
                    colorbar=dict(title="Utilidad (USD)")
                ),
                text=df["Cant. Óptima"],
                textposition="outside"
            ))
            fig1.update_layout(
                title="📦 Cantidades Óptimas a Importar",
                xaxis_tickangle=-40,
                template="plotly_dark",
                paper_bgcolor="#1E2A3A",
                plot_bgcolor="#1E2A3A",
                font=dict(color=BLANCO),
                height=380
            )
            st.plotly_chart(fig1, use_container_width=True)

        with col_g2:
            fig2 = go.Figure(go.Bar(
                x=df["Modelo"],
                y=df["Utilidad Total (USD)"],
                marker_color=VERDE,
                text=df["Utilidad Total (USD)"].apply(lambda x: f"${x:,.0f}"),
                textposition="outside"
            ))
            fig2.update_layout(
                title="💰 Utilidad Total por Producto",
                xaxis_tickangle=-40,
                template="plotly_dark",
                paper_bgcolor="#1E2A3A",
                plot_bgcolor="#1E2A3A",
                font=dict(color=BLANCO),
                height=380
            )
            st.plotly_chart(fig2, use_container_width=True)

        col_g3, col_g4 = st.columns(2)

        with col_g3:
            fig3 = go.Figure(go.Pie(
                labels=df["Modelo"],
                values=df["Inversión Total (USD)"],
                hole=0.42,
                marker=dict(colors=px.colors.sequential.Blues_r[:len(df)]),
                textinfo="label+percent"
            ))
            fig3.update_layout(
                title="💼 Distribución de la Inversión",
                template="plotly_dark",
                paper_bgcolor="#1E2A3A",
                font=dict(color=BLANCO),
                height=380,
                showlegend=False
            )
            st.plotly_chart(fig3, use_container_width=True)

        with col_g4:
            fig4 = make_subplots(specs=[[{"secondary_y": True}]])
            fig4.add_trace(
                go.Bar(name="Inversión (USD)", x=df["Modelo"],
                       y=df["Inversión Total (USD)"],
                       marker_color=AZUL_TEC, opacity=0.8),
                secondary_y=False
            )
            fig4.add_trace(
                go.Scatter(name="Utilidad (USD)", x=df["Modelo"],
                           y=df["Utilidad Total (USD)"],
                           mode="lines+markers+text",
                           marker=dict(color=VERDE, size=10),
                           line=dict(color=VERDE, width=3),
                           text=df["Utilidad Total (USD)"].apply(lambda x: f"${x:,.0f}"),
                           textposition="top center"),
                secondary_y=True
            )
            fig4.update_layout(
                title="📈 Inversión vs Utilidad por Producto",
                template="plotly_dark",
                paper_bgcolor="#1E2A3A",
                plot_bgcolor="#1E2A3A",
                font=dict(color=BLANCO),
                height=380,
                xaxis_tickangle=-40,
                legend=dict(orientation="h", y=1.05)
            )
            st.plotly_chart(fig4, use_container_width=True)

        # Barras de utilización de recursos
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("#### 📊 Utilización de Recursos")

        col_r1, col_r2 = st.columns(2)
        pct_pres = r.holguras["Presupuesto"]["porcentaje_uso"]
        pct_alm = r.holguras["Almacenamiento"]["porcentaje_uso"]

        with col_r1:
            fig_r1 = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=pct_pres,
                title={"text": "Uso del Presupuesto (%)"},
                delta={"reference": 80},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": TURQUESA},
                    "steps": [
                        {"range": [0, 60], "color": "#1E3A5F"},
                        {"range": [60, 85], "color": "#1A5276"},
                        {"range": [85, 100], "color": "#154360"}
                    ],
                    "threshold": {
                        "line": {"color": VERDE, "width": 3},
                        "thickness": 0.8,
                        "value": 100
                    }
                }
            ))
            fig_r1.update_layout(
                template="plotly_dark",
                paper_bgcolor="#1E2A3A",
                font=dict(color=BLANCO),
                height=280
            )
            st.plotly_chart(fig_r1, use_container_width=True)

        with col_r2:
            fig_r2 = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=pct_alm,
                title={"text": "Uso del Almacenamiento (%)"},
                delta={"reference": 80},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#E67E22"},
                    "steps": [
                        {"range": [0, 60], "color": "#1E3A5F"},
                        {"range": [60, 85], "color": "#1A5276"},
                        {"range": [85, 100], "color": "#154360"}
                    ],
                    "threshold": {
                        "line": {"color": VERDE, "width": 3},
                        "thickness": 0.8,
                        "value": 100
                    }
                }
            ))
            fig_r2.update_layout(
                template="plotly_dark",
                paper_bgcolor="#1E2A3A",
                font=dict(color=BLANCO),
                height=280
            )
            st.plotly_chart(fig_r2, use_container_width=True)

        # Descargar resultados
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("#### ⬇️ Exportar Resultados")
        col_d1, col_d2, _ = st.columns([2, 2, 4])

        with col_d1:
            excel_bytes = exportar_excel_resultados(
                r, st.session_state.df_productos,
                st.session_state.presupuesto,
                st.session_state.capacidad
            )
            st.download_button(
                "📥 Descargar Informe Excel",
                data=excel_bytes,
                file_name="datatec_resultados_optimos.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                type="primary"
            )

        with col_d2:
            # CSV simple
            csv = r.df_resultados.to_csv(index=False).encode("utf-8")
            st.download_button(
                "📄 Descargar CSV",
                data=csv,
                file_name="datatec_resultados.csv",
                mime="text/csv",
                use_container_width=True
            )


# ══════════════════════════════════════════════════════════════════════════════
# PÁGINA: ANÁLISIS DE SENSIBILIDAD
# ══════════════════════════════════════════════════════════════════════════════
elif pagina == "🔬  Análisis de Sensibilidad":
    section_header("🔬 Análisis de Sensibilidad", "Impacto de cambios en recursos sobre la utilidad óptima")

    if st.session_state.resultado is None:
        st.warning("⚠️ Primero ejecuta la optimización.")
    else:
        r = st.session_state.resultado
        df = st.session_state.df_productos

        # Resumen de holguras
        st.markdown("#### 📐 Análisis de Holguras")
        col1, col2 = st.columns(2)

        with col1:
            h_p = r.holguras["Presupuesto"]
            estado_p = "🔴 ACTIVA (Recurso Limitante)" if h_p["holgura"] < 1 else "🟢 Inactiva (Holgura disponible)"
            st.markdown(f"""
            <div class="holgura-card {'limitante' if h_p['holgura'] < 1 else 'libre'}">
                <h4>💵 Restricción de Presupuesto</h4>
                <p>Estado: <strong>{estado_p}</strong></p>
                <p>Disponible: <strong>{fmt_usd(h_p['disponible'])}</strong></p>
                <p>Utilizado: <strong>{fmt_usd(h_p['utilizado'])}</strong></p>
                <p>Holgura (S₁): <strong>{fmt_usd(h_p['holgura'])}</strong></p>
                <p>Uso: <strong>{h_p['porcentaje_uso']:.1f}%</strong></p>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            h_a = r.holguras["Almacenamiento"]
            estado_a = "🔴 ACTIVA (Recurso Limitante)" if h_a["holgura"] < 0.01 else "🟢 Inactiva (Holgura disponible)"
            st.markdown(f"""
            <div class="holgura-card {'limitante' if h_a['holgura'] < 0.01 else 'libre'}">
                <h4>📦 Restricción de Almacenamiento</h4>
                <p>Estado: <strong>{estado_a}</strong></p>
                <p>Disponible: <strong>{h_a['disponible']:.2f} m³</strong></p>
                <p>Utilizado: <strong>{h_a['utilizado']:.2f} m³</strong></p>
                <p>Holgura (S₂): <strong>{h_a['holgura']:.4f} m³</strong></p>
                <p>Uso: <strong>{h_a['porcentaje_uso']:.1f}%</strong></p>
            </div>
            """, unsafe_allow_html=True)

        if r.restricciones_activas:
            st.error(f"🔴 Restricciones activas (recursos limitantes): {', '.join(r.restricciones_activas)}")
        else:
            st.success("🟢 Ninguna restricción global activa — hay holgura en todos los recursos.")

        st.markdown("<br>", unsafe_allow_html=True)

        # Análisis paramétrico
        st.markdown("#### 📈 Análisis Paramétrico de Recursos")
        st.info("ℹ️ Muestra cómo cambia la utilidad óptima al incrementar gradualmente cada recurso.")

        col_s1, col_s2 = st.columns(2)
        with col_s1:
            inc_pres = st.slider("Incremento de Presupuesto por paso (USD)", 1000, 20000, 5000, 1000)
        with col_s2:
            inc_esp = st.slider("Incremento de Espacio por paso (m³)", 5, 50, 10, 5)

        if st.button("🔬 Ejecutar Análisis de Sensibilidad", type="primary"):
            with st.spinner("Calculando escenarios..."):
                sens = analisis_sensibilidad(
                    df,
                    st.session_state.presupuesto,
                    st.session_state.capacidad,
                    float(inc_pres),
                    float(inc_esp),
                    pasos=8
                )
                st.session_state.sens = sens
            st.success("✅ Análisis completado")

        if "sens" in st.session_state and st.session_state.sens:
            sens = st.session_state.sens

            col_sg1, col_sg2 = st.columns(2)
            with col_sg1:
                fig_s1 = go.Figure()
                fig_s1.add_trace(go.Scatter(
                    x=sens["presupuesto"]["Presupuesto (USD)"],
                    y=sens["presupuesto"]["Utilidad Óptima (USD)"],
                    mode="lines+markers+text",
                    marker=dict(color=TURQUESA, size=10),
                    line=dict(color=TURQUESA, width=3),
                    text=sens["presupuesto"]["Utilidad Óptima (USD)"].apply(lambda x: f"${x:,.0f}"),
                    textposition="top center",
                    fill="tozeroy",
                    fillcolor="rgba(42, 183, 202, 0.15)"
                ))
                fig_s1.add_vline(
                    x=st.session_state.presupuesto,
                    line_dash="dash", line_color=VERDE,
                    annotation_text="Base", annotation_position="top right"
                )
                fig_s1.update_layout(
                    title="Utilidad Óptima vs Presupuesto",
                    xaxis_title="Presupuesto (USD)",
                    yaxis_title="Utilidad Óptima (USD)",
                    template="plotly_dark",
                    paper_bgcolor="#1E2A3A",
                    plot_bgcolor="#1E2A3A",
                    font=dict(color=BLANCO),
                    height=370
                )
                st.plotly_chart(fig_s1, use_container_width=True)

            with col_sg2:
                fig_s2 = go.Figure()
                fig_s2.add_trace(go.Scatter(
                    x=sens["espacio"]["Espacio (m³)"],
                    y=sens["espacio"]["Utilidad Óptima (USD)"],
                    mode="lines+markers+text",
                    marker=dict(color="#E67E22", size=10),
                    line=dict(color="#E67E22", width=3),
                    text=sens["espacio"]["Utilidad Óptima (USD)"].apply(lambda x: f"${x:,.0f}"),
                    textposition="top center",
                    fill="tozeroy",
                    fillcolor="rgba(230, 126, 34, 0.15)"
                ))
                fig_s2.add_vline(
                    x=st.session_state.capacidad,
                    line_dash="dash", line_color=VERDE,
                    annotation_text="Base", annotation_position="top right"
                )
                fig_s2.update_layout(
                    title="Utilidad Óptima vs Capacidad de Almacenamiento",
                    xaxis_title="Capacidad (m³)",
                    yaxis_title="Utilidad Óptima (USD)",
                    template="plotly_dark",
                    paper_bgcolor="#1E2A3A",
                    plot_bgcolor="#1E2A3A",
                    font=dict(color=BLANCO),
                    height=370
                )
                st.plotly_chart(fig_s2, use_container_width=True)

            # Tablas de sensibilidad
            col_t1, col_t2 = st.columns(2)
            with col_t1:
                st.markdown("**Tabla: Variación de Presupuesto**")
                st.dataframe(
                    sens["presupuesto"].style.format({
                        "Presupuesto (USD)": "${:,.2f}",
                        "Utilidad Óptima (USD)": "${:,.2f}"
                    }),
                    hide_index=True, use_container_width=True
                )
            with col_t2:
                st.markdown("**Tabla: Variación de Espacio**")
                st.dataframe(
                    sens["espacio"].style.format({
                        "Espacio (m³)": "{:.1f}",
                        "Utilidad Óptima (USD)": "${:,.2f}"
                    }),
                    hide_index=True, use_container_width=True
                )

        # Interpretación
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <div class="interpretation-box">
            <h4>💡 Interpretación del Análisis de Sensibilidad</h4>
            <p><strong>Restricciones Activas (holgura = 0):</strong> Son los <em>recursos limitantes</em>. 
            Aumentar estos recursos incrementaría la utilidad óptima. Son el "cuello de botella" del sistema.</p>
            <p><strong>Restricciones Inactivas (holgura > 0):</strong> Recursos con excedente. 
            Aumentarlos <em>no mejora</em> la solución actual — el problema está limitado por otras restricciones.</p>
            <p><strong>Precio Sombra:</strong> Representa el aumento marginal en utilidad por cada unidad adicional 
            del recurso limitante. Si el presupuesto es limitante, cada dólar adicional genera una ganancia 
            incremental según la pendiente de la curva de sensibilidad.</p>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PÁGINA: DOCUMENTACIÓN
# ══════════════════════════════════════════════════════════════════════════════
elif pagina == "📚  Documentación":
    section_header("📚 Fundamento Teórico", "Programación Lineal e Investigación Operativa")

    tab1, tab2, tab3, tab4 = st.tabs([
        "📐 Programación Lineal",
        "🔢 PL Entera",
        "🧮 Método Simplex",
        "🏢 Caso DATATEC"
    ])

    with tab1:
        st.markdown("""
        ## Programación Lineal (PL)

        La **Programación Lineal** es una técnica matemática de optimización que busca maximizar o minimizar una 
        función objetivo lineal, sujeta a un conjunto de restricciones también lineales.

        ### Componentes de un Modelo de PL

        | Componente | Descripción | Ejemplo en DATATEC |
        |-----------|-------------|-------------------|
        | **Variables de Decisión** | Cantidades a determinar | xᵢ = unidades del producto i |
        | **Función Objetivo** | Criterio a optimizar | Maximizar utilidad total |
        | **Restricciones** | Limitaciones del sistema | Presupuesto, almacén, demanda |
        | **No negatividad** | Variables no negativas | xᵢ ≥ 0 |

        ### Supuestos Fundamentales
        - **Proporcionalidad**: La contribución de cada variable es proporcional a su valor
        - **Aditividad**: El total es la suma de las contribuciones individuales
        - **Divisibilidad**: Las variables pueden tomar cualquier valor real (en PL continua)
        - **Certeza**: Los coeficientes son conocidos con exactitud

        ### Región Factible
        El conjunto de todas las soluciones que satisfacen simultáneamente todas las restricciones 
        forma la **región factible** (o conjunto factible). El óptimo siempre se encuentra en un 
        **vértice** de esta región (Teorema Fundamental de PL).
        """)

    with tab2:
        st.markdown("""
        ## Programación Lineal Entera (PLE)

        La **Programación Lineal Entera** exige que algunas o todas las variables de decisión 
        tomen valores **enteros** (números enteros no negativos).

        ### ¿Por qué enteros en DATATEC?
        No tiene sentido importar **2.7 laptops** — se deben importar cantidades completas. 
        Esta realidad convierte el problema en un **Problema de Programación Entera (PPE)**.

        ### Tipos de Programación Entera

        ```
        ┌─────────────────────────────────────────────────────────┐
        │           Tipos de Programación Entera                  │
        ├──────────────────┬──────────────────────────────────────┤
        │ Entera Pura      │ Todas las variables son enteras      │
        │ Entera Mixta     │ Solo algunas variables son enteras   │
        │ Entera Binaria   │ Variables solo toman valores 0 o 1   │
        └──────────────────┴──────────────────────────────────────┘
        ```

        ### Complejidad Computacional
        La PLE es **NP-difícil**. El espacio de búsqueda es exponencial, pero algoritmos como:
        - **Branch and Bound** (Ramificación y Acotamiento)
        - **Cutting Planes** (Planos de Corte)
        - **Branch and Cut** (combinación)

        ...permiten resolverla eficientemente en la práctica.

        ### PuLP y el Solver CBC
        Este sistema usa **PuLP** (Python LP API) que invoca al solver de código abierto **CBC** 
        (Coin-or Branch and Cut), capaz de resolver PPE con cientos de variables en segundos.

        ```python
        import pulp
        modelo = pulp.LpProblem("DATATEC", pulp.LpMaximize)
        x = pulp.LpVariable("x", lowBound=0, cat="Integer")
        modelo += ganancia * x   # Función objetivo
        modelo += costo * x <= presupuesto  # Restricción
        modelo.solve(pulp.PULP_CBC_CMD(msg=False))
        ```
        """)

    with tab3:
        st.markdown("""
        ## Método Simplex

        El **Método Simplex** (G.B. Dantzig, 1947) es el algoritmo estándar para resolver 
        problemas de Programación Lineal continua.

        ### Idea Central
        El óptimo de un problema de PL siempre está en un **vértice** de la región factible. 
        El Simplex recorre los vértices adyacentes mejorando la función objetivo en cada paso.

        ### Algoritmo (Forma Canónica)

        ```
        1. Convertir a forma estándar (añadir variables de holgura)
        2. Encontrar una solución básica factible inicial
        3. Calcular los costos reducidos (criterio de optimalidad)
        4. Si todos los costos reducidos ≥ 0 → ÓPTIMO encontrado
        5. Seleccionar la variable entrante (mayor costo reducido negativo)
        6. Aplicar la regla de la razón mínima (variable saliente)
        7. Realizar pivoteo (operaciones de fila)
        8. Volver al paso 3
        ```

        ### Variables de Holgura
        Las **variables de holgura** convierten desigualdades en igualdades:

        | Restricción Original | Forma Estándar |
        |---------------------|----------------|
        | Σ cᵢxᵢ ≤ B | Σ cᵢxᵢ + s₁ = B (s₁ ≥ 0) |
        | Σ vᵢxᵢ ≤ S | Σ vᵢxᵢ + s₂ = S (s₂ ≥ 0) |

        En el análisis de sensibilidad, **s₁** y **s₂** representan las holguras que indican 
        cuánto recurso queda sin utilizar. Si sᵢ = 0, la restricción es **activa** (recurso limitante).
        """)

    with tab4:
        st.markdown(f"""
        ## Caso de Uso: DATATEC S.R.L.

        ### Descripción del Problema
        DATATEC S.R.L. es una empresa importadora de tecnología en La Paz, Bolivia. 
        Cada trimestre debe decidir cuántas unidades de cada modelo de laptop importar 
        para **maximizar su utilidad**, considerando:

        - **Presupuesto limitado** de capital de trabajo
        - **Almacén con capacidad física** finita
        - **Demanda de mercado** estimada por producto

        ### Formulación Completa

        **Parámetros:**
        - n = número de productos (modelos de laptop)
        - gᵢ = ganancia unitaria del producto i (USD)
        - cᵢ = costo landed del producto i (USD)
        - vᵢ = volumen ocupado por unidad del producto i (m³)
        - dᵢ = demanda máxima del producto i (unidades)
        - B = presupuesto máximo disponible (USD)
        - S = capacidad de almacenamiento (m³)

        **Variables de Decisión:**

        xᵢ ∈ ℤ⁺ : cantidad de unidades del producto i a importar

        **Función Objetivo:**

        Máx Z = g₁x₁ + g₂x₂ + ... + gₙxₙ = Σᵢ gᵢ · xᵢ

        **Restricciones:**

        (1) Presupuesto:    c₁x₁ + c₂x₂ + ... + cₙxₙ ≤ B

        (2) Almacenamiento: v₁x₁ + v₂x₂ + ... + vₙxₙ ≤ S

        (3) Demanda:        xᵢ ≤ dᵢ  ∀i ∈ {{1,...,n}}

        (4) Integridad:     xᵢ ∈ ℤ⁺  ∀i ∈ {{1,...,n}}

        ### Beneficios Empresariales
        - ✅ Decisiones basadas en datos, no en intuición
        - ✅ Maximización garantizada del beneficio económico
        - ✅ Identificación de recursos limitantes (cuellos de botella)
        - ✅ Planificación eficiente del capital de trabajo
        - ✅ Análisis de escenarios "¿qué pasa si...?"
        """)
