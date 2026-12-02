"""Pruebas de EAP, claves Wi-Fi, TACACS+, Diameter, el directorio y la captura."""
from __future__ import annotations

import contextlib
import io

import pytest

from diameter import mensajes as D
from diameter.gy import simular
from directorio.ldap_local import DirectorioLocal
from eap import claves_wifi as W
from eap import eap as E
from eap.negociar import negociar
from eap.recorrido_tls import correr
from radius.laboratorio import Laboratorio
from tacacs import protocolo as T
from tacacs.cliente import ClienteTacacs


def silencioso(**opciones):
    with contextlib.redirect_stdout(io.StringIO()):
        return correr(**opciones)


@pytest.mark.parametrize("tls13", [True, False])
def test_eap_tls(tls13):
    r = silencioso(tls13=tls13)
    assert r.exito and r.vlan == "130" and len(r.msk) == 64
    assert r.identidad_vista == "laptop-graciela.fibraejemplo.example"
    assert r.espia_ve_certificado is (not tls13)


def test_gemelo_malvado():
    assert not silencioso(servidor_falso=True).exito
    assert silencioso(servidor_falso=True, validar=False).exito


def test_certificado_vencido():
    r = silencioso(servidor_vencido=True)
    assert not r.exito and "expired" in r.motivo


def test_fragmentos_y_atributos():
    frag = E.fragmentar(bytes(2500), 1000)
    assert len(frag) == 3 and frag[0][0] & E.BANDERA_L and frag[0][0] & E.BANDERA_M and not frag[2][0] & E.BANDERA_M
    assert [len(t) for t in E.en_atributos(bytes(600))] == [253, 253, 94]


def test_negociacion():
    assert negociar(["TLS", "PEAP"], ["PEAP"], mostrar=None)[0] == "PEAP"
    assert negociar(["TLS"], ["PEAP"], mostrar=None)[0] is None


def test_pmk_ieee():
    # IEEE 802.11i: frase «password», SSID «IEEE»
    assert W.pmk_de_frase("password", "IEEE").hex() == "f42c6fc52df0ebef9ebb4b90b38a5f902e83fe1b135a70e23aed762e9710a12e"
    assert W.prf(b"\x0b" * 20, b"prefix", b"Hi There", 512).hex().startswith(
        "bcd4c650b30b9684951829e0d75f9d54b862175ed9f00606e17d8da35402ffee")
    pmk = bytes(32)
    assert W.saludo_de_4_pasos(pmk, pmk, bytes(6), bytes(5) + b"\x01", mostrar=lambda *_: None)
    assert not W.saludo_de_4_pasos(pmk, b"\x01" * 32, bytes(6), bytes(5) + b"\x01", mostrar=lambda *_: None)


def test_tacacs_ofuscacion_y_politica():
    m = T.Mensaje(T.AUTHOR, 1, 0x12345678, b"cuerpo de prueba")
    datos = m.a_bytes(b"clave")
    assert datos[12:] != b"cuerpo de prueba"
    assert T.de_bytes(datos[:12], datos[12:], b"clave").cuerpo == b"cuerpo de prueba"
    with Laboratorio() as lab:
        tac, pt = lab.tacacs(silencio=True)
        res = dict((c, ok) for c, ok, _ in ClienteTacacs("AGR-NORTE-1", puerto=pt).sesion(
            "rodrigo", "rodrigo-lab-2026", ["show ip route", "no ip route 10.30.0.0 255.255.0.0 10.10.1.2", "reload"],
            mostrar=lambda *_: None))
        assert res == {"show ip route": True, "no ip route 10.30.0.0 255.255.0.0 10.10.1.2": True, "reload": False}
        assert ClienteTacacs("AGR-NORTE-1", puerto=pt).sesion("daniela", "mala", ["show x"], mostrar=lambda *_: None) == []
        with pytest.raises(T.ErrorTacacs):
            ClienteTacacs("AGR-NORTE-1", puerto=pt, clave=b"otra").autenticar("daniela", "daniela-lab-2026")
        assert tac.contadores["authen_pass"] == 1


def test_diameter_ida_y_vuelta_y_gy():
    m = D.Mensaje(D.CC, True, 4, 1, 2, [("Session-Id", "s;1"), ("CC-Request-Type", 1),
                                        ("Multiple-Services-Credit-Control", [("Requested-Service-Unit", []),
                                                                              ("Rating-Group", 10)])])
    assert D.Mensaje.de_bytes(m.a_bytes()).avps == m.avps
    r = simular(50, 10, 4, mostrar=None)
    assert r.usado == 50_000_000 and r.saldo_final == 0 and r.limite_alcanzado and r.final_unit_en == 4


def test_directorio():
    d = DirectorioLocal()
    assert d.autenticar("graciela", "graciela-lab-2026") and not d.autenticar("graciela", "x")
    assert not d.autenticar("graciela", "")
    assert d.grupo("jorge") == "tecnicos"
    d.mover("jorge", "noc")
    assert d.grupo("jorge") == "noc"


def test_servidor_con_directorio():
    with Laboratorio() as lab:
        _, pa, _ = lab.servidor(silencio=True, directorio=DirectorioLocal())
        from radius import radclient as rc
        assert rc.autenticar("mariela", "mariela-lab-2026", nas="SW-SEDE-1", puerto=pa)[0].obtener("Tunnel-Private-Group-Id") == "110"
        assert rc.autenticar("mariela", "mariela-lab-2026", "chap", nas="SW-SEDE-1", puerto=pa)[0].codigo == 3


def test_captura(tmp_path):
    from capturas.generar_pcap import generar
    ruta = tmp_path / "x.pcap"
    assert generar(ruta) > 20 and ruta.read_bytes()[:4] == bytes.fromhex("d4c3b2a1")
