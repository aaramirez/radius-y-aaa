"""Capítulo 08: negociar el método EAP y ver el sobre dentro de RADIUS.

    python -m cap08.solucion
"""
from __future__ import annotations

import os

from eap import eap as E
from eap.negociar import negociar
from radius import autenticador as A
from radius import radclient as rc
from radius.laboratorio import Laboratorio, titulo
from radius.paquete import Paquete, volcado
from radius.red import SinRespuesta, enviar


def main():
    titulo("1. Negociar el método")
    for servidor, usuario in ((["TLS", "PEAP"], ["TLS"]), (["TLS", "PEAP"], ["PEAP", "TTLS"]), (["TLS"], ["PEAP", "TTLS"])):
        print(f"\nservidor acepta {servidor}, usuario tiene {usuario}:")
        metodo, mensajes = negociar(servidor, usuario, mostrar=lambda l: print("  " + l))
        print(f"  -> {metodo or 'sin acuerdo'} en {len(mensajes)} mensajes")

    titulo("2. EAP-Response/Identity dentro de un Access-Request")
    identidad = E.Eap(E.RESPONSE, 1, E.IDENTITY, b"anonymous@fibraejemplo.example").a_bytes()
    print(f"El EAP ({len(identidad)} bytes): {identidad.hex(' ')}")
    p = rc.nuevo_access_request("anonymous@fibraejemplo.example", "AP-SEDE-07", "wifi", "10.10.60.17",
                                ssid="FibraEjemplo-Sede", mac="02-1A-2B-3C-4D-5E")
    for trozo in E.en_atributos(identidad):
        p.agregar("EAP-Message", trozo)
    secreto = rc.datos_del_nas("AP-SEDE-07")[0]
    datos = A.armar_pedido(p, secreto, con_ma=True)
    print(Paquete.de_bytes(datos, p.dic).describir() + "\n" + volcado(datos))
    print("El punto de acceso no abre el sobre: copia los bytes del EAP en EAP-Message y firma el paquete.")

    titulo("3. Un EAP grande (un certificado) partido en atributos de 253 bytes")
    grande = E.Eap(E.REQUEST, 5, E.TLS, E.fragmentar(os.urandom(3000), 3000)[0]).a_bytes()
    trozos = E.en_atributos(grande)
    print(f"EAP de {len(grande)} bytes -> {len(trozos)} atributos EAP-Message: {[len(t) for t in trozos]}")
    print(f"Fragmentado por EAP-TLS en trozos de 1.000 bytes: {[len(f) for f in E.fragmentar(os.urandom(3000), 1000)]} "
          "(el primero trae la bandera L y 4 bytes de largo total)")

    titulo("4. EAP sin Message-Authenticator: siempre descartado (RFC 3579)")
    with Laboratorio() as lab:
        aaa1, pa, _ = lab.servidor(silencio=True)
        for con_ma in (False, True):
            q = Paquete.de_bytes(datos)
            q.quitar("Message-Authenticator")
            q.autenticador = bytes(16)
            crudo = A.armar_pedido(q, secreto, con_ma=con_ma)
            try:
                r, _ = enviar(crudo, "127.0.0.1", pa, espera=0.3, intentos=1)
                print(f"  {'con' if con_ma else 'sin'} Message-Authenticator: {Paquete.de_bytes(r).nombre_codigo} "
                      f"({Paquete.de_bytes(r).obtener('Reply-Message')})")
            except SinRespuesta:
                print(f"  {'con' if con_ma else 'sin'} Message-Authenticator: sin respuesta (descartado)")
        print("  (El servidor de ejemplo no implementa EAP: para el recorrido completo, python -m eap.recorrido_tls)")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    main()
