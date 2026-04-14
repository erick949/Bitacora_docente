"""
Widgets reutilizables de la UI.
Toast de notificaciones, panel de evidencias, zona drag-drop.
"""

import os
from pathlib import Path
from typing import List, Callable

from PySide6.QtWidgets import (
    QWidget, QLabel, QHBoxLayout, QVBoxLayout, QPushButton,
    QFrame, QListWidget, QListWidgetItem, QFileDialog,
    QSizePolicy, QAbstractItemView, QMessageBox,
)
from PySide6.QtCore import (
    Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect,
    Signal, QSize, QMimeData, QUrl,
)
from PySide6.QtGui import QFont, QColor, QPainter, QIcon, QPixmap, QPen

from ui.theme import COLORS


# ──────────────────────────────────────────────────────────────────────
# ÍCONOS SVG INLINE (sin archivos externos)
# ──────────────────────────────────────────────────────────────────────

def _make_pixmap(svg_data: str, size: int = 20) -> QPixmap:
    """Convierte SVG string a QPixmap."""
    from PySide6.QtSvg import QSvgRenderer
    from PySide6.QtCore import QByteArray
    renderer = QSvgRenderer(QByteArray(svg_data.encode()))
    px = QPixmap(size, size)
    px.fill(Qt.transparent)
    painter = QPainter(px)
    renderer.render(painter)
    painter.end()
    return px


ICONS = {
    "imagen": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#00D4FF" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg>',
    "pdf":    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#FF3366" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="9" y1="13" x2="15" y2="13"/><line x1="9" y1="17" x2="12" y2="17"/></svg>',
    "word":   '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0066FF" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="9" y1="13" x2="15" y2="13"/></svg>',
    "excel":  '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#00FF88" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="9" y1="13" x2="15" y2="13"/><line x1="9" y1="17" x2="15" y2="17"/></svg>',
    "otro":   '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#8888AA" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>',
    "trash":  '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#FF3366" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v6M14 11v6"/><path d="M9 6V4h6v2"/></svg>',
    "open":   '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#00D4FF" stroke-width="2"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>',
    "attach": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#00D4FF" stroke-width="2"><path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"/></svg>',
    "plus":   '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>',
    "edit":   '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#00D4FF" stroke-width="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>',
    "search": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#8888AA" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
    "export": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>',
    "home":   '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>',
    "list":   '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>',
}


def get_icon(name: str, size: int = 18) -> QIcon:
    """Retorna un QIcon desde los SVGs inline."""
    svg = ICONS.get(name, ICONS["otro"])
    return QIcon(_make_pixmap(svg, size))


# ──────────────────────────────────────────────────────────────────────
# TOAST NOTIFICATION
# ──────────────────────────────────────────────────────────────────────

class Toast(QWidget):
    """Notificación flotante tipo toast que desaparece automáticamente."""

    def __init__(self, parent, message: str, tipo: str = "success"):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        # Color según tipo
        color_map = {
            "success": COLORS["accent_green"],
            "error":   COLORS["accent_red"],
            "info":    COLORS["accent_cyan"],
            "warning": COLORS["accent_yellow"],
        }
        color = color_map.get(tipo, COLORS["accent_cyan"])

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(10)

        # Indicador de color
        dot = QLabel("●")
        dot.setStyleSheet(f"color: {color}; font-size: 12px;")
        layout.addWidget(dot)

        # Mensaje
        lbl = QLabel(message)
        lbl.setStyleSheet(f"""
            color: {COLORS['text_primary']};
            font-size: 13px;
            font-weight: 500;
        """)
        lbl.setWordWrap(True)
        layout.addWidget(lbl)

        self.setStyleSheet(f"""
            QWidget {{
                background-color: {COLORS['bg_elevated']};
                border: 1px solid {color};
                border-radius: 10px;
            }}
        """)

        self.setFixedWidth(340)
        self.adjustSize()

        # Posicionar en la esquina inferior derecha del padre
        if parent:
            parent_rect = parent.rect()
            x = parent_rect.width() - self.width() - 20
            y = parent_rect.height() - self.height() - 40
            self.move(x, y)

        # Auto-cerrar después de 3s
        QTimer.singleShot(3000, self.close)
        self.show()


def show_toast(parent, message: str, tipo: str = "success"):
    """Función helper para mostrar toasts."""
    Toast(parent, message, tipo)


# ──────────────────────────────────────────────────────────────────────
# ZONA DRAG & DROP
# ──────────────────────────────────────────────────────────────────────

class DropZone(QWidget):
    """
    Área que acepta archivos arrastrados.
    Emite la señal `files_dropped` con lista de rutas.
    """
    files_dropped = Signal(list)

    TIPOS_VALIDOS = {
        ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp",
        ".pdf", ".doc", ".docx", ".xls", ".xlsx"
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self._drag_over = False
        self.setMinimumHeight(80)
        self.setCursor(Qt.PointingHandCursor)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(6)

        self.icon_label = QLabel("📎")
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setStyleSheet("font-size: 22px; background: transparent;")
        layout.addWidget(self.icon_label)

        self.text_label = QLabel("Arrastra archivos aquí o haz clic para adjuntar")
        self.text_label.setAlignment(Qt.AlignCenter)
        self.text_label.setStyleSheet(f"""
            color: {COLORS['text_secondary']};
            font-size: 12px;
            background: transparent;
        """)
        layout.addWidget(self.text_label)

        self.hint_label = QLabel("JPG · PNG · PDF · DOCX · XLSX")
        self.hint_label.setAlignment(Qt.AlignCenter)
        self.hint_label.setStyleSheet(f"""
            color: {COLORS['text_muted']};
            font-size: 11px;
            letter-spacing: 1px;
            background: transparent;
        """)
        layout.addWidget(self.hint_label)

        self._update_style()

    def _update_style(self):
        if self._drag_over:
            border_color = COLORS["accent_cyan"]
            bg = "rgba(0, 212, 255, 0.05)"
        else:
            border_color = COLORS["border"]
            bg = COLORS["bg_input"]

        self.setStyleSheet(f"""
            DropZone {{
                background-color: {bg};
                border: 2px dashed {border_color};
                border-radius: 10px;
            }}
        """)

    def mousePressEvent(self, event):
        """Abrir diálogo de archivos al hacer clic."""
        if event.button() == Qt.LeftButton:
            self._open_file_dialog()

    def _open_file_dialog(self):
        filtros = (
            "Archivos soportados (*.jpg *.jpeg *.png *.gif *.bmp *.pdf "
            "*.doc *.docx *.xls *.xlsx);;"
            "Imágenes (*.jpg *.jpeg *.png *.gif *.bmp);;"
            "PDF (*.pdf);;"
            "Documentos Word (*.doc *.docx);;"
            "Excel (*.xls *.xlsx);;"
            "Todos los archivos (*)"
        )
        rutas, _ = QFileDialog.getOpenFileNames(
            self, "Seleccionar evidencias", "", filtros
        )
        if rutas:
            self.files_dropped.emit(rutas)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self._drag_over = True
            self._update_style()

    def dragLeaveEvent(self, event):
        self._drag_over = False
        self._update_style()

    def dropEvent(self, event):
        self._drag_over = False
        self._update_style()
        urls = event.mimeData().urls()
        rutas = []
        for url in urls:
            path = url.toLocalFile()
            ext = Path(path).suffix.lower()
            if ext in self.TIPOS_VALIDOS:
                rutas.append(path)
        if rutas:
            self.files_dropped.emit(rutas)
        event.acceptProposedAction()


# ──────────────────────────────────────────────────────────────────────
# PANEL DE EVIDENCIAS
# ──────────────────────────────────────────────────────────────────────

class EvidenciaItem(QFrame):
    """
    Widget de una sola evidencia con botones de abrir y eliminar.
    """
    eliminar_solicitado = Signal(int)  # id de la evidencia

    def __init__(self, evidencia, parent=None):
        super().__init__(parent)
        self.evidencia = evidencia
        self.setObjectName("card")
        self.setFixedHeight(52)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(8)

        # Ícono de tipo
        icono_lbl = QLabel()
        icono_lbl.setPixmap(
            _make_pixmap(ICONS.get(evidencia.icono_tipo, ICONS["otro"]), 20)
        )
        icono_lbl.setFixedSize(24, 24)
        icono_lbl.setStyleSheet("background: transparent;")
        layout.addWidget(icono_lbl)

        # Nombre y tamaño
        info_layout = QVBoxLayout()
        info_layout.setSpacing(0)
        info_layout.setContentsMargins(0, 0, 0, 0)

        nombre_lbl = QLabel(evidencia.nombre_original)
        nombre_lbl.setStyleSheet(f"""
            color: {COLORS['text_primary']};
            font-size: 12px;
            font-weight: 500;
            background: transparent;
        """)
        nombre_lbl.setMaximumWidth(200)
        nombre_lbl.setToolTip(evidencia.nombre_original)
        info_layout.addWidget(nombre_lbl)

        tamanio_lbl = QLabel(evidencia.tamanio_legible)
        tamanio_lbl.setStyleSheet(f"""
            color: {COLORS['text_muted']};
            font-size: 10px;
            background: transparent;
        """)
        info_layout.addWidget(tamanio_lbl)

        layout.addLayout(info_layout)
        layout.addStretch()

        # Botón abrir
        btn_abrir = QPushButton()
        btn_abrir.setObjectName("btn_icon")
        btn_abrir.setIcon(get_icon("open", 16))
        btn_abrir.setIconSize(QSize(16, 16))
        btn_abrir.setToolTip("Abrir archivo")
        btn_abrir.setFixedSize(28, 28)
        btn_abrir.clicked.connect(self._abrir_archivo)
        layout.addWidget(btn_abrir)

        # Botón eliminar
        btn_eliminar = QPushButton()
        btn_eliminar.setObjectName("btn_icon")
        btn_eliminar.setIcon(get_icon("trash", 16))
        btn_eliminar.setIconSize(QSize(16, 16))
        btn_eliminar.setToolTip("Eliminar evidencia")
        btn_eliminar.setFixedSize(28, 28)
        btn_eliminar.clicked.connect(lambda: self.eliminar_solicitado.emit(evidencia.id))
        layout.addWidget(btn_eliminar)

        self.setStyleSheet(f"""
            QFrame#card {{
                background-color: {COLORS['bg_elevated']};
                border: 1px solid {COLORS['border']};
                border-radius: 8px;
            }}
            QFrame#card:hover {{
                border-color: {COLORS['accent_cyan']};
            }}
        """)

    def _abrir_archivo(self):
        """Abre el archivo con la aplicación predeterminada del SO."""
        import subprocess, sys
        ruta = self.evidencia.ruta_archivo
        if not os.path.exists(ruta):
            QMessageBox.warning(self, "Archivo no encontrado",
                               f"El archivo ya no existe:\n{ruta}")
            return
        if sys.platform == "win32":
            os.startfile(ruta)
        elif sys.platform == "darwin":
            subprocess.run(["open", ruta])
        else:
            subprocess.run(["xdg-open", ruta])


class PanelEvidencias(QWidget):
    """
    Panel completo de gestión de evidencias para un registro.
    Incluye zona drag-drop y lista de archivos adjuntos.
    """
    evidencia_eliminada = Signal(int)
    archivos_agregados = Signal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._items: list = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # Encabezado
        header = QHBoxLayout()
        titulo = QLabel("EVIDENCIAS")
        titulo.setObjectName("label_section")
        header.addWidget(titulo)
        header.addStretch()

        self.contador_lbl = QLabel("0 archivos")
        self.contador_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px;")
        header.addWidget(self.contador_lbl)
        layout.addLayout(header)

        # Zona drop
        self.drop_zone = DropZone()
        self.drop_zone.files_dropped.connect(self._on_files_dropped)
        layout.addWidget(self.drop_zone)

        # Lista de evidencias
        self.lista_frame = QVBoxLayout()
        self.lista_frame.setSpacing(4)
        self.lista_frame.setContentsMargins(0, 0, 0, 0)
        layout.addLayout(self.lista_frame)

        layout.addStretch()

    def cargar_evidencias(self, evidencias: list):
        """Reemplaza la lista con las evidencias proporcionadas."""
        self._limpiar_lista()
        for ev in evidencias:
            self._agregar_item(ev)
        self._actualizar_contador()

    def _on_files_dropped(self, rutas: list):
        self.archivos_agregados.emit(rutas)

    def _agregar_item(self, evidencia):
        item_widget = EvidenciaItem(evidencia)
        item_widget.eliminar_solicitado.connect(self._on_eliminar)
        self.lista_frame.addWidget(item_widget)
        self._items.append(item_widget)
        self._actualizar_contador()

    def _on_eliminar(self, evidencia_id: int):
        respuesta = QMessageBox.question(
            self, "Eliminar evidencia",
            "¿Eliminar esta evidencia? Esta acción no se puede deshacer.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if respuesta == QMessageBox.Yes:
            self.evidencia_eliminada.emit(evidencia_id)

    def _limpiar_lista(self):
        for item in self._items:
            self.lista_frame.removeWidget(item)
            item.deleteLater()
        self._items.clear()
        self._actualizar_contador()

    def _actualizar_contador(self):
        n = len(self._items)
        self.contador_lbl.setText(f"{n} archivo{'s' if n != 1 else ''}")


# ──────────────────────────────────────────────────────────────────────
# CAMPO CON ETIQUETA (helper)
# ──────────────────────────────────────────────────────────────────────

class LabeledField(QWidget):
    """Combina un QLabel de etiqueta con cualquier widget de entrada."""

    def __init__(self, label: str, widget: QWidget, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        lbl = QLabel(label)
        lbl.setObjectName("label_field")
        layout.addWidget(lbl)
        layout.addWidget(widget)

        self.input = widget

    def get_widget(self):
        return self.input
