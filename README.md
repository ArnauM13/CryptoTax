# Calculadora de Impuestos Crypto - Espana

Herramienta open source para calcular la declaracion de la renta sobre criptomonedas segun la normativa fiscal espanola. Genera informes completos para Hacienda.

## Que hace

- Calcula **ganancias y perdidas patrimoniales** por venta de criptomonedas
- Calcula **rendimientos del capital mobiliario** por staking/recompensas
- Aplica **tramos impositivos progresivos** correctos (base del ahorro)
- Genera **4 informes**: resumen (JSON + TXT) + detalle Hacienda (JSON + TXT)
- Configurable por **ano fiscal** (2024, 2025...)
- Todo desde un solo comando

## Como funciona

```
Binance --> CoinTracking/Koinly --> 3 CSVs --> crypto_tax_spain.py --> Informes
```

1. Conectas tu cuenta de Binance a una herramienta de tax reporting (CoinTracking, Koinly, CoinTracker...)
2. Exportas 3 archivos CSV con el formato esperado
3. Los pones en la misma carpeta que el script
4. Ejecutas el programa
5. Obtienes los informes listos para la declaracion

## Instalacion

```bash
git clone https://github.com/ArnauM13/CryptoTax.git
cd CryptoTax
pip install -r requirements.txt
```

## Preparar los datos

### Paso 1: Exportar CSVs desde tu herramienta de tax reporting

Conecta tu cuenta de Binance a [CoinTracking](https://cointracking.info), [Koinly](https://koinly.io) o similar via API. Luego exporta estos 3 archivos:

| Archivo | Contenido |
|---------|-----------|
| `Realized_Capital_Gains.csv` | Ganancias de capital realizadas |
| `Income_Gains.csv` | Ingresos por staking/recompensas |
| `Transactions.csv` | Historial completo de transacciones |

### Paso 2: Formato esperado

Los CSVs deben tener estas columnas exactas (ver archivos `sample_*.csv` como referencia):

**Realized_Capital_Gains.csv:**
```
Currency name, Currency amount, Acquired, Sold, Proceeds (EUR), Cost basis (EUR), Gains (EUR), Holding period (Days), Transaction type, Label
```

**Income_Gains.csv:**
```
Date, Asset, Amount, Price per unit (EUR), Value (EUR), Transaction Type, Label
```

**Transactions.csv:**
```
ID, Date, Type, Label, Sent Amount, Sent Currency, Sent Address, Received Amount, Received Currency, Fee Amount, Fee Currency, Comment
```

### Paso 3: Renombrar y colocar

Renombra los archivos exportados a los nombres exactos de arriba y colocales en la carpeta del proyecto (o usa `--data-dir`).

## Uso

### Ejecucion simple (ano fiscal anterior por defecto)

```bash
python crypto_tax_spain.py
```

### Especificar ano fiscal

```bash
python crypto_tax_spain.py --year 2024
```

### Opciones avanzadas

```bash
python crypto_tax_spain.py --year 2024 --data-dir ./mis_datos --output-dir ./informes
```

| Opcion | Descripcion | Default |
|--------|-------------|---------|
| `--year` | Ano fiscal a declarar | Ano actual - 1 |
| `--data-dir` | Directorio con los CSVs | `.` (directorio actual) |
| `--output-dir` | Directorio para los informes | `.` (directorio actual) |

## Archivos generados

El programa genera 4 archivos:

| Archivo | Contenido |
|---------|-----------|
| `reporte_renta_{year}.json` | Resumen estructurado (JSON) |
| `reporte_renta_{year}.txt` | Resumen legible (texto) |
| `informe_hacienda_{year}.json` | Detalle por transaccion (JSON) |
| `informe_hacienda_{year}.txt` | Detalle para Hacienda (texto) |

## Tramos fiscales

### Ganancias patrimoniales (normativa 2025, para renta 2024)

| Tramo | Tipo |
|-------|------|
| 0 - 6.000 EUR | 19% |
| 6.000 - 50.000 EUR | 21% |
| 50.000 - 200.000 EUR | 23% |
| 200.000 - 300.000 EUR | 27% |
| > 300.000 EUR | 28% |

### Rendimientos del capital mobiliario (staking)

Mismos tramos que ganancias patrimoniales (base imponible del ahorro).

### Normativa 2026 (para renta 2025)

| Tramo | Ganancias | Staking |
|-------|-----------|---------|
| 0 - 6.000 EUR | 9% | 19% |
| 6.000 - 50.000 EUR | 10% | 21% |
| 50.000 - 200.000 EUR | 11% | 23% |
| 200.000 - 300.000 EUR | 12% | 26% |
| > 300.000 EUR | 13% | 26% |

## Anadir nuevos anos fiscales

Edita el diccionario `TAX_CONFIG` en `crypto_tax_spain.py`:

```python
TAX_CONFIG = {
    2026: {  # Normativa para declarar renta 2025
        "capital_gains_brackets": [
            (6_000, 0.19),
            (50_000, 0.21),
            ...
        ],
        "capital_income_brackets": [...],
        "withholding_staking": 0.19,
        "staking_exemption": 0,
        "sales_withholding": 0,
        "reporting_threshold": 1_000,
    },
}
```

## Ejemplo de salida

```
Calculadora de Impuestos Crypto - Espana
Periodo fiscal: 2024 | Normativa: 2025

================================================================================
DECLARACION DE RENTA 2024 - CRIPTOMONEDAS (NORMATIVA 2025)
================================================================================

1. GANANCIAS/PERDIDAS REALIZADAS
----------------------------------------
Total ingresos por ventas: 7,980.00E
Total coste de adquisicion: 5,645.00E
Ganancias netas realizadas: 2,335.00E
  - Ganancias: 2,435.00E
  - Perdidas: -100.00E

2. INGRESOS POR STAKING/RECOMPENSAS
----------------------------------------
Total ingresos por staking: 125.31E
Base imponible staking: 125.31E

3. CALCULO DE IMPUESTOS
----------------------------------------
Impuesto sobre Ganancias de Capital:
  Base imponible: 2,335.00E
    0E - 6,000E (19.0%): 443.65E
  Total impuesto: 443.65E

Impuesto sobre Rendimientos de Capital (Staking):
  Base imponible: 125.31E
    0E - 6,000E (19.0%): 23.81E
  Total impuesto: 23.81E

5. RESUMEN FINAL
----------------------------------------
IMPUESTO FINAL A PAGAR: 443.65E
```

## Privacidad

**Tus datos reales NUNCA se suben a Git.**

El `.gitignore` excluye automaticamente:
- Los CSVs con tus transacciones reales
- Todos los informes generados (`reporte_renta_*`, `informe_hacienda_*`)

Solo se incluyen los archivos `sample_*.csv` con datos ficticios como referencia.

## Importante

- Este programa es una **herramienta de ayuda**, no sustituye el asesoramiento profesional
- **Conserva los archivos CSV originales** como respaldo (Hacienda puede requerir 4 anos)
- Los tramos fiscales pueden cambiar cada ano: verifica siempre con la normativa vigente
- Los calculos asumen que los CSVs de entrada son correctos (FIFO ya aplicado por la herramienta de tax reporting)

## Licencia

MIT
