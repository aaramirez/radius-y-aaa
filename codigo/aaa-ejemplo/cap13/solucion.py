"""Capítulo 13: el cobro en línea por Gy y la comparación con RADIUS.

    python -m cap13.solucion
"""
from __future__ import annotations

from diameter import mensajes as D
from diameter.gy import MB, simular
from radius.laboratorio import titulo


def tabla(r) -> None:
    print(f"{'#':>3}  {'mensaje':<5} {'tipo':<22} {'usado':>9} {'concedido':>10}  resultado")
    for i, m in enumerate(r.mensajes, 1):
        tipo = D.ENUMS["CC-Request-Type"].get(m.obtener("CC-Request-Type"), "") if m.comando == D.CC else ""
        mscc = dict(m.obtener("Multiple-Services-Credit-Control", []))
        usado = dict(mscc.get("Used-Service-Unit", [])).get("CC-Total-Octets")
        concedido = dict(mscc.get("Granted-Service-Unit", [])).get("CC-Total-Octets")
        resultado = m.obtener("Result-Code")
        extra = " + Final-Unit-Indication" if "Final-Unit-Indication" in mscc else ""
        print(f"{i:>3}  {m.nombre:<5} {tipo:<22} {(f'{usado / MB:g} MB' if usado is not None else ''):>9} "
              f"{(f'{concedido / MB:g} MB' if concedido else ''):>10}  "
              f"{(str(resultado) + ' ' + D.RESULTADOS.get(resultado, '')) if resultado else ''}{extra}")


def main():
    titulo("1. Línea prepago con 50 MB, cuotas de 10 MB: se corta al acabarse")
    r = simular(50, 10, 4, "terminate", mostrar=None)
    tabla(r)
    print(f"\nFinal-Unit-Indication en el CCR número {r.final_unit_en}; 4012 al pedir más: {r.limite_alcanzado}; "
          f"saldo final {r.saldo_final / MB:g} MB")

    titulo("2. La misma línea con 25 MB y acción REDIRECT: la sesión sigue, hacia el portal de recarga")
    r2 = simular(25, 10, 3, "redirect", mostrar=None)
    tabla(r2)

    titulo("3. El mismo cobro con RADIUS")
    cuotas = sum(1 for m in r.mensajes if m.comando == D.CC and not m.pedido and
                 "Granted-Service-Unit" in dict(m.obtener("Multiple-Services-Credit-Control", [])))
    diameter = sum(1 for m in r.mensajes if m.comando == D.CC)
    radius = 2 * (1 + 1 + cuotas + 1) + 2   # Access-Request/Accept, Start, un Interim por cuota, Stop, y un Disconnect
    print(f"Diameter (Gy): {diameter} mensajes de cobro; el OCS AUTORIZA cada cuota ANTES de que se use, y corta\n"
          f"sin esperar: la cuota es el límite.")
    print(f"RADIUS: unos {radius} mensajes (Access, Start, Interim cada tanto, Stop): la contabilidad cuenta lo que\n"
          "YA se usó; para cortar a tiempo el servidor tiene que mandar un Disconnect o un CoA, y si un Interim\n"
          "se pierde, el saldo se pasa. Por eso la red móvil cobra con Diameter (y en 5G con el CHF sobre HTTP/2).")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    main()
