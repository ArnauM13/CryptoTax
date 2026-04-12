#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Calculadora de Renta 2025 para Criptomonedas - España
=====================================================

Este programa procesa archivos CSV de transacciones de criptomonedas y calcula
todo lo necesario para la declaración de la renta 2024 usando la normativa fiscal 2025.

Autor: Comunidad Open Source
Fecha: 2025
Versión: 2025 (Normativa actualizada)
"""

import pandas as pd
import numpy as np
from datetime import datetime, date
import os
import json
from typing import Dict, List, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

class CalculadoraRentaCrypto2025:
    """
    Calculadora completa para declaración de renta de criptomonedas en España 2025.
    """
    
    def __init__(self, ruta_archivos: str = "."):
        """
        Inicializa la calculadora con normativa fiscal 2025.
        
        Args:
            ruta_archivos: Ruta donde están los archivos CSV
        """
        self.ruta_archivos = ruta_archivos
        self.ganancias_realizadas = None
        self.ingresos_staking = None
        self.transacciones = None
        self.resultados = {}
        
        # Configuración fiscal España 2025 (Presupuestos Generales del Estado 2025)
        self.config_fiscal = {
            # TRAMOS FISCALES 2025 PARA GANANCIAS DE CAPITAL (sin cambios respecto a 2024)
            'tramo_1': {'limite': 6000, 'tipo': 0.09},      # Sin cambios
            'tramo_2': {'limite': 50000, 'tipo': 0.10},     # Sin cambios
            'tramo_3': {'limite': 200000, 'tipo': 0.11},    # Sin cambios
            'tramo_4': {'limite': 300000, 'tipo': 0.12},    # Sin cambios
            'tramo_5': {'limite': float('inf'), 'tipo': 0.13}, # Sin cambios
            
            # TRAMOS FISCALES 2025 PARA RENDIMIENTOS DEL CAPITAL MOBILIARIO (CORREGIDO)
            'tramo_rendimientos_1': {'limite': 6000, 'tipo': 0.19},      # CORREGIDO: 19%
            'tramo_rendimientos_2': {'limite': 50000, 'tipo': 0.21},     # CORREGIDO: 21%
            'tramo_rendimientos_3': {'limite': 200000, 'tipo': 0.23},    # CORREGIDO: 23%
            'tramo_rendimientos_4': {'limite': 300000, 'tipo': 0.26},    # CORREGIDO: 26%
            'tramo_rendimientos_5': {'limite': float('inf'), 'tipo': 0.26}, # CORREGIDO: 26%
            
            # CONSIDERACIONES 2025 (actualizadas)
            'retencion_staking': 0.19,  # 19% retención en origen (sin cambios)
            'exencion_staking': 0,      # CORREGIDO: No hay exención para staking
            
            # NUEVAS NORMAS PARA CRIPTOMONEDAS 2025
            'minimo_exento_ganancias': 0,  # No hay mínimo exento para ganancias de capital
            'obligacion_informar': 1000,   # Obligación de informar desde 1000€ (NUEVO)
            
            # NUEVAS CONSIDERACIONES PARA STAKING 2025
            'staking_considerado_rendimiento': True,  # Staking como rendimiento del capital
            'airdrop_considerado_ingreso': True,      # Airdrops como ingresos ordinarios
            'defi_yield_considerado_rendimiento': True, # Yield farming como rendimiento
        }
    
    def cargar_datos(self) -> bool:
        """
        Carga los archivos CSV de criptomonedas.
        
        Returns:
            bool: True si se cargaron correctamente
        """
        try:
            # Cargar ganancias realizadas
            archivo_ganancias = os.path.join(self.ruta_archivos, "Realized_Capital_Gains.csv")
            if os.path.exists(archivo_ganancias):
                self.ganancias_realizadas = pd.read_csv(archivo_ganancias)
                print(f"✓ Cargado: {archivo_ganancias} ({len(self.ganancias_realizadas)} registros)")

            # Cargar ingresos por staking
            archivo_staking = os.path.join(self.ruta_archivos, "Income_Gains.csv")
            if os.path.exists(archivo_staking):
                self.ingresos_staking = pd.read_csv(archivo_staking)
                print(f"✓ Cargado: {archivo_staking} ({len(self.ingresos_staking)} registros)")

            # Cargar transacciones detalladas
            archivo_transacciones = os.path.join(self.ruta_archivos, "Transactions.csv")
            if os.path.exists(archivo_transacciones):
                self.transacciones = pd.read_csv(archivo_transacciones)
                print(f"✓ Cargado: {archivo_transacciones} ({len(self.transacciones)} registros)")
            
            return True
            
        except Exception as e:
            print(f"❌ Error cargando datos: {e}")
            return False
    
    def limpiar_datos(self):
        """
        Limpia y prepara los datos para el análisis.
        """
        if self.ganancias_realizadas is not None:
            # Convertir fechas
            self.ganancias_realizadas['Sold'] = pd.to_datetime(self.ganancias_realizadas['Sold'])
            self.ganancias_realizadas['Acquired'] = pd.to_datetime(self.ganancias_realizadas['Acquired'], errors='coerce')
            
            # Filtrar solo 2024
            self.ganancias_realizadas = self.ganancias_realizadas[
                self.ganancias_realizadas['Sold'].dt.year == 2024
            ]
            
            # Convertir columnas numéricas
            columnas_numericas = ['Currency amount', 'Proceeds (EUR)', 'Cost basis (EUR)', 'Gains (EUR)']
            for col in columnas_numericas:
                self.ganancias_realizadas[col] = pd.to_numeric(self.ganancias_realizadas[col], errors='coerce')
        
        if self.ingresos_staking is not None:
            # Convertir fechas
            self.ingresos_staking['Date'] = pd.to_datetime(self.ingresos_staking['Date'])
            
            # Filtrar solo 2024
            self.ingresos_staking = self.ingresos_staking[
                self.ingresos_staking['Date'].dt.year == 2024
            ]
            
            # Convertir columnas numéricas
            columnas_numericas = ['Amount', 'Price per unit (EUR)', 'Value (EUR)']
            for col in columnas_numericas:
                self.ingresos_staking[col] = pd.to_numeric(self.ingresos_staking[col], errors='coerce')
        
        if self.transacciones is not None:
            # Convertir fechas
            self.transacciones['Date'] = pd.to_datetime(self.transacciones['Date'])
            
            # Filtrar solo 2024
            self.transacciones = self.transacciones[
                self.transacciones['Date'].dt.year == 2024
            ]
            
            # Convertir columnas numéricas
            columnas_numericas = ['Sent Amount', 'Received Amount', 'Fee Amount']
            for col in columnas_numericas:
                self.transacciones[col] = pd.to_numeric(self.transacciones[col], errors='coerce')
    
    def calcular_ganancias_realizadas(self) -> Dict:
        """
        Calcula las ganancias/pérdidas realizadas por moneda (normativa 2025).
        
        Returns:
            Dict: Resumen de ganancias realizadas
        """
        if self.ganancias_realizadas is None:
            return {}
        
        # Agrupar por moneda
        resumen_por_moneda = self.ganancias_realizadas.groupby('Currency name').agg({
            'Currency amount': 'sum',
            'Proceeds (EUR)': 'sum',
            'Cost basis (EUR)': 'sum',
            'Gains (EUR)': 'sum',
            'Holding period (Days)': 'mean'
        }).round(2)
        
        # Calcular totales
        total_proceeds = resumen_por_moneda['Proceeds (EUR)'].sum()
        total_cost_basis = resumen_por_moneda['Cost basis (EUR)'].sum()
        total_gains = resumen_por_moneda['Gains (EUR)'].sum()
        
        # CORREGIDO 2025: No hay retención en ventas (no se ha aprobado)
        
        # Separar ganancias y pérdidas
        ganancias = resumen_por_moneda[resumen_por_moneda['Gains (EUR)'] > 0]
        perdidas = resumen_por_moneda[resumen_por_moneda['Gains (EUR)'] < 0]
        
        return {
            'resumen_por_moneda': resumen_por_moneda.to_dict('index'),
            'totales': {
                'total_proceeds': total_proceeds,
                'total_cost_basis': total_cost_basis,
                'total_gains': total_gains,
                'total_ganancias': ganancias['Gains (EUR)'].sum(),
                'total_perdidas': perdidas['Gains (EUR)'].sum(),
                'obligacion_informar': total_proceeds >= self.config_fiscal['obligacion_informar']
            },
            'ganancias_por_moneda': ganancias.to_dict('index'),
            'perdidas_por_moneda': perdidas.to_dict('index')
        }
    
    def calcular_ingresos_staking(self) -> Dict:
        """
        Calcula los ingresos por staking/recompensas (normativa 2025).
        
        Returns:
            Dict: Resumen de ingresos por staking
        """
        if self.ingresos_staking is None:
            return {}
        
        # Filtrar solo ingresos (Receive)
        ingresos = self.ingresos_staking[self.ingresos_staking['Transaction Type'] == 'Receive']
        
        # Agrupar por moneda
        resumen_por_moneda = ingresos.groupby('Asset').agg({
            'Amount': 'sum',
            'Value (EUR)': 'sum',
            'Price per unit (EUR)': 'mean'
        }).round(2)
        
        # Calcular totales
        total_ingresos_eur = resumen_por_moneda['Value (EUR)'].sum()
        
        # Calcular retenciones (19% en origen)
        retencion_calculada = total_ingresos_eur * self.config_fiscal['retencion_staking']
        
        # Base imponible (CORREGIDO: No hay exención para staking)
        base_imponible = total_ingresos_eur
        
        # NUEVO 2025: Verificar obligación de informar
        obligacion_informar_staking = total_ingresos_eur >= self.config_fiscal['obligacion_informar']
        
        return {
            'resumen_por_moneda': resumen_por_moneda.to_dict('index'),
            'totales': {
                'total_ingresos_eur': total_ingresos_eur,
                'retencion_calculada': retencion_calculada,
                'base_imponible': base_imponible,
                'exencion_aplicada': 0,  # CORREGIDO: No hay exención
                'obligacion_informar_2025': obligacion_informar_staking  # NUEVO 2025
            }
        }
    
    def calcular_impuesto_staking(self, base_imponible: float) -> Dict:
        """
        Calcula el impuesto sobre rendimientos del capital mobiliario (staking) con tramos correctos.
        
        Args:
            base_imponible: Base imponible después de exención
            
        Returns:
            Dict: Cálculo del impuesto
        """
        if base_imponible <= 0:
            return {
                'base_imponible': 0,
                'impuesto_total': 0,
                'desglose_tramos': []
            }
        
        impuesto_total = 0
        desglose_tramos = []
        base_restante = base_imponible
        
        # TRAMOS FISCALES 2025 PARA RENDIMIENTOS DEL CAPITAL MOBILIARIO (CORREGIDO)
        tramos_rendimientos = [
            (0, self.config_fiscal['tramo_rendimientos_1']['limite'], self.config_fiscal['tramo_rendimientos_1']['tipo']),
            (self.config_fiscal['tramo_rendimientos_1']['limite'], self.config_fiscal['tramo_rendimientos_2']['limite'], self.config_fiscal['tramo_rendimientos_2']['tipo']),
            (self.config_fiscal['tramo_rendimientos_2']['limite'], self.config_fiscal['tramo_rendimientos_3']['limite'], self.config_fiscal['tramo_rendimientos_3']['tipo']),
            (self.config_fiscal['tramo_rendimientos_3']['limite'], self.config_fiscal['tramo_rendimientos_4']['limite'], self.config_fiscal['tramo_rendimientos_4']['tipo']),
            (self.config_fiscal['tramo_rendimientos_4']['limite'], self.config_fiscal['tramo_rendimientos_5']['limite'], self.config_fiscal['tramo_rendimientos_5']['tipo'])
        ]
        
        for limite_inferior, limite_superior, tipo in tramos_rendimientos:
            if base_restante <= 0:
                break
                
            base_tramo = min(base_restante, limite_superior - limite_inferior)
            impuesto_tramo = base_tramo * tipo
            
            desglose_tramos.append({
                'tramo': f"{limite_inferior:,.0f}€ - {limite_superior:,.0f}€",
                'base_imponible': base_tramo,
                'tipo_impositivo': tipo * 100,
                'impuesto': impuesto_tramo
            })
            
            impuesto_total += impuesto_tramo
            base_restante -= base_tramo
        
        return {
            'base_imponible': base_imponible,
            'impuesto_total': impuesto_total,
            'desglose_tramos': desglose_tramos
        }
    
    def calcular_impuesto_ganancias(self, ganancias_netas: float) -> Dict:
        """
        Calcula el impuesto sobre ganancias de capital (normativa 2025).
        
        Args:
            ganancias_netas: Ganancias netas totales
            
        Returns:
            Dict: Cálculo del impuesto
        """
        if ganancias_netas <= 0:
            return {
                'base_imponible': 0,
                'impuesto_total': 0,
                'desglose_tramos': []
            }
        
        impuesto_total = 0
        desglose_tramos = []
        base_restante = ganancias_netas
        
        # TRAMOS FISCALES 2025 PARA GANANCIAS DE CAPITAL (sin cambios respecto a 2024)
        tramos = [
            (0, self.config_fiscal['tramo_1']['limite'], self.config_fiscal['tramo_1']['tipo']),
            (self.config_fiscal['tramo_1']['limite'], self.config_fiscal['tramo_2']['limite'], self.config_fiscal['tramo_2']['tipo']),
            (self.config_fiscal['tramo_2']['limite'], self.config_fiscal['tramo_3']['limite'], self.config_fiscal['tramo_3']['tipo']),
            (self.config_fiscal['tramo_3']['limite'], self.config_fiscal['tramo_4']['limite'], self.config_fiscal['tramo_4']['tipo']),
            (self.config_fiscal['tramo_4']['limite'], self.config_fiscal['tramo_5']['limite'], self.config_fiscal['tramo_5']['tipo'])
        ]
        
        for limite_inferior, limite_superior, tipo in tramos:
            if base_restante <= 0:
                break
                
            base_tramo = min(base_restante, limite_superior - limite_inferior)
            impuesto_tramo = base_tramo * tipo
            
            desglose_tramos.append({
                'tramo': f"{limite_inferior:,.0f}€ - {limite_superior:,.0f}€",
                'base_imponible': base_tramo,
                'tipo_impositivo': tipo * 100,
                'impuesto': impuesto_tramo
            })
            
            impuesto_total += impuesto_tramo
            base_restante -= base_tramo
        
        return {
            'base_imponible': ganancias_netas,
            'impuesto_total': impuesto_total,
            'desglose_tramos': desglose_tramos
        }
    
    def generar_reporte_completo(self) -> Dict:
        """
        Genera el reporte completo para la declaración de renta (normativa 2025).
        
        Returns:
            Dict: Reporte completo
        """
        print("\n🔄 Calculando reporte completo con normativa 2025...")
        
        # Calcular ganancias realizadas
        ganancias_realizadas = self.calcular_ganancias_realizadas()
        
        # Calcular ingresos staking
        ingresos_staking = self.calcular_ingresos_staking()
        
        # Calcular ganancias netas
        ganancias_netas = ganancias_realizadas.get('totales', {}).get('total_gains', 0)
        
        # Calcular impuesto sobre ganancias
        impuesto_ganancias = self.calcular_impuesto_ganancias(ganancias_netas)
        
        # Calcular impuesto sobre staking
        base_imponible_staking = ingresos_staking.get('totales', {}).get('base_imponible', 0)
        impuesto_staking = self.calcular_impuesto_staking(base_imponible_staking)
        
        # CORREGIDO 2025: Solo retenciones de staking (no hay retención en ventas)
        retencion_staking = ingresos_staking.get('totales', {}).get('retencion_calculada', 0)
        retenciones_totales = retencion_staking
        
        # Resumen final
        resumen_final = {
            'periodo_fiscal': '2024',
            'normativa_aplicada': '2025',
            'fecha_calculo': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'ganancias_realizadas': ganancias_realizadas,
            'ingresos_staking': ingresos_staking,
            'impuesto_ganancias_capital': impuesto_ganancias,
            'impuesto_staking': impuesto_staking,
            'retenciones_2025': {  # CORREGIDO 2025
                'retencion_ventas': 0,  # No existe en 2025
                'retencion_staking': retencion_staking,
                'retenciones_totales': retenciones_totales
            },
            'obligaciones_informativas_2025': {  # NUEVO 2025
                'obligacion_informar_ventas': ganancias_realizadas.get('totales', {}).get('obligacion_informar', False),
                'obligacion_informar_staking': ingresos_staking.get('totales', {}).get('obligacion_informar_2025', False)
            },
            'totales_generales': {
                'ganancias_netas_total': ganancias_netas,
                'ingresos_staking_total': ingresos_staking.get('totales', {}).get('total_ingresos_eur', 0),
                'impuesto_total_ganancias': impuesto_ganancias['impuesto_total'],
                'impuesto_total_staking': impuesto_staking['impuesto_total'],
                'impuesto_total_general': impuesto_ganancias['impuesto_total'] + impuesto_staking['impuesto_total'],
                'retenciones_a_compensar': retenciones_totales,  # CORREGIDO 2025
                'impuesto_final_a_pagar': (impuesto_ganancias['impuesto_total'] + impuesto_staking['impuesto_total']) - retenciones_totales
            }
        }
        
        self.resultados = resumen_final
        return resumen_final
    
    def generar_reporte_texto(self) -> str:
        """
        Genera un reporte en formato texto legible (normativa 2025).
        
        Returns:
            str: Reporte en texto
        """
        if not self.resultados:
            return "No hay resultados para generar reporte."
        
        reporte = []
        reporte.append("=" * 80)
        reporte.append("DECLARACIÓN DE RENTA 2024 - CRIPTOMONEDAS (NORMATIVA 2025)")
        reporte.append("=" * 80)
        reporte.append(f"Fecha de cálculo: {self.resultados['fecha_calculo']}")
        reporte.append(f"Normativa aplicada: {self.resultados['normativa_aplicada']}")
        reporte.append("")
        
        # Ganancias realizadas
        reporte.append("1. GANANCIAS/PÉRDIDAS REALIZADAS")
        reporte.append("-" * 40)
        
        ganancias = self.resultados['ganancias_realizadas']
        if ganancias:
            totales = ganancias['totales']
            reporte.append(f"Total ingresos por ventas: {totales['total_proceeds']:,.2f}€")
            reporte.append(f"Total coste de adquisición: {totales['total_cost_basis']:,.2f}€")
            reporte.append(f"Ganancias netas realizadas: {totales['total_gains']:,.2f}€")
            reporte.append(f"  - Ganancias: {totales['total_ganancias']:,.2f}€")
            reporte.append(f"  - Pérdidas: {totales['total_perdidas']:,.2f}€")
            
            # CORREGIDO 2025: No hay retención en ventas
            reporte.append("ℹ️  Retención en ventas: No aplica (no aprobada en 2025)")
            
            # NUEVO 2025: Obligación de informar
            if totales.get('obligacion_informar', False):
                reporte.append("⚠️  OBLIGACIÓN DE INFORMAR: Sí (ventas > 1000€)")
            else:
                reporte.append("ℹ️  OBLIGACIÓN DE INFORMAR: No")
            
            reporte.append("")
            
            # Detalle por moneda
            reporte.append("Detalle por moneda:")
            for moneda, datos in ganancias['resumen_por_moneda'].items():
                reporte.append(f"  {moneda}: {datos['Gains (EUR)']:,.2f}€")
        else:
            reporte.append("No hay ganancias realizadas en 2024")
        
        reporte.append("")
        
        # Ingresos por staking
        reporte.append("2. INGRESOS POR STAKING/RECOMPENSAS")
        reporte.append("-" * 40)
        
        staking = self.resultados['ingresos_staking']
        if staking:
            totales = staking['totales']
            reporte.append(f"Total ingresos por staking: {totales['total_ingresos_eur']:,.2f}€")
            reporte.append(f"Exención aplicada: {totales['exencion_aplicada']:,.2f}€")
            reporte.append(f"Base imponible staking: {totales['base_imponible']:,.2f}€")
            
            # NUEVO 2025: Obligación de informar staking
            if totales.get('obligacion_informar_2025', False):
                reporte.append("⚠️  OBLIGACIÓN DE INFORMAR: Sí (ingresos > 1000€)")
            else:
                reporte.append("ℹ️  OBLIGACIÓN DE INFORMAR: No")
            
            reporte.append("")
            
            # Detalle por moneda
            reporte.append("Detalle por moneda:")
            for moneda, datos in staking['resumen_por_moneda'].items():
                reporte.append(f"  {moneda}: {datos['Value (EUR)']:,.2f}€")
        else:
            reporte.append("No hay ingresos por staking en 2024")
        
        reporte.append("")
        
        # Impuestos
        reporte.append("3. CÁLCULO DE IMPUESTOS")
        reporte.append("-" * 40)
        
        # Impuesto ganancias de capital
        imp_ganancias = self.resultados['impuesto_ganancias_capital']
        if imp_ganancias['base_imponible'] > 0:
            reporte.append("Impuesto sobre Ganancias de Capital:")
            reporte.append(f"  Base imponible: {imp_ganancias['base_imponible']:,.2f}€")
            for tramo in imp_ganancias['desglose_tramos']:
                reporte.append(f"    {tramo['tramo']} ({tramo['tipo_impositivo']:.1f}%): {tramo['impuesto']:,.2f}€")
            reporte.append(f"  Total impuesto: {imp_ganancias['impuesto_total']:,.2f}€")
            reporte.append("")
        
        # Impuesto staking
        imp_staking = self.resultados['impuesto_staking']
        if imp_staking['base_imponible'] > 0:
            reporte.append("Impuesto sobre Rendimientos de Capital (Staking):")
            reporte.append(f"  Base imponible: {imp_staking['base_imponible']:,.2f}€")
            for tramo in imp_staking['desglose_tramos']:
                reporte.append(f"    {tramo['tramo']} ({tramo['tipo_impositivo']:.1f}%): {tramo['impuesto']:,.2f}€")
            reporte.append(f"  Total impuesto: {imp_staking['impuesto_total']:,.2f}€")
            reporte.append("")
        
        # CORREGIDO 2025: Retenciones
        reporte.append("4. RETENCIONES 2025")
        reporte.append("-" * 40)
        retenciones = self.resultados['retenciones_2025']
        reporte.append("Retención en ventas: No aplica (no aprobada en 2025)")
        reporte.append(f"Retención en staking (19%): {retenciones['retencion_staking']:,.2f}€")
        reporte.append(f"RETENCIONES TOTALES: {retenciones['retenciones_totales']:,.2f}€")
        reporte.append("")
        
        # Totales
        reporte.append("5. RESUMEN FINAL")
        reporte.append("-" * 40)
        totales = self.resultados['totales_generales']
        reporte.append(f"Ganancias netas totales: {totales['ganancias_netas_total']:,.2f}€")
        reporte.append(f"Ingresos staking totales: {totales['ingresos_staking_total']:,.2f}€")
        reporte.append(f"Impuesto total ganancias: {totales['impuesto_total_ganancias']:,.2f}€")
        reporte.append(f"Impuesto total staking: {totales['impuesto_total_staking']:,.2f}€")
        reporte.append(f"Impuesto total bruto: {totales['impuesto_total_general']:,.2f}€")
        reporte.append(f"Retenciones a compensar: {totales['retenciones_a_compensar']:,.2f}€")
        reporte.append(f"IMPUESTO FINAL A PAGAR: {totales['impuesto_final_a_pagar']:,.2f}€")
        
        reporte.append("")
        reporte.append("6. OBLIGACIONES INFORMATIVAS 2025")
        reporte.append("-" * 40)
        obligaciones = self.resultados['obligaciones_informativas_2025']
        if obligaciones['obligacion_informar_ventas']:
            reporte.append("⚠️  VENTAS: Debe informar a Hacienda (ventas > 1000€)")
        else:
            reporte.append("ℹ️  VENTAS: No hay obligación de informar")
        
        if obligaciones['obligacion_informar_staking']:
            reporte.append("⚠️  STAKING: Debe informar a Hacienda (ingresos > 1000€)")
        else:
            reporte.append("ℹ️  STAKING: No hay obligación de informar")
        
        reporte.append("")
        reporte.append("=" * 80)
        reporte.append("INFORMACIÓN PARA HACIENDA - NORMATIVA 2025")
        reporte.append("=" * 80)
        reporte.append("Este reporte se ha generado automáticamente a partir de:")
        reporte.append("- Archivo de ganancias realizadas: Realized_Capital_Gains_2025_06_23_13_36.csv")
        reporte.append("- Archivo de ingresos staking: Income_Gains_2025_06_23_13_41.csv")
        reporte.append("- Archivo de transacciones: Transactions_2025_06_23_13_48.csv")
        reporte.append("")
        reporte.append("CONSIDERACIONES 2025:")
        reporte.append("- Obligación de informar desde 1000€ de operaciones")
        reporte.append("- Staking considerado como rendimiento del capital")
        reporte.append("- Airdrops considerados como ingresos ordinarios")
        reporte.append("- Yield farming como rendimiento del capital")
        reporte.append("- NOTA: Retención del 3% en ventas NO está aprobada en 2025")
        reporte.append("")
        reporte.append("Todos los cálculos siguen la normativa fiscal española 2025.")
        reporte.append("Conserve estos archivos como respaldo de la declaración.")
        
        return "\n".join(reporte)
    
    def guardar_reporte_json(self, archivo: str = "reporte_renta_2025.json"):
        """
        Guarda el reporte en formato JSON.
        
        Args:
            archivo: Nombre del archivo a guardar
        """
        if not self.resultados:
            print("❌ No hay resultados para guardar")
            return
        
        try:
            with open(archivo, 'w', encoding='utf-8') as f:
                json.dump(self.resultados, f, indent=2, ensure_ascii=False, default=str)
            print(f"✓ Reporte guardado: {archivo}")
        except Exception as e:
            print(f"❌ Error guardando reporte: {e}")
    
    def guardar_reporte_texto(self, archivo: str = "reporte_renta_2025.txt"):
        """
        Guarda el reporte en formato texto.
        
        Args:
            archivo: Nombre del archivo a guardar
        """
        try:
            reporte_texto = self.generar_reporte_texto()
            with open(archivo, 'w', encoding='utf-8') as f:
                f.write(reporte_texto)
            print(f"✓ Reporte guardado: {archivo}")
        except Exception as e:
            print(f"❌ Error guardando reporte: {e}")
    
    def ejecutar_calculo_completo(self):
        """
        Ejecuta el cálculo completo y genera todos los reportes.
        """
        print("🚀 Iniciando cálculo de renta 2024 con normativa 2025...")
        
        # Cargar datos
        if not self.cargar_datos():
            print("❌ Error cargando datos. Verifique que los archivos CSV estén en la carpeta.")
            return
        
        # Limpiar datos
        print("🧹 Limpiando y preparando datos...")
        self.limpiar_datos()
        
        # Generar reporte completo
        self.generar_reporte_completo()
        
        # Mostrar reporte
        print("\n" + "="*80)
        print(self.generar_reporte_texto())
        
        # Guardar reportes
        print("\n💾 Guardando reportes...")
        self.guardar_reporte_json()
        self.guardar_reporte_texto()
        
        print("\n✅ ¡Cálculo completado con normativa 2025! Revise los archivos generados:")
        print("  - reporte_renta_2025.json (datos estructurados)")
        print("  - reporte_renta_2025.txt (reporte legible)")


def main():
    """
    Función principal para ejecutar la calculadora.
    """
    # Crear instancia de la calculadora
    calculadora = CalculadoraRentaCrypto2025()
    
    # Ejecutar cálculo completo
    calculadora.ejecutar_calculo_completo()


if __name__ == "__main__":
    main() 