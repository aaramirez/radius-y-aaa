"""Capítulo 12: la política de TACACS+ por rol y «¿quién cambió esto?» en la contabilidad.

    python -m cap12.solucion

La noche simulada se escribe en salida/tacacs-noche.jsonl, con el mismo formato que
registros/tacacs-1-contabilidad.jsonl (el que escribe python -m tacacs.servidor).
"""
from __future__ import annotations

import json
import random
from datetime import datetime, timedelta
from pathlib import Path

from radius.laboratorio import Laboratorio, titulo
from tacacs.cliente import ClienteTacacs

SALIDA = Path("salida") / "tacacs-noche.jsonl"
COMANDOS = ["show ip route", "show interfaces", "configure terminal", "ip route 10.40.0.0 255.255.0.0 10.10.1.6",
            "no ip route 10.40.0.0 255.255.0.0 10.10.1.6", "clear counters", "reload", "write erase"]
PERSONAS = [("jorge", "jorge-lab-2026", "técnico"), ("daniela", "daniela-lab-2026", "operadora"),
            ("rodrigo", "rodrigo-lab-2026", "ingeniero"), ("beatriz", "beatriz-lab-2026", "jefa de turno")]


def generar_noche(ruta: Path, semilla: int = 3) -> None:
    """Una noche de consolas del NOC, de 22:00 a 06:00, con la ruta borrada a las 3:07."""
    azar = random.Random(semilla)
    inicio = datetime(2026, 11, 24, 22, 0)
    eventos = []
    equipos = ["OLT-NORTE-1", "OLT-NORTE-3", "AGR-NORTE-1", "BNG-NORTE-1", "CORE-1", "CORE-2"]
    rutina = [("daniela", "10.10.40.34", ["show interfaces", "show logging", "show ont info 0/5/3", "ping 10.10.2.12"]),
              ("rodrigo", "10.10.40.15", ["show ip route", "show bgp summary", "show interfaces"]),
              ("jorge", "10.10.40.33", ["show ont info 0/5/1", "show version"])]
    for minuto in range(0, 8 * 60, 7):
        usuario, origen, comandos = azar.choice(rutina)
        ts = inicio + timedelta(minutes=minuto, seconds=azar.randrange(60))
        eventos.append({"ts": ts.isoformat(), "servidor": "tacacs-1", "tipo": "comando", "usuario": usuario,
                        "equipo": azar.choice(equipos), "origen": origen, "comando": azar.choice(comandos),
                        "resultado": "ejecutado"})
    # Lo que pasó: Rodrigo quiso quitar una ruta de prueba y borró la de producción en AGR-NORTE-1.
    base = datetime(2026, 11, 25, 3, 6, 12)
    for seg, comando, resultado in ((0, "show ip route 10.30.0.0", "ejecutado"), (31, "configure terminal", "ejecutado"),
                                    (89, "no ip route 10.30.0.0 255.255.0.0 10.10.1.2", "ejecutado"), (97, "end", "ejecutado"),
                                    (140, "reload", "negado")):
        eventos.append({"ts": (base + timedelta(seconds=seg)).isoformat(), "servidor": "tacacs-1", "tipo": "comando",
                        "usuario": "rodrigo", "equipo": "AGR-NORTE-1", "origen": "10.10.40.15", "comando": comando,
                        "resultado": resultado})
    eventos.sort(key=lambda e: e["ts"])
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("\n".join(json.dumps(e, ensure_ascii=False) for e in eventos) + "\n", encoding="utf-8")


def buscar(ruta: Path, equipo: str, desde: str, hasta: str, palabra: str) -> list[dict]:
    salida = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        e = json.loads(linea)
        if e["equipo"] == equipo and desde <= e["ts"][11:16] <= hasta and palabra in e.get("comando", ""):
            salida.append(e)
    return salida


def main():
    titulo("1. La misma lista de comandos, cuatro roles")
    with Laboratorio() as lab:
        tac, pt = lab.tacacs(silencio=True)
        print(f"{'comando':<46}" + "".join(f"{p[2]:<15}" for p in PERSONAS))
        resultados = {}
        for usuario, clave, _ in PERSONAS:
            res = ClienteTacacs("AGR-NORTE-1", puerto=pt).sesion(usuario, clave, COMANDOS, mostrar=lambda *_: None)
            resultados[usuario] = {c: ok for c, ok, _ in res}
        for c in COMANDOS:
            print(f"{c:<46}" + "".join(f"{'sí' if resultados[u][c] else 'NO':<15}" for u, _, _ in PERSONAS))
        print(f"\nContadores de tacacs-1: {tac.contadores}")

    titulo("2. ¿Quién cambió esto? El AGR-NORTE-1 perdió la ruta 10.30.0.0/16 cerca de las 3:00")
    generar_noche(SALIDA)
    total = len(SALIDA.read_text(encoding="utf-8").splitlines())
    print(f"{SALIDA}: {total} registros de la noche. Filtro: equipo AGR-NORTE-1, de 02:30 a 03:30, comandos «ip route».")
    for e in buscar(SALIDA, "AGR-NORTE-1", "02:30", "03:30", "ip route"):
        print(f"  {e['ts'].replace('T', ' ')}  {e['usuario']} desde {e['origen']}: «{e['comando']}» ({e['resultado']})")
    print("\nTodo el contexto de esa persona en ese equipo, cinco minutos antes y después:")
    for e in buscar(SALIDA, "AGR-NORTE-1", "03:01", "03:12", ""):
        print(f"  {e['ts'][11:19]}  {e['usuario']:<8} {e['comando']:<46} {e['resultado']}")
    print("\nRespuesta: a las 03:07:41 rodrigo (desde 10.10.40.15, su dirección de la VPN) escribió\n"
          "«no ip route 10.30.0.0 255.255.0.0 10.10.1.2» en AGR-NORTE-1. Su rol de ingeniero lo permite, así que la\n"
          "contabilidad, no la autorización, es la que contesta. Un minuto después intentó «reload» y se lo negaron.")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    main()
