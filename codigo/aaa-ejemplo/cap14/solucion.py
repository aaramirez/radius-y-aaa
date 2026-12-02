"""Capítulo 14: segundo factor TOTP por RADIUS y los grupos del directorio LDAP convertidos en permisos.

    python -m cap14.solucion
    python -m cap14.solucion --publico     # además, intenta el directorio público de pruebas (solo lectura)
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta

import pyotp

from directorio.ldap_local import PERMISOS, DirectorioLocal, probar_publico
from radius import radclient as rc
from radius.laboratorio import Laboratorio, titulo


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--publico", action="store_true")
    args = ap.parse_args(argv)

    titulo("1. La VPN de Jorge: contraseña, Access-Challenge y código TOTP")
    with Laboratorio() as lab:
        aaa1, pa, _ = lab.servidor(silencio=True)
        totp = pyotp.TOTP(aaa1.sede.usuarios["jorge"].totp)
        ahora = datetime.now()
        r, _ = rc.autenticar("jorge", "jorge-lab-2026", nas="VPN-1", puerto=pa)
        print(f"Primera ronda: {r.nombre_codigo} · «{r.obtener('Reply-Message')}» · State {r.obtener('State').hex()[:16]}…")
        de_ahora = totp.at(ahora)
        for texto, codigo in (("código de ahora", de_ahora), ("el mismo código otra vez", de_ahora),
                              ("código de hace 2 minutos", totp.at(ahora - timedelta(minutes=2))),
                              ("código inventado", "123456")):
            r, ms = rc.autenticar("jorge", "jorge-lab-2026", nas="VPN-1", puerto=pa, codigo=codigo)
            print(f"  {texto} ({codigo}): {r.nombre_codigo} {r.obtener('Reply-Message', '') if r.codigo != 2 else ''}")
        aaa1.reloj = lambda: datetime.now() + timedelta(seconds=150)
        r, _ = rc.autenticar("jorge", "jorge-lab-2026", nas="VPN-1", puerto=pa, codigo=totp.now())
        print(f"  servidor con el reloj adelantado 2,5 minutos, código de ahora: {r.nombre_codigo} "
              "(el reloj desfasado es un reclamo clásico)")

    titulo("2. Grupos del directorio a permisos")
    d = DirectorioLocal()
    with Laboratorio() as lab:
        aaa1, pa, _ = lab.servidor(silencio=True, directorio=d)

        def estado(uid, clave):
            sw, _ = rc.autenticar(uid, clave, nas="SW-SEDE-1", puerto=pa)
            vpn, _ = rc.autenticar(uid, clave, nas="VPN-1", puerto=pa)
            grupo = d.grupo(uid)
            vpn_txt = "pide segundo factor" if vpn.codigo == 11 else ("sí" if vpn.codigo == 2 else "no")
            print(f"  {uid:<9} grupo {grupo:<9} VLAN en la sede {sw.obtener('Tunnel-Private-Group-Id')!s:<5} "
                  f"VPN {vpn_txt:<20} TACACS+ {PERMISOS[grupo]['tacacs'] or 'sin consola'}")
            if vpn.codigo == 3:
                print(f"{'':12}(VPN: {vpn.obtener('Reply-Message')})")

        print("Antes:")
        estado("mariela", "mariela-lab-2026")
        estado("jorge", "jorge-lab-2026")
        print("\nGraciela mueve a Mariela de finanzas a noc en el directorio (el servidor AAA no se toca):")
        d.mover("mariela", "noc")
        estado("mariela", "mariela-lab-2026")
        r, _ = rc.autenticar("mariela", "mariela-lab-2026", metodo="chap", nas="SW-SEDE-1", puerto=pa)
        print(f"\nCHAP contra LDAP: {r.nombre_codigo} ({r.obtener('Reply-Message')})")
        r, _ = rc.autenticar("mariela", "mariela-lab-2026", metodo="mschapv2", nas="SW-SEDE-1", puerto=pa)
        print(f"MS-CHAPv2 contra LDAP: {r.nombre_codigo} ({r.obtener('Reply-Message')})")
        r, _ = rc.autenticar("mariela", "clave-mala", nas="SW-SEDE-1", puerto=pa)
        print(f"PAP con la contraseña equivocada (el bind falla): {r.nombre_codigo}")
    if args.publico:
        titulo("3. El directorio público de pruebas (solo lectura)")
        probar_publico()


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    main()
