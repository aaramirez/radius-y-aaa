"""Capítulo 01: las tres preguntas en las cinco puertas de Fibra Ejemplo.

    python -m cap01.solucion

Levanta aaa-1 y tacacs-1 en este mismo programa y hace pasar a una persona por cada puerta:
quién pregunta, con qué protocolo, y qué responde cada una de las tres preguntas.
"""
from __future__ import annotations

import pyotp

from diameter.gy import simular
from radius import radclient as rc
from radius.laboratorio import Laboratorio, titulo
from tacacs.cliente import ClienteTacacs

ATRIBUTOS_DE_AUTORIZACION = ("Tunnel-Private-Group-Id", "Filter-Id", "Framed-Pool", "Session-Timeout",
                             "W-Rol-Admin", "W-Ancho-Banda-Kbps", "Service-Type")


def autorizacion(r) -> str:
    partes = []
    for nombre in ATRIBUTOS_DE_AUTORIZACION:
        v = r.obtener(nombre)
        if v is not None:
            partes.append(f"{'VLAN' if nombre == 'Tunnel-Private-Group-Id' else nombre}={v}")
    return ", ".join(partes) or "-"


def main():
    with Laboratorio() as lab:
        aaa1, pa, pc = lab.servidor(silencio=True)
        tac, pt = lab.tacacs(silencio=True)
        filas = []

        titulo("Puerta 1: el Wi-Fi de la sede (802.1X; aquí PAP en lugar de EAP)")
        r, ms = rc.autenticar("mariela", "mariela-lab-2026", nas="AP-SEDE-07", ssid="FibraEjemplo-Sede", puerto=pa)
        rc.contabilidad("start", "mariela", "AP7-000001", "AP-SEDE-07", puerto=pc)
        rc.contabilidad("stop", "mariela", "AP7-000001", "AP-SEDE-07", puerto=pc, segundos=3600,
                        entrada=35_000_000, salida=870_000_000, causa="User-Request")
        print(f"Autenticación: {r.nombre_codigo} · Autorización: {autorizacion(r)}")
        filas.append(("Wi-Fi de la sede", "AP-SEDE-07 -> aaa-1", "RADIUS (EAP)", r.nombre_codigo, autorizacion(r),
                      "Start/Stop: 1 h, 870 MB bajados"))

        titulo("Puerta 2: las consolas de los equipos (TACACS+)")
        c = ClienteTacacs("AGR-NORTE-1", puerto=pt)
        res = c.sesion("rodrigo", "rodrigo-lab-2026", ["show ip route", "reload"])
        filas.append(("Consolas de equipos", "AGR-NORTE-1 -> tacacs-1", "TACACS+", "PASS",
                      "por comando: " + ", ".join(f"{cmd} {'sí' if ok else 'no'}" for cmd, ok, _ in res),
                      "cada comando aceptado"))
        r, _ = rc.autenticar("graciela", "graciela-lab-2026", nas="RT-LAB-1", puerto=pa)
        print(f"(El mismo tipo de puerta con RADIUS, en RT-LAB-1: {r.nombre_codigo}, {autorizacion(r)}: un rol para"
              " toda la sesión, sin preguntar comando por comando.)")

        titulo("Puerta 3: la VPN de los técnicos (RADIUS con segundo factor)")
        codigo = pyotp.TOTP(aaa1.sede.usuarios["jorge"].totp).now()
        r, _ = rc.autenticar("jorge", "jorge-lab-2026", nas="VPN-1", puerto=pa, codigo=codigo)
        print(f"Contraseña + código {codigo}: {r.nombre_codigo} · {autorizacion(r)}")
        rc.contabilidad("start", "jorge", "VPN1-000001", "VPN-1", puerto=pc)
        filas.append(("VPN de técnicos", "VPN-1 -> aaa-1", "RADIUS + TOTP", r.nombre_codigo, autorizacion(r),
                      "Start (y Stop al cerrar)"))

        titulo("Puerta 4: el Wi-Fi público de una plaza")
        r, _ = rc.autenticar("graciela@fibraejemplo.example", "graciela-lab-2026", nas="AP-PLAZA-1", puerto=pa)
        print(f"{r.nombre_codigo} · {autorizacion(r)}")
        filas.append(("Wi-Fi público", "AP-PLAZA-1 -> aaa-1", "RADIUS (EAP, OpenRoaming)", r.nombre_codigo,
                      autorizacion(r), "Start/Stop"))

        titulo("Puerta 5: la telefonía móvil (Diameter, la red del operador anfitrión)")
        g = simular(saldo_mb=20, cuota_mb=10, consumo_mb=5, mostrar=None)
        print(f"Gy: {len(g.mensajes)} mensajes; {g.usado / 1e6:g} MB cobrados; saldo final {g.saldo_final / 1e6:g} MB")
        filas.append(("Móvil (operador virtual)", "PGW -> OCS", "Diameter (S6a, Gx, Gy)", "la SIM, por S6a",
                      "cuotas de datos (Gy)", f"{g.usado / 1e6:g} MB cobrados en línea"))

        titulo("Las tres preguntas en cada puerta")
        for puerta, quien, proto, a, b, cuenta in filas:
            print(f"\n{puerta}  [{quien}, {proto}]\n  ¿quién eres?     {a}\n  ¿qué puedes?     {b}\n  ¿cuánto usaste?  {cuenta}")
        print(f"\nContadores de aaa-1: {aaa1.contadores}")
        print(f"Sesiones abiertas en aaa-1 (sin Stop todavía): {[s for _, s in aaa1.sesiones]}")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    main()
