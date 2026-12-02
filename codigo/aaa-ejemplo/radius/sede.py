"""Los datos y las políticas de un servidor AAA: clientes, usuarios, grupos y qué recibe cada uno.

Lee un archivo TOML (radius/datos/sede.toml para aaa-1) y responde dos preguntas:

- ¿Quién es? `usuario(nombre)` encuentra al usuario (sin el dominio propio; las MAC se normalizan).
- ¿Qué le toca? `politica(...)` arma la lista de atributos de la respuesta según el grupo,
  la puerta por la que entra (wifi, switch, vpn...), el SSID y la hora (capítulo 04).

La comprobación de la contraseña (PAP, CHAP, MS-CHAPv2, TOTP) está en servidor.py.
"""
from __future__ import annotations

import hashlib
import hmac
import re
import tomllib
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

DATOS = Path(__file__).resolve().parent / "datos"
SEDE = DATOS / "sede.toml"


@dataclass
class Cliente:
    nombre: str
    tipo: str
    nas_ip: str
    secreto: bytes


@dataclass
class Usuario:
    usuario: str
    nombre: str
    grupo: str
    clave: str | None = None     # en claro
    nt_hash: str | None = None   # hash NT (hex)
    pbkdf2: str | None = None    # pbkdf2_sha256$iteraciones$sal$hash
    totp: str | None = None      # semilla TOTP en base32

    def metodos_posibles(self) -> list[str]:
        """Con lo que el servidor guarda, ¿qué métodos puede verificar? (capítulo 02)"""
        if self.clave is not None:
            return ["PAP", "CHAP", "MS-CHAPv2"]
        if self.nt_hash is not None:
            return ["PAP", "MS-CHAPv2"]
        return ["PAP"]

    def clave_pap_correcta(self, intento: str) -> bool:
        """PAP: el servidor recibe la contraseña y la compara con lo que tenga guardado."""
        if self.clave is not None:
            return hmac.compare_digest(self.clave.encode(), intento.encode())
        if self.nt_hash is not None:
            from .chap import hash_nt
            return hmac.compare_digest(hash_nt(intento).hex(), self.nt_hash.lower())
        if self.pbkdf2 is not None:
            _, iteraciones, sal, esperado = self.pbkdf2.split("$")
            calculado = hashlib.pbkdf2_hmac("sha256", intento.encode(), bytes.fromhex(sal), int(iteraciones))
            return hmac.compare_digest(calculado.hex(), esperado)
        return False


@dataclass
class Decision:
    """Lo que decidió el servidor: aceptar o no, con qué atributos y por qué (para el registro)."""
    aceptar: bool = False
    motivo: str = ""
    atributos: list[tuple[str, object]] = field(default_factory=list)
    etapas: list[str] = field(default_factory=list)

    def etapa(self, nombre: str, texto: str) -> None:
        self.etapas.append(f"[{nombre}] {texto}")

    def rechazar(self, motivo: str) -> "Decision":
        self.aceptar, self.motivo = False, motivo
        return self


def normalizar_mac(texto: str) -> str | None:
    """'A0:B1:C2:D3:E4:F5', 'a0b1.c2d3.e4f5' o 'a0-b1-...' -> 'a0-b1-c2-d3-e4-f5' (o None)."""
    hexa = re.sub(r"[^0-9a-fA-F]", "", texto)
    if len(hexa) != 12 or len(re.sub(r"[0-9a-fA-F:.\-]", "", texto)):
        return None
    return "-".join(hexa[i:i + 2] for i in range(0, 12, 2)).lower()


class Sede:
    def __init__(self, ruta: str | Path = SEDE):
        self.ruta = Path(ruta)
        datos = tomllib.loads(self.ruta.read_text(encoding="utf-8"))
        self.nombre = datos["servidor"]["nombre"]
        self.dominio = datos["servidor"]["dominio"]
        self.clave_cui = datos["servidor"].get("clave_cui", "").encode()
        self.clientes = {n: Cliente(n, c["tipo"], c.get("nas_ip", ""), c["secreto"].encode())
                         for n, c in datos.get("clientes", {}).items()}
        self.grupos: dict[str, dict] = datos.get("grupos", {})
        self.usuarios = {u: Usuario(u, **d) for u, d in datos.get("usuarios", {}).items()}

    # ---------------------------------------------------------------- authorize
    def separar_realm(self, nombre: str) -> tuple[str, str | None]:
        """'graciela@fibraejemplo.example' -> ('graciela', 'fibraejemplo.example')."""
        if "@" in nombre:
            usuario, realm = nombre.rsplit("@", 1)
            return usuario, realm.lower()
        return nombre, None

    def usuario(self, nombre: str) -> tuple[Usuario | None, str]:
        """Busca al usuario. Devuelve (usuario o None, motivo si no está)."""
        local, realm = self.separar_realm(nombre.strip())
        if realm is not None and realm != self.dominio:
            return None, f"el dominio «{realm}» no es de este servidor ({self.dominio})"
        mac = normalizar_mac(local)
        clave = mac if mac else local.lower()
        u = self.usuarios.get(clave)
        return (u, "") if u else (None, f"no existe el usuario «{local}»")

    def grupo(self, u: Usuario) -> dict:
        return self.grupos.get(u.grupo, {})

    # ---------------------------------------------------------------- post-auth: la política
    def politica(self, u: Usuario, cliente: Cliente | None, ssid: str | None = None,
                 perfil_equipo: str | None = None, perfilado: bool = False, ahora: datetime | None = None,
                 es_mab: bool = False) -> Decision:
        """Los atributos de la respuesta para un usuario YA autenticado.

        La misma persona recibe cosas distintas según la puerta (wifi, switch, vpn...),
        el SSID, la hora y lo que el switch vio del equipo (perfilado).
        """
        d = Decision()
        g = self.grupo(u)
        tipo = cliente.tipo if cliente else "remoto"
        ahora = ahora or datetime.now()
        d.etapa("post-auth", f"grupo {u.grupo}, puerta {tipo}" + (f", SSID {ssid}" if ssid else ""))

        if g.get("mab") and not es_mab:
            return d.rechazar("las cuentas MAB solo entran por su dirección MAC desde un switch")
        if es_mab and not g.get("mab"):
            return d.rechazar("una MAC que no está registrada como equipo MAB")

        if "horario" in g:
            desde, hasta = g["horario"]
            if not desde <= ahora.hour < hasta:
                return d.rechazar(f"el grupo {u.grupo} solo entra de {desde}:00 a {hasta}:00")

        if tipo in ("wifi", "switch", "pruebas"):
            if tipo == "wifi" and ssid:
                ssid_permitido = g.get("ssid", "FibraEjemplo-Sede")
                if ssid != ssid_permitido:
                    return d.rechazar(f"el grupo {u.grupo} no entra por el SSID «{ssid}» (le toca «{ssid_permitido}»)")
            if tipo != "switch" and g.get("mab"):
                return d.rechazar("los equipos MAB solo entran por el switch")
            vlan = g.get("vlan")
            if es_mab and perfilado and g.get("perfil") and perfil_equipo != g["perfil"]:
                d.etapa("post-auth", f"perfilado: se esperaba «{g['perfil']}» y el switch vio «{perfil_equipo}»: cuarentena")
                vlan = self.grupos.get("cuarentena", {}).get("vlan", 999)
                d.motivo = "MAC conocida, pero el equipo no parece lo que dice ser"
            self._vlan(d, vlan)
            filtro = g.get("filtro") if vlan == g.get("vlan") else self.grupos.get("cuarentena", {}).get("filtro")
            if filtro:
                d.atributos.append(("Filter-Id", filtro))
            d.atributos.append(("Session-Timeout", g.get("sesion", 28800)))
            d.atributos.append(("Acct-Interim-Interval", 300))
            if g.get("perfil_wifi"):
                d.atributos.append(("W-Perfil-Wifi", g["perfil_wifi"]))
            if g.get("ancho_banda_kbps"):
                d.atributos.append(("W-Ancho-Banda-Kbps", g["ancho_banda_kbps"]))
        elif tipo == "vpn":
            if not g.get("vpn"):
                return d.rechazar(f"el grupo {u.grupo} no tiene acceso a la VPN")
            d.atributos += [("Framed-Pool", f"vpn-{u.grupo}"), ("Filter-Id", g.get("filtro_vpn", g.get("filtro", ""))),
                            ("Session-Timeout", 36000), ("Acct-Interim-Interval", 600)]
        elif tipo == "equipo":
            if not g.get("rol_admin"):
                return d.rechazar(f"el grupo {u.grupo} no administra equipos")
            d.atributos += [("Service-Type", "Administrative-User"), ("W-Rol-Admin", g["rol_admin"])]
        elif tipo == "wifi-publico":
            d.atributos += [("Session-Timeout", 3600), ("W-Ancho-Banda-Kbps", 20000)]
        else:  # remoto: el pedido vino de otra red por un proxy; esa red decide su VLAN
            d.atributos.append(("Session-Timeout", 3600))
        d.atributos.append(("Class", f"{self.nombre};grupo={u.grupo};usuario={u.usuario}"))
        d.aceptar = True
        d.motivo = d.motivo or "ok"
        return d

    @staticmethod
    def _vlan(d: Decision, vlan) -> None:
        """La VLAN dinámica de RFC 3580: siempre los tres atributos juntos."""
        if vlan is None:
            return
        d.atributos += [("Tunnel-Type", "VLAN"), ("Tunnel-Medium-Type", "IEEE-802"),
                        ("Tunnel-Private-Group-Id", str(vlan))]

    def cui(self, u: Usuario) -> bytes:
        """Chargeable-User-Identity (RFC 4372): un seudónimo estable que no revela al usuario."""
        return hmac.new(self.clave_cui, f"{u.usuario}@{self.dominio}".encode(), hashlib.sha256).hexdigest()[:24].encode()
