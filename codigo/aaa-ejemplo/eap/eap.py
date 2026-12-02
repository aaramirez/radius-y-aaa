"""Paquetes EAP, EAP-TLS y EAPOL (capítulos 08 a 10).

EAP (RFC 3748) es un sobre: el equipo de red lo lleva sin abrirlo.

    código (1) | identificador (1) | longitud (2) | tipo (1, solo en Request/Response) | datos

    códigos: 1 Request, 2 Response, 3 Success, 4 Failure
    tipos:   1 Identity, 3 Nak, 4 MD5-Challenge, 13 EAP-TLS, 21 EAP-TTLS, 25 PEAP, 26 MSCHAPv2

EAP-TLS (RFC 5216 y 9190) agrega un byte de banderas antes de los datos de TLS:

    L (0x80) trae la longitud total del mensaje TLS (4 bytes), en el primer fragmento
    M (0x40) faltan más fragmentos
    S (0x20) «empecemos» (EAP-TLS Start, lo manda el servidor)

Entre el portátil y el punto de acceso, EAP viaja en EAPOL (802.1X), sin IP:

    versión (1) | tipo (1: 0 EAP-Packet, 1 Start, 3 Key) | longitud (2) | cuerpo

Entre el punto de acceso y RADIUS, viaja en atributos EAP-Message de hasta 253 bytes.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass

REQUEST, RESPONSE, SUCCESS, FAILURE = 1, 2, 3, 4
IDENTITY, NOTIFICATION, NAK, MD5, TLS, TTLS, PEAP, MSCHAPV2 = 1, 2, 3, 4, 13, 21, 25, 26

NOMBRE_CODIGO = {1: "Request", 2: "Response", 3: "Success", 4: "Failure"}
NOMBRE_TIPO = {1: "Identity", 2: "Notification", 3: "Nak", 4: "MD5-Challenge", 13: "TLS",
               21: "TTLS", 25: "PEAP", 26: "MSCHAPv2", 43: "FAST", 55: "TEAP"}

BANDERA_L, BANDERA_M, BANDERA_S = 0x80, 0x40, 0x20


@dataclass
class Eap:
    codigo: int
    identificador: int
    tipo: int | None = None
    datos: bytes = b""

    def a_bytes(self) -> bytes:
        if self.codigo in (SUCCESS, FAILURE):
            return struct.pack("!BBH", self.codigo, self.identificador, 4)
        cuerpo = bytes([self.tipo]) + self.datos
        return struct.pack("!BBH", self.codigo, self.identificador, 4 + len(cuerpo)) + cuerpo

    @classmethod
    def de_bytes(cls, b: bytes) -> "Eap":
        codigo, ident, largo = struct.unpack("!BBH", b[:4])
        if codigo in (SUCCESS, FAILURE):
            return cls(codigo, ident)
        return cls(codigo, ident, b[4], b[5:largo])

    def describir(self) -> str:
        texto = f"EAP-{NOMBRE_CODIGO.get(self.codigo, self.codigo)}"
        if self.tipo is not None:
            texto += f"/{NOMBRE_TIPO.get(self.tipo, self.tipo)}"
        if self.tipo == IDENTITY and self.datos:
            texto += f" «{self.datos.decode('utf-8', 'replace')}»"
        elif self.tipo == NAK:
            texto += " (propone: " + ", ".join(NOMBRE_TIPO.get(t, str(t)) for t in self.datos) + ")"
        elif self.tipo == TLS and self.datos:
            banderas, _, tls = leer_tls(self.datos)
            marcas = "".join(n for n, b in (("L", BANDERA_L), ("M", BANDERA_M), ("S", BANDERA_S)) if banderas & b)
            texto += f" [{marcas or '-'}] {len(tls)} B de TLS" if tls else (" Start" if banderas & BANDERA_S else " (ACK)")
        return texto


# ------------------------------------------------------------------ EAP-TLS
def datos_tls(banderas: int, tls: bytes, largo_total: int | None = None) -> bytes:
    if banderas & BANDERA_L:
        return bytes([banderas]) + struct.pack("!I", largo_total) + tls
    return bytes([banderas]) + tls


def leer_tls(datos: bytes) -> tuple[int, int | None, bytes]:
    """(banderas, longitud total o None, datos TLS) de un EAP-TLS."""
    banderas = datos[0]
    if banderas & BANDERA_L:
        return banderas, struct.unpack("!I", datos[1:5])[0], datos[5:]
    return banderas, None, datos[1:]


def fragmentar(tls: bytes, tamano: int) -> list[bytes]:
    """Un mensaje TLS largo (los certificados) en fragmentos EAP-TLS de `tamano` bytes."""
    trozos = [tls[i:i + tamano] for i in range(0, len(tls), tamano)] or [b""]
    salida = []
    for i, trozo in enumerate(trozos):
        banderas = 0
        if len(trozos) > 1:
            banderas |= BANDERA_M if i < len(trozos) - 1 else 0
            banderas |= BANDERA_L if i == 0 else 0
        salida.append(datos_tls(banderas, trozo, len(tls)))
    return salida


# ------------------------------------------------------------------ dentro de RADIUS
def en_atributos(eap: bytes) -> list[bytes]:
    """Un paquete EAP partido en trozos de hasta 253 bytes: un EAP-Message por trozo (RFC 3579)."""
    return [eap[i:i + 253] for i in range(0, len(eap), 253)] or [b""]


# ------------------------------------------------------------------ EAPOL (802.1X)
EAPOL_EAP, EAPOL_START, EAPOL_LOGOFF, EAPOL_KEY = 0, 1, 2, 3


def eapol(tipo: int, cuerpo: bytes = b"", version: int = 2) -> bytes:
    return struct.pack("!BBH", version, tipo, len(cuerpo)) + cuerpo


# ------------------------------------------------------------------ registros TLS (para leer)
TIPOS_REGISTRO = {20: "ChangeCipherSpec", 21: "Alert", 22: "Handshake", 23: "datos cifrados"}
TIPOS_HANDSHAKE = {1: "ClientHello", 2: "ServerHello", 4: "NewSessionTicket", 8: "EncryptedExtensions",
                   11: "Certificate", 12: "ServerKeyExchange", 13: "CertificateRequest", 14: "ServerHelloDone",
                   15: "CertificateVerify", 16: "ClientKeyExchange", 20: "Finished"}


def resumir_tls(datos: bytes, cifrado_desde_ccs: bool = True) -> list[str]:
    """Qué registros TLS hay en unos bytes. Lo cifrado no se puede leer: solo se ve su tamaño."""
    salida, i, cifrado = [], 0, False
    while i + 5 <= len(datos):
        tipo, _, largo = struct.unpack("!BHH", datos[i:i + 5])
        cuerpo = datos[i + 5:i + 5 + largo]
        if tipo == 22 and not cifrado:
            j, mensajes = 0, []
            while j + 4 <= len(cuerpo):
                ht = cuerpo[j]
                hl = int.from_bytes(cuerpo[j + 1:j + 4], "big")
                mensajes.append(TIPOS_HANDSHAKE.get(ht, f"handshake {ht}"))
                j += 4 + hl
            salida.append("Handshake: " + ", ".join(mensajes))
        elif tipo == 20:
            salida.append("ChangeCipherSpec")
            cifrado = cifrado_desde_ccs
        else:
            nombre = TIPOS_REGISTRO.get(tipo, str(tipo))
            salida.append(f"{nombre if not (tipo == 22 and cifrado) else 'Handshake cifrado'} ({largo} B)")
        i += 5 + largo
    return salida
