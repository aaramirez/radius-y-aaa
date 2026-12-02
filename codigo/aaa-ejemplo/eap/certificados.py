"""Certificados de LABORATORIO para el recorrido EAP-TLS (capítulos 02 y 09).

Se generan en el momento, con la biblioteca `cryptography`, y se borran al terminar:
- una autoridad propia, «CA de laboratorio de Fibra Ejemplo»;
- el certificado del servidor aaa.fibraejemplo.example (lo presentan aaa-1 y aaa-2);
- el certificado de la laptop de Graciela (identidad de equipo y de usuario);
- y, para el gemelo malvado, una «CA falsa» con otro certificado aaa.fibraejemplo.example que no firmó nuestra CA.

Nunca uses estos certificados fuera del laboratorio. La clave pública y la PKI por
dentro están en el curso «Criptografía».
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

SERVIDOR = "aaa.fibraejemplo.example"  # un solo nombre para los dos servidores (capítulos 09 y 15)
LAPTOP = "laptop-graciela.fibraejemplo.example"


def _nombre(cn: str, org: str = "Fibra Ejemplo (laboratorio)") -> x509.Name:
    return x509.Name([x509.NameAttribute(NameOID.ORGANIZATION_NAME, org), x509.NameAttribute(NameOID.COMMON_NAME, cn)])


def _certificado(sujeto, clave_publica, emisor, clave_emisor, es_ca=False, dns=None, uso=None, dias=365, inicio=None):
    inicio = inicio or dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=5)
    b = (x509.CertificateBuilder().subject_name(sujeto).issuer_name(emisor).public_key(clave_publica)
         .serial_number(x509.random_serial_number()).not_valid_before(inicio)
         .not_valid_after(inicio + dt.timedelta(days=dias))
         .add_extension(x509.BasicConstraints(ca=es_ca, path_length=None), critical=True))
    if dns:
        b = b.add_extension(x509.SubjectAlternativeName([x509.DNSName(dns)]), critical=False)
    if uso:
        b = b.add_extension(x509.ExtendedKeyUsage([uso]), critical=False)
    if es_ca:
        b = b.add_extension(x509.KeyUsage(digital_signature=True, key_cert_sign=True, crl_sign=True,
                                          content_commitment=False, key_encipherment=False, data_encipherment=False,
                                          key_agreement=False, encipher_only=False, decipher_only=False), critical=True)
    return b.sign(clave_emisor, hashes.SHA256())


def _guardar(carpeta: Path, nombre: str, cert, clave=None) -> Path:
    ruta = carpeta / f"{nombre}.pem"
    datos = cert.public_bytes(serialization.Encoding.PEM)
    if clave is not None:
        datos += clave.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                     serialization.NoEncryption())
    ruta.write_bytes(datos)
    return ruta


def generar(carpeta: str | Path, servidor_vencido: bool = False) -> dict[str, Path]:
    """Genera todo en `carpeta` y devuelve las rutas: ca, servidor, laptop, ca_falsa, servidor_falso.

    Con `servidor_vencido`, el certificado del servidor venció ayer (capítulo 16: un reclamo clásico).
    """
    carpeta = Path(carpeta)
    clave_ca = ec.generate_private_key(ec.SECP256R1())
    ca = _certificado(_nombre("CA de laboratorio de Fibra Ejemplo"), clave_ca.public_key(),
                      _nombre("CA de laboratorio de Fibra Ejemplo"), clave_ca, es_ca=True, dias=3650)
    clave_srv = ec.generate_private_key(ec.SECP256R1())
    inicio = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=366) if servidor_vencido else None
    srv = _certificado(_nombre(SERVIDOR), clave_srv.public_key(), ca.subject, clave_ca, dns=SERVIDOR,
                       uso=ExtendedKeyUsageOID.SERVER_AUTH, inicio=inicio)
    clave_lap = ec.generate_private_key(ec.SECP256R1())
    lap = _certificado(_nombre(LAPTOP), clave_lap.public_key(), ca.subject, clave_ca, dns=LAPTOP,
                       uso=ExtendedKeyUsageOID.CLIENT_AUTH)
    clave_falsa = ec.generate_private_key(ec.SECP256R1())
    ca_falsa = _certificado(_nombre("CA falsa", "Atacante"), clave_falsa.public_key(), _nombre("CA falsa", "Atacante"),
                            clave_falsa, es_ca=True, dias=3650)
    clave_srv_falso = ec.generate_private_key(ec.SECP256R1())
    srv_falso = _certificado(_nombre(SERVIDOR, "Atacante"), clave_srv_falso.public_key(), ca_falsa.subject, clave_falsa,
                             dns=SERVIDOR, uso=ExtendedKeyUsageOID.SERVER_AUTH)
    return {
        "ca": _guardar(carpeta, "ca", ca),
        "servidor": _guardar(carpeta, "servidor", srv, clave_srv),
        "laptop": _guardar(carpeta, "laptop", lap, clave_lap),
        "ca_falsa": _guardar(carpeta, "ca_falsa", ca_falsa),
        "servidor_falso": _guardar(carpeta, "servidor_falso", srv_falso, clave_srv_falso),
    }


def resumen(ruta: Path) -> str:
    """«CN=... emitido por CN=..., vence ...» del primer certificado de un PEM."""
    cert = x509.load_pem_x509_certificate(Path(ruta).read_bytes())
    cn = cert.subject.get_attributes_for_oid(NameOID.COMMON_NAME)[0].value
    emisor = cert.issuer.get_attributes_for_oid(NameOID.COMMON_NAME)[0].value
    return f"«{cn}», emitido por «{emisor}», vence {cert.not_valid_after_utc:%Y-%m-%d}"
