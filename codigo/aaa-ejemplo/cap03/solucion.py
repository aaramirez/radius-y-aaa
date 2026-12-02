"""Capítulo 03: leer y armar un Access-Request, a mano con struct y con pyrad.

    python -m cap03.solucion
"""
from __future__ import annotations

import hashlib
import os
import socket
import struct

from pyrad.dictionary import Dictionary
from pyrad.packet import AuthPacket

from radius import autenticador as A
from radius.diccionario import rutas
from radius.laboratorio import Laboratorio, titulo
from radius.paquete import Paquete, mapa_de_bytes, volcado
from radius.red import enviar

SECRETO = b"testing123"   # el de «radclient» en sede.toml (LABORATORIO)


def a_mano(identificador: int, autenticador: bytes) -> bytes:
    """Un Access-Request byte por byte, sin ninguna biblioteca RADIUS."""
    def atributo(tipo: int, valor: bytes) -> bytes:
        return struct.pack("!BB", tipo, 2 + len(valor)) + valor

    # User-Password (RFC 2865, 5.2): contraseña rellenada a 16 bytes, XOR con MD5(secreto + autenticador)
    clave = b"graciela-lab-2026"
    relleno = clave + bytes(-len(clave) % 16)
    oculta, anterior = b"", autenticador
    for i in range(0, len(relleno), 16):
        mascara = hashlib.md5(SECRETO + anterior).digest()
        bloque = bytes(a ^ b for a, b in zip(relleno[i:i + 16], mascara))
        oculta, anterior = oculta + bloque, bloque
    atributos = (atributo(1, b"graciela")                         # User-Name
                 + atributo(2, oculta)                            # User-Password
                 + atributo(32, b"radclient")                     # NAS-Identifier
                 + atributo(4, socket.inet_aton("10.10.60.250"))  # NAS-IP-Address
                 + atributo(61, struct.pack("!I", 19)))           # NAS-Port-Type = Wireless-802.11
    largo = 20 + len(atributos)
    return struct.pack("!BBH16s", 1, identificador, largo, autenticador) + atributos


def main():
    autenticador = os.urandom(16)
    titulo("1. Un Access-Request armado a mano con struct")
    datos = a_mano(42, autenticador)
    print(volcado(datos))
    print()
    for inicio, fin, texto in mapa_de_bytes(datos):
        print(f"  bytes {inicio:>3}-{fin - 1:<3} {texto}")
    leido = Paquete.de_bytes(datos)
    print("\nLeído con radius.paquete:\n" + leido.describir())
    print(f"User-Password destapada con el secreto: {A.revelar_clave(leido.crudos('User-Password')[0], SECRETO, autenticador)}")

    titulo("2. El mismo pedido con pyrad (una biblioteca pública)")
    dic = Dictionary(*rutas())
    p = AuthPacket(code=1, id=43, secret=SECRETO, dict=dic, authenticator=autenticador)
    p["User-Name"] = "graciela"
    p["User-Password"] = p.PwCrypt("graciela-lab-2026")
    p["NAS-Identifier"] = "radclient"
    p["NAS-IP-Address"] = "10.10.60.250"
    p["NAS-Port-Type"] = "Wireless-802.11"
    datos_pyrad = p.RequestPacket()
    print(volcado(datos_pyrad))
    print(f"\nMiden lo mismo: {len(datos)} y {len(datos_pyrad)} bytes; "
          f"idénticos salvo el identificador: {datos[2:] == datos_pyrad[2:]}")

    titulo("3. Los dos contra el servidor aaa-1")
    with Laboratorio() as lab:
        _, pa, _ = lab.servidor(silencio=True)
        for nombre, crudo, auth in (("a mano", datos, autenticador), ("pyrad", datos_pyrad, autenticador)):
            respuesta, ms = enviar(crudo, "127.0.0.1", pa,
                                   aceptar=lambda r, a=auth: A.verificar_respuesta(r, a, SECRETO)[0])
            r = Paquete.de_bytes(respuesta)
            print(f"\n{nombre}: {r.nombre_codigo} en {ms:.1f} ms (id {r.identificador}, el mismo del pedido)")
            print(r.describir("  "))
        respuesta_pyrad = p.CreateReply(packet=respuesta)
        print(f"\npyrad también verifica la firma de la respuesta: {p.VerifyReply(respuesta_pyrad, respuesta)}")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    main()
