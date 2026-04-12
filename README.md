# Calculadora de Renta 2025 para Criptomonedas - España

Este programa procesa archivos CSV de transacciones de criptomonedas y calcula todo lo necesario para la declaración de la renta 2024 usando la **normativa fiscal española 2025**.

## 📋 Características 2025

- ✅ **Ganancias/Pérdidas Realizadas**: Calcula ganancias de capital por venta de criptomonedas
- ✅ **Ingresos por Staking**: Procesa recompensas de staking y rendimientos
- ✅ **Cálculo de Impuestos**: Aplica la normativa fiscal española 2025
- ✅ **NUEVO: Retenciones en Ventas**: Calcula retención del 3% en ventas de criptomonedas
- ✅ **NUEVO: Obligaciones Informativas**: Identifica cuándo hay obligación de informar (>1000€)
- ✅ **Reportes Completos**: Genera informes detallados para Hacienda
- ✅ **Organización por Moneda**: Agrupa resultados por cada criptomoneda
- ✅ **Documentación Fiscal**: Incluye respaldo completo de cálculos

## 🆕 Novedades 2025

### Nuevas Obligaciones Fiscales

- **Retención del 3%** en ventas de criptomonedas
- **Obligación de informar** desde 1000€ de operaciones
- **Staking considerado** como rendimiento del capital
- **Airdrops considerados** como ingresos ordinarios
- **Yield farming** como rendimiento del capital

### Cambios en la Declaración

- Nuevas casillas específicas para criptomonedas
- Obligación de informar operaciones significativas
- Mayor control por parte de Hacienda

## 🚀 Instalación

1. **Instalar dependencias**:

```bash
pip install -r requirements.txt
```

2. **Exportar tus CSVs desde tu exchange** y renombrarlos así:
   - `Realized_Capital_Gains.csv` — ganancias de capital realizadas
   - `Income_Gains.csv` — ingresos por staking/recompensas
   - `Transactions.csv` — historial completo de transacciones

   > Ver los archivos `sample_*.csv` incluidos como referencia del formato esperado.

## 📊 Uso

### Ejecución Simple

```bash
python calculadora_renta_2025.py
```

### Uso Programático

```python
from calculadora_renta_2025 import CalculadoraRentaCrypto2025

# Crear instancia
calculadora = CalculadoraRentaCrypto2025()

# Ejecutar cálculo completo
calculadora.ejecutar_calculo_completo()
```

## 📁 Archivos Generados

El programa genera dos archivos de salida:

1. **`reporte_renta_2025.json`**: Datos estructurados en formato JSON
2. **`reporte_renta_2025.txt`**: Reporte legible en formato texto

## 📋 Estructura de los Datos

### Ganancias Realizadas

- **Moneda**: Nombre de la criptomoneda
- **Cantidad**: Cantidad vendida
- **Fecha Adquisición**: Cuándo se compró
- **Fecha Venta**: Cuándo se vendió
- **Ingresos (EUR)**: Valor de venta en euros
- **Coste Base (EUR)**: Coste de adquisición
- **Ganancias (EUR)**: Ganancia o pérdida
- **NUEVO 2025**: Retención del 3% en ventas

### Ingresos por Staking

- **Fecha**: Fecha del ingreso
- **Activo**: Criptomoneda recibida
- **Cantidad**: Cantidad recibida
- **Precio por Unidad (EUR)**: Valor en euros
- **Valor (EUR)**: Valor total en euros
- **Tipo**: Tipo de transacción (Receive)

## 💰 Cálculo Fiscal 2025

### Ganancias de Capital

- **Tramo 1**: 0€ - 6.000€ → 9%
- **Tramo 2**: 6.000€ - 50.000€ → 10%
- **Tramo 3**: 50.000€ - 200.000€ → 11%
- **Tramo 4**: 200.000€ - 300.000€ → 12%
- **Tramo 5**: >300.000€ → 13%
- **NUEVO 2025**: Retención del 3% en ventas

### Rendimientos de Capital (Staking)

- **Exención**: Hasta 1.000€ anuales
- **Retención**: 19% en origen
- **Tipos**: Mismos que ganancias de capital
- **NUEVO 2025**: Obligación de informar desde 1000€

### Nuevas Consideraciones 2025

- **Airdrops**: Considerados como ingresos ordinarios
- **Yield Farming**: Como rendimiento del capital
- **DeFi**: Intereses de protocolos DeFi como rendimientos
- **NFTs**: Ganancias de capital por venta de NFTs

## 📊 Ejemplo de Salida 2025

```
================================================================================
DECLARACIÓN DE RENTA 2024 - CRIPTOMONEDAS (NORMATIVA 2025)
================================================================================
Fecha de cálculo: 2024-12-19 15:30:45
Normativa aplicada: 2025

1. GANANCIAS/PÉRDIDAS REALIZADAS
----------------------------------------
Total ingresos por ventas: 2,847.32€
Total coste de adquisición: 1,923.45€
Ganancias netas realizadas: 923.87€
  - Ganancias: 1,245.67€
  - Pérdidas: -321.80€
Retención en ventas (3%): 85.42€
⚠️  OBLIGACIÓN DE INFORMAR: Sí (ventas > 1000€)

Detalle por moneda:
  BTC: 456.78€
  ETH: 234.56€
  SOL: 232.53€

2. INGRESOS POR STAKING/RECOMPENSAS
----------------------------------------
Total ingresos por staking: 1,234.56€
Exención aplicada: 1,000.00€
Base imponible staking: 234.56€
⚠️  OBLIGACIÓN DE INFORMAR: Sí (ingresos > 1000€)

Detalle por moneda:
  MATIC: 456.78€
  ADA: 234.56€
  DOT: 543.22€

3. CÁLCULO DE IMPUESTOS
----------------------------------------
Impuesto sobre Ganancias de Capital:
  Base imponible: 923.87€
    0€ - 6,000€ (9.0%): 83.15€
  Total impuesto: 83.15€

Impuesto sobre Rendimientos de Capital (Staking):
  Base imponible: 234.56€
    0€ - 6,000€ (9.0%): 21.11€
  Total impuesto: 21.11€

4. RETENCIONES 2025
----------------------------------------
Retención en ventas (3%): 85.42€
Retención en staking (19%): 234.57€
RETENCIONES TOTALES: 319.99€

5. RESUMEN FINAL
----------------------------------------
Ganancias netas totales: 923.87€
Ingresos staking totales: 1,234.56€
Impuesto total ganancias: 83.15€
Impuesto total staking: 21.11€
Impuesto total bruto: 104.26€
Retenciones a compensar: 319.99€
IMPUESTO FINAL A PAGAR: -215.73€

6. OBLIGACIONES INFORMATIVAS 2025
----------------------------------------
⚠️  VENTAS: Debe informar a Hacienda (ventas > 1000€)
⚠️  STAKING: Debe informar a Hacienda (ingresos > 1000€)
```

## 🔒 Información para Hacienda 2025

Este programa genera documentación completa que incluye:

- ✅ **Trazabilidad completa**: Todas las transacciones están documentadas
- ✅ **Cálculos verificables**: Cada paso del cálculo es transparente
- ✅ **Archivos de respaldo**: Los CSV originales sirven como evidencia
- ✅ **Normativa actualizada**: Sigue la normativa fiscal española 2025
- ✅ **Nuevas obligaciones**: Incluye retenciones y obligaciones informativas
- ✅ **Organización por moneda**: Facilita la verificación por parte de Hacienda

## ⚠️ Importante 2025

- **Conserve los archivos CSV originales** como respaldo
- **Verifique las obligaciones informativas** (operaciones > 1000€)
- **Considere las retenciones** en el cálculo final
- **Consulte con un profesional** si tiene dudas específicas
- **Este programa es una herramienta de ayuda**, no sustituye el asesoramiento profesional

## 🆚 Diferencias con 2024

| Aspecto               | 2024          | 2025                |
| --------------------- | ------------- | ------------------- |
| Retenciones en ventas | No            | 3%                  |
| Obligación informar   | No específica | Desde 1000€         |
| Airdrops              | No claro      | Ingresos ordinarios |
| Yield farming         | No claro      | Rendimiento capital |
| DeFi intereses        | No claro      | Rendimiento capital |
| NFTs                  | No específico | Ganancias capital   |

## 🛠️ Desarrollo

### Estructura del Código

```python
class CalculadoraRentaCrypto2025:
    ├── __init__()           # Inicialización y configuración fiscal 2025
    ├── cargar_datos()       # Carga de archivos CSV
    ├── limpiar_datos()      # Limpieza y preparación de datos
    ├── calcular_ganancias_realizadas()  # Cálculo con retenciones 2025
    ├── calcular_ingresos_staking()      # Cálculo con obligaciones 2025
    ├── calcular_impuesto_ganancias()    # Cálculo de impuestos
    ├── generar_reporte_completo()       # Generación de reporte 2025
    ├── generar_reporte_texto()          # Reporte en texto
    └── ejecutar_calculo_completo()      # Ejecución completa
```

### Configuración Fiscal 2025

El programa incluye la configuración fiscal española 2025:

```python
config_fiscal = {
    'tramo_1': {'limite': 6000, 'tipo': 0.09},
    'tramo_2': {'limite': 50000, 'tipo': 0.10},
    'tramo_3': {'limite': 200000, 'tipo': 0.11},
    'tramo_4': {'limite': 300000, 'tipo': 0.12},
    'tramo_5': {'limite': float('inf'), 'tipo': 0.13},
    'retencion_staking': 0.19,
    'exencion_staking': 1000,
    'retencion_ventas': 0.03,      # NUEVO 2025
    'obligacion_informar': 1000,   # NUEVO 2025
    'staking_considerado_rendimiento': True,  # NUEVO 2025
    'airdrop_considerado_ingreso': True,      # NUEVO 2025
    'defi_yield_considerado_rendimiento': True, # NUEVO 2025
}
```

## 🔒 Privacidad de Datos

**Los archivos con tus transacciones reales NO deben subirse a Git.**

El proyecto incluye un `.gitignore` que excluye automáticamente:
- `Realized_Capital_Gains.csv`, `Income_Gains.csv`, `Transactions.csv` (tus datos reales)
- `reporte_renta_2025.json`, `reporte_renta_2025.txt` (informes generados)
- `informe_hacienda_detallado.json`, `informe_hacienda_detallado.txt` (informes detallados)

Solo se incluyen los archivos `sample_*.csv` con datos de ejemplo ficticios.

## 📞 Soporte

Si tiene problemas o preguntas:

1. Verifique que los archivos CSV estén en el formato correcto (ver `sample_*.csv`)
2. Asegúrese de que los archivos se llaman exactamente `Realized_Capital_Gains.csv`, `Income_Gains.csv` y `Transactions.csv`
3. Asegúrese de tener instaladas las dependencias (`pip install -r requirements.txt`)
4. Revise los mensajes de error en la consola
5. Consulte la documentación fiscal oficial 2025

---

**Nota**: Este programa está diseñado para ayudar con la declaración de renta 2024 usando la normativa 2025, pero siempre es recomendable consultar con un profesional fiscal para casos específicos.
