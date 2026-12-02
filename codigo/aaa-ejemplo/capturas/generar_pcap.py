"""Escribe una captura .pcap con tráfico del laboratorio para abrirla en Wireshark (capítulos 03, 06, 12 y 13).

    python -m capturas.generar_pcap                       # salida/aaa-ejemplo.pcap
    python -m capturas.generar_pcap --salida mi-captura.pcap

No captura la red: arma los paquetes con el código del proyecto (radclient, el servidor
aaa-1, el servidor TACACS+ y el simulador de Gy, todo dentro de este programa) y los
envuelve en Ethernet, IPv4 y UDP o TCP, con los puertos estándar para que Wireshark los
reconozca solo: RADIUS en 1812, 1813 y 3799, TACACS+ en 49 y Diameter en 3868.

En Wireshark: Editar > Preferencias > Protocols > RADIUS > Shared secret = testing123
muestra la contraseña PAP descifrada; TACACS+ > Encryption key = lab-clave-tacacs
desofusca los cuerpos de TACACS+.
"""
from __future__ import annotations

import argparse
import asyncio
import os
import struct
import time
from pathlib import Path

MAC_A, MAC_B = bytes.fromhex("020000000001"), bytes.fromhex("020000000002")


def _suma(datos: bytes) -> int:
    if len(datos) % 2:
        datos += b"\x00"
    s = sum(struct.unpack(f"!{len(datos) // 2}H", datos))
    while s >> 16:
        s = (s & 0xFFFF) + (s >> 16)
    return ~s & 0xFFFF


def _ip(origen: str, destino: str, proto: int, carga: bytes) -> bytes:
    o, d = bytes(int(x) for x in origen.split(".")), bytes(int(x) for x in destino.split("."))
    cab = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(carga), 0, 0x4000, 64, proto, 0, o, d)
    cab = cab[:10] + struct.pack("!H", _suma(cab)) + cab[12:]
    return cab, o, d


class Pcap:
    def __init__(self):
        self.registros: list[bytes] = []
        self.t = time.time()
        self.seq: dict = {}

    def _agregar(self, trama: bytes) -> None:
        self.t += 0.002
        seg, us = int(self.t), int((self.t % 1) * 1_000_000)
        self.registros.append(struct.pack("<IIII", seg, us, len(trama), len(trama)) + trama)

    def udp(self, origen: str, po: int, destino: str, pd: int, datos: bytes) -> None:
        udp = struct.pack("!HHHH", po, pd, 8 + len(datos), 0) + datos  # suma 0: permitida en IPv4
        cab, _, _ = _ip(origen, destino, 17, udp)
        self._agregar(MAC_B + MAC_A + b"\x08\x00" + cab + udp)

    def tcp(self, origen: str, po: int, destino: str, pd: int, datos: bytes) -> None:
        clave = (origen, po, destino, pd)
        seq = self.seq.setdefault(clave, 1000)
        ack = self.seq.get((destino, pd, origen, po), 1000)
        tcp = struct.pack("!HHIIBBHHH", po, pd, seq, ack, 5 << 4, 0x18, 65535, 0, 0) + datos  # PSH+ACK
        cab, o, d = _ip(origen, destino, 6, tcp)
        pseudo = o + d + struct.pack("!BBH", 0, 6, len(tcp))
        tcp = tcp[:16] + struct.pack("!H", _suma(pseudo + tcp)) + tcp[18:]
        self.seq[clave] = seq + len(datos)
        self._agregar(MAC_B + MAC_A + b"\x08\x00" + cab + tcp)

    def guardar(self, ruta: Path) -> None:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        cabecera = struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1)  # 1 = Ethernet
        ruta.write_bytes(cabecera + b"".join(self.registros))


def generar(ruta: Path) -> int:
    from diameter.gy import simular
    from radius import autenticador as A
    from radius import chap
    from radius import radclient as rc
    from radius.paquete import ACCOUNTING_REQUEST, COA_REQUEST, Paquete
    from radius.servidor import ServidorRadius
    from tacacs import protocolo as T
    from tacacs.servidor import ServidorTacacs

    p = Pcap()
    nas, srv = "10.10.60.250", "10.10.40.11"     # radclient y aaa-1 en la red de gestión (ficticias)
    servidor = ServidorRadius(registros=None, silencio=True)
    bucle = asyncio.new_event_loop()
    secreto = b"testing123"

    def ida_vuelta(paq: Paquete, clave=None, puerto=1812):
        datos = A.armar_pedido(paq, secreto, clave=clave) if puerto == 1812 else A.armar_pedido_contable(paq, secreto)
        p.udp(nas, 50123, srv, puerto, datos)
        atender = servidor.atender_auth if puerto == 1812 else servidor.atender_acct
        respuesta = bucle.run_until_complete(atender(datos, ("127.0.0.1", 50123)))
        if respuesta:
            p.udp(srv, puerto, nas, 50123, respuesta)

    # PAP aceptado, PAP rechazado y CHAP
    ida_vuelta(rc.nuevo_access_request("graciela", "radclient", "pruebas", nas), "graciela-lab-2026")
    ida_vuelta(rc.nuevo_access_request("graciela", "radclient", "pruebas", nas), "clave-mala")
    q = rc.nuevo_access_request("graciela", "radclient", "pruebas", nas)
    desafio = os.urandom(16)
    q.agregar("CHAP-Challenge", desafio)
    q.agregar("CHAP-Password", chap.chap_password(7, "graciela-lab-2026", desafio))
    ida_vuelta(q)
    # Contabilidad: Start y Stop
    for tipo, extra in (("Start", []), ("Stop", [("Acct-Session-Time", 600), ("Acct-Input-Octets", 4_200_000),
                                                ("Acct-Output-Octets", 98_000_000), ("Acct-Terminate-Cause", "User-Request")])):
        a = Paquete(ACCOUNTING_REQUEST, os.urandom(1)[0])
        for n, v in [("Acct-Status-Type", tipo), ("User-Name", "graciela"), ("NAS-Identifier", "radclient"),
                     ("Acct-Session-Id", "PCAP-000001")] + extra:
            a.agregar(n, v)
        ida_vuelta(a, puerto=1813)
    # CoA hacia el equipo (sin equipo que responda: solo el pedido)
    c = Paquete(COA_REQUEST, 99)
    for n, v in [("Acct-Session-Id", "PCAP-000001"), ("Tunnel-Type", "VLAN"), ("Tunnel-Medium-Type", "IEEE-802"),
                 ("Tunnel-Private-Group-Id", "999")]:
        c.agregar(n, v)
    p.udp(srv, 50200, nas, 3799, A.armar_pedido_contable(c, secreto, con_ma=True))
    bucle.close()

    # TACACS+: login y dos comandos (uno negado)
    tac = ServidorTacacs(registros=None, silencio=True)
    equipo, tacacs_ip = "10.10.1.21", "10.10.40.21"  # AGR-NORTE-1 y tacacs-1 (ficticias)
    for tipo, cuerpo in ((T.AUTHEN, T.authen_start("rodrigo", "rodrigo-lab-2026", "AGR-NORTE-1/vty0", "10.10.40.15")),
                         (T.AUTHOR, T.author_request("rodrigo", "AGR-NORTE-1/vty0", "10.10.40.15", T.args_de_comando("show ip route"))),
                         (T.AUTHOR, T.author_request("rodrigo", "AGR-NORTE-1/vty0", "10.10.40.15", T.args_de_comando("reload")))):
        m = T.Mensaje(tipo, 1, struct.unpack("!I", os.urandom(4))[0], cuerpo, T.VERSION_1 if tipo == T.AUTHEN else T.VERSION)
        datos = m.a_bytes(tac.politica.clave)
        p.tcp(equipo, 40001, tacacs_ip, 49, datos)
        p.tcp(tacacs_ip, 49, equipo, 40001, tac.responder(datos[:12], datos[12:]))

    # Diameter Gy
    for m in simular(saldo_mb=30, cuota_mb=10, consumo_mb=5, mostrar=None).mensajes:
        if m.pedido:
            p.tcp("192.0.2.10", 3868, "10.10.20.60", 3868, m.a_bytes())
        else:
            p.tcp("10.10.20.60", 3868, "192.0.2.10", 3868, m.a_bytes())
    p.guardar(ruta)
    return len(p.registros)


def principal(argv=None):
    ap = argparse.ArgumentParser(description="Genera una captura .pcap con RADIUS, TACACS+ y Diameter del laboratorio.")
    ap.add_argument("--salida", default="salida/aaa-ejemplo.pcap")
    args = ap.parse_args(argv)
    n = generar(Path(args.salida))
    print(f"{n} paquetes en {args.salida}. Ábrela en Wireshark (filtro: radius || tacplus || diameter).")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    principal()
