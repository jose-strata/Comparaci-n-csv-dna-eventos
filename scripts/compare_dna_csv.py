#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wrapper para ejecutar el comparador DNA original desde una carpeta estandar.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    base_script = (
        project_root / "Comparaci-n-csv-dna-eventos" / "compare_dna_csv.py"
    ).resolve()

    if not base_script.is_file():
        raise SystemExit(f"No encuentro el script base DNA: {base_script}")

    cmd = [sys.executable, str(base_script), *sys.argv[1:]]
    completed = subprocess.run(cmd)
    raise SystemExit(completed.returncode)


if __name__ == "__main__":
    main()
