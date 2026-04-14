"""
Ventana principal de la aplicación Bitácora Docente.
Incluye sidebar de navegación y páginas apiladas.
"""

from datetime import datetime
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QFrame, QStackedWidget, QSizePolicy,
    QSpacerItem,
)
from PySide6.QtCore import Qt, QSize, QTimer
from PySide6.QtGui import QFont, QIcon

from ui.theme import COLORS, STYLESHEET
from ui.widgets import get_icon, show_toast
from ui.pages.lista_page import ListaPage
from ui.pages.registro_page import RegistroPage
from ui.pages.busqueda_page import BusquedaPage
from controllers.registro_controller import RegistroController


class MainWindow(QMainWindow):
    """Ventana principal con sidebar lateral y área de contenido."""

    def __init__(self):
        super().__init__()
        self.controller = RegistroController()
        self._setup_window()
        self._build_ui()
        self._connect_signals()
        self._nav_buttons = {}
        self._setup_nav()

    def _setup_window(self):
        self.setWindowTitle("Bitácora Docente Pro")
        self.setMinimumSize(1200, 750)
        self.resize(1380, 820)
        self.setStyleSheet(STYLESHEET)

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        # Layout raíz: sidebar | contenido
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ── SIDEBAR ────────────────────────────────────────
        self.sidebar = self._build_sidebar()
        root_layout.addWidget(self.sidebar)

        # ── ÁREA PRINCIPAL ─────────────────────────────────
        main_area = QVBoxLayout()
        main_area.setContentsMargins(0, 0, 0, 0)
        main_area.setSpacing(0)

        # Topbar
        self.topbar = self._build_topbar()
        main_area.addWidget(self.topbar)

        # Páginas
        self.stack = QStackedWidget()
        self.page_lista = ListaPage(self.controller)
        self.page_registro = RegistroPage(self.controller)
        self.page_busqueda = BusquedaPage(self.controller)

        self.stack.addWidget(self.page_lista)       # índice 0
        self.stack.addWidget(self.page_registro)    # índice 1
        self.stack.addWidget(self.page_busqueda)    # índice 2

        main_area.addWidget(self.stack)

        # Barra de estado
        self.statusbar_frame = self._build_statusbar()
        main_area.addWidget(self.statusbar_frame)

        root_layout.addLayout(main_area)

    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(12, 20, 12, 20)
        layout.setSpacing(4)

        # Logo / título
        logo_lbl = QLabel("◈ BITÁCORA")
        logo_lbl.setObjectName("label_title")
        logo_lbl.setStyleSheet(f"""
            font-size: 17px;
            font-weight: 900;
            color: {COLORS['accent_cyan']};
            letter-spacing: 3px;
            padding: 0 4px;
        """)
        layout.addWidget(logo_lbl)

        sub_lbl = QLabel("Registro Docente Pro")
        sub_lbl.setObjectName("label_subtitle")
        sub_lbl.setStyleSheet(f"""
            color: {COLORS['text_muted']};
            font-size: 10px;
            letter-spacing: 1px;
            padding: 0 4px;
            margin-bottom: 16px;
        """)
        layout.addWidget(sub_lbl)

        # Divisor
        div = QFrame()
        div.setObjectName("divider")
        div.setFixedHeight(1)
        div.setStyleSheet(f"background: {COLORS['border']};")
        layout.addWidget(div)
        layout.addSpacing(12)

        # Sección nav label
        nav_lbl = QLabel("NAVEGACIÓN")
        nav_lbl.setObjectName("label_section")
        nav_lbl.setStyleSheet(f"""
            color: {COLORS['text_muted']};
            font-size: 10px;
            letter-spacing: 2px;
            padding: 0 4px;
            margin-bottom: 4px;
        """)
        layout.addWidget(nav_lbl)

        # Botones de navegación (se configuran en _setup_nav)
        self.btn_lista    = self._make_nav_btn("  Lista de Registros", "list")
        self.btn_nuevo    = self._make_nav_btn("  Nuevo Registro",     "plus")
        self.btn_busqueda = self._make_nav_btn("  Búsqueda",           "search")

        layout.addWidget(self.btn_lista)
        layout.addWidget(self.btn_nuevo)
        layout.addWidget(self.btn_busqueda)

        layout.addStretch()

        # Divisor inferior
        div2 = QFrame()
        div2.setObjectName("divider")
        div2.setFixedHeight(1)
        div2.setStyleSheet(f"background: {COLORS['border']};")
        layout.addWidget(div2)
        layout.addSpacing(8)

        # Versión
        ver_lbl = QLabel("v1.0.0  •  2025")
        ver_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 10px; padding: 0 4px;")
        layout.addWidget(ver_lbl)

        return sidebar

    def _make_nav_btn(self, text: str, icon_name: str) -> QPushButton:
        btn = QPushButton(text)
        btn.setObjectName("sidebar_btn")
        btn.setIcon(get_icon(icon_name, 16))
        btn.setIconSize(QSize(16, 16))
        btn.setCursor(Qt.PointingHandCursor)
        return btn

    def _build_topbar(self) -> QFrame:
        frame = QFrame()
        frame.setObjectName("topbar")

        layout = QHBoxLayout(frame)
        layout.setContentsMargins(24, 0, 24, 0)

        self.topbar_title = QLabel("Lista de Registros")
        self.topbar_title.setStyleSheet(f"""
            font-size: 18px;
            font-weight: 700;
            color: {COLORS['text_primary']};
        """)
        layout.addWidget(self.topbar_title)
        layout.addStretch()

        # Fecha/hora en topbar
        self.clock_label = QLabel()
        self.clock_label.setStyleSheet(f"""
            color: {COLORS['text_muted']};
            font-size: 12px;
            font-family: 'Consolas', monospace;
        """)
        layout.addWidget(self.clock_label)

        # Actualizar reloj cada segundo
        self._clock_timer = QTimer(self)
        self._clock_timer.timeout.connect(self._update_clock)
        self._clock_timer.start(1000)
        self._update_clock()

        return frame

    def _build_statusbar(self) -> QFrame:
        frame = QFrame()
        frame.setObjectName("status_bar")

        layout = QHBoxLayout(frame)
        layout.setContentsMargins(20, 0, 20, 0)

        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet(f"color: {COLORS['accent_green']}; font-size: 10px;")
        layout.addWidget(self.status_dot)

        self.status_msg = QLabel("Listo")
        self.status_msg.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px;")
        layout.addWidget(self.status_msg)
        layout.addStretch()

        db_lbl = QLabel("SQLite  •  Local")
        db_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 10px;")
        layout.addWidget(db_lbl)

        return frame

    def _setup_nav(self):
        """Conecta botones de navegación."""
        self._nav_map = {
            self.btn_lista:    (0, "Lista de Registros"),
            self.btn_nuevo:    (1, "Nuevo Registro"),
            self.btn_busqueda: (2, "Búsqueda de Registros"),
        }
        for btn, (idx, title) in self._nav_map.items():
            btn.clicked.connect(lambda _, i=idx, t=title, b=btn: self._navigate(i, t, b))

        # Activar lista por defecto
        self._navigate(0, "Lista de Registros", self.btn_lista)

    def _navigate(self, index: int, title: str, active_btn: QPushButton):
        """Cambia de página y actualiza el estado visual del sidebar."""
        self.stack.setCurrentIndex(index)
        self.topbar_title.setText(title)

        # Refrescar la página si es lista
        if index == 0:
            self.page_lista.refrescar()
        elif index == 1:
            self.page_registro.nuevo_registro()

        # Actualizar estilos de botones
        for btn in self._nav_map.keys():
            if btn is active_btn:
                btn.setObjectName("sidebar_btn_active")
            else:
                btn.setObjectName("sidebar_btn")
            btn.setStyle(btn.style())  # Forzar re-estilo

    def _connect_signals(self):
        """Conecta señales entre páginas."""
        # Cuando se guarda un registro, volver a lista
        self.page_registro.registro_guardado.connect(self._on_registro_guardado)
        # Cuando se pide editar desde lista
        self.page_lista.editar_solicitado.connect(self._on_editar_registro)
        self.page_lista.nuevo_solicitado.connect(
            lambda: self._navigate(1, "Nuevo Registro", self.btn_nuevo)
        )

    def _on_registro_guardado(self, mensaje: str):
        self._navigate(0, "Lista de Registros", self.btn_lista)
        self.set_status(mensaje, "success")
        show_toast(self, mensaje, "success")

    def _on_editar_registro(self, registro_id: int):
        self.page_registro.editar_registro(registro_id)
        self._navigate(1, "Editar Registro", self.btn_nuevo)

    def set_status(self, mensaje: str, tipo: str = "info"):
        self.status_msg.setText(mensaje)
        color_map = {
            "success": COLORS["accent_green"],
            "error":   COLORS["accent_red"],
            "info":    COLORS["text_muted"],
        }
        self.status_dot.setStyleSheet(
            f"color: {color_map.get(tipo, COLORS['text_muted'])}; font-size: 10px;"
        )

    def _update_clock(self):
        now = datetime.now()
        self.clock_label.setText(now.strftime("%A, %d %b %Y  %H:%M:%S"))
