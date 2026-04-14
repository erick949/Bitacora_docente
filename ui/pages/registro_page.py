"""
Página de formulario para crear y editar registros docentes.
Incluye todos los campos y el panel de evidencias.
"""

from datetime import date, datetime
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QTextEdit, QDateEdit, QFrame, QScrollArea,
    QSizePolicy, QGridLayout, QComboBox,
)
from PySide6.QtCore import Qt, Signal, QDate, QSize
from PySide6.QtGui import QFont

from ui.theme import COLORS
from ui.widgets import get_icon, show_toast, PanelEvidencias, LabeledField
from models.registro_model import Registro
from controllers.registro_controller import RegistroController


# Grupos y asignaturas sugeridos (el docente puede escribir lo que quiera)
GRUPOS_SUGERIDOS = [
    "", "1°A", "1°B", "2°A", "2°B", "3°A", "3°B",
    "4°A", "4°B", "5°A", "5°B", "6°A", "6°B",
    "Taller", "Laboratorio", "Posgrado",
]

ASIGNATURAS_SUGERIDAS = [
    "", "Matemáticas", "Español", "Ciencias Naturales", "Historia",
    "Geografía", "Física", "Química", "Biología", "Inglés",
    "Educación Física", "Arte", "Tecnología", "Programación",
    "Ética", "Filosofía",
]


class RegistroPage(QWidget):
    """Formulario completo para crear o editar un registro docente."""

    registro_guardado = Signal(str)  # mensaje de éxito

    def __init__(self, controller: RegistroController, parent=None):
        super().__init__(parent)
        self.controller = controller
        self._registro_actual: Registro | None = None
        self._evidencias_pendientes: list[str] = []  # rutas a adjuntar al guardar
        self._build_ui()

    def _build_ui(self):
        # Scroll exterior
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        inner = QWidget()
        scroll.setWidget(inner)

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.addWidget(scroll)

        main_layout = QHBoxLayout(inner)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(20)

        # ── FORMULARIO (izquierda) ─────────────────────────
        form_card = QFrame()
        form_card.setObjectName("card")
        form_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        form_layout = QVBoxLayout(form_card)
        form_layout.setContentsMargins(24, 20, 24, 24)
        form_layout.setSpacing(14)

        # Título de sección
        self.form_titulo = QLabel("Nuevo Registro")
        self.form_titulo.setStyleSheet(f"""
            font-size: 16px;
            font-weight: 700;
            color: {COLORS['accent_cyan']};
            margin-bottom: 4px;
        """)
        form_layout.addWidget(self.form_titulo)

        # Separador
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background: {COLORS['border']};")
        form_layout.addWidget(sep)
        form_layout.addSpacing(4)

        # ── FILA 1: Fecha ─────────────────────────────────
        self.fecha_edit = QDateEdit()
        self.fecha_edit.setCalendarPopup(True)
        self.fecha_edit.setDate(QDate.currentDate())
        self.fecha_edit.setDisplayFormat("dd/MM/yyyy")
        self.fecha_edit.setFixedHeight(38)
        form_layout.addWidget(LabeledField("Fecha *", self.fecha_edit))

        # ── FILA 2: Grupo + Asignatura ────────────────────
        row2 = QHBoxLayout()
        row2.setSpacing(14)

        self.grupo_combo = QComboBox()
        self.grupo_combo.setEditable(True)
        self.grupo_combo.addItems(GRUPOS_SUGERIDOS)
        self.grupo_combo.setFixedHeight(38)
        self.grupo_combo.setPlaceholderText("Ej: 3°B")
        row2.addWidget(LabeledField("Grupo *", self.grupo_combo))

        self.asignatura_combo = QComboBox()
        self.asignatura_combo.setEditable(True)
        self.asignatura_combo.addItems(ASIGNATURAS_SUGERIDAS)
        self.asignatura_combo.setFixedHeight(38)
        self.asignatura_combo.setPlaceholderText("Ej: Matemáticas")
        row2.addWidget(LabeledField("Asignatura *", self.asignatura_combo))

        form_layout.addLayout(row2)

        # ── Tema ─────────────────────────────────────────
        self.tema_input = QLineEdit()
        self.tema_input.setPlaceholderText("Ej: Fracciones equivalentes")
        self.tema_input.setFixedHeight(38)
        form_layout.addWidget(LabeledField("Tema *", self.tema_input))

        # ── Actividad ────────────────────────────────────
        self.actividad_input = QTextEdit()
        self.actividad_input.setPlaceholderText(
            "Describe la actividad realizada en clase…"
        )
        self.actividad_input.setFixedHeight(100)
        form_layout.addWidget(LabeledField("Actividad realizada *", self.actividad_input))

        # ── Observaciones ────────────────────────────────
        self.observaciones_input = QTextEdit()
        self.observaciones_input.setPlaceholderText(
            "Anotaciones adicionales, participación, dificultades…"
        )
        self.observaciones_input.setFixedHeight(80)
        form_layout.addWidget(LabeledField("Observaciones", self.observaciones_input))

        # ── Seguimiento ──────────────────────────────────
        self.seguimiento_input = QTextEdit()
        self.seguimiento_input.setPlaceholderText(
            "Acciones de seguimiento, tarea asignada, próxima clase…"
        )
        self.seguimiento_input.setFixedHeight(80)
        form_layout.addWidget(LabeledField("Seguimiento", self.seguimiento_input))

        form_layout.addSpacing(8)

        # ── Botones ──────────────────────────────────────
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_cancelar = QPushButton("Cancelar")
        self.btn_cancelar.setFixedHeight(38)
        self.btn_cancelar.setCursor(Qt.PointingHandCursor)
        self.btn_cancelar.clicked.connect(self._cancelar)
        btn_row.addWidget(self.btn_cancelar)

        btn_row.addStretch()

        self.btn_guardar = QPushButton("  Guardar Registro")
        self.btn_guardar.setObjectName("btn_primary")
        self.btn_guardar.setIcon(get_icon("plus", 15))
        self.btn_guardar.setIconSize(QSize(15, 15))
        self.btn_guardar.setFixedHeight(38)
        self.btn_guardar.setCursor(Qt.PointingHandCursor)
        self.btn_guardar.clicked.connect(self._guardar)
        btn_row.addWidget(self.btn_guardar)

        form_layout.addLayout(btn_row)
        main_layout.addWidget(form_card, stretch=3)

        # ── PANEL EVIDENCIAS (derecha) ─────────────────────
        ev_card = QFrame()
        ev_card.setObjectName("card")
        ev_card.setFixedWidth(320)

        ev_layout = QVBoxLayout(ev_card)
        ev_layout.setContentsMargins(20, 20, 20, 20)
        ev_layout.setSpacing(12)

        ev_titulo = QLabel("EVIDENCIAS")
        ev_titulo.setObjectName("label_section")
        ev_layout.addWidget(ev_titulo)

        sep2 = QFrame()
        sep2.setFixedHeight(1)
        sep2.setStyleSheet(f"background: {COLORS['border']};")
        ev_layout.addWidget(sep2)

        self.panel_ev = PanelEvidencias()
        self.panel_ev.archivos_agregados.connect(self._on_archivos_agregados)
        self.panel_ev.evidencia_eliminada.connect(self._on_evidencia_eliminada)
        ev_layout.addWidget(self.panel_ev)
        ev_layout.addStretch()

        # Nota informativa
        nota = QLabel(
            "ℹ Los archivos se guardan localmente en la carpeta evidencias/."
        )
        nota.setStyleSheet(f"""
            color: {COLORS['text_muted']};
            font-size: 10px;
            padding: 8px;
            background: {COLORS['bg_elevated']};
            border-radius: 6px;
        """)
        nota.setWordWrap(True)
        ev_layout.addWidget(nota)

        main_layout.addWidget(ev_card, stretch=0)

    # ──────────────────────────────────────────────────────────────
    # LÓGICA PÚBLICA
    # ──────────────────────────────────────────────────────────────

    def nuevo_registro(self):
        """Limpia el formulario para un nuevo registro."""
        self._registro_actual = None
        self._evidencias_pendientes.clear()
        self._limpiar_form()
        self.form_titulo.setText("Nuevo Registro")
        self.btn_guardar.setText("  Guardar Registro")
        self.panel_ev.cargar_evidencias([])

    def editar_registro(self, registro_id: int):
        """Carga los datos de un registro existente en el formulario."""
        reg = self.controller.obtener_registro(registro_id)
        if not reg:
            show_toast(self.window(), "Registro no encontrado", "error")
            return

        self._registro_actual = reg
        self._evidencias_pendientes.clear()
        self.form_titulo.setText(f"Editar Registro #{reg.id}")
        self.btn_guardar.setText("  Actualizar Registro")

        # Fecha
        try:
            q_date = QDate.fromString(reg.fecha, "dd/MM/yyyy")
            if not q_date.isValid():
                q_date = QDate.fromString(reg.fecha, "yyyy-MM-dd")
            self.fecha_edit.setDate(q_date if q_date.isValid() else QDate.currentDate())
        except Exception:
            self.fecha_edit.setDate(QDate.currentDate())

        self.grupo_combo.setCurrentText(reg.grupo)
        self.asignatura_combo.setCurrentText(reg.asignatura)
        self.tema_input.setText(reg.tema)
        self.actividad_input.setPlainText(reg.actividad)
        self.observaciones_input.setPlainText(reg.observaciones)
        self.seguimiento_input.setPlainText(reg.seguimiento)

        # Cargar evidencias existentes
        evidencias = self.controller.obtener_evidencias(registro_id)
        self.panel_ev.cargar_evidencias(evidencias)

    # ──────────────────────────────────────────────────────────────
    # SEÑALES
    # ──────────────────────────────────────────────────────────────

    def _on_archivos_agregados(self, rutas: list):
        """
        Si hay registro activo, adjunta de inmediato.
        Si es nuevo, los pone en pendientes para después de guardar.
        """
        if self._registro_actual and self._registro_actual.id:
            for ruta in rutas:
                ok, msg, ev = self.controller.agregar_evidencia(
                    self._registro_actual.id, ruta
                )
                if ok:
                    show_toast(self.window(), f"Evidencia agregada: {ev.nombre_original}", "success")
                else:
                    show_toast(self.window(), msg, "error")
            # Recargar lista
            evidencias = self.controller.obtener_evidencias(self._registro_actual.id)
            self.panel_ev.cargar_evidencias(evidencias)
        else:
            # Registro nuevo: posponer hasta guardar
            self._evidencias_pendientes.extend(rutas)
            show_toast(
                self.window(),
                f"{len(rutas)} archivo(s) se adjuntarán al guardar",
                "info",
            )

    def _on_evidencia_eliminada(self, evidencia_id: int):
        ok, msg = self.controller.eliminar_evidencia(evidencia_id)
        show_toast(self.window(), msg, "success" if ok else "error")
        if ok and self._registro_actual:
            evidencias = self.controller.obtener_evidencias(self._registro_actual.id)
            self.panel_ev.cargar_evidencias(evidencias)

    def _guardar(self):
        """Valida y guarda (crear o actualizar) el registro."""
        registro = Registro(
            fecha=self.fecha_edit.date().toString("dd/MM/yyyy"),
            grupo=self.grupo_combo.currentText().strip(),
            asignatura=self.asignatura_combo.currentText().strip(),
            tema=self.tema_input.text().strip(),
            actividad=self.actividad_input.toPlainText().strip(),
            observaciones=self.observaciones_input.toPlainText().strip(),
            seguimiento=self.seguimiento_input.toPlainText().strip(),
        )

        if self._registro_actual:
            # ACTUALIZAR
            registro.id = self._registro_actual.id
            ok, msg = self.controller.actualizar_registro(registro)
        else:
            # CREAR
            ok, msg = self.controller.crear_registro(registro)

        if not ok:
            show_toast(self.window(), msg, "error")
            return

        # Adjuntar evidencias pendientes (solo para nuevos registros)
        for ruta in self._evidencias_pendientes:
            self.controller.agregar_evidencia(registro.id, ruta)
        self._evidencias_pendientes.clear()

        self.registro_guardado.emit(msg)

    def _cancelar(self):
        """Vuelve a la lista sin guardar."""
        from PySide6.QtWidgets import QMessageBox
        if self._hay_cambios():
            resp = QMessageBox.question(
                self, "Descartar cambios",
                "¿Descartar los cambios realizados?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if resp != QMessageBox.Yes:
                return
        # Navegar a lista via señal del padre
        self.registro_guardado.emit("")  # Señal vacía solo para navegar

    def _limpiar_form(self):
        """Resetea todos los campos del formulario."""
        self.fecha_edit.setDate(QDate.currentDate())
        self.grupo_combo.setCurrentIndex(0)
        self.asignatura_combo.setCurrentIndex(0)
        self.tema_input.clear()
        self.actividad_input.clear()
        self.observaciones_input.clear()
        self.seguimiento_input.clear()

    def _hay_cambios(self) -> bool:
        """Verifica si hay contenido en el formulario."""
        return bool(
            self.tema_input.text().strip()
            or self.actividad_input.toPlainText().strip()
        )
