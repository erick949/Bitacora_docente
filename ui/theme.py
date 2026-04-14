"""
Tema visual de la aplicación.
Paleta oscura futurista con acentos neón cian/azul.
"""

# ──────────────────────────────────────────────────────────────────
# PALETA DE COLORES
# ──────────────────────────────────────────────────────────────────
COLORS = {
    "bg_deep":       "#0A0A0F",   # Fondo más oscuro
    "bg_main":       "#0D0D1A",   # Fondo principal
    "bg_card":       "#13131F",   # Tarjetas / paneles
    "bg_elevated":   "#1A1A2E",   # Elementos elevados
    "bg_input":      "#16162A",   # Campos de entrada
    "bg_hover":      "#1E1E35",   # Hover state

    "border":        "#2A2A4A",   # Bordes sutiles
    "border_active": "#00D4FF",   # Borde activo

    "accent_cyan":   "#00D4FF",   # Acento principal cian neón
    "accent_purple": "#7B2FBE",   # Acento secundario morado
    "accent_blue":   "#0066FF",   # Azul eléctrico
    "accent_green":  "#00FF88",   # Verde éxito
    "accent_red":    "#FF3366",   # Rojo error
    "accent_yellow": "#FFB800",   # Amarillo advertencia

    "text_primary":  "#E8E8FF",   # Texto principal
    "text_secondary":"#8888AA",   # Texto secundario
    "text_muted":    "#4A4A6A",   # Texto atenuado
    "text_accent":   "#00D4FF",   # Texto acento

    "table_row_odd":  "#0F0F1E",
    "table_row_even": "#13131F",
    "table_header":   "#1A1A2E",
    "table_selected": "#1A2A3A",
}

# ──────────────────────────────────────────────────────────────────
# STYLESHEET GLOBAL QSS
# ──────────────────────────────────────────────────────────────────
STYLESHEET = f"""
/* ═══════════════════════════════════════════
   BASE
═══════════════════════════════════════════ */
QWidget {{
    background-color: {COLORS['bg_main']};
    color: {COLORS['text_primary']};
    font-family: "Segoe UI", "SF Pro Display", "Helvetica Neue", Arial, sans-serif;
    font-size: 13px;
    selection-background-color: {COLORS['accent_cyan']};
    selection-color: {COLORS['bg_deep']};
}}

QMainWindow {{
    background-color: {COLORS['bg_deep']};
}}

/* ═══════════════════════════════════════════
   SCROLLBARS
═══════════════════════════════════════════ */
QScrollBar:vertical {{
    background: {COLORS['bg_card']};
    width: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: {COLORS['border_active']};
    border-radius: 4px;
    min-height: 30px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}
QScrollBar:horizontal {{
    background: {COLORS['bg_card']};
    height: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:horizontal {{
    background: {COLORS['border_active']};
    border-radius: 4px;
}}

/* ═══════════════════════════════════════════
   BOTONES
═══════════════════════════════════════════ */
QPushButton {{
    background-color: {COLORS['bg_elevated']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 8px 16px;
    font-weight: 500;
    font-size: 13px;
    min-height: 34px;
}}
QPushButton:hover {{
    background-color: {COLORS['bg_hover']};
    border-color: {COLORS['accent_cyan']};
    color: {COLORS['accent_cyan']};
}}
QPushButton:pressed {{
    background-color: {COLORS['bg_card']};
}}

QPushButton#btn_primary {{
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 {COLORS['accent_blue']},
        stop:1 {COLORS['accent_cyan']}
    );
    color: {COLORS['bg_deep']};
    border: none;
    font-weight: 700;
    font-size: 13px;
}}
QPushButton#btn_primary:hover {{
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 #0088FF,
        stop:1 #33DDFF
    );
    color: {COLORS['bg_deep']};
}}

QPushButton#btn_danger {{
    background-color: transparent;
    border: 1px solid {COLORS['accent_red']};
    color: {COLORS['accent_red']};
}}
QPushButton#btn_danger:hover {{
    background-color: {COLORS['accent_red']};
    color: white;
}}

QPushButton#btn_success {{
    background-color: transparent;
    border: 1px solid {COLORS['accent_green']};
    color: {COLORS['accent_green']};
}}
QPushButton#btn_success:hover {{
    background-color: {COLORS['accent_green']};
    color: {COLORS['bg_deep']};
}}

QPushButton#btn_icon {{
    background: transparent;
    border: none;
    border-radius: 6px;
    padding: 4px;
    min-height: 28px;
    min-width: 28px;
}}
QPushButton#btn_icon:hover {{
    background-color: {COLORS['bg_hover']};
}}

/* ═══════════════════════════════════════════
   INPUTS
═══════════════════════════════════════════ */
QLineEdit, QTextEdit, QDateEdit, QComboBox {{
    background-color: {COLORS['bg_input']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 8px 12px;
    color: {COLORS['text_primary']};
    font-size: 13px;
    selection-background-color: {COLORS['accent_cyan']};
}}
QLineEdit:focus, QTextEdit:focus, QDateEdit:focus {{
    border-color: {COLORS['accent_cyan']};
    background-color: {COLORS['bg_elevated']};
}}
QLineEdit::placeholder {{
    color: {COLORS['text_muted']};
}}

QComboBox {{
    min-height: 34px;
}}
QComboBox::drop-down {{
    border: none;
    width: 28px;
}}
QComboBox::down-arrow {{
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid {COLORS['text_secondary']};
    margin-right: 8px;
}}
QComboBox QAbstractItemView {{
    background-color: {COLORS['bg_elevated']};
    border: 1px solid {COLORS['accent_cyan']};
    border-radius: 8px;
    color: {COLORS['text_primary']};
    selection-background-color: {COLORS['accent_blue']};
    padding: 4px;
}}

QDateEdit::up-button, QDateEdit::down-button {{
    width: 0;
}}
QDateEdit::drop-down {{
    border: none;
    width: 28px;
}}

/* ═══════════════════════════════════════════
   TABLA
═══════════════════════════════════════════ */
QTableWidget {{
    background-color: {COLORS['bg_card']};
    gridline-color: {COLORS['border']};
    border: 1px solid {COLORS['border']};
    border-radius: 10px;
    alternate-background-color: {COLORS['table_row_odd']};
    font-size: 13px;
}}
QTableWidget::item {{
    padding: 10px 12px;
    border: none;
    color: {COLORS['text_primary']};
}}
QTableWidget::item:selected {{
    background-color: {COLORS['table_selected']};
    color: {COLORS['accent_cyan']};
}}
QTableWidget::item:hover {{
    background-color: {COLORS['bg_hover']};
}}
QHeaderView::section {{
    background-color: {COLORS['table_header']};
    color: {COLORS['accent_cyan']};
    font-weight: 700;
    font-size: 12px;
    letter-spacing: 1px;
    text-transform: uppercase;
    padding: 10px 12px;
    border: none;
    border-right: 1px solid {COLORS['border']};
    border-bottom: 2px solid {COLORS['accent_cyan']};
}}

/* ═══════════════════════════════════════════
   LABELS
═══════════════════════════════════════════ */
QLabel#label_title {{
    font-size: 24px;
    font-weight: 800;
    color: {COLORS['accent_cyan']};
    letter-spacing: 2px;
}}
QLabel#label_subtitle {{
    font-size: 13px;
    color: {COLORS['text_secondary']};
}}
QLabel#label_section {{
    font-size: 11px;
    font-weight: 700;
    color: {COLORS['text_muted']};
    letter-spacing: 2px;
    text-transform: uppercase;
}}
QLabel#label_field {{
    font-size: 12px;
    font-weight: 600;
    color: {COLORS['text_secondary']};
    margin-bottom: 2px;
}}

/* ═══════════════════════════════════════════
   FRAMES / CARDS
═══════════════════════════════════════════ */
QFrame#card {{
    background-color: {COLORS['bg_card']};
    border: 1px solid {COLORS['border']};
    border-radius: 12px;
}}
QFrame#sidebar {{
    background-color: {COLORS['bg_deep']};
    border-right: 1px solid {COLORS['border']};
}}
QFrame#topbar {{
    background-color: {COLORS['bg_deep']};
    border-bottom: 1px solid {COLORS['border']};
    min-height: 60px;
    max-height: 60px;
}}
QFrame#divider {{
    background-color: {COLORS['border']};
    max-height: 1px;
}}
QFrame#status_bar {{
    background-color: {COLORS['bg_deep']};
    border-top: 1px solid {COLORS['border']};
    min-height: 28px;
    max-height: 28px;
}}

/* ═══════════════════════════════════════════
   SIDEBAR BUTTONS
═══════════════════════════════════════════ */
QPushButton#sidebar_btn {{
    background: transparent;
    border: none;
    border-radius: 8px;
    text-align: left;
    padding: 10px 14px;
    font-size: 13px;
    color: {COLORS['text_secondary']};
    min-height: 40px;
}}
QPushButton#sidebar_btn:hover {{
    background-color: {COLORS['bg_elevated']};
    color: {COLORS['text_primary']};
}}
QPushButton#sidebar_btn_active {{
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(0, 102, 255, 0.25),
        stop:1 rgba(0, 212, 255, 0.10)
    );
    border: none;
    border-left: 3px solid {COLORS['accent_cyan']};
    border-radius: 8px;
    text-align: left;
    padding: 10px 14px;
    font-size: 13px;
    color: {COLORS['accent_cyan']};
    font-weight: 700;
    min-height: 40px;
}}

/* ═══════════════════════════════════════════
   TABS / STACK PAGES
═══════════════════════════════════════════ */
QTabWidget::pane {{
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    background-color: {COLORS['bg_card']};
}}
QTabBar::tab {{
    background: {COLORS['bg_elevated']};
    color: {COLORS['text_secondary']};
    padding: 8px 20px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-right: 2px;
}}
QTabBar::tab:selected {{
    background: {COLORS['bg_card']};
    color: {COLORS['accent_cyan']};
    font-weight: 700;
    border-bottom: 2px solid {COLORS['accent_cyan']};
}}

/* ═══════════════════════════════════════════
   DIALOG
═══════════════════════════════════════════ */
QDialog {{
    background-color: {COLORS['bg_main']};
    border: 1px solid {COLORS['border']};
    border-radius: 12px;
}}

/* ═══════════════════════════════════════════
   MESSAGE BOX
═══════════════════════════════════════════ */
QMessageBox {{
    background-color: {COLORS['bg_card']};
}}
QMessageBox QPushButton {{
    min-width: 80px;
}}

/* ═══════════════════════════════════════════
   TOOLTIP
═══════════════════════════════════════════ */
QToolTip {{
    background-color: {COLORS['bg_elevated']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['accent_cyan']};
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
}}

/* ═══════════════════════════════════════════
   LISTA DE EVIDENCIAS
═══════════════════════════════════════════ */
QListWidget {{
    background-color: {COLORS['bg_card']};
    border: 1px solid {COLORS['border']};
    border-radius: 10px;
    padding: 4px;
}}
QListWidget::item {{
    border-radius: 6px;
    padding: 6px 8px;
    margin: 2px;
    color: {COLORS['text_primary']};
}}
QListWidget::item:hover {{
    background-color: {COLORS['bg_hover']};
}}
QListWidget::item:selected {{
    background-color: {COLORS['table_selected']};
    color: {COLORS['accent_cyan']};
}}

/* ═══════════════════════════════════════════
   PROGRESS / SPINNER
═══════════════════════════════════════════ */
QProgressBar {{
    background-color: {COLORS['bg_elevated']};
    border: none;
    border-radius: 4px;
    height: 4px;
    text-align: center;
}}
QProgressBar::chunk {{
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 {COLORS['accent_blue']},
        stop:1 {COLORS['accent_cyan']}
    );
    border-radius: 4px;
}}
"""
