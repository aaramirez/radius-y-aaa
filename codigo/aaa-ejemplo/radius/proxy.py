"""Un proxy RADIUS por realm, con Status-Server (capítulo 07; federaciones en el 11).

Como el correo: lo que va después de la arroba dice a qué oficina se reenvía la carta.

    python -m radius.proxy                          # escucha en 1912 y usa radius/datos/realms.toml
    python -m radius.proxy --sin-status-server      # para comparar cuántos pedidos se pierden

Lo que hace con cada Access-Request:
1. reconoce al cliente y verifica su firma (con el secreto de ESE cliente);
2. separa el realm de User-Name y busca su grupo de servidores en la tabla;
3. elige el primer servidor vivo; arma un pedido NUEVO (otro identificador, otro
   autenticador), vuelve a ocultar User-Password con el secreto del servidor y agrega
   su propio Proxy-State (RFC 2865: el servidor lo devuelve tal cual);
4. con la respuesta: verifica la firma del servidor, quita su Proxy-State y la vuelve
   a firmar para el cliente con el identificador y el autenticador originales.

Servidores caídos:
- con Status-Server (RFC 5997) el proxy pregunta «¿estás vivo?» cada pocos segundos y
  deja de usar al que no contesta ANTES de mandarle pedidos de verdad;
- sin Status-Server solo se entera cuando un pedido real se pierde, y lo vuelve a probar
  a ciegas al rato (perdiendo otro si sigue caído).
"""
from __future__ import annotations

import argparse
import asyncio
import os
import time
import tomllib
from dataclasses import dataclass
from pathlib import Path

from . import autenticador as A
from .paquete import ACCESS_REJECT, ACCESS_REQUEST, ACCESS_ACCEPT, STATUS_SERVER, Paquete, PaqueteInvalido
from .red import LOCAL, SinRespuesta, correr, escuchar, pedir, separar

REALMS = Path(__file__).resolve().parent / "datos" / "realms.toml"


@dataclass
class Destino:
    nombre: str
    host: str
    puerto: int
    secreto: bytes
    vivo: bool = True
    fallos: int = 0
    muerto_desde: float = 0.0


class Proxy:
    def __init__(self, ruta: str | Path = REALMS, status_server: bool = True, intervalo: float = 2.0,
                 espera: float = 1.0, fallos_para_muerto: int = 2, revivir: float = 10.0, nombre: str | None = None,
                 silencio: bool = False, operador: str | None = None):
        datos = tomllib.loads(Path(ruta).read_text(encoding="utf-8"))
        self.nombre = nombre or datos.get("proxy", {}).get("nombre", "proxy")
        self.clientes = {n: (c.get("tipo", ""), c["secreto"].encode()) for n, c in datos.get("clientes", {}).items()}
        self.realms: dict[str, list[Destino]] = {}
        for realm, cfg in datos.get("realms", {}).items():
            if "igual_que" in cfg:
                continue
            self.realms[realm.lower() if realm not in ("LOCAL", "DEFAULT") else realm] = [
                Destino(s["nombre"], *separar(s["direccion"], 1812), s["secreto"].encode()) for s in cfg["servidores"]]
        for realm, cfg in datos.get("realms", {}).items():
            if "igual_que" in cfg:
                self.realms[realm] = self.realms[cfg["igual_que"]]
        self.status_server = status_server
        self.intervalo = intervalo
        self.espera = espera
        self.fallos_para_muerto = fallos_para_muerto
        self.revivir = revivir
        self.silencio = silencio
        self.operador = operador  # Operator-Name (RFC 5580) que agrega un proxy de un lugar visitado
        self.contadores = {"reenviados": 0, "respondidos": 0, "perdidos": 0, "sin_dueno": 0, "descartados": 0}
        self.eventos: list[str] = []

    def decir(self, texto: str) -> None:
        self.eventos.append(texto)
        if not self.silencio:
            print(f"[{time.strftime('%H:%M:%S')}] {self.nombre}: {texto}", flush=True)

    # ------------------------------------------------------------ elegir destino
    def destinos_de(self, usuario: str) -> tuple[str, list[Destino] | None]:
        """El realm del usuario y su grupo de servidores (o None si no tiene dueño)."""
        realm = usuario.rsplit("@", 1)[1].lower() if "@" in usuario else "LOCAL"
        return realm, self.realms.get(realm) or self.realms.get("DEFAULT")

    def elegir(self, grupo: list[Destino]) -> Destino | None:
        ahora = time.monotonic()
        for d in grupo:
            if not d.vivo and not self.status_server and ahora - d.muerto_desde > self.revivir:
                d.vivo = True  # sin Status-Server se vuelve a probar a ciegas
                self.decir(f"{d.nombre}: pasaron {self.revivir:g} s; lo vuelvo a probar con un pedido real")
            if d.vivo:
                return d
        return None

    def marcar(self, d: Destino, vivo: bool, por: str) -> None:
        if d.vivo and not vivo:
            d.vivo, d.muerto_desde = False, time.monotonic()
            self.decir(f"{d.nombre} MARCADO CAÍDO ({por}); los pedidos van al siguiente del grupo")
        elif not d.vivo and vivo:
            d.vivo, d.fallos = True, 0
            self.decir(f"{d.nombre} VOLVIÓ ({por})")

    # ------------------------------------------------------------ atender
    def _cliente(self, p: Paquete, datos: bytes):
        if p.tiene("Proxy-State"):  # otro proxy delante de este (federaciones, capítulo 11)
            for nombre, (tipo, secreto) in self.clientes.items():
                if tipo == "proxy" and A.verificar_ma(datos, secreto):
                    return nombre, secreto
        nombre = p.obtener("NAS-Identifier", "")
        return (nombre, self.clientes[nombre][1]) if nombre in self.clientes else (None, None)

    async def atender(self, datos: bytes, origen) -> bytes | None:
        try:
            p = Paquete.de_bytes(datos)
        except PaqueteInvalido:
            return None
        cliente, secreto = self._cliente(p, datos)
        if cliente is None or A.verificar_ma(datos, secreto) is False:
            self.contadores["descartados"] += 1
            self.decir(f"descartado: cliente desconocido o firma inválida ({p.obtener('NAS-Identifier')})")
            return None
        if p.codigo == STATUS_SERVER:
            r = Paquete(ACCESS_ACCEPT, p.identificador)
            r.agregar("Reply-Message", f"{self.nombre} vivo")
            return A.armar_respuesta(r, p.autenticador, secreto)
        if p.codigo != ACCESS_REQUEST:
            return None
        usuario = p.obtener("User-Name", "")
        realm, grupo = self.destinos_de(usuario)
        if grupo is None:
            self.contadores["sin_dueno"] += 1
            self.decir(f"«{usuario}»: el realm «{realm}» no está en la tabla: Access-Reject aquí mismo")
            r = Paquete(ACCESS_REJECT, p.identificador)
            r.agregar("Reply-Message", f"realm desconocido: {realm}")
            for ps in p.crudos("Proxy-State"):
                r.agregar("Proxy-State", ps)
            return A.armar_respuesta(r, p.autenticador, secreto)
        destino = self.elegir(grupo)
        if destino is None:
            self.contadores["perdidos"] += 1
            self.decir(f"«{usuario}»: todos los servidores de «{realm}» están caídos; el pedido se pierde")
            return None

        # ---- el pedido nuevo hacia el servidor
        q = Paquete(ACCESS_REQUEST, os.urandom(1)[0])
        q.autenticador = A.nuevo_autenticador()
        clave = None
        for k, v in p.atributos:
            nombre = p.dic.nombre(k)
            if nombre == "Message-Authenticator":
                continue
            if nombre == "User-Password":
                clave = A.revelar_clave(v, secreto, p.autenticador)  # se destapa con un secreto...
                continue
            q.atributos.append((k, v))
        if p.tiene("CHAP-Password") and not p.tiene("CHAP-Challenge"):
            q.agregar("CHAP-Challenge", p.autenticador)  # el desafío era el autenticador original
        if self.operador and not p.tiene("Operator-Name"):
            q.agregar("Operator-Name", self.operador)
        mi_estado = os.urandom(8)
        q.agregar("Proxy-State", mi_estado)
        salida = A.armar_pedido(q, destino.secreto, clave=clave, con_ma=True)  # ...y se tapa con otro
        self.contadores["reenviados"] += 1
        self.decir(f"«{usuario}» (realm {realm}) -> {destino.nombre} ({destino.host}:{destino.puerto})")
        try:
            crudo = await pedir(salida, destino.host, destino.puerto, self.espera, 1,
                                lambda r: A.verificar_respuesta(r, q.autenticador, destino.secreto)[0])
        except SinRespuesta:
            self.contadores["perdidos"] += 1
            destino.fallos += 1
            self.decir(f"«{usuario}»: {destino.nombre} no respondió en {self.espera:g} s: pedido PERDIDO")
            self.marcar(destino, False, "un pedido real sin respuesta")
            return None

        # ---- la respuesta de vuelta al cliente
        r_servidor = Paquete.de_bytes(crudo)
        r = Paquete(r_servidor.codigo, p.identificador)
        propios = 0
        for k, v in r_servidor.atributos:
            nombre = p.dic.nombre(k)
            if nombre == "Message-Authenticator":
                continue
            if nombre == "Proxy-State" and v == mi_estado:
                propios += 1
                continue  # el nuestro se quita; los de proxies anteriores se dejan
            r.atributos.append((k, v))
        self.contadores["respondidos"] += 1
        self.decir(f"«{usuario}» <- {destino.nombre}: {r.nombre_codigo}")
        return A.armar_respuesta(r, p.autenticador, secreto)

    # ------------------------------------------------------------ Status-Server
    async def vigilar(self) -> None:
        """Cada `intervalo` segundos, «¿estás vivo?» a cada servidor (si está activo Status-Server)."""
        while True:
            inicio = time.monotonic()
            if self.status_server:
                destinos = {id(d): d for g in self.realms.values() for d in g}.values()
                await asyncio.gather(*(self._preguntar(d) for d in destinos))
            await asyncio.sleep(max(0.0, self.intervalo - (time.monotonic() - inicio)))  # ritmo fijo

    async def _preguntar(self, d: Destino) -> None:
        p = Paquete(STATUS_SERVER, os.urandom(1)[0])
        p.agregar("NAS-Identifier", self.nombre)
        p.agregar("Proxy-State", b"status")  # así el servidor sabe que viene de un proxy
        datos = A.armar_pedido(p, d.secreto, con_ma=True)
        try:
            await pedir(datos, d.host, d.puerto, min(self.espera, self.intervalo), 1,
                        lambda r: A.verificar_respuesta(r, p.autenticador, d.secreto)[0])
            d.fallos = 0
            self.marcar(d, True, "respondió Status-Server")
        except SinRespuesta:
            d.fallos += 1
            if d.fallos >= self.fallos_para_muerto:
                self.marcar(d, False, f"{d.fallos} Status-Server sin respuesta")

    async def iniciar(self, puerto: int = 1912, host: str = LOCAL):
        transporte = await escuchar(self.atender, puerto, host)
        self._vigia = asyncio.ensure_future(self.vigilar())
        self.decir(f"escuchando en {host}:{puerto}; realms: {', '.join(self.realms)}; "
                   f"Status-Server {'cada ' + format(self.intervalo, 'g') + ' s' if self.status_server else 'APAGADO'}")
        return transporte


def principal(argv=None):
    ap = argparse.ArgumentParser(description="Proxy RADIUS por realm con Status-Server, en 127.0.0.1.")
    ap.add_argument("--realms", default=str(REALMS), help="tabla de realms (TOML)")
    ap.add_argument("--puerto", type=int, default=1912)
    ap.add_argument("--sin-status-server", action="store_true", help="enterarse de las caídas solo perdiendo pedidos")
    ap.add_argument("--intervalo", type=float, default=2.0, help="segundos entre Status-Server")
    ap.add_argument("--espera", type=float, default=1.0, help="segundos de espera por cada respuesta")
    ap.add_argument("--operador", help="Operator-Name a agregar (RFC 5580), p. ej. 1fibraejemplo.example")
    args = ap.parse_args(argv)
    proxy = Proxy(args.realms, not args.sin_status_server, args.intervalo, args.espera, operador=args.operador)

    async def _main():
        await proxy.iniciar(args.puerto)
        print("Ctrl+C para detenerlo.", flush=True)
        await asyncio.Event().wait()

    correr(_main())
    print(f"contadores: {proxy.contadores}")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    principal()
