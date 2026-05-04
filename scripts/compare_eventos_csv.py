#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wrapper para comparar CSV de eventos reutilizando compare_dna_csv.py.

Objetivo:
- Comparar por customerid (ID de cliente).
- Mantener el mismo reporte HTML y JSON del script base.
- Informe por defecto: reports/eventos/{tipo}/informe_{fecha}.html (sobrescribe si existe).
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

TIPOS = ("topup", "low", "adj")


def _norm_tipo(raw: str) -> str | None:
    r = raw.strip().lower()
    if r in ("topup", "top"):
        return "topup"
    if r in ("low", "lowbalance"):
        return "low"
    if r == "adj" or r.startswith("adj"):
        return "adj"
    return None


def infer_fecha_tipo(path: Path) -> tuple[str | None, str | None]:
    """
    Intenta extraer YYYYMMDD y tipo desde nombres tipo:
    cwc_ev_topup_20260426.csv, norech_ev_top_20260426.csv
    """
    stem = path.stem
    m_date = re.search(r"_(\d{8})$", stem)
    fecha = m_date.group(1) if m_date else None
    m_ev = re.search(r"_ev_(.+?)_(\d{8})$", stem, flags=re.IGNORECASE)
    if not m_ev:
        return fecha, None
    slug = m_ev.group(1)
    if not fecha:
        fecha = m_ev.group(2)
    return fecha, _norm_tipo(slug)


def resolve_salida(
    project_root: Path,
    salida_explicit: str | None,
    fecha: str,
    tipo: str,
) -> Path:
    if salida_explicit:
        out = Path(salida_explicit)
        if not out.is_absolute():
            out = project_root / out
        return out.resolve()
    sub = project_root / "reports" / "eventos" / tipo
    return (sub / f"informe_{fecha}.html").resolve()


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Compara dos CSV de eventos por customerid y genera informe HTML."
    )
    p.add_argument("original", help="CSV original de eventos (referencia)")
    p.add_argument("copia", help="CSV copia de eventos (a validar)")
    p.add_argument(
        "--fecha",
        default=None,
        metavar="YYYYMMDD",
        help="Fecha del lote (ej. 20260426). Si se omite, se intenta leer del nombre del CSV.",
    )
    p.add_argument(
        "--tipo",
        default=None,
        choices=TIPOS,
        help="Tipo de evento: topup, low o adj. Si se omite, se intenta inferir del nombre (ej. topup, top, lowbalance).",
    )
    p.add_argument(
        "--salida",
        default=None,
        help=(
            "Ruta del informe HTML. Si se omite: "
            "reports/eventos/{tipo}/informe_{fecha}.html (pisa el archivo si ya existe)."
        ),
    )
    p.add_argument("--encoding", default="utf-8-sig", help="Codificacion (default utf-8-sig)")
    p.add_argument(
        "--max-muestras",
        type=int,
        default=200,
        help="Maximo de muestras de diferencias (default 200)",
    )
    p.add_argument(
        "--max-columnas-detalle",
        type=int,
        default=25,
        help="Maximo de columnas distintas por cliente en detalle (default 25)",
    )
    p.add_argument(
        "--max-filas-por-cliente",
        type=int,
        default=20,
        help="Maximo de filas por customerid para detalle (default 20)",
    )
    p.add_argument(
        "--excluir-columnas",
        default="y,m,d",
        metavar="NOMBRES",
        help=(
            "Columnas a excluir separadas por coma. "
            "Default: y,m,d (columnas extra frecuentes en eventos)."
        ),
    )
    p.add_argument(
        "--script-base",
        default="Comparaci-n-csv-dna-eventos/compare_dna_csv.py",
        help="Ruta al script base de comparacion (default: compare_dna_csv.py existente)",
    )
    return p


def main() -> None:
    args = build_parser().parse_args()
    project_root = Path(__file__).resolve().parents[1]
    base_script = (project_root / args.script_base).resolve()

    if not base_script.is_file():
        raise SystemExit(f"No encuentro el script base: {base_script}")

    orig = Path(args.original).resolve()
    copia = Path(args.copia).resolve()
    if not orig.is_file():
        raise SystemExit(f"No existe el archivo original: {orig}")
    if not copia.is_file():
        raise SystemExit(f"No existe el archivo copia: {copia}")

    fecha = args.fecha
    tipo = args.tipo
    fi, ti = infer_fecha_tipo(orig)
    if not fecha:
        fecha = fi
    if not fecha:
        fc, _ = infer_fecha_tipo(copia)
        fecha = fc
    if not tipo:
        tipo = ti
    if not tipo:
        _, tc = infer_fecha_tipo(copia)
        tipo = tc

    if not fecha or not tipo:
        raise SystemExit(
            "No se pudo inferir --fecha y/o --tipo desde los nombres de archivo. "
            "Pasalos explicito, por ejemplo: --fecha 20260426 --tipo topup"
        )

    out_path = resolve_salida(project_root, args.salida, fecha, tipo)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable,
        str(base_script),
        str(orig),
        str(copia),
        "--salida",
        str(out_path),
        "--encoding",
        args.encoding,
        "--por-clave",
        "customerid",
        "--max-muestras",
        str(args.max_muestras),
        "--max-columnas-detalle",
        str(args.max_columnas_detalle),
        "--max-filas-por-cliente",
        str(args.max_filas_por_cliente),
    ]

    if args.excluir_columnas and args.excluir_columnas.strip():
        cmd.extend(["--excluir-columnas", args.excluir_columnas])

    print(f"Informe (sobrescribe si existe): {out_path}", file=sys.stderr)
    completed = subprocess.run(cmd)
    raise SystemExit(completed.returncode)


if __name__ == "__main__":
    main()
