"""Simulador del cobro en línea por Gy (RFC 4006), para leer los mensajes (capítulo 13).

Fibra Ejemplo vende telefonía móvil como operador virtual: la red de radio y el núcleo
(el PGW, que hace de PCEF) son del operador anfitrión; el saldo y el OCS son de Fibra Ejemplo.
Una línea prepago abre una sesión de datos y el PGW le pide cuota al OCS por Gy:

    CER/CEA      los dos pares se presentan (una vez por conexión)
    CCR-Initial  «abre la sesión; ¿cuánto le doy?»              CCA: Granted-Service-Unit (la cuota)
    CCR-Update   «gastó esto (Used-Service-Unit); ¿le doy más?»  CCA: otra cuota... o la última,
                 con Final-Unit-Indication, cuando el saldo no alcanza para una entera
    CCR-Update   tras la última cuota: Result-Code 4012 (DIAMETER_CREDIT_LIMIT_REACHED)
    CCR-Termination  fin de la sesión y lo último que se usó
    DWR/DWA      «¿sigues ahí?», cada tanto, aunque no haya cobro

    python -m diameter.gy
    python -m diameter.gy --saldo-mb 25 --cuota-mb 10 --consumo-mb 3 --accion redirect
    python -m diameter.gy --hex

Todo pasa dentro de este programa (sin red): es para leer, no un OCS de verdad.
Nombres: pgw-1.red-anfitriona.example (ficticio) y ocs-1.fibraejemplo.example. La IMSI usa la
red de pruebas 001-01, reservada para laboratorios.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field

from radius.paquete import volcado

from . import mensajes as D

MB = 1_000_000
PGW, REINO_PGW = "pgw-1.red-anfitriona.example", "red-anfitriona.example"
OCS, REINO_OCS = "ocs-1.fibraejemplo.example", "fibraejemplo.example"
IMSI, MSISDN = "001010000000148", "15550100148"


@dataclass
class Resultado:
    mensajes: list[D.Mensaje] = field(default_factory=list)
    usado: int = 0
    saldo_final: int = 0
    final_unit_en: int | None = None       # número de CCR en que llegó la Final-Unit-Indication
    limite_alcanzado: bool = False          # llegó el 4012
    accion: str = ""


class Ocs:
    """El OCS de Fibra Ejemplo: guarda el saldo y reparte cuotas."""

    def __init__(self, saldo: int, cuota: int):
        self.saldo = saldo
        self.cuota = cuota
        self.reservado = 0

    def atender(self, ccr: D.Mensaje, accion: str) -> D.Mensaje:
        tipo = ccr.obtener("CC-Request-Type")
        mscc = ccr.obtener("Multiple-Services-Credit-Control", [])
        usado = next((dict(v)["CC-Total-Octets"] for n, v in mscc if n == "Used-Service-Unit"), 0)
        self.saldo -= usado          # se cobra lo usado...
        self.reservado = 0           # ...y se libera la reserva anterior
        base = [("Session-Id", ccr.obtener("Session-Id")), ("Origin-Host", OCS), ("Origin-Realm", REINO_OCS),
                ("Auth-Application-Id", D.APP_CREDIT_CONTROL), ("CC-Request-Type", tipo),
                ("CC-Request-Number", ccr.obtener("CC-Request-Number"))]
        if tipo == 3:  # TERMINATION
            return D.Mensaje(D.CC, False, D.APP_CREDIT_CONTROL, ccr.hop, ccr.e2e, [("Result-Code", 2001)] + base)
        if self.saldo <= 0:
            return D.Mensaje(D.CC, False, D.APP_CREDIT_CONTROL, ccr.hop, ccr.e2e, [("Result-Code", 4012)] + base)
        concedido = min(self.cuota, self.saldo)
        self.reservado = concedido
        grupo = [("Granted-Service-Unit", [("CC-Total-Octets", concedido)]), ("Rating-Group", 10),
                 ("Validity-Time", 3600), ("Result-Code", 2001)]
        if concedido >= self.saldo:  # no alcanza para otra cuota entera: es la última
            grupo.append(("Final-Unit-Indication", [("Final-Unit-Action", 0 if accion == "terminate" else 1)]))
        return D.Mensaje(D.CC, False, D.APP_CREDIT_CONTROL, ccr.hop, ccr.e2e,
                         [("Result-Code", 2001)] + base + [("Multiple-Services-Credit-Control", grupo)])


def simular(saldo_mb: float = 50, cuota_mb: float = 10, consumo_mb: float = 4, accion: str = "terminate",
            hex_: bool = False, mostrar=print) -> Resultado:
    r = Resultado(accion=accion)
    ocs = Ocs(int(saldo_mb * MB), int(cuota_mb * MB))
    hop = [0x1A2B0000]

    def enviar(m: D.Mensaje, flecha: str) -> D.Mensaje:
        r.mensajes.append(m)
        datos = m.a_bytes()
        copia = D.Mensaje.de_bytes(datos)  # lo que lee el otro lado sale de los bytes
        if mostrar:
            mostrar(f"\n{flecha}  " + copia.describir())
            if hex_:
                mostrar(volcado(datos))
        return copia

    def nuevo_hop() -> int:
        hop[0] += 1
        return hop[0]

    def ccr(tipo: int, numero: int, usado: int | None, pedir: bool) -> D.Mensaje:
        grupo = []
        if pedir:
            grupo.append(("Requested-Service-Unit", []))
        if usado is not None:
            grupo.append(("Used-Service-Unit", [("CC-Total-Octets", usado)]))
        grupo.append(("Rating-Group", 10))
        h = nuevo_hop()
        return D.Mensaje(D.CC, True, D.APP_CREDIT_CONTROL, h, h, [
            ("Session-Id", f"{PGW};1733;0001"), ("Origin-Host", PGW), ("Origin-Realm", REINO_PGW),
            ("Destination-Realm", REINO_OCS), ("Auth-Application-Id", D.APP_CREDIT_CONTROL),
            ("Service-Context-Id", "32251@3gpp.org"), ("CC-Request-Type", tipo), ("CC-Request-Number", numero),
            ("Subscription-Id", [("Subscription-Id-Type", 1), ("Subscription-Id-Data", IMSI)]),
            ("Subscription-Id", [("Subscription-Id-Type", 0), ("Subscription-Id-Data", MSISDN)]),
            ("Multiple-Services-Credit-Control", grupo)])

    if mostrar:
        mostrar(f"Saldo de la línea {MSISDN}: {saldo_mb:g} MB · cuota por pedido: {cuota_mb:g} MB · "
                f"consumo: {consumo_mb:g} MB por paso · al acabarse: {accion}")
    h = nuevo_hop()
    enviar(D.Mensaje(D.CE, True, 0, h, h, [("Origin-Host", PGW), ("Origin-Realm", REINO_PGW), ("Host-IP-Address", "192.0.2.10"),
                                           ("Vendor-Id", 0), ("Product-Name", "PGW simulado"),
                                           ("Auth-Application-Id", D.APP_CREDIT_CONTROL)]), "PGW -> OCS")
    enviar(D.Mensaje(D.CE, False, 0, h, h, [("Result-Code", 2001), ("Origin-Host", OCS), ("Origin-Realm", REINO_OCS),
                                            ("Host-IP-Address", "10.10.20.60"), ("Vendor-Id", 0),
                                            ("Product-Name", "OCS de Fibra Ejemplo (simulado)"),
                                            ("Auth-Application-Id", D.APP_CREDIT_CONTROL)]), "OCS -> PGW")
    numero = 0
    cca = enviar(ocs.atender(enviar(ccr(1, numero, None, True), "PGW -> OCS"), accion), "OCS -> PGW")
    pasos = 0
    while True:
        mscc = cca.obtener("Multiple-Services-Credit-Control")
        if cca.obtener("Result-Code") == 4012 or not mscc:
            r.limite_alcanzado = True
            if mostrar:
                mostrar("\n*** El OCS ya no da unidades (4012). "
                        + ("El PGW corta los datos y cierra la sesión."
                           if accion == "terminate" else
                           "El PGW redirige la navegación al portal de recarga: el PCRF cambia la regla por Gx "
                           "(política «sin-saldo»).") + " ***")
            break
        g = dict(mscc)
        concedido = dict(g["Granted-Service-Unit"])["CC-Total-Octets"]
        final = "Final-Unit-Indication" in g
        if final and r.final_unit_en is None:
            r.final_unit_en = numero
        usado = 0
        while usado < concedido:  # se navega hasta gastar la cuota
            usado = min(concedido, usado + int(consumo_mb * MB))
            pasos += 1
            if pasos == 3:
                h = nuevo_hop()
                enviar(D.Mensaje(D.DW, True, 0, h, h, [("Origin-Host", PGW), ("Origin-Realm", REINO_PGW)]), "PGW -> OCS")
                enviar(D.Mensaje(D.DW, False, 0, h, h, [("Result-Code", 2001), ("Origin-Host", OCS),
                                                        ("Origin-Realm", REINO_OCS)]), "OCS -> PGW")
        r.usado += usado
        numero += 1
        if mostrar:
            mostrar(f"\n   ... la línea navega {usado / MB:g} MB (cuota agotada) ...")
        cca = enviar(ocs.atender(enviar(ccr(2, numero, usado, True), "PGW -> OCS"), accion), "OCS -> PGW")
    numero += 1
    enviar(ocs.atender(enviar(ccr(3, numero, 0, False), "PGW -> OCS"), accion), "OCS -> PGW")
    r.saldo_final = ocs.saldo
    return r


def principal(argv=None):
    ap = argparse.ArgumentParser(description="Simulador de cobro en línea por Gy (Diameter Credit-Control).")
    ap.add_argument("--saldo-mb", type=float, default=50)
    ap.add_argument("--cuota-mb", type=float, default=10, help="lo que concede el OCS en cada pedido")
    ap.add_argument("--consumo-mb", type=float, default=4, help="cuánto navega la línea en cada paso")
    ap.add_argument("--accion", choices=["terminate", "redirect"], default="terminate",
                    help="qué hacer al acabarse el saldo (Final-Unit-Action)")
    ap.add_argument("--hex", action="store_true", help="mostrar los bytes de cada mensaje")
    args = ap.parse_args(argv)
    r = simular(args.saldo_mb, args.cuota_mb, args.consumo_mb, args.accion, args.hex)
    ccr = sum(1 for m in r.mensajes if m.comando == D.CC and m.pedido)
    print(f"\nResumen: {len(r.mensajes)} mensajes ({ccr} CCR), {r.usado / MB:g} MB usados, saldo final "
          f"{r.saldo_final / MB:g} MB, Final-Unit-Indication en el CCR número {r.final_unit_en}.")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    principal()
