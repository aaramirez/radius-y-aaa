"""Capítulo 10: el puerto del switch (802.1X y MAB), la MAC falsificada y la clave de cada empleado.

    python -m cap10.solucion
"""
from __future__ import annotations

import os

from eap import claves_wifi as W
from radius import radclient as rc
from radius.laboratorio import Laboratorio, titulo

IMPRESORA = "a0-b1-c2-d3-e4-f5"


def main():
    titulo("1. Cuatro equipos en el switch SW-SEDE-3")
    casos = [
        ("laptop de Rodrigo (802.1X)", "rodrigo", "rodrigo-lab-2026", "02-1A-2B-3C-4D-01", None),
        ("impresora (MAB)", IMPRESORA, IMPRESORA, IMPRESORA.upper(), "impresora"),
        ("teléfono IP desconocido (MAB)", "02-99-88-77-66-55", "02-99-88-77-66-55", "02-99-88-77-66-55", "telefono-ip"),
        ("laptop con la MAC de la impresora (MAB)", IMPRESORA, IMPRESORA, IMPRESORA.upper(), "laptop-windows"),
    ]
    for perfilado in (False, True):
        print(f"\nServidor {'CON' if perfilado else 'sin'} perfilado de equipos:")
        with Laboratorio() as lab:
            _, pa, _ = lab.servidor(silencio=True, perfilado=perfilado)
            for texto, usuario, clave, mac, perfil in casos:
                extra = [("W-Perfil-Equipo", perfil)] if perfil else []
                r, _ = rc.autenticar(usuario, clave, nas="SW-SEDE-3", mac=mac, extra=extra, puerto=pa)
                vlan = r.obtener("Tunnel-Private-Group-Id")
                print(f"  {texto:<42} {r.nombre_codigo:<14} "
                      f"{'VLAN ' + vlan if vlan else r.obtener('Reply-Message', '')}")
    print("\nSin perfilado, la laptop con la MAC copiada entra a la VLAN de impresoras (140). Con perfilado, el switch\n"
          "informa lo que vio del equipo (W-Perfil-Equipo) y el servidor la manda a cuarentena (999).")

    titulo("2. De EAP a la clave de cifrado de cada empleado")
    mac_ap = bytes.fromhex("aabbcc006017")
    tks = {}
    for nombre, mac in (("Graciela", "021a2b3c4d5e"), ("Mariela", "021a2b3c4d77"), ("Irene", "021a2b3c4d88")):
        msk = os.urandom(64)   # la deja EAP-TLS (simulada; ver eap/recorrido_tls.py)
        print(f"\n{nombre}: PMK {W.pmk_de_msk(msk).hex()[:24]}…")
        W.saludo_de_4_pasos(W.pmk_de_msk(msk), W.pmk_de_msk(msk), mac_ap, bytes.fromhex(mac), mostrar=lambda l: print("  " + l))
        tks[nombre] = W.ptk(W.pmk_de_msk(msk), mac_ap, bytes.fromhex(mac), bytes(32), bytes(32))["TK"]
    print(f"\n¿Alguna clave repetida entre empleados? {'sí' if len(set(tks.values())) < len(tks) else 'no'}")
    pmk_personal = W.pmk_de_frase("clave-de-la-oficina", "FibraEjemplo-Sede")
    print(f"Con WPA2-Personal, la PMK de todos sería la misma: {pmk_personal.hex()[:24]}…")
    print("\nUn intruso que no pasó por EAP:")
    W.saludo_de_4_pasos(os.urandom(32), os.urandom(32), mac_ap, bytes.fromhex("021a2b3c4d99"), mostrar=lambda l: print("  " + l))


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    main()
