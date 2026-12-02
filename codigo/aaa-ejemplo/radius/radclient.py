"""Un cliente RADIUS de línea de comandos para los tres sistemas: autenticación, contabilidad y CoA.

Se parece al `radclient` y al `radtest` de FreeRADIUS, pero hecho con paquete.py y
autenticador.py para que se pueda leer de punta a punta.

    python -m radius.radclient auth graciela graciela-lab-2026
    python -m radius.radclient auth graciela graciela-lab-2026 --metodo chap --hex
    python -m radius.radclient auth mariela mariela-lab-2026 --nas AP-SEDE-07 --ssid FibraEjemplo-Sede
    python -m radius.radclient auth jorge jorge-lab-2026 --nas VPN-1 --codigo 123456
    python -m radius.radclient acct start --usuario mariela --sesion PRUEBA-1
    python -m radius.radclient coa --nas AP-SEDE-07 --destino 127.0.0.1:3799 --sesion AP1-000001 --vlan 999
    python -m radius.radclient disconnect --nas AP-SEDE-07 --destino 127.0.0.1:3799 --sesion AP1-000001
    python -m radius.radclient status

El secreto se toma de radius/datos/sede.toml según el --nas (por omisión «radclient»,
con el secreto de pruebas «testing123»); --secreto lo reemplaza.
"""
from __future__ import annotations

import argparse
import os
import sys

from . import autenticador as A
from . import chap
from .paquete import (ACCESS_CHALLENGE, ACCESS_REQUEST, ACCOUNTING_REQUEST, STATUS_SERVER, Paquete, volcado)
from .red import SinRespuesta, enviar, separar
from .sede import SEDE, Sede

TIPO_PUERTO = {"wifi": "Wireless-802.11", "wifi-publico": "Wireless-802.11", "switch": "Ethernet",
               "vpn": "Virtual", "equipo": "Virtual"}


def datos_del_nas(nas: str, ruta_sede=SEDE) -> tuple[bytes, str, str]:
    """(secreto, tipo, IP) del cliente `nas` según el archivo de la sede."""
    c = Sede(ruta_sede).clientes.get(nas)
    if c is None:
        return b"testing123", "pruebas", "127.0.0.1"
    return c.secreto, c.tipo, c.nas_ip


def nuevo_access_request(usuario: str, nas: str, tipo: str, nas_ip: str, ssid: str | None = None,
                         mac: str | None = None, extra: list[tuple[str, object]] = ()) -> Paquete:
    """Los atributos de todo pedido (capítulo 03): quién, desde qué equipo y por qué puerta."""
    p = Paquete(ACCESS_REQUEST, os.urandom(1)[0])
    p.agregar("User-Name", usuario)
    p.agregar("NAS-Identifier", nas)
    p.agregar("NAS-IP-Address", nas_ip or "127.0.0.1")
    if tipo in TIPO_PUERTO:
        p.agregar("NAS-Port-Type", TIPO_PUERTO[tipo])
    p.agregar("Service-Type", "Framed-User")
    if ssid:
        p.agregar("Called-Station-Id", f"AA-BB-CC-00-60-11:{ssid}")
    if mac:
        p.agregar("Calling-Station-Id", mac.upper().replace(":", "-"))
    for nombre, valor in extra:
        p.agregar(nombre, valor)
    return p


def autenticar(usuario: str, clave: str, metodo: str = "pap", nas: str = "radclient", host: str = "127.0.0.1",
               puerto: int = 1812, secreto: bytes | None = None, con_ma: bool = True, ssid: str | None = None,
               mac: str | None = None, extra: list[tuple[str, object]] = (), codigo: str | None = None,
               espera: float = 2.0, intentos: int = 3, exigir_ma_respuesta: bool = False, mostrar=None,
               ruta_sede=SEDE) -> tuple[Paquete, float]:
    """Una autenticación completa. Devuelve (respuesta, milisegundos).

    Si el servidor responde Access-Challenge (segundo factor) y hay `codigo`, hace la segunda ronda.
    `mostrar(texto, bytes)` recibe cada paquete enviado y recibido (para la pantalla).
    """
    sec, tipo, nas_ip = datos_del_nas(nas, ruta_sede)
    secreto = secreto or sec
    p = nuevo_access_request(usuario, nas, tipo, nas_ip, ssid, mac, extra)
    p.autenticador = A.nuevo_autenticador()
    clave_pap = None
    if metodo == "pap":
        clave_pap = clave
    elif metodo == "chap":
        # El desafío CHAP va en CHAP-Challenge (podría ir en el autenticador; así se ve mejor).
        desafio = os.urandom(16)
        ident = os.urandom(1)[0]
        p.agregar("CHAP-Challenge", desafio)
        p.agregar("CHAP-Password", chap.chap_password(ident, clave, desafio))
    elif metodo == "mschapv2":
        desafio, desafio_par = os.urandom(16), os.urandom(16)
        local = usuario.split("@")[0]
        nt = chap.respuesta_nt(desafio, desafio_par, local, clave)
        p.agregar("MS-CHAP-Challenge", desafio)
        p.agregar("MS-CHAP2-Response", chap.ms_chap2_response(1, desafio_par, nt))
    else:
        raise ValueError(f"método desconocido: {metodo}")
    respuesta, ms = _ida_y_vuelta(p, secreto, clave_pap, con_ma, host, puerto, espera, intentos,
                                  exigir_ma_respuesta, mostrar)
    if respuesta.codigo == ACCESS_CHALLENGE and codigo is not None:
        p2 = nuevo_access_request(usuario, nas, tipo, nas_ip, ssid, mac, extra)
        p2.agregar("State", respuesta.obtener("State"))
        respuesta, ms2 = _ida_y_vuelta(p2, secreto, codigo, con_ma, host, puerto, espera, intentos,
                                       exigir_ma_respuesta, mostrar)
        ms += ms2
    return respuesta, ms


def _ida_y_vuelta(p, secreto, clave_pap, con_ma, host, puerto, espera, intentos, exigir_ma, mostrar):
    datos = A.armar_pedido(p, secreto, clave=clave_pap, con_ma=con_ma)
    if mostrar:
        # Se describe lo que de verdad sale (los bytes), con la firma ya calculada.
        mostrar(Paquete.de_bytes(datos, p.dic).describir("-> "), datos)
    aceptar = lambda r: A.verificar_respuesta(r, p.autenticador, secreto, exigir_ma)[0]
    crudo, ms = enviar(datos, host, puerto, espera, intentos, aceptar,
                       avisar=lambda n: mostrar and mostrar(f"   (sin respuesta: reintento {n} con los mismos bytes)", b""))
    respuesta = Paquete.de_bytes(crudo)
    if mostrar:
        mostrar(respuesta.describir("<- ") + f"\n   [{ms:.1f} ms, firma de la respuesta verificada]", crudo)
    return respuesta, ms


def contabilidad(tipo: str, usuario: str = "", sesion: str = "", nas: str = "radclient", host: str = "127.0.0.1",
                 puerto: int = 1813, secreto: bytes | None = None, segundos: int = 0, entrada: int = 0,
                 salida: int = 0, causa: str | None = None, clase: bytes | None = None, mostrar=None,
                 espera: float = 2.0, intentos: int = 3, ruta_sede=SEDE) -> Paquete:
    """Un Accounting-Request (Start, Interim-Update, Stop, Accounting-On u Off)."""
    sec, _, nas_ip = datos_del_nas(nas, ruta_sede)
    secreto = secreto or sec
    nombre_tipo = {"start": "Start", "interim": "Interim-Update", "stop": "Stop",
                   "on": "Accounting-On", "off": "Accounting-Off"}[tipo]
    p = Paquete(ACCOUNTING_REQUEST, os.urandom(1)[0])
    p.agregar("Acct-Status-Type", nombre_tipo)
    p.agregar("NAS-Identifier", nas)
    p.agregar("NAS-IP-Address", nas_ip or "127.0.0.1")
    if tipo not in ("on", "off"):
        p.agregar("User-Name", usuario)
        p.agregar("Acct-Session-Id", sesion)
        if clase:
            p.agregar("Class", clase)
        if tipo != "start":
            # RFC 2866: Input = lo que el NAS RECIBIÓ del usuario (su subida);
            # Output = lo que el NAS le ENVIÓ (su bajada). Los contadores son de 32 bits:
            # cada vuelta de 4 GiB se cuenta aparte en los Gigawords (RFC 2869).
            p.agregar("Acct-Session-Time", segundos)
            p.agregar("Acct-Input-Octets", entrada % 2**32)
            p.agregar("Acct-Output-Octets", salida % 2**32)
            if entrada >= 2**32:
                p.agregar("Acct-Input-Gigawords", entrada >> 32)
            if salida >= 2**32:
                p.agregar("Acct-Output-Gigawords", salida >> 32)
        if tipo == "stop" and causa:
            p.agregar("Acct-Terminate-Cause", causa)
    datos = A.armar_pedido_contable(p, secreto)
    if mostrar:
        mostrar(Paquete.de_bytes(datos, p.dic).describir("-> "), datos)
    aceptar = lambda r: A.verificar_respuesta(r, p.autenticador, secreto)[0]
    crudo, ms = enviar(datos, host, puerto, espera, intentos, aceptar)
    r = Paquete.de_bytes(crudo)
    if mostrar:
        mostrar(r.describir("<- ") + f"\n   [{ms:.1f} ms]", crudo)
    return r


def status(host: str = "127.0.0.1", puerto: int = 1812, nas: str = "radclient", secreto: bytes | None = None,
           espera: float = 1.0, intentos: int = 1) -> tuple[Paquete, float]:
    """Status-Server (RFC 5997): «¿estás vivo?». Siempre lleva Message-Authenticator."""
    secreto = secreto or datos_del_nas(nas)[0]
    p = Paquete(STATUS_SERVER, os.urandom(1)[0])
    p.agregar("NAS-Identifier", nas)
    datos = A.armar_pedido(p, secreto, con_ma=True)
    aceptar = lambda r: A.verificar_respuesta(r, p.autenticador, secreto)[0]
    crudo, ms = enviar(datos, host, puerto, espera, intentos, aceptar)
    return Paquete.de_bytes(crudo), ms


def principal(argv=None):
    ap = argparse.ArgumentParser(description="Cliente RADIUS de ejemplo: auth, acct, coa, disconnect y status.")
    sub = ap.add_subparsers(dest="orden", required=True)

    a = sub.add_parser("auth", help="Access-Request (PAP, CHAP o MS-CHAPv2)")
    a.add_argument("usuario")
    a.add_argument("clave")
    a.add_argument("--metodo", choices=["pap", "chap", "mschapv2"], default="pap")
    a.add_argument("--ssid", help="SSID del Wi-Fi (va en Called-Station-Id)")
    a.add_argument("--mac", help="MAC del equipo del usuario (va en Calling-Station-Id)")
    a.add_argument("--codigo", help="código TOTP para la segunda ronda (si no, se pregunta)")
    a.add_argument("--sin-ma", action="store_true", help="no agregar Message-Authenticator")
    a.add_argument("--exigir-ma", action="store_true", help="rechazar respuestas sin Message-Authenticator")
    a.add_argument("--atributo", action="append", default=[], metavar="NOMBRE=VALOR", help="atributo extra (repetible)")

    c = sub.add_parser("acct", help="Accounting-Request")
    c.add_argument("tipo", choices=["start", "interim", "stop", "on", "off"])
    c.add_argument("--usuario", default="")
    c.add_argument("--sesion", default="PRUEBA-0001")
    c.add_argument("--segundos", type=int, default=0)
    c.add_argument("--entrada", type=int, default=0,
                   help="Acct-Input: bytes que el NAS recibió DEL usuario (su subida); más de 4 GiB usa Gigawords")
    c.add_argument("--salida", type=int, default=0,
                   help="Acct-Output: bytes que el NAS envió AL usuario (su bajada); más de 4 GiB usa Gigawords")
    c.add_argument("--causa", help="Acct-Terminate-Cause del Stop (User-Request, Admin-Reset...)")

    for nombre in ("coa", "disconnect"):
        x = sub.add_parser(nombre, help=f"{'CoA' if nombre == 'coa' else 'Disconnect'}-Request a un equipo (3799)")
        x.add_argument("--destino", default="127.0.0.1:3799", help="dónde escucha el equipo (3799)")
        x.add_argument("--sesion", required=True, help="Acct-Session-Id de la sesión")
        x.add_argument("--usuario")
        if nombre == "coa":
            x.add_argument("--vlan", help="nueva VLAN (Tunnel-Private-Group-Id)")
            x.add_argument("--filtro", help="nuevo Filter-Id")

    s = sub.add_parser("status", help="Status-Server: ¿el servidor está vivo?")

    for x in (a, c, s, *[sub.choices[n] for n in ("coa", "disconnect")]):
        x.add_argument("--nas", default="radclient", help="qué equipo simula ser (su secreto sale de sede.toml)")
        x.add_argument("--secreto", help="el secreto compartido (reemplaza al de sede.toml)")
        x.add_argument("--hex", action="store_true", help="mostrar los bytes de cada paquete")
        if x is not sub.choices.get("coa") and x is not sub.choices.get("disconnect"):
            x.add_argument("--servidor", help="host:puerto del servidor (1812 o 1813)")
    args = ap.parse_args(argv)
    secreto = args.secreto.encode() if args.secreto else None

    def mostrar(texto, datos):
        print(texto)
        if args.hex and datos:
            print(volcado(datos))
        print()

    try:
        if args.orden == "auth":
            host, puerto = separar(args.servidor or "1812", 1812)
            extra = [tuple(x.split("=", 1)) for x in args.atributo]
            r, ms = autenticar(args.usuario, args.clave, args.metodo, args.nas, host, puerto, secreto,
                               not args.sin_ma, args.ssid, args.mac, extra, args.codigo,
                               exigir_ma_respuesta=args.exigir_ma, mostrar=mostrar)
            if r.codigo == ACCESS_CHALLENGE and args.codigo is None:
                codigo = input(f"{r.obtener('Reply-Message', 'Código')}: ").strip()
                r, ms = autenticar(args.usuario, args.clave, args.metodo, args.nas, host, puerto, secreto,
                                   not args.sin_ma, args.ssid, args.mac, extra, codigo, mostrar=mostrar)
            print(f"Resultado: {r.nombre_codigo}")
            return 0 if r.codigo == 2 else 1
        if args.orden == "acct":
            host, puerto = separar(args.servidor or "1813", 1813)
            contabilidad(args.tipo, args.usuario, args.sesion, args.nas, host, puerto, secreto, args.segundos,
                         args.entrada, args.salida, args.causa, mostrar=mostrar)
            return 0
        if args.orden in ("coa", "disconnect"):
            from .servidor import mandar_coa
            host, puerto = separar(args.destino, 3799)
            atributos = [("Acct-Session-Id", args.sesion)]
            if args.usuario:
                atributos.append(("User-Name", args.usuario))
            if args.orden == "coa":
                if args.vlan:
                    atributos += [("Tunnel-Type", "VLAN"), ("Tunnel-Medium-Type", "IEEE-802"),
                                  ("Tunnel-Private-Group-Id", args.vlan)]
                if args.filtro:
                    atributos.append(("Filter-Id", args.filtro))
            sec = secreto or datos_del_nas(args.nas)[0]
            print(f"-> {'CoA' if args.orden == 'coa' else 'Disconnect'}-Request a {host}:{puerto}: {atributos}")
            r = mandar_coa(host, puerto, sec, atributos, disconnect=args.orden == "disconnect")
            print(r.describir("<- "))
            return 0 if r.codigo in (41, 44) else 1
        if args.orden == "status":
            host, puerto = separar(args.servidor or "1812", 1812)
            r, ms = status(host, puerto, args.nas, secreto)
            print(f"{host}:{puerto} está vivo: {r.obtener('Reply-Message', '')} [{ms:.1f} ms]")
            return 0
    except SinRespuesta as e:
        print(f"Sin respuesta: {e}. ¿Está corriendo el servidor? ¿Es el secreto correcto? "
              "(con otro secreto el servidor descarta el pedido en silencio)")
        return 2


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    sys.exit(principal())
