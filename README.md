# Comparacion CSV DNA / Eventos

Proyecto para comparar dos CSV grandes y validar coincidencia de contenido con reporte HTML.

## Estructura

- `Comparaci-n-csv-dna-eventos/compare_dna_csv.py`: script base existente (motor de comparacion y reporte).
- `scripts/compare_dna_csv.py`: wrapper para ejecutar el comparador DNA desde `scripts/`.
- `scripts/compare_eventos_csv.py`: wrapper para eventos (compara por `customerid`).
- `reports/`: carpeta sugerida para guardar informes HTML.

## Uso rapido

### 1) DNA (script ya desarrollado)

```bash
python scripts/compare_dna_csv.py archivo_original.csv archivo_copia.csv --salida reports/informe_dna.html
```

### 2) Eventos (nuevo)

Por defecto el informe se guarda en `reports/eventos/{tipo}/informe_{fecha}.html` y **pisa** el archivo si ya existe (siempre queda el ultimo run). `--fecha` (YYYYMMDD) y `--tipo` (`topup`, `low`, `adj`) se pueden omitir si el nombre del CSV trae el patron `*_ev_<tipo>_<fecha>.csv` (ej. `cwc_ev_topup_20260426.csv`; `norech_ev_top_*` se interpreta como topup).

```bash
python scripts/compare_eventos_csv.py cwc_ev_lowbalance_20260426.csv norech_ev_low_20260426.csv
```

Top up (explicito por si el nombre no deja inferir bien):

```bash
python scripts/compare_eventos_csv.py cwc_ev_topup_20260426.csv norech_ev_top_20260426.csv --fecha 20260426 --tipo topup
```

Notas del wrapper de eventos:
- Fuerza comparacion por `customerid` usando `--por-clave customerid`.
- Excluye por defecto `y,m,d` (columnas extra frecuentes en algunos export de eventos).
- Puedes cambiar columnas excluidas con `--excluir-columnas`.
- Ruta custom del HTML: `--salida ruta/completa/informe.html`.

Ejemplo:

```bash
python scripts/compare_eventos_csv.py a.csv b.csv --fecha 20260426 --tipo low --excluir-columnas y,m,d,year,month,day
```

## Resultado

- Se genera un HTML con:
  - estado de coincidencia/no coincidencia,
  - porcentaje de match,
  - diferencias por cliente (`customerid`) cuando aplica.
- En consola tambien se imprime JSON con el resumen tecnico.

## Recomendacion operativa

1. Ejecuta primero con defaults.
2. Si no da 100%, revisa en el reporte:
   - clientes solo en un archivo,
   - clientes con datos distintos,
   - columnas con formatos diferentes.
3. Ajusta `--excluir-columnas` solo si la diferencia es tecnica y no de negocio.
