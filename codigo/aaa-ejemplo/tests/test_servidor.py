"""Pruebas del servidor, el equipo simulado y el proxy, en puertos libres de 127.0.0.1."""
from __future__ import annotations

import time

import pyotp
import pytest

from radius import autenticador as A
from radius import radclient as rc
from radius.laboratorio import Laboratorio
from radius.paquete import Paquete
from radius.red import SinRespuesta, enviar
from radius.sede import DATOS
from radius.servidor import mandar_coa


@pytest.fixture
def lab():
    with Laboratorio() as l:
        yield l


@pytest.mark.parametrize("usuario,clave,metodo,esperado", [
    ("graciela", "graciela-lab-2026", "pap", 2), ("graciela", "graciela-lab-2026", "chap", 2),
    ("graciela", "graciela-lab-2026", "mschapv2", 2), ("graciela", "mala", "pap", 3),
    ("graciela", "mala", "mschapv2", 3), ("irene", "irene-lab-2026", "pap", 2), ("irene", "irene-lab-2026", "chap", 3),
    ("beatriz", "beatriz-lab-2026", "mschapv2", 2), ("beatriz", "beatriz-lab-2026", "chap", 3),
    ("nadie", "x", "pap", 3), ("graciela@fibraejemplo.example", "graciela-lab-2026", "pap", 2),
    ("graciela@otro.example", "graciela-lab-2026", "pap", 3),
])
def test_metodos(lab, usuario, clave, metodo, esperado):
    _, pa, _ = lab.servidor(silencio=True)
    r, _ = rc.autenticar(usuario, clave, metodo, puerto=pa)
    assert r.codigo == esperado


def test_mschapv2_success_prueba_al_servidor(lab):
    _, pa, _ = lab.servidor(silencio=True)
    r, _ = rc.autenticar("graciela", "graciela-lab-2026", "mschapv2", puerto=pa)
    assert r.obtener("MS-CHAP2-Success")[1:3] == b"S="


def test_exigir_ma_y_secreto_equivocado(lab):
    s, pa, _ = lab.servidor(silencio=True, exigir_ma=True)
    assert rc.autenticar("graciela", "graciela-lab-2026", puerto=pa)[0].codigo == 2
    with pytest.raises(SinRespuesta):
        rc.autenticar("graciela", "graciela-lab-2026", puerto=pa, con_ma=False, espera=0.3, intentos=1)
    with pytest.raises(SinRespuesta):
        rc.autenticar("graciela", "graciela-lab-2026", puerto=pa, secreto=b"otro", espera=0.3, intentos=1)
    assert s.contadores["descartados"] == 2


def test_retransmision_misma_respuesta(lab):
    s, pa, _ = lab.servidor(silencio=True)
    p = rc.nuevo_access_request("graciela", "radclient", "pruebas", "10.10.60.250")
    datos = A.armar_pedido(p, b"testing123", clave="graciela-lab-2026")
    from radius.red import socket_udp
    sock = socket_udp()
    sock.settimeout(2)
    respuestas = []
    for _ in range(2):  # el mismo puerto de origen, los mismos bytes
        sock.sendto(datos, ("127.0.0.1", pa))
        respuestas.append(sock.recvfrom(4096)[0])
    sock.close()
    assert respuestas[0] == respuestas[1] and s.contadores["retransmisiones"] == 1


def test_status_server(lab):
    _, pa, _ = lab.servidor(silencio=True)
    r, _ = rc.status(puerto=pa)
    assert r.codigo == 2 and "vivo" in r.obtener("Reply-Message")


def test_totp_y_politicas(lab):
    s, pa, _ = lab.servidor(silencio=True)
    r, _ = rc.autenticar("jorge", "jorge-lab-2026", nas="VPN-1", puerto=pa)
    assert r.codigo == 11
    codigo = pyotp.TOTP(s.sede.usuarios["jorge"].totp).now()
    r, _ = rc.autenticar("jorge", "jorge-lab-2026", nas="VPN-1", puerto=pa, codigo=codigo)
    assert r.codigo == 2 and r.obtener("Filter-Id") == "vpn-tecnicos"
    # RFC 6238: el mismo código no vale dos veces, aunque siga dentro de su ventana
    r, _ = rc.autenticar("jorge", "jorge-lab-2026", nas="VPN-1", puerto=pa, codigo=codigo)
    assert r.codigo == 3 and "ya usado" in r.obtener("Reply-Message")
    r, _ = rc.autenticar("andres", "andres-lab-2026", nas="VPN-1", puerto=pa)
    assert r.codigo == 3
    r, _ = rc.autenticar("graciela", "graciela-lab-2026", nas="RT-LAB-1", puerto=pa)
    assert r.obtener("W-Rol-Admin") == 15 and r.obtener("Service-Type") == 6


def test_perfilado_manda_a_cuarentena(lab):
    _, pa, _ = lab.servidor(silencio=True, perfilado=True)
    mac = "a0-b1-c2-d3-e4-f5"
    r, _ = rc.autenticar(mac, mac, nas="SW-SEDE-3", mac=mac, extra=[("W-Perfil-Equipo", "laptop-windows")], puerto=pa)
    assert r.obtener("Tunnel-Private-Group-Id") == "999"
    r, _ = rc.autenticar(mac, mac, nas="SW-SEDE-3", mac=mac, extra=[("W-Perfil-Equipo", "impresora")], puerto=pa)
    assert r.obtener("Tunnel-Private-Group-Id") == "140"


def test_contabilidad_coa_y_huerfanas(lab):
    s, pa, pc = lab.servidor(silencio=True)
    nas = lab.nas("AP-SEDE-07", pa, pc, silencio=True)
    sid = nas.conectar("mariela", "mariela-lab-2026", ssid="FibraEjemplo-Sede")
    assert sid and ("AP-SEDE-07", sid) in s.sesiones
    nas.trafico(sid, 5 * 2**32 + 7, 10)
    nas.interim(sid)
    assert s.sesiones[("AP-SEDE-07", sid)]["bytes_entrada"] == 5 * 2**32 + 7   # Gigawords
    secreto = rc.datos_del_nas("AP-SEDE-07")[0]
    vlan = [("Tunnel-Type", "VLAN"), ("Tunnel-Medium-Type", "IEEE-802")]
    assert mandar_coa("127.0.0.1", nas.puerto_coa, secreto, [("Acct-Session-Id", sid), *vlan, ("Tunnel-Private-Group-Id", "999")]).codigo == 44
    assert nas.sesiones[sid]["vlan"] == "999"
    r = mandar_coa("127.0.0.1", nas.puerto_coa, secreto, [("Acct-Session-Id", sid), ("Tunnel-Private-Group-Id", "4000")])
    assert r.codigo == 45 and r.obtener("Error-Cause") == 407
    assert mandar_coa("127.0.0.1", nas.puerto_coa, secreto, [("Acct-Session-Id", sid)], disconnect=True).codigo == 41
    for _ in range(40):
        if ("AP-SEDE-07", sid) not in s.sesiones:
            break
        time.sleep(0.05)
    assert ("AP-SEDE-07", sid) not in s.sesiones   # llegó el Stop
    sid2 = nas.conectar("rodrigo", "rodrigo-lab-2026", ssid="FibraEjemplo-Sede")
    nas.reiniciar()
    assert ("AP-SEDE-07", sid2) not in s.sesiones   # Accounting-On cerró la huérfana


def test_proxy_realms_y_conmutacion(lab):
    a1, p1, _ = lab.servidor(silencio=True, contabilidad=False)
    a2, p2, _ = lab.servidor(nombre="aaa-2", silencio=True, contabilidad=False)
    _, pu, _ = lab.servidor(DATOS / "universidad.toml", silencio=True, contabilidad=False)
    proxy, pp = lab.proxy(puertos={"aaa-1": p1, "aaa-2": p2, "radius-universidad": pu}, intervalo=0.3, espera=0.3,
                          silencio=True)
    assert rc.autenticar("graciela", "graciela-lab-2026", "chap", puerto=pp)[0].codigo == 2
    assert rc.autenticar("estudiante-01@universidad.example", "estudiante-lab-2026", puerto=pp)[0].codigo == 2
    r, _ = rc.autenticar("x@otro.example", "x", puerto=pp)
    assert r.codigo == 3 and "realm" in r.obtener("Reply-Message")
    lab.apagar(a1)
    time.sleep(2.0)   # Status-Server lo marca caído
    r, _ = rc.autenticar("graciela", "graciela-lab-2026", puerto=pp, espera=1, intentos=1)
    assert r.codigo == 2 and a2.contadores["accept"] >= 1
    assert any("CAÍDO" in e for e in proxy.eventos)


def test_eap_sin_ma_se_descarta(lab):
    _, pa, _ = lab.servidor(silencio=True)
    p = rc.nuevo_access_request("anonymous@fibraejemplo.example", "AP-SEDE-07", "wifi", "10.10.60.17")
    p.agregar("EAP-Message", b"\x02\x01\x00\x05\x01")
    datos = A.armar_pedido(p, rc.datos_del_nas("AP-SEDE-07")[0], con_ma=False)
    with pytest.raises(SinRespuesta):
        enviar(datos, "127.0.0.1", pa, espera=0.3, intentos=1)
