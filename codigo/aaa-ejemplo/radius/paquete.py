"""Armar y leer paquetes RADIUS a mano, con struct (capítulo 03).

Un paquete RADIUS (RFC 2865) es una cabecera fija de 20 bytes y una lista de atributos:

    byte 0      código          1 Access-Request, 2 Access-Accept, 3 Access-Reject...
    byte 1      identificador   0 a 255: empareja cada respuesta con su pedido
    bytes 2-3   longitud        el paquete entero, cabecera incluida (20 a 4096)
    bytes 4-19  autenticador    16 bytes (al azar en el pedido; una firma en la respuesta)
    bytes 20-   atributos       cada uno: tipo (1 byte) | largo (1 byte) | valor (largo - 2 bytes)

El atributo 26 (Vendor-Specific) lleva adentro los atributos de un fabricante:

    26 | largo | número de fabricante (4 bytes) | subtipo | largo | valor

Este módulo SOLO arma y lee bytes. Lo criptográfico (ocultar la contraseña, firmar
la respuesta, Message-Authenticator) está en autenticador.py.
"""
from __future__ import annotations

import socket
import struct
from dataclasses import dataclass, field

from .diccionario import Diccionario, cargar

# Los códigos de paquete (RFC 2865, 2866, 5176 y 5997)
ACCESS_REQUEST = 1
ACCESS_ACCEPT = 2
ACCESS_REJECT = 3
ACCOUNTING_REQUEST = 4
ACCOUNTING_RESPONSE = 5
ACCESS_CHALLENGE = 11
STATUS_SERVER = 12
DISCONNECT_REQUEST = 40
DISCONNECT_ACK = 41
DISCONNECT_NAK = 42
COA_REQUEST = 43
COA_ACK = 44
COA_NAK = 45

NOMBRE_CODIGO = {
    1: "Access-Request", 2: "Access-Accept", 3: "Access-Reject", 4: "Accounting-Request",
    5: "Accounting-Response", 11: "Access-Challenge", 12: "Status-Server",
    40: "Disconnect-Request", 41: "Disconnect-ACK", 42: "Disconnect-NAK",
    43: "CoA-Request", 44: "CoA-ACK", 45: "CoA-NAK",
}

CABECERA = struct.Struct("!BBH16s")  # código, identificador, longitud, autenticador = 20 bytes
VENDOR_SPECIFIC = 26
MESSAGE_AUTHENTICATOR = 80


class PaqueteInvalido(ValueError):
    """Los bytes no forman un paquete RADIUS válido (largo incorrecto, atributo cortado...)."""


@dataclass
class Paquete:
    codigo: int
    identificador: int = 0
    autenticador: bytes = bytes(16)
    # Cada atributo es (clave, valor en bytes). La clave es el número (1 = User-Name)
    # o, para un atributo de fabricante, la tupla (número de fabricante, subtipo).
    atributos: list[tuple[object, bytes]] = field(default_factory=list)
    dic: Diccionario = field(default_factory=cargar, repr=False)

    # ----------------------------------------------------------- atributos por nombre
    def agregar(self, nombre, valor, primero: bool = False) -> "Paquete":
        """Agrega un atributo por su nombre del diccionario: p.agregar("User-Name", "graciela")."""
        a = self.dic.atributo(nombre)
        if a is None:
            raise KeyError(f"el diccionario no conoce el atributo {nombre!r}")
        par = (a.clave, codificar_valor(a.tipo, valor, a.valores))
        if primero:
            self.atributos.insert(0, par)
        else:
            self.atributos.append(par)
        return self

    def agregar_crudo(self, clave, valor: bytes) -> "Paquete":
        """Agrega un atributo sin diccionario: p.agregar_crudo(18, b"hola")."""
        self.atributos.append((clave, valor))
        return self

    def crudos(self, nombre) -> list[bytes]:
        """Los valores en bytes de un atributo (puede repetirse, como EAP-Message)."""
        clave = self._clave(nombre)
        return [v for k, v in self.atributos if k == clave]

    def obtener(self, nombre, defecto=None):
        """El valor (ya decodificado) de la primera aparición de un atributo."""
        valores = self.todos(nombre)
        return valores[0] if valores else defecto

    def todos(self, nombre) -> list:
        a = self.dic.atributo(nombre)
        if a is None:
            return self.crudos(nombre)
        return [decodificar_valor(a.tipo, v, a.con_etiqueta) for v in self.crudos(nombre)]

    def tiene(self, nombre) -> bool:
        return bool(self.crudos(nombre))

    def quitar(self, nombre) -> None:
        clave = self._clave(nombre)
        self.atributos = [(k, v) for k, v in self.atributos if k != clave]

    def _clave(self, nombre):
        if isinstance(nombre, str):
            a = self.dic.atributo(nombre)
            if a is None:
                raise KeyError(f"el diccionario no conoce el atributo {nombre!r}")
            return a.clave
        return nombre

    # ----------------------------------------------------------- bytes
    def a_bytes(self) -> bytes:
        """La cabecera y los atributos, tal como viajan (sin calcular ninguna firma)."""
        cuerpo = b"".join(codificar_atributo(k, v) for k, v in self.atributos)
        largo = 20 + len(cuerpo)
        if largo > 4096:
            raise PaqueteInvalido(f"el paquete mide {largo} bytes; RADIUS admite hasta 4096")
        return CABECERA.pack(self.codigo, self.identificador, largo, self.autenticador) + cuerpo

    @classmethod
    def de_bytes(cls, datos: bytes, dic: Diccionario | None = None) -> "Paquete":
        """Lee un paquete desde sus bytes (comprueba largos, no firmas)."""
        if len(datos) < 20:
            raise PaqueteInvalido(f"un paquete RADIUS mide al menos 20 bytes; llegaron {len(datos)}")
        codigo, ident, largo, autenticador = CABECERA.unpack_from(datos)
        if largo < 20 or largo > len(datos):
            raise PaqueteInvalido(f"la cabecera dice {largo} bytes y llegaron {len(datos)}")
        p = cls(codigo, ident, autenticador, [], dic or cargar())
        for _, _, clave, valor in recorrer_atributos(datos[:largo]):
            p.atributos.append((clave, valor))
        return p

    # ----------------------------------------------------------- para leer
    @property
    def nombre_codigo(self) -> str:
        return NOMBRE_CODIGO.get(self.codigo, f"código {self.codigo}")

    def describir(self, titulo: str = "") -> str:
        """El paquete como lo muestran radclient o Wireshark: tipo y un atributo por línea."""
        lineas = [f"{titulo}{self.nombre_codigo} (id {self.identificador}, {len(self.a_bytes())} bytes)"]
        for clave, valor in self.atributos:
            nombre = self.dic.nombre(clave)
            a = self.dic.atributo(clave)
            if clave == MESSAGE_AUTHENTICATOR:
                texto = f"0x{valor.hex()} (firma HMAC-MD5)"
            elif a is not None and a.cifrado:
                texto = f"0x{valor.hex()} (oculta con el secreto)"
            elif a is not None:
                v = decodificar_valor(a.tipo, valor, a.con_etiqueta)
                inverso = {n: k for k, n in a.valores.items()}
                if isinstance(v, int) and v in inverso:
                    texto = f"{inverso[v]} ({v})"
                elif isinstance(v, bytes):
                    legible = v.decode("ascii", "replace")
                    texto = f"0x{v.hex()}" + (f"  («{legible}»)" if v and legible.isprintable() else "")
                else:
                    texto = repr(v) if isinstance(v, str) else str(v)
            else:
                texto = "0x" + valor.hex() + "  (no está en el diccionario)"
            lineas.append(f"  {nombre} = {texto}")
        return "\n".join(lineas)


# =============================================================== funciones de bajo nivel
def codificar_atributo(clave, valor: bytes) -> bytes:
    """Un atributo en bytes: tipo | largo | valor. Un VSA va envuelto en el 26."""
    if isinstance(clave, tuple):
        fabricante, subtipo = clave
        interno = struct.pack("!BB", subtipo, len(valor) + 2) + valor
        valor = struct.pack("!I", fabricante) + interno
        clave = VENDOR_SPECIFIC
    if len(valor) > 253:
        raise PaqueteInvalido(f"el atributo {clave} tiene {len(valor)} bytes; el máximo es 253 (RFC 6929 para más)")
    return struct.pack("!BB", clave, len(valor) + 2) + valor


def recorrer_atributos(datos: bytes):
    """Recorre los atributos de un paquete y devuelve (inicio, largo, clave, valor) por cada uno.

    `inicio` es la posición en el paquete (sirve para Message-Authenticator y para el
    mapa de bytes del capítulo 03). Un 26 bien formado se abre en (fabricante, subtipo).
    """
    i = 20
    while i < len(datos):
        if i + 2 > len(datos):
            raise PaqueteInvalido(f"atributo cortado en el byte {i}")
        tipo, largo = datos[i], datos[i + 1]
        if largo < 2 or i + largo > len(datos):
            raise PaqueteInvalido(f"el atributo {tipo} en el byte {i} dice medir {largo} bytes")
        valor = datos[i + 2:i + largo]
        clave = tipo
        if tipo == VENDOR_SPECIFIC and len(valor) >= 6 and valor[5] == len(valor) - 4:
            fabricante = struct.unpack("!I", valor[:4])[0]
            clave, valor = (fabricante, valor[4]), valor[6:]
        yield i, largo, clave, valor
        i += largo


def codificar_valor(tipo: str, valor, nombres: dict | None = None) -> bytes:
    """De un valor de Python a los bytes del atributo, según su tipo del diccionario."""
    if isinstance(valor, bytes):
        return valor
    if tipo == "string":
        return str(valor).encode("utf-8")
    if tipo == "octets":
        texto = str(valor)
        return bytes.fromhex(texto[2:]) if texto.startswith("0x") else texto.encode("utf-8")
    if tipo in ("integer", "date"):
        if isinstance(valor, str) and not valor.isdigit():
            valor = (nombres or {})[valor]  # «Start» -> 1
        return struct.pack("!I", int(valor))
    if tipo == "ipaddr":
        return socket.inet_aton(str(valor))
    raise ValueError(f"tipo de atributo no soportado: {tipo}")


def decodificar_valor(tipo: str, valor: bytes, con_etiqueta: bool = False):
    """De los bytes de un atributo a un valor de Python."""
    if con_etiqueta and tipo == "string" and valor and valor[0] < 0x20:
        valor = valor[1:]  # la etiqueta del túnel (RFC 2868)
    if tipo == "string":
        return valor.decode("utf-8", "replace")
    if tipo in ("integer", "date") and len(valor) == 4:
        if con_etiqueta:
            return int.from_bytes(valor[1:], "big")  # el primer byte es la etiqueta
        return struct.unpack("!I", valor)[0]
    if tipo == "ipaddr" and len(valor) == 4:
        return socket.inet_ntoa(valor)
    return valor


def mapa_de_bytes(datos: bytes, dic: Diccionario | None = None) -> list[tuple[int, int, str]]:
    """A qué campo pertenece cada byte: [(inicio, fin, descripción), ...] (capítulo 03)."""
    dic = dic or cargar()
    codigo, ident, largo, _ = CABECERA.unpack_from(datos)
    mapa = [
        (0, 1, f"código = {codigo} ({NOMBRE_CODIGO.get(codigo, '?')})"),
        (1, 2, f"identificador = {ident}"),
        (2, 4, f"longitud = {largo} bytes"),
        (4, 20, "autenticador (16 bytes)"),
    ]
    for inicio, largo_attr, clave, valor in recorrer_atributos(datos[:largo]):
        nombre = dic.nombre(clave)
        mapa.append((inicio, inicio + largo_attr, f"atributo {nombre} ({largo_attr} bytes)"))
    return mapa


def volcado(datos: bytes, ancho: int = 16) -> str:
    """Los bytes en hexadecimal, 16 por línea, con su posición (como Wireshark)."""
    return "\n".join(f"{i:04x}  " + " ".join(f"{b:02x}" for b in datos[i:i + ancho])
                     for i in range(0, len(datos), ancho))
