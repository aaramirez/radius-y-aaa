"""El diccionario RADIUS: nombre, número y tipo de cada atributo (capítulo 04).

En el cable un atributo es solo un número y unos bytes: «tipo 81, valor 0x313230».
El diccionario dice que el 81 se llama Tunnel-Private-Group-Id y que es texto («120»).
Este lector entiende el formato de FreeRADIUS (el mismo que usa pyrad):

    ATTRIBUTE  User-Name  1  string
    VALUE      Acct-Status-Type  Start  1
    VENDOR     Marca-W  4000000003
    BEGIN-VENDOR Marca-W ... END-VENDOR Marca-W

Uso:
    from radius.diccionario import cargar
    dic = cargar()                 # el estándar, Microsoft y la marca W
    dic.atributo("Filter-Id")      # Atributo(nombre='Filter-Id', numero=11, tipo='string', ...)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

DATOS = Path(__file__).resolve().parent / "datos"
ARCHIVOS = ("dictionary", "dictionary.microsoft", "dictionary.marca_w")


@dataclass
class Atributo:
    nombre: str
    numero: int
    tipo: str                 # string, octets, integer, ipaddr o date
    fabricante: int = 0       # 0 = estándar; si no, el número del fabricante (va dentro del 26)
    cifrado: bool = False     # User-Password (encrypt=1) y claves MPPE (encrypt=2): van ocultos con el secreto
    con_etiqueta: bool = False  # atributos de túnel (RFC 2868): llevan una etiqueta de 1 byte
    valores: dict[str, int] = field(default_factory=dict)  # nombres de valores: «Start» -> 1

    @property
    def clave(self):
        """Cómo se guarda en un paquete: el número, o (fabricante, subtipo) si es un VSA."""
        return (self.fabricante, self.numero) if self.fabricante else self.numero


class Diccionario:
    def __init__(self):
        self.por_nombre: dict[str, Atributo] = {}
        self.por_clave: dict[object, Atributo] = {}
        self.fabricantes: dict[str, int] = {}

    def leer(self, ruta: str | Path) -> "Diccionario":
        fabricante_actual = 0
        for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
            partes = linea.split("#", 1)[0].split()
            if not partes:
                continue
            orden = partes[0]
            if orden == "VENDOR":
                self.fabricantes[partes[1]] = int(partes[2])
            elif orden == "BEGIN-VENDOR":
                fabricante_actual = self.fabricantes[partes[1]]
            elif orden == "END-VENDOR":
                fabricante_actual = 0
            elif orden == "ATTRIBUTE":
                nombre, numero, tipo = partes[1], int(partes[2]), partes[3]
                opciones = " ".join(partes[4:])
                a = Atributo(nombre, numero, tipo, fabricante_actual,
                             cifrado="encrypt=" in opciones, con_etiqueta="has_tag" in opciones)
                self.por_nombre[nombre] = a
                self.por_clave[a.clave] = a
            elif orden == "VALUE":
                self.por_nombre[partes[1]].valores[partes[2]] = int(partes[3])
        return self

    def atributo(self, nombre_o_clave) -> Atributo | None:
        if isinstance(nombre_o_clave, str):
            return self.por_nombre.get(nombre_o_clave)
        return self.por_clave.get(nombre_o_clave)

    def nombre(self, clave) -> str:
        """El nombre de un atributo; si el diccionario no lo conoce, un nombre genérico."""
        a = self.por_clave.get(clave)
        if a:
            return a.nombre
        if isinstance(clave, tuple):
            return f"Vendor-{clave[0]}-Attr-{clave[1]}"
        return f"Attr-{clave}"


@lru_cache
def cargar(*extra: str) -> Diccionario:
    """El diccionario del curso. `extra` agrega otros archivos (por ejemplo, uno tuyo)."""
    dic = Diccionario()
    for archivo in ARCHIVOS:
        dic.leer(DATOS / archivo)
    for ruta in extra:
        dic.leer(ruta)
    return dic


def rutas() -> list[str]:
    """Las rutas de los archivos, para pasárselas a pyrad: pyrad.dictionary.Dictionary(*rutas())."""
    return [str(DATOS / a) for a in ARCHIVOS]
