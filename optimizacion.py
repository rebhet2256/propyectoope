"""
optimizacion.py
Módulo de Programación Lineal Entera para DATATEC S.R.L.
Utiliza PuLP para resolver el problema de maximización de utilidad.
"""

import pulp
import pandas as pd
import numpy as np
from dataclasses import dataclass
from typing import Optional


@dataclass
class ResultadoOptimizacion:
    estado: str
    utilidad_total: float
    presupuesto_utilizado: float
    presupuesto_restante: float
    espacio_utilizado: float
    espacio_libre: float
    cantidades: dict
    df_resultados: pd.DataFrame
    holguras: dict
    restricciones_activas: list
    mensaje: str


def resolver_modelo(
    df: pd.DataFrame,
    presupuesto_max: float,
    capacidad_max: float
) -> ResultadoOptimizacion:
    """
    Resuelve el problema de optimización de importación de laptops.

    Modelo Matemático:
    -----------------
    Variables de decisión: xᵢ = cantidad de unidades del producto i a importar (enteros ≥ 0)

    Función Objetivo (Maximizar):
        Z = Σ (ganancia_unitaria_i * xᵢ)

    Restricciones:
        1. Presupuesto:    Σ (costo_landed_i * xᵢ) ≤ presupuesto_max
        2. Almacenamiento: Σ (volumen_i * xᵢ) ≤ capacidad_max
        3. Demanda:        xᵢ ≤ demanda_max_i   ∀i
        4. No negatividad: xᵢ ≥ 0, xᵢ ∈ ℤ      ∀i
    """

    n = len(df)
    productos = df["Modelo"].tolist()

    # ── Crear el problema de maximización ──────────────────────────────────
    modelo = pulp.LpProblem("DATATEC_Optimizacion_Importaciones", pulp.LpMaximize)

    # ── Variables de decisión (enteras no negativas) ───────────────────────
    x = {
        prod: pulp.LpVariable(
            f"x_{i}",
            lowBound=0,
            upBound=int(df.loc[df["Modelo"] == prod, "Demanda Máxima"].values[0]),
            cat="Integer"
        )
        for i, prod in enumerate(productos)
    }

    # ── Función Objetivo ───────────────────────────────────────────────────
    modelo += pulp.lpSum(
        float(df.loc[df["Modelo"] == prod, "Ganancia Unitaria (USD)"].values[0]) * x[prod]
        for prod in productos
    ), "Utilidad_Total"

    # ── Restricción 1: Presupuesto ─────────────────────────────────────────
    modelo += (
        pulp.lpSum(
            float(df.loc[df["Modelo"] == prod, "Costo Landed (USD)"].values[0]) * x[prod]
            for prod in productos
        ) <= presupuesto_max,
        "R_Presupuesto"
    )

    # ── Restricción 2: Capacidad de Almacenamiento ─────────────────────────
    modelo += (
        pulp.lpSum(
            float(df.loc[df["Modelo"] == prod, "Volumen (m³)"].values[0]) * x[prod]
            for prod in productos
        ) <= capacidad_max,
        "R_Almacenamiento"
    )

    # ── Restricciones de Demanda (implícitas en upBound, pero explícitas) ──
    for prod in productos:
        dem = int(df.loc[df["Modelo"] == prod, "Demanda Máxima"].values[0])
        modelo += x[prod] <= dem, f"R_Demanda_{prod.replace(' ', '_')}"

    # ── Resolver ───────────────────────────────────────────────────────────
    solver = pulp.PULP_CBC_CMD(msg=False)
    modelo.solve(solver)

    estado = pulp.LpStatus[modelo.status]

    if modelo.status != 1:
        return ResultadoOptimizacion(
            estado=estado,
            utilidad_total=0,
            presupuesto_utilizado=0,
            presupuesto_restante=presupuesto_max,
            espacio_utilizado=0,
            espacio_libre=capacidad_max,
            cantidades={},
            df_resultados=pd.DataFrame(),
            holguras={},
            restricciones_activas=[],
            mensaje=f"❌ El modelo no encontró solución óptima. Estado: {estado}"
        )

    # ── Extraer resultados ─────────────────────────────────────────────────
    cantidades = {prod: int(pulp.value(x[prod]) or 0) for prod in productos}
    utilidad_total = pulp.value(modelo.objective) or 0

    presupuesto_utilizado = sum(
        float(df.loc[df["Modelo"] == prod, "Costo Landed (USD)"].values[0]) * cantidades[prod]
        for prod in productos
    )
    espacio_utilizado = sum(
        float(df.loc[df["Modelo"] == prod, "Volumen (m³)"].values[0]) * cantidades[prod]
        for prod in productos
    )

    presupuesto_restante = presupuesto_max - presupuesto_utilizado
    espacio_libre = capacidad_max - espacio_utilizado

    # ── Tabla de resultados detallada ──────────────────────────────────────
    filas = []
    for prod in productos:
        cant = cantidades[prod]
        if cant > 0:
            row = df[df["Modelo"] == prod].iloc[0]
            filas.append({
                "Marca": row["Marca"],
                "Modelo": prod,
                "Cant. Óptima": cant,
                "Costo Unitario (USD)": float(row["Costo Landed (USD)"]),
                "Precio Venta (USD)": float(row["Precio de Venta (USD)"]),
                "Ganancia Unit. (USD)": float(row["Ganancia Unitaria (USD)"]),
                "Inversión Total (USD)": float(row["Costo Landed (USD)"]) * cant,
                "Ingreso Total (USD)": float(row["Precio de Venta (USD)"]) * cant,
                "Utilidad Total (USD)": float(row["Ganancia Unitaria (USD)"]) * cant,
                "Volumen Total (m³)": float(row["Volumen (m³)"]) * cant,
            })

    df_resultados = pd.DataFrame(filas) if filas else pd.DataFrame()

    # ── Análisis de holguras ───────────────────────────────────────────────
    holgura_presupuesto = presupuesto_restante
    holgura_almacenamiento = espacio_libre

    holguras = {
        "Presupuesto": {
            "disponible": presupuesto_max,
            "utilizado": presupuesto_utilizado,
            "holgura": holgura_presupuesto,
            "porcentaje_uso": (presupuesto_utilizado / presupuesto_max * 100) if presupuesto_max > 0 else 0
        },
        "Almacenamiento": {
            "disponible": capacidad_max,
            "utilizado": espacio_utilizado,
            "holgura": holgura_almacenamiento,
            "porcentaje_uso": (espacio_utilizado / capacidad_max * 100) if capacidad_max > 0 else 0
        }
    }

    restricciones_activas = []
    EPSILON = 1e-4
    if holgura_presupuesto < EPSILON:
        restricciones_activas.append("Presupuesto (recurso limitante)")
    if holgura_almacenamiento < EPSILON:
        restricciones_activas.append("Almacenamiento (recurso limitante)")

    for prod in productos:
        dem = int(df.loc[df["Modelo"] == prod, "Demanda Máxima"].values[0])
        if cantidades[prod] >= dem and dem > 0:
            restricciones_activas.append(f"Demanda máxima de {prod}")

    mensaje = f"✅ Solución óptima encontrada. Utilidad máxima: ${utilidad_total:,.2f} USD"

    return ResultadoOptimizacion(
        estado=estado,
        utilidad_total=utilidad_total,
        presupuesto_utilizado=presupuesto_utilizado,
        presupuesto_restante=presupuesto_restante,
        espacio_utilizado=espacio_utilizado,
        espacio_libre=espacio_libre,
        cantidades=cantidades,
        df_resultados=df_resultados,
        holguras=holguras,
        restricciones_activas=restricciones_activas,
        mensaje=mensaje
    )


def analisis_sensibilidad(
    df: pd.DataFrame,
    presupuesto_base: float,
    capacidad_base: float,
    incremento_presupuesto: float = 5000,
    incremento_espacio: float = 10,
    pasos: int = 6
) -> dict:
    """
    Realiza análisis de sensibilidad variando presupuesto y espacio.
    Retorna cómo cambia la utilidad óptima ante variaciones de recursos.
    """
    resultados_presupuesto = []
    resultados_espacio = []

    # Variar presupuesto
    for i in range(pasos):
        pres = presupuesto_base + i * incremento_presupuesto
        res = resolver_modelo(df, pres, capacidad_base)
        resultados_presupuesto.append({
            "Presupuesto (USD)": pres,
            "Utilidad Óptima (USD)": res.utilidad_total,
            "Estado": res.estado
        })

    # Variar espacio
    for i in range(pasos):
        esp = capacidad_base + i * incremento_espacio
        res = resolver_modelo(df, presupuesto_base, esp)
        resultados_espacio.append({
            "Espacio (m³)": esp,
            "Utilidad Óptima (USD)": res.utilidad_total,
            "Estado": res.estado
        })

    return {
        "presupuesto": pd.DataFrame(resultados_presupuesto),
        "espacio": pd.DataFrame(resultados_espacio)
    }
