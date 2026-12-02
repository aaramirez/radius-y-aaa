"""TACACS+ mínimo según RFC 8907 (capítulo 12): cabecera, ofuscación y los tres tipos de mensaje.

TACACS+ va sobre TCP (puerto 49) y separa las tres preguntas en conversaciones distintas:

    1 Authentication  ¿quién eres?          START -> REPLY (PASS / FAIL / GETPASS...)
    2 Authorization   ¿puedes hacer ESTO?   REQUEST (con «cmd=show», «cmd-arg=...») -> RESPONSE
    3 Accounting      anota lo que hiciste  REQUEST (START / STOP) -> REPLY

La cabecera, 12 bytes, va siempre a la vista:

    versión (1) | tipo (1) | número de secuencia (1) | banderas (1) | id de sesión (4) | largo del cuerpo (4)

El cuerpo va «ofuscado»: se combina (XOR) con una seudo-libreta hecha de MD5 encadenados
    MD5(id de sesión + clave + versión + secuencia), MD5(lo mismo + el MD5 anterior), ...
No es un cifrado moderno (sin integridad y con MD5): por eso el IETF especificó TACACS+
sobre TLS 1.3. Con la bandera UNENCRYPTED (0x01) el cuerpo va en claro.
"""
from __future__ import annotations

import hashlib
import struct
from dataclasses import dataclass, field

VERSION = 0xC0          # mayor 0xc, menor 0 (por omisión)
VERSION_1 = 0xC1        # menor 1: autenticación PAP o CHAP en un solo START
AUTHEN, AUTHOR, ACCT = 1, 2, 3
SIN_CIFRAR, UNA_CONEXION = 0x01, 0x04
CABECERA = struct.Struct("!BBBBII")

# Autenticación
LOGIN = 1
TIPO_ASCII, TIPO_PAP = 1, 2
SERVICIO_LOGIN = 1
PASS, FAIL, GETDATA, GETUSER, GETPASS, RESTART, ERROR = 1, 2, 3, 4, 5, 6, 7
# Autorización
PASS_ADD, PASS_REPL, AUTHOR_FAIL, AUTHOR_ERROR = 0x01, 0x02, 0x10, 0x11
METODO_TACACSPLUS = 0x06
# Contabilidad
ACCT_START, ACCT_STOP, ACCT_WATCHDOG = 0x02, 0x04, 0x08
ACCT_SUCCESS, ACCT_ERROR = 0x01, 0x02

NOMBRE_TIPO = {1: "Authentication", 2: "Authorization", 3: "Accounting"}
NOMBRE_ESTADO_AUTHEN = {1: "PASS", 2: "FAIL", 3: "GETDATA", 4: "GETUSER", 5: "GETPASS", 6: "RESTART", 7: "ERROR"}
NOMBRE_ESTADO_AUTHOR = {1: "PASS_ADD", 2: "PASS_REPL", 0x10: "FAIL", 0x11: "ERROR"}


class ErrorTacacs(Exception):
    pass


# ------------------------------------------------------------------ ofuscación
def libreta(id_sesion: int, clave: bytes, version: int, secuencia: int, largo: int) -> bytes:
    """La seudo-libreta de RFC 8907, sección 4.5: MD5 encadenados hasta cubrir el cuerpo."""
    base = struct.pack("!I", id_sesion) + clave + bytes([version, secuencia])
    salida, anterior = b"", b""
    while len(salida) < largo:
        anterior = hashlib.md5(base + anterior).digest()
        salida += anterior
    return salida[:largo]


def ofuscar(cuerpo: bytes, id_sesion: int, clave: bytes, version: int, secuencia: int) -> bytes:
    """XOR con la libreta. La misma operación ofusca y desofusca."""
    l = libreta(id_sesion, clave, version, secuencia, len(cuerpo))
    return bytes(a ^ b for a, b in zip(cuerpo, l))


@dataclass
class Mensaje:
    tipo: int
    secuencia: int
    id_sesion: int
    cuerpo: bytes
    version: int = VERSION
    banderas: int = 0

    def a_bytes(self, clave: bytes) -> bytes:
        cuerpo = self.cuerpo if self.banderas & SIN_CIFRAR else ofuscar(self.cuerpo, self.id_sesion, clave,
                                                                        self.version, self.secuencia)
        return CABECERA.pack(self.version, self.tipo, self.secuencia, self.banderas, self.id_sesion, len(cuerpo)) + cuerpo


def leer_cabecera(b: bytes) -> tuple[int, int, int, int, int, int]:
    return CABECERA.unpack(b)


def de_bytes(cabecera: bytes, cuerpo: bytes, clave: bytes) -> Mensaje:
    version, tipo, sec, banderas, sesion, _ = CABECERA.unpack(cabecera)
    if version >> 4 != 0xC:
        raise ErrorTacacs(f"versión mayor desconocida: {version:#x}")
    claro = cuerpo if banderas & SIN_CIFRAR else ofuscar(cuerpo, sesion, clave, version, sec)
    return Mensaje(tipo, sec, sesion, claro, version, banderas)


# ------------------------------------------------------------------ cuerpos
def _comprobar(condicion: bool) -> None:
    """Los largos del cuerpo deben cuadrar. Si no, casi siempre es otra clave (el XOR dio basura)."""
    if not condicion:
        raise ErrorTacacs("cuerpo ilegible: los largos no cuadran (¿la clave es otra?)")


def authen_start(usuario: str, clave: str, puerto: str, origen: str) -> bytes:
    """START de autenticación PAP: acción, privilegio, tipo, servicio, largos y datos (la contraseña)."""
    u, p, r, d = usuario.encode(), puerto.encode(), origen.encode(), clave.encode()
    return struct.pack("!BBBBBBBB", LOGIN, 1, TIPO_PAP, SERVICIO_LOGIN, len(u), len(p), len(r), len(d)) + u + p + r + d


def leer_authen_start(c: bytes) -> dict:
    accion, priv, tipo, servicio, lu, lp, lr, ld = struct.unpack("!BBBBBBBB", c[:8])
    _comprobar(8 + lu + lp + lr + ld == len(c) and accion in (1, 2, 4) and 1 <= tipo <= 6)
    i = 8
    campos = []
    for largo in (lu, lp, lr, ld):
        campos.append(c[i:i + largo].decode("utf-8", "replace"))
        i += largo
    return {"accion": accion, "privilegio": priv, "tipo": tipo, "servicio": servicio,
            "usuario": campos[0], "puerto": campos[1], "origen": campos[2], "datos": campos[3]}


def authen_reply(estado: int, mensaje: str = "") -> bytes:
    m = mensaje.encode()
    return struct.pack("!BBHH", estado, 0, len(m), 0) + m


def leer_authen_reply(c: bytes) -> tuple[int, str]:
    estado, _, lm, ld = struct.unpack("!BBHH", c[:6])
    _comprobar(6 + lm + ld == len(c) and estado in NOMBRE_ESTADO_AUTHEN)
    return estado, c[6:6 + lm].decode("utf-8", "replace")


def _pedido_con_argumentos(primero: bytes, usuario: str, puerto: str, origen: str, args: list[str]) -> bytes:
    u, p, r = usuario.encode(), puerto.encode(), origen.encode()
    a = [x.encode() for x in args]
    return (primero + struct.pack("!BBBB", len(u), len(p), len(r), len(a)) + bytes(len(x) for x in a)
            + u + p + r + b"".join(a))


def _leer_pedido_con_argumentos(c: bytes, inicio: int) -> dict:
    lu, lp, lr, n = struct.unpack("!BBBB", c[inicio:inicio + 4])
    largos = list(c[inicio + 4:inicio + 4 + n])
    _comprobar(inicio + 4 + n + lu + lp + lr + sum(largos) == len(c))
    i = inicio + 4 + n
    textos = []
    for largo in (lu, lp, lr, *largos):
        textos.append(c[i:i + largo].decode("utf-8", "replace"))
        i += largo
    return {"usuario": textos[0], "puerto": textos[1], "origen": textos[2], "args": textos[3:]}


def author_request(usuario: str, puerto: str, origen: str, args: list[str]) -> bytes:
    """REQUEST de autorización: método, privilegio, tipo, servicio y los argumentos («cmd=show»...)."""
    return _pedido_con_argumentos(struct.pack("!BBBB", METODO_TACACSPLUS, 1, TIPO_PAP, SERVICIO_LOGIN),
                                  usuario, puerto, origen, args)


def leer_author_request(c: bytes) -> dict:
    return _leer_pedido_con_argumentos(c, 4)


def author_response(estado: int, mensaje: str = "", args: list[str] = ()) -> bytes:
    m = mensaje.encode()
    a = [x.encode() for x in args]
    return struct.pack("!BBHH", estado, len(a), len(m), 0) + bytes(len(x) for x in a) + m + b"".join(a)


def leer_author_response(c: bytes) -> tuple[int, str, list[str]]:
    estado, n, lm, ld = struct.unpack("!BBHH", c[:6])
    largos = list(c[6:6 + n])
    _comprobar(6 + n + lm + ld + sum(largos) == len(c) and estado in NOMBRE_ESTADO_AUTHOR)
    i = 6 + n
    mensaje = c[i:i + lm].decode("utf-8", "replace")
    i += lm + ld
    args = []
    for largo in largos:
        args.append(c[i:i + largo].decode("utf-8", "replace"))
        i += largo
    return estado, mensaje, args


def acct_request(banderas: int, usuario: str, puerto: str, origen: str, args: list[str]) -> bytes:
    return _pedido_con_argumentos(struct.pack("!BBBBB", banderas, METODO_TACACSPLUS, 1, TIPO_PAP, SERVICIO_LOGIN),
                                  usuario, puerto, origen, args)


def leer_acct_request(c: bytes) -> dict:
    d = _leer_pedido_con_argumentos(c, 5)
    d["banderas"] = c[0]
    return d


def acct_reply(estado: int, mensaje: str = "") -> bytes:
    m = mensaje.encode()
    return struct.pack("!HHB", len(m), 0, estado) + m


def leer_acct_reply(c: bytes) -> tuple[int, str]:
    lm, ld, estado = struct.unpack("!HHB", c[:5])
    _comprobar(5 + lm + ld == len(c) and estado in (ACCT_SUCCESS, ACCT_ERROR))
    return estado, c[5:5 + lm].decode("utf-8", "replace")


def comando_de_args(args: list[str]) -> str:
    """«cmd=show» + «cmd-arg=ip» + «cmd-arg=route» -> «show ip route»."""
    partes = [a.split("=", 1)[1] for a in args if a.startswith("cmd=")]
    partes += [a.split("=", 1)[1] for a in args if a.startswith("cmd-arg=") and a != "cmd-arg=<cr>"]
    return " ".join(partes)


def args_de_comando(comando: str) -> list[str]:
    palabras = comando.split()
    return ["service=shell", f"cmd={palabras[0]}"] + [f"cmd-arg={p}" for p in palabras[1:]] + ["cmd-arg=<cr>"]
