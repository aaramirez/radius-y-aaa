# Capturas para Wireshark

Capturas **públicas** de RADIUS, EAP, TACACS+ y Diameter para abrir en [Wireshark](https://www.wireshark.org/). No se copian aquí: se descargan de sus sitios. Todos los enlaces respondieron (código 200) el 2026-12-01.

## De la wiki de Wireshark (SampleCaptures)

Página: <https://wiki.wireshark.org/SampleCaptures>

| Captura | Qué tiene | Capítulos |
|---|---|---|
| [radius_localhost.pcapng](https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/radius_localhost.pcapng) | FreeRADIUS y `radtest` en la misma máquina: EAP-MD5 rechazado y aceptado, PAP, CHAP, una contraseña mala y un cliente con el secreto equivocado al que el servidor **no responde**. El secreto es `testing123`. | 03, 05 |
| [wpa-eap-tls.pcap.gz](https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/wpa-eap-tls.pcap.gz) | Wi-Fi 802.11 con WPA-EAP: el EAP-TLS por EAPOL y el saludo de 4 pasos. La página da las PMK para descifrarlo. | 09, 10 |
| [eapol-mka.pcap](https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/eapol-mka.pcap) | EAPOL en una red cableada (MKA, el acuerdo de claves de MACsec). | 10 |
| [ldap-and-search.pcap](https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/ldap-and-search.pcap) | Una búsqueda LDAP. | 14 |

## Del repositorio de pruebas de Wireshark

Son capturas **sintéticas**: Wireshark las usa para probar sus disectores, así que traen muchos tipos de mensaje en pocos paquetes. Sirven para ver cómo se ve cada campo, no como ejemplo de una red real.

| Captura | Qué tiene | Capítulos |
|---|---|---|
| [radius_coverage.pcap.gz](https://gitlab.com/wireshark/wireshark/-/raw/master/test/captures/radius_coverage.pcap.gz) | Muchos atributos RADIUS distintos. | 03, 04 |
| [eap_coverage.pcap.gz](https://gitlab.com/wireshark/wireshark/-/raw/master/test/captures/eap_coverage.pcap.gz) | Muchos métodos y mensajes EAP. | 08 |
| [wpa2-ft-eap.pcapng.gz](https://gitlab.com/wireshark/wireshark/-/raw/master/test/captures/wpa2-ft-eap.pcapng.gz) | WPA2-Enterprise con roaming rápido (802.11r). | 10 |
| [wpa3-suiteb-192.pcapng.gz](https://gitlab.com/wireshark/wireshark/-/raw/master/test/captures/wpa3-suiteb-192.pcapng.gz) | WPA3-Enterprise de 192 bits. | 10 |
| [tacacs_coverage.pcap.gz](https://gitlab.com/wireshark/wireshark/-/raw/master/test/captures/tacacs_coverage.pcap.gz) | Mensajes TACACS+. | 12 |
| [diameter_coverage.pcapng.gz](https://gitlab.com/wireshark/wireshark/-/raw/master/test/captures/diameter_coverage.pcapng.gz) | Mensajes Diameter de varias aplicaciones. | 13 |

La wiki de Wireshark no tiene una captura de ejemplo de Diameter ni de TACACS+ (sus páginas [RADIUS](https://wiki.wireshark.org/RADIUS) y [Diameter](https://wiki.wireshark.org/Diameter) explican los filtros). Por eso, además:

## Tu propia captura del laboratorio

```
python -m capturas.generar_pcap
```

Escribe `salida/aaa-ejemplo.pcap` con tráfico armado por el propio proyecto: PAP aceptado y rechazado, CHAP, contabilidad (`Start` y `Stop`), un CoA a la VLAN 999, un login de TACACS+ con un comando permitido y uno negado, y un cobro completo por Gy. Usa los puertos estándar (RADIUS 1812, 1813 y 3799; TACACS+ 49; Diameter 3868) para que Wireshark los reconozca solo.

En Wireshark: **Editar > Preferencias > Protocols > RADIUS > Shared secret** = `testing123` para ver la contraseña PAP descifrada, y **TACACS+ > Encryption key** = `lab-clave-tacacs` para ver los cuerpos de TACACS+ en claro. Filtros útiles: `radius`, `radius.code == 3`, `eapol`, `tacplus`, `diameter.cmd.code == 272`.

**Qué observar:** en RADIUS solo `User-Password` va oculta; el resto de los atributos se lee tal cual. En TACACS+, sin la clave el cuerpo entero es ilegible pero la cabecera no.
