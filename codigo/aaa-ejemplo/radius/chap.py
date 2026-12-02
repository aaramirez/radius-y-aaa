"""CHAP y MS-CHAPv2: desafío y respuesta (capítulo 02).

CHAP (RFC 1994): el servidor manda un desafío al azar y el usuario responde
    MD5(identificador + contraseña + desafío)
La contraseña nunca viaja, pero el servidor tiene que CONOCERLA para calcular lo mismo:
no puede guardarla con un hash moderno.

MS-CHAPv2 (RFC 2759): parecido, con la contraseña convertida en el «hash NT»
(MD4 de la contraseña en UTF-16) y tres cifrados DES. Se incluye SOLO para mostrar
su debilidad: la respuesta se parte en tres bloques DES, el tercero tiene apenas
2 bytes desconocidos y los otros dos son claves DES de 56 bits independientes.
Romperla equivale a romper una sola clave DES (o, con una contraseña débil,
a probar un diccionario, como hace `atacar_mschapv2_con_diccionario`).

MD4 ya no viene en muchas instalaciones de OpenSSL (hashlib.new("md4") falla), así que
aquí hay una implementación propia de MD4, corta y solo para este laboratorio.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import struct
import warnings

# DES está en la sección «decrepit» de cryptography: obsoleto, justamente el punto.
from cryptography.hazmat.decrepit.ciphers.algorithms import TripleDES
from cryptography.hazmat.primitives.ciphers import Cipher, modes


# ===================================================================== CHAP
def chap_respuesta(identificador: int, clave: bytes | str, desafio: bytes) -> bytes:
    """La respuesta CHAP: MD5(id + contraseña + desafío), 16 bytes."""
    if isinstance(clave, str):
        clave = clave.encode("utf-8")
    return hashlib.md5(bytes([identificador]) + clave + desafio).digest()


def chap_password(identificador: int, clave: bytes | str, desafio: bytes) -> bytes:
    """El valor del atributo CHAP-Password: 1 byte de identificador + 16 de respuesta."""
    return bytes([identificador]) + chap_respuesta(identificador, clave, desafio)


def chap_verificar(chap_password_valor: bytes, clave: bytes | str, desafio: bytes) -> bool:
    if len(chap_password_valor) != 17:
        return False
    esperado = chap_password(chap_password_valor[0], clave, desafio)
    return hmac.compare_digest(esperado, chap_password_valor)


def atacar_chap_con_diccionario(chap_password_valor: bytes, desafio: bytes, palabras) -> str | None:
    """Lo que puede hacer un espía con un CHAP capturado: probar contraseñas, una por una."""
    for palabra in palabras:
        if chap_verificar(chap_password_valor, palabra, desafio):
            return palabra
    return None


# ===================================================================== MD4 (RFC 1320)
def md4(datos: bytes) -> bytes:
    """MD4 en Python puro. Solo para el hash NT de este laboratorio: MD4 está roto."""
    def rotl(x, n):
        x &= 0xFFFFFFFF
        return ((x << n) | (x >> (32 - n))) & 0xFFFFFFFF

    largo_bits = (8 * len(datos)) & 0xFFFFFFFFFFFFFFFF
    datos = datos + b"\x80" + bytes((55 - len(datos)) % 64) + struct.pack("<Q", largo_bits)
    a, b, c, d = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476
    for i in range(0, len(datos), 64):
        x = struct.unpack("<16I", datos[i:i + 64])
        aa, bb, cc, dd = a, b, c, d
        f = lambda x_, y, z: (x_ & y) | (~x_ & z)
        g = lambda x_, y, z: (x_ & y) | (x_ & z) | (y & z)
        h = lambda x_, y, z: x_ ^ y ^ z
        for k in range(16):  # ronda 1
            s = (3, 7, 11, 19)[k % 4]
            if k % 4 == 0:
                a = rotl(a + f(b, c, d) + x[k], s)
            elif k % 4 == 1:
                d = rotl(d + f(a, b, c) + x[k], s)
            elif k % 4 == 2:
                c = rotl(c + f(d, a, b) + x[k], s)
            else:
                b = rotl(b + f(c, d, a) + x[k], s)
        for j, k in enumerate((0, 4, 8, 12, 1, 5, 9, 13, 2, 6, 10, 14, 3, 7, 11, 15)):  # ronda 2
            s = (3, 5, 9, 13)[j % 4]
            if j % 4 == 0:
                a = rotl(a + g(b, c, d) + x[k] + 0x5A827999, s)
            elif j % 4 == 1:
                d = rotl(d + g(a, b, c) + x[k] + 0x5A827999, s)
            elif j % 4 == 2:
                c = rotl(c + g(d, a, b) + x[k] + 0x5A827999, s)
            else:
                b = rotl(b + g(c, d, a) + x[k] + 0x5A827999, s)
        for j, k in enumerate((0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15)):  # ronda 3
            s = (3, 9, 11, 15)[j % 4]
            if j % 4 == 0:
                a = rotl(a + h(b, c, d) + x[k] + 0x6ED9EBA1, s)
            elif j % 4 == 1:
                d = rotl(d + h(a, b, c) + x[k] + 0x6ED9EBA1, s)
            elif j % 4 == 2:
                c = rotl(c + h(d, a, b) + x[k] + 0x6ED9EBA1, s)
            else:
                b = rotl(b + h(c, d, a) + x[k] + 0x6ED9EBA1, s)
        a, b, c, d = (a + aa) & 0xFFFFFFFF, (b + bb) & 0xFFFFFFFF, (c + cc) & 0xFFFFFFFF, (d + dd) & 0xFFFFFFFF
    return struct.pack("<4I", a, b, c, d)


# ===================================================================== MS-CHAPv2 (RFC 2759)
MAGIA_1 = b"Magic server to client signing constant"
MAGIA_2 = b"Pad to make it do more than one iteration"


def hash_nt(clave: str) -> bytes:
    """NtPasswordHash: MD4 de la contraseña en UTF-16LE. Es lo que guarda Active Directory."""
    return md4(clave.encode("utf-16-le"))


def _clave_des(siete: bytes) -> bytes:
    """De 7 bytes (56 bits) a una clave DES de 8 bytes (7 bits por byte + bit de paridad)."""
    bits = int.from_bytes(siete, "big")
    return bytes(((bits >> (49 - 7 * i)) & 0x7F) << 1 for i in range(8))


def des(bloque8: bytes, clave7: bytes) -> bytes:
    """Un cifrado DES de 8 bytes con una clave de 7 bytes (como lo usa MS-CHAPv2)."""
    k = _clave_des(clave7)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        cifrador = Cipher(TripleDES(k * 3), modes.ECB()).encryptor()  # K,K,K = DES simple
    return cifrador.update(bloque8) + cifrador.finalize()


def hash_del_desafio(desafio_par: bytes, desafio_autenticador: bytes, usuario: str) -> bytes:
    """ChallengeHash: los primeros 8 bytes de SHA1(desafío del par + del servidor + usuario)."""
    return hashlib.sha1(desafio_par + desafio_autenticador + usuario.encode("utf-8")).digest()[:8]


def respuesta_al_desafio(desafio8: bytes, hash_clave: bytes) -> bytes:
    """ChallengeResponse: el hash NT (16 bytes) + 5 ceros = 21 bytes = tres claves DES de 7."""
    z = hash_clave + bytes(5)
    return des(desafio8, z[0:7]) + des(desafio8, z[7:14]) + des(desafio8, z[14:21])


def respuesta_nt(desafio_autenticador: bytes, desafio_par: bytes, usuario: str, clave: str | None = None,
                 hash_clave: bytes | None = None) -> bytes:
    """GenerateNTResponse: los 24 bytes que manda el usuario."""
    h = hash_clave if hash_clave is not None else hash_nt(clave)
    return respuesta_al_desafio(hash_del_desafio(desafio_par, desafio_autenticador, usuario), h)


def respuesta_del_autenticador(hash_clave: bytes, nt_respuesta: bytes, desafio_par: bytes,
                               desafio_autenticador: bytes, usuario: str) -> str:
    """GenerateAuthenticatorResponse: «S=...», la prueba de que el SERVIDOR conocía la clave."""
    hash_hash = md4(hash_clave)
    resumen = hashlib.sha1(hash_hash + nt_respuesta + MAGIA_1).digest()
    desafio = hash_del_desafio(desafio_par, desafio_autenticador, usuario)
    resumen = hashlib.sha1(resumen + desafio + MAGIA_2).digest()
    return "S=" + resumen.hex().upper()


def nuevo_desafio(n: int = 16) -> bytes:
    return os.urandom(n)


# --- dentro de RADIUS (RFC 2548): MS-CHAP-Challenge y MS-CHAP2-Response
def ms_chap2_response(ident: int, desafio_par: bytes, nt_resp: bytes) -> bytes:
    """El valor de MS-CHAP2-Response: Ident(1) Flags(1) Peer-Challenge(16) Reserved(8) Response(24)."""
    return bytes([ident, 0]) + desafio_par + bytes(8) + nt_resp


def leer_ms_chap2_response(valor: bytes) -> tuple[int, bytes, bytes]:
    if len(valor) != 50:
        raise ValueError("MS-CHAP2-Response mide 50 bytes")
    return valor[0], valor[2:18], valor[26:50]


# ===================================================================== la debilidad
def recuperar_ultimos_dos_bytes(desafio8: bytes, nt_resp: bytes) -> bytes | None:
    """El tercer bloque DES usa 2 bytes del hash NT y 5 ceros: bastan 65.536 pruebas.

    Devuelve los 2 últimos bytes del hash NT de la víctima, sin conocer la contraseña.
    """
    objetivo = nt_resp[16:24]
    for n in range(65536):
        candidato = n.to_bytes(2, "big")
        if des(desafio8, candidato + bytes(5)) == objetivo:
            return candidato
    return None


def atacar_mschapv2_con_diccionario(desafio_autenticador: bytes, desafio_par: bytes, usuario: str,
                                    nt_resp: bytes, palabras) -> str | None:
    """Con una captura de MS-CHAPv2 (de un punto de acceso falso, por ejemplo) se prueban
    contraseñas sin volver a hablar con nadie. Primero se filtra por los 2 últimos bytes
    del hash NT (barato) y solo a los candidatos que pasan se les calcula todo."""
    desafio8 = hash_del_desafio(desafio_par, desafio_autenticador, usuario)
    ultimos = recuperar_ultimos_dos_bytes(desafio8, nt_resp)
    for palabra in palabras:
        h = hash_nt(palabra)
        if ultimos is not None and h[14:16] != ultimos:
            continue
        if respuesta_al_desafio(desafio8, h) == nt_resp:
            return palabra
    return None
