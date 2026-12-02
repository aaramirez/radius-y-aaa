"""De la clave que deja EAP a la clave que cifra el Wi-Fi (capítulo 10).

    MSK (64 bytes, la deja EAP)  ->  PMK = sus primeros 32 bytes
    PMK + las dos MAC + dos números al azar (ANonce del punto de acceso, SNonce de la laptop)
        --PRF-384-->  PTK = KCK (16) | KEK (16) | TK (16)
    KCK firma (MIC) los mensajes del saludo de 4 pasos; TK cifra el tráfico (CCMP).

En WPA2/WPA3-Enterprise cada empleado tiene su propia MSK, así que su PMK y su PTK son
distintas aunque use el mismo punto de acceso. En WPA2-Personal la PMK sale de la clave
compartida (PBKDF2 de la frase y el SSID): todos los que saben la frase tienen la MISMA PMK.

    python -m eap.claves_wifi
"""
from __future__ import annotations

import hashlib
import hmac
import os


def prf(clave: bytes, etiqueta: bytes, datos: bytes, bits: int) -> bytes:
    """La PRF de IEEE 802.11 (con HMAC-SHA1), la que arma la PTK."""
    salida = b""
    for i in range((bits + 159) // 160):
        salida += hmac.new(clave, etiqueta + b"\x00" + datos + bytes([i]), hashlib.sha1).digest()
    return salida[:bits // 8]


def pmk_de_msk(msk: bytes) -> bytes:
    return msk[:32]


def pmk_de_frase(frase: str, ssid: str) -> bytes:
    """WPA2-Personal: PMK = PBKDF2-HMAC-SHA1(frase, SSID, 4096 vueltas, 32 bytes)."""
    return hashlib.pbkdf2_hmac("sha1", frase.encode(), ssid.encode(), 4096, 32)


def ptk(pmk: bytes, mac_ap: bytes, mac_sta: bytes, anonce: bytes, snonce: bytes) -> dict[str, bytes]:
    datos = min(mac_ap, mac_sta) + max(mac_ap, mac_sta) + min(anonce, snonce) + max(anonce, snonce)
    p = prf(pmk, b"Pairwise key expansion", datos, 384)
    return {"KCK": p[:16], "KEK": p[16:32], "TK": p[32:48]}


def mic(kck: bytes, mensaje: bytes) -> bytes:
    """El MIC de un mensaje EAPOL-Key (HMAC-SHA1 recortado a 16 bytes)."""
    return hmac.new(kck, mensaje, hashlib.sha1).digest()[:16]


def saludo_de_4_pasos(pmk_ap: bytes, pmk_sta: bytes, mac_ap: bytes, mac_sta: bytes, mostrar=print) -> bool:
    """Los cuatro mensajes, resumidos. Devuelve True si el punto de acceso acepta el MIC de la laptop."""
    anonce, snonce = os.urandom(32), os.urandom(32)
    mostrar(f"  1. AP -> laptop: ANonce {anonce.hex()[:16]}…")
    claves_sta = ptk(pmk_sta, mac_ap, mac_sta, anonce, snonce)
    mensaje2 = b"EAPOL-Key 2" + snonce  # simplificado: el mensaje real tiene más campos
    firma = mic(claves_sta["KCK"], mensaje2)
    mostrar(f"  2. laptop -> AP: SNonce {snonce.hex()[:16]}… + MIC {firma.hex()[:16]}… (firmado con su KCK)")
    claves_ap = ptk(pmk_ap, mac_ap, mac_sta, anonce, snonce)
    if not hmac.compare_digest(mic(claves_ap["KCK"], mensaje2), firma):
        mostrar("  2'. el AP calcula otro MIC: la laptop no tiene la misma PMK. Se corta aquí.")
        return False
    mostrar("  3. AP -> laptop: «instala las claves» + la clave de grupo (GTK) cifrada con la KEK")
    mostrar(f"  4. laptop -> AP: listo. TK de esta laptop: {claves_sta['TK'].hex()}")
    return True


def principal():
    mac_ap = bytes.fromhex("aabbcc006011")
    print("WPA2/WPA3-Enterprise: cada empleado trae su MSK de EAP (aquí, simuladas)")
    for nombre, mac in (("Graciela", "021a2b3c4d5e"), ("Mariela", "021a2b3c4d77")):
        msk = os.urandom(64)
        pmk = pmk_de_msk(msk)
        print(f"\n{nombre}: MSK {msk.hex()[:16]}…  PMK {pmk.hex()[:16]}…")
        saludo_de_4_pasos(pmk, pmk, mac_ap, bytes.fromhex(mac))
    print("\nWPA2-Personal: la PMK sale de la frase y el SSID, igual para todos")
    for nombre in ("Graciela", "Mariela"):
        print(f"  {nombre}: PMK {pmk_de_frase('clave-de-la-oficina', 'FibraEjemplo-Sede').hex()[:32]}…")
    print("\nUn intruso con la PMK equivocada:")
    saludo_de_4_pasos(os.urandom(32), os.urandom(32), mac_ap, bytes.fromhex("021a2b3c4d99"))


if __name__ == "__main__":
    from radius.red import consola_utf8
    consola_utf8()
    principal()
