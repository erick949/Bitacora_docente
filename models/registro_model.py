"""
Modelo de Registro Docente.
Define la estructura de datos y operaciones sobre registros.
"""

from dataclasses import dataclass, field
from typing import Optional
from datetime import date


@dataclass
class Registro:
    """Representa un registro de actividad docente en la bitácora."""
    fecha: str
    grupo: str
    asignatura: str
    tema: str
    actividad: str
    observaciones: str = ""
    seguimiento: str = ""
    id: Optional[int] = None
    creado_en: Optional[str] = None
    actualizado_en: Optional[str] = None

    def to_dict(self) -> dict:
        """Convierte el registro a diccionario para exportación."""
        return {
            "ID": self.id,
            "Fecha": self.fecha,
            "Grupo": self.grupo,
            "Asignatura": self.asignatura,
            "Tema": self.tema,
            "Actividad": self.actividad,
            "Observaciones": self.observaciones,
            "Seguimiento": self.seguimiento,
        }

    @staticmethod
    def from_row(row) -> "Registro":
        """Crea un Registro desde una fila de SQLite."""
        return Registro(
            id=row["id"],
            fecha=row["fecha"],
            grupo=row["grupo"],
            asignatura=row["asignatura"],
            tema=row["tema"],
            actividad=row["actividad"],
            observaciones=row["observaciones"] or "",
            seguimiento=row["seguimiento"] or "",
            creado_en=row["creado_en"],
            actualizado_en=row["actualizado_en"],
        )


@dataclass
class Evidencia:
    """Representa un archivo de evidencia adjunto a un registro."""
    registro_id: int
    nombre_original: str
    ruta_archivo: str
    tipo_archivo: str
    tamanio_bytes: int = 0
    id: Optional[int] = None
    agregado_en: Optional[str] = None

    @property
    def extension(self) -> str:
        """Retorna la extensión del archivo en minúsculas."""
        return self.nombre_original.rsplit(".", 1)[-1].lower() if "." in self.nombre_original else ""

    @property
    def icono_tipo(self) -> str:
        """Retorna un identificador de ícono según el tipo de archivo."""
        ext = self.extension
        if ext in ("jpg", "jpeg", "png", "gif", "bmp", "webp"):
            return "imagen"
        elif ext == "pdf":
            return "pdf"
        elif ext in ("doc", "docx"):
            return "word"
        elif ext in ("xls", "xlsx"):
            return "excel"
        return "generico"

    @property
    def tamanio_legible(self) -> str:
        """Retorna el tamaño del archivo en formato legible."""
        kb = self.tamanio_bytes / 1024
        if kb < 1024:
            return f"{kb:.1f} KB"
        return f"{kb/1024:.1f} MB"

    @staticmethod
    def from_row(row) -> "Evidencia":
        """Crea una Evidencia desde una fila de SQLite."""
        return Evidencia(
            id=row["id"],
            registro_id=row["registro_id"],
            nombre_original=row["nombre_original"],
            ruta_archivo=row["ruta_archivo"],
            tipo_archivo=row["tipo_archivo"],
            tamanio_bytes=row["tamanio_bytes"] or 0,
            agregado_en=row["agregado_en"],
        )
