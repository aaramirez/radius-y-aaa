"""Un EAP-TLS completo, mensaje por mensaje, para LEER (capítulos 09 y 10). No es para producción.

    python -m eap.recorrido_tls                    # EAP-TLS con TLS 1.3 (RFC 9190)
    python -m eap.recorrido_tls --tls12            # el de siempre, con TLS 1.2 (RFC 5216)
    python -m eap.recorrido_tls --servidor-falso   # un gemelo malvado del Wi-Fi de la sede
    python -m eap.recorrido_tls --servidor-falso --sin-validar
    python -m eap.recorrido_tls --hex              # además, los bytes de cada paquete RADIUS

Qué es real y qué es simulado:
- REAL: el saludo TLS. La laptop de Graciela y aaa-1 hacen un TLS de verdad (módulo ssl de
  Python, en memoria) con certificados de laboratorio; los bytes que viajan son esos.
- REAL: el empaquetado. Cada trozo de TLS va en un EAP-TLS (con fragmentos y banderas L, M, S),
  cada EAP va en EAPOL hasta el punto de acceso y en atributos EAP-Message de un RADIUS de
  verdad (paquete.py) con Message-Authenticator, State y claves MPPE cifradas.
- SIMULADO: la MSK. El EAP-TLS de verdad la saca del TLS con un «exportador» que el módulo ssl
  de Python no ofrece; aquí son 64 bytes al azar que comparten los dos lados.
- SIMULADO: la red. No hay radio ni UDP: todo pasa dentro de este programa.
"""
from __future__ import annotations

import argparse
import os
import ssl
import tempfile
from dataclasses import dataclass, field

from radius import autenticador as A
from radius.paquete import ACCESS_ACCEPT, ACCESS_CHALLENGE, ACCESS_REJECT, ACCESS_REQUEST, Paquete, volcado
from radius.sede import Sede

from . import certificados
from . import eap as E

SECRETO_AP = b"lab-secreto-ap-sede"   # el de AP-SEDE-07 en radius/datos/sede.toml (LABORATORIO)
MAC_LAPTOP = "02-1A-2B-3C-4D-5E"
SSID = "FibraEjemplo-Sede"


class FalloTLS(Exception):
    pass


@dataclass
class Resultado:
    exito: bool = False
    motivo: str = ""
    pasos: list[str] = field(default_factory=list)
    pedidos_radius: int = 0
    bytes_radius: int = 0
    msk: bytes = b""
    vlan: str | None = None
    identidad_vista: str | None = None   # el CN del certificado que recibió el servidor
    espia_ve_certificado: bool = False    # ¿el certificado de la laptop viajó a la vista?


class Recorrido:
    def __init__(self, tls13: bool = True, servidor_falso: bool = False, validar: bool = True,
                 fragmento: int = 1000, hex_: bool = False, identidad: str = "anonymous@fibraejemplo.example",
                 servidor_vencido: bool = False):
        self.tls13 = tls13
        self.servidor_falso = servidor_falso
        self.validar = validar
        self.fragmento = fragmento
        self.hex = hex_
        self.identidad = identidad
        self.servidor_vencido = servidor_vencido
        self.r = Resultado()
        self.ap = "ap-falso" if servidor_falso else "AP-SEDE-07"
        self.srv = "radius-falso" if servidor_falso else "aaa-1"
        self.eap_id = 0
        self.estado = b""
        self.ultimo_pedido: Paquete | None = None

    # ------------------------------------------------------------ registro de pasos
    def paso(self, tramo: str, texto: str, datos: bytes = b"") -> None:
        linea = f"{len(self.r.pasos) + 1:>3}  {tramo:<26} {texto}"
        self.r.pasos.append(linea)
        print(linea)
        if self.hex and datos:
            print("\n".join("       " + l for l in volcado(datos).splitlines()))

    # ------------------------------------------------------------ el punto de acceso y RADIUS
    def laptop_a_servidor(self, respuesta: E.Eap) -> None:
        """La laptop manda un EAP-Response por EAPOL y el punto de acceso lo mete en RADIUS."""
        crudo = respuesta.a_bytes()
        self.paso(f"laptop -> {self.ap}", f"EAPOL {respuesta.describir()} ({len(crudo)} B)", E.eapol(E.EAPOL_EAP, crudo))
        p = Paquete(ACCESS_REQUEST, (self.r.pedidos_radius + 1) % 256)
        p.agregar("User-Name", self.identidad)
        p.agregar("NAS-Identifier", self.ap)
        p.agregar("NAS-Port-Type", "Wireless-802.11")
        p.agregar("Called-Station-Id", f"AA-BB-CC-00-60-11:{SSID}")
        p.agregar("Calling-Station-Id", MAC_LAPTOP)
        for trozo in E.en_atributos(crudo):
            p.agregar("EAP-Message", trozo)
        if self.estado:
            p.agregar("State", self.estado)
        datos = A.armar_pedido(p, SECRETO_AP, con_ma=True)
        self.ultimo_pedido = p
        self.r.pedidos_radius += 1
        self.r.bytes_radius += len(datos)
        partes = len(p.crudos("EAP-Message"))
        self.paso(f"{self.ap} -> {self.srv}", f"Access-Request #{self.r.pedidos_radius} ({len(datos)} B): "
                  f"EAP-Message x{partes}{', State' if self.estado else ''}, Message-Authenticator", datos)

    def servidor_a_laptop(self, codigo_radius: int, pedido_eap: E.Eap, extra: list = ()) -> None:
        """El servidor contesta (Access-Challenge, Accept o Reject) y el punto de acceso lo pasa por EAPOL."""
        crudo = pedido_eap.a_bytes()
        r = Paquete(codigo_radius, self.ultimo_pedido.identificador)
        for trozo in E.en_atributos(crudo):
            r.agregar("EAP-Message", trozo)
        if codigo_radius == ACCESS_CHALLENGE:
            self.estado = os.urandom(16)
            r.agregar("State", self.estado)
        for nombre, valor in extra:
            r.agregar(nombre, valor)
        datos = A.armar_respuesta(r, self.ultimo_pedido.autenticador, SECRETO_AP)
        self.r.bytes_radius += len(datos)
        nombres = {ACCESS_CHALLENGE: "Access-Challenge", ACCESS_ACCEPT: "Access-Accept", ACCESS_REJECT: "Access-Reject"}
        extras = "".join(f", {n}" for n, _ in extra)
        self.paso(f"{self.srv} -> {self.ap}", f"{nombres[codigo_radius]} ({len(datos)} B): {pedido_eap.describir()}{extras}", datos)
        self.paso(f"{self.ap} -> laptop", f"EAPOL {pedido_eap.describir()}")

    # ------------------------------------------------------------ TLS en trozos
    def nuevo_id(self) -> int:
        self.eap_id = (self.eap_id + 1) % 256
        return self.eap_id

    def de_laptop(self, tls: bytes) -> None:
        """Bytes TLS de la laptop al servidor, en fragmentos EAP-TLS; cada fragmento intermedio lo confirma el servidor."""
        self._mirar_espia(tls, "laptop")
        trozos = E.fragmentar(tls, self.fragmento)
        for i, t in enumerate(trozos):
            self.laptop_a_servidor(E.Eap(E.RESPONSE, self.eap_id, E.TLS, t))
            if i < len(trozos) - 1:  # «recibido, manda el siguiente»
                self.servidor_a_laptop(ACCESS_CHALLENGE, E.Eap(E.REQUEST, self.nuevo_id(), E.TLS, E.datos_tls(0, b"")))

    def de_servidor(self, tls: bytes) -> None:
        trozos = E.fragmentar(tls, self.fragmento)
        for i, t in enumerate(trozos):
            self.servidor_a_laptop(ACCESS_CHALLENGE, E.Eap(E.REQUEST, self.nuevo_id(), E.TLS, t))
            if i < len(trozos) - 1:
                self.laptop_a_servidor(E.Eap(E.RESPONSE, self.eap_id, E.TLS, E.datos_tls(0, b"")))
        for linea in E.resumir_tls(tls, cifrado_desde_ccs=not self.tls13):
            print(f"{'':>31}TLS del servidor: {linea}")

    def _mirar_espia(self, tls: bytes, quien: str) -> None:
        resumen = E.resumir_tls(tls, cifrado_desde_ccs=not self.tls13)
        for linea in resumen:
            print(f"{'':>31}TLS de la {quien}: {linea}")
            if "Certificate" in linea and "cifrad" not in linea.lower():
                self.r.espia_ve_certificado = True

    # ------------------------------------------------------------ el recorrido
    def correr(self) -> Resultado:
        with tempfile.TemporaryDirectory(prefix="aaa-eap-") as carpeta:
            c = certificados.generar(carpeta, servidor_vencido=self.servidor_vencido)
            print(f"Laptop: {certificados.resumen(c['laptop'])}")
            srv_pem = c["servidor_falso"] if self.servidor_falso else c["servidor"]
            print(f"Servidor ({self.srv}): {certificados.resumen(srv_pem)}")
            print(f"La laptop {'VALIDA' if self.validar else 'NO valida'} el certificado del servidor "
                  f"(confía en la CA de laboratorio de Fibra Ejemplo). TLS {'1.3' if self.tls13 else '1.2'}.\n")

            ctx_c = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            ctx_c.load_cert_chain(c["laptop"])
            if self.validar:
                ctx_c.load_verify_locations(c["ca"])
            else:
                ctx_c.check_hostname = False
                ctx_c.verify_mode = ssl.CERT_NONE
            ctx_s = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            ctx_s.load_cert_chain(srv_pem)
            ctx_s.verify_mode = ssl.CERT_REQUIRED
            ctx_s.load_verify_locations(c["ca"])  # el certificado de la CA es público: el atacante también lo tiene
            ctx_s.num_tickets = 0
            for ctx in (ctx_c, ctx_s):
                if not self.tls13:
                    ctx.maximum_version = ssl.TLSVersion.TLSv1_2
            in_c, out_c, in_s, out_s = ssl.MemoryBIO(), ssl.MemoryBIO(), ssl.MemoryBIO(), ssl.MemoryBIO()
            laptop = ctx_c.wrap_bio(in_c, out_c, server_hostname=certificados.SERVIDOR)
            servidor = ctx_s.wrap_bio(in_s, out_s, server_side=True)
            return self._conversacion(laptop, servidor, in_c, out_c, in_s, out_s)

    def _conversacion(self, laptop, servidor, in_c, out_c, in_s, out_s) -> Resultado:
        self.paso(f"laptop -> {self.ap}", "EAPOL-Start («quiero entrar»)", E.eapol(E.EAPOL_START))
        pedido = E.Eap(E.REQUEST, self.nuevo_id(), E.IDENTITY)
        self.paso(f"{self.ap} -> laptop", f"EAPOL {pedido.describir()} («¿quién eres?»)")
        self.laptop_a_servidor(E.Eap(E.RESPONSE, self.eap_id, E.IDENTITY, self.identidad.encode()))
        self.servidor_a_laptop(ACCESS_CHALLENGE, E.Eap(E.REQUEST, self.nuevo_id(), E.TLS, E.datos_tls(E.BANDERA_S, b"")))

        laptop_lista = servidor_listo = compromiso = False
        salida_laptop = _paso_tls(laptop, out_c)[1]  # ClientHello
        while True:
            self.de_laptop(salida_laptop)
            in_s.write(salida_laptop)
            try:
                servidor_listo, salida_srv = _paso_tls(servidor, out_s, servidor_listo)
            except FalloTLS as e:
                return self._fracaso(f"el servidor cortó el TLS: {e}")
            if servidor_listo and self.r.identidad_vista is None:
                cert = servidor.getpeercert()
                self.r.identidad_vista = dict(x[0] for x in cert["subject"])["commonName"] if cert else "?"
                print(f"{'':>31}[{self.srv}] TLS completo: la laptop presentó «{self.r.identidad_vista}»")
            if servidor_listo and self.tls13 and not compromiso:
                servidor.write(b"\x00")  # RFC 9190: «ya no hay más saludo» (un byte cifrado)
                salida_srv += out_s.read()
                compromiso = True
                print(f"{'':>31}[{self.srv}] agrega el byte 0x00 cifrado de RFC 9190 (fin del saludo)")
            self.de_servidor(salida_srv)
            in_c.write(salida_srv)
            try:
                laptop_lista, salida_laptop = _paso_tls(laptop, out_c, laptop_lista)
            except FalloTLS as e:
                alerta = out_c.read()
                print(f"{'':>31}[laptop] RECHAZA al servidor: {e}")
                if alerta:
                    self.de_laptop(alerta)
                return self._fracaso(f"la laptop rechazó el certificado del servidor ({e})")
            if laptop_lista and not salida_laptop:
                # Nada más que decir: confirma con un EAP-TLS vacío y espera el veredicto.
                self.laptop_a_servidor(E.Eap(E.RESPONSE, self.eap_id, E.TLS, E.datos_tls(0, b"")))
                return self._exito()

    def _exito(self) -> Resultado:
        self.r.msk = os.urandom(64)  # SIMULADA (ver el docstring del módulo)
        recv, send = self.r.msk[:32], self.r.msk[32:]
        extra = [("MS-MPPE-Recv-Key", A.cifrar_mppe(recv, SECRETO_AP, self.ultimo_pedido.autenticador)),
                 ("MS-MPPE-Send-Key", A.cifrar_mppe(send, SECRETO_AP, self.ultimo_pedido.autenticador))]
        if not self.servidor_falso:
            sede = Sede()
            usuario = (self.r.identidad_vista or "").split("-")[-1].split(".")[0]  # laptop-graciela -> graciela
            u, _ = sede.usuario(usuario)
            if u:
                d = sede.politica(u, sede.clientes["AP-SEDE-07"], ssid=SSID)
                extra += [(n, v) for n, v in d.atributos if n.startswith("Tunnel")]
                self.r.vlan = dict(d.atributos).get("Tunnel-Private-Group-Id")
        self.servidor_a_laptop(ACCESS_ACCEPT, E.Eap(E.SUCCESS, self.eap_id), extra)
        self.paso(f"{self.ap}", "descifra la MSK de MS-MPPE-Recv/Send-Key con el secreto y empieza el saludo de 4 pasos")
        self.r.exito = True
        self.r.motivo = "EAP-Success" + (f": VLAN {self.r.vlan}" if self.r.vlan else "")
        return self.r

    def _fracaso(self, motivo: str) -> Resultado:
        self.servidor_a_laptop(ACCESS_REJECT, E.Eap(E.FAILURE, self.eap_id))
        self.r.motivo = motivo
        return self.r


def _paso_tls(lado, salida_bio, ya_listo: bool = False) -> tuple[bool, bytes]:
    """Avanza el saludo TLS de un lado. Devuelve (terminó, bytes para mandar)."""
    listo = ya_listo
    try:
        if not listo:
            lado.do_handshake()
            listo = True
        else:
            try:
                lado.read(1024)  # datos de aplicación: el byte 0x00 de RFC 9190
            except ssl.SSLWantReadError:
                pass
    except ssl.SSLWantReadError:
        pass
    except ssl.SSLError as e:
        raise FalloTLS(getattr(e, "verify_message", None) or e.reason or str(e)) from None
    if listo and not ya_listo:
        try:
            lado.read(1024)
        except (ssl.SSLWantReadError, ssl.SSLZeroReturnError):
            pass
    return listo, salida_bio.read()


def correr(**opciones) -> Resultado:
    return Recorrido(**opciones).correr()


def principal(argv=None):
    ap = argparse.ArgumentParser(description="Recorrido EAP-TLS simulado, mensaje por mensaje.")
    ap.add_argument("--tls12", action="store_true", help="TLS 1.2 (RFC 5216) en lugar de 1.3 (RFC 9190)")
    ap.add_argument("--servidor-falso", action="store_true", help="un punto de acceso y un RADIUS del atacante")
    ap.add_argument("--sin-validar", action="store_true", help="la laptop no valida el certificado del servidor")
    ap.add_argument("--vencido", action="store_true", help="el certificado del servidor venció (capítulo 16)")
    ap.add_argument("--fragmento", type=int, default=1000, help="bytes de TLS por fragmento EAP-TLS")
    ap.add_argument("--hex", action="store_true", help="mostrar los bytes de cada paquete")
    args = ap.parse_args(argv)
    r = correr(tls13=not args.tls12, servidor_falso=args.servidor_falso, validar=not args.sin_validar,
               fragmento=args.fragmento, hex_=args.hex, servidor_vencido=args.vencido)
    print()
    print(f"Resultado: {'ÉXITO' if r.exito else 'FRACASO'} — {r.motivo}")
    print(f"Pedidos RADIUS (rondas): {r.pedidos_radius}; bytes RADIUS en total: {r.bytes_radius}")
    if r.identidad_vista:
        print(f"El servidor vio la identidad «{r.identidad_vista}» (la de afuera era «anonymous@fibraejemplo.example»)")
    print(f"¿Un espía en el aire ve el certificado de la laptop? {'SÍ (viaja sin cifrar en TLS 1.2)' if r.espia_ve_certificado else 'no'}")
    if r.exito:
        print(f"MSK (simulada): {r.msk.hex()[:32]}…  -> PMK = sus primeros 32 bytes (python -m eap.claves_wifi)")
    if args.servidor_falso and r.exito:
        print("ATENCIÓN: la laptop se unió a la red del ATACANTE. Con EAP-TLS no regaló ninguna contraseña,\n"
              "pero su tráfico pasa por un punto de acceso falso. Con PEAP sin validar, habría entregado\n"
              "su MS-CHAPv2 (mira cap09).")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    principal()
