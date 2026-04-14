@echo off
chcp 65001 >nul
title Bitácora Docente Pro — Iniciando...
color 0B

echo.
echo  ╔══════════════════════════════════════════╗
echo  ║      BITÁCORA DOCENTE PRO  v1.0.0        ║
echo  ║      Registro Docente Profesional         ║
echo  ╚══════════════════════════════════════════╝
echo.

:: ─── Verificar Python ───────────────────────────────────────────
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo  [ERROR] Python no está instalado o no está en el PATH.
    echo  Descárgalo en: https://www.python.org/downloads/
    echo  Asegúrate de marcar "Add Python to PATH" durante la instalación.
    pause
    exit /b 1
)

for /f "tokens=2" %%v in ('python --version 2^>^&1') do set PYVER=%%v
echo  [OK] Python %PYVER% detectado.

:: ─── Entorno virtual ────────────────────────────────────────────
if not exist ".venv\" (
    echo.
    echo  [INFO] Creando entorno virtual en .venv ...
    python -m venv .venv
    if %errorlevel% neq 0 (
        echo  [ERROR] No se pudo crear el entorno virtual.
        pause
        exit /b 1
    )
    echo  [OK] Entorno virtual creado.
) else (
    echo  [OK] Entorno virtual existente detectado.
)

:: ─── Activar entorno ────────────────────────────────────────────
echo.
echo  [INFO] Activando entorno virtual...
call .venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo  [ERROR] No se pudo activar el entorno virtual.
    pause
    exit /b 1
)
echo  [OK] Entorno virtual activo.

:: ─── Instalar dependencias ──────────────────────────────────────
echo.
echo  [INFO] Verificando e instalando dependencias...
pip install -r requirements.txt --quiet --upgrade
if %errorlevel% neq 0 (
    echo  [ERROR] No se pudieron instalar las dependencias.
    echo  Verifica tu conexión a internet e intenta de nuevo.
    pause
    exit /b 1
)
echo  [OK] Dependencias instaladas correctamente.

:: ─── Crear carpetas necesarias ──────────────────────────────────
if not exist "evidencias\" mkdir evidencias
if not exist "database\"   mkdir database
if not exist "assets\"     mkdir assets

:: ─── Lanzar aplicación ──────────────────────────────────────────
echo.
echo  [INFO] Iniciando Bitácora Docente Pro...
echo  ────────────────────────────────────────────
echo.

python main.py
if %errorlevel% neq 0 (
    echo.
    echo  [ERROR] La aplicación cerró con un error (código: %errorlevel%).
    echo  Revisa los mensajes de error anteriores.
    pause
    exit /b %errorlevel%
)

echo.
echo  [INFO] Aplicación cerrada correctamente.
timeout /t 2 >nul
