# aaa-ejemplo: el código del curso «RADIUS y AAA»

Proyecto de ejemplo del curso [RADIUS y AAA: autenticar, autorizar y contar](https://aaramirez.github.io/radius-y-aaa/). Es el sistema AAA corporativo de **Fibra Ejemplo**, el operador ficticio de los cursos de Telco, hecho en Python para leerlo de punta a punta:

- **RADIUS a mano**: paquetes con `struct`, el secreto compartido, `Message-Authenticator`, CHAP y MS-CHAPv2, un servidor (autenticación, contabilidad, segundo factor, VLAN dinámica), un proxy por realm con `Status-Server`, un cliente tipo `radclient` y un equipo de red simulado que obedece CoA y Disconnect.
- **EAP**: un EAP-TLS completo mensaje por mensaje, con un TLS de verdad en memoria, y de la clave de EAP a la clave del Wi-Fi.
- **TACACS+**: servidor y cliente mínimos según RFC 8907, con autorización por comando y contabilidad.
- **Diameter**: un simulador del cobro en línea de la red móvil (Gy) para leer cada mensaje.
- Un directorio LDAP simulado, capturas públicas para Wireshark, pruebas automáticas y la solución de la práctica de cada capítulo (`capNN/`).

> **Todo es de laboratorio.** Las contraseñas, secretos, semillas TOTP y certificados son inventados y lo dicen. Todo corre en tu computadora (`127.0.0.1`): nunca apuntes estos programas a servidores, redes o equipos ajenos. Sin Docker. Para una red real, FreeRADIUS, hostapd y tac_plus (carpeta `freeradius/`).

## Instalación

Necesitas Python 3.11 o más nuevo. Descarga y descomprime [aaa-ejemplo.zip](https://aaramirez.github.io/radius-y-aaa/aaa-ejemplo.zip) y, dentro de la carpeta `aaa-ejemplo`:

**Windows** (PowerShell):

```
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
```

**macOS y Linux**:

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

Todas las órdenes de este README se escriben **dentro de la carpeta `aaa-ejemplo`** y con el entorno activado. Si PowerShell no deja activar el entorno, usa `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` una vez, o llama directo a `.venv\Scripts\python.exe`.

Las soluciones (`python -m capNN.solucion`) levantan dentro del mismo programa los servidores que necesitan, en puertos libres: no hace falta abrir otras terminales. Las prácticas «a mano» usan varias terminales, cada una con el entorno activado.

## Mapa del proyecto

```
aaa-ejemplo/
  README.md            este archivo
  requirements.txt     pyrad, cryptography, pyotp, ldap3, pytest
  radius/
    paquete.py         armar y leer paquetes RADIUS a mano (cabecera, atributos, VSA, mapa de bytes)
    diccionario.py     el lector de diccionarios (formato FreeRADIUS)
    autenticador.py    ocultar User-Password, autenticador de respuesta, Message-Authenticator, claves MPPE
    chap.py            CHAP y MS-CHAPv2 (con MD4 propio) y la debilidad de MS-CHAPv2
    red.py             UDP con reintentos, servidores asyncio y los cuidados para Windows
    sede.py            usuarios, grupos, clientes y la política (qué atributos recibe cada uno)
    servidor.py        el servidor aaa-1: autenticación 1812, contabilidad 1813, CoA hacia 3799
    proxy.py           el proxy por realm con Status-Server (puerto 1912)
    radclient.py       el cliente de línea de comandos: auth, acct, coa, disconnect, status
    nas_simulado.py    un punto de acceso, switch o VPN simulado: autentica, cuenta y obedece CoA
    laboratorio.py     levanta servidores, proxies y equipos en puertos libres (lo usan soluciones y pruebas)
    datos/             dictionary (estándar, Microsoft y la marca W ficticia), sede.toml,
                       universidad.toml, realms.toml, realms-plaza.toml, realms-federacion.toml, palabras.txt
  eap/
    eap.py             paquetes EAP, EAP-TLS (fragmentos) y EAPOL
    certificados.py    CA, servidor y laptop de laboratorio (y los del gemelo malvado)
    recorrido_tls.py   el EAP-TLS completo, mensaje por mensaje
    negociar.py        la negociación del método con Nak
    claves_wifi.py     de la MSK a la PMK y la PTK (saludo de 4 pasos)
  tacacs/              protocolo.py, servidor.py (puerto 4949), cliente.py y politica.toml
  diameter/            mensajes.py (codificar y leer) y gy.py (el simulador de cobro en línea)
  directorio/          ldap_local.py: el directorio de la sede con ldap3 en modo simulado
  capturas/            README.md con capturas públicas verificadas y generar_pcap.py
  freeradius/          guía opcional para FreeRADIUS, hostapd, eapol_test y tac_plus (Linux, macOS o WSL)
  tests/               las pruebas automáticas (python -m pytest -q)
  cap01/ … cap16/      la solución de la práctica de cada capítulo
```

## Los datos del ejemplo

**Servidores y puertos** (todos en `127.0.0.1`):

| Pieza | Orden | Puertos |
|---|---|---|
| `aaa-1`, el RADIUS de la sede | `python -m radius.servidor` | 1812 (autenticación), 1813 (contabilidad) |
| `aaa-2`, el respaldo | `python -m radius.servidor --nombre aaa-2 --puerto 1822 --puerto-acct 1823` | 1822, 1823 |
| `radius-universidad`, otro dominio | `python -m radius.servidor --datos radius/datos/universidad.toml --puerto 1832 --puerto-acct 1833` | 1832, 1833 |
| `proxy-1`, el proxy por realm | `python -m radius.proxy` | 1912 |
| Equipo simulado (CoA) | `python -m radius.nas_simulado --nas AP-SEDE-07` | 3799 |
| `tacacs-1` | `python -m tacacs.servidor` | 4949 (el estándar es TCP 49; menor que 1024 pide permisos en Linux y macOS) |

**Equipos de red (clientes RADIUS)** en `radius/datos/sede.toml`. El servidor reconoce a cada uno por su `NAS-Identifier`, porque en tu computadora todos salen de `127.0.0.1` (en una red real, por su IP de origen):

| NAS | Tipo | IP de gestión | Secreto (de laboratorio) |
|---|---|---|---|
| `AP-SEDE-07` | punto de acceso del Wi-Fi corporativo | 10.10.60.17 | `lab-secreto-ap-sede` |
| `SW-SEDE-1` | switch del piso 1 (802.1X y MAB) | 10.10.60.21 | `lab-secreto-sw-sede-1` |
| `SW-SEDE-3` | switch del piso 3, el de la impresora | 10.10.60.23 | `lab-secreto-sw-sede-3` |
| `VPN-1` | concentrador VPN de los técnicos | 10.10.60.31 | `lab-secreto-vpn-1` |
| `VPN-2` | concentrador VPN de respaldo | 10.10.60.32 | `lab-secreto-vpn-2` |
| `RT-LAB-1` | router que usa RADIUS para su consola | 10.10.60.41 | `lab-secreto-rt-lab` |
| `AP-PLAZA-1` | Wi-Fi público de una plaza (OpenRoaming) | 10.10.70.11 | `lab-secreto-ap-plaza` |
| `radclient` | el cliente de pruebas | 10.10.60.250 | `testing123` (débil a propósito) |
| `proxy-1` | el proxy (pedidos reenviados) | 10.10.60.5 | `lab-secreto-proxy-aaa` |

**Usuarios** (contraseña de laboratorio entre paréntesis) y lo que reciben:

| Usuario | Grupo | VLAN | Guarda la contraseña | Notas |
|---|---|---|---|---|
| `graciela` (`graciela-lab-2026`) | ti | 130 | en claro | administra el directorio y el Wi-Fi de la sede |
| `irene` (`irene-lab-2026`) | seguridad | 130 | PBKDF2 (solo PAP) | dueña del sistema AAA |
| `mariela` (`mariela-lab-2026`) | finanzas | 110 | en claro | empleada de la sede |
| `andres` (`andres-lab-2026`) | ventas | 110 | en claro | vendedor de tienda |
| `rodrigo`, `daniela` (`rodrigo-lab-2026`, `daniela-lab-2026`) | noc | 120 | en claro | VPN con segundo factor |
| `beatriz` (`beatriz-lab-2026`) | noc | 120 | hash NT (PAP y MS-CHAPv2) | VPN con segundo factor |
| `jorge`, `marta`, `raul` (`jorge-lab-2026`…) | tecnicos | 110 | en claro | VPN con segundo factor (TOTP) |
| `invitado-0412` (`bienvenido-0412`) | invitados | 900 | en claro | solo por el SSID `FibraEjemplo-Invitados` y de 7:00 a 20:00 |
| `a0-b1-c2-d3-e4-f5` | impresoras | 140 | la propia MAC | MAB, solo por un switch |

Otras VLAN: 150 voz (los teléfonos IP del capítulo 10; el equipo simulado la conoce y acepta un CoA hacia ella, pero ningún usuario de `sede.toml` la recibe) y 999 cuarentena (la usan el CoA y el perfilado). El SSID de los empleados es `FibraEjemplo-Sede`. En la VPN, el grupo recibe `Framed-Pool` `vpn-<grupo>` y su `Filter-Id`. La «marca W» es un fabricante **ficticio** de switches y puntos de acceso (número 4000000003) con los atributos `W-Perfil-Wifi`, `W-ACL`, `W-Rol-Admin`, `W-Perfil-Equipo` y `W-Ancho-Banda-Kbps` (`radius/datos/dictionary.marca_w`). En TACACS+ (`tacacs/politica.toml`): `jorge` es técnico, `daniela` operadora, `rodrigo` ingeniero y `beatriz` jefa de turno; la clave equipo-servidor es `lab-clave-tacacs`.

Cada servidor deja una línea JSON por evento en `registros/` (por ejemplo `registros/aaa-1.jsonl` y `registros/aaa-1-contabilidad.jsonl`). Las soluciones escriben en `salida/`. Las dos carpetas se pueden borrar cuando quieras.

---

## Capítulo 01 · Quién eres, qué puedes y cuánto usaste

**Práctica: las tres preguntas en el registro.** Levanta el servidor y conecta a una empleada desde el punto de acceso simulado; mira qué línea responde cada pregunta.

Terminal 1:

```
python -m radius.servidor
```

Terminal 2:

```
python -m radius.nas_simulado --nas AP-SEDE-07 --usuario mariela:mariela-lab-2026 --interim 5 --duracion 15
```

O todo junto, con las cinco puertas de Fibra Ejemplo:

```
python -m cap01.solucion
```

**Qué observar:** el `Access-Request` responde «quién eres» (autenticación); los atributos del `Access-Accept` (VLAN 110, `Filter-Id`, `Session-Timeout`) responden «qué puedes» (autorización); el `Start`, los `Interim-Update` y el `Stop` responden «cuánto usaste» (contabilidad). Las tres viajan juntas en RADIUS, pero cada una deja su propia línea. En la solución, la misma persona recibe cosas distintas en cada puerta.

## Capítulo 02 · Probar quién eres

**Práctica 1: desafío y respuesta.** Calcula una respuesta CHAP y prueba qué puede hacer un espía con ella.

```
python -m cap02.solucion
```

**Qué observar:** la contraseña no viaja en CHAP, pero con el desafío y la respuesta capturados un diccionario la encuentra si es débil. En MS-CHAPv2, los dos últimos bytes del hash NT salen en unas 65.536 pruebas (menos de un segundo) porque el tercer bloque DES tiene 5 bytes en cero: el resto equivale a romper claves DES de 56 bits.

**Práctica 2: el dilema del almacén.** La solución también prueba PAP, CHAP y MS-CHAPv2 contra tres usuarias que guardan su contraseña de forma distinta (`graciela` en claro, `beatriz` con hash NT, `irene` con PBKDF2). A mano:

```
python -m radius.radclient auth irene irene-lab-2026 --metodo chap
```

**Qué observar:** con la contraseña en claro funcionan los tres métodos; con hash NT, PAP y MS-CHAPv2; con PBKDF2, solo PAP. Elegir cómo se guarda es elegir qué métodos quedan y qué se puede robar.

## Capítulo 03 · El paquete RADIUS

**Práctica 1: arma y lee un Access-Request a mano.**

```
python -m cap03.solucion
```

**Qué observar:** los 20 bytes de cabecera (código 1, identificador, longitud y autenticador al azar), cada atributo como tipo-largo-valor y `User-Password` ilegible. El mismo pedido armado con `struct` y con `pyrad` mide lo mismo, y el servidor acepta los dos.

**Práctica 2: el pedido contra el servidor, con sus bytes.** Terminal 1: `python -m radius.servidor --detalle`. Terminal 2:

```
python -m radius.radclient auth graciela graciela-lab-2026 --hex
python -m radius.radclient auth graciela graciela-lab-2026 --metodo chap --hex
python -m radius.radclient auth graciela clave-mala
```

Para ver reintentos, detén el servidor (Ctrl+C) y repite la primera orden.

**Qué observar:** el identificador de la respuesta es el del pedido; sin servidor, `radclient` repite **los mismos bytes** tres veces y se rinde. Con `--detalle` el servidor muestra las etapas `authorize`, `authenticate` y `post-auth`. Para verlo en Wireshark, abre `radius_localhost.pcapng` (capturas/README.md) o genera tu propia captura con `python -m capturas.generar_pcap`.

## Capítulo 04 · Autorizar con atributos

**Práctica 1: VLAN dinámica y atributos de la marca W.** Con el servidor levantado:

```
python -m radius.radclient auth mariela mariela-lab-2026 --nas AP-SEDE-07 --ssid FibraEjemplo-Sede
python -m radius.radclient auth rodrigo rodrigo-lab-2026 --nas SW-SEDE-1
python -m radius.radclient auth invitado-0412 bienvenido-0412 --nas AP-SEDE-07 --ssid FibraEjemplo-Sede
python -m radius.radclient auth graciela graciela-lab-2026 --nas RT-LAB-1
```

O la solución, que recorre empleados y lugares y lee un VSA con y sin diccionario:

```
python -m cap04.solucion
```

**Qué observar:** los tres atributos `Tunnel-*` de RFC 3580 siempre juntos (VLAN 110, 120…); el invitado rechazado por el SSID equivocado (o por la hora); en el router, `Service-Type = Administrative-User` y `W-Rol-Admin`. Sin el diccionario de la marca W, un VSA es `Vendor-4000000003-Attr-1` y bytes sueltos.

## Capítulo 05 · El secreto compartido y sus grietas

**Práctica 1: exigir Message-Authenticator.** Terminal 1:

```
python -m radius.servidor --exigir-ma
```

Terminal 2:

```
python -m radius.radclient auth graciela graciela-lab-2026
python -m radius.radclient auth graciela graciela-lab-2026 --sin-ma
python -m radius.radclient auth graciela graciela-lab-2026 --secreto otro-secreto
```

**Qué observar:** el pedido sin `Message-Authenticator` no recibe respuesta: el servidor lo **descarta en silencio** y lo anota («se exige: defensa contra Blast-RADIUS»); con otro secreto pasa lo mismo («Message-Authenticator inválido»). Sin `--exigir-ma`, el servidor acepta el pedido sin firma. Las respuestas del servidor siempre traen `Message-Authenticator` primero.

**Práctica 2: atacante en el camino y adivinar el secreto.**

```
python -m cap05.solucion
```

**Qué observar:** una respuesta alterada sin el secreto no pasa la verificación del autenticador. En la simulación de Blast-RADIUS (el atacante consigue un autenticador válido, aquí con una trampa del laboratorio), el cliente que no exige `Message-Authenticator` acepta el `Access-Accept` falso y el que lo exige lo rechaza. El ataque de diccionario contra **un par pedido-respuesta propio** encuentra `testing123` y una palabra común en milisegundos, y no encuentra un secreto aleatorio largo; la solución estima cuánto tardaría por fuerza bruta.

## Capítulo 06 · Contar y cambiar en caliente

**Práctica 1: línea de tiempo de una sesión.** Terminal 1: `python -m radius.servidor`. Terminal 2:

```
python -m radius.nas_simulado --nas AP-SEDE-07 --usuario mariela:mariela-lab-2026 --usuario rodrigo:rodrigo-lab-2026 --interim 5 --duracion 30
python -m radius.nas_simulado --nas AP-SEDE-07 --usuario mariela:mariela-lab-2026 --interim 5 --reiniciar-a 12
```

**Qué observar:** `Start`, `Interim-Update` con contadores que crecen y `Stop`. `Acct-Input-Octets` es lo que el equipo **recibió del usuario** (su subida) y `Acct-Output-Octets` lo que **le envió** (su bajada), RFC 2866; pasados los 4 GiB se suman los `Gigawords` (RFC 2869). Con `--reiniciar-a`, el equipo pierde las sesiones sin `Stop` y manda `Accounting-On`: el servidor cierra las huérfanas. Todo queda en `registros/aaa-1-contabilidad.jsonl`.

**Práctica 2: cuarentena en caliente.** Deja el equipo simulado corriendo (`--duracion 120`), copia el `Acct-Session-Id` que muestra (por ejemplo `AP7-000001`) y, en una tercera terminal:

```
python -m radius.radclient coa --nas AP-SEDE-07 --sesion AP7-000001 --vlan 999
python -m radius.radclient coa --nas AP-SEDE-07 --sesion AP7-000001 --vlan 4000
python -m radius.radclient disconnect --nas AP-SEDE-07 --sesion AP7-000001
```

O todo junto: `python -m cap06.solucion`.

**Qué observar:** con el CoA la sesión **sigue abierta** en la VLAN 999 (el usuario no se desconecta); una VLAN que no existe en el equipo recibe `CoA-NAK` con `Error-Cause = Invalid-Attribute-Value`; con el Disconnect la sesión se cierra y llega un `Stop` con causa `Admin-Reset`. Una sesión que no existe recibe `Session-Context-Not-Found`.

## Capítulo 07 · Proxies, realms y RadSec

**Práctica 1: enruta el pedido.** Cuatro terminales: `python -m radius.servidor`, `python -m radius.servidor --nombre aaa-2 --puerto 1822 --puerto-acct 1823`, `python -m radius.servidor --datos radius/datos/universidad.toml --puerto 1832 --puerto-acct 1833` y `python -m radius.proxy`. En una quinta:

```
python -m radius.radclient auth graciela@fibraejemplo.example graciela-lab-2026 --servidor 127.0.0.1:1912
python -m radius.radclient auth estudiante-01@universidad.example estudiante-lab-2026 --servidor 127.0.0.1:1912
python -m radius.radclient auth alguien@otro.example x --servidor 127.0.0.1:1912
```

**Qué observar:** el proxy elige el destino por lo que va después de la arroba (`radius/datos/realms.toml`); el usuario de la universidad se autentica en SU servidor y Fibra Ejemplo nunca ve su contraseña en claro más allá del salto (el proxy la destapa con un secreto y la tapa con otro); el dominio sin dueño se rechaza en el proxy mismo.

**Práctica 2: se cae un servidor.** Detén `aaa-1` (Ctrl+C) y repite la primera orden varias veces; luego reinicia el proxy con `python -m radius.proxy --sin-status-server` y vuelve a probar. O todo junto:

```
python -m cap07.solucion
```

**Qué observar:** con `Status-Server` el proxy marca caído a `aaa-1` por su cuenta y pasa a `aaa-2` perdiendo uno o ningún pedido; sin `Status-Server` solo se entera perdiendo un pedido real, y cada cierto tiempo lo vuelve a probar a ciegas y pierde otro. RadSec (RADIUS sobre TLS) no está implementado: se ve en el capítulo y en `freeradius/`.

## Capítulo 08 · EAP

**Práctica 1: negocia el método.**

```
python -m eap.negociar --servidor TLS,PEAP --usuario TLS
python -m eap.negociar --servidor TLS,PEAP --usuario PEAP,TTLS
python -m eap.negociar --servidor TLS --usuario PEAP,TTLS
```

**Qué observar:** si el usuario no acepta lo que propone el servidor contesta un `Nak` con lo que sí puede; el acuerdo llega en la ronda siguiente o termina en `EAP-Failure`.

**Práctica 2: el sobre dentro de RADIUS.**

```
python -m cap08.solucion
```

**Qué observar:** el `EAP-Response/Identity` con `anonymous@fibraejemplo.example` dentro del atributo `EAP-Message`; un EAP de 3.000 bytes partido en atributos de 253; y que un pedido con EAP sin `Message-Authenticator` se descarta siempre (RFC 3579 lo exige).

## Capítulo 09 · EAP-TLS, PEAP y EAP-TTLS

**Práctica 1: EAP-TLS paso a paso.**

```
python -m eap.recorrido_tls
python -m eap.recorrido_tls --tls12
python -m eap.recorrido_tls --hex
```

**Qué observar:** EAPOL-Start, la identidad externa anónima, `EAP-TLS Start`, el saludo TLS en fragmentos (banderas L y M, con ACK vacíos), el byte `0x00` de RFC 9190 al final de TLS 1.3 y el `Access-Accept` con `EAP-Success`, las claves `MS-MPPE` y la VLAN 130 de Graciela. En TLS 1.2 el certificado de la laptop viaja a la vista; en TLS 1.3, cifrado. El TLS es real; la MSK es simulada (ver el encabezado del archivo).

**Práctica 2: el punto de acceso falso.**

```
python -m eap.recorrido_tls --servidor-falso
python -m eap.recorrido_tls --servidor-falso --sin-validar
python -m cap09.solucion
```

**Qué observar:** si la laptop valida el certificado, rechaza al servidor falso («unable to get local issuer certificate») y no pasa nada; si no valida, se une a la red del atacante. Con EAP-TLS el atacante no obtiene ninguna contraseña; la solución muestra que con PEAP sin validar se lleva el MS-CHAPv2 y un diccionario encuentra la contraseña débil.

## Capítulo 10 · 802.1X en Wi-Fi y switches

**Práctica 1: abre el puerto.** Con el servidor levantado:

```
python -m radius.radclient auth rodrigo rodrigo-lab-2026 --nas SW-SEDE-3
python -m radius.radclient auth a0-b1-c2-d3-e4-f5 a0-b1-c2-d3-e4-f5 --nas SW-SEDE-3 --mac A0-B1-C2-D3-E4-F5
python -m radius.radclient auth 02-99-88-77-66-55 02-99-88-77-66-55 --nas SW-SEDE-3 --mac 02-99-88-77-66-55
```

**Qué observar:** la persona entra por 802.1X a su VLAN; la impresora entra por MAB a la 140; el equipo desconocido es rechazado.

**Práctica 2: falsifica la MAC.** Reinicia el servidor con `python -m radius.servidor --perfilado` y:

```
python -m radius.radclient auth a0-b1-c2-d3-e4-f5 a0-b1-c2-d3-e4-f5 --nas SW-SEDE-3 --mac A0-B1-C2-D3-E4-F5 --atributo W-Perfil-Equipo=laptop-windows
```

**Qué observar:** sin perfilado, una laptop con la MAC copiada de la impresora entra a la VLAN de impresoras; con perfilado, el servidor ve que el equipo no parece una impresora y la manda a cuarentena (999). Una MAC no es una identidad.

**Práctica 3: de EAP a la clave del Wi-Fi.**

```
python -m eap.claves_wifi
python -m cap10.solucion
```

**Qué observar:** cada empleado sale de EAP con su propia MSK, y de ahí su propia PMK y su propia clave de cifrado (TK); con WPA2-Personal todos comparten la misma PMK. Con una PMK equivocada el MIC del mensaje 2 no coincide y el saludo se corta.

## Capítulo 11 · eduroam y OpenRoaming

**Práctica: viaja con tu identidad.**

```
python -m cap11.solucion
```

**Qué observar:** una estudiante de `universidad.example` se conecta en una plaza de Fibra Ejemplo: su pedido va del `AP-PLAZA-1` al proxy de la plaza, de ahí al proxy de la federación (`radius/datos/realms-federacion.toml`) y de ahí a su universidad, y la respuesta vuelve por el mismo camino (cada proxy quita su `Proxy-State`). El proxy de la plaza agrega `Operator-Name` y la universidad devuelve un `Chargeable-User-Identity`, un seudónimo estable que no revela quién es. Un cliente de Fibra Ejemplo en la misma plaza se queda en casa.

## Capítulo 12 · TACACS+

**Práctica 1: escribe la política.** Terminal 1: `python -m tacacs.servidor --detalle`. Terminal 2:

```
python -m tacacs.cliente --usuario daniela --clave daniela-lab-2026 --equipo OLT-NORTE-1 "show ont info 0/5/3" "configure terminal"
python -m tacacs.cliente --usuario rodrigo --clave rodrigo-lab-2026 --equipo AGR-NORTE-1 "show ip route" "configure terminal" "no ip route 10.30.0.0 255.255.0.0 10.10.1.2" "reload"
python -m tacacs.cliente --usuario beatriz --clave beatriz-lab-2026 --equipo CORE-1 "reload" "write erase"
python -m tacacs.cliente --usuario jorge --clave jorge-lab-2026 --equipo OLT-NORTE-1 --mostrar-bytes "show version"
```

**Qué observar:** cada comando es una conversación de autorización aparte; la operadora puede mirar pero no configurar, el ingeniero cambia rutas pero no reinicia y nadie borra la configuración. Todo queda en `registros/tacacs-1-contabilidad.jsonl`. Con `--mostrar-bytes` se ve la cabecera a la vista y el cuerpo ofuscado con MD5; cambia `tacacs/politica.toml` y vuelve a probar.

**Práctica 2: ¿quién cambió esto?**

```
python -m cap12.solucion
```

**Qué observar:** la solución genera una noche de contabilidad simulada (`salida/tacacs-noche.jsonl`) en la que el `AGR-NORTE-1` pierde una ruta a las 3 de la mañana, y encuentra el comando, la persona, el equipo y la IP de origen.

## Capítulo 13 · Diameter en la red móvil

**Práctica: se acaba el saldo.**

```
python -m diameter.gy
python -m diameter.gy --saldo-mb 25 --cuota-mb 10 --accion redirect
python -m diameter.gy --hex
python -m cap13.solucion
```

**Qué observar:** `CER/CEA` (los pares se presentan), `CCR-Initial` con `Requested-Service-Unit`, cada `CCR-Update` con lo usado (`Used-Service-Unit`) y la nueva cuota (`Granted-Service-Unit`), la última cuota con `Final-Unit-Indication`, el `Result-Code` 4012 (`DIAMETER_CREDIT_LIMIT_REACHED`) y el `CCR-Termination`. Con `--accion redirect`, la sesión no se corta: pasa a la política de recarga (lo que en la red se pide por Gx). La solución compara cuántos mensajes necesita el mismo cobro con RADIUS.

## Capítulo 14 · VPN, segundo factor y directorios

**Práctica 1: entra a la VPN con TOTP.** Terminal 1: `python -m radius.servidor`. Terminal 2:

```
python -m radius.radclient auth jorge jorge-lab-2026 --nas VPN-1
```

Escribe el código que calcula `python -c "import pyotp; print(pyotp.TOTP('JBSWY3DPEHPK3PXPJBSWY3DPEHPK3PXP').now())"` (la semilla de laboratorio de Jorge) o agrégalo con `--codigo`.

**Qué observar:** el primer pedido recibe `Access-Challenge` con `State` y «Escribe el código de 6 dígitos»; el segundo lleva el código y el mismo `State`. Un código viejo (de hace más de un minuto) se rechaza.

**Práctica 2: grupos a permisos, con LDAP de solo lectura.**

```
python -m directorio.ldap_local
python -m cap14.solucion
python -m radius.servidor --directorio
```

**Qué observar:** el servidor pregunta al directorio quién es (un *bind* con su contraseña) y a qué grupo pertenece, y traduce el grupo en VLAN, redes de la VPN y rol de TACACS+. Si mueves a alguien de grupo cambian sus tres permisos a la vez. CHAP y MS-CHAPv2 no funcionan contra LDAP: el directorio no entrega la contraseña ni el hash NT.

El directorio público de pruebas `ldap.forumsys.com` no respondió al preparar el curso (2026-12-01: el puerto 389 sin respuesta y el 636 cortando el TLS), así que la práctica usa el directorio local simulado. Si tu red lo alcanza, `python -m directorio.ldap_local --publico` lo intenta en solo lectura.

## Capítulo 15 · Montar los servidores

**Práctica 1: escribe la prueba.**

```
python -m pytest cap15 -v
python -m pytest -q
```

**Qué observar:** `cap15/test_sede.py` levanta el servidor de ejemplo en un puerto libre y prueba un empleado, un invitado, la impresora (MAB) y un técnico con segundo factor; cambia una política en `radius/datos/sede.toml` y mira qué prueba falla y por qué.

**Práctica 2 (opcional, Linux, macOS o WSL): FreeRADIUS, eapol_test y tac_plus.** Sigue `freeradius/README.md`.

**Qué observar:** el mismo pedido de `radclient` pasando por `authorize`, `authenticate` y `post-auth` en `freeradius -X`, como en el servidor de ejemplo.

## Capítulo 16 · Operar, escalar y proteger

**Práctica: tablero de un día.**

```
python -m cap16.solucion
python -m cap16.solucion --dia 2026-11-30 --semilla 7
```

**Qué observar:** la solución genera un día de registros simulados de la sede, la VPN y las consolas (`salida/registros-dia.jsonl`, con el mismo formato que `registros/aaa-1.jsonl`), los resume cada 15 minutos (pedidos, rechazos por motivo, latencia p95) y marca la franja en que algo empezó a fallar y su causa más probable. También clasifica cinco reclamos de «no me deja entrar».

---

## Pruebas automáticas

```
python -m pytest -q
```

Incluyen los vectores de los RFC (RFC 2865 para `User-Password` y el autenticador de respuesta, RFC 2759 para MS-CHAPv2, IEEE 802.11 para la PMK), la interoperabilidad con `pyrad`, el servidor, el proxy con conmutación, el CoA, EAP-TLS, TACACS+, Diameter y las soluciones de cada capítulo.

## Notas para Windows, macOS y Linux

- Todo se liga a `127.0.0.1`; ningún programa abre puertos hacia afuera.
- En Windows los servidores usan el bucle «selector» de asyncio y apagan `SIO_UDP_CONNRESET` (ver `radius/red.py`): sin eso, un servidor UDP puede quedar sordo.
- Si un puerto está ocupado, cámbialo con `--puerto` (y usa el mismo en `--servidor`).
- Las pruebas usan puertos libres al azar, así que corren aunque tengas otros servidores abiertos.
