"""El transporte de RADIUS: UDP, sin conexión, con reintentos (capítulo 03).

UDP no garantiza la entrega: quien pregunta espera un rato y, si no llega nada,
REPITE exactamente los mismos bytes (mismo identificador y mismo autenticador),
para que el servidor reconozca la retransmisión y no decida dos veces.

Tres cuidados para que todo corra igual en Windows, macOS y Linux:
- Los sockets se ligan a 127.0.0.1: todo el laboratorio vive en tu computadora.
- En Windows se apaga SIO_UDP_CONNRESET: si no, un «puerto inalcanzable» (ICMP)
  deja al servidor UDP sordo para siempre.
- Los servidores corren en el bucle «selector» de asyncio (el Proactor de Windows
  tiene problemas con UDP). `correr()` y `EnHilo` lo hacen solos.
"""
from __future__ import annotations

import asyncio
import socket
import threading
import time

LOCAL = "127.0.0.1"

def consola_utf8() -> None:
    """Que la pantalla acepte tildes, flechas y «comillas» en cualquier sistema.

    En Windows, con la salida redirigida a un archivo o a otro programa, Python usa
    cp1252 y un carácter como «→» rompe el print (y un servidor deja de responder).
    """
    import sys
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass



class SinRespuesta(Exception):
    """Se agotaron los intentos y nadie contestó (o contestó con otra firma)."""


def sin_reset_udp(s: socket.socket) -> socket.socket:
    """Windows: que un ICMP «puerto inalcanzable» no rompa el socket. En Linux y macOS no existe."""
    if hasattr(socket, "SIO_UDP_CONNRESET"):
        s.ioctl(socket.SIO_UDP_CONNRESET, False)
    return s


def socket_udp(puerto: int = 0, host: str = LOCAL) -> socket.socket:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind((host, puerto))
    return sin_reset_udp(s)


def separar(destino: str, puerto_defecto: int) -> tuple[str, int]:
    """'127.0.0.1:1812' -> ('127.0.0.1', 1812); '1812' -> ('127.0.0.1', 1812)."""
    destino = str(destino)
    if ":" in destino:
        host, puerto = destino.rsplit(":", 1)
        return host or LOCAL, int(puerto)
    if destino.isdigit():
        return LOCAL, int(destino)
    return destino, puerto_defecto


def enviar(datos: bytes, host: str, puerto: int, espera: float = 2.0, intentos: int = 3,
           aceptar=None, avisar=None) -> tuple[bytes, float]:
    """Manda un datagrama y espera la respuesta. Devuelve (bytes de la respuesta, milisegundos).

    - Si no llega nada en `espera` segundos, repite los MISMOS bytes, hasta `intentos` veces.
    - `aceptar(respuesta)` decide si una respuesta es la nuestra (por ejemplo, si la firma
      verifica); las que no, se ignoran y se sigue esperando.
    - `avisar(n)` se llama antes de cada retransmisión (para mostrarla en pantalla).
    """
    s = socket_udp()
    try:
        inicio = time.perf_counter()
        for intento in range(1, intentos + 1):
            if intento > 1 and avisar:
                avisar(intento)
            s.sendto(datos, (host, puerto))
            fin = time.monotonic() + espera
            while (falta := fin - time.monotonic()) > 0:
                s.settimeout(falta)
                try:
                    respuesta, _ = s.recvfrom(4096)
                except (socket.timeout, ConnectionResetError):
                    continue
                if len(respuesta) >= 20 and respuesta[1] == datos[1] and (aceptar is None or aceptar(respuesta)):
                    return respuesta, (time.perf_counter() - inicio) * 1000
        raise SinRespuesta(f"{host}:{puerto} no respondió después de {intentos} intentos de {espera:g} s")
    finally:
        s.close()


# ------------------------------------------------------------------ servidores asyncio
class _ProtocoloUDP(asyncio.DatagramProtocol):
    """Por cada datagrama llama a `atender(datos, origen)`, una corrutina que devuelve los
    bytes de la respuesta o None para no responder (lo que no se reconoce se descarta en silencio)."""

    def __init__(self, atender):
        self.atender = atender
        self.transporte = None

    def connection_made(self, transporte):
        self.transporte = transporte

    def datagram_received(self, datos, origen):
        asyncio.ensure_future(self._responder(datos, origen))

    async def _responder(self, datos, origen):
        try:
            respuesta = await self.atender(datos, origen)
        except Exception as e:  # un paquete raro no debe tumbar al servidor
            print(f"  [error] {type(e).__name__}: {e}", flush=True)
            return
        if respuesta and not self.transporte.is_closing():
            self.transporte.sendto(respuesta, origen)

    def error_received(self, exc):
        pass


async def escuchar(atender, puerto: int, host: str = LOCAL):
    """Abre un puerto UDP que responde con `atender`. Devuelve el transporte (para cerrarlo)."""
    bucle = asyncio.get_running_loop()
    transporte, _ = await bucle.create_datagram_endpoint(lambda: _ProtocoloUDP(atender), sock=socket_udp(puerto, host))
    return transporte


async def pedir(datos: bytes, host: str, puerto: int, espera: float = 1.0, intentos: int = 1, aceptar=None) -> bytes:
    """`enviar`, pero sin bloquear el bucle de asyncio (lo usan el proxy y el NAS simulado)."""
    return await asyncio.to_thread(lambda: enviar(datos, host, puerto, espera, intentos, aceptar)[0])


def nuevo_bucle() -> asyncio.AbstractEventLoop:
    """Un bucle selector (en Windows el Proactor deja de leer UDP tras ciertos errores)."""
    return asyncio.SelectorEventLoop()


def correr(corrutina):
    """asyncio.run con el bucle selector, en todos los sistemas."""
    bucle = nuevo_bucle()
    try:
        return bucle.run_until_complete(corrutina)
    except KeyboardInterrupt:
        print("\ndetenido con Ctrl+C")
    finally:
        bucle.close()


class EnHilo:
    """Corre servidores asyncio en un hilo aparte, para pruebas y soluciones en un solo proceso.

        with EnHilo() as h:
            servidor = ServidorRadius(...)
            h.ejecutar(servidor.iniciar(puerto_auth, puerto_acct))
            ... radclient contra 127.0.0.1 ...
    """

    def __init__(self):
        self.bucle = nuevo_bucle()
        self.hilo = threading.Thread(target=self.bucle.run_forever, daemon=True)
        self.transportes = []  # los puertos que se abrieron, para cerrarlos al salir

    def __enter__(self):
        self.hilo.start()
        return self

    def ejecutar(self, corrutina, espera: float = 10):
        """Corre una corrutina en el hilo del servidor y devuelve su resultado.

        Si devuelve transportes (los puertos que abrió un servidor), se cierran al salir.
        """
        resultado = asyncio.run_coroutine_threadsafe(corrutina, self.bucle).result(espera)
        for r in resultado if isinstance(resultado, (list, tuple)) else [resultado]:
            if isinstance(r, asyncio.BaseTransport) or isinstance(r, asyncio.AbstractServer):
                self.transportes.append(r)
        return resultado

    def __exit__(self, *exc):
        async def _cerrar():
            tareas = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
            for t in tareas:
                t.cancel()
            await asyncio.gather(*tareas, return_exceptions=True)
            for tr in self.transportes:
                tr.close()
            await asyncio.sleep(0)
        try:
            asyncio.run_coroutine_threadsafe(_cerrar(), self.bucle).result(5)
        except Exception:
            pass
        self.bucle.call_soon_threadsafe(self.bucle.stop)
        self.hilo.join(5)
        self.bucle.close()


def puerto_libre(tipo=socket.SOCK_DGRAM) -> int:
    """Un puerto libre de 127.0.0.1 (para pruebas que no choquen con un servidor ya abierto)."""
    with socket.socket(socket.AF_INET, tipo) as s:
        s.bind((LOCAL, 0))
        return s.getsockname()[1]
