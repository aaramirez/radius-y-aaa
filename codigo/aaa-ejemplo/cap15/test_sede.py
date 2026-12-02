"""Capítulo 15: pruebas automáticas contra el servidor de ejemplo, sin usuarios reales.

    python -m pytest cap15 -v

Cada prueba es un caso que el AAA de la sede tiene que cumplir. Cambia una política en
radius/datos/sede.toml (por ejemplo, la VLAN del grupo finanzas) y mira qué prueba falla.
"""
from __future__ import annotations

from datetime import datetime, timedelta

import pyotp
import pytest

from radius import radclient as rc
from radius.laboratorio import Laboratorio
from radius.paquete import ACCESS_ACCEPT, ACCESS_CHALLENGE, ACCESS_REJECT

DIA = datetime(2026, 12, 1, 10, 0)   # un martes a media mañana (los invitados entran de 7 a 20)


@pytest.fixture(scope="module")
def aaa():
    """aaa-1 en un puerto libre de 127.0.0.1, con el reloj fijo."""
    with Laboratorio() as lab:
        servidor, puerto, _ = lab.servidor(silencio=True, reloj=lambda: DIA)
        yield servidor, puerto


def test_empleada_entra_a_su_vlan(aaa):
    _, puerto = aaa
    r, _ = rc.autenticar("mariela", "mariela-lab-2026", nas="AP-SEDE-07", ssid="FibraEjemplo-Sede", puerto=puerto)
    assert r.codigo == ACCESS_ACCEPT
    assert r.obtener("Tunnel-Private-Group-Id") == "110"
    assert r.obtener("Tunnel-Type") == 13 and r.obtener("Tunnel-Medium-Type") == 6


def test_contrasena_equivocada(aaa):
    _, puerto = aaa
    r, _ = rc.autenticar("mariela", "otra", nas="AP-SEDE-07", ssid="FibraEjemplo-Sede", puerto=puerto)
    assert r.codigo == ACCESS_REJECT


def test_invitado_solo_por_su_ssid(aaa):
    _, puerto = aaa
    r, _ = rc.autenticar("invitado-0412", "bienvenido-0412", nas="AP-SEDE-07", ssid="FibraEjemplo-Invitados", puerto=puerto)
    assert r.codigo == ACCESS_ACCEPT and r.obtener("Tunnel-Private-Group-Id") == "900"
    r, _ = rc.autenticar("invitado-0412", "bienvenido-0412", nas="AP-SEDE-07", ssid="FibraEjemplo-Sede", puerto=puerto)
    assert r.codigo == ACCESS_REJECT


def test_impresora_por_mab(aaa):
    _, puerto = aaa
    mac = "a0-b1-c2-d3-e4-f5"
    r, _ = rc.autenticar(mac, mac, nas="SW-SEDE-3", mac=mac.upper(), puerto=puerto)
    assert r.codigo == ACCESS_ACCEPT and r.obtener("Tunnel-Private-Group-Id") == "140"
    r, _ = rc.autenticar(mac, mac, nas="AP-SEDE-07", mac=mac.upper(), ssid="FibraEjemplo-Sede", puerto=puerto)
    assert r.codigo == ACCESS_REJECT, "una impresora no entra por el Wi-Fi"


def test_tecnico_con_segundo_factor(aaa):
    servidor, puerto = aaa
    r, _ = rc.autenticar("jorge", "jorge-lab-2026", nas="VPN-1", puerto=puerto)
    assert r.codigo == ACCESS_CHALLENGE and r.tiene("State")
    codigo = pyotp.TOTP(servidor.sede.usuarios["jorge"].totp).at(DIA)
    r, _ = rc.autenticar("jorge", "jorge-lab-2026", nas="VPN-1", puerto=puerto, codigo=codigo)
    assert r.codigo == ACCESS_ACCEPT and r.obtener("Framed-Pool") == "vpn-tecnicos"
    r, _ = rc.autenticar("jorge", "jorge-lab-2026", nas="VPN-1", puerto=puerto, codigo=codigo)
    assert r.codigo == ACCESS_REJECT, "el mismo código no vale dos veces (RFC 6238)"
    viejo = pyotp.TOTP(servidor.sede.usuarios["jorge"].totp).at(DIA - timedelta(minutes=5))
    r, _ = rc.autenticar("jorge", "jorge-lab-2026", nas="VPN-1", puerto=puerto, codigo=viejo)
    assert r.codigo == ACCESS_REJECT


def test_ventas_no_entra_a_la_vpn(aaa):
    _, puerto = aaa
    r, _ = rc.autenticar("andres", "andres-lab-2026", nas="VPN-1", puerto=puerto)
    assert r.codigo == ACCESS_REJECT


def test_respuestas_firmadas_con_message_authenticator(aaa):
    _, puerto = aaa
    r, _ = rc.autenticar("graciela", "graciela-lab-2026", puerto=puerto, exigir_ma_respuesta=True)
    assert r.atributos[0][0] == 80, "Message-Authenticator va primero (defensa contra Blast-RADIUS)"
