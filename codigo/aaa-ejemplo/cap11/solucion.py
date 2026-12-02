"""Capítulo 11: viajar con tu identidad por una federación (eduroam y OpenRoaming, simplificados).

    python -m cap11.solucion

La cadena: AP-PLAZA-1 -> proxy-plaza (Fibra Ejemplo) -> proxy-federacion -> radius-universidad.
En la vida real los saltos entre organizaciones van por RadSec (TLS) y se descubren por DNS;
aquí van por UDP en 127.0.0.1 con secretos de laboratorio.
"""
from __future__ import annotations

from radius import radclient as rc
from radius.laboratorio import Laboratorio, titulo
from radius.sede import DATOS

PERSONAS = [("estudiante-01@universidad.example", "estudiante-lab-2026", "una estudiante de visita en la plaza"),
            ("graciela@fibraejemplo.example", "graciela-lab-2026", "una persona de Fibra Ejemplo en la plaza"),
            ("alguien@desconocida.example", "x", "un dominio que nadie reclama")]


def main():
    with Laboratorio() as lab:
        aaa1, pa, _ = lab.servidor(silencio=True, contabilidad=False)
        uni, pu, _ = lab.servidor(DATOS / "universidad.toml", silencio=True, contabilidad=False)
        vistos = []
        decidir = uni.decidir

        def espia(p, cliente):  # lo que le llega a la universidad
            vistos.append((p.obtener("User-Name"), p.obtener("Operator-Name"), len(p.crudos("Proxy-State")), cliente.nombre))
            return decidir(p, cliente)
        uni.decidir = espia
        fed, pf = lab.proxy(DATOS / "realms-federacion.toml", puertos={"radius-universidad": pu}, silencio=True)
        plaza, pp = lab.proxy(DATOS / "realms-plaza.toml", puertos={"aaa-1": pa, "proxy-federacion": pf},
                              operador="1fibraejemplo.example", silencio=True)

        for usuario, clave, texto in PERSONAS:
            titulo(f"{texto}: {usuario}")
            antes_plaza, antes_fed = len(plaza.eventos), len(fed.eventos)
            r, ms = rc.autenticar(usuario, clave, nas="AP-PLAZA-1", puerto=pp,
                                  extra=[("Chargeable-User-Identity", b"\x00")])  # «dime un seudónimo para cobrar»
            for e in plaza.eventos[antes_plaza:]:
                print(f"  [proxy-plaza]      {e}")
            for e in fed.eventos[antes_fed:]:
                print(f"  [proxy-federacion] {e}")
            print(f"  Resultado en el punto de acceso: {r.nombre_codigo} en {ms:.1f} ms")
            cui = r.obtener("Chargeable-User-Identity")
            if cui and cui != b"\x00":
                print(f"  Chargeable-User-Identity: {cui.decode()} (el mismo en cada visita; no dice quién es)")
            if r.obtener("Reply-Message"):
                print(f"  Reply-Message: {r.obtener('Reply-Message')}")

        titulo("Lo que vio el servidor de la universidad")
        for usuario, operador, proxies, cliente in vistos:
            print(f"  {usuario}: llegó desde el cliente «{cliente}», con Operator-Name «{operador}» "
                  f"(lugar visitado) y {proxies} Proxy-State (uno por proxy en el camino)")
        print("\nFibra Ejemplo nunca vio la contraseña de la estudiante en un lugar que no fuera la memoria de su proxy,\n"
              "y la universidad no supo nada de la plaza más allá de Operator-Name. Cada uno autentica a los suyos.")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    main()
