# 💻 DATATEC S.R.L. — Sistema de Optimización de Importaciones Tecnológicas

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://streamlit.io)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![PuLP](https://img.shields.io/badge/Solver-PuLP%20CBC-orange.svg)](https://coin-or.github.io/pulp/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 📋 Descripción del Proyecto

Sistema web interactivo desarrollado con **Streamlit** que aplica **Programación Lineal Entera** para optimizar las decisiones de importación de laptops de DATATEC S.R.L., una empresa importadora de tecnología en La Paz, Bolivia.

El sistema resuelve el problema de **maximización de utilidad** bajo restricciones reales de presupuesto, capacidad de almacenamiento y demanda de mercado.

---

## 🎯 Problema de Optimización

### Función Objetivo
```
Máx Z = Σᵢ gᵢ · xᵢ
```

### Restricciones
```
Σᵢ cᵢ · xᵢ ≤ B          (Presupuesto)
Σᵢ vᵢ · xᵢ ≤ S          (Almacenamiento)
xᵢ ≤ dᵢ   ∀i             (Demanda máxima)
xᵢ ≥ 0, xᵢ ∈ ℤ  ∀i      (No negatividad, integridad)
```

Donde:
- `xᵢ` = unidades del producto i a importar (variable entera)
- `gᵢ` = ganancia unitaria del producto i (USD)
- `cᵢ` = costo landed del producto i (USD)
- `vᵢ` = volumen unitario del producto i (m³)
- `dᵢ` = demanda máxima del producto i
- `B`  = presupuesto máximo disponible (USD)
- `S`  = capacidad de almacenamiento (m³)

---

## 🏗️ Estructura del Proyecto

```
datatec/
├── app.py                  # Aplicación principal Streamlit
├── optimizacion.py         # Motor PL Entera (PuLP + CBC)
├── excel_manager.py        # Gestión de archivos Excel
├── styles.css              # Estilos personalizados
├── requirements.txt        # Dependencias Python
├── README.md               # Documentación
├── data/
│   └── productos.xlsx      # Catálogo de ejemplo (generado por el app)
└── assets/
    └── logo.png            # Logo corporativo (opcional)
```

---

## 🚀 Instalación y Ejecución Local

### 1. Clonar el repositorio
```bash
git clone https://github.com/tu-usuario/datatec-optimizacion.git
cd datatec-optimizacion
```

### 2. Crear entorno virtual (recomendado)
```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
# o
venv\Scripts\activate           # Windows
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Ejecutar la aplicación
```bash
streamlit run app.py
```

La aplicación se abrirá automáticamente en `http://localhost:8501`

---

## ☁️ Despliegue en Streamlit Community Cloud

1. Sube el repositorio a GitHub (público o privado)
2. Ve a [share.streamlit.io](https://share.streamlit.io)
3. Conecta tu cuenta de GitHub
4. Selecciona el repositorio y el archivo `app.py`
5. Haz clic en **Deploy**

> ⚠️ Asegúrate de que `requirements.txt` esté en la raíz del repositorio.

---

## 📦 Dependencias

| Librería | Versión | Uso |
|---------|---------|-----|
| streamlit | ≥1.32 | Framework web |
| pulp | ≥2.7 | Motor de PL Entera |
| pandas | ≥2.0 | Manipulación de datos |
| numpy | ≥1.24 | Cálculo numérico |
| plotly | ≥5.18 | Visualizaciones |
| openpyxl | ≥3.1 | Lectura Excel |
| xlsxwriter | ≥3.1 | Escritura Excel |

---

## 🔧 Funcionalidades

| Módulo | Funcionalidad |
|--------|--------------|
| **Inicio** | Descripción del proyecto, formulación matemática, flujo de trabajo |
| **Gestión de Datos** | Carga Excel, generación de ejemplo, visualización del catálogo |
| **Configuración** | Parámetros de presupuesto y almacenamiento con indicadores visuales |
| **Optimización** | Ejecución del modelo PL Entera con CBC solver |
| **Resultados** | KPIs, tablas, gráficos Plotly, exportación Excel/CSV |
| **Sensibilidad** | Análisis de holguras, restricciones activas, análisis paramétrico |
| **Documentación** | Teoría de PL, PL Entera, Método Simplex, caso DATATEC |

---

## 📐 Fundamento Teórico

Este sistema aplica **Programación Lineal Entera Mixta (PLIM)**, una rama de la Investigación Operativa que extiende la PL clásica requiriendo que las variables sean enteras.

El solver **CBC (Coin-or Branch and Cut)** resuelve el modelo mediante el algoritmo de **Branch and Bound** combinado con **Planos de Corte**, garantizando la optimalidad global.

---

## 👥 Autores

**Proyecto Universitario — Investigación Operativa / Ingeniería de Sistemas**

- Universidad: [Nombre de la Universidad]
- Materia: Investigación Operativa
- Empresa: DATATEC S.R.L. (caso de estudio)

---

## 📄 Licencia

MIT License — ver [LICENSE](LICENSE)
