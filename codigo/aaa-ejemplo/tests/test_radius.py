"""Pruebas del núcleo de RADIUS: vectores de los RFC, paquetes, firmas, CHAP y MS-CHAPv2."""
from __future__ import annotations

import os

from pyrad.dictionary import Dictionary
from pyrad.packet import AuthPacket

from radius import autenticador as A
from radius import chap
from radius.diccionario import cargar, rutas
from radius.paquete import ACCESS_REQUEST, Paquete, mapa_de_bytes

# RFC 2865, sección 7.1: «nemo» con la contraseña «arctangent» y el secreto «xyzzy5461»
AUT_7_1 = bytes.fromhex("0f403f9473978057bd83d5cb98f4227a")
ACCEPT_7_1 = bytes.fromhex("0200002686fe220e7624ba2a1005f6bf9b55e0b20606000000010f06000000000e06c0a80103")


def test_rfc2865_user_password():
    oculta = A.ocultar_clave("arctangent", b"xyzzy5461", AUT_7_1)
    assert oculta.hex() == "0dbe708d93d413ce3196e43f782a0aee"
    assert A.revelar_clave(oculta, b"xyzzy5461", AUT_7_1) == b"arctangent"


def test_rfc2865_autenticador_de_respuesta():
    assert A.verificar_respuesta(ACCEPT_7_1, AUT_7_1, b"xyzzy5461") == (True, "firma correcta")
    assert not A.verificar_respuesta(ACCEPT_7_1, AUT_7_1, b"otro")[0]


def test_clave_larga_varios_bloques():
    aut = os.urandom(16)
    clave = "una-contraseña-de-más-de-dieciséis-bytes-y-más"
    assert A.revelar_clave(A.ocultar_clave(clave, b"s", aut), b"s", aut).decode() == clave


def test_ida_y_vuelta_con_vsa_y_tunel():
    p = Paquete(ACCESS_REQUEST, 9, os.urandom(16))
    p.agregar("User-Name", "graciela").agregar("Tunnel-Private-Group-Id", "130").agregar("Tunnel-Type", "VLAN")
    p.agregar("W-Perfil-Wifi", "empleado").agregar("W-Rol-Admin", "administrador").agregar("NAS-IP-Address", "10.10.60.17")
    q = Paquete.de_bytes(p.a_bytes())
    assert q.obtener("User-Name") == "graciela"
    assert q.obtener("Tunnel-Private-Group-Id") == "130" and q.obtener("Tunnel-Type") == 13
    assert q.obtener("W-Perfil-Wifi") == "empleado" and q.obtener("W-Rol-Admin") == 15
    assert q.obtener("NAS-IP-Address") == "10.10.60.17"
    assert [d for _, _, d in mapa_de_bytes(p.a_bytes())][:4][0].startswith("código = 1")


def test_message_authenticator_interopera_con_pyrad():
    secreto = b"testing123"
    p = Paquete(ACCESS_REQUEST, 5)
    p.agregar("User-Name", "graciela").agregar("NAS-Identifier", "radclient")
    datos = A.armar_pedido(p, secreto, clave="graciela-lab-2026")
    assert A.verificar_ma(datos, secreto) is True
    q = AuthPacket(secret=secreto, dict=Dictionary(*rutas()), packet=datos)
    assert q.verify_message_authenticator()
    assert q.PwDecrypt(q["User-Password"][0]) == "graciela-lab-2026"


def test_pedido_contable_firmado():
    p = Paquete(4, 1)
    p.agregar("Acct-Status-Type", "Start").agregar("Acct-Session-Id", "X-1")
    datos = A.armar_pedido_contable(p, b"s", con_ma=True)
    assert A.verificar_pedido_contable(datos, b"s")
    assert not A.verificar_pedido_contable(datos, b"otro")


def test_mppe_ida_y_vuelta():
    clave, aut = os.urandom(32), os.urandom(16)
    assert A.descifrar_mppe(A.cifrar_mppe(clave, b"s", aut), b"s", aut) == clave


def test_md4_y_rfc2759():
    assert chap.md4(b"").hex() == "31d6cfe0d16ae931b73c59d7e0c089c0"
    assert chap.md4(b"abc").hex() == "a448017aaf21d8525fc10ae87aa6729d"
    ac = bytes.fromhex("5B5D7C7D7B3F2F3E3C2C602132262628")
    pc = bytes.fromhex("21402324255E262A28295F2B3A337C7E")
    assert chap.hash_nt("clientPass").hex() == "44ebba8d5312b8d611474411f56989ae"
    nt = chap.respuesta_nt(ac, pc, "User", "clientPass")
    assert nt.hex() == "82309ecd8d708b5ea08faa3981cd83544233114a3d85d6df"
    assert chap.respuesta_del_autenticador(chap.hash_nt("clientPass"), nt, pc, ac, "User") == \
        "S=407A5589115FD0D6209F510FE9C04566932CDA56"
    assert chap.recuperar_ultimos_dos_bytes(chap.hash_del_desafio(pc, ac, "User"), nt) == chap.hash_nt("clientPass")[14:]


def test_chap_y_diccionario():
    d = os.urandom(16)
    v = chap.chap_password(3, "wifi2026", d)
    assert chap.chap_verificar(v, "wifi2026", d) and not chap.chap_verificar(v, "otra", d)
    assert chap.atacar_chap_con_diccionario(v, d, ["a", "wifi2026"]) == "wifi2026"


def test_diccionario_marca_w():
    dic = cargar()
    a = dic.atributo("W-Perfil-Wifi")
    assert a.fabricante == 4000000003 and a.numero == 1
    assert dic.nombre((4000000003, 99)) == "Vendor-4000000003-Attr-99"
