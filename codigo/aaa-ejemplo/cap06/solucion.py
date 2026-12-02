"""Capítulo 06: la línea de tiempo de una sesión, las sesiones huérfanas y la cuarentena por CoA.

    python -m cap06.solucion

Escribe la contabilidad en salida/cap06/aaa-1-contabilidad.jsonl y la muestra al final.
"""
from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

from radius import radclient as rc
from radius.laboratorio import Laboratorio, titulo
from radius.servidor import mandar_coa

SALIDA = Path("salida") / "cap06"


def main():
    shutil.rmtree(SALIDA, ignore_errors=True)
    with Laboratorio() as lab:
        aaa1, pa, pc = lab.servidor(registros=SALIDA, silencio=True)
        ap = lab.nas("AP-SEDE-07", pa, pc)

        titulo("1. Dos empleados navegan; uno se va y el punto de acceso se reinicia")
        s1 = ap.conectar("mariela", "mariela-lab-2026", ssid="FibraEjemplo-Sede")
        s2 = ap.conectar("rodrigo", "rodrigo-lab-2026", ssid="FibraEjemplo-Sede")
        for _ in range(3):
            time.sleep(0.4)
            ap.trafico(s1, 150_000, 2_400_000)   # entrada = sube la usuaria; salida = baja
            ap.trafico(s2, 90_000, 900_000)
            ap.interim(s1)
            ap.interim(s2)
        ap.desconectar(s2)
        print(f"Sesiones abiertas en aaa-1 antes del reinicio: {[k[1] for k in aaa1.sesiones]}")
        ap.reiniciar()
        print(f"Sesiones abiertas en aaa-1 después del Accounting-On: {[k[1] for k in aaa1.sesiones]}")

        titulo("2. Un equipo infectado: CoA a cuarentena y después Disconnect")
        s3 = ap.conectar("mariela", "mariela-lab-2026", ssid="FibraEjemplo-Sede")
        secreto = rc.datos_del_nas("AP-SEDE-07")[0]
        vlan = [("Tunnel-Type", "VLAN"), ("Tunnel-Medium-Type", "IEEE-802")]
        casos = [("CoA a la VLAN 999", [("Acct-Session-Id", s3), *vlan, ("Tunnel-Private-Group-Id", "999")], False),
                 ("CoA a una VLAN que no existe (4000)", [("Acct-Session-Id", s3), *vlan, ("Tunnel-Private-Group-Id", "4000")], False),
                 ("CoA con un atributo que el equipo no sabe aplicar", [("Acct-Session-Id", s3), ("Framed-Pool", "otro")], False),
                 ("Disconnect", [("Acct-Session-Id", s3)], True),
                 ("Disconnect de una sesión que ya no existe", [("Acct-Session-Id", s3)], True)]
        for texto, atributos, disconnect in casos:
            r = mandar_coa("127.0.0.1", ap.puerto_coa, secreto, atributos, disconnect=disconnect)
            causa = r.obtener("Error-Cause")
            nombres = {v: n for n, v in r.dic.atributo("Error-Cause").valores.items()}
            print(f"  {texto}: {r.nombre_codigo}" + (f" (Error-Cause {nombres.get(causa, causa)})" if causa else ""))
            if texto.startswith("CoA a la VLAN 999"):
                print("    tabla del punto de acceso:\n" + "\n".join("    " + l for l in ap.tabla().splitlines()))
            time.sleep(0.3)

    titulo("3. La contabilidad que quedó en el servidor")
    for linea in (SALIDA / "aaa-1-contabilidad.jsonl").read_text(encoding="utf-8").splitlines():
        e = json.loads(linea)
        if e["tipo"] in ("Accounting-On", "Accounting-Off"):
            print(f"{e['ts'][11:19]}  {e['tipo']:<15} {e['nas']}: huérfanas cerradas {e['huerfanas']}")
        else:
            print(f"{e['ts'][11:19]}  {e['tipo']:<15} {e['sesion']:<11} {e['usuario']:<8} {e['segundos']:>3} s  "
                  f"Input {e['bytes_entrada']:>9,} B  Output {e['bytes_salida']:>10,} B")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    main()
