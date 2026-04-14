# ◈ Bitácora Docente Pro

Aplicación de escritorio para registro profesional de actividades docentes con soporte completo de evidencias multimedia.

## 🚀 Inicio Rápido

### Windows
```
Doble clic en iniciar.bat
```

### Linux / macOS
```bash
chmod +x iniciar.sh
./iniciar.sh
```

---

## 📋 Requisitos del Sistema

| Componente | Versión mínima |
|------------|----------------|
| Python     | 3.10+          |
| PySide6    | 6.6.0+         |
| openpyxl   | 3.1.0+         |
| Disco      | ~50 MB + evidencias |

---

## 🗂 Estructura del Proyecto

```
bitacora_docente/
│
├── main.py                    # Punto de entrada
├── requirements.txt           # Dependencias
├── iniciar.bat                # Launcher Windows
├── iniciar.sh                 # Launcher Linux/macOS
│
├── ui/                        # Interfaz de usuario
│   ├── main_window.py         # Ventana principal + sidebar
│   ├── theme.py               # Paleta de colores + QSS
│   ├── widgets.py             # Widgets reutilizables
│   └── pages/
│       ├── lista_page.py      # Tabla de registros
│       ├── registro_page.py   # Formulario crear/editar
│       └── busqueda_page.py   # Búsqueda/filtrado
│
├── models/
│   └── registro_model.py      # Dataclasses Registro y Evidencia
│
├── controllers/
│   └── registro_controller.py # Lógica de negocio y CRUD
│
├── database/
│   ├── db_manager.py          # Conexión SQLite e init de tablas
│   └── bitacora.db            # Base de datos (auto-generada)
│
└── evidencias/                # Archivos adjuntos organizados por mes
    └── YYYY-MM/
        └── 20250115_102030_mi_archivo.pdf
```

---

## ✨ Funcionalidades

### Registro de Actividades
- **Campos**: Fecha, Grupo, Asignatura, Tema, Actividad, Observaciones, Seguimiento
- Fecha automática con selector de calendario
- Grupos y asignaturas con sugerencias editables
- Registro rápido (< 30 segundos)

### Sistema de Evidencias
- Adjuntar múltiples archivos por registro
- **Tipos**: JPG, PNG, PDF, DOCX, XLSX
- Drag & Drop o selector de archivos
- Íconos por tipo de archivo
- Organización automática por mes/año
- Abrir archivos directamente desde la app
- Eliminar evidencias individuales

### Gestión
- Crear, editar y eliminar registros
- Tabla paginada con resumen de evidencias
- Búsqueda por fecha, grupo y tema (tiempo real)
- Exportar a CSV
- Exportar a Excel con formato

### UI / UX
- Tema oscuro profesional (negro/gris + cian neón)
- Sidebar de navegación
- Notificaciones toast
- Splash screen de inicio

---

## 🗄 Base de Datos

La BD SQLite se guarda en `database/bitacora.db`.

### Tablas

**registros**
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | INTEGER PK | Auto-incremental |
| fecha | TEXT | dd/MM/yyyy |
| grupo | TEXT | Nombre del grupo |
| asignatura | TEXT | Materia |
| tema | TEXT | Tema tratado |
| actividad | TEXT | Descripción de la actividad |
| observaciones | TEXT | Notas adicionales |
| seguimiento | TEXT | Acciones de seguimiento |
| creado_en | TEXT | Timestamp de creación |
| actualizado_en | TEXT | Último update |

**evidencias**
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | INTEGER PK | Auto-incremental |
| registro_id | INTEGER FK | → registros.id (CASCADE) |
| nombre_original | TEXT | Nombre del archivo original |
| ruta_archivo | TEXT | Ruta absoluta local |
| tipo_archivo | TEXT | imagen/pdf/word/excel/otro |
| tamanio_bytes | INTEGER | Tamaño del archivo |
| agregado_en | TEXT | Timestamp |

---

## 🛠 Desarrollo / Extensión

Para agregar nuevas páginas:
1. Crear `ui/pages/nueva_page.py` heredando de `QWidget`
2. Importar y agregar al `QStackedWidget` en `main_window.py`
3. Agregar botón en el sidebar

Para agregar campos al registro:
1. Actualizar `models/registro_model.py`
2. Actualizar `database/db_manager.py` (nueva columna + migración)
3. Actualizar `controllers/registro_controller.py`
4. Actualizar `ui/pages/registro_page.py`

---

## 📄 Licencia

Uso educativo libre. Desarrollado para docentes.
