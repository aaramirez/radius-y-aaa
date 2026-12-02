"""Mensajes Diameter (RFC 6733) y los AVP del cobro en línea (RFC 4006), para leerlos (capítulo 13).

La cabecera, 20 bytes:

    versión (1) = 1 | largo del mensaje (3) | banderas (1): R pedido, P se puede reenviar, E error
    código de comando (3) | id de aplicación (4) | Hop-by-Hop (4) | End-to-End (4)

Cada AVP (el «atributo» de Diameter, pero con 4 bytes de código y anidable):

    código (4) | banderas (1): V trae fabricante, M obligatorio | largo (3) | [fabricante (4)] | datos
    y relleno hasta múltiplo de 4.

A diferencia de RADIUS, Diameter va sobre TCP o SCTP entre pares que se presentan (CER/CEA),
se vigilan (DWR/DWA) y pueden pedirse cosas en las dos direcciones.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass, field

BANDERA_R, BANDERA_P, BANDERA_E = 0x80, 0x40, 0x20
AVP_V, AVP_M = 0x80, 0x40

# Comandos
CE, DW, DP, CC = 257, 280, 282, 272
NOMBRE_COMANDO = {257: ("CER", "CEA"), 280: ("DWR", "DWA"), 282: ("DPR", "DPA"), 272: ("CCR", "CCA")}
APP_BASE, APP_CREDIT_CONTROL = 0, 4   # Gy usa la aplicación Credit-Control (4)

# AVP: código -> (nombre, tipo). Tipos: utf8, id (DiameterIdentity), u32, u64, enum, grupo, direccion
AVP = {
    257: ("Host-IP-Address", "direccion"), 258: ("Auth-Application-Id", "u32"), 263: ("Session-Id", "utf8"),
    264: ("Origin-Host", "id"), 266: ("Vendor-Id", "u32"), 268: ("Result-Code", "u32"), 269: ("Product-Name", "utf8"),
    278: ("Origin-State-Id", "u32"), 283: ("Destination-Realm", "id"), 293: ("Destination-Host", "id"),
    295: ("Termination-Cause", "enum"), 296: ("Origin-Realm", "id"),
    415: ("CC-Request-Number", "u32"), 416: ("CC-Request-Type", "enum"), 421: ("CC-Total-Octets", "u64"),
    430: ("Final-Unit-Indication", "grupo"), 431: ("Granted-Service-Unit", "grupo"), 432: ("Rating-Group", "u32"),
    437: ("Requested-Service-Unit", "grupo"), 443: ("Subscription-Id", "grupo"), 444: ("Subscription-Id-Data", "utf8"),
    446: ("Used-Service-Unit", "grupo"), 448: ("Validity-Time", "u32"), 449: ("Final-Unit-Action", "enum"),
    450: ("Subscription-Id-Type", "enum"), 456: ("Multiple-Services-Credit-Control", "grupo"),
    461: ("Service-Context-Id", "utf8"),
}
POR_NOMBRE = {nombre: (codigo, tipo) for codigo, (nombre, tipo) in AVP.items()}
ENUMS = {
    "CC-Request-Type": {1: "INITIAL_REQUEST", 2: "UPDATE_REQUEST", 3: "TERMINATION_REQUEST", 4: "EVENT_REQUEST"},
    "Final-Unit-Action": {0: "TERMINATE", 1: "REDIRECT", 2: "RESTRICT_ACCESS"},
    "Subscription-Id-Type": {0: "END_USER_E164", 1: "END_USER_IMSI"},
    "Termination-Cause": {1: "DIAMETER_LOGOUT", 4: "DIAMETER_ADMINISTRATIVE"},
}
RESULTADOS = {2001: "DIAMETER_SUCCESS", 4010: "DIAMETER_END_USER_SERVICE_DENIED",
              4012: "DIAMETER_CREDIT_LIMIT_REACHED", 5030: "DIAMETER_USER_UNKNOWN"}


@dataclass
class Mensaje:
    comando: int
    pedido: bool
    aplicacion: int
    hop: int
    e2e: int
    avps: list[tuple[str, object]] = field(default_factory=list)  # [(nombre, valor)]; un grupo es una lista
    banderas_extra: int = 0

    @property
    def nombre(self) -> str:
        par = NOMBRE_COMANDO.get(self.comando, (str(self.comando), str(self.comando)))
        return par[0] if self.pedido else par[1]

    def obtener(self, nombre, defecto=None):
        for n, v in self.avps:
            if n == nombre:
                return v
        return defecto

    def a_bytes(self) -> bytes:
        cuerpo = b"".join(codificar_avp(n, v) for n, v in self.avps)
        banderas = (BANDERA_R if self.pedido else 0) | BANDERA_P | self.banderas_extra
        largo = 20 + len(cuerpo)
        return (struct.pack("!B", 1) + largo.to_bytes(3, "big") + struct.pack("!B", banderas)
                + self.comando.to_bytes(3, "big") + struct.pack("!III", self.aplicacion, self.hop, self.e2e) + cuerpo)

    @classmethod
    def de_bytes(cls, b: bytes) -> "Mensaje":
        version = b[0]
        if version != 1:
            raise ValueError(f"versión de Diameter desconocida: {version}")
        largo = int.from_bytes(b[1:4], "big")
        banderas = b[4]
        comando = int.from_bytes(b[5:8], "big")
        aplicacion, hop, e2e = struct.unpack("!III", b[8:20])
        return cls(comando, bool(banderas & BANDERA_R), aplicacion, hop, e2e, leer_avps(b[20:largo]),
                   banderas & ~(BANDERA_R | BANDERA_P))

    def describir(self, sangria: str = "  ") -> str:
        lineas = [f"{self.nombre} ({'pedido' if self.pedido else 'respuesta'}, aplicación {self.aplicacion}, "
                  f"Hop-by-Hop {self.hop:#010x}, {len(self.a_bytes())} bytes)"]
        lineas += _describir_avps(self.avps, sangria)
        return "\n".join(lineas)


def _describir_avps(avps, sangria):
    salida = []
    for n, v in avps:
        if isinstance(v, list):
            salida.append(f"{sangria}{n}:")
            salida += _describir_avps(v, sangria + "  ")
        else:
            texto = v
            if n in ENUMS:
                texto = f"{ENUMS[n].get(v, v)} ({v})"
            elif n == "Result-Code":
                texto = f"{v} {RESULTADOS.get(v, '')}"
            elif n == "CC-Total-Octets":
                texto = f"{v:,} bytes ({v / 1_000_000:.1f} MB)"
            salida.append(f"{sangria}{n} = {texto}")
    return salida


def codificar_avp(nombre: str, valor) -> bytes:
    codigo, tipo = POR_NOMBRE[nombre]
    if tipo == "grupo":
        datos = b"".join(codificar_avp(n, v) for n, v in valor)
    elif tipo in ("utf8", "id"):
        datos = str(valor).encode("utf-8")
    elif tipo in ("u32", "enum"):
        datos = struct.pack("!I", valor)
    elif tipo == "u64":
        datos = struct.pack("!Q", valor)
    elif tipo == "direccion":
        datos = struct.pack("!H", 1) + bytes(int(x) for x in str(valor).split("."))  # familia 1 = IPv4
    else:
        raise ValueError(tipo)
    largo = 8 + len(datos)
    return struct.pack("!IB", codigo, AVP_M) + largo.to_bytes(3, "big") + datos + bytes(-largo % 4)


def leer_avps(b: bytes) -> list[tuple[str, object]]:
    salida, i = [], 0
    while i + 8 <= len(b):
        codigo, banderas = struct.unpack("!IB", b[i:i + 5])
        largo = int.from_bytes(b[i + 5:i + 8], "big")
        inicio = i + (12 if banderas & AVP_V else 8)
        datos = b[inicio:i + largo]
        nombre, tipo = AVP.get(codigo, (f"AVP-{codigo}", "octetos"))
        if tipo == "grupo":
            valor = leer_avps(datos)
        elif tipo in ("utf8", "id"):
            valor = datos.decode("utf-8", "replace")
        elif tipo in ("u32", "enum"):
            valor = struct.unpack("!I", datos)[0]
        elif tipo == "u64":
            valor = struct.unpack("!Q", datos)[0]
        elif tipo == "direccion":
            valor = ".".join(str(x) for x in datos[2:])
        else:
            valor = datos
        salida.append((nombre, valor))
        i += largo + (-largo % 4)
    return salida
