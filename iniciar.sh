#!/bin/bash
# ══════════════════════════════════════════════════════════════
# Bitácora Docente Pro — Script de inicio (Linux / macOS)
# ══════════════════════════════════════════════════════════════

set -e

echo ""
echo "  ╔══════════════════════════════════════════╗"
echo "  ║      BITÁCORA DOCENTE PRO  v1.0.0        ║"
echo "  ╚══════════════════════════════════════════╝"
echo ""

# Directorio del script
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# ─── Verificar Python 3 ────────────────────────────────────────
if ! command -v python3 &>/dev/null; then
    echo "  [ERROR] Python 3 no encontrado. Instálalo desde https://python.org"
    exit 1
fi

PYTHON=$(command -v python3)
echo "  [OK] $($PYTHON --version) en $PYTHON"

# ─── Entorno virtual ──────────────────────────────────────────
if [ ! -d ".venv" ]; then
    echo "  [INFO] Creando entorno virtual..."
    $PYTHON -m venv .venv
    echo "  [OK] Entorno virtual creado."
else
    echo "  [OK] Entorno virtual existente."
fi

source .venv/bin/activate
echo "  [OK] Entorno activado."

# ─── Dependencias ─────────────────────────────────────────────
echo "  [INFO] Instalando dependencias..."
pip install -r requirements.txt --quiet --upgrade
echo "  [OK] Dependencias listas."

# ─── Carpetas ─────────────────────────────────────────────────
mkdir -p evidencias database assets

# ─── Ejecutar ─────────────────────────────────────────────────
echo "  [INFO] Iniciando aplicación..."
echo "  ──────────────────────────────────────────"
echo ""
python main.py
