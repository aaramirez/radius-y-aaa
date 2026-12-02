"""El directorio de la sede, en LDAP de SOLO LECTURA y simulado con ldap3 (capítulo 14).

Graciela administra el directorio de Fibra Ejemplo. El servidor AAA no guarda las
contraseñas: le pregunta al directorio dos cosas, como hace FreeRADIUS con su módulo ldap:

1. ¿Es quien dice?   un «bind» con el DN de la persona y la contraseña que escribió;
2. ¿A qué grupo pertenece?  una búsqueda de los grupos que la tienen como «member».

Aquí el directorio vive dentro del programa (ldap3 en modo MOCK_SYNC): mismas operaciones
LDAP, sin servidor. Las contraseñas son de LABORATORIO.

    python -m directorio.ldap_local                # lista personas, grupos y permisos
    python -m directorio.ldap_local --publico      # intenta el directorio público de pruebas (solo lectura)

El directorio público de pruebas ldap.forumsys.com (dc=example,dc=com) no respondió al
preparar el curso (2026-12-01): el puerto 389 sin respuesta y el 636 cortando el TLS.
Si tu red lo alcanza, --publico hace un bind de solo lectura y una búsqueda; si no, usa el local.
"""
from __future__ import annotations

import argparse

from ldap3 import MOCK_SYNC, Connection, Server
from ldap3.utils.conv import escape_filter_chars

BASE = "dc=fibraejemplo,dc=example"
PERSONAS = f"ou=personas,{BASE}"
GRUPOS = f"ou=grupos,{BASE}"
LECTOR = f"cn=lector-aaa,{BASE}"       # la cuenta de servicio del servidor AAA: solo lee
CLAVE_LECTOR = "lab-lector-aaa"

# Las personas y sus contraseñas de laboratorio (las mismas que radius/datos/sede.toml)
DIRECTORIO = {
    "graciela": ("Graciela", "graciela-lab-2026", "ti"),
    "irene": ("Irene", "irene-lab-2026", "seguridad"),
    "mariela": ("Mariela", "mariela-lab-2026", "finanzas"),
    "andres": ("Andrés", "andres-lab-2026", "ventas"),
    "rodrigo": ("Rodrigo", "rodrigo-lab-2026", "noc"),
    "daniela": ("Daniela", "daniela-lab-2026", "noc"),
    "beatriz": ("Beatriz", "beatriz-lab-2026", "noc"),
    "jorge": ("Jorge", "jorge-lab-2026", "tecnicos"),
    "marta": ("Marta", "marta-lab-2026", "tecnicos"),
    "raul": ("Raúl", "raul-lab-2026", "tecnicos"),
}

# De los grupos del directorio a los permisos en cada puerta (lo que traduce el servidor AAA)
PERMISOS = {
    "ti": {"vlan": 130, "vpn": "vpn-ti", "tacacs": "jefa"},
    "seguridad": {"vlan": 130, "vpn": "vpn-seguridad", "tacacs": "operador"},
    "noc": {"vlan": 120, "vpn": "vpn-noc", "tacacs": "operador"},
    "finanzas": {"vlan": 110, "vpn": None, "tacacs": None},
    "ventas": {"vlan": 110, "vpn": None, "tacacs": None},
    "tecnicos": {"vlan": 110, "vpn": "vpn-tecnicos", "tacacs": "tecnico"},
}


class DirectorioLocal:
    """El directorio simulado. `autenticar` y `grupo` son lo que usa radius.servidor --directorio."""

    def __init__(self, personas: dict | None = None):
        self.servidor = Server("ldap-sede-simulado")
        self.admin = Connection(self.servidor, user=f"cn=admin,{BASE}", password="lab-admin", client_strategy=MOCK_SYNC)
        s = self.admin.strategy
        s.add_entry(f"cn=admin,{BASE}", {"objectClass": "person", "userPassword": "lab-admin"})
        s.add_entry(LECTOR, {"objectClass": "person", "userPassword": CLAVE_LECTOR})
        s.add_entry(PERSONAS, {"objectClass": "organizationalUnit"})
        s.add_entry(GRUPOS, {"objectClass": "organizationalUnit"})
        self.admin.bind()
        for uid, (nombre, clave, grupo) in (personas or DIRECTORIO).items():
            self.agregar_persona(uid, nombre, clave)
        for grupo in PERMISOS:
            miembros = [self.dn(u) for u, (_, _, g) in (personas or DIRECTORIO).items() if g == grupo]
            s.add_entry(f"cn={grupo},{GRUPOS}", {"objectClass": "groupOfNames", "cn": grupo, "member": miembros or [""]})

    @staticmethod
    def dn(uid: str) -> str:
        return f"uid={uid},{PERSONAS}"

    def agregar_persona(self, uid: str, nombre: str, clave: str) -> None:
        self.admin.strategy.add_entry(self.dn(uid), {"objectClass": ["inetOrgPerson"], "uid": uid, "cn": nombre,
                                                     "sn": nombre, "userPassword": clave,
                                                     "mail": f"{uid}@fibraejemplo.example"})

    def mover(self, uid: str, grupo_nuevo: str) -> None:
        """Lo hace Graciela (con la cuenta de administración): saca a la persona de su grupo y la pone en otro."""
        from ldap3 import MODIFY_ADD, MODIFY_DELETE
        actual = self.grupo(uid)
        if actual:
            self.admin.modify(f"cn={actual},{GRUPOS}", {"member": [(MODIFY_DELETE, [self.dn(uid)])]})
        self.admin.modify(f"cn={grupo_nuevo},{GRUPOS}", {"member": [(MODIFY_ADD, [self.dn(uid)])]})

    # ------------------------------------------------------------ lo que pregunta el servidor AAA
    def autenticar(self, uid: str, clave: str) -> bool:
        """El bind: el directorio comprueba la contraseña; el servidor AAA nunca la ve guardada."""
        if not clave:
            return False  # un bind con contraseña vacía es «anónimo» y no prueba nada
        c = Connection(self.servidor, user=self.dn(uid), password=clave, client_strategy=MOCK_SYNC)
        return bool(c.bind())

    def grupo(self, uid: str) -> str | None:
        """La búsqueda: ¿en qué grupo está? (con la cuenta de servicio, de solo lectura)."""
        c = Connection(self.servidor, user=LECTOR, password=CLAVE_LECTOR, client_strategy=MOCK_SYNC)
        c.bind()
        c.search(GRUPOS, f"(member={escape_filter_chars(self.dn(uid))})", attributes=["cn"])
        grupos = [str(e.cn) for e in c.entries]
        return grupos[0] if grupos else None


def probar_publico() -> None:
    """Solo lectura contra el directorio público de pruebas de Forum Systems, si responde."""
    from ldap3 import Server as S
    try:
        s = S("ldap.forumsys.com", port=389, connect_timeout=8)
        c = Connection(s, "cn=read-only-admin,dc=example,dc=com", "password", auto_bind=True, receive_timeout=10)
        c.search("dc=example,dc=com", "(uid=einstein)", attributes=["cn", "mail"])
        print(c.entries)
        c.search("dc=example,dc=com", "(objectClass=groupOfUniqueNames)", attributes=["ou"])
        print("grupos:", [str(e.ou) for e in c.entries])
        print("bind de tesla con la contraseña de pruebas:", Connection(s, "uid=tesla,dc=example,dc=com", "password").bind())
    except Exception as e:
        print(f"El directorio público no respondió ({type(e).__name__}: {e}). Usa el directorio local.")


def principal(argv=None):
    ap = argparse.ArgumentParser(description="El directorio LDAP simulado de la sede (solo lectura).")
    ap.add_argument("--publico", action="store_true", help="intentar el directorio público ldap.forumsys.com")
    args = ap.parse_args(argv)
    if args.publico:
        probar_publico()
        return
    d = DirectorioLocal()
    print(f"Directorio simulado {BASE}\n")
    print(f"{'persona':<10} {'grupo':<10} {'VLAN':<5} {'VPN':<14} TACACS+")
    for uid in DIRECTORIO:
        g = d.grupo(uid)
        p = PERMISOS.get(g, {})
        print(f"{uid:<10} {g:<10} {p.get('vlan', '-')!s:<5} {p.get('vpn') or 'sin VPN':<14} {p.get('tacacs') or 'sin consola'}")
    print(f"\nbind de graciela con su contraseña: {d.autenticar('graciela', 'graciela-lab-2026')}")
    print(f"bind de graciela con otra:          {d.autenticar('graciela', 'mala')}")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    principal()
