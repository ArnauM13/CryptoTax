#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Calculadora de Impuestos Crypto - Espana
=========================================

Herramienta para calcular la declaracion de la renta sobre criptomonedas
segun la normativa fiscal espanola. Genera informes completos para Hacienda.

Uso:
    python crypto_tax_spain.py [--year 2024] [--data-dir .] [--output-dir .]

Autor: Comunidad Open Source
Licencia: MIT
"""

import argparse
import json
import os
import sys
from datetime import datetime
from math import inf
from typing import Dict, List, Optional, Tuple

import pandas as pd

# =============================================================================
# CONFIGURACION FISCAL POR ANO
# =============================================================================

TAX_CONFIG = {
    2024: {
        # Tramos base imponible del ahorro (ganancias patrimoniales)
        "capital_gains_brackets": [
            (6_000, 0.19),
            (50_000, 0.21),
            (200_000, 0.23),
            (300_000, 0.27),
            (inf, 0.28),
        ],
        # Tramos rendimientos del capital mobiliario (staking)
        "capital_income_brackets": [
            (6_000, 0.19),
            (50_000, 0.21),
            (200_000, 0.23),
            (300_000, 0.27),
            (inf, 0.28),
        ],
        "withholding_staking": 0.19,
        "staking_exemption": 0,
        "sales_withholding": 0,
        "reporting_threshold": 0,
    },
    2025: {
        # Tramos base imponible del ahorro (ganancias patrimoniales)
        "capital_gains_brackets": [
            (6_000, 0.09),
            (50_000, 0.10),
            (200_000, 0.11),
            (300_000, 0.12),
            (inf, 0.13),
        ],
        # Tramos rendimientos del capital mobiliario (staking)
        "capital_income_brackets": [
            (6_000, 0.19),
            (50_000, 0.21),
            (200_000, 0.23),
            (300_000, 0.26),
            (inf, 0.26),
        ],
        "withholding_staking": 0.19,
        "staking_exemption": 0,
        "sales_withholding": 0,
        "reporting_threshold": 1_000,
    },
}

# Nombres de los CSV esperados
CSV_FILES = {
    "gains": "Realized_Capital_Gains.csv",
    "staking": "Income_Gains.csv",
    "transactions": "Transactions.csv",
}


# =============================================================================
# FUNCIONES DE CALCULO FISCAL
# =============================================================================


def apply_progressive_tax(amount: float, brackets: List[Tuple[float, float]]) -> Dict:
    """
    Aplica impuesto progresivo por tramos.

    Args:
        amount: Base imponible
        brackets: Lista de (limite_superior, tipo_impositivo)

    Returns:
        Dict con base_imponible, impuesto_total y desglose_tramos
    """
    if amount <= 0:
        return {"base_imponible": 0, "impuesto_total": 0, "desglose_tramos": []}

    total_tax = 0.0
    breakdown = []
    remaining = amount
    prev_limit = 0

    for upper_limit, rate in brackets:
        if remaining <= 0:
            break

        bracket_size = upper_limit - prev_limit
        taxable_in_bracket = min(remaining, bracket_size)
        tax_in_bracket = taxable_in_bracket * rate

        breakdown.append({
            "tramo": f"{prev_limit:,.0f}E - {upper_limit:,.0f}E"
                     if upper_limit != inf
                     else f">{prev_limit:,.0f}E",
            "base_imponible": round(taxable_in_bracket, 2),
            "tipo_impositivo": rate * 100,
            "impuesto": round(tax_in_bracket, 2),
        })

        total_tax += tax_in_bracket
        remaining -= taxable_in_bracket
        prev_limit = upper_limit

    return {
        "base_imponible": round(amount, 2),
        "impuesto_total": round(total_tax, 2),
        "desglose_tramos": breakdown,
    }


# =============================================================================
# CARGA Y LIMPIEZA DE DATOS
# =============================================================================


def load_csv(data_dir: str, filename: str) -> Optional[pd.DataFrame]:
    """Carga un CSV si existe. Retorna None si no se encuentra."""
    path = os.path.join(data_dir, filename)
    if not os.path.exists(path):
        return None
    df = pd.read_csv(path)
    print(f"  Cargado: {filename} ({len(df)} registros)")
    return df


def load_and_clean_data(
    data_dir: str, fiscal_year: int
) -> Tuple[Optional[pd.DataFrame], Optional[pd.DataFrame], Optional[pd.DataFrame]]:
    """
    Carga y limpia los tres CSV de entrada, filtrando por ano fiscal.

    Returns:
        (ganancias, staking, transacciones) - DataFrames o None
    """
    print(f"\nCargando datos del directorio: {os.path.abspath(data_dir)}")

    gains = load_csv(data_dir, CSV_FILES["gains"])
    staking = load_csv(data_dir, CSV_FILES["staking"])
    transactions = load_csv(data_dir, CSV_FILES["transactions"])

    if gains is None and staking is None:
        print("\nNo se encontraron archivos CSV. Asegurate de tener al menos uno de:")
        for name, filename in CSV_FILES.items():
            print(f"  - {filename}")
        return None, None, None

    # Limpiar ganancias realizadas
    if gains is not None:
        gains["Sold"] = pd.to_datetime(gains["Sold"])
        gains["Acquired"] = pd.to_datetime(gains["Acquired"], errors="coerce")
        gains = gains[gains["Sold"].dt.year == fiscal_year]
        for col in ["Currency amount", "Proceeds (EUR)", "Cost basis (EUR)", "Gains (EUR)"]:
            gains[col] = pd.to_numeric(gains[col], errors="coerce")
        print(f"  Filtrado ano {fiscal_year}: {len(gains)} registros de ganancias")

    # Limpiar ingresos staking
    if staking is not None:
        staking["Date"] = pd.to_datetime(staking["Date"])
        staking = staking[staking["Date"].dt.year == fiscal_year]
        for col in ["Amount", "Price per unit (EUR)", "Value (EUR)"]:
            staking[col] = pd.to_numeric(staking[col], errors="coerce")
        print(f"  Filtrado ano {fiscal_year}: {len(staking)} registros de staking")

    # Limpiar transacciones
    if transactions is not None:
        transactions["Date"] = pd.to_datetime(transactions["Date"])
        transactions = transactions[transactions["Date"].dt.year == fiscal_year]
        for col in ["Sent Amount", "Received Amount", "Fee Amount"]:
            transactions[col] = pd.to_numeric(transactions[col], errors="coerce")
        print(f"  Filtrado ano {fiscal_year}: {len(transactions)} transacciones")

    return gains, staking, transactions


# =============================================================================
# CALCULOS
# =============================================================================


def calculate_capital_gains(gains: Optional[pd.DataFrame]) -> Dict:
    """Calcula ganancias/perdidas realizadas agrupadas por moneda."""
    if gains is None or gains.empty:
        return {"resumen_por_moneda": {}, "totales": {
            "total_proceeds": 0, "total_cost_basis": 0, "total_gains": 0,
            "total_ganancias": 0, "total_perdidas": 0,
        }}

    by_coin = gains.groupby("Currency name").agg({
        "Currency amount": "sum",
        "Proceeds (EUR)": "sum",
        "Cost basis (EUR)": "sum",
        "Gains (EUR)": "sum",
        "Holding period (Days)": "mean",
    }).round(2)

    winners = by_coin[by_coin["Gains (EUR)"] > 0]
    losers = by_coin[by_coin["Gains (EUR)"] < 0]

    return {
        "resumen_por_moneda": by_coin.to_dict("index"),
        "totales": {
            "total_proceeds": round(by_coin["Proceeds (EUR)"].sum(), 2),
            "total_cost_basis": round(by_coin["Cost basis (EUR)"].sum(), 2),
            "total_gains": round(by_coin["Gains (EUR)"].sum(), 2),
            "total_ganancias": round(winners["Gains (EUR)"].sum(), 2),
            "total_perdidas": round(losers["Gains (EUR)"].sum(), 2),
        },
    }


def calculate_staking_income(staking: Optional[pd.DataFrame]) -> Dict:
    """Calcula ingresos por staking agrupados por moneda."""
    if staking is None or staking.empty:
        return {"resumen_por_moneda": {}, "totales": {
            "total_ingresos_eur": 0, "base_imponible": 0,
        }}

    income = staking[staking["Transaction Type"] == "Receive"]
    if income.empty:
        return {"resumen_por_moneda": {}, "totales": {
            "total_ingresos_eur": 0, "base_imponible": 0,
        }}

    by_coin = income.groupby("Asset").agg({
        "Amount": "sum",
        "Value (EUR)": "sum",
        "Price per unit (EUR)": "mean",
    }).round(2)

    total = round(by_coin["Value (EUR)"].sum(), 2)

    return {
        "resumen_por_moneda": by_coin.to_dict("index"),
        "totales": {
            "total_ingresos_eur": total,
            "base_imponible": total,
        },
    }


def generate_detailed_gains(gains: Optional[pd.DataFrame]) -> Dict:
    """Genera detalle transaccion por transaccion de ganancias, por moneda."""
    if gains is None or gains.empty:
        return {}

    detail = {}
    for coin in gains["Currency name"].unique():
        coin_data = gains[gains["Currency name"] == coin]
        transactions = []
        for _, row in coin_data.iterrows():
            transactions.append({
                "fecha_venta": row["Sold"].strftime("%d/%m/%Y"),
                "fecha_compra": row["Acquired"].strftime("%d/%m/%Y")
                                if pd.notna(row["Acquired"]) else "N/A",
                "cantidad": row["Currency amount"],
                "proceeds_eur": round(row["Proceeds (EUR)"], 2),
                "cost_basis_eur": round(row["Cost basis (EUR)"], 2),
                "ganancia_eur": round(row["Gains (EUR)"], 2),
                "periodo_tenencia_dias": int(row["Holding period (Days)"]),
            })
        detail[coin] = {
            "resumen": {
                "total_proceeds": round(coin_data["Proceeds (EUR)"].sum(), 2),
                "total_cost_basis": round(coin_data["Cost basis (EUR)"].sum(), 2),
                "total_gains": round(coin_data["Gains (EUR)"].sum(), 2),
                "num_transacciones": len(coin_data),
            },
            "transacciones": transactions,
        }
    return detail


def generate_detailed_staking(staking: Optional[pd.DataFrame]) -> Dict:
    """Genera detalle transaccion por transaccion de staking, por moneda."""
    if staking is None or staking.empty:
        return {}

    income = staking[staking["Transaction Type"] == "Receive"]
    if income.empty:
        return {}

    detail = {}
    for coin in income["Asset"].unique():
        coin_data = income[income["Asset"] == coin]
        transactions = []
        for _, row in coin_data.iterrows():
            transactions.append({
                "fecha": row["Date"].strftime("%d/%m/%Y"),
                "cantidad": row["Amount"],
                "precio_unitario_eur": round(row["Price per unit (EUR)"], 2),
                "valor_total_eur": round(row["Value (EUR)"], 2),
            })
        detail[coin] = {
            "resumen": {
                "total_amount": round(coin_data["Amount"].sum(), 8),
                "total_value_eur": round(coin_data["Value (EUR)"].sum(), 2),
                "precio_medio_eur": round(coin_data["Price per unit (EUR)"].mean(), 2),
                "num_transacciones": len(coin_data),
            },
            "transacciones": transactions,
        }
    return detail


# =============================================================================
# GENERACION DE INFORMES
# =============================================================================


def generate_full_report(
    fiscal_year: int,
    config: Dict,
    gains_summary: Dict,
    staking_summary: Dict,
    gains_tax: Dict,
    staking_tax: Dict,
) -> Dict:
    """Genera el informe estructurado completo."""
    net_gains = gains_summary["totales"]["total_gains"]
    staking_total = staking_summary["totales"]["total_ingresos_eur"]

    withholding_staking = round(staking_total * config["withholding_staking"], 2)
    withholding_sales = round(
        gains_summary["totales"]["total_proceeds"] * config["sales_withholding"], 2
    )
    total_withholdings = round(withholding_staking + withholding_sales, 2)

    reporting_threshold = config["reporting_threshold"]

    return {
        "periodo_fiscal": str(fiscal_year),
        "normativa_aplicada": str(fiscal_year + 1),
        "fecha_calculo": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "ganancias_realizadas": gains_summary,
        "ingresos_staking": staking_summary,
        "impuesto_ganancias_capital": gains_tax,
        "impuesto_staking": staking_tax,
        "retenciones": {
            "retencion_ventas": withholding_sales,
            "retencion_staking": withholding_staking,
            "retenciones_totales": total_withholdings,
        },
        "obligaciones_informativas": {
            "obligacion_informar_ventas": (
                gains_summary["totales"]["total_proceeds"] >= reporting_threshold
                if reporting_threshold > 0 else False
            ),
            "obligacion_informar_staking": (
                staking_total >= reporting_threshold
                if reporting_threshold > 0 else False
            ),
        },
        "totales_generales": {
            "ganancias_netas_total": net_gains,
            "ingresos_staking_total": staking_total,
            "impuesto_total_ganancias": gains_tax["impuesto_total"],
            "impuesto_total_staking": staking_tax["impuesto_total"],
            "impuesto_total_general": round(
                gains_tax["impuesto_total"] + staking_tax["impuesto_total"], 2
            ),
            "retenciones_a_compensar": total_withholdings,
            "impuesto_final_a_pagar": round(
                gains_tax["impuesto_total"]
                + staking_tax["impuesto_total"]
                - total_withholdings,
                2,
            ),
        },
    }


def format_summary_report(report: Dict, config: Dict) -> str:
    """Genera el informe resumen en formato texto."""
    fiscal_year = report["periodo_fiscal"]
    normativa = report["normativa_aplicada"]
    lines = []

    lines.append("=" * 80)
    lines.append(f"DECLARACION DE RENTA {fiscal_year} - CRIPTOMONEDAS (NORMATIVA {normativa})")
    lines.append("=" * 80)
    lines.append(f"Fecha de calculo: {report['fecha_calculo']}")
    lines.append(f"Normativa aplicada: {normativa}")
    lines.append("")

    # 1. Ganancias realizadas
    lines.append("1. GANANCIAS/PERDIDAS REALIZADAS")
    lines.append("-" * 40)
    totals = report["ganancias_realizadas"]["totales"]
    if totals["total_proceeds"] > 0:
        lines.append(f"Total ingresos por ventas: {totals['total_proceeds']:,.2f}E")
        lines.append(f"Total coste de adquisicion: {totals['total_cost_basis']:,.2f}E")
        lines.append(f"Ganancias netas realizadas: {totals['total_gains']:,.2f}E")
        lines.append(f"  - Ganancias: {totals['total_ganancias']:,.2f}E")
        lines.append(f"  - Perdidas: {totals['total_perdidas']:,.2f}E")

        wh = report["retenciones"]["retencion_ventas"]
        if wh > 0:
            lines.append(f"Retencion en ventas: {wh:,.2f}E")
        else:
            lines.append("Retencion en ventas: No aplica")

        obligations = report["obligaciones_informativas"]
        if obligations["obligacion_informar_ventas"]:
            threshold = config["reporting_threshold"]
            lines.append(f"OBLIGACION DE INFORMAR: Si (ventas > {threshold:,.0f}E)")

        lines.append("")
        lines.append("Detalle por moneda:")
        for coin, data in report["ganancias_realizadas"]["resumen_por_moneda"].items():
            lines.append(f"  {coin}: {data['Gains (EUR)']:,.2f}E")
    else:
        lines.append(f"No hay ganancias realizadas en {fiscal_year}")
    lines.append("")

    # 2. Staking
    lines.append("2. INGRESOS POR STAKING/RECOMPENSAS")
    lines.append("-" * 40)
    stk = report["ingresos_staking"]["totales"]
    if stk["total_ingresos_eur"] > 0:
        lines.append(f"Total ingresos por staking: {stk['total_ingresos_eur']:,.2f}E")
        lines.append(f"Base imponible staking: {stk['base_imponible']:,.2f}E")

        obligations = report["obligaciones_informativas"]
        if obligations["obligacion_informar_staking"]:
            threshold = config["reporting_threshold"]
            lines.append(f"OBLIGACION DE INFORMAR: Si (ingresos > {threshold:,.0f}E)")

        lines.append("")
        lines.append("Detalle por moneda:")
        for coin, data in report["ingresos_staking"]["resumen_por_moneda"].items():
            lines.append(f"  {coin}: {data['Value (EUR)']:,.2f}E")
    else:
        lines.append(f"No hay ingresos por staking en {fiscal_year}")
    lines.append("")

    # 3. Impuestos
    lines.append("3. CALCULO DE IMPUESTOS")
    lines.append("-" * 40)

    gt = report["impuesto_ganancias_capital"]
    if gt["base_imponible"] > 0:
        lines.append("Impuesto sobre Ganancias de Capital:")
        lines.append(f"  Base imponible: {gt['base_imponible']:,.2f}E")
        for t in gt["desglose_tramos"]:
            lines.append(f"    {t['tramo']} ({t['tipo_impositivo']:.1f}%): {t['impuesto']:,.2f}E")
        lines.append(f"  Total impuesto: {gt['impuesto_total']:,.2f}E")
        lines.append("")

    st = report["impuesto_staking"]
    if st["base_imponible"] > 0:
        lines.append("Impuesto sobre Rendimientos de Capital (Staking):")
        lines.append(f"  Base imponible: {st['base_imponible']:,.2f}E")
        for t in st["desglose_tramos"]:
            lines.append(f"    {t['tramo']} ({t['tipo_impositivo']:.1f}%): {t['impuesto']:,.2f}E")
        lines.append(f"  Total impuesto: {st['impuesto_total']:,.2f}E")
        lines.append("")

    # 4. Retenciones
    lines.append("4. RETENCIONES")
    lines.append("-" * 40)
    ret = report["retenciones"]
    if ret["retencion_ventas"] > 0:
        lines.append(f"Retencion en ventas: {ret['retencion_ventas']:,.2f}E")
    else:
        lines.append("Retencion en ventas: No aplica")
    lines.append(
        f"Retencion en staking ({config['withholding_staking']*100:.0f}%): "
        f"{ret['retencion_staking']:,.2f}E"
    )
    lines.append(f"RETENCIONES TOTALES: {ret['retenciones_totales']:,.2f}E")
    lines.append("")

    # 5. Resumen
    lines.append("5. RESUMEN FINAL")
    lines.append("-" * 40)
    t = report["totales_generales"]
    lines.append(f"Ganancias netas totales: {t['ganancias_netas_total']:,.2f}E")
    lines.append(f"Ingresos staking totales: {t['ingresos_staking_total']:,.2f}E")
    lines.append(f"Impuesto total ganancias: {t['impuesto_total_ganancias']:,.2f}E")
    lines.append(f"Impuesto total staking: {t['impuesto_total_staking']:,.2f}E")
    lines.append(f"Impuesto total bruto: {t['impuesto_total_general']:,.2f}E")
    lines.append(f"Retenciones a compensar: {t['retenciones_a_compensar']:,.2f}E")
    lines.append(f"IMPUESTO FINAL A PAGAR: {t['impuesto_final_a_pagar']:,.2f}E")
    lines.append("")

    # 6. Nota legal
    lines.append("=" * 80)
    lines.append("NOTA: Este informe es orientativo. Consulte con un profesional fiscal.")
    lines.append("=" * 80)

    return "\n".join(lines)


def format_hacienda_report(
    fiscal_year: int,
    config: Dict,
    gains_detail: Dict,
    staking_detail: Dict,
    gains_tax: Dict,
    staking_tax: Dict,
) -> str:
    """Genera informe detallado compatible con Hacienda."""
    normativa = fiscal_year + 1
    lines = []

    lines.append("=" * 100)
    lines.append(f"INFORME DETALLADO PARA HACIENDA - CRIPTOMONEDAS {fiscal_year}")
    lines.append("=" * 100)
    lines.append(f"Fecha de generacion: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    lines.append(f"Periodo fiscal: {fiscal_year}")
    lines.append(f"Normativa aplicada: {normativa}")
    lines.append("")

    # 1. Ganancias por moneda
    lines.append("1. GANANCIAS DE CAPITAL POR MONEDA")
    lines.append("-" * 50)

    if gains_detail:
        for coin, data in gains_detail.items():
            r = data["resumen"]
            lines.append("")
            lines.append(f"MONEDA: {coin}")
            lines.append(f"  Total ingresos por ventas: {r['total_proceeds']:,.2f}E")
            lines.append(f"  Total coste de adquisicion: {r['total_cost_basis']:,.2f}E")
            lines.append(f"  Ganancias netas: {r['total_gains']:,.2f}E")
            lines.append(f"  Numero de transacciones: {r['num_transacciones']}")
            lines.append("  DETALLE DE TRANSACCIONES:")
            for i, tx in enumerate(data["transacciones"], 1):
                lines.append(f"    {i}. Fecha venta: {tx['fecha_venta']}")
                lines.append(f"       Fecha compra: {tx['fecha_compra']}")
                lines.append(f"       Cantidad: {tx['cantidad']:,.8f}")
                lines.append(f"       Ingresos: {tx['proceeds_eur']:,.2f}E")
                lines.append(f"       Coste: {tx['cost_basis_eur']:,.2f}E")
                lines.append(f"       Ganancia: {tx['ganancia_eur']:,.2f}E")
                lines.append(f"       Periodo tenencia: {tx['periodo_tenencia_dias']} dias")
                lines.append("")
    else:
        lines.append(f"No hay ganancias de capital en {fiscal_year}")

    # 2. Staking por moneda
    lines.append("")
    lines.append("2. RENDIMIENTOS DEL CAPITAL (STAKING) POR MONEDA")
    lines.append("-" * 50)

    if staking_detail:
        for coin, data in staking_detail.items():
            r = data["resumen"]
            lines.append("")
            lines.append(f"MONEDA: {coin}")
            lines.append(f"  Total cantidad recibida: {r['total_amount']:,.8f}")
            lines.append(f"  Total valor en euros: {r['total_value_eur']:,.2f}E")
            lines.append(f"  Precio medio por unidad: {r['precio_medio_eur']:,.2f}E")
            lines.append(f"  Numero de transacciones: {r['num_transacciones']}")
            lines.append("  DETALLE DE TRANSACCIONES:")
            for i, tx in enumerate(data["transacciones"], 1):
                lines.append(f"    {i}. Fecha: {tx['fecha']}")
                lines.append(f"       Cantidad: {tx['cantidad']:,.8f}")
                lines.append(f"       Precio unitario: {tx['precio_unitario_eur']:,.2f}E")
                lines.append(f"       Valor total: {tx['valor_total_eur']:,.2f}E")
                lines.append("")
    else:
        lines.append(f"No hay ingresos por staking en {fiscal_year}")

    # 3. Resumen fiscal con tramos progresivos
    lines.append("")
    lines.append("3. RESUMEN FISCAL PARA DECLARACION")
    lines.append("-" * 50)

    total_gains_eur = sum(
        d["resumen"]["total_gains"] for d in gains_detail.values()
    ) if gains_detail else 0
    total_staking_eur = sum(
        d["resumen"]["total_value_eur"] for d in staking_detail.values()
    ) if staking_detail else 0

    lines.append("")
    lines.append("GANANCIAS PATRIMONIALES:")
    lines.append(f"  Base imponible: {total_gains_eur:,.2f}E")
    if gains_tax["desglose_tramos"]:
        for t in gains_tax["desglose_tramos"]:
            lines.append(f"    {t['tramo']} ({t['tipo_impositivo']:.1f}%): {t['impuesto']:,.2f}E")
    lines.append(f"  Cuota: {gains_tax['impuesto_total']:,.2f}E")
    lines.append("")

    lines.append("RENDIMIENTOS DEL CAPITAL (STAKING):")
    lines.append(f"  Base imponible: {total_staking_eur:,.2f}E")
    if staking_tax["desglose_tramos"]:
        for t in staking_tax["desglose_tramos"]:
            lines.append(f"    {t['tramo']} ({t['tipo_impositivo']:.1f}%): {t['impuesto']:,.2f}E")
    lines.append(f"  Cuota: {staking_tax['impuesto_total']:,.2f}E")

    withholding = round(total_staking_eur * config["withholding_staking"], 2)
    lines.append(f"  Retencion aplicada: {withholding:,.2f}E")
    lines.append("")

    lines.append("RESULTADO FINAL:")
    lines.append(f"  Impuesto ganancias: {gains_tax['impuesto_total']:,.2f}E")
    lines.append(f"  Impuesto staking: {staking_tax['impuesto_total']:,.2f}E")
    lines.append(f"  Retenciones: {withholding:,.2f}E")
    final = round(gains_tax["impuesto_total"] + staking_tax["impuesto_total"] - withholding, 2)
    lines.append(f"  IMPUESTO FINAL: {final:,.2f}E")

    # 4. Instrucciones
    lines.append("")
    lines.append("4. INSTRUCCIONES PARA LA DECLARACION")
    lines.append("-" * 50)
    lines.append("")
    lines.append("MODELO 100 - DECLARACION DE LA RENTA:")
    lines.append("1. Acceder a https://www.agenciatributaria.es")
    lines.append(f"2. Seleccionar 'Renta {fiscal_year}'")
    lines.append("3. Usar certificado digital o DNI electronico")
    lines.append("")
    lines.append("SECCION: Base imponible del ahorro")
    lines.append(f"  Ganancias patrimoniales: {total_gains_eur:,.2f}E")
    lines.append("")
    lines.append("SECCION: Rendimientos del capital mobiliario")
    lines.append(f"  Rendimientos staking: {total_staking_eur:,.2f}E")
    lines.append("")

    # 5. Documentacion
    lines.append("5. DOCUMENTACION A CONSERVAR (4 anos)")
    lines.append("-" * 50)
    lines.append("- Archivos CSV originales exportados de la herramienta de tax reporting")
    lines.append("- Este informe detallado")
    lines.append("- Historial de transacciones del exchange (Binance)")
    lines.append("- Comprobantes bancarios de depositos/retiradas")
    lines.append("")

    lines.append("=" * 100)
    lines.append("NOTA: Este informe es orientativo. Consulte con un profesional fiscal.")
    lines.append("=" * 100)

    return "\n".join(lines)


def generate_hacienda_json(
    fiscal_year: int,
    config: Dict,
    gains_detail: Dict,
    staking_detail: Dict,
    gains_tax: Dict,
    staking_tax: Dict,
) -> Dict:
    """Genera informe JSON estructurado para Hacienda."""
    total_gains = sum(
        d["resumen"]["total_gains"] for d in gains_detail.values()
    ) if gains_detail else 0
    total_staking = sum(
        d["resumen"]["total_value_eur"] for d in staking_detail.values()
    ) if staking_detail else 0

    withholding = round(total_staking * config["withholding_staking"], 2)

    return {
        "metadata": {
            "fecha_generacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "periodo_fiscal": str(fiscal_year),
            "normativa_aplicada": str(fiscal_year + 1),
            "archivos_entrada": list(CSV_FILES.values()),
        },
        "resumen_fiscal": {
            "ganancias_capital": gains_tax,
            "rendimientos_capital": {
                **staking_tax,
                "retencion": withholding,
            },
            "resultado_final": {
                "impuesto_total": round(
                    gains_tax["impuesto_total"] + staking_tax["impuesto_total"], 2
                ),
                "retenciones": withholding,
                "impuesto_final": round(
                    gains_tax["impuesto_total"]
                    + staking_tax["impuesto_total"]
                    - withholding,
                    2,
                ),
            },
        },
        "detalle_por_moneda": {
            "ganancias_capital": gains_detail,
            "rendimientos_capital": staking_detail,
        },
    }


# =============================================================================
# PUNTO DE ENTRADA
# =============================================================================


def run(fiscal_year: int, data_dir: str, output_dir: str) -> bool:
    """Ejecuta el calculo completo y genera todos los informes."""
    normativa = fiscal_year + 1

    # Validar configuracion fiscal
    if normativa not in TAX_CONFIG:
        available = ", ".join(str(y) for y in sorted(TAX_CONFIG.keys()))
        print(
            f"\nNo hay configuracion fiscal para la normativa {normativa}. "
            f"Normativas disponibles: {available}"
        )
        print(
            "Puedes anadir la configuracion en TAX_CONFIG dentro de crypto_tax_spain.py"
        )
        return False

    config = TAX_CONFIG[normativa]

    print(f"\nCalculadora de Impuestos Crypto - Espana")
    print(f"Periodo fiscal: {fiscal_year} | Normativa: {normativa}")
    print("=" * 50)

    # Cargar datos
    gains, staking, transactions = load_and_clean_data(data_dir, fiscal_year)
    if gains is None and staking is None:
        return False

    # Calcular
    print("\nCalculando...")
    gains_summary = calculate_capital_gains(gains)
    staking_summary = calculate_staking_income(staking)

    net_gains = gains_summary["totales"]["total_gains"]
    staking_base = staking_summary["totales"]["base_imponible"]

    gains_tax = apply_progressive_tax(net_gains, config["capital_gains_brackets"])
    staking_tax = apply_progressive_tax(staking_base, config["capital_income_brackets"])

    # Detalle por transaccion
    gains_detail = generate_detailed_gains(gains)
    staking_detail = generate_detailed_staking(staking)

    # Generar informe completo
    full_report = generate_full_report(
        fiscal_year, config, gains_summary, staking_summary, gains_tax, staking_tax
    )

    # Mostrar resumen
    summary_text = format_summary_report(full_report, config)
    print("\n" + summary_text)

    # Guardar ficheros
    os.makedirs(output_dir, exist_ok=True)

    # 1. Resumen JSON
    path_json = os.path.join(output_dir, f"reporte_renta_{fiscal_year}.json")
    with open(path_json, "w", encoding="utf-8") as f:
        json.dump(full_report, f, indent=2, ensure_ascii=False, default=str)
    print(f"\nGuardado: {path_json}")

    # 2. Resumen TXT
    path_txt = os.path.join(output_dir, f"reporte_renta_{fiscal_year}.txt")
    with open(path_txt, "w", encoding="utf-8") as f:
        f.write(summary_text)
    print(f"Guardado: {path_txt}")

    # 3. Informe Hacienda TXT
    hacienda_text = format_hacienda_report(
        fiscal_year, config, gains_detail, staking_detail, gains_tax, staking_tax
    )
    path_hac_txt = os.path.join(output_dir, f"informe_hacienda_{fiscal_year}.txt")
    with open(path_hac_txt, "w", encoding="utf-8") as f:
        f.write(hacienda_text)
    print(f"Guardado: {path_hac_txt}")

    # 4. Informe Hacienda JSON
    hacienda_json = generate_hacienda_json(
        fiscal_year, config, gains_detail, staking_detail, gains_tax, staking_tax
    )
    path_hac_json = os.path.join(output_dir, f"informe_hacienda_{fiscal_year}.json")
    with open(path_hac_json, "w", encoding="utf-8") as f:
        json.dump(hacienda_json, f, indent=2, ensure_ascii=False, default=str)
    print(f"Guardado: {path_hac_json}")

    print(f"\nCalculo completado. {4} ficheros generados en: {os.path.abspath(output_dir)}")
    return True


def main():
    current_year = datetime.now().year
    default_fiscal_year = current_year - 1

    parser = argparse.ArgumentParser(
        description="Calculadora de impuestos sobre criptomonedas - Espana",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplo de uso:
  python crypto_tax_spain.py                    # Ano fiscal %(default_year)s, directorio actual
  python crypto_tax_spain.py --year 2024        # Ano fiscal 2024
  python crypto_tax_spain.py --data-dir ./datos # CSVs en ./datos
  python crypto_tax_spain.py --output-dir ./out # Guardar informes en ./out

Archivos CSV necesarios (en --data-dir):
  - Realized_Capital_Gains.csv  (ganancias de capital)
  - Income_Gains.csv            (ingresos por staking)
  - Transactions.csv            (historial de transacciones)
""" % {"default_year": default_fiscal_year},
    )
    parser.add_argument(
        "--year",
        type=int,
        default=default_fiscal_year,
        help=f"Ano fiscal a declarar (default: {default_fiscal_year})",
    )
    parser.add_argument(
        "--data-dir",
        default=".",
        help="Directorio con los archivos CSV (default: directorio actual)",
    )
    parser.add_argument(
        "--output-dir",
        default=".",
        help="Directorio para guardar los informes (default: directorio actual)",
    )

    args = parser.parse_args()

    success = run(args.year, args.data_dir, args.output_dir)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
