"""Capítulo 02: desafío y respuesta, la caída de MS-CHAPv2 y el dilema del almacén.

    python -m cap02.solucion
"""
from __future__ import annotations

import os
import time
from pathlib import Path

from radius import chap
from radius import radclient as rc
from radius.laboratorio import Laboratorio, titulo

PALABRAS = Path(__file__).resolve().parent.parent / "radius" / "datos" / "palabras.txt"


def palabras() -> list[str]:
    return [l.strip() for l in PALABRAS.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def main():
    titulo("1. CHAP: la contraseña no viaja, pero lo que viaja se puede atacar")
    for clave in ("wifi2026", "G7#qv!92kLz@pW4m"):
        desafio, ident = os.urandom(16), 1
        valor = chap.chap_password(ident, clave, desafio)
        print(f"\nContraseña «{clave}»\n  desafío  {desafio.hex()}\n  respuesta {valor[1:].hex()}  (MD5 de id + contraseña + desafío)")
        inicio = time.perf_counter()
        hallada = chap.atacar_chap_con_diccionario(valor, desafio, palabras())
        print(f"  espía con un diccionario de {len(palabras())} palabras: "
              f"{'¡la encontró! «' + hallada + '»' if hallada else 'no la encontró'} en {(time.perf_counter() - inicio) * 1000:.1f} ms")

    titulo("2. MS-CHAPv2: tres bloques DES y el tercero casi vacío")
    desafio_srv, desafio_par = os.urandom(16), os.urandom(16)
    usuario, clave = "beatriz", "verano2026"
    nt = chap.respuesta_nt(desafio_srv, desafio_par, usuario, clave)
    h = chap.hash_nt(clave)
    print(f"Hash NT de la víctima (secreto):  {h.hex()}")
    print(f"Respuesta NT capturada (24 B):    {nt.hex()}  = 3 bloques DES de 8 bytes")
    d8 = chap.hash_del_desafio(desafio_par, desafio_srv, usuario)
    inicio = time.perf_counter()
    ultimos = chap.recuperar_ultimos_dos_bytes(d8, nt)
    print(f"Tercer bloque: clave = 2 bytes del hash + 5 ceros -> probadas las 65.536 combinaciones en "
          f"{time.perf_counter() - inicio:.2f} s: últimos bytes {ultimos.hex()} (coinciden: {ultimos == h[14:]})")
    print("Los otros dos bloques son claves DES de 56 bits cada una: romper MS-CHAPv2 cuesta lo mismo que romper\n"
          "UNA clave DES (2^56), algo que se alquila en la nube desde 2012. Con una contraseña débil, ni eso:")
    inicio = time.perf_counter()
    hallada = chap.atacar_mschapv2_con_diccionario(desafio_srv, desafio_par, usuario, nt, palabras())
    print(f"  diccionario: «{hallada}» en {time.perf_counter() - inicio:.2f} s")

    titulo("3. El dilema del almacén: cómo se guarda decide qué métodos funcionan")
    usuarias = [("graciela", "graciela-lab-2026", "en claro"), ("beatriz", "beatriz-lab-2026", "hash NT"),
                ("irene", "irene-lab-2026", "PBKDF2")]
    with Laboratorio() as lab:
        _, pa, _ = lab.servidor(silencio=True)
        print(f"{'usuaria':<10} {'guarda':<10} {'PAP':<16} {'CHAP':<16} {'MS-CHAPv2':<16}")
        for u, c, como in usuarias:
            fila = []
            for metodo in ("pap", "chap", "mschapv2"):
                r, _ = rc.autenticar(u, c, metodo, puerto=pa)
                fila.append("acepta" if r.codigo == 2 else "no se puede")
            print(f"{u:<10} {como:<10} {fila[0]:<16} {fila[1]:<16} {fila[2]:<16}")
    print("\nCon la contraseña en claro funciona todo (y un robo la entrega tal cual). Con el hash NT funciona\n"
          "MS-CHAPv2, pero ese hash sirve para entrar como la persona. Con PBKDF2 solo PAP (o EAP-TTLS con PAP\n"
          "adentro): el servidor recibe la contraseña, la pasa por el hash lento y compara.")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    main()
