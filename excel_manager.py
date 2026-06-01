"""
excel_manager.py
Gestión de archivos Excel para DATATEC S.R.L.
Carga, validación, generación de ejemplo y exportación de resultados.
"""

import pandas as pd
import numpy as np
from io import BytesIO
import openpyxl
from openpyxl.styles import (
    PatternFill, Font, Alignment, Border, Side, GradientFill
)
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference
import xlsxwriter


COLUMNAS_REQUERIDAS = [
    "Marca",
    "Modelo",
    "Costo Landed (USD)",
    "Precio de Venta (USD)",
    "Ganancia Unitaria (USD)",
    "Volumen (m³)",
    "Demanda Máxima",
]


def generar_datos_ejemplo() -> pd.DataFrame:
    """Genera un catálogo de ejemplo con laptops tecnológicas."""
    data = {
        "Marca": [
            "Apple", "Dell", "HP", "Lenovo", "ASUS",
            "Microsoft", "Acer", "Razer", "MSI", "Samsung"
        ],
        "Modelo": [
            "MacBook Air M3", "XPS 15 9530", "Spectre x360 14",
            "ThinkPad X1 Carbon", "ZenBook Pro 14",
            "Surface Laptop 5", "Swift X 14", "Blade 15",
            "Prestige 16", "Galaxy Book3 Pro"
        ],
        "Costo Landed (USD)": [
            950, 1100, 880, 1050, 780,
            820, 620, 1380, 960, 890
        ],
        "Precio de Venta (USD)": [
            1450, 1680, 1320, 1590, 1180,
            1240, 920, 2050, 1440, 1340
        ],
        "Ganancia Unitaria (USD)": [
            500, 580, 440, 540, 400,
            420, 300, 670, 480, 450
        ],
        "Volumen (m³)": [
            0.003, 0.004, 0.003, 0.003, 0.003,
            0.003, 0.003, 0.004, 0.004, 0.003
        ],
        "Demanda Máxima": [
            25, 20, 22, 18, 30,
            20, 35, 12, 15, 25
        ],
    }
    return pd.DataFrame(data)


def cargar_excel(archivo) -> tuple[pd.DataFrame, str]:
    """
    Carga un archivo Excel y lo valida.
    Retorna (DataFrame, mensaje_error). Si ok, mensaje_error es vacío.
    """
    try:
        df = pd.read_excel(archivo, engine="openpyxl")
    except Exception as e:
        return pd.DataFrame(), f"Error al leer el archivo: {str(e)}"

    # Validar columnas
    faltantes = [c for c in COLUMNAS_REQUERIDAS if c not in df.columns]
    if faltantes:
        return pd.DataFrame(), f"Columnas faltantes: {', '.join(faltantes)}"

    # Validar tipos numéricos
    cols_numericas = [
        "Costo Landed (USD)", "Precio de Venta (USD)",
        "Ganancia Unitaria (USD)", "Volumen (m³)", "Demanda Máxima"
    ]
    for col in cols_numericas:
        if not pd.api.types.is_numeric_dtype(df[col]):
            try:
                df[col] = pd.to_numeric(df[col], errors="coerce")
            except Exception:
                return pd.DataFrame(), f"La columna '{col}' debe ser numérica."

    # Verificar valores negativos
    for col in cols_numericas:
        if (df[col] < 0).any():
            return pd.DataFrame(), f"La columna '{col}' contiene valores negativos."

    df = df[COLUMNAS_REQUERIDAS].dropna()

    if len(df) == 0:
        return pd.DataFrame(), "El archivo no contiene datos válidos."

    return df, ""


def exportar_excel_resultados(resultado, df_catalogo: pd.DataFrame,
                               presupuesto: float, capacidad: float) -> bytes:
    """
    Genera un Excel profesional con los resultados de la optimización.
    """
    output = BytesIO()

    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        workbook = writer.book

        # ── Formatos ──────────────────────────────────────────────────────
        fmt_header = workbook.add_format({
            "bold": True, "font_color": "#FFFFFF",
            "bg_color": "#0A3D62", "border": 1,
            "align": "center", "valign": "vcenter",
            "font_size": 11
        })
        fmt_header2 = workbook.add_format({
            "bold": True, "font_color": "#FFFFFF",
            "bg_color": "#0F6E8C", "border": 1,
            "align": "center", "valign": "vcenter",
        })
        fmt_currency = workbook.add_format({
            "num_format": "$#,##0.00", "border": 1,
            "align": "right"
        })
        fmt_number = workbook.add_format({
            "num_format": "#,##0", "border": 1,
            "align": "center"
        })
        fmt_pct = workbook.add_format({
            "num_format": "0.00%", "border": 1,
            "align": "center"
        })
        fmt_title = workbook.add_format({
            "bold": True, "font_size": 16,
            "font_color": "#0A3D62", "align": "center"
        })
        fmt_subtitle = workbook.add_format({
            "bold": True, "font_size": 12,
            "font_color": "#0F6E8C"
        })
        fmt_kpi_label = workbook.add_format({
            "bold": True, "font_color": "#0A3D62",
            "bg_color": "#E8F4FD", "border": 1,
            "align": "left"
        })
        fmt_kpi_value = workbook.add_format({
            "bold": True, "font_color": "#4CAF50",
            "bg_color": "#E8F4FD", "border": 1,
            "num_format": "$#,##0.00", "align": "right"
        })
        fmt_row_alt = workbook.add_format({
            "bg_color": "#F0F8FF", "border": 1,
            "align": "center"
        })
        fmt_row_alt_cur = workbook.add_format({
            "bg_color": "#F0F8FF", "border": 1,
            "num_format": "$#,##0.00", "align": "right"
        })
        fmt_normal = workbook.add_format({"border": 1, "align": "center"})
        fmt_normal_cur = workbook.add_format({
            "border": 1, "num_format": "$#,##0.00", "align": "right"
        })

        # ══════════════════════════════════════════════════════════════════
        # HOJA 1: RESUMEN EJECUTIVO
        # ══════════════════════════════════════════════════════════════════
        ws1 = workbook.add_worksheet("Resumen Ejecutivo")
        ws1.set_column("A:A", 28)
        ws1.set_column("B:B", 20)
        ws1.set_column("C:D", 15)

        ws1.merge_range("A1:D1", "DATATEC S.R.L. — Optimización de Importaciones", fmt_title)
        ws1.merge_range("A2:D2", "Resumen Ejecutivo del Modelo de Programación Lineal Entera",
                        workbook.add_format({"italic": True, "align": "center", "font_color": "#666666"}))

        ws1.write("A4", "PARÁMETROS DEL MODELO", fmt_subtitle)
        ws1.write("A5", "Presupuesto Máximo", fmt_kpi_label)
        ws1.write("B5", presupuesto, fmt_kpi_value)
        ws1.write("A6", "Capacidad de Almacenamiento (m³)", fmt_kpi_label)
        ws1.write("B6", capacidad, workbook.add_format({
            "bold": True, "font_color": "#4CAF50", "bg_color": "#E8F4FD",
            "border": 1, "num_format": "#,##0.00", "align": "right"
        }))

        ws1.write("A8", "RESULTADOS ÓPTIMOS", fmt_subtitle)
        kpis = [
            ("Utilidad Máxima Total", resultado.utilidad_total),
            ("Presupuesto Utilizado", resultado.presupuesto_utilizado),
            ("Presupuesto Restante", resultado.presupuesto_restante),
        ]
        for i, (label, val) in enumerate(kpis):
            ws1.write(8 + i, 0, label, fmt_kpi_label)
            ws1.write(8 + i, 1, val, fmt_kpi_value)

        ws1.write("A12", "Espacio Utilizado (m³)", fmt_kpi_label)
        ws1.write("B12", resultado.espacio_utilizado, workbook.add_format({
            "bold": True, "font_color": "#4CAF50", "bg_color": "#E8F4FD",
            "border": 1, "num_format": "#,##0.00", "align": "right"
        }))
        ws1.write("A13", "Espacio Libre (m³)", fmt_kpi_label)
        ws1.write("B13", resultado.espacio_libre, workbook.add_format({
            "bold": True, "font_color": "#4CAF50", "bg_color": "#E8F4FD",
            "border": 1, "num_format": "#,##0.00", "align": "right"
        }))

        # ══════════════════════════════════════════════════════════════════
        # HOJA 2: PLAN DE IMPORTACIÓN
        # ══════════════════════════════════════════════════════════════════
        ws2 = workbook.add_worksheet("Plan de Importación")
        ws2.set_column("A:A", 14)
        ws2.set_column("B:B", 22)
        ws2.set_column("C:J", 18)

        ws2.merge_range("A1:J1", "PLAN ÓPTIMO DE IMPORTACIÓN — DATATEC S.R.L.", fmt_header)

        headers = [
            "Marca", "Modelo", "Cant. Óptima",
            "Costo Unit. (USD)", "Precio Venta (USD)",
            "Ganancia Unit. (USD)", "Inversión Total (USD)",
            "Ingreso Total (USD)", "Utilidad Total (USD)",
            "Volumen Total (m³)"
        ]
        for col, h in enumerate(headers):
            ws2.write(1, col, h, fmt_header2)

        if not resultado.df_resultados.empty:
            for row_idx, row in resultado.df_resultados.iterrows():
                r = row_idx + 2
                is_alt = row_idx % 2 == 0
                f_str = fmt_row_alt if is_alt else fmt_normal
                f_cur = fmt_row_alt_cur if is_alt else fmt_normal_cur

                ws2.write(r, 0, row["Marca"], f_str)
                ws2.write(r, 1, row["Modelo"], f_str)
                ws2.write(r, 2, row["Cant. Óptima"], f_str)
                ws2.write(r, 3, row["Costo Unitario (USD)"], f_cur)
                ws2.write(r, 4, row["Precio Venta (USD)"], f_cur)
                ws2.write(r, 5, row["Ganancia Unit. (USD)"], f_cur)
                ws2.write(r, 6, row["Inversión Total (USD)"], f_cur)
                ws2.write(r, 7, row["Ingreso Total (USD)"], f_cur)
                ws2.write(r, 8, row["Utilidad Total (USD)"], f_cur)
                ws2.write(r, 9, row["Volumen Total (m³)"],
                          workbook.add_format({
                              "bg_color": "#F0F8FF" if is_alt else "#FFFFFF",
                              "border": 1, "num_format": "#,##0.000",
                              "align": "right"
                          }))

        # ══════════════════════════════════════════════════════════════════
        # HOJA 3: CATÁLOGO COMPLETO
        # ══════════════════════════════════════════════════════════════════
        df_catalogo.to_excel(writer, sheet_name="Catálogo Completo", index=False)
        ws3 = writer.sheets["Catálogo Completo"]
        for col, _ in enumerate(df_catalogo.columns):
            ws3.write(0, col, df_catalogo.columns[col], fmt_header)
        ws3.set_column("A:B", 18)
        ws3.set_column("C:G", 20)

    output.seek(0)
    return output.read()


def exportar_template_excel() -> bytes:
    """Genera un template Excel vacío con las columnas correctas."""
    df_template = pd.DataFrame(columns=COLUMNAS_REQUERIDAS)
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df_template.to_excel(writer, index=False, sheet_name="Productos")
        ws = writer.sheets["Productos"]
        fill = PatternFill(start_color="0A3D62", end_color="0A3D62", fill_type="solid")
        font = Font(bold=True, color="FFFFFF")
        for cell in ws[1]:
            cell.fill = fill
            cell.font = font
            cell.alignment = Alignment(horizontal="center")
    output.seek(0)
    return output.read()
