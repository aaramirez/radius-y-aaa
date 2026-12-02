"""Capítulo 05: Message-Authenticator exigido, una respuesta falsificada y adivinar el secreto.

    python -m cap05.solucion

Todo pasa en tu computadora, contra el servidor de ejemplo y paquetes PROPIOS.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import string
import time

from radius import autenticador as A
from radius import radclient as rc
from radius.laboratorio import Laboratorio, titulo
from radius.paquete import ACCESS_ACCEPT, Paquete
from radius.red import SinRespuesta, enviar
from radius.sede import Sede

from cap02.solucion import palabras


def durar(anios: float) -> str:
    """Años en la unidad que se entienda: segundos, horas, días o años."""
    segundos = anios * 365 * 24 * 3600
    if segundos < 120:
        return f"{segundos:.0f} segundos"
    if segundos < 3600:
        return f"{segundos / 60:.0f} minutos"
    if segundos < 48 * 3600:
        return f"{segundos / 3600:.1f} horas"
    if anios < 2:
        return f"{segundos / 86400:.0f} días"
    return f"{anios:.2g} años"


def main():
    titulo("1. El servidor con y sin --exigir-ma")
    with Laboratorio() as lab:
        for exigir in (False, True):
            aaa1, pa, _ = lab.servidor(exigir_ma=exigir, silencio=True)
            print(f"\nServidor {'CON' if exigir else 'sin'} --exigir-ma:")
            for con_ma, secreto in ((True, None), (False, None), (True, b"otro-secreto")):
                texto = f"  pedido {'con' if con_ma else 'sin'} Message-Authenticator" + (", otro secreto" if secreto else "")
                try:
                    r, _ = rc.autenticar("graciela", "graciela-lab-2026", puerto=pa, con_ma=con_ma, secreto=secreto,
                                         espera=0.3, intentos=1)
                    print(f"{texto}: {r.nombre_codigo}")
                except SinRespuesta:
                    print(f"{texto}: SIN RESPUESTA (descartado en silencio)")
            print(f"  descartados por el servidor: {aaa1.contadores['descartados']}")

        titulo("2. Atacante en el camino: cambiar un Access-Reject por un Access-Accept")
        aaa1, pa, _ = lab.servidor(silencio=True)
        secreto = b"testing123"
        p = rc.nuevo_access_request("graciela", "radclient", "pruebas", "10.10.60.250")
        datos = A.armar_pedido(p, secreto, clave="clave-equivocada")
        rechazo, _ = enviar(datos, "127.0.0.1", pa)
        print(f"Respuesta verdadera: {Paquete.de_bytes(rechazo).nombre_codigo}")
        alterada = bytes([ACCESS_ACCEPT]) + rechazo[1:]
        print(f"a) el atacante solo cambia el código: {A.verificar_respuesta(alterada, p.autenticador, secreto)[1]}")
        # b) Blast-RADIUS: con una colisión de MD5 el atacante consigue un autenticador VÁLIDO para un Accept
        #    falso. Aquí la «colisión» es una TRAMPA del laboratorio: se calcula con el secreto.
        falso = Paquete(ACCESS_ACCEPT, p.identificador)
        falso.agregar("Reply-Message", "bienvenido (falso)")
        falso.autenticador = p.autenticador
        cuerpo = falso.a_bytes()
        firma = hashlib.md5(cuerpo + secreto).digest()   # lo que el atacante logra con la colisión
        forjado = cuerpo[:4] + firma + cuerpo[20:]       # pero NO puede calcular el HMAC (no tiene el secreto)
        for exigir in (False, True):
            ok, motivo = A.verificar_respuesta(forjado, p.autenticador, secreto, exigir_ma=exigir)
            print(f"b) Accept forjado con autenticador válido, cliente {'que EXIGE' if exigir else 'que no exige'} "
                  f"Message-Authenticator: {'LO ACEPTA' if ok else 'lo rechaza'} ({motivo})")

    titulo("3. Adivinar el secreto con un par pedido-respuesta capturado (propio)")
    lista = palabras()
    for secreto in ("testing123", "fibra2026", "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(22))):
        with Laboratorio() as lab:
            sede = Sede()
            sede.clientes["radclient"].secreto = secreto.encode()
            _, pa, _ = lab.servidor(sede, silencio=True)
            p = rc.nuevo_access_request("graciela", "radclient", "pruebas", "10.10.60.250")
            pedido = A.armar_pedido(p, secreto.encode(), clave="graciela-lab-2026")
            respuesta, _ = enviar(pedido, "127.0.0.1", pa)
        inicio = time.perf_counter()
        hallado = None
        for candidato in lista:  # autenticador de respuesta = MD5(cabecera + autenticador del pedido + atributos + secreto)
            if hmac.compare_digest(hashlib.md5(respuesta[:4] + pedido[4:20] + respuesta[20:] + candidato.encode()).digest(),
                                   respuesta[4:20]):
                hallado = candidato
                break
        ms = (time.perf_counter() - inicio) * 1000
        print(f"\nsecreto {secreto!r}: {'ENCONTRADO «' + hallado + '»' if hallado else 'no está en el diccionario'} ({ms:.2f} ms)")
    # ¿cuántos MD5 por segundo hace Python en esta computadora?
    n, inicio = 200_000, time.perf_counter()
    for i in range(n):
        hashlib.md5(respuesta + str(i).encode()).digest()
    por_segundo = n / (time.perf_counter() - inicio)
    print(f"\nEsta computadora prueba unos {por_segundo:,.0f} secretos por segundo en Python (una GPU, miles de millones).")
    for texto, espacio in (("8 letras minúsculas y dígitos", 36 ** 8), ("22 letras y dígitos al azar", 62 ** 22)):
        anios = espacio / por_segundo / 3600 / 24 / 365
        anios_gpu = espacio / 1e10 / 3600 / 24 / 365
        print(f"  {texto}: {espacio:.2e} posibilidades -> {durar(anios)} aquí; {durar(anios_gpu)} a 10 mil millones por segundo")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    main()
