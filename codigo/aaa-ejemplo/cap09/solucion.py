"""Capítulo 09: EAP-TLS con TLS 1.3 y 1.2, el gemelo malvado y por qué PEAP sin validar regala la contraseña.

    python -m cap09.solucion
"""
from __future__ import annotations

import contextlib
import io
import os

from cap02.solucion import palabras
from eap.recorrido_tls import correr
from radius import chap
from radius.laboratorio import titulo


def silencioso(**opciones):
    with contextlib.redirect_stdout(io.StringIO()):
        return correr(**opciones)


def main():
    titulo("1. EAP-TLS: TLS 1.3 frente a TLS 1.2")
    print(f"{'versión':<9} {'resultado':<26} {'rondas RADIUS':<14} {'bytes RADIUS':<13} ¿un espía ve el certificado?")
    for tls13 in (True, False):
        r = silencioso(tls13=tls13)
        print(f"{'1.3' if tls13 else '1.2':<9} {r.motivo:<26} {r.pedidos_radius:<14} {r.bytes_radius:<13} "
              f"{'sí' if r.espia_ve_certificado else 'no'}")

    titulo("2. El gemelo malvado del Wi-Fi de la sede")
    for validar in (True, False):
        r = silencioso(servidor_falso=True, validar=validar)
        print(f"\nLa laptop {'VALIDA' if validar else 'NO valida'} el certificado del servidor:")
        print(f"  {'se une a la red del atacante' if r.exito else 'no se conecta'}: {r.motivo}")
        if r.exito:
            print(f"  el atacante vio el certificado «{r.identidad_vista}» (público) y ninguna contraseña")

    titulo("3. PEAP sin validar el certificado: dentro del túnel va MS-CHAPv2 (simulado)")
    print("La laptop de una empleada con la contraseña débil «verano2026» abre el túnel PEAP con el servidor falso;\n"
          "el atacante es el otro extremo del túnel, así que ve el MS-CHAPv2 de adentro:")
    desafio_srv, desafio_par = os.urandom(16), os.urandom(16)
    nt = chap.respuesta_nt(desafio_srv, desafio_par, "empleada", "verano2026")
    print(f"  capturado: desafío {desafio_srv.hex()[:16]}…, respuesta NT {nt.hex()[:16]}…")
    hallada = chap.atacar_mschapv2_con_diccionario(desafio_srv, desafio_par, "empleada", nt, palabras())
    print(f"  diccionario sin conexión: «{hallada}»")
    print("\nCon EAP-TLS no hay contraseña que robar; con PEAP, validar el certificado del servidor (y el nombre\n"
          "aaa.fibraejemplo.example) es lo único que impide entregarla.")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    main()
