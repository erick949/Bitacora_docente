"""
Bitácora Docente Pro — Punto de entrada principal.
Aplicación de escritorio para registro de actividades docentes
con soporte de evidencias multimedia.

Autor: Equipo de Desarrollo Educativo
Versión: 1.0.0
"""

import sys
import os
from pathlib import Path

# Agregar el directorio raíz al path de Python
BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

from PySide6.QtWidgets import QApplication, QSplashScreen, QLabel
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QColor, QPixmap, QPainter, QLinearGradient

from database.db_manager import initialize_database
from ui.main_window import MainWindow
from ui.theme import COLORS, STYLESHEET


def create_splash_pixmap() -> QPixmap:
    """Crea una pantalla de splash simple con gradiente."""
    px = QPixmap(480, 280)
    px.fill(QColor(COLORS["bg_deep"]))

    painter = QPainter(px)
    painter.setRenderHint(QPainter.Antialiasing)

    # Gradiente de fondo
    grad = QLinearGradient(0, 0, 480, 280)
    grad.setColorAt(0, QColor("#0A0A0F"))
    grad.setColorAt(1, QColor("#0D0D1A"))
    painter.fillRect(0, 0, 480, 280, grad)

    # Borde neón
    painter.setPen(QColor(COLORS["accent_cyan"]))
    from PySide6.QtGui import QPen
    pen = QPen(QColor(COLORS["accent_cyan"]), 2)
    painter.setPen(pen)
    painter.drawRoundedRect(10, 10, 460, 260, 12, 12)

    # Título
    font_big = QFont("Segoe UI", 28, QFont.Bold)
    painter.setFont(font_big)
    painter.setPen(QColor(COLORS["accent_cyan"]))
    painter.drawText(0, 0, 480, 180, Qt.AlignCenter, "◈ BITÁCORA")

    font_sub = QFont("Segoe UI", 13)
    painter.setFont(font_sub)
    painter.setPen(QColor(COLORS["text_secondary"]))
    painter.drawText(0, 130, 480, 60, Qt.AlignCenter, "Registro Docente Profesional")

    font_hint = QFont("Segoe UI", 10)
    painter.setFont(font_hint)
    painter.setPen(QColor(COLORS["text_muted"]))
    painter.drawText(0, 220, 480, 40, Qt.AlignCenter, "Inicializando…")

    painter.end()
    return px


def main():
    """Función principal de la aplicación."""
    # Crear aplicación Qt
    app = QApplication(sys.argv)
    app.setApplicationName("Bitácora Docente Pro")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("Educativo")

    # Aplicar stylesheet global
    app.setStyleSheet(STYLESHEET)

    # Fuente base
    font = QFont("Segoe UI", 13)
    app.setFont(font)

    # Splash screen
    splash = QSplashScreen(create_splash_pixmap())
    splash.show()
    app.processEvents()

    # Inicializar base de datos
    try:
        initialize_database()
    except Exception as e:
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.critical(
            None, "Error de Base de Datos",
            f"No se pudo inicializar la base de datos:\n{e}"
        )
        sys.exit(1)

    # Crear ventana principal
    window = MainWindow()

    # Cerrar splash y mostrar ventana después de 1.2s
    def show_main():
        splash.close()
        window.show()

    QTimer.singleShot(1200, show_main)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
