"""Un equipo de red simulado que le pregunta a TACACS+ por cada comando (capítulo 12).

    python -m tacacs.cliente --usuario daniela --clave daniela-lab-2026 --equipo OLT-NORTE-1 "show ont info 0/5/3" "reload"
    python -m tacacs.cliente --usuario rodrigo --clave rodrigo-lab-2026 --equipo AGR-NORTE-1 "configure terminal" "no ip route 10.30.0.0 255.255.0.0 10.10.1.2"
    python -m tacacs.cliente --usuario beatriz --clave beatriz-lab-2026 --equipo CORE-1 --interactivo
    python -m tacacs.cliente ... --mostrar-bytes      # el primer mensaje, ofuscado y en claro

Como un router de verdad: primero autentica (START/REPLY), después pide permiso por cada
comando (REQUEST/RESPONSE) y, si se lo dan, lo «ejecuta» y lo anota en la contabilidad.
Cada conversación usa su propia conexión TCP, como manda RFC 8907 por omisión.

En la vida real el servidor sabe qué equipo pregunta por la IP de origen de la conexión.
Aquí todos salen de 127.0.0.1, así que el equipo pone su nombre en el campo «port»
(«AGR-NORTE-1/vty0»), donde el servidor lo lee.
"""
from __future__ import annotations

import argparse
import os
import socket
import struct
import time

from . import protocolo as T
from .servidor import POLITICA, Politica


class ClienteTacacs:
    def __init__(self, equipo: str, host: str = "127.0.0.1", puerto: int = 4949, clave: bytes | None = None,
                 origen: str = "10.10.40.15", sin_cifrar: bool = False, mostrar_bytes: bool = False):
        self.equipo = equipo
        self.host, self.puerto = host, puerto
        self.clave = clave if clave is not None else Politica(POLITICA).clave
        self.origen = origen          # desde dónde entró la persona (su IP de la VPN, por ejemplo)
        self.puerto_tty = f"{equipo}/vty0"
        self.banderas = T.SIN_CIFRAR if sin_cifrar else 0
        self.mostrar_bytes = mostrar_bytes
        self.tarea = 0

    def _conversar(self, tipo: int, cuerpo: bytes) -> bytes:
        version = T.VERSION_1 if tipo == T.AUTHEN else T.VERSION
        sesion = struct.unpack("!I", os.urandom(4))[0]
        m = T.Mensaje(tipo, 1, sesion, cuerpo, version, self.banderas)
        datos = m.a_bytes(self.clave)
        if self.mostrar_bytes:
            print(f"    cabecera (a la vista): {datos[:12].hex(' ')}")
            print(f"    cuerpo en claro:       {cuerpo[:32].hex(' ')}{' …' if len(cuerpo) > 32 else ''}")
            print(f"    cuerpo en el cable:    {datos[12:44].hex(' ')}{' …' if len(cuerpo) > 32 else ''}")
            self.mostrar_bytes = False  # solo el primero
        with socket.create_connection((self.host, self.puerto), timeout=5) as s:
            s.sendall(datos)
            cabecera = _leer(s, 12)
            *_, largo = T.leer_cabecera(cabecera)
            respuesta = T.de_bytes(cabecera, _leer(s, largo), self.clave)
        return respuesta.cuerpo

    def autenticar(self, usuario: str, clave: str) -> tuple[bool, str]:
        estado, mensaje = T.leer_authen_reply(self._conversar(T.AUTHEN, T.authen_start(usuario, clave, self.puerto_tty, self.origen)))
        return estado == T.PASS, mensaje

    def autorizar(self, usuario: str, comando: str) -> tuple[bool, str]:
        estado, mensaje, _ = T.leer_author_response(
            self._conversar(T.AUTHOR, T.author_request(usuario, self.puerto_tty, self.origen, T.args_de_comando(comando))))
        return estado in (T.PASS_ADD, T.PASS_REPL), mensaje

    def contabilizar(self, usuario: str, comando: str | None = None, banderas: int = T.ACCT_STOP,
                     segundos: int | None = None) -> bool:
        self.tarea += 1
        args = [f"task_id={self.tarea}", f"start_time={int(time.time())}", "service=shell"]
        if segundos is not None:
            args.append(f"elapsed_time={segundos}")
        if comando:
            args += T.args_de_comando(comando)[1:]
        estado, _ = T.leer_acct_reply(self._conversar(T.ACCT, T.acct_request(banderas, usuario, self.puerto_tty, self.origen, args)))
        return estado == T.ACCT_SUCCESS

    def sesion(self, usuario: str, clave: str, comandos: list[str], mostrar=print) -> list[tuple[str, bool, str]]:
        """Entrar, intentar cada comando y salir. Devuelve [(comando, aceptado, motivo), ...]."""
        ok, mensaje = self.autenticar(usuario, clave)
        mostrar(f"{self.equipo}> login {usuario}: {'aceptado' if ok else 'RECHAZADO'} ({mensaje})")
        if not ok:
            return []
        inicio = time.time()
        self.contabilizar(usuario, banderas=T.ACCT_START)
        resultados = []
        for comando in comandos:
            ok, motivo = self.autorizar(usuario, comando)
            if ok:
                self.contabilizar(usuario, comando)
            mostrar(f"{self.equipo}# {comando:<50} {'OK' if ok else 'NEGADO'}  ({motivo})")
            resultados.append((comando, ok, motivo))
        self.contabilizar(usuario, banderas=T.ACCT_STOP, segundos=int(time.time() - inicio))
        return resultados


def _leer(s: socket.socket, n: int) -> bytes:
    datos = b""
    while len(datos) < n:
        trozo = s.recv(n - len(datos))
        if not trozo:
            raise T.ErrorTacacs("el servidor cerró la conexión (¿clave equivocada o mensaje sin cifrar?)")
        datos += trozo
    return datos


# Desde dónde entra cada persona del NOC (direcciones ficticias de la red de gestión, capítulo 12).
ORIGENES = {"rodrigo": "10.10.40.15", "jorge": "10.10.40.33", "daniela": "10.10.40.34", "beatriz": "10.10.40.35"}


def principal(argv=None):
    ap = argparse.ArgumentParser(description="Equipo de red simulado que autoriza cada comando con TACACS+.")
    ap.add_argument("comandos", nargs="*", help="comandos a intentar, cada uno entre comillas")
    ap.add_argument("--usuario", required=True)
    ap.add_argument("--clave", required=True, help="la contraseña de la persona (de laboratorio)")
    ap.add_argument("--equipo", default="AGR-NORTE-1")
    ap.add_argument("--origen", help="IP desde donde entra la persona (por omisión, la suya en ORIGENES)")
    ap.add_argument("--servidor", default="127.0.0.1:4949")
    ap.add_argument("--clave-tacacs", help="la clave compartida equipo-servidor (por omisión, la de politica.toml)")
    ap.add_argument("--sin-cifrar", action="store_true", help="mandar con la bandera UNENCRYPTED")
    ap.add_argument("--mostrar-bytes", action="store_true")
    ap.add_argument("--interactivo", action="store_true", help="escribir comandos uno por uno (vacío para salir)")
    args = ap.parse_args(argv)
    host, puerto = args.servidor.rsplit(":", 1)
    c = ClienteTacacs(args.equipo, host, int(puerto), args.clave_tacacs.encode() if args.clave_tacacs else None,
                      args.origen or ORIGENES.get(args.usuario, "10.10.40.15"), args.sin_cifrar, args.mostrar_bytes)
    comandos = list(args.comandos)
    if args.interactivo:
        while (linea := input(f"{args.equipo}# ").strip()):
            comandos.append(linea)
    try:
        c.sesion(args.usuario, args.clave, comandos)
    except (ConnectionError, OSError, T.ErrorTacacs) as e:
        print(f"Error: {e}. ¿Está corriendo python -m tacacs.servidor?")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    principal()
