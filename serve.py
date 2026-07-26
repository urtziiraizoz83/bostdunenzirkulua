#!/usr/bin/env python3
"""Prueba local en un solo paso.

Uso:
    python serve.py

Reconstruye el sitio (build.py), lo sirve desde la carpeta dist/ y abre
el navegador. Ctrl+C para parar. No necesitas Go Live ni configurar nada.
"""
import functools
import http.server
import os
import socketserver
import subprocess
import sys
import webbrowser

PORT = 8000
HERE = os.path.dirname(os.path.abspath(__file__))

# 1) Reconstruir el sitio con el intérprete actual (el del venv si está activo).
subprocess.run([sys.executable, "build.py"], cwd=HERE, check=True)

# 2) Servir dist/ como raíz.
os.chdir(HERE)
Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory="dist")
url = f"http://localhost:{PORT}"
print(f"\n  ➜  Sitio disponible en  {url}   (Ctrl+C para parar)\n")
try:
    webbrowser.open(url)
except Exception:
    pass

with socketserver.TCPServer(("", PORT), Handler) as httpd:
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n  Servidor parado.")
