#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador de Informe para Hacienda - Transacciones de Criptomonedas
===================================================================

Este programa genera un informe detallado de cada transacción compatible
con Hacienda para introducir en la declaración de la renta.

Autor: Comunidad Open Source
Fecha: 2025
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os
import json
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

class GeneradorInformeHacienda:
    """
    Generador de informes detallados para Hacienda.
    """
    
    def __init__(self, ruta_archivos: str = "."):
        """
        Inicializa el generador.
        
        Args:
            ruta_archivos: Ruta donde están los archivos CSV
        """
        self.ruta_archivos = ruta_archivos
        self.ganancias_realizadas = None
        self.ingresos_staking = None
        self.transacciones = None
        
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
    
    def generar_informe_ganancias_por_moneda(self) -> Dict:
        """
        Genera informe detallado de ganancias por moneda.
        
        Returns:
            Dict: Informe detallado por moneda
        """
        if self.ganancias_realizadas is None:
            return {}
        
        informe = {}
        
        # Agrupar por moneda
        for moneda in self.ganancias_realizadas['Currency name'].unique():
            datos_moneda = self.ganancias_realizadas[
                self.ganancias_realizadas['Currency name'] == moneda
            ]
            
            # Calcular totales por moneda
            total_proceeds = datos_moneda['Proceeds (EUR)'].sum()
            total_cost_basis = datos_moneda['Cost basis (EUR)'].sum()
            total_gains = datos_moneda['Gains (EUR)'].sum()
            
            # Detalle de transacciones
            transacciones_detalle = []
            for _, transaccion in datos_moneda.iterrows():
                transacciones_detalle.append({
                    'fecha_venta': transaccion['Sold'].strftime('%d/%m/%Y'),
                    'fecha_compra': transaccion['Acquired'].strftime('%d/%m/%Y') if pd.notna(transaccion['Acquired']) else 'N/A',
                    'cantidad': transaccion['Currency amount'],
                    'proceeds_eur': transaccion['Proceeds (EUR)'],
                    'cost_basis_eur': transaccion['Cost basis (EUR)'],
                    'ganancia_eur': transaccion['Gains (EUR)'],
                    'periodo_tenencia_dias': transaccion['Holding period (Days)']
                })
            
            informe[moneda] = {
                'resumen': {
                    'total_proceeds': total_proceeds,
                    'total_cost_basis': total_cost_basis,
                    'total_gains': total_gains,
                    'num_transacciones': len(datos_moneda)
                },
                'transacciones': transacciones_detalle
            }
        
        return informe
    
    def generar_informe_staking_por_moneda(self) -> Dict:
        """
        Genera informe detallado de staking por moneda.
        
        Returns:
            Dict: Informe detallado por moneda
        """
        if self.ingresos_staking is None:
            return {}
        
        informe = {}
        
        # Filtrar solo ingresos (Receive)
        ingresos = self.ingresos_staking[self.ingresos_staking['Transaction Type'] == 'Receive']
        
        # Agrupar por moneda
        for moneda in ingresos['Asset'].unique():
            datos_moneda = ingresos[ingresos['Asset'] == moneda]
            
            # Calcular totales por moneda
            total_amount = datos_moneda['Amount'].sum()
            total_value_eur = datos_moneda['Value (EUR)'].sum()
            precio_medio = datos_moneda['Price per unit (EUR)'].mean()
            
            # Detalle de transacciones
            transacciones_detalle = []
            for _, transaccion in datos_moneda.iterrows():
                transacciones_detalle.append({
                    'fecha': transaccion['Date'].strftime('%d/%m/%Y'),
                    'cantidad': transaccion['Amount'],
                    'precio_unitario_eur': transaccion['Price per unit (EUR)'],
                    'valor_total_eur': transaccion['Value (EUR)'],
                    'tipo_transaccion': transaccion['Transaction Type']
                })
            
            informe[moneda] = {
                'resumen': {
                    'total_amount': total_amount,
                    'total_value_eur': total_value_eur,
                    'precio_medio_eur': precio_medio,
                    'num_transacciones': len(datos_moneda)
                },
                'transacciones': transacciones_detalle
            }
        
        return informe
    
    def generar_informe_completo_hacienda(self) -> str:
        """
        Genera informe completo compatible con Hacienda.
        
        Returns:
            str: Informe en formato texto
        """
        informe = []
        informe.append("=" * 100)
        informe.append("INFORME DETALLADO PARA HACIENDA - CRIPTOMONEDAS 2024")
        informe.append("=" * 100)
        informe.append(f"Fecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        informe.append(f"Periodo fiscal: 2024")
        informe.append("")
        
        # 1. GANANCIAS DE CAPITAL POR MONEDA
        informe.append("1. GANANCIAS DE CAPITAL POR MONEDA")
        informe.append("-" * 50)
        
        ganancias_por_moneda = self.generar_informe_ganancias_por_moneda()
        
        if ganancias_por_moneda:
            for moneda, datos in ganancias_por_moneda.items():
                resumen = datos['resumen']
                informe.append(f"")
                informe.append(f"MONEDA: {moneda}")
                informe.append(f"  Total ingresos por ventas: {resumen['total_proceeds']:,.2f}€")
                informe.append(f"  Total coste de adquisición: {resumen['total_cost_basis']:,.2f}€")
                informe.append(f"  Ganancias netas: {resumen['total_gains']:,.2f}€")
                informe.append(f"  Número de transacciones: {resumen['num_transacciones']}")
                
                # Detalle de transacciones
                informe.append(f"  DETALLE DE TRANSACCIONES:")
                for i, trans in enumerate(datos['transacciones'], 1):
                    informe.append(f"    {i}. Fecha venta: {trans['fecha_venta']}")
                    informe.append(f"       Fecha compra: {trans['fecha_compra']}")
                    informe.append(f"       Cantidad: {trans['cantidad']:,.8f}")
                    informe.append(f"       Ingresos: {trans['proceeds_eur']:,.2f}€")
                    informe.append(f"       Coste: {trans['cost_basis_eur']:,.2f}€")
                    informe.append(f"       Ganancia: {trans['ganancia_eur']:,.2f}€")
                    informe.append(f"       Período tenencia: {trans['periodo_tenencia_dias']:.0f} días")
                    informe.append(f"")
        else:
            informe.append("No hay ganancias de capital en 2024")
        
        # 2. RENDIMIENTOS DEL CAPITAL (STAKING) POR MONEDA
        informe.append("")
        informe.append("2. RENDIMIENTOS DEL CAPITAL (STAKING) POR MONEDA")
        informe.append("-" * 50)
        
        staking_por_moneda = self.generar_informe_staking_por_moneda()
        
        if staking_por_moneda:
            for moneda, datos in staking_por_moneda.items():
                resumen = datos['resumen']
                informe.append(f"")
                informe.append(f"MONEDA: {moneda}")
                informe.append(f"  Total cantidad recibida: {resumen['total_amount']:,.8f}")
                informe.append(f"  Total valor en euros: {resumen['total_value_eur']:,.2f}€")
                informe.append(f"  Precio medio por unidad: {resumen['precio_medio_eur']:,.2f}€")
                informe.append(f"  Número de transacciones: {resumen['num_transacciones']}")
                
                # Detalle de transacciones
                informe.append(f"  DETALLE DE TRANSACCIONES:")
                for i, trans in enumerate(datos['transacciones'], 1):
                    informe.append(f"    {i}. Fecha: {trans['fecha']}")
                    informe.append(f"       Cantidad: {trans['cantidad']:,.8f}")
                    informe.append(f"       Precio unitario: {trans['precio_unitario_eur']:,.2f}€")
                    informe.append(f"       Valor total: {trans['valor_total_eur']:,.2f}€")
                    informe.append(f"")
        else:
            informe.append("No hay ingresos por staking en 2024")
        
        # 3. RESUMEN FISCAL
        informe.append("")
        informe.append("3. RESUMEN FISCAL PARA DECLARACIÓN")
        informe.append("-" * 50)
        
        # Calcular totales
        total_ganancias = sum(datos['resumen']['total_gains'] for datos in ganancias_por_moneda.values())
        total_staking = sum(datos['resumen']['total_value_eur'] for datos in staking_por_moneda.values())
        
        informe.append(f"GANANCIAS DE CAPITAL:")
        informe.append(f"  Base imponible total: {total_ganancias:,.2f}€")
        informe.append(f"  Tipo aplicable: 9% (tramo 0€ - 6.000€)")
        informe.append(f"  Cuota: {total_ganancias * 0.09:,.2f}€")
        informe.append(f"")
        
        informe.append(f"RENDIMIENTOS DEL CAPITAL (STAKING):")
        informe.append(f"  Base imponible total: {total_staking:,.2f}€")
        informe.append(f"  Tipo aplicable: 19% (tramo 0€ - 6.000€)")
        informe.append(f"  Cuota: {total_staking * 0.19:,.2f}€")
        informe.append(f"  Retención aplicada: {total_staking * 0.19:,.2f}€")
        informe.append(f"")
        
        informe.append(f"RESUMEN FINAL:")
        informe.append(f"  Impuesto ganancias: {total_ganancias * 0.09:,.2f}€")
        informe.append(f"  Impuesto staking: {total_staking * 0.19:,.2f}€")
        informe.append(f"  Retenciones: {total_staking * 0.19:,.2f}€")
        informe.append(f"  IMPUESTO FINAL: {(total_ganancias * 0.09):,.2f}€")
        
        # 4. INSTRUCCIONES PARA HACIENDA
        informe.append("")
        informe.append("4. INSTRUCCIONES PARA INTRODUCIR EN HACIENDA")
        informe.append("-" * 50)
        informe.append("")
        informe.append("MODELO 100 - DECLARACIÓN DE LA RENTA:")
        informe.append("")
        informe.append("1. Acceder a https://www.agenciatributaria.es")
        informe.append("2. Seleccionar 'Renta 2024'")
        informe.append("3. Usar certificado digital o DNI electrónico")
        informe.append("")
        informe.append("SECCIÓN: Rendimientos del capital mobiliario")
        informe.append("")
        informe.append("GANANCIAS PATRIMONIALES:")
        informe.append(f"  - Base imponible: {total_ganancias:,.2f}€")
        informe.append(f"  - Cuota: {total_ganancias * 0.09:,.2f}€")
        informe.append("")
        informe.append("RENDIMIENTOS DEL CAPITAL:")
        informe.append(f"  - Base imponible: {total_staking:,.2f}€")
        informe.append(f"  - Cuota: {total_staking * 0.19:,.2f}€")
        informe.append("")
        informe.append("RETENCIONES E INGRESOS A CUENTA:")
        informe.append(f"  - Retenciones: {total_staking * 0.19:,.2f}€")
        informe.append("")
        informe.append("RESULTADO:")
        informe.append(f"  - A pagar: {(total_ganancias * 0.09):,.2f}€")
        informe.append("")
        
        # 5. DOCUMENTACIÓN REQUERIDA
        informe.append("5. DOCUMENTACIÓN A CONSERVAR")
        informe.append("-" * 50)
        informe.append("")
        informe.append("OBLIGATORIA (4 años):")
        informe.append("- Archivos CSV originales")
        informe.append("- Este informe detallado")
        informe.append("- Comprobantes bancarios")
        informe.append("- Historial de transacciones del exchange")
        informe.append("- Certificados del exchange")
        informe.append("- Extractos bancarios")
        informe.append("")
        informe.append("RECOMENDADA:")
        informe.append("- Capturas de pantalla del exchange")
        informe.append("- Comprobantes de retenciones")
        informe.append("- Certificados de saldo")
        informe.append("")
        
        informe.append("=" * 100)
        informe.append("FIN DEL INFORME")
        informe.append("=" * 100)
        
        return "\n".join(informe)
    
    def generar_informe_json(self) -> Dict:
        """
        Genera informe en formato JSON para procesamiento automático.
        
        Returns:
            Dict: Informe estructurado
        """
        ganancias_por_moneda = self.generar_informe_ganancias_por_moneda()
        staking_por_moneda = self.generar_informe_staking_por_moneda()
        
        # Calcular totales
        total_ganancias = sum(datos['resumen']['total_gains'] for datos in ganancias_por_moneda.values())
        total_staking = sum(datos['resumen']['total_value_eur'] for datos in staking_por_moneda.values())
        
        informe_json = {
            'metadata': {
                'fecha_generacion': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'periodo_fiscal': '2024',
                'archivos_origen': [
                    'Realized_Capital_Gains_2025_06_23_13_36.csv',
                    'Income_Gains_2025_06_23_13_41.csv',
                    'Transactions_2025_06_23_13_48.csv'
                ]
            },
            'resumen_fiscal': {
                'ganancias_capital': {
                    'base_imponible': total_ganancias,
                    'tipo_aplicable': 0.09,
                    'cuota': total_ganancias * 0.09
                },
                'rendimientos_capital': {
                    'base_imponible': total_staking,
                    'tipo_aplicable': 0.19,
                    'cuota': total_staking * 0.19,
                    'retencion': total_staking * 0.19
                },
                'resultado_final': {
                    'impuesto_total': (total_ganancias * 0.09) + (total_staking * 0.19),
                    'retenciones': total_staking * 0.19,
                    'impuesto_final': total_ganancias * 0.09
                }
            },
            'detalle_por_moneda': {
                'ganancias_capital': ganancias_por_moneda,
                'rendimientos_capital': staking_por_moneda
            }
        }
        
        return informe_json
    
    def guardar_informes(self):
        """
        Guarda los informes generados.
        """
        try:
            # Generar informe de texto
            informe_texto = self.generar_informe_completo_hacienda()
            with open('informe_hacienda_detallado.txt', 'w', encoding='utf-8') as f:
                f.write(informe_texto)
            print("✓ Informe detallado guardado: informe_hacienda_detallado.txt")
            
            # Generar informe JSON
            informe_json = self.generar_informe_json()
            with open('informe_hacienda_detallado.json', 'w', encoding='utf-8') as f:
                json.dump(informe_json, f, indent=2, ensure_ascii=False, default=str)
            print("✓ Informe JSON guardado: informe_hacienda_detallado.json")
            
        except Exception as e:
            print(f"❌ Error guardando informes: {e}")
    
    def ejecutar_generacion_completa(self):
        """
        Ejecuta la generación completa de informes.
        """
        print("🚀 Generando informe detallado para Hacienda...")
        
        # Cargar datos
        if not self.cargar_datos():
            print("❌ Error cargando datos. Verifique que los archivos CSV estén en la carpeta.")
            return
        
        # Limpiar datos
        print("🧹 Limpiando y preparando datos...")
        self.limpiar_datos()
        
        # Generar y mostrar informe
        print("📊 Generando informe detallado...")
        informe = self.generar_informe_completo_hacienda()
        
        print("\n" + "="*100)
        print(informe)
        
        # Guardar informes
        print("\n💾 Guardando informes...")
        self.guardar_informes()
        
        print("\n✅ ¡Informe completado! Revise los archivos generados:")
        print("  - informe_hacienda_detallado.txt (informe legible)")
        print("  - informe_hacienda_detallado.json (datos estructurados)")


def main():
    """
    Función principal para ejecutar el generador.
    """
    # Crear instancia del generador
    generador = GeneradorInformeHacienda()
    
    # Ejecutar generación completa
    generador.ejecutar_generacion_completa()


if __name__ == "__main__":
    main() 