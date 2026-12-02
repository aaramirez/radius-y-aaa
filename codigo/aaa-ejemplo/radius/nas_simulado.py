"""Un equipo de red simulado (punto de acceso, switch o concentrador VPN) para los capítulos 06 y 10.

Hace lo que hace un NAS de verdad con RADIUS:
- autentica a cada usuario (Access-Request) y lo pone en la VLAN que diga la respuesta;
- manda la contabilidad: Start al conectar, Interim-Update cada tanto, Stop al desconectar;
- escucha en el puerto 3799 los CoA-Request y Disconnect-Request del servidor (RFC 5176)
  y responde ACK o NAK con Error-Cause;
- si se «reinicia», pierde sus sesiones sin mandar Stop y avisa con Accounting-On.

    python -m radius.nas_simulado --nas AP-SEDE-07 --ssid FibraEjemplo-Sede --usuario mariela:mariela-lab-2026
    python -m radius.nas_simulado --nas SW-SEDE-3 --usuario rodrigo:rodrigo-lab-2026 --interim 5 --duracion 60
    python -m radius.nas_simulado --nas AP-SEDE-07 --usuario mariela:mariela-lab-2026 --reiniciar-a 20

El secreto es el del cliente `--nas` en radius/datos/sede.toml (y es el mismo para el CoA).
"""
from __future__ import annotations

import argparse
import asyncio
import itertools
import random
import threading
import time

from . import autenticador as A
from . import radclient
from .paquete import (ACCESS_ACCEPT, COA_ACK, COA_NAK, COA_REQUEST, DISCONNECT_ACK, DISCONNECT_NAK,
                      DISCONNECT_REQUEST, Paquete, PaqueteInvalido)
from .red import EnHilo, LOCAL, escuchar, separar
from .sede import SEDE

PREFIJOS = {"AP-SEDE-07": "AP7", "SW-SEDE-1": "SW1", "SW-SEDE-3": "SW3", "VPN-1": "VPN1", "VPN-2": "VPN2",
            "AP-PLAZA-1": "PLZ1", "RT-LAB-1": "RT1"}
VLAN_CONOCIDAS = {110, 120, 130, 140, 150, 900, 999}  # las VLAN que existen en este equipo
ATRIBUTOS_COA = {"Acct-Session-Id", "User-Name", "Calling-Station-Id", "NAS-Identifier", "NAS-IP-Address",
                 "Tunnel-Type", "Tunnel-Medium-Type", "Tunnel-Private-Group-Id", "Filter-Id", "Session-Timeout",
                 "Message-Authenticator", "Event-Timestamp", "Reply-Message"}


class NasSimulado:
    def __init__(self, nombre: str = "AP-SEDE-07", servidor: str = "127.0.0.1:1812", servidor_acct: str = "127.0.0.1:1813",
                 puerto_coa: int = 3799, ruta_sede=SEDE, silencio: bool = False):
        self.nombre = nombre
        self.servidor = separar(servidor, 1812)
        self.servidor_acct = separar(servidor_acct, 1813)
        self.puerto_coa = puerto_coa
        self.ruta_sede = ruta_sede
        self.secreto, self.tipo, self.ip = radclient.datos_del_nas(nombre, ruta_sede)
        self.silencio = silencio
        self.sesiones: dict[str, dict] = {}
        self.cerrojo = threading.Lock()
        self._numero = itertools.count(1)
        self.eventos: list[str] = []  # lo que pasó, para las soluciones y las pruebas

    def decir(self, texto: str) -> None:
        self.eventos.append(texto)
        if not self.silencio:
            print(f"[{time.strftime('%H:%M:%S')}] {self.nombre}: {texto}", flush=True)

    # ------------------------------------------------------------ usuarios
    def conectar(self, usuario: str, clave: str, mac: str | None = None, ssid: str | None = None,
                 metodo: str = "pap", perfil: str | None = None) -> str | None:
        """Autentica y, si lo aceptan, abre la sesión y manda el Start. Devuelve el Acct-Session-Id."""
        mac = mac or "02-00-00-%02X-%02X-%02X" % tuple(random.randrange(256) for _ in range(3))
        extra = [("W-Perfil-Equipo", perfil)] if perfil else []
        r, ms = radclient.autenticar(usuario, clave, metodo, self.nombre, *self.servidor, secreto=self.secreto,
                                     ssid=ssid, mac=mac, extra=extra, ruta_sede=self.ruta_sede)
        if r.codigo != ACCESS_ACCEPT:
            self.decir(f"«{usuario}» rechazado: {r.obtener('Reply-Message', r.nombre_codigo)}")
            return None
        sid = f"{PREFIJOS.get(self.nombre, self.nombre.upper())}-{next(self._numero):06d}"
        vlan = r.obtener("Tunnel-Private-Group-Id")
        with self.cerrojo:
            self.sesiones[sid] = {"usuario": usuario, "mac": mac, "vlan": vlan, "filtro": r.obtener("Filter-Id"),
                                  "clase": r.obtener("Class"), "inicio": time.time(), "entrada": 0, "salida": 0}
        self.decir(f"«{usuario}» aceptado en {ms:.0f} ms: VLAN {vlan}, filtro {r.obtener('Filter-Id')}, sesión {sid}")
        self._acct("start", sid)
        return sid

    def trafico(self, sid: str, entrada: int, salida: int) -> None:
        """entrada = bytes que el equipo recibió DEL usuario; salida = bytes que le envió (RFC 2866)."""
        with self.cerrojo:
            if sid in self.sesiones:
                self.sesiones[sid]["entrada"] += entrada
                self.sesiones[sid]["salida"] += salida

    def interim(self, sid: str) -> None:
        self._acct("interim", sid)

    def desconectar(self, sid: str, causa: str = "User-Request") -> None:
        self._acct("stop", sid, causa)
        with self.cerrojo:
            self.sesiones.pop(sid, None)

    def reiniciar(self) -> list[str]:
        """Un corte de luz: las sesiones se pierden SIN Stop; al volver, Accounting-On."""
        with self.cerrojo:
            perdidas = list(self.sesiones)
            self.sesiones.clear()
        self.decir(f"se reinicia: pierde {len(perdidas)} sesiones sin mandar Stop")
        radclient.contabilidad("on", nas=self.nombre, host=self.servidor_acct[0], puerto=self.servidor_acct[1],
                               secreto=self.secreto, ruta_sede=self.ruta_sede)
        self.decir("volvió: manda Accounting-On («olvida todo lo que tenías mío»)")
        return perdidas

    def _acct(self, tipo: str, sid: str, causa: str | None = None) -> None:
        with self.cerrojo:
            s = dict(self.sesiones.get(sid, {}))
        if not s:
            return
        radclient.contabilidad(tipo, s["usuario"], sid, self.nombre, *self.servidor_acct, secreto=self.secreto,
                               segundos=int(time.time() - s["inicio"]), entrada=s["entrada"], salida=s["salida"],
                               causa=causa, clase=s.get("clase"), ruta_sede=self.ruta_sede)

    # ------------------------------------------------------------ CoA y Disconnect (3799)
    async def atender_coa(self, datos: bytes, origen) -> bytes | None:
        try:
            p = Paquete.de_bytes(datos)
        except PaqueteInvalido:
            return None
        if p.codigo not in (COA_REQUEST, DISCONNECT_REQUEST):
            return None
        if not A.verificar_pedido_contable(datos, self.secreto):
            self.decir(f"{p.nombre_codigo} con firma inválida desde {origen[0]}: lo descarto")
            return None
        disconnect = p.codigo == DISCONNECT_REQUEST
        ack, nak = (DISCONNECT_ACK, DISCONNECT_NAK) if disconnect else (COA_ACK, COA_NAK)
        sid = p.obtener("Acct-Session-Id")
        error = None
        with self.cerrojo:
            sesion = self.sesiones.get(sid)
        desconocidos = [p.dic.nombre(k) for k, _ in p.atributos if p.dic.nombre(k) not in ATRIBUTOS_COA]
        if sesion is None:
            error = "Session-Context-Not-Found"
        elif desconocidos:
            error = "Unsupported-Attribute"
        elif not disconnect and p.tiene("Tunnel-Private-Group-Id") and \
                int(p.obtener("Tunnel-Private-Group-Id") or 0) not in VLAN_CONOCIDAS:
            error = "Invalid-Attribute-Value"
        if error:
            r = Paquete(nak, p.identificador)
            r.agregar("Error-Cause", error)
            self.decir(f"{p.nombre_codigo} para {sid}: NAK ({error}" + (f": {', '.join(desconocidos)}" if desconocidos else "") + ")")
            return A.armar_respuesta(r, p.autenticador, self.secreto, con_ma=p.tiene("Message-Authenticator"))
        if disconnect:
            self.decir(f"Disconnect-Request: cierro la sesión {sid} de «{sesion['usuario']}» (el usuario pierde la conexión)")
            asyncio.get_running_loop().run_in_executor(None, self.desconectar, sid, "Admin-Reset")
        else:
            cambios = []
            with self.cerrojo:
                if p.tiene("Tunnel-Private-Group-Id"):
                    sesion["vlan"] = p.obtener("Tunnel-Private-Group-Id")
                    cambios.append(f"VLAN {sesion['vlan']}")
                if p.tiene("Filter-Id"):
                    sesion["filtro"] = p.obtener("Filter-Id")
                    cambios.append(f"filtro {sesion['filtro']}")
            self.decir(f"CoA-Request: la sesión {sid} de «{sesion['usuario']}» sigue abierta con "
                       f"{', '.join(cambios) or 'los mismos datos'} (el usuario no se desconecta)")
        r = Paquete(ack, p.identificador)
        return A.armar_respuesta(r, p.autenticador, self.secreto, con_ma=p.tiene("Message-Authenticator"))

    async def iniciar(self, host: str = LOCAL):
        transporte = await escuchar(self.atender_coa, self.puerto_coa, host)
        self.decir(f"escucha CoA y Disconnect en {host}:{self.puerto_coa}")
        return transporte

    def tabla(self) -> str:
        with self.cerrojo:
            filas = [f"  {sid}  {s['usuario']:<20} VLAN {s['vlan']:<5} filtro {s['filtro']}" for sid, s in self.sesiones.items()]
        return "\n".join(filas) or "  (sin sesiones)"


def principal(argv=None):
    ap = argparse.ArgumentParser(description="Equipo de red simulado: autentica, cuenta y obedece CoA.")
    ap.add_argument("--nas", default="AP-SEDE-07", help="qué equipo es (un cliente de sede.toml)")
    ap.add_argument("--usuario", action="append", default=[], metavar="USUARIO:CLAVE", help="usuario a conectar (repetible)")
    ap.add_argument("--ssid", default="FibraEjemplo-Sede")
    ap.add_argument("--mac", help="MAC del primer usuario (para MAB o para falsificarla)")
    ap.add_argument("--perfil", help="lo que el switch «vio» del equipo, p. ej. impresora o laptop-windows")
    ap.add_argument("--servidor", default="127.0.0.1:1812")
    ap.add_argument("--servidor-acct", default="127.0.0.1:1813")
    ap.add_argument("--puerto-coa", type=int, default=3799)
    ap.add_argument("--interim", type=float, default=10, help="segundos entre Interim-Update")
    ap.add_argument("--duracion", type=float, default=120, help="segundos que dura la simulación")
    ap.add_argument("--reiniciar-a", type=float, help="a los N segundos el equipo se reinicia (sesiones huérfanas)")
    args = ap.parse_args(argv)
    nas = NasSimulado(args.nas, args.servidor, args.servidor_acct, args.puerto_coa)
    with EnHilo() as h:
        h.ejecutar(nas.iniciar())
        for i, par in enumerate(args.usuario):
            usuario, clave = par.split(":", 1)
            nas.conectar(usuario, clave, mac=args.mac if i == 0 else None, ssid=args.ssid, perfil=args.perfil)
        print("Sesiones:\n" + nas.tabla(), flush=True)
        inicio = ultimo = time.time()
        try:
            while time.time() - inicio < args.duracion:
                time.sleep(0.5)
                for sid in list(nas.sesiones):
                    # entrada = lo que sube el usuario (poco); salida = lo que baja (mucho), como en RFC 2866
                    nas.trafico(sid, random.randint(20_000, 400_000), random.randint(200_000, 3_000_000))
                if args.reiniciar_a and time.time() - inicio >= args.reiniciar_a:
                    nas.reiniciar()
                    break
                if time.time() - ultimo >= args.interim:
                    ultimo = time.time()
                    for sid in list(nas.sesiones):
                        nas.interim(sid)
                    print("Sesiones:\n" + nas.tabla(), flush=True)
            else:
                for sid in list(nas.sesiones):
                    nas.desconectar(sid)
        except KeyboardInterrupt:
            print("\ndetenido con Ctrl+C (sin mandar Stop: quedan sesiones huérfanas en el servidor)")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    principal()
