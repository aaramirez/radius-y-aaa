"""Capítulo 16: el tablero de un día de AAA y el diagnóstico de cinco reclamos.

    python -m cap16.solucion
    python -m cap16.solucion --dia 2026-11-30 --semilla 7

Genera un día de registros SIMULADOS (salida/registros-dia.jsonl, con el formato de
registros/aaa-1.jsonl), los resume cada 15 minutos y busca cuándo empezó a fallar algo.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

from radius.laboratorio import titulo

SALIDA = Path("salida") / "registros-dia.jsonl"
EMPLEADOS = [f"empleado-{i:03d}" for i in range(1, 301)]
TECNICOS = ["jorge", "marta", "raul"] + [f"tecnico-{i:02d}" for i in range(4, 41)]
NOC = ["rodrigo", "daniela", "beatriz"]


def volumen(minuto: int) -> float:
    """Pedidos por minuto según la hora: el pico de la mañana del lunes y la vuelta del almuerzo."""
    h = minuto / 60
    return 4 * (0.5 + 9 * math.exp(-((h - 8.2) ** 2) / 0.3) + 3 * math.exp(-((h - 13.6) ** 2) / 0.2) + (2 if 8 < h < 18 else 0))


def generar(dia: datetime, semilla: int, ruta: Path) -> int:
    """Un día con un incidente: de 10:40 a 11:25 la réplica del directorio responde en 3 a 5 segundos."""
    azar = random.Random(semilla)
    eventos = []
    for minuto in range(6 * 60, 21 * 60):
        ts0 = dia + timedelta(minutes=minuto)
        incidente = 10 * 60 + 40 <= minuto < 11 * 60 + 25
        for _ in range(int(azar.expovariate(1 / volumen(minuto)))):
            ts = ts0 + timedelta(seconds=azar.random() * 60)
            puerta = azar.choices(["wifi", "switch", "vpn", "consola"], [60, 25, 10, 5])[0]
            usuario = (azar.choice(TECNICOS) if puerta == "vpn" else azar.choice(NOC) if puerta == "consola"
                       else azar.choice(EMPLEADOS))
            nas = {"wifi": f"AP-SEDE-{azar.randint(1, 12):02d}", "switch": azar.choice(["SW-SEDE-1", "SW-SEDE-2", "SW-SEDE-3"]),
                   "vpn": azar.choice(["VPN-1", "VPN-2"]), "consola": azar.choice(["AGR-NORTE-1", "OLT-NORTE-1", "CORE-1"])}[puerta]
            servidor = "tacacs-1" if puerta == "consola" else azar.choice(["aaa-1", "aaa-2"])
            ms = azar.lognormvariate(math.log(25), 0.4)
            resultado, motivo = "accept", "ok"
            if incidente and servidor == "aaa-1":
                ms = azar.uniform(3000, 5200)   # cada pedido espera a la réplica lenta del directorio
                if puerta == "vpn" or ms > 4500:
                    resultado, motivo = "reject", "tiempo de espera del directorio"
            r = azar.random()
            if resultado == "accept":
                if r < 0.025:
                    resultado, motivo = "reject", "usuario o contraseña incorrectos"
                elif r < 0.030 and puerta == "vpn":
                    resultado, motivo = "reject", "código de segundo factor incorrecto"
                elif r < 0.034 and puerta in ("wifi", "switch"):
                    resultado, motivo = "reject", "certificado del cliente vencido"
            eventos.append({"ts": ts.isoformat(timespec="milliseconds"), "servidor": servidor, "nas": nas, "puerta": puerta,
                            "usuario": usuario, "metodo": "EAP" if puerta in ("wifi", "switch") else "PAP",
                            "resultado": resultado, "motivo": motivo, "ms": round(ms, 1)})
    eventos.sort(key=lambda e: e["ts"])
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("\n".join(json.dumps(e, ensure_ascii=False) for e in eventos) + "\n", encoding="utf-8")
    return len(eventos)


def tablero(ruta: Path) -> list[dict]:
    """Cada 15 minutos: pedidos, % de rechazo, latencia p95 y el motivo de rechazo más común."""
    franjas = defaultdict(list)
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        e = json.loads(linea)
        t = datetime.fromisoformat(e["ts"])
        franjas[t.replace(minute=t.minute // 15 * 15, second=0, microsecond=0)].append(e)
    filas = []
    for inicio in sorted(franjas):
        es = franjas[inicio]
        rechazos = [e for e in es if e["resultado"] == "reject"]
        lat = sorted(e["ms"] for e in es)
        filas.append({"inicio": inicio, "pedidos": len(es), "rechazo": len(rechazos) / len(es),
                      "p95": lat[int(0.95 * (len(lat) - 1))],
                      "motivo": Counter(e["motivo"] for e in rechazos).most_common(1)[0][0] if rechazos else "-",
                      "servidores": Counter(e["servidor"] for e in es if e["ms"] > 1000)})
    return filas


RECLAMOS = [
    ("Graciela: «la laptop nueva no entra al Wi-Fi»", "EAP-TLS: certificate expired (el certificado de la laptop venció ayer)"),
    ("un técnico: «la VPN me rechaza el código»", "TOTP: el código no corresponde a esta hora; reloj del teléfono con 4 minutos de atraso"),
    ("una empleada: «me dice usuario o contraseña incorrectos»", "PAP contra el directorio: bind rechazado (la clave cambió el viernes)"),
    ("un invitado: «anoche no me dejó entrar»", "Access-Reject: el grupo invitados solo entra de 7:00 a 20:00"),
    ("el piso 3: «nadie puede conectarse»", "SW-SEDE-3: sin respuesta de aaa-1 ni aaa-2 tras 3 intentos (servidor inalcanzable)"),
]
REGLAS = [("certificado", ("certificate", "certificado")), ("reloj", ("reloj", "hora")),
          ("clave", ("contraseña", "clave", "bind")), ("política", ("solo entra", "no tiene acceso", "grupo")),
          ("red", ("sin respuesta", "inalcanzable", "timeout"))]


def diagnosticar(linea: str) -> str:
    texto = linea.lower()
    for causa, palabras in REGLAS:
        if any(p in texto for p in palabras):
            return causa
    return "sin clasificar"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dia", default="2026-11-30", help="el día simulado (un lunes)")
    ap.add_argument("--semilla", type=int, default=16)
    args = ap.parse_args(argv)
    dia = datetime.fromisoformat(args.dia)
    n = generar(dia, args.semilla, SALIDA)

    titulo(f"Tablero del {dia:%d/%m/%Y}: {n} autenticaciones en la sede, la VPN y las consolas ({SALIDA})")
    filas = tablero(SALIDA)
    base = statistics.median(f["rechazo"] for f in filas)
    print(f"{'franja':<6} {'pedidos':>7}  {'':<30} {'rechazo':>7} {'p95 ms':>7}  motivo principal")
    alarma = None
    for f in filas:
        barra = "#" * round(f["pedidos"] / 40)
        marca = ""
        # Con pocos pedidos (de noche) un solo rechazo dispara el porcentaje: se exigen al menos 20.
        if f["pedidos"] >= 20 and (f["rechazo"] > max(3 * base, 0.08) or f["p95"] > 1000):
            marca = "  <-- anomalía"
            alarma = alarma or f
        print(f"{f['inicio']:%H:%M}  {f['pedidos']:>7}  {barra:<30} {f['rechazo']:>6.1%} {f['p95']:>7.0f}  {f['motivo']}{marca}")
    print(f"\nRechazo normal del día (mediana): {base:.1%}.")
    if alarma:
        lentos = alarma["servidores"].most_common(1)
        motivo = alarma["motivo"] if alarma["motivo"] != "-" else "ninguno todavía: solo latencia"
        print(f"La primera anomalía está en la franja de las {alarma['inicio']:%H:%M}: rechazo {alarma['rechazo']:.1%}, p95 "
              f"{alarma['p95']:.0f} ms, rechazos por «{motivo}»; los pedidos lentos son de "
              f"{lentos[0][0] if lentos else '?'}. Causa probable: el directorio detrás de ese servidor.")

    titulo("Cinco reclamos de «no me deja entrar»")
    for quien, registro in RECLAMOS:
        print(f"{quien}\n   registro: {registro}\n   causa: {diagnosticar(registro).upper()}")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    main()
