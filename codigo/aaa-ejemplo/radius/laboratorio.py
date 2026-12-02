"""Un laboratorio en un solo proceso: servidores, proxies y equipos en puertos libres.

Lo usan las soluciones de cada capítulo (capNN/solucion.py) y las pruebas, para no tener
que abrir varias terminales:

    with Laboratorio() as lab:
        aaa1, puerto, puerto_acct = lab.servidor()
        r, ms = radclient.autenticar("graciela", "graciela-lab-2026", puerto=puerto)
"""
from __future__ import annotations

import socket
from pathlib import Path

from .nas_simulado import NasSimulado
from .proxy import Proxy
from .red import EnHilo, puerto_libre
from .sede import Sede
from .servidor import ServidorRadius


class Laboratorio(EnHilo):
    def servidor(self, sede: Sede | str | None = None, contabilidad: bool = True, **opciones):
        """Un servidor RADIUS. Devuelve (servidor, puerto de autenticación, puerto de contabilidad)."""
        if isinstance(sede, (str, Path)):
            sede = Sede(sede)
        opciones.setdefault("registros", None)
        s = ServidorRadius(sede, **opciones)
        pa, pc = puerto_libre(), (puerto_libre() if contabilidad else None)
        s.transportes = self.ejecutar(s.iniciar(pa, pc))
        return s, pa, pc

    def apagar(self, servidor) -> None:
        """Cierra los puertos de un servidor (como si se cayera)."""
        for t in getattr(servidor, "transportes", []):
            self.bucle.call_soon_threadsafe(t.close)

    def proxy(self, ruta=None, puertos: dict[str, int] | None = None, **opciones):
        """Un proxy. `puertos` cambia el puerto de cada destino por nombre. Devuelve (proxy, puerto)."""
        p = Proxy(ruta, **opciones) if ruta else Proxy(**opciones)
        for grupo in p.realms.values():
            for d in grupo:
                if puertos and d.nombre in puertos:
                    d.puerto = puertos[d.nombre]
        puerto = puerto_libre()
        self.ejecutar(p.iniciar(puerto))
        return p, puerto

    def nas(self, nombre: str, puerto_auth: int, puerto_acct: int, **opciones) -> NasSimulado:
        n = NasSimulado(nombre, f"127.0.0.1:{puerto_auth}", f"127.0.0.1:{puerto_acct}", puerto_libre(), **opciones)
        self.ejecutar(n.iniciar())
        return n

    def tacacs(self, **opciones):
        from tacacs.servidor import ServidorTacacs
        opciones.setdefault("registros", None)
        t = ServidorTacacs(**opciones)
        puerto = puerto_libre(socket.SOCK_STREAM)
        self.ejecutar(t.iniciar(puerto))
        return t, puerto


def titulo(texto: str) -> None:
    """Un encabezado para la salida de las soluciones."""
    print(f"\n{'=' * 78}\n{texto}\n{'=' * 78}")
