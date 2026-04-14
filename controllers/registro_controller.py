"""
Controlador de Registros Docentes.
Maneja toda la lógica de negocio: CRUD, búsqueda y exportación.
"""

import os
import shutil
import csv
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple

from database.db_manager import get_connection, EVIDENCIAS_DIR
from models.registro_model import Registro, Evidencia


class RegistroController:
    """Controlador principal para operaciones sobre registros y evidencias."""

    # ──────────────────────────────────────────────────────────────
    # REGISTROS – CRUD
    # ──────────────────────────────────────────────────────────────

    def crear_registro(self, registro: Registro) -> Tuple[bool, str]:
        """
        Inserta un nuevo registro en la base de datos.
        Retorna (éxito, mensaje).
        """
        try:
            self._validar_registro(registro)
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO registros
                    (fecha, grupo, asignatura, tema, actividad, observaciones, seguimiento)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                registro.fecha, registro.grupo, registro.asignatura,
                registro.tema, registro.actividad,
                registro.observaciones, registro.seguimiento,
            ))
            registro.id = cursor.lastrowid
            conn.commit()
            conn.close()
            return True, f"Registro creado exitosamente (ID: {registro.id})"
        except ValueError as e:
            return False, str(e)
        except Exception as e:
            return False, f"Error al crear registro: {e}"

    def actualizar_registro(self, registro: Registro) -> Tuple[bool, str]:
        """Actualiza un registro existente."""
        try:
            self._validar_registro(registro)
            conn = get_connection()
            conn.execute("""
                UPDATE registros SET
                    fecha=?, grupo=?, asignatura=?, tema=?,
                    actividad=?, observaciones=?, seguimiento=?,
                    actualizado_en=datetime('now','localtime')
                WHERE id=?
            """, (
                registro.fecha, registro.grupo, registro.asignatura,
                registro.tema, registro.actividad,
                registro.observaciones, registro.seguimiento,
                registro.id,
            ))
            conn.commit()
            conn.close()
            return True, "Registro actualizado correctamente"
        except ValueError as e:
            return False, str(e)
        except Exception as e:
            return False, f"Error al actualizar: {e}"

    def eliminar_registro(self, registro_id: int) -> Tuple[bool, str]:
        """
        Elimina un registro y todas sus evidencias físicas.
        SQLite se encarga del CASCADE para la tabla evidencias.
        """
        try:
            # Primero eliminar archivos físicos
            evidencias = self.obtener_evidencias(registro_id)
            for ev in evidencias:
                self._eliminar_archivo_fisico(ev.ruta_archivo)

            conn = get_connection()
            conn.execute("DELETE FROM registros WHERE id=?", (registro_id,))
            conn.commit()
            conn.close()
            return True, "Registro eliminado correctamente"
        except Exception as e:
            return False, f"Error al eliminar: {e}"

    def obtener_registro(self, registro_id: int) -> Optional[Registro]:
        """Retorna un registro por su ID."""
        conn = get_connection()
        row = conn.execute(
            "SELECT * FROM registros WHERE id=?", (registro_id,)
        ).fetchone()
        conn.close()
        return Registro.from_row(row) if row else None

    def listar_registros(
        self,
        fecha: str = "",
        grupo: str = "",
        tema: str = "",
    ) -> List[Registro]:
        """
        Lista todos los registros, con filtros opcionales.
        Los filtros son búsqueda parcial (LIKE).
        """
        query = "SELECT * FROM registros WHERE 1=1"
        params = []

        if fecha:
            query += " AND fecha LIKE ?"
            params.append(f"%{fecha}%")
        if grupo:
            query += " AND (grupo LIKE ? OR asignatura LIKE ?)"
            params.extend([f"%{grupo}%", f"%{grupo}%"])
        if tema:
            query += " AND tema LIKE ?"
            params.append(f"%{tema}%")

        query += " ORDER BY fecha DESC, id DESC"

        conn = get_connection()
        rows = conn.execute(query, params).fetchall()
        conn.close()
        return [Registro.from_row(r) for r in rows]

    # ──────────────────────────────────────────────────────────────
    # EVIDENCIAS
    # ──────────────────────────────────────────────────────────────

    def agregar_evidencia(
        self, registro_id: int, ruta_origen: str
    ) -> Tuple[bool, str, Optional[Evidencia]]:
        """
        Copia el archivo a la carpeta de evidencias organizada por fecha
        y registra la ruta en la base de datos.
        """
        try:
            origen = Path(ruta_origen)
            if not origen.exists():
                return False, "El archivo no existe", None

            # Carpeta destino: evidencias/YYYY-MM/
            fecha_carpeta = datetime.now().strftime("%Y-%m")
            destino_dir = EVIDENCIAS_DIR / fecha_carpeta
            destino_dir.mkdir(parents=True, exist_ok=True)

            # Nombre único para evitar colisiones
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_destino = f"{timestamp}_{origen.name}"
            destino = destino_dir / nombre_destino

            shutil.copy2(str(origen), str(destino))

            extension = origen.suffix.lower().lstrip(".")
            tipo = self._clasificar_tipo(extension)
            tamanio = destino.stat().st_size

            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO evidencias
                    (registro_id, nombre_original, ruta_archivo, tipo_archivo, tamanio_bytes)
                VALUES (?, ?, ?, ?, ?)
            """, (registro_id, origen.name, str(destino), tipo, tamanio))
            ev_id = cursor.lastrowid
            conn.commit()
            conn.close()

            evidencia = Evidencia(
                id=ev_id,
                registro_id=registro_id,
                nombre_original=origen.name,
                ruta_archivo=str(destino),
                tipo_archivo=tipo,
                tamanio_bytes=tamanio,
            )
            return True, "Evidencia agregada correctamente", evidencia

        except Exception as e:
            return False, f"Error al agregar evidencia: {e}", None

    def eliminar_evidencia(self, evidencia_id: int) -> Tuple[bool, str]:
        """Elimina una evidencia de la BD y su archivo físico."""
        try:
            conn = get_connection()
            row = conn.execute(
                "SELECT * FROM evidencias WHERE id=?", (evidencia_id,)
            ).fetchone()

            if not row:
                conn.close()
                return False, "Evidencia no encontrada"

            ruta = row["ruta_archivo"]
            conn.execute("DELETE FROM evidencias WHERE id=?", (evidencia_id,))
            conn.commit()
            conn.close()

            self._eliminar_archivo_fisico(ruta)
            return True, "Evidencia eliminada"
        except Exception as e:
            return False, f"Error al eliminar evidencia: {e}"

    def obtener_evidencias(self, registro_id: int) -> List[Evidencia]:
        """Retorna todas las evidencias de un registro."""
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM evidencias WHERE registro_id=? ORDER BY id",
            (registro_id,),
        ).fetchall()
        conn.close()
        return [Evidencia.from_row(r) for r in rows]

    # ──────────────────────────────────────────────────────────────
    # EXPORTACIÓN
    # ──────────────────────────────────────────────────────────────

    def exportar_csv(self, ruta_destino: str, registros: List[Registro]) -> Tuple[bool, str]:
        """Exporta los registros a un archivo CSV."""
        try:
            with open(ruta_destino, "w", newline="", encoding="utf-8-sig") as f:
                if not registros:
                    return False, "No hay registros para exportar"
                writer = csv.DictWriter(f, fieldnames=registros[0].to_dict().keys())
                writer.writeheader()
                for r in registros:
                    writer.writerow(r.to_dict())
            return True, f"Exportado correctamente: {ruta_destino}"
        except Exception as e:
            return False, f"Error al exportar CSV: {e}"

    def exportar_excel(self, ruta_destino: str, registros: List[Registro]) -> Tuple[bool, str]:
        """Exporta los registros a un archivo Excel (.xlsx)."""
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Bitácora Docente"

            if not registros:
                return False, "No hay registros para exportar"

            headers = list(registros[0].to_dict().keys())

            # Estilo encabezado
            header_fill = PatternFill("solid", fgColor="1A1A2E")
            header_font = Font(bold=True, color="00D4FF", size=11)

            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center")
                ws.column_dimensions[
                    openpyxl.utils.get_column_letter(col)
                ].width = max(len(header) + 4, 15)

            # Datos
            for row_idx, registro in enumerate(registros, 2):
                for col_idx, value in enumerate(registro.to_dict().values(), 1):
                    ws.cell(row=row_idx, column=col_idx, value=value)

            wb.save(ruta_destino)
            return True, f"Exportado a Excel: {ruta_destino}"
        except ImportError:
            return False, "openpyxl no instalado. Instálalo con: pip install openpyxl"
        except Exception as e:
            return False, f"Error al exportar Excel: {e}"

    # ──────────────────────────────────────────────────────────────
    # HELPERS PRIVADOS
    # ──────────────────────────────────────────────────────────────

    @staticmethod
    def _validar_registro(registro: Registro):
        """Lanza ValueError si algún campo obligatorio está vacío."""
        campos = {
            "Fecha": registro.fecha,
            "Grupo": registro.grupo,
            "Asignatura": registro.asignatura,
            "Tema": registro.tema,
            "Actividad": registro.actividad,
        }
        vacios = [nombre for nombre, valor in campos.items() if not str(valor).strip()]
        if vacios:
            raise ValueError(f"Campos obligatorios vacíos: {', '.join(vacios)}")

    @staticmethod
    def _clasificar_tipo(extension: str) -> str:
        """Clasifica el tipo de archivo por extensión."""
        imagenes = {"jpg", "jpeg", "png", "gif", "bmp", "webp"}
        documentos = {"doc", "docx"}
        hojas = {"xls", "xlsx"}
        if extension in imagenes:
            return "imagen"
        elif extension == "pdf":
            return "pdf"
        elif extension in documentos:
            return "word"
        elif extension in hojas:
            return "excel"
        return "otro"

    @staticmethod
    def _eliminar_archivo_fisico(ruta: str):
        """Elimina un archivo físico si existe."""
        try:
            if ruta and os.path.exists(ruta):
                os.remove(ruta)
        except OSError:
            pass  # Si no se puede eliminar, continuar
