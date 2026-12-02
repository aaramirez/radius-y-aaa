"""Un servidor TACACS+ mínimo (tacacs-1): autenticación, autorización por comando y contabilidad.

    python -m tacacs.servidor                    # escucha en 127.0.0.1:4949
    python -m tacacs.servidor --puerto 4949 --detalle

TACACS+ usa el puerto TCP 49, pero en Linux y macOS los puertos menores que 1024 piden
permisos de administrador; por eso el ejemplo usa el 4949.

La política está en tacacs/politica.toml: cada usuario tiene un rol, y cada rol una lista
de comandos permitidos y negados. Cada comando aceptado o negado queda en
registros/tacacs-1-contabilidad.jsonl («quién escribió qué, en qué equipo y a qué hora»).

AVISO: para aprender, en 127.0.0.1. Para equipos reales, tac_plus o tac_plus-ng (freeradius/).
"""
from __future__ import annotations

import argparse
import asyncio
import fnmatch
import hmac
import json
import time
import tomllib
from datetime import datetime
from pathlib import Path

from radius.red import LOCAL, correr

from . import protocolo as T

POLITICA = Path(__file__).resolve().parent / "politica.toml"


class Politica:
    def __init__(self, ruta: str | Path = POLITICA):
        datos = tomllib.loads(Path(ruta).read_text(encoding="utf-8"))
        self.nombre = datos["servidor"]["nombre"]
        self.clave = datos["servidor"]["clave"].encode()
        self.roles = datos["roles"]
        self.usuarios = datos["usuarios"]

    def autenticar(self, usuario: str, clave: str) -> bool:
        u = self.usuarios.get(usuario)
        return bool(u) and hmac.compare_digest(u["clave"].encode(), clave.encode())

    def autorizar(self, usuario: str, comando: str) -> tuple[bool, str]:
        """¿Este usuario puede escribir este comando? Primero se mira «denegar», después «permitir»."""
        u = self.usuarios.get(usuario)
        if u is None:
            return False, "usuario desconocido"
        rol = self.roles.get(u["rol"], {})
        for patron in rol.get("denegar", []):
            if fnmatch.fnmatchcase(comando, patron):
                return False, f"el rol {u['rol']} tiene negado «{patron}»"
        for patron in rol.get("permitir", []):
            if fnmatch.fnmatchcase(comando, patron):
                return True, f"el rol {u['rol']} permite «{patron}»"
        return False, f"el rol {u['rol']} no tiene ninguna regla que permita «{comando}»"


class ServidorTacacs:
    def __init__(self, politica: Politica | None = None, registros: str | Path | None = "registros",
                 detalle: bool = False, silencio: bool = False, permitir_sin_cifrar: bool = False):
        self.politica = politica or Politica()
        self.nombre = self.politica.nombre
        self.detalle = detalle
        self.silencio = silencio
        self.permitir_sin_cifrar = permitir_sin_cifrar
        self.contadores = {"authen_pass": 0, "authen_fail": 0, "author_pass": 0, "author_fail": 0, "acct": 0, "errores": 0}
        self.registro = None
        if registros:
            Path(registros).mkdir(parents=True, exist_ok=True)
            self.registro = open(Path(registros) / f"{self.nombre}-contabilidad.jsonl", "a", encoding="utf-8")

    def decir(self, texto: str) -> None:
        if not self.silencio:
            print(f"[{time.strftime('%H:%M:%S')}] {self.nombre}: {texto}", flush=True)

    def anotar(self, **campos) -> None:
        if self.registro:
            campos = {"ts": datetime.now().isoformat(timespec="seconds"), "servidor": self.nombre, **campos}
            self.registro.write(json.dumps(campos, ensure_ascii=False) + "\n")
            self.registro.flush()

    async def atender(self, lector: asyncio.StreamReader, escritor: asyncio.StreamWriter) -> None:
        try:
            while True:
                try:
                    cabecera = await lector.readexactly(12)
                except asyncio.IncompleteReadError:
                    break
                *_, largo = T.leer_cabecera(cabecera)
                cuerpo = await lector.readexactly(largo)
                respuesta = self.responder(cabecera, cuerpo)
                if respuesta is None:
                    break
                escritor.write(respuesta)
                await escritor.drain()
        except (ConnectionError, asyncio.IncompleteReadError):
            pass
        finally:
            escritor.close()

    def responder(self, cabecera: bytes, cuerpo: bytes) -> bytes | None:
        version, tipo, sec, banderas, sesion, _ = T.leer_cabecera(cabecera)
        clave = self.politica.clave
        if banderas & T.SIN_CIFRAR and not self.permitir_sin_cifrar:
            self.contadores["errores"] += 1
            self.decir("mensaje SIN CIFRAR: lo rechazo (el servidor tiene clave configurada)")
            return T.Mensaje(tipo, sec + 1, sesion, self._error(tipo, "no se aceptan mensajes sin cifrar"), version).a_bytes(clave)
        m = T.de_bytes(cabecera, cuerpo, clave)
        if self.detalle:
            self.decir(f"{T.NOMBRE_TIPO.get(tipo, tipo)} sec {sec} sesión {sesion:#010x}: cuerpo ofuscado "
                       f"{cuerpo[:16].hex()}… -> en claro {m.cuerpo[:16].hex()}…")
        try:
            if tipo == T.AUTHEN:
                salida = self._authen(m)
            elif tipo == T.AUTHOR:
                salida = self._author(m)
            elif tipo == T.ACCT:
                salida = self._acct(m)
            else:
                return None
        except Exception as e:  # un cuerpo ilegible suele ser una clave equivocada
            self.contadores["errores"] += 1
            self.decir(f"cuerpo ilegible ({type(e).__name__}): ¿el equipo usa otra clave? Cierro la conexión")
            return None
        return T.Mensaje(tipo, sec + 1, sesion, salida, version, banderas & T.SIN_CIFRAR).a_bytes(clave)

    @staticmethod
    def _error(tipo: int, texto: str) -> bytes:
        if tipo == T.AUTHEN:
            return T.authen_reply(T.ERROR, texto)
        if tipo == T.AUTHOR:
            return T.author_response(T.AUTHOR_ERROR, texto)
        return T.acct_reply(T.ACCT_ERROR, texto)

    # ------------------------------------------------------------ las tres conversaciones
    def _authen(self, m: T.Mensaje) -> bytes:
        d = T.leer_authen_start(m.cuerpo)
        if d["tipo"] != T.TIPO_PAP:
            return T.authen_reply(T.FAIL, "este servidor de ejemplo solo acepta PAP en el START")
        equipo = d["puerto"].split("/")[0]
        if self.politica.autenticar(d["usuario"], d["datos"]):
            self.contadores["authen_pass"] += 1
            self.decir(f"{equipo}: «{d['usuario']}» entra desde {d['origen']}: PASS")
            self.anotar(tipo="login", usuario=d["usuario"], equipo=equipo, origen=d["origen"], resultado="aceptado")
            return T.authen_reply(T.PASS, f"Bienvenido/a a {equipo}")
        self.contadores["authen_fail"] += 1
        self.decir(f"{equipo}: «{d['usuario']}» desde {d['origen']}: FAIL (usuario o contraseña)")
        self.anotar(tipo="login", usuario=d["usuario"], equipo=equipo, origen=d["origen"], resultado="rechazado")
        return T.authen_reply(T.FAIL, "usuario o contraseña incorrectos")

    def _author(self, m: T.Mensaje) -> bytes:
        d = T.leer_author_request(m.cuerpo)
        comando = T.comando_de_args(d["args"])
        equipo = d["puerto"].split("/")[0]
        ok, motivo = self.politica.autorizar(d["usuario"], comando)
        self.contadores["author_pass" if ok else "author_fail"] += 1
        self.decir(f"{equipo}: «{d['usuario']}» quiere «{comando}»: {'PASS' if ok else 'FAIL'} ({motivo})")
        if not ok:
            self.anotar(tipo="comando", usuario=d["usuario"], equipo=equipo, origen=d["origen"], comando=comando,
                        resultado="negado", motivo=motivo)
        return T.author_response(T.PASS_ADD if ok else T.AUTHOR_FAIL, motivo)

    def _acct(self, m: T.Mensaje) -> bytes:
        d = T.leer_acct_request(m.cuerpo)
        self.contadores["acct"] += 1
        args = dict(a.split("=", 1) for a in d["args"] if "=" in a and not a.startswith("cmd-arg"))
        comando = T.comando_de_args(d["args"])
        equipo = d["puerto"].split("/")[0]
        marca = {T.ACCT_START: "start", T.ACCT_STOP: "stop", T.ACCT_WATCHDOG: "watchdog"}.get(d["banderas"] & 0x0E, "?")
        if comando:
            self.anotar(tipo="comando", usuario=d["usuario"], equipo=equipo, origen=d["origen"], comando=comando,
                        resultado="ejecutado", tarea=args.get("task_id"))
        else:
            self.anotar(tipo=f"sesion-{marca}", usuario=d["usuario"], equipo=equipo, origen=d["origen"],
                        segundos=args.get("elapsed_time"))
        return T.acct_reply(T.ACCT_SUCCESS)

    async def iniciar(self, puerto: int = 4949, host: str = LOCAL):
        servidor = await asyncio.start_server(self.atender, host, puerto)
        self.decir(f"escuchando TACACS+ en {host}:{puerto} (TCP)")
        return servidor


def principal(argv=None):
    ap = argparse.ArgumentParser(description="Servidor TACACS+ de ejemplo (tacacs-1), en 127.0.0.1.")
    ap.add_argument("--politica", default=str(POLITICA))
    ap.add_argument("--puerto", type=int, default=4949)
    ap.add_argument("--detalle", action="store_true", help="mostrar el cuerpo ofuscado y en claro")
    ap.add_argument("--permitir-sin-cifrar", action="store_true", help="aceptar mensajes con la bandera UNENCRYPTED")
    args = ap.parse_args(argv)
    servidor = ServidorTacacs(Politica(args.politica), detalle=args.detalle, permitir_sin_cifrar=args.permitir_sin_cifrar)

    async def _main():
        s = await servidor.iniciar(args.puerto)
        print("Ctrl+C para detenerlo.", flush=True)
        async with s:
            await s.serve_forever()

    correr(_main())
    print(f"contadores: {servidor.contadores}")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    principal()
