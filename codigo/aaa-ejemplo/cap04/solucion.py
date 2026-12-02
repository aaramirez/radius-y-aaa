"""Capítulo 04: autorizar con atributos (VLAN dinámica, políticas por lugar y hora, VSA de la marca W).

    python -m cap04.solucion
"""
from __future__ import annotations

import struct
from datetime import datetime

import pyotp

from radius import radclient as rc
from radius.diccionario import DATOS, Diccionario
from radius.laboratorio import Laboratorio, titulo
from radius.paquete import ACCESS_ACCEPT, Paquete

CASOS = [
    ("mariela", "mariela-lab-2026", "AP-SEDE-07", "FibraEjemplo-Sede", "finanzas por el Wi-Fi"),
    ("rodrigo", "rodrigo-lab-2026", "SW-SEDE-1", None, "NOC por el switch del piso 1"),
    ("rodrigo", "rodrigo-lab-2026", "RT-LAB-1", None, "NOC en la consola de un router"),
    ("graciela", "graciela-lab-2026", "RT-LAB-1", None, "TI en la consola de un router"),
    ("andres", "andres-lab-2026", "VPN-1", None, "ventas intenta la VPN"),
    ("invitado-0412", "bienvenido-0412", "AP-SEDE-07", "FibraEjemplo-Invitados", "invitado a las 10:00"),
    ("invitado-0412", "bienvenido-0412", "AP-SEDE-07", "FibraEjemplo-Sede", "invitado por el SSID de empleados"),
]


def main():
    titulo("1. La misma sede, respuestas distintas")
    with Laboratorio() as lab:
        aaa1, pa, _ = lab.servidor(silencio=True, reloj=lambda: datetime(2026, 12, 1, 10, 0))
        for usuario, clave, nas, ssid, texto in CASOS:
            r, _ = rc.autenticar(usuario, clave, nas=nas, ssid=ssid, puerto=pa)
            print(f"\n{texto} ({usuario} en {nas}{', SSID ' + ssid if ssid else ''}): {r.nombre_codigo}")
            for linea in r.describir().splitlines()[1:]:
                if "Message-Authenticator" not in linea:
                    print("  " + linea.strip())
        aaa1.reloj = lambda: datetime(2026, 12, 1, 22, 0)
        r, _ = rc.autenticar("invitado-0412", "bienvenido-0412", nas="AP-SEDE-07", ssid="FibraEjemplo-Invitados", puerto=pa)
        print(f"\ninvitado a las 22:00: {r.nombre_codigo} ({r.obtener('Reply-Message')})")
        r, _ = rc.autenticar("jorge", "jorge-lab-2026", nas="VPN-1", puerto=pa,
                             codigo=pyotp.TOTP(aaa1.sede.usuarios["jorge"].totp).at(datetime(2026, 12, 1, 22, 0)))
        print(f"técnico en la VPN (con su código): {r.nombre_codigo}: Framed-Pool {r.obtener('Framed-Pool')}, "
              f"Filter-Id {r.obtener('Filter-Id')}")

    titulo("2. Un VSA de la marca W, con y sin su diccionario")
    # Access-Accept con un solo atributo 26: fabricante 4000000003, subtipo 1 (W-Perfil-Wifi) = «empleado»
    interno = struct.pack("!BB", 1, 2 + len(b"empleado")) + b"empleado"
    vsa = struct.pack("!BB", 26, 2 + 4 + len(interno)) + struct.pack("!I", 4000000003) + interno
    crudo = struct.pack("!BBH16s", ACCESS_ACCEPT, 7, 20 + len(vsa), bytes(16)) + vsa
    print(f"Los bytes del atributo: {vsa.hex(' ')}")
    solo_estandar = Diccionario().leer(DATOS / "dictionary")
    print("\nSin el diccionario de la marca W:\n" + Paquete.de_bytes(crudo, solo_estandar).describir("  "))
    print("\nCon el diccionario de la marca W:\n" + Paquete.de_bytes(crudo).describir("  "))


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    main()
