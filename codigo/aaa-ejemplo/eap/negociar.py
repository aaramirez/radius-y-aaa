"""La negociación del método EAP (capítulo 08).

El servidor propone un método; si al usuario no le sirve, contesta con un Nak
(«prefiero estos») y el servidor elige otro de su lista, o se rinde con EAP-Failure.

    python -m eap.negociar --servidor TLS,PEAP --usuario TLS
    python -m eap.negociar --servidor TLS,PEAP --usuario PEAP,TTLS
    python -m eap.negociar --servidor TLS --usuario PEAP,TTLS
"""
from __future__ import annotations

import argparse

from . import eap as E

POR_NOMBRE = {n.upper(): t for t, n in E.NOMBRE_TIPO.items()}


def negociar(servidor: list[str], usuario: list[str], mostrar=print) -> tuple[str | None, list[str]]:
    """Devuelve (método acordado o None, lista de mensajes)."""
    mensajes = []

    def decir(quien, eap_):
        linea = f"{quien:<22} {eap_.describir()}"
        mensajes.append(linea)
        if mostrar:
            mostrar(linea)

    tipos_srv = [POR_NOMBRE[m.upper()] for m in servidor]
    tipos_usr = [POR_NOMBRE[m.upper()] for m in usuario]
    decir("servidor -> usuario", E.Eap(E.REQUEST, 1, E.IDENTITY))
    decir("usuario -> servidor", E.Eap(E.RESPONSE, 1, E.IDENTITY, b"anonymous@fibraejemplo.example"))
    propuesta = tipos_srv[0]
    decir("servidor -> usuario", E.Eap(E.REQUEST, 2, propuesta))
    if propuesta in tipos_usr:
        decir("usuario -> servidor", E.Eap(E.RESPONSE, 2, propuesta))
        return E.NOMBRE_TIPO[propuesta], mensajes
    # Nak: «ese no; puedo estos» (0 = ninguno)
    decir("usuario -> servidor", E.Eap(E.RESPONSE, 2, E.NAK, bytes(tipos_usr or [0])))
    for t in tipos_srv[1:]:
        if t in tipos_usr:
            decir("servidor -> usuario", E.Eap(E.REQUEST, 3, t))
            decir("usuario -> servidor", E.Eap(E.RESPONSE, 3, t))
            return E.NOMBRE_TIPO[t], mensajes
    decir("servidor -> usuario", E.Eap(E.FAILURE, 3))
    return None, mensajes


def principal(argv=None):
    ap = argparse.ArgumentParser(description="Negociación del método EAP con Nak.")
    ap.add_argument("--servidor", default="TLS,PEAP", help="métodos que acepta el servidor, en orden de preferencia")
    ap.add_argument("--usuario", default="PEAP", help="métodos que tiene configurados el usuario")
    args = ap.parse_args(argv)
    metodo, mensajes = negociar(args.servidor.split(","), args.usuario.split(","))
    print(f"\nAcuerdo: {metodo or 'ninguno (EAP-Failure)'} en {len(mensajes)} mensajes")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    principal()
