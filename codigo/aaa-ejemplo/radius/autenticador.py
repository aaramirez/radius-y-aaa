"""Lo que protege el secreto compartido en RADIUS (capítulo 05).

Tres mecanismos, todos con MD5 y el secreto que comparten el equipo de red y el servidor:

1. Ocultar User-Password (RFC 2865, 5.2). La contraseña se rellena a múltiplos de 16 y
   cada bloque se combina (XOR) con MD5(secreto + bloque anterior); el primer «bloque
   anterior» es el autenticador del pedido, 16 bytes al azar.
2. El autenticador de la respuesta (RFC 2865, 3):
       MD5(código + id + longitud + autenticador DEL PEDIDO + atributos + secreto)
   En la contabilidad, el CoA y el Disconnect también se firma el PEDIDO, con 16 ceros
   en lugar del autenticador (RFC 2866 y 5176).
3. Message-Authenticator (atributo 80, RFC 3579): HMAC-MD5 del paquete entero con el
   secreto, calculado con el propio atributo en ceros. Es la firma que exige la
   corrección de Blast-RADIUS (2024), y conviene ponerlo PRIMERO en el paquete.

Nada de esto cifra los demás atributos: User-Name, la VLAN o el Filter-Id viajan a la vista.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import struct

from .paquete import (ACCESS_REQUEST, MESSAGE_AUTHENTICATOR, STATUS_SERVER, Paquete,
                      PaqueteInvalido, recorrer_atributos)

CEROS = bytes(16)


def md5(*partes: bytes) -> bytes:
    return hashlib.md5(b"".join(partes)).digest()


def nuevo_autenticador() -> bytes:
    """16 bytes al azar para un Access-Request (impredecibles: es la «sal» de la contraseña)."""
    return os.urandom(16)


# ------------------------------------------------------------------ 1. User-Password
def ocultar_clave(clave: bytes | str, secreto: bytes, autenticador: bytes) -> bytes:
    """Oculta User-Password como manda RFC 2865: bloques de 16 bytes con XOR y MD5 encadenado."""
    if isinstance(clave, str):
        clave = clave.encode("utf-8")
    if len(clave) > 128:
        raise ValueError("User-Password admite hasta 128 bytes")
    # Se rellena con ceros hasta un múltiplo de 16 (y al menos un bloque).
    relleno = clave + bytes(-len(clave) % 16) if clave else bytes(16)
    salida, anterior = b"", autenticador
    for i in range(0, len(relleno), 16):
        mascara = md5(secreto, anterior)
        bloque = bytes(a ^ b for a, b in zip(relleno[i:i + 16], mascara))
        salida += bloque
        anterior = bloque  # el siguiente bloque se encadena con el cifrado anterior
    return salida


def revelar_clave(oculta: bytes, secreto: bytes, autenticador: bytes) -> bytes:
    """El camino inverso: lo hace el servidor (y cualquiera que tenga el secreto)."""
    salida, anterior = b"", autenticador
    for i in range(0, len(oculta), 16):
        bloque = oculta[i:i + 16]
        mascara = md5(secreto, anterior)
        salida += bytes(a ^ b for a, b in zip(bloque, mascara))
        anterior = bloque
    return salida.rstrip(b"\x00")


# ------------------------------------------------------------------ 3. Message-Authenticator
def posicion_ma(datos: bytes) -> int | None:
    """Dónde empiezan los 16 bytes del Message-Authenticator, o None si no lo trae."""
    for inicio, largo, clave, _ in recorrer_atributos(datos):
        if clave == MESSAGE_AUTHENTICATOR:
            if largo != 18:
                raise PaqueteInvalido("Message-Authenticator debe medir 18 bytes")
            return inicio + 2
    return None


def calcular_ma(datos: bytes, secreto: bytes, autenticador: bytes) -> bytes:
    """HMAC-MD5 del paquete con el campo del Message-Authenticator en ceros.

    `autenticador` es lo que va en los bytes 4-19 durante el cálculo: el del propio
    Access-Request; en una respuesta, el del pedido; en contabilidad y CoA, 16 ceros.
    """
    pos = posicion_ma(datos)
    if pos is None:
        raise ValueError("el paquete no trae Message-Authenticator")
    copia = bytearray(datos)
    copia[4:20] = autenticador
    copia[pos:pos + 16] = CEROS
    return hmac.new(secreto, bytes(copia), hashlib.md5).digest()


def _poner_ma(datos: bytes, secreto: bytes, autenticador: bytes) -> bytes:
    pos = posicion_ma(datos)
    if pos is None:
        return datos
    firma = calcular_ma(datos, secreto, autenticador)
    return datos[:pos] + firma + datos[pos + 16:]


def verificar_ma(datos: bytes, secreto: bytes, autenticador: bytes | None = None) -> bool | None:
    """True si la firma es correcta, False si no, None si el paquete no la trae.

    Sin `autenticador` se usa el que viene en el paquete (lo correcto para un Access-Request).
    """
    pos = posicion_ma(datos)
    if pos is None:
        return None
    esperado = calcular_ma(datos, secreto, autenticador if autenticador is not None else datos[4:20])
    return hmac.compare_digest(esperado, datos[pos:pos + 16])


# ------------------------------------------------------------------ armar pedidos
def armar_pedido(p: Paquete, secreto: bytes, clave: str | bytes | None = None, con_ma: bool = True) -> bytes:
    """Los bytes listos para enviar de un Access-Request o un Status-Server.

    - pone un autenticador al azar (si el paquete no trae uno);
    - si se da `clave`, agrega User-Password oculta con el secreto (PAP);
    - con `con_ma`, agrega Message-Authenticator PRIMERO y lo calcula.
    """
    if p.autenticador == CEROS:
        p.autenticador = nuevo_autenticador()
    if clave is not None:
        p.quitar("User-Password")
        p.agregar("User-Password", ocultar_clave(clave, secreto, p.autenticador))
    if con_ma or p.codigo == STATUS_SERVER:  # RFC 5997: Status-Server siempre lo lleva
        p.quitar("Message-Authenticator")
        p.agregar("Message-Authenticator", CEROS, primero=True)
    return _poner_ma(p.a_bytes(), secreto, p.autenticador)


def armar_pedido_contable(p: Paquete, secreto: bytes, con_ma: bool = False) -> bytes:
    """Accounting-Request, CoA-Request y Disconnect-Request: el pedido va firmado.

    Autenticador = MD5(código + id + longitud + 16 ceros + atributos + secreto).
    Si lleva Message-Authenticator, se calcula antes, también con 16 ceros.
    """
    if con_ma:
        p.quitar("Message-Authenticator")
        p.agregar("Message-Authenticator", CEROS, primero=True)
    p.autenticador = CEROS
    datos = _poner_ma(p.a_bytes(), secreto, CEROS)
    firma = md5(datos, secreto)
    p.autenticador = firma
    return datos[:4] + firma + datos[20:]


def verificar_pedido_contable(datos: bytes, secreto: bytes) -> bool:
    """¿Este Accounting-Request (o CoA, o Disconnect) viene firmado con nuestro secreto?"""
    copia = datos[:4] + CEROS + datos[20:]
    if not hmac.compare_digest(md5(copia, secreto), datos[4:20]):
        return False
    return verificar_ma(datos, secreto, CEROS) is not False


# ------------------------------------------------------------------ 2. respuestas
def armar_respuesta(r: Paquete, autenticador_pedido: bytes, secreto: bytes, con_ma: bool = True) -> bytes:
    """Firma una respuesta (Access-Accept, Reject, Challenge, Accounting-Response, CoA-ACK...).

    1. Message-Authenticator primero (con el autenticador del pedido en la cabecera).
    2. Autenticador de respuesta = MD5(código + id + longitud + autenticador del pedido + atributos + secreto).
    """
    if con_ma:
        r.quitar("Message-Authenticator")
        r.agregar("Message-Authenticator", CEROS, primero=True)
    r.autenticador = autenticador_pedido
    datos = _poner_ma(r.a_bytes(), secreto, autenticador_pedido)
    firma = md5(datos, secreto)
    r.autenticador = firma
    return datos[:4] + firma + datos[20:]


def verificar_respuesta(datos: bytes, autenticador_pedido: bytes, secreto: bytes,
                        exigir_ma: bool = False) -> tuple[bool, str]:
    """¿La respuesta la firmó alguien que conoce el secreto y responde a NUESTRO pedido?

    Devuelve (válida, motivo). Con `exigir_ma`, una respuesta sin Message-Authenticator
    se rechaza aunque su autenticador sea correcto (la defensa contra Blast-RADIUS).
    """
    if len(datos) < 20:
        return False, "respuesta demasiado corta"
    largo = struct.unpack("!H", datos[2:4])[0]
    datos = datos[:largo]
    esperado = md5(datos[:4], autenticador_pedido, datos[20:], secreto)
    if not hmac.compare_digest(esperado, datos[4:20]):
        return False, "el autenticador de la respuesta no coincide (¿otro secreto o una respuesta falsa?)"
    ma = verificar_ma(datos, secreto, autenticador_pedido)
    if ma is False:
        return False, "Message-Authenticator inválido"
    if ma is None and exigir_ma:
        return False, "la respuesta no trae Message-Authenticator y se exige"
    return True, "firma correcta"


# ------------------------------------------------------------------ claves MPPE (RFC 2548)
def cifrar_mppe(clave: bytes, secreto: bytes, autenticador_pedido: bytes, sal: bytes | None = None) -> bytes:
    """MS-MPPE-Recv-Key y Send-Key: la clave que deja EAP viaja al punto de acceso cifrada.

    sal (2 bytes, el primer bit en 1) + [largo + clave + relleno] combinado (XOR) con
    MD5(secreto + autenticador del pedido + sal), y luego MD5(secreto + bloque anterior).
    """
    sal = sal or bytes([0x80 | os.urandom(1)[0], os.urandom(1)[0]])
    texto = bytes([len(clave)]) + clave
    texto += bytes(-len(texto) % 16)
    salida, anterior = b"", autenticador_pedido + sal
    for i in range(0, len(texto), 16):
        bloque = bytes(a ^ b for a, b in zip(texto[i:i + 16], md5(secreto, anterior)))
        salida += bloque
        anterior = bloque
    return sal + salida


def descifrar_mppe(valor: bytes, secreto: bytes, autenticador_pedido: bytes) -> bytes:
    sal, cifrado = valor[:2], valor[2:]
    texto, anterior = b"", autenticador_pedido + sal
    for i in range(0, len(cifrado), 16):
        bloque = cifrado[i:i + 16]
        texto += bytes(a ^ b for a, b in zip(bloque, md5(secreto, anterior)))
        anterior = bloque
    return texto[1:1 + texto[0]]


def es_pedido_de_acceso(datos: bytes) -> bool:
    return len(datos) >= 20 and datos[0] in (ACCESS_REQUEST, STATUS_SERVER)
