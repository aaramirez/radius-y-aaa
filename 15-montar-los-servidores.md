---
titulo: "Montar el AAA de Fibra Ejemplo: FreeRADIUS, hostapd y tac_plus"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
posicion: "Capítulo 15 de 16"
url: https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
---

# Montar el AAA de Fibra Ejemplo: FreeRADIUS, hostapd y tac_plus

*Antes de que un empleado de verdad intente conectarse, todo el AAA de la sede se puede armar en una computadora: un servidor RADIUS con EAP y directorio, un punto de acceso, un switch y un router que le preguntan, un servidor TACACS+ y pruebas que lo verifican solas. Este capítulo lo arma dos veces: con el servidor en Python del curso, en cualquier sistema, y con FreeRADIUS, hostapd y tac_plus en Linux.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html.

Jueves, 15:00. Irene tiene un plan aprobado: la sede pasa a EAP-TLS, la VPN suma el segundo factor y las consolas de los 150 equipos de red dejan la clave compartida para usar TACACS+. Graciela, que administra el directorio y el Wi-Fi de la sede, hace la pregunta que hace todo el que ya vivió una migración: «¿Dónde lo probamos? Porque no pienso hacerlo un lunes con trescientas personas intentando entrar».

La respuesta es un laboratorio. Todo lo que este curso describió (los paquetes, los atributos, EAP, el directorio, TACACS+) se puede montar en una computadora, con herramientas de código abierto y usuarios inventados, y probar con programas que hacen de laptop, de punto de acceso y de router. Este capítulo arma ese laboratorio. Primero con el servidor en Python del proyecto del curso, que corre igual en Windows, macOS y Linux. Después, como camino opcional para quien tiene Linux, macOS o el Linux integrado de Windows, con las piezas que se usan en producción: FreeRADIUS, hostapd y tac_plus.

> **Imagínalo así.** Piensa en el ensayo general de una obra de teatro. El escenario, las luces y el vestuario son los de verdad, pero la sala está vacía y los actores hacen de público cuando hace falta. Si una puerta del decorado no abre o un actor entra a destiempo, se corrige ahí, sin que nadie haya pagado una entrada. El estreno no es el momento de descubrir que el telón se traba.

## Por qué FreeRADIUS como ejemplo

**FreeRADIUS** es el servidor RADIUS de **código abierto** (*open source*) más usado del mundo: está detrás de las redes de universidades de eduroam, de proveedores de Internet y de redes Wi-Fi de empresas de todos los tamaños. El curso «Automatizar el BNG» lo abre por dentro en [FreeRADIUS por dentro](https://aaramirez.github.io/automatizacion-del-bng/06-freeradius-por-dentro.html), con la mirada de la banda ancha: el módulo SQL, las tablas de suscriptores y cómo delegar decisiones a un servicio propio. Aquí se usa para lo que ese curso no cubre: **EAP, el directorio y el Wi-Fi corporativo.**

Las razones para elegirlo como ejemplo son las mismas allá y aquí: es **público** (el código y la configuración están en GitHub, y cada afirmación se puede comprobar leyendo un archivo), está **bien documentado** (la versión estable, la **3.2**, trae documentación oficial y archivos de configuración llenos de comentarios) y es el **modelo de los demás**: muchos productos comerciales usan sus mismos conceptos, y algunos son FreeRADIUS con una interfaz encima. Hay una versión 4 en desarrollo, con cambios grandes; todo lo de este capítulo es de la 3.2.

FreeRADIUS tiene un límite práctico: se instala fácil en Linux y en macOS, pero no en Windows. Por eso el proyecto del curso, `aaa-ejemplo`, trae su propio servidor RADIUS mínimo en Python, `radius/servidor.py`, que copia las ideas de FreeRADIUS (los clientes con su secreto, las etapas de autorizar, autenticar y responder, las políticas por grupo) y corre igual en los tres sistemas. El laboratorio de este capítulo se monta primero con él.

## El recorrido de un pedido en FreeRADIUS: authorize, authenticate, post-auth y accounting

Un pedido que llega a FreeRADIUS pasa por **secciones** (*sections*), cada una con una lista de **módulos** (*modules*) que se ejecutan en orden y contestan con una palabra (`ok`, `updated`, `notfound`, `reject`, `fail`, `noop`). El curso «Automatizar el BNG» lo explica con detalle; el resumen es este:

1. **La puerta: `clients.conf`.** Si el pedido no viene de un cliente conocido, se descarta sin respuesta.
2. **`authorize`** busca al usuario y anota *cómo* hay que comprobarlo, en el atributo interno `Auth-Type`. No decide todavía.
3. **`authenticate`** corre solo el bloque de ese `Auth-Type` y comprueba la credencial.
4. **`post-auth`** arma la respuesta final y registra el resultado; si se va a rechazar, corre su bloque `Post-Auth-Type REJECT`.
5. **`preacct`** y **`accounting`** atienden la contabilidad, que llega por el otro puerto.

Lo que cambia con EAP es que ese recorrido **se repite varias veces** para una sola conexión y, con los métodos de túnel, **se anida**. En una autenticación PEAP de Graciela desde su laptop:

- Cada Access-Request que trae un `EAP-Message` pasa por `authorize`, donde el módulo `eap` lo reconoce y anota `Auth-Type = eap`. En `authenticate`, el mismo módulo `eap` avanza un paso del método y contesta un **Access-Challenge**. Así, ronda tras ronda, se arma el túnel TLS con el certificado del servidor.
- Cuando el túnel está listo, lo que viaja adentro (la identidad real de Graciela y su respuesta MS-CHAPv2) no lo procesa el servidor virtual de afuera. El módulo `eap` se lo pasa, ya descifrado, a otro servidor virtual: **`inner-tunnel`** (el túnel interior), que tiene sus propias secciones. Ahí corren el módulo `ldap`, que trae los grupos de Graciela del directorio, y el módulo `mschap`, que comprueba la respuesta.
- La decisión de `inner-tunnel` vuelve al servidor de afuera, que manda el **Access-Accept** final con el EAP-Success, la VLAN y las claves para el punto de acceso.

Por eso, cuando un atributo «no sale» en la respuesta de un PEAP, hay una pregunta más que en la banda ancha: ¿se puso en el túnel interior o en el de afuera? FreeRADIUS solo copia afuera lo que se le pide (la opción `use_tunneled_reply` de PEAP y TTLS, o una línea de `unlang` en `post-auth`).

*Diagrama: **Un PEAP atraviesa FreeRADIUS.** Cuatro participantes: el punto de acceso, el servidor virtual `default`, el servidor virtual `inner-tunnel` y el directorio; el tiempo corre hacia abajo. ① El punto de acceso manda un Access-Request con `EAP-Message`; en `authorize`, `eap` anota `Auth-Type = eap`; en `authenticate`, contesta ② un Access-Challenge con el inicio de PEAP. ③ Varias rondas arman el túnel TLS con el certificado de `aaa-1`. ④ Por el túnel llega la identidad interna, `graciela`, y `eap` la pasa a `inner-tunnel`. ⑤ En su `authorize`, `ldap` busca a Graciela y trae sus grupos. ⑥ En su `authenticate`, `mschap` comprueba la respuesta. ⑦ `inner-tunnel` devuelve `ok` con la VLAN que decidió. ⑧ En `post-auth` del servidor de afuera se arma el Access-Accept con EAP-Success, la VLAN 130 y las claves MPPE. A la derecha, en cada paso, la sección y el módulo que trabajan.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html#15-diagrama-1))

Recórrelo paso a paso, con distintos pedidos.

> **Laboratorio interactivo: Recorre FreeRADIUS**
>
> Elige un pedido: el PEAP de Graciela, la VPN de Jorge con contraseña y LDAP, el EAP-TLS de una laptop con certificado, la impresora del piso 3 por MAB, una contraseña equivocada o un pedido desde un equipo que no está en `clients.conf`. Avanza y míralo pasar por cada sección y módulo, con la palabra que devuelve cada uno y lo que agrega a las listas `control` y `reply`, hasta la respuesta.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html#15-lab-1

## Clientes, secretos y certificados: la configuración mínima y segura

Tres archivos deciden si el servidor es seguro antes de que llegue el primer pedido.

**Los clientes.** En `raddb/clients.conf` (en Debian y Ubuntu, `/etc/freeradius/3.0/clients.conf`) va cada equipo que puede preguntar, con su dirección y su secreto. Para el laboratorio de la sede, con los secretos de laboratorio del capítulo [El secreto compartido y sus grietas](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html):

```
client AP-SEDE-07 {
    ipaddr = 127.0.0.1                    # en el laboratorio, hostapd corre en la misma máquina
    secret = lab-secreto-ap-sede          # de laboratorio: en producción, 32 caracteres al azar
    require_message_authenticator = yes
    limit_proxy_state = yes
}

client VPN-1 {
    ipaddr = 10.10.60.31                  # su dirección en la red de gestión
    secret = lab-secreto-vpn-1
    require_message_authenticator = yes
    limit_proxy_state = yes
}
```

Las dos últimas líneas de cada bloque son la corrección de **Blast-RADIUS** (capítulo [El secreto compartido y sus grietas](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html)). `require_message_authenticator = yes` exige la firma en cada Access-Request de ese cliente. `limit_proxy_state = yes` rechaza los pedidos sin firma que traigan `Proxy-State`, el atributo que usa el ataque. Desde las versiones 3.2.5 y posteriores, el archivo `radiusd.conf` tiene además una sección `security` con los valores por omisión para todos los clientes; dejar cada cliente explícito evita depender de esos valores.

**El archivo de ejemplo trae un cliente para `localhost` con el secreto `testing123`.** Sirve para el primer `radtest` y se borra antes de salir del laboratorio.

**Los certificados.** El servidor necesita un certificado para EAP-TLS, PEAP y TTLS, y una autoridad que lo firme. FreeRADIUS trae en `raddb/certs/` unos guiones que generan certificados de prueba (en Debian, se generan solos al instalar). Sirven para el laboratorio y para nada más: la clave privada de prueba tiene una contraseña conocida, `whatever`, que aparece en el propio archivo de configuración. En producción, el certificado del servidor lo emite la autoridad propia de la empresa con el nombre que los equipos van a validar (`aaa.fibraejemplo.example`), como pidió el capítulo [EAP-TLS, PEAP y EAP-TTLS](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html).

**Lo que conviene apagar.** Los módulos y servidores virtuales que no se usan: el proxy si no hay proxy, `status` si nadie lo pregunta, y en el módulo `eap`, los métodos viejos como `md5` y `leap`, que viajan sin túnel. La versión mínima de TLS que trae la 3.2 es la 1.2 (`tls_min_version = "1.2"`), y es la que conviene dejar.

## EAP-TLS y PEAP en FreeRADIUS, con LDAP detrás

Con los clientes y los certificados en su lugar, faltan dos módulos: `eap`, que sabe hablar los métodos, y `ldap`, que sabe preguntarle al directorio. FreeRADIUS con SQL para la banda ancha está en el curso [Automatizar el BNG](https://aaramirez.github.io/automatizacion-del-bng/06-freeradius-por-dentro.html); aquí el directorio es el de Graciela.

El módulo `eap` vive en `mods-available/eap` y se activa con un enlace en `mods-enabled/`. Lo importante, resumido:

```
eap {
    default_eap_type = peap               # el método que propone primero (de fábrica: md5)
    tls-config tls-common {
        private_key_file = ${certdir}/server.pem
        certificate_file = ${certdir}/server.pem
        ca_file = ${cadir}/ca.pem         # la autoridad que firma los certificados de las laptops
        tls_min_version = "1.2"
    }
    tls {
        tls = tls-common                  # EAP-TLS: certificados en los dos lados
    }
    peap {
        tls = tls-common
        default_eap_type = mschapv2       # lo que va dentro del túnel
        virtual_server = "inner-tunnel"
    }
}
```

El módulo `ldap`, en `mods-available/ldap`, dice dónde está el directorio, con qué cuenta preguntar y cómo encontrar a las personas y sus grupos. Son los pasos del capítulo [VPN, segundo factor y directorios](https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html), escritos como configuración:

```
ldap {
    server   = 'ldaps://dir-1.fibraejemplo.example'
    identity = 'cn=lector-aaa,dc=fibraejemplo,dc=example'   # cuenta de solo lectura
    password = 'lab-lector-aaa'                             # de laboratorio
    base_dn  = 'dc=fibraejemplo,dc=example'
    user {
        base_dn = "ou=personas,${..base_dn}"
        filter  = "(uid=%{%{Stripped-User-Name}:-%{User-Name}})"
    }
    group {
        base_dn = "ou=grupos,${..base_dn}"
        filter  = '(objectClass=groupOfNames)'
        membership_filter = "(member=%{control:${..user_dn}})"
    }
}
```

Después se llama a `ldap` en la sección `authorize` del servidor virtual que corresponda (en `inner-tunnel` para PEAP; en `default` para la VPN con PAP) y se traducen los grupos en atributos con unas líneas de `unlang` en `post-auth`:

```
if (LDAP-Group == "noc") {
    update reply {
        Tunnel-Type := VLAN
        Tunnel-Medium-Type := IEEE-802
        Tunnel-Private-Group-Id := "120"
    }
}
```

Con EAP-TLS no hay contraseña que comprobar: el módulo `eap` valida el certificado de la laptop contra `ca_file`. Pero el certificado puede seguir vigente cuando la persona ya se fue. Por eso la configuración de producción agrega, en el servidor virtual `check-eap-tls` que trae FreeRADIUS, una búsqueda en el directorio con el nombre del certificado: si la cuenta está desactivada, se rechaza aunque el certificado sea válido.

## hostapd como punto de acceso y servidor de pruebas, y wpa_supplicant como usuario

Para probar 802.1X de verdad hace falta alguien que haga de **autenticador** (el punto de acceso o el switch) y alguien que haga de **suplicante** (la laptop). En el mundo del código abierto, los dos vienen del mismo proyecto, `hostap`, de Jouni Malinen:

- **hostapd** (*host access point daemon*) convierte una computadora Linux con una tarjeta Wi-Fi que admita el modo punto de acceso en un punto de acceso de verdad, con WPA2 o WPA3-Enterprise, que le pregunta a un servidor RADIUS externo. Con el controlador `wired`, hace lo mismo en un puerto de cable, como un switch con 802.1X. Y tiene un modo más: un **servidor EAP integrado** con un servidor RADIUS mínimo, útil para pruebas rápidas sin FreeRADIUS.
- **wpa_supplicant** es el suplicante que usan casi todas las distribuciones de Linux y Android para conectarse a redes Wi-Fi. Se configura con un archivo que describe la red, el método EAP, la identidad y el certificado de la autoridad que debe validar.
- **eapol_test** es un hermano de wpa_supplicant pensado para pruebas: en lugar de hablar con un punto de acceso, le manda los mensajes EAP **directamente a un servidor RADIUS**, haciendo de suplicante y de autenticador a la vez. No necesita tarjeta Wi-Fi, y es la herramienta estándar para probar EAP-TLS y PEAP contra FreeRADIUS. En Ubuntu y Debian viene en el paquete `eapoltest`.

Así queda el laboratorio completo de la sede, cada pieza con el papel que hace en producción:

*Diagrama: **El laboratorio del AAA de Fibra Ejemplo.** A la izquierda, lo que hace de usuarios: `wpa_supplicant` o `eapol_test` como laptop de un empleado, y una consola como técnico del NOC. En el medio, lo que hace de equipos de red: `hostapd` como punto de acceso (o como puerto de switch con el controlador `wired`) y un router virtual que pregunta por TACACS+. A la derecha, los servidores: `aaa-1` (FreeRADIUS, o el servidor en Python del curso) en los puertos 1812 y 1813, `tacacs-1` (tac_plus) en el puerto 49 y el directorio (OpenLDAP, o el directorio simulado del curso) en el 636. Cada flecha lleva su protocolo y lo que necesita para funcionar: EAPOL sin configuración de red; RADIUS con el secreto en los dos lados; TACACS+ con su clave; LDAP con la cuenta de servicio. Abajo, la línea punteada de la red de gestión de laboratorio y el reloj común (NTP), que los certificados y TOTP necesitan.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html#15-diagrama-2))

Probar un Wi-Fi de verdad exige una tarjeta que admita el modo punto de acceso, que no todas las laptops tienen, y permisos de administrador. Para la mayoría de las pruebas no hace falta: `eapol_test` contra el servidor, sin radio de por medio, ejercita todo lo que importa del lado del AAA. La radio se prueba al final, con un punto de acceso de verdad en una red aislada.

> **Laboratorio interactivo: Arma el laboratorio**
>
> Conecta las piezas del laboratorio marcando la configuración de cada una: el cliente en `clients.conf`, el secreto en hostapd, el certificado de la autoridad en la laptop, la cuenta de servicio del directorio, la clave de TACACS+ en el router y el reloj común. Mira qué flechas del diagrama funcionan, cuáles fallan y qué mensaje de error vería quien prueba.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html#15-lab-2

## Probar sin usuarios reales: radclient, radtest, eapol_test y pytest

Las herramientas de prueba se ordenan de lo más simple a lo más completo:

- **`radtest`** manda un Access-Request con usuario y contraseña. Prueba PAP o CHAP: sirve para la VPN, no para el Wi-Fi.
- **`radclient`** manda cualquier paquete que le escribas, atributo por atributo: un Access-Request de MAB con la dirección de la impresora, un registro de contabilidad, un Status-Server, un CoA. El curso «Automatizar el BNG» lo usa a fondo en [Probar sin clientes reales](https://aaramirez.github.io/automatizacion-del-bng/15-probar-sin-clientes.html).
- **`eapol_test`** recorre un EAP completo (PEAP, EAP-TLS, TTLS) contra el servidor y muestra cada ronda, el resultado y las claves que dejó. Con la opción `-r` repite la autenticación para medir cuánto tarda.
- **Pruebas automáticas** con **pytest**, la herramienta de pruebas más usada en Python: programas que levantan el servidor con usuarios de prueba, le mandan pedidos y comprueban la respuesta. Corren solos cada vez que alguien cambia una política.

Para `eapol_test`, una prueba PEAP con el usuario de laboratorio de Graciela se escribe así (el archivo `peap-graciela.conf`):

```
network={
    key_mgmt=WPA-EAP
    eap=PEAP
    identity="graciela"
    anonymous_identity="anonymous@fibraejemplo.example"
    password="graciela-lab-2026"
    ca_cert="ca.pem"
    phase2="auth=MSCHAPV2"
}
```

y se corre con `eapol_test -c peap-graciela.conf -a 127.0.0.1 -s lab-secreto-ap-sede`. Al final, si todo salió bien, la última línea dice `SUCCESS`; antes aparecen la identidad externa anónima, el certificado del servidor que la prueba validó contra `ca.pem` y la MSK que recibió.

Las pruebas automáticas son las que más ahorran a la larga. La idea es la de la pirámide de pruebas del curso «Automatizar el BNG»: muchas pruebas rápidas de las reglas (¿el grupo `noc` da la VLAN 120?, ¿un usuario sin grupos recibe Access-Reject?) y unas pocas de punta a punta contra el servidor corriendo. Cada regla que Irene y Graciela consideran importante tiene su prueba, con el nombre de la regla, y el día que alguien la rompa, la prueba dice cuál.

### Práctica (en la terminal): Monta el servidor del curso y córrele las pruebas

Vas a levantar el servidor RADIUS del proyecto `aaa-ejemplo` con los usuarios de la sede, mandarle pedidos con su `radclient` y correr las pruebas automáticas. Todo corre en `127.0.0.1` y funciona igual en Windows, macOS y Linux. Necesitas Python 3.11 o más nuevo.

Con el entorno activado, dentro de la carpeta `aaa-ejemplo`, los comandos son iguales en los tres sistemas. Deja el primero corriendo en una terminal y usa otra para los demás.

```
python -m radius.servidor
python -m radius.radclient auth mariela mariela-lab-2026 --nas AP-SEDE-07 --ssid FibraEjemplo-Sede
python -m radius.radclient auth a0-b1-c2-d3-e4-f5 a0-b1-c2-d3-e4-f5 --nas SW-SEDE-3 --mac A0-B1-C2-D3-E4-F5
python -m radius.radclient auth mariela otra-clave --nas AP-SEDE-07 --ssid FibraEjemplo-Sede
python -m pytest cap15 -v
```

1. Levanta `aaa-1`: escucha la autenticación en `127.0.0.1:1812` y la contabilidad en `127.0.0.1:1813`.
2. Pregunta por Mariela, de finanzas, como si fueras el punto de acceso `AP-SEDE-07`, y después por la impresora del piso 3 por MAB, como si fueras el switch `SW-SEDE-3`. Anota los atributos de cada `Access-Accept`.
3. Repite lo de Mariela con una contraseña equivocada.
4. Detén el servidor (Ctrl+C) y corre las pruebas automáticas: levantan su propio servidor en un puerto libre.
5. Abre `radius/datos/sede.toml`, cambia la VLAN del grupo `finanzas` de 110 a 115, vuelve a correr las pruebas y deja el archivo como estaba.

**Qué observar:** Mariela recibe `Tunnel-Private-Group-Id = '110'` con `Tunnel-Type = VLAN (13)` y `Tunnel-Medium-Type = IEEE-802 (6)`, más `Filter-Id = 'empleados-basico'` y un `Class` que dice `aaa-1;grupo=finanzas;usuario=mariela`; la impresora, la VLAN 140 con `Filter-Id = 'solo-impresion'`. La contraseña equivocada recibe `Access-Reject`. Las pruebas dicen `7 passed`: empleada, contraseña equivocada, invitado solo por su SSID, impresora por MAB, técnico con segundo factor, ventas sin VPN y respuestas firmadas. Con la VLAN cambiada falla una sola, `test_empleada_entra_a_su_vlan`, con `AssertionError: assert '115' == '110'`: la prueba dice qué regla se rompió antes de que lo note una persona.

### Práctica (en la terminal): Lo mismo con FreeRADIUS (opcional: Linux, macOS o WSL)

Si tienes Linux, macOS con Homebrew o el Linux integrado de Windows (WSL), puedes repetir la prueba con el servidor de verdad. El proyecto trae en `freeradius/` los clientes y los usuarios del curso para FreeRADIUS 3.2 y la guía completa, con `eapol_test` y tac_plus-ng. Los comandos de abajo son para Debian, Ubuntu o WSL; en macOS, `brew install freeradius-server` y el programa se llama `radiusd`. Instala paquetes en tu propia máquina: hazlo en una máquina de pruebas.

```
# Linux (Debian, Ubuntu o WSL)
sudo apt update
sudo apt install freeradius freeradius-utils eapoltest
sudo systemctl stop freeradius
sudo freeradius -X
radtest graciela graciela-lab-2026 127.0.0.1 0 testing123
radtest -t mschap beatriz beatriz-lab-2026 127.0.0.1 0 testing123
```

1. Antes de arrancar, agrega a la configuración los clientes y usuarios del curso, como indica `freeradius/README.md` (son dos líneas que copian `clients.conf` y `authorize`).
2. Deja `freeradius -X` en primer plano: muestra cada pedido por dentro.
3. En otra terminal, manda los dos `radtest` y mira la terminal del servidor.

**Qué observar:** cada pedido pasa por `authorize` (el módulo `files` encuentra a la persona y agrega la VLAN), `authenticate` (PAP para Graciela, MS-CHAPv2 para Beatriz, que tiene guardado solo el hash NT) y `post-auth`, con la palabra que devuelve cada módulo. Es el mismo recorrido del laboratorio «Recorre FreeRADIUS» y del servidor en Python. Al terminar, `Ctrl+C` y `sudo systemctl start freeradius` si quieres dejar el servicio como estaba.

> **Laboratorio interactivo: Escribe la prueba**
>
> Arma los casos de prueba para cuatro personas o equipos de la sede: un empleado, un invitado, la impresora del piso 3 y un técnico con segundo factor. Para cada uno, elige lo que manda y lo que debería contestar el servidor. Córrelos contra el servidor de la página y mira cuál falla y por qué; después corrige la regla del servidor y vuelve a correrlos.
>
> El servidor de la página imita al del proyecto del curso (`radius/datos/sede.toml`): VLAN 110 para finanzas y ventas, 140 para impresoras por MAB; los invitados solo entran por `FibraEjemplo-Invitados`; la VPN pide contraseña y después un código TOTP, y da el pool `vpn-tecnicos`. A propósito, trae dos errores que el servidor del proyecto no tiene; por ejemplo, `radius/servidor.py` anota cada código TOTP que acepta y rechaza la repetición («ya usado»), y `cap15/test_sede.py` lo prueba.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html#15-lab-3

## tac_plus para las consolas y un router virtual que le pregunta

Las consolas de los equipos de red no van por RADIUS sino por **TACACS+** (*Terminal Access Controller Access-Control System Plus*), el protocolo del capítulo [TACACS+](https://aaramirez.github.io/radius-y-aaa/12-tacacs-plus.html), sobre TCP en el puerto 49. Del lado del servidor, los ejemplos públicos de código abierto son dos:

- **`tac_plus`**, el servidor original de Cisco, mantenido durante años por Shrubbery Networks y con una copia de Facebook en GitHub. Es simple y está en muchos paquetes de Linux, pero casi no recibe cambios.
- **`tac_plus-ng`**, parte de los *event-driven servers* de Marc Huber, más moderno, con reglas más expresivas, consultas a LDAP y soporte de TACACS+ sobre TLS. Es el que conviene para un laboratorio nuevo.

La configuración de `tac_plus-ng` describe cada equipo con su clave compartida (`device`), lo que puede hacer cada rol (`profile`), los grupos, los usuarios y las reglas que unen grupos con roles (`ruleset`). Un fragmento simplificado, con dos de los roles del capítulo [TACACS+](https://aaramirez.github.io/radius-y-aaa/12-tacacs-plus.html) (el proyecto del curso trae la configuración completa en `freeradius/tac_plus-ng.cfg`):

```
id = spawnd { listen { port = 49 } }

id = tac_plus-ng {
    device laboratorio {
        address = 127.0.0.1
        key = lab-clave-tacacs            # de laboratorio
    }
    profile ingeniero {
        script {
            if (service == shell) {
                if (cmd == "") { set priv-lvl = 15 permit }
                if (cmd =~ /^(reload|write erase|erase|delete)/) deny
                permit
            }
        }
    }
    profile tecnico {
        script {
            if (service == shell) {
                if (cmd == "") { set priv-lvl = 1 permit }
                if (cmd =~ /^(show|ping|traceroute) /) permit
                deny
            }
        }
    }
    group ingenieros { }
    group tecnicos { }
    user rodrigo { password login = clear rodrigo-lab-2026 member = ingenieros }
    user jorge   { password login = clear jorge-lab-2026   member = tecnicos }
    ruleset {
        rule laboratorio {
            script {
                if (member == ingenieros) { profile = ingeniero permit }
                if (member == tecnicos)   { profile = tecnico permit }
            }
        }
    }
}
```

En producción, las contraseñas no van en el archivo: `tac_plus-ng` le pregunta al mismo directorio de Graciela, por LDAP, y toma los grupos de ahí. Así un cambio de grupo cambia a la vez la VPN y las consolas, como vio el capítulo [VPN, segundo factor y directorios](https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html).

Del otro lado hace falta un equipo que pregunte. Las opciones de laboratorio, de la más simple a la más realista:

- **El cliente TACACS+ del proyecto del curso**, en `tacacs/`, que hace de router: pide autenticación, pide autorización para cada comando que escribes y manda la contabilidad. Corre en cualquier sistema.
- **Un router de código abierto en una máquina virtual**, como VyOS, que tiene la opción de autenticar los inicios de sesión por TACACS+.
- **Una computadora Linux** con el módulo de autenticación `pam_tacplus`, que hace que el inicio de sesión por SSH le pregunte a TACACS+. Prueba la autenticación, pero no la autorización por comando.

*Diagrama: **Un técnico escribe un comando: el router le pregunta a tac_plus.** Tres participantes: la consola de Jorge, el router virtual y `tacacs-1`; el tiempo corre hacia abajo. ① Jorge se conecta al router por SSH. ② El router manda un pedido de autenticación (START) con el usuario. ③ `tacacs-1` pide la contraseña (REPLY GETPASS), ④ el router se la reenvía y ⑤ `tacacs-1` contesta PASS. ⑥ Jorge escribe `show interfaces`; el router pide autorización para ese comando; ⑦ `tacacs-1` contesta PASS_ADD (permitido para el grupo `tecnicos`). ⑧ Jorge escribe `configure`; ⑨ `tacacs-1` contesta FAIL y el router lo rechaza. ⑩ El router manda la contabilidad de cada comando aceptado. A la derecha, las tres conversaciones separadas de TACACS+: autenticación, autorización y contabilidad.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html#15-diagrama-3))

## Servidores comerciales y en la nube: qué cambia y qué no

FreeRADIUS, hostapd y tac_plus son ejemplos públicos para aprender y para operar, pero no las únicas opciones. Algunos ejemplos del mercado, con el mismo papel:

- **Plataformas de control de acceso a la red** (NAC), como Cisco ISE, Aruba ClearPass o Forescout, que juntan RADIUS, TACACS+, perfiles de equipos, portales de invitados y la conexión con el directorio en una sola consola. Del lado del código abierto, PacketFence (capítulo [802.1X](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html)).
- **El servidor de Windows para RADIUS**, NPS, que viene con Windows Server y se integra solo con Active Directory.
- **Servidores RADIUS comerciales** como Radiator, con soporte del fabricante.
- **RADIUS y TACACS+ como servicio en la nube** y los proveedores de identidad que ofrecen RADIUS (capítulo [VPN, segundo factor y directorios](https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html)).

**Lo que cambia** es cómo se configuran (archivos, pantallas o una API), qué viene armado (perfiles de equipos, portales, informes), cómo se duplican, quién da soporte y cuánto cuestan. **Lo que no cambia** es el protocolo, los atributos, los métodos EAP, la necesidad de certificados bien emitidos y validados, el directorio detrás y la forma de probar: `radclient`, `eapol_test` y una batería de pruebas automáticas sirven contra cualquiera de ellos. Un laboratorio montado con código abierto es, además, la mejor forma de evaluar un producto comercial: se le corren las mismas pruebas y se compara.

> **Un caso real.** Una empresa de servicios de la región migró su Wi-Fi corporativo de PEAP a EAP-TLS un viernes por la tarde, después de probarlo con tres laptops del área de sistemas. El lunes, la mitad de los equipos no entraba. Las laptops de prueba tenían instalado el certificado de la autoridad intermedia por un trámite anterior; las demás no, y el servidor solo mandaba su propio certificado, sin la cadena completa. Una prueba con `eapol_test` desde una máquina limpia, con solo el certificado raíz, lo habría mostrado en un minuto. Desde entonces, la batería de pruebas de esa empresa incluye un caso «equipo recién instalado», que corre antes de cada cambio de certificados.

> **En la práctica.** Cuando una prueba con `eapol_test` falla, el servidor en modo de depuración (`radiusd -X`, o `freeradius -X` en Debian y Ubuntu) cuenta la historia completa: cada ronda, cada sección, cada módulo con su palabra y el motivo del rechazo. Se lee de abajo hacia arriba: la última línea dice el resultado, y el primer `reject` o `fail` hacia arriba dice quién decidió. Ese modo muestra contraseñas y claves, así que se usa solo en el laboratorio o con usuarios de prueba, nunca encendido en producción.

La idea con la que cierra este capítulo: **todo el AAA se puede montar y ensayar con código abierto y usuarios simulados antes de que un empleado de verdad intente conectarse.**

### Pruébate

- **¿Qué hace el servidor virtual `inner-tunnel` en una autenticación PEAP?**
  Respuesta: Procesa lo que viaja dentro del túnel TLS, ya descifrado: la identidad real y la respuesta MS-CHAPv2. Tiene sus propias secciones, donde corren `ldap` y `mschap`, y devuelve su decisión al servidor de afuera, que manda el Access-Accept final.
- **¿Para qué sirven `require_message_authenticator` y `limit_proxy_state` en un cliente de `clients.conf`?**
  Respuesta: Son la corrección de Blast-RADIUS: la primera exige la firma Message-Authenticator en cada Access-Request de ese cliente; la segunda rechaza los pedidos sin firma que traigan Proxy-State, el atributo que usa el ataque.
- **¿Por qué no se pueden usar en producción los certificados que genera FreeRADIUS al instalarse?**
  Respuesta: Porque son de prueba: la clave privada tiene una contraseña conocida que aparece en el propio archivo de configuración, y el nombre del servidor no es el que los equipos deben validar.
- **¿Qué ventaja tiene `eapol_test` frente a probar con una laptop y un punto de acceso?**
  Respuesta: Habla EAP directamente con el servidor RADIUS, haciendo de suplicante y autenticador a la vez: no necesita tarjeta Wi-Fi ni punto de acceso, muestra cada ronda y la clave resultante, y se puede automatizar y repetir.
- **En el laboratorio, `eapol_test` contra `aaa-1` no recibe ninguna respuesta. ¿Qué dos cosas revisas primero?**
  Respuesta: Que `127.0.0.1` (o la dirección desde la que pregunta) esté en `clients.conf` y que el secreto de la prueba sea el mismo del cliente: un pedido de un cliente desconocido o con otro secreto se descarta sin respuesta.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué es un servicio de Linux administrado por `systemd` y cómo se ve su registro con `journalctl`?
   Pista: busca «systemd journalctl unidad de servicio».
2. ¿Cómo se mira con OpenSSL el contenido de un certificado (sujeto, emisor, fechas y usos permitidos)?
   Pista: busca «openssl x509 -text -noout».
3. ¿Qué tarjetas Wi-Fi admiten el modo punto de acceso en Linux y cómo se comprueba con `iw list`?
   Pista: busca «iw list supported interface modes AP».
4. ¿Qué es WSL y qué diferencia hay entre WSL 1 y WSL 2 para correr servidores de red?
   Pista: busca «WSL 2 networking localhost».
5. ¿Qué es la integración continua y cómo se usan pruebas como las de pytest en cada cambio?
   Pista: busca «integración continua GitHub Actions pytest».

### Para saber más

- [Documentación oficial de FreeRADIUS (inglés)](https://www.freeradius.org/documentation/) · referencia
- [Configuración del módulo EAP de FreeRADIUS 3.2, mods-available/eap (inglés)](https://github.com/FreeRADIUS/freeradius-server/blob/v3.2.x/raddb/mods-available/eap) · código
- [hostapd: el punto de acceso y autenticador de código abierto (inglés)](https://w1.fi/hostapd/) · herramienta
- [El paquete eapoltest en Ubuntu (inglés)](https://packages.ubuntu.com/noble/eapoltest) · herramienta
- [Event-driven servers, con tac_plus-ng (inglés)](https://github.com/MarcJHuber/event-driven-servers) · código
- [FreeRADIUS por dentro, capítulo 6 de Automatizar el BNG](https://aaramirez.github.io/automatizacion-del-bng/06-freeradius-por-dentro.html) · lectura
