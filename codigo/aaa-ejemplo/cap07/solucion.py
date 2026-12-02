"""Capítulo 07: el proxy por realm y qué pasa cuando se cae un servidor, con y sin Status-Server.

    python -m cap07.solucion
"""
from __future__ import annotations

import time

from radius import radclient as rc
from radius.laboratorio import Laboratorio, titulo
from radius.red import SinRespuesta
from radius.sede import DATOS

USUARIOS = [("graciela", "graciela-lab-2026"), ("graciela@fibraejemplo.example", "graciela-lab-2026"),
            ("estudiante-01@universidad.example", "estudiante-lab-2026"),
            ("docente-07@universidad.example", "otra-clave"), ("alguien@otro.example", "x")]


def montar(lab, **opciones):
    a1, p1, _ = lab.servidor(silencio=True, contabilidad=False)
    a2, p2, _ = lab.servidor(nombre="aaa-2", silencio=True, contabilidad=False)
    uni, pu, _ = lab.servidor(DATOS / "universidad.toml", silencio=True, contabilidad=False)
    proxy, pp = lab.proxy(puertos={"aaa-1": p1, "aaa-2": p2, "radius-universidad": pu}, **opciones)
    return a1, a2, uni, proxy, pp


def main():
    titulo("1. Enrutar por realm")
    with Laboratorio() as lab:
        a1, a2, uni, proxy, pp = montar(lab, silencio=True)
        for usuario, clave in USUARIOS:
            r, _ = rc.autenticar(usuario, clave, puerto=pp)
            ultimo = [e for e in proxy.eventos if usuario in e][-1]
            print(f"{usuario:<36} {r.nombre_codigo:<14} {ultimo.split(': ', 1)[-1] if 'realm' in ultimo else ultimo}")
        print(f"\nPedidos atendidos: aaa-1 {a1.contadores['accept'] + a1.contadores['reject']}, "
              f"radius-universidad {uni.contadores['accept'] + uni.contadores['reject']}; "
              f"rechazados en el proxy por no tener dueño: {proxy.contadores['sin_dueno']}")

    titulo("2. Se cae aaa-1: un pedido cada 0,25 s durante 8 s; aaa-1 se apaga a los 2 s")
    for status in (True, False):
        with Laboratorio() as lab:
            a1, a2, uni, proxy, pp = montar(lab, status_server=status, intervalo=0.5, espera=0.5, revivir=2.5,
                                            silencio=True)
            perdidos, inicio, apagado = [], time.monotonic(), False
            while (t := time.monotonic() - inicio) < 8:
                if t >= 2 and not apagado:
                    lab.apagar(a1)
                    apagado = True
                try:
                    rc.autenticar("graciela", "graciela-lab-2026", puerto=pp, espera=0.7, intentos=1)
                except SinRespuesta:
                    perdidos.append(round(t, 1))
                time.sleep(0.25)
            print(f"\n{'CON' if status else 'SIN'} Status-Server: {len(perdidos)} pedidos perdidos (a los {perdidos} s); "
                  f"aaa-2 atendió {a2.contadores['accept']}")
            for e in proxy.eventos:
                if "CAÍDO" in e or "VOLVIÓ" in e or "vuelvo a probar" in e or "PERDIDO" in e:
                    print("   " + e)


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    main()
