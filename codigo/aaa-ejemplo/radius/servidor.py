"""Un servidor RADIUS mínimo y didáctico: el aaa-1 de la sede de Fibra Ejemplo.

    python -m radius.servidor                      # autenticación en 1812 y contabilidad en 1813
    python -m radius.servidor --exigir-ma --detalle
    python -m radius.servidor --nombre aaa-2 --puerto 1822 --puerto-acct 1823

Cada Access-Request recorre las etapas con los nombres de FreeRADIUS (capítulo 15):

    authorize     ¿quién es? Busca al usuario (en sede.toml o en el directorio LDAP)
    authenticate  ¿es quien dice? PAP, CHAP, MS-CHAPv2, MAB y, en la VPN, un segundo factor TOTP
    post-auth     ¿qué le toca? La política del grupo: VLAN, Filter-Id, tiempos y atributos de la marca W
    accounting    (en el otro puerto) guarda inicio, avisos intermedios y fin de cada sesión

Lo que el servidor cuida además:
- un secreto por cliente, y descarta en silencio lo que no viene firmado con él;
- con --exigir-ma, descarta todo Access-Request sin Message-Authenticator (Blast-RADIUS);
- siempre pone Message-Authenticator PRIMERO en sus respuestas a un Access-Request;
- reconoce las retransmisiones y repite la misma respuesta sin volver a decidir;
- responde Status-Server (RFC 5997), que usan los proxies para saber si está vivo;
- copia los Proxy-State del pedido en la respuesta, como manda RFC 2865.

Para enviar un CoA o un Disconnect a un equipo (puerto 3799) usa `mandar_coa()` de este
módulo o `python -m radius.radclient coa ...`.

AVISO: es un servidor para aprender, en 127.0.0.1. Para una red real usa FreeRADIUS (freeradius/).
"""
from __future__ import annotations

import argparse
import json
import os
import time
from datetime import datetime
from pathlib import Path

from . import autenticador as A
from . import chap
from .paquete import (ACCESS_ACCEPT, ACCESS_CHALLENGE, ACCESS_REJECT, ACCESS_REQUEST, ACCOUNTING_REQUEST,
                      ACCOUNTING_RESPONSE, COA_ACK, COA_NAK, COA_REQUEST, DISCONNECT_ACK, DISCONNECT_NAK,
                      DISCONNECT_REQUEST, NOMBRE_CODIGO, STATUS_SERVER, Paquete, PaqueteInvalido)
from .red import LOCAL, SinRespuesta, correr, enviar, escuchar
from .sede import SEDE, Cliente, Decision, Sede, Usuario, normalizar_mac


class ServidorRadius:
    def __init__(self, sede: Sede | None = None, nombre: str | None = None, exigir_ma: bool = False,
                 detalle: bool = False, perfilado: bool = False, directorio=None, registros: str | Path | None = "registros",
                 silencio: bool = False, reloj=None, demora: float = 0.0):
        self.sede = sede or Sede()
        self.nombre = nombre or self.sede.nombre
        self.sede.nombre = self.nombre  # el Class de cada respuesta dice qué servidor decidió (aaa-1 o aaa-2)
        self.exigir_ma = exigir_ma
        self.detalle = detalle
        self.perfilado = perfilado      # capítulo 10: comparar el equipo que vio el switch con el esperado
        self.directorio = directorio    # capítulo 14: un directorio LDAP en lugar de sede.toml
        self.silencio = silencio
        self.reloj = reloj or datetime.now  # se puede reemplazar en las pruebas («cuándo»)
        self.demora = demora            # simula un servidor lento (capítulos 07 y 16)
        self.recientes: dict[tuple, tuple[float, bytes]] = {}  # respuestas guardadas para retransmisiones
        self.desafios: dict[bytes, tuple[str, float]] = {}     # State -> (usuario, vence): segundo factor pendiente
        self.totp_usados: dict[str, int] = {}                  # usuario -> último paso TOTP aceptado (no se repite)
        self.sesiones: dict[tuple[str, str], dict] = {}        # (NAS, Acct-Session-Id) -> datos de la sesión
        self.contadores = {"accept": 0, "reject": 0, "challenge": 0, "descartados": 0,
                           "retransmisiones": 0, "acct": 0, "status": 0}
        self.registro = self.registro_acct = None
        if registros:
            Path(registros).mkdir(parents=True, exist_ok=True)
            self.registro = open(Path(registros) / f"{self.nombre}.jsonl", "a", encoding="utf-8")
            self.registro_acct = open(Path(registros) / f"{self.nombre}-contabilidad.jsonl", "a", encoding="utf-8")

    # ============================================================ utilidades
    def decir(self, texto: str) -> None:
        if not self.silencio:
            print(f"[{time.strftime('%H:%M:%S')}] {self.nombre}: {texto}", flush=True)

    def anotar(self, archivo, **campos) -> None:
        """Una línea JSON por evento (los registros del capítulo 16)."""
        if archivo:
            campos = {"ts": datetime.now().isoformat(timespec="milliseconds"), "servidor": self.nombre, **campos}
            archivo.write(json.dumps(campos, ensure_ascii=False, default=str) + "\n")
            archivo.flush()

    def identificar_cliente(self, p: Paquete, datos: bytes) -> Cliente | None:
        """¿Qué equipo pregunta? En la red real, por la IP de origen; aquí todos salen de 127.0.0.1.

        - Si el pedido trae Proxy-State, viene de un proxy: se prueba el secreto de cada
          cliente de tipo proxy contra la firma (Message-Authenticator o autenticador).
        - Si no, se busca el NAS-Identifier en la lista de clientes.
        """
        if p.tiene("Proxy-State"):
            for c in self.sede.clientes.values():
                if c.tipo != "proxy":
                    continue
                if p.codigo in (ACCESS_REQUEST, STATUS_SERVER):
                    if A.verificar_ma(datos, c.secreto):
                        return c
                elif A.verificar_pedido_contable(datos, c.secreto):
                    return c
        return self.sede.clientes.get(p.obtener("NAS-Identifier", ""))

    def _retransmision(self, clave) -> bytes | None:
        ahora = time.monotonic()
        for k in [k for k, (t, _) in self.recientes.items() if ahora - t > 30]:
            del self.recientes[k]  # un equipo no reintenta durante más de 30 s
        guardada = self.recientes.get(clave)
        return guardada[1] if guardada else None

    def descartar(self, nas: str, motivo: str) -> None:
        self.contadores["descartados"] += 1
        self.decir(f"DESCARTADO de {nas}: {motivo}")
        self.anotar(self.registro, nas=nas, resultado="descartado", motivo=motivo)

    # ============================================================ autenticación (1812)
    async def atender_auth(self, datos: bytes, origen) -> bytes | None:
        inicio = time.perf_counter()
        try:
            p = Paquete.de_bytes(datos)
        except PaqueteInvalido as e:
            self.descartar(str(origen), f"paquete mal formado: {e}")
            return None
        cliente = self.identificar_cliente(p, datos)
        nas = p.obtener("NAS-Identifier", "?")
        if cliente is None:
            self.descartar(nas, "no está en la lista de clientes (o la firma del proxy no verifica)")
            return None
        clave_cache = (origen, p.identificador, p.autenticador)
        repetida = self._retransmision(clave_cache)
        if repetida:
            self.contadores["retransmisiones"] += 1
            self.decir(f"{nas}: retransmisión del pedido {p.identificador}; repito la respuesta sin volver a decidir")
            return repetida

        # --- la firma: Message-Authenticator
        try:
            ma = A.verificar_ma(datos, cliente.secreto)
        except PaqueteInvalido as e:
            self.descartar(nas, str(e))
            return None
        if ma is False:
            self.descartar(nas, "Message-Authenticator inválido (¿secreto equivocado o paquete alterado?)")
            return None
        if ma is None and (self.exigir_ma or p.codigo == STATUS_SERVER or p.tiene("EAP-Message")):
            self.descartar(nas, "pedido sin Message-Authenticator (se exige: defensa contra Blast-RADIUS)")
            return None

        if p.codigo == STATUS_SERVER:
            self.contadores["status"] += 1
            r = Paquete(ACCESS_ACCEPT, p.identificador)
            r.agregar("Reply-Message", f"{self.nombre} vivo")
            if self.detalle:  # un proxy pregunta cada pocos segundos: solo se muestra con --detalle
                self.decir(f"{nas}: Status-Server -> Access-Accept («{self.nombre} vivo»)")
            return A.armar_respuesta(r, p.autenticador, cliente.secreto)
        if p.codigo != ACCESS_REQUEST:
            self.descartar(nas, f"un {p.nombre_codigo} no va al puerto de autenticación")
            return None
        if self.detalle:
            self.decir(p.describir(f"{nas} -> {self.nombre}: "))
        if self.demora:
            import asyncio
            await asyncio.sleep(self.demora)

        decision, codigo = self.decidir(p, cliente)

        r = Paquete(codigo, p.identificador)
        for nombre, valor in decision.atributos:
            r.agregar(nombre, valor)
        if codigo == ACCESS_REJECT:
            # En el laboratorio el motivo viaja para que se vea; un servidor real suele callarlo.
            r.agregar("Reply-Message", decision.motivo)
        for ps in p.crudos("Proxy-State"):
            r.agregar("Proxy-State", ps)  # RFC 2865: se copian tal cual y en el mismo orden
        crudo = A.armar_respuesta(r, p.autenticador, cliente.secreto)
        self.recientes[clave_cache] = (time.monotonic(), crudo)

        ms = (time.perf_counter() - inicio) * 1000
        usuario = p.obtener("User-Name", "?")
        clave_contador = {ACCESS_ACCEPT: "accept", ACCESS_REJECT: "reject", ACCESS_CHALLENGE: "challenge"}[codigo]
        self.contadores[clave_contador] += 1
        resumen = NOMBRE_CODIGO[codigo]
        if codigo == ACCESS_ACCEPT:
            vlan = dict(decision.atributos).get("Tunnel-Private-Group-Id")
            resumen += f" (VLAN {vlan})" if vlan else ""
        else:
            resumen += f" ({decision.motivo})"
        self.decir(f"{nas} [{cliente.tipo}] pregunta por «{usuario}»: {resumen}  [{ms:.1f} ms]")
        if self.detalle:
            for e in decision.etapas:
                self.decir("    " + e)
            self.decir(Paquete.de_bytes(crudo, r.dic).describir(f"{self.nombre} -> {nas}: "))
        self.anotar(self.registro, nas=nas, puerta=cliente.tipo, usuario=usuario, metodo=self._metodo(p),
                    resultado=clave_contador, motivo=decision.motivo, ms=round(ms, 2))
        return crudo

    @staticmethod
    def _metodo(p: Paquete) -> str:
        if p.tiene("State"):
            return "TOTP"
        if p.tiene("EAP-Message"):
            return "EAP"
        if p.tiene("CHAP-Password"):
            return "CHAP"
        if p.tiene("MS-CHAP2-Response"):
            return "MS-CHAPv2"
        return "PAP"

    # ============================================================ las decisiones
    def buscar_usuario(self, nombre: str) -> tuple[Usuario | None, str]:
        """authorize: en el directorio LDAP si hay uno (capítulo 14); si no, en sede.toml."""
        if self.directorio is not None:
            local, realm = self.sede.separar_realm(nombre)
            if realm not in (None, self.sede.dominio):
                return None, f"el dominio «{realm}» no es de este servidor"
            grupo = self.directorio.grupo(local)
            if grupo is None:
                return None, f"el directorio no conoce a «{local}» (o no está en ningún grupo con acceso)"
            u = Usuario(local, local, grupo)
            u.totp = getattr(self.sede.usuarios.get(local), "totp", None)
            return u, ""
        return self.sede.usuario(nombre)

    def decidir(self, p: Paquete, cliente: Cliente) -> tuple[Decision, int]:
        d = Decision()
        nombre = p.obtener("User-Name", "")
        if p.tiene("EAP-Message"):
            d.etapa("authorize", "trae EAP-Message")
            return d.rechazar("este servidor de ejemplo no habla EAP; el recorrido EAP-TLS está en python -m eap.recorrido_tls"), ACCESS_REJECT

        # ---- authorize: ¿quién es?
        u, motivo = self.buscar_usuario(nombre)
        if u is None:
            d.etapa("authorize", motivo)
            return d.rechazar(motivo), ACCESS_REJECT
        d.etapa("authorize", f"«{nombre}» es {u.nombre} (grupo {u.grupo}); métodos posibles: {', '.join(u.metodos_posibles())}")

        # ---- segunda ronda: el código del segundo factor
        if p.tiene("State"):
            return self._segunda_ronda(p, cliente, u, d)

        # ---- authenticate: ¿es quien dice?
        es_mab = False
        if p.tiene("User-Password"):
            intento = A.revelar_clave(p.crudos("User-Password")[0], cliente.secreto, p.autenticador).decode("utf-8", "replace")
            mac_usuario = normalizar_mac(u.usuario)
            mac_equipo = normalizar_mac(p.obtener("Calling-Station-Id", "") or "")
            es_mab = bool(mac_usuario) and mac_usuario == mac_equipo
            if self.directorio is not None and not es_mab:
                correcta = self.directorio.autenticar(u.usuario, intento)
                d.etapa("authenticate", f"PAP contra el directorio LDAP: {'correcta' if correcta else 'incorrecta'}")
            else:
                correcta = u.clave_pap_correcta(intento)
                d.etapa("authenticate", f"{'MAB' if es_mab else 'PAP'}: contraseña {'correcta' if correcta else 'incorrecta'}")
            if not correcta:
                return d.rechazar("usuario o contraseña incorrectos"), ACCESS_REJECT
        elif p.tiene("CHAP-Password"):
            if u.clave is None or self.directorio is not None:
                return d.rechazar("CHAP necesita la contraseña en claro y este servidor no la tiene"), ACCESS_REJECT
            desafio = p.obtener("CHAP-Challenge") or p.autenticador
            if not chap.chap_verificar(p.crudos("CHAP-Password")[0], u.clave, desafio):
                d.etapa("authenticate", "CHAP: la respuesta no coincide")
                return d.rechazar("usuario o contraseña incorrectos"), ACCESS_REJECT
            d.etapa("authenticate", "CHAP: la respuesta coincide con MD5(id + contraseña + desafío)")
        elif p.tiene("MS-CHAP2-Response"):
            ok, extra = self._mschapv2(p, u)
            if not ok:
                d.etapa("authenticate", f"MS-CHAPv2: {extra}")
                return d.rechazar(extra), ACCESS_REJECT
            d.etapa("authenticate", "MS-CHAPv2: la respuesta NT coincide")
            d.atributos.append(("MS-CHAP2-Success", extra))
        else:
            return d.rechazar("el pedido no trae ninguna credencial"), ACCESS_REJECT

        # ---- segundo factor (VPN de técnicos y NOC): se pide el código con un Access-Challenge
        if cliente.tipo == "vpn" and self.sede.grupo(u).get("totp"):
            if not u.totp:
                return d.rechazar("el grupo exige segundo factor y el usuario no tiene uno registrado"), ACCESS_REJECT
            estado = os.urandom(16)
            self.desafios[estado] = (u.usuario, time.monotonic() + 60)
            d.etapa("authenticate", "contraseña correcta; el grupo exige segundo factor: Access-Challenge")
            d.atributos = [("State", estado), ("Reply-Message", "Escribe el código de 6 dígitos de tu aplicación")]
            d.motivo = "se pide el segundo factor"
            return d, ACCESS_CHALLENGE

        return self._post_auth(p, cliente, u, d, es_mab)

    def _segunda_ronda(self, p, cliente, u, d):
        import pyotp
        estado = p.obtener("State")
        pendiente = self.desafios.pop(estado, None)
        if pendiente is None or pendiente[0] != u.usuario or pendiente[1] < time.monotonic():
            return d.rechazar("State desconocido o vencido: empieza de nuevo"), ACCESS_REJECT
        codigo = A.revelar_clave(p.crudos("User-Password")[0], cliente.secreto, p.autenticador).decode() \
            if p.tiene("User-Password") else ""
        # Se acepta el código de ahora, el anterior y el siguiente (30 s de tolerancia de reloj).
        totp = pyotp.TOTP(u.totp)
        ahora = self.reloj()
        base = totp.timecode(ahora)
        paso = next((base + i for i in (0, -1, 1) if codigo and totp.generate_otp(base + i) == codigo), None)
        if paso is None:
            d.etapa("authenticate", "TOTP: el código no corresponde a esta hora (¿reloj desfasado?)")
            return d.rechazar("código de segundo factor incorrecto"), ACCESS_REJECT
        # RFC 6238 (sección 5.2): un código aceptado no se acepta otra vez. Se guarda el último
        # paso usado y se rechaza ese mismo y los anteriores, aunque sigan dentro de la ventana.
        if paso <= self.totp_usados.get(u.usuario, -1):
            d.etapa("authenticate", "TOTP: ese código ya se usó (¿alguien lo vio y lo repite?)")
            return d.rechazar("código de segundo factor ya usado: espera el siguiente"), ACCESS_REJECT
        self.totp_usados[u.usuario] = paso
        d.etapa("authenticate", "TOTP: código correcto")
        return self._post_auth(p, cliente, u, d, False)

    def _post_auth(self, p, cliente, u, d, es_mab):
        ssid = None
        llamado = p.obtener("Called-Station-Id")
        if llamado and ":" in llamado:
            ssid = llamado.split(":")[-1]  # «AA-BB-CC-DD-EE-FF:FibraEjemplo-Sede» (RFC 3580)
        perfil = p.obtener("W-Perfil-Equipo")
        politica = self.sede.politica(u, cliente if cliente.tipo != "proxy" else self._cliente_original(p),
                                      ssid=ssid, perfil_equipo=perfil, perfilado=self.perfilado,
                                      ahora=self.reloj(), es_mab=es_mab)
        politica.etapas = d.etapas + politica.etapas
        politica.atributos = d.atributos + politica.atributos
        if politica.aceptar and p.tiene("Chargeable-User-Identity"):
            politica.atributos.append(("Chargeable-User-Identity", self.sede.cui(u)))
        return politica, (ACCESS_ACCEPT if politica.aceptar else ACCESS_REJECT)

    def _cliente_original(self, p: Paquete) -> Cliente | None:
        """Un pedido reenviado por un proxy: la puerta es la del equipo original, si lo conocemos."""
        return self.sede.clientes.get(p.obtener("NAS-Identifier", ""))

    def _mschapv2(self, p: Paquete, u: Usuario) -> tuple[bool, object]:
        if self.directorio is not None:
            return False, "MS-CHAPv2 contra LDAP no se puede: hace falta el hash NT (Active Directory y unirse al dominio)"
        if u.clave is not None:
            h = chap.hash_nt(u.clave)
        elif u.nt_hash is not None:
            h = bytes.fromhex(u.nt_hash)
        else:
            return False, "MS-CHAPv2 necesita la contraseña en claro o el hash NT, y este servidor guarda otro hash"
        desafio = p.obtener("MS-CHAP-Challenge")
        ident, desafio_par, nt = chap.leer_ms_chap2_response(p.crudos("MS-CHAP2-Response")[0])
        local = self.sede.separar_realm(p.obtener("User-Name"))[0]
        if chap.respuesta_nt(desafio, desafio_par, local, hash_clave=h) != nt:
            return False, "usuario o contraseña incorrectos"
        prueba = chap.respuesta_del_autenticador(h, nt, desafio_par, desafio, local)
        return True, bytes([ident]) + prueba.encode()

    # ============================================================ contabilidad (1813)
    async def atender_acct(self, datos: bytes, origen) -> bytes | None:
        try:
            p = Paquete.de_bytes(datos)
        except PaqueteInvalido as e:
            self.descartar(str(origen), f"paquete mal formado: {e}")
            return None
        nas = p.obtener("NAS-Identifier", "?")
        cliente = self.identificar_cliente(p, datos)
        if p.codigo != ACCOUNTING_REQUEST or cliente is None:
            self.descartar(nas, "no es un Accounting-Request de un cliente conocido")
            return None
        if not A.verificar_pedido_contable(datos, cliente.secreto):
            self.descartar(nas, "Accounting-Request con firma inválida (¿secreto equivocado?)")
            return None
        self.contadores["acct"] += 1
        tipo = p.obtener("Acct-Status-Type")
        nombre_tipo = {1: "Start", 2: "Stop", 3: "Interim-Update", 7: "Accounting-On", 8: "Accounting-Off"}.get(tipo, str(tipo))
        sid = p.obtener("Acct-Session-Id", "")
        usuario = p.obtener("User-Name", "")
        datos_sesion = {
            "usuario": usuario, "nas": nas, "sesion": sid,
            "segundos": p.obtener("Acct-Session-Time", 0),
            # Input = lo que el NAS recibió del usuario (su subida); Output = lo que le envió (su bajada).
            # Los Gigawords (RFC 2869) cuentan las vueltas de 4 GiB del contador de 32 bits.
            "bytes_entrada": p.obtener("Acct-Input-Octets", 0) + (p.obtener("Acct-Input-Gigawords", 0) << 32),
            "bytes_salida": p.obtener("Acct-Output-Octets", 0) + (p.obtener("Acct-Output-Gigawords", 0) << 32),
            "class": (p.obtener("Class") or b"").decode("utf-8", "replace"),
            "ip": p.obtener("Framed-IP-Address"), "mac": p.obtener("Calling-Station-Id"),
        }
        if tipo in (7, 8):  # el equipo arrancó o se apaga: todas sus sesiones abiertas quedan huérfanas
            huerfanas = [k for k in self.sesiones if k[0] == nas]
            for k in huerfanas:
                self.sesiones.pop(k)
            self.decir(f"{nas}: {nombre_tipo}: cierro {len(huerfanas)} sesiones que quedaron sin Stop (huérfanas)")
            self.anotar(self.registro_acct, tipo=nombre_tipo, nas=nas, huerfanas=[k[1] for k in huerfanas])
        elif tipo == 1:
            self.sesiones[(nas, sid)] = {**datos_sesion, "inicio": datetime.now().isoformat(timespec="seconds")}
            self.decir(f"{nas}: Start de «{usuario}», sesión {sid}")
        elif tipo == 3:
            self.sesiones.setdefault((nas, sid), {}).update(datos_sesion)
            self.decir(f"{nas}: Interim-Update de «{usuario}» ({sid}): {datos_sesion['segundos']} s, "
                       f"{datos_sesion['bytes_entrada']:,} B subidos (Input), {datos_sesion['bytes_salida']:,} B bajados (Output)")
        elif tipo == 2:
            self.sesiones.pop((nas, sid), None)
            valores = p.dic.atributo("Acct-Terminate-Cause").valores
            causa = [next((n for n, v in valores.items() if v == c), str(c)) for c in p.todos("Acct-Terminate-Cause")]
            self.decir(f"{nas}: Stop de «{usuario}» ({sid}) tras {datos_sesion['segundos']} s"
                       + (f", causa {causa[0]}" if causa else ""))
        if tipo not in (7, 8):
            self.anotar(self.registro_acct, tipo=nombre_tipo, **datos_sesion)
        r = Paquete(ACCOUNTING_RESPONSE, p.identificador)
        for ps in p.crudos("Proxy-State"):
            r.agregar("Proxy-State", ps)
        return A.armar_respuesta(r, p.autenticador, cliente.secreto, con_ma=False)

    # ============================================================ arrancar
    async def iniciar(self, puerto_auth: int = 1812, puerto_acct: int | None = 1813, host: str = LOCAL):
        """Abre los puertos y devuelve los transportes (para cerrarlos)."""
        transportes = [await escuchar(self.atender_auth, puerto_auth, host)]
        if puerto_acct:
            transportes.append(await escuchar(self.atender_acct, puerto_acct, host))
        self.decir(f"escuchando autenticación en {host}:{puerto_auth}"
                   + (f" y contabilidad en {host}:{puerto_acct}" if puerto_acct else "")
                   + (" · Message-Authenticator EXIGIDO" if self.exigir_ma else "")
                   + (" · perfilado de equipos activo" if self.perfilado else "")
                   + (" · usuarios y grupos del directorio LDAP" if self.directorio is not None else ""))
        return transportes


# ================================================================ CoA y Disconnect
def mandar_coa(host: str, puerto: int, secreto: bytes, atributos: list[tuple[str, object]],
               disconnect: bool = False, espera: float = 2.0, intentos: int = 2, con_ma: bool = True) -> Paquete:
    """El servidor le habla al equipo (RFC 5176): CoA-Request o Disconnect-Request al puerto 3799.

    Devuelve la respuesta (CoA-ACK/NAK o Disconnect-ACK/NAK). Lanza SinRespuesta si nadie contesta.
    """
    p = Paquete(DISCONNECT_REQUEST if disconnect else COA_REQUEST, os.urandom(1)[0])
    for nombre, valor in atributos:
        p.agregar(nombre, valor)
    datos = A.armar_pedido_contable(p, secreto, con_ma=con_ma)
    aceptar = lambda r: A.verificar_respuesta(r, p.autenticador, secreto)[0]
    respuesta, _ = enviar(datos, host, puerto, espera, intentos, aceptar)
    return Paquete.de_bytes(respuesta)


def principal(argv=None):
    ap = argparse.ArgumentParser(description="Servidor RADIUS de ejemplo (aaa-1 de Fibra Ejemplo), en 127.0.0.1.")
    ap.add_argument("--datos", default=str(SEDE), help="archivo TOML con clientes, grupos y usuarios")
    ap.add_argument("--nombre", help="nombre del servidor en pantalla y registros (aaa-1 por omisión)")
    ap.add_argument("--puerto", type=int, default=1812, help="puerto de autenticación (1812)")
    ap.add_argument("--puerto-acct", type=int, default=1813, help="puerto de contabilidad (1813)")
    ap.add_argument("--exigir-ma", action="store_true", help="descartar los Access-Request sin Message-Authenticator")
    ap.add_argument("--perfilado", action="store_true", help="comparar el perfil del equipo MAB con el esperado (capítulo 10)")
    ap.add_argument("--directorio", action="store_true", help="usuarios y grupos desde el directorio LDAP simulado (capítulo 14)")
    ap.add_argument("--demora", type=float, default=0.0, help="segundos de espera antes de cada respuesta (servidor lento)")
    ap.add_argument("--detalle", action="store_true", help="mostrar cada paquete y cada etapa")
    args = ap.parse_args(argv)
    directorio = None
    if args.directorio:
        from directorio.ldap_local import DirectorioLocal
        directorio = DirectorioLocal()
    servidor = ServidorRadius(Sede(args.datos), args.nombre, exigir_ma=args.exigir_ma, detalle=args.detalle,
                              perfilado=args.perfilado, directorio=directorio, demora=args.demora)

    async def _main():
        import asyncio
        await servidor.iniciar(args.puerto, args.puerto_acct)
        print("Ctrl+C para detenerlo.", flush=True)
        await asyncio.Event().wait()

    correr(_main())
    print(f"contadores: {servidor.contadores}")


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    principal()
