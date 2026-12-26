"""Tratamiento de nuevas fotografías generales, sin alterar evidencias antiguas."""

from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import UploadedFile
from PIL import Image, ImageOps


def leer_reducida(imagen, lado):
    """Pide a JPEG que decodifique a 1/2, 1/4 o 1/8, sin bajar de `lado`.

    Entera, una foto de 12 MP ocupa más de 100 MB entre la lectura y las copias.
    """
    escala = max(1, max(imagen.size) // lado)
    imagen.draft("RGB", tuple(max(1, medida // escala) for medida in imagen.size))


def optimizar_foto_general(archivo):
    """Reduce fotografías nuevas; conserva el original si no se gana espacio.

    Las fotografías específicas de incidencias no pasan por este tratamiento.
    Los archivos ya almacenados que se reutilizan en una edición tampoco.
    """
    if not isinstance(archivo, UploadedFile):
        return archivo
    limite = getattr(settings, "CHECKOUT_FOTO_GENERAL_MAX_LADO", 1920)
    calidad = getattr(settings, "CHECKOUT_FOTO_GENERAL_CALIDAD", 85)
    try:
        archivo.seek(0)
        with Image.open(archivo) as original:
            leer_reducida(original, limite)
            imagen = ImageOps.exif_transpose(original)
            # La conversión a JPEG perdería transparencia: conservar el original.
            if imagen.mode in ("RGBA", "LA") or "transparency" in imagen.info:
                return archivo
            imagen = imagen.convert("RGB")
            imagen.thumbnail((limite, limite), Image.Resampling.LANCZOS)
            salida = BytesIO()
            imagen.save(salida, format="JPEG", quality=calidad, optimize=True)
        if salida.tell() >= archivo.size:
            return archivo
        return ContentFile(salida.getvalue(), name=f"{Path(archivo.name).stem}.jpg")
    finally:
        archivo.seek(0)
