#!/usr/bin/env python3
"""Todo lo de la revisión nocturna en UN solo comando (24/12): descarga, autorrevisión y asesoras.
No escribe a nadie, no abre chats sin leer y no toca el prompt.   python3 noche.py [--horas 24]
"""
import os
import subprocess
import sys
import time

os.chdir(os.path.dirname(os.path.abspath(__file__)))
horas = float(sys.argv[sys.argv.index("--horas") + 1]) if "--horas" in sys.argv else 24
desde = time.strftime("%Y-%m-%d %H:%M", time.localtime(time.time() - horas * 3600))
for orden in (["descargar_dia.py", "--horas", str(horas), "--salida", "estado/dia.json"],
              ["autorrevision.py", "--archivo", "estado/dia.json", "--desde", desde, "--informe", "estado/informe-dia.md"],
              ["aprender_asesoras.py", "--archivo", "estado/dia.json", "--informe", "estado/asesoras.md"]):
    print("==", orden[0], flush=True)
    r = subprocess.run([sys.executable, *orden])
    if r.returncode:
        sys.exit(f"{orden[0]} falló ({r.returncode}): se detiene aquí")
