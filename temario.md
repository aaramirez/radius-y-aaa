---
titulo: "Tabla de contenido"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
url: https://aaramirez.github.io/radius-y-aaa/temario.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
---

# Tabla de contenido

*Los 16 capítulos con sus secciones y sus laboratorios.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/temario.html.

## Parte 1 · Las tres preguntas

Qué es AAA, quién participa en cada conversación y cómo se prueba que alguien es quien dice ser.

### 01. Quién eres, qué puedes y cuánto usaste: la idea de AAA

Autenticación, autorización y contabilidad como tres preguntas separadas, los cuatro actores de toda conversación AAA y el mapa de protocolos del curso.

- La analogía del edificio de oficinas: la recepción comprueba el documento, la tarjeta abre solo ciertos pisos y el torniquete anota cada entrada
- Autenticar, autorizar y contar: por qué conviene separarlas aunque viajen juntas
- Los actores: el usuario o su equipo, el que controla la puerta (NAS), el servidor AAA y el directorio detrás
- Por qué centralizar: una clave por persona y no una por equipo, y un solo lugar para dar de baja
- De los módems de los noventa a hoy: cómo nació RADIUS para los bancos de módems y por qué sigue en todas partes
- El mapa de protocolos: RADIUS, EAP, 802.1X, TACACS+, Diameter, LDAP y dónde vive cada uno
- Fibra Ejemplo y sus cinco puertas: Wi-Fi de la sede, consolas de equipos, VPN, Wi-Fi público y móvil (la banda ancha de sus clientes está en «BNG»)

**Laboratorios**

- ¿Cuál de las tres?: clasifica quince situaciones del día en Fibra Ejemplo (la clave del Wi-Fi, el permiso para borrar una configuración, los minutos de una sesión VPN…) y mira cuál de las tres preguntas responde cada una
- Las cinco puertas: elige una puerta de Fibra Ejemplo y mira quién pregunta, a quién, con qué protocolo y dónde se guarda la respuesta

**Lo que te llevas:** Toda red con puerta responde las mismas tres preguntas; los protocolos cambian, las preguntas no.

### 02. Probar quién eres: contraseñas, desafíos y certificados

Las formas de demostrar una identidad sin regalarla en el camino: PAP, CHAP, MS-CHAPv2 y certificados, y por qué la elección define lo que el servidor puede guardar.

- Algo que sabes, algo que tienes, algo que eres: los factores y por qué se combinan
- PAP: la contraseña viaja (protegida o no) y el servidor la compara
- CHAP: desafío y respuesta, la contraseña nunca viaja pero el servidor tiene que conocerla
- MS-CHAPv2 y su caída: por qué hoy equivale a romper una sola clave DES
- El dilema del almacén: qué método permite guardar las contraseñas con *hash* y cuál obliga a guardarlas en claro
- Certificados: una identidad firmada por alguien en quien confías (la clave pública y la PKI por dentro están en «Criptografía»)
- Identidad de usuario o identidad de equipo: la persona, la laptop y el teléfono

**Laboratorios**

- Desafío y respuesta: escribe una contraseña, mira el desafío del servidor y la respuesta CHAP calculada, y comprueba que un espía con lo que viajó no puede reconstruirla sin probar contraseñas
- Matriz de compatibilidad: elige cómo se guardan las contraseñas (en claro, con *hash* NT o con *bcrypt*) y mira qué métodos de autenticación quedan posibles y cuáles se rompen

**Lo que te llevas:** El método de autenticación decide qué tiene que saber el servidor; elegirlo es también elegir qué se puede robar.

## Parte 2 · RADIUS a fondo

El protocolo que más se usa para AAA de red: sus bytes, sus atributos, su seguridad con fallas conocidas, la contabilidad, los cambios en caliente y cómo viaja entre organizaciones.

### 03. El paquete RADIUS: pedido, respuesta y atributos en bytes

Cómo se ve RADIUS en el cable: los códigos, el identificador, el autenticador y la lista de atributos, sobre UDP y con sus reintentos.

- La conversación mínima: Access-Request, Access-Accept, Access-Reject y Access-Challenge ([RFC 2865](https://www.rfc-editor.org/rfc/rfc2865))
- La cabecera de 20 bytes: código, identificador, longitud y autenticador
- Atributos en tipo, longitud y valor: fichas de una carpeta que se leen una tras otra
- Por qué UDP: puertos 1812 y 1813, reintentos, duplicados y el identificador de solo 256 valores
- Los atributos de todo pedido: `User-Name`, `NAS-IP-Address`, `NAS-Port-Type`, `Called-Station-Id` y `Calling-Station-Id`
- Access-Challenge: cuando el servidor necesita una ronda más (la base de EAP y del segundo factor)
- Leer y armar paquetes en Python, a mano con `struct` y con una biblioteca pública como `pyrad`
- Ver RADIUS de verdad: una captura en Wireshark, campo por campo

**Laboratorios**

- Descifra el paquete: llega un Access-Request en hexadecimal; pasa el cursor por cada byte y mira a qué campo y a qué atributo pertenece
- Pierde un paquete: mueve la pérdida de la red y el tiempo de espera del cliente, y mira los reintentos, los duplicados que recibe el servidor y cómo los reconoce por el identificador

**Lo que te llevas:** Un paquete RADIUS es una cabecera fija y una lista de atributos; quien entiende los bytes entiende cualquier servidor y cualquier biblioteca.

### 04. Autorizar con atributos: diccionarios, VSA y políticas

La respuesta de RADIUS dice qué puede hacer el usuario: VLAN, filtros, tiempos y permisos, descritos en diccionarios estándar y de cada fabricante.

- El diccionario: nombre, número y tipo de dato de cada atributo
- Autorizar es responder con atributos: `Session-Timeout`, `Idle-Timeout`, `Filter-Id` y `Class`
- La VLAN dinámica: los tres atributos `Tunnel-*` que mandan a cada usuario a su red ([RFC 3580](https://www.rfc-editor.org/rfc/rfc3580))
- El atributo 26 (*Vendor-Specific*): cada fabricante y sus subatributos (los de los BNG están en «Automatizar el BNG»)
- Los atributos extendidos y los que no caben en 253 bytes ([RFC 6929](https://www.rfc-editor.org/rfc/rfc6929))
- Políticas: la misma persona recibe permisos distintos según dónde, cuándo y con qué equipo se conecta
- Cuando el equipo ignora un atributo que no entiende: probar antes de confiar

**Laboratorios**

- Arma la respuesta: elige un empleado de Fibra Ejemplo (ventas, NOC, invitado) y el lugar desde donde se conecta, agrega atributos al Access-Accept y mira a qué VLAN entra y qué puede alcanzar
- Lee el diccionario: carga un fragmento de diccionario de un fabricante ficticio y mira cómo una respuesta llena de bytes sin nombre se vuelve legible

**Lo que te llevas:** La autorización viaja como atributos en la respuesta: el servidor decide y el equipo de red solo obedece lo que entiende.

### 05. El secreto compartido y sus grietas: MD5, Message-Authenticator y Blast-RADIUS

Cómo protege RADIUS sus paquetes con un secreto y MD5, por qué esa protección envejeció mal y qué cambió después del ataque Blast-RADIUS de 2024.

- Un secreto por cada par cliente y servidor: lo único que comparten el equipo de red y RADIUS
- Cómo se oculta `User-Password` y cómo se firma la respuesta con el autenticador
- Lo que RADIUS no protege: el resto de los atributos viaja a la vista
- Los ataques clásicos: adivinar el secreto con un diccionario y suplantar al servidor
- `Message-Authenticator` ([RFC 3579](https://www.rfc-editor.org/rfc/rfc3579)): la firma HMAC que durante años fue opcional
- Blast-RADIUS (2024): una colisión de MD5 que convierte un rechazo en una aceptación, explicada sin matemáticas (las funciones *hash* por dentro están en «Criptografía»)
- La corrección: exigir `Message-Authenticator` en cada paquete y ponerlo primero
- El fin anunciado de RADIUS sobre UDP: la propuesta del IETF para retirarlo de las redes abiertas y llevarlo dentro de TLS

**Laboratorios**

- Atacante en el camino: intercepta el tráfico entre un switch y RADIUS, intenta cambiar un Access-Reject por un Access-Accept y mira qué pasa sin firma, con `Message-Authenticator` opcional y con `Message-Authenticator` exigido
- Adivina el secreto: elige un secreto corto, una palabra común o una cadena aleatoria larga, y mira cuánto tarda un ataque de diccionario sobre un paquete capturado

**Lo que te llevas:** El secreto compartido protege poco y con un algoritmo viejo: se exige la firma en todo paquete y se lleva RADIUS dentro de TLS.

### 06. Contar y cambiar en caliente: accounting, CoA y Disconnect

Los registros de inicio, intermedios y fin que dejan cada sesión, y los mensajes que le permiten al servidor cambiar o cerrar una sesión que ya está abierta.

- La contabilidad ([RFC 2866](https://www.rfc-editor.org/rfc/rfc2866)): Accounting-Request Start, Interim-Update y Stop
- Identificar la sesión: `Acct-Session-Id`, `Class` y los contadores de tiempo y bytes
- Accounting-On y Accounting-Off: el equipo que se reinicia y las sesiones que quedan huérfanas
- Para qué se usa la contabilidad fuera de la banda ancha: auditoría del Wi-Fi, consumo de la VPN y evidencia ante incidentes
- Al revés: el servidor le habla al equipo, CoA-Request y Disconnect-Request ([RFC 5176](https://www.rfc-editor.org/rfc/rfc5176), puerto 3799)
- Usos generales del CoA: reautenticar un puerto, mover a cuarentena, cerrar la sesión de un empleado despedido
- ACK, NAK y `Error-Cause`: cuando el equipo no puede cumplir
- El CoA en la banda ancha, para cortar y reconectar clientes, está en «BNG» y, desde el código, en «Automatizar el BNG»

**Laboratorios**

- Línea de tiempo de una sesión: conecta un empleado al Wi-Fi, déjalo navegar y desconéctalo, y mira cada registro de contabilidad con sus contadores; luego reinicia el punto de acceso y mira las sesiones que quedan sin cerrar
- Cuarentena en caliente: un equipo de la sede aparece infectado; manda un CoA para moverlo a la VLAN de cuarentena y otro para desconectarlo, y compara lo que vive el usuario en cada caso

**Lo que te llevas:** RADIUS no es solo preguntar al entrar: anota lo que pasa durante la sesión y puede cambiarla sin esperar a que el usuario vuelva a conectarse.

### 07. Proxies, realms y RadSec: RADIUS entre organizaciones

Cómo un pedido viaja de un servidor a otro según el dominio del usuario, cómo se detecta un servidor caído y cómo se protege el viaje con TLS y DTLS.

- La analogía del correo: el apellido después de la arroba dice a qué oficina se reenvía la carta
- El NAI ([RFC 7542](https://www.rfc-editor.org/rfc/rfc7542)): `usuario@dominio`, los *realms* y las reglas de reenvío
- El proxy por dentro: `Proxy-State`, reescritura de atributos y respuestas que vuelven por el mismo camino
- Servidores caídos: reintentos, *failover* y la verificación de vida con `Status-Server` ([RFC 5997](https://www.rfc-editor.org/rfc/rfc5997))
- RadSec: RADIUS sobre TLS ([RFC 6614](https://www.rfc-editor.org/rfc/rfc6614)) y sobre DTLS ([RFC 7360](https://www.rfc-editor.org/rfc/rfc7360)), con certificados en lugar de secretos
- Encontrar el servidor de otro dominio por DNS ([RFC 7585](https://www.rfc-editor.org/rfc/rfc7585))
- RADIUS/1.1: la propuesta del IETF para usar TLS sin depender de MD5
- Pasarelas RadSec de código abierto como `radsecproxy` para equipos que solo hablan UDP

**Laboratorios**

- Enruta el pedido: escribe usuarios con distintos dominios y una tabla de *realms*, y mira por qué proxies pasa cada pedido y dónde termina el que no tiene dueño
- Se cae un servidor: apaga uno de dos servidores con y sin `Status-Server`, y mira cuántos pedidos se pierden antes de que el proxy cambie de destino
- UDP o TLS: mira el mismo pedido pasar por una red pública por UDP y por RadSec, y qué ve un espía en cada caso

**Lo que te llevas:** El dominio del usuario dice quién lo autentica; entre organizaciones, RADIUS viaja por TLS y con certificados.

## Parte 3 · EAP y 802.1X: redes con puerta

La autenticación fuerte de las redes empresariales: un sobre que lleva cualquier método, los métodos con túnel, la puerta en el Wi-Fi y en el switch, y las federaciones que la llevan a todo el mundo.

### 08. EAP: un sobre para cualquier método de autenticación

Por qué hacía falta un protocolo que no eligiera el método, cómo viaja EAP dentro de RADIUS y de dónde salen las claves que después cifran la red.

- La analogía del sobre cerrado: el cartero (el equipo de red) lleva cartas que no puede ni necesita leer
- Los mensajes de EAP ([RFC 3748](https://www.rfc-editor.org/rfc/rfc3748)): Request, Response, Success y Failure
- La negociación del método: lo que propone el servidor y lo que acepta el usuario
- EAP dentro de RADIUS: `EAP-Message`, Access-Challenge y las rondas que siguen ([RFC 3579](https://www.rfc-editor.org/rfc/rfc3579))
- La identidad externa y la interna: por qué conviene `anonymous@dominio`
- Las claves que deja EAP (MSK): de la autenticación al cifrado del enlace
- Fragmentación: certificados que no caben en un paquete

**Laboratorios**

- Sigue el sobre: mira una autenticación EAP pasar por el portátil, el punto de acceso y RADIUS, y abre en cada salto lo que el equipo puede leer y lo que lleva cerrado
- Negocia el método: configura qué métodos acepta el servidor y cuáles el usuario, y mira en qué ronda se ponen de acuerdo o fracasan

**Lo que te llevas:** EAP separa el transporte del método: el equipo de red lleva el sobre y solo el servidor y el usuario lo abren.

### 09. EAP-TLS, PEAP y EAP-TTLS: certificados y túneles

Los métodos que se usan de verdad: certificados en los dos lados o un túnel TLS que protege una contraseña, y el error de configuración que los vuelve inútiles.

- EAP-TLS: certificados en el servidor y en cada equipo, el más fuerte y el más trabajoso
- EAP-TLS con TLS 1.3 ([RFC 9190](https://www.rfc-editor.org/rfc/rfc9190)): menos rondas y más privacidad (TLS por dentro está en «Criptografía»)
- PEAP: un túnel TLS y adentro MS-CHAPv2, el más común en redes con Active Directory
- EAP-TTLS: el túnel con PAP adentro y por qué permite guardar las contraseñas con *hash*
- TEAP y EAP-FAST: túneles que autentican al equipo y al usuario en la misma conexión
- El error clásico: no validar el certificado del servidor y entregarle la contraseña a un punto de acceso falso
- Repartir certificados a cientos de equipos: autoridad propia, inscripción automática y renovación
- Cuál elegir según la empresa, los equipos y el riesgo

**Laboratorios**

- EAP-TLS paso a paso: avanza mensaje por mensaje por un EAP-TLS completo, del EAP-Request/Identity al Access-Accept, y mira el certificado y la clave que deja cada uno
- El punto de acceso falso: monta un gemelo malvado del Wi-Fi de la sede y mira qué obtiene el atacante con PEAP sin validar el certificado, con validación y con EAP-TLS

**Lo que te llevas:** Un túnel solo protege si el usuario comprueba con quién lo abrió; validar el certificado del servidor no es opcional.

### 10. 802.1X: la puerta en el Wi-Fi empresarial y en el puerto del switch

Cómo un punto de acceso o un switch dejan pasar tráfico solo después de EAP: WPA2 y WPA3-Enterprise, puertos de switch, MAB para lo que no sabe autenticarse y el control de acceso a la red.

- El trío de 802.1X: suplicante, autenticador y servidor, y el puerto que empieza cerrado
- EAPOL: EAP sobre la red local, antes de tener dirección IP
- Wi-Fi WPA2 y WPA3-Enterprise: de la clave de EAP al saludo de cuatro pasos (el Wi-Fi de la casa está en «Cómo funciona un telco»)
- WPA3-Enterprise de 192 bits y el roaming rápido entre puntos de acceso
- El puerto del switch: uno o varios equipos por puerto, el teléfono IP y la computadora detrás
- MAB: impresoras, cámaras y equipos que no saben hacer 802.1X, y por qué una dirección MAC no es una identidad
- VLAN de invitados, de cuarentena y la regla de respaldo cuando RADIUS no responde
- Control de acceso a la red (NAC): perfiles de equipos, postura y CoA; PacketFence de código abierto y plataformas comerciales, como ejemplos

**Laboratorios**

- Abre el puerto: conecta a un switch simulado una laptop con certificado, un teléfono IP, una impresora y un equipo desconocido, y mira qué método usa cada uno, a qué VLAN entra y qué pasa si RADIUS cae
- De EAP a la clave del Wi-Fi: sigue la clave que deja EAP-TLS hasta el saludo de cuatro pasos y mira cómo cada empleado termina con una clave de cifrado distinta
- Falsifica la MAC: copia la dirección de la impresora en una laptop y mira qué obtiene con MAB solo y con perfilado de equipos

**Lo que te llevas:** Con 802.1X la red no da acceso por estar enchufado o cerca: el puerto se abre después de autenticar, y cada usuario tiene su propia clave.

### 11. Federaciones: eduroam y OpenRoaming

Cómo millones de personas se conectan al Wi-Fi de instituciones y lugares que no conocen, con su identidad de siempre, gracias a una cadena de proxies RADIUS y a Passpoint.

- La analogía del pasaporte: tu país te identifica y el aeropuerto extranjero solo comprueba con él
- eduroam: universidades de todo el mundo, una jerarquía de proxies por país y por región
- Lo que viaja y lo que no: identidad externa anónima, `Chargeable-User-Identity` ([RFC 4372](https://www.rfc-editor.org/rfc/rfc4372)) y `Operator-Name` ([RFC 5580](https://www.rfc-editor.org/rfc/rfc5580))
- OpenRoaming: la federación de la Wireless Broadband Alliance para el Wi-Fi público y comercial
- Passpoint (Hotspot 2.0): el teléfono pregunta al punto de acceso quién lo acepta antes de conectarse
- RadSec y descubrimiento por DNS: cómo se encuentran los servidores de miles de organizaciones
- Fibra Ejemplo en OpenRoaming: los puntos de Wi-Fi de las plazas como lugar que recibe y sus clientes como identidades
- La red móvil también autentica por Wi-Fi: EAP-SIM y EAP-AKA, el puente al capítulo de Diameter

**Laboratorios**

- Viaja con tu identidad: elige una persona de una universidad o de un proveedor de identidad y un lugar en otro país, y mira el camino de su pedido por cada proxy hasta su casa y de vuelta
- ¿Me aceptan aquí?: configura los consorcios y dominios que anuncia un punto de acceso Passpoint, y mira qué teléfonos se conectan solos y cuáles no

**Lo que te llevas:** En una federación nadie guarda las claves de todos: cada uno autentica a los suyos y los proxies llevan el pedido a casa.

## Parte 4 · Otros mundos de AAA

Donde RADIUS no alcanza o no es el mejor: la administración de equipos de red, la red móvil, la VPN, el segundo factor y los directorios donde viven las identidades.

### 12. TACACS+: quién administra los equipos de red y qué comandos puede escribir

El protocolo para entrar a la consola de routers y switches: autenticación, autorización por comando y registro de cada orden, separadas y sobre TCP.

- El problema: 150 equipos con la misma clave de administrador en un archivo compartido
- TACACS+ ([RFC 8907](https://www.rfc-editor.org/rfc/rfc8907)): TCP 49 y las tres preguntas en conversaciones separadas
- Autorizar comando por comando: el técnico puede ver, el ingeniero puede cambiar y nadie borra sin permiso
- La contabilidad de comandos: quién escribió qué, en qué equipo y a qué hora
- El cifrado de TACACS+ y su debilidad, y TACACS+ sobre TLS 1.3 como corrección del IETF
- RADIUS o TACACS+ para administrar equipos: qué ofrece cada uno
- La cuenta local de emergencia: cuando el servidor no responde y hay que entrar igual
- Servidores de código abierto como `tac_plus` y `tac_plus-ng`, y plataformas comerciales, como ejemplos

**Laboratorios**

- Escribe la política: define qué puede hacer cada rol del NOC de Fibra Ejemplo, escribe comandos como cada uno y mira cuáles se aceptan, cuáles se rechazan y qué queda en la contabilidad
- ¿Quién cambió esto?: un router de Fibra Ejemplo perdió una ruta a las 3 de la mañana; busca en la contabilidad de TACACS+ el comando, la persona y el equipo

**Lo que te llevas:** Para administrar equipos se autoriza cada comando y se registra cada orden; la cuenta compartida es la puerta que se cierra primero.

### 13. Diameter en la red móvil: autenticar, cobrar y aplicar políticas en 4G y 5G

El sucesor de RADIUS que usa la red móvil: conexiones estables entre pares, aplicaciones por interfaz, el control de políticas (Gx) y el cobro en línea (Gy), y qué cambia en 5G.

- Por qué RADIUS no alcanzaba en la red móvil, y Diameter ([RFC 6733](https://www.rfc-editor.org/rfc/rfc6733)): pares sobre TCP o SCTP, CER/CEA, DWR/DWA y AVP en lugar de atributos
- Aplicaciones e interfaces: S6a para autenticar al teléfono contra el HSS
- Gx: el PCRF le dice al núcleo qué velocidad y qué reglas tiene cada sesión de datos
- Gy: el cobro en línea, la cuota que se pide, se gasta y se renueva hasta que se acaba el saldo ([RFC 4006](https://www.rfc-editor.org/rfc/rfc4006))
- Agentes Diameter y el roaming entre operadores, y los riesgos de seguridad de esa red de interconexión
- 5G: funciones de servicio sobre HTTP/2 donde antes había Diameter, y lo que sigue usando Diameter
- RADIUS en la red móvil: autenticar en la red de la empresa a quien entra por un APN privado
- Fibra Ejemplo como operador móvil virtual: qué partes del AAA pone ella y cuáles el operador de la red

**Laboratorios**

- Se acaba el saldo: abre una sesión de datos prepago, consume, y mira cada pedido y respuesta de cuota por Gy hasta que el OCS deja de dar unidades y la sesión cambia de política por Gx
- RADIUS frente a Diameter: manda el mismo flujo de autenticación y cobro por los dos protocolos, y compara mensajes, conexiones y qué pasa cuando cae un servidor

**Lo que te llevas:** Diameter es AAA para una red que nunca se apaga: pares con estado, mensajes en las dos direcciones y el cobro en tiempo real.

### 14. VPN, segundo factor y directorios: lo que está detrás del servidor AAA

Cómo se autentica una VPN, cómo se agrega un segundo factor sin cambiar los equipos y cómo el servidor consulta a LDAP o Active Directory en lugar de guardar sus propias claves.

- La VPN de los técnicos de campo: RADIUS detrás de la VPN de IPsec con IKEv2 y EAP, y detrás de la VPN sobre TLS
- El segundo factor por RADIUS: Access-Challenge para el código y la aprobación en el teléfono
- Tiempos de espera: la notificación que tarda más que la paciencia del equipo de red
- Códigos de un solo uso (TOTP, [RFC 6238](https://www.rfc-editor.org/rfc/rfc6238)) y por qué un código por SMS es el factor más débil
- LDAP: preguntar al directorio quién es y a qué grupos pertenece
- Active Directory y MS-CHAPv2: por qué el servidor RADIUS tiene que unirse al dominio
- De los grupos del directorio a los atributos de la respuesta: la autorización por pertenencia
- AAA de red frente al inicio de sesión web con SAML y OpenID Connect, y los servicios RADIUS en la nube

**Laboratorios**

- Entra a la VPN: un técnico abre la VPN desde la calle; sigue el pedido del concentrador a RADIUS, de RADIUS al directorio y al servicio de segundo factor, y mira dónde se pierde el tiempo cuando la notificación tarda
- Grupos a permisos: mueve empleados entre grupos del directorio y mira cómo cambian su VLAN en la sede, sus redes en la VPN y sus comandos en TACACS+

**Lo que te llevas:** El servidor AAA no debería ser dueño de las identidades: consulta el directorio, suma el segundo factor y traduce grupos en permisos.

## Parte 5 · Construir y operar

Montar los servidores con código abierto, probarlos sin usuarios reales y operarlos con números, escala y seguridad.

### 15. Montar el AAA de Fibra Ejemplo: FreeRADIUS, hostapd y tac_plus

Un laboratorio completo con herramientas de código abierto: FreeRADIUS con EAP y directorio, hostapd como punto de acceso, un switch virtual, tac_plus, y las pruebas que lo verifican.

- Por qué FreeRADIUS como ejemplo: público, muy usado y bien documentado
- El recorrido de un pedido en FreeRADIUS: `authorize`, `authenticate`, `post-auth` y `accounting`
- Clientes, secretos y certificados: la configuración mínima y segura
- EAP-TLS y PEAP en FreeRADIUS, con LDAP detrás (FreeRADIUS con SQL para banda ancha está en «Automatizar el BNG»)
- hostapd como punto de acceso y servidor de pruebas, y `wpa_supplicant` como usuario
- Probar sin usuarios reales: `radclient`, `radtest`, `eapol_test` y pruebas automáticas en Python con `pytest`
- tac_plus para las consolas y un router virtual que le pregunta
- Servidores comerciales y en la nube como ejemplos del mercado: qué cambia y qué no

**Laboratorios**

- Recorre FreeRADIUS: manda un pedido y míralo pasar por cada sección y módulo, con lo que agrega o decide cada uno, hasta la respuesta
- Arma el laboratorio: conecta en un diagrama el punto de acceso, el switch, el router, los servidores y el directorio, y mira qué configuración falta para que cada flecha funcione
- Escribe la prueba: arma casos para un empleado, un invitado, una impresora y un técnico con segundo factor, córrelos contra el servidor de la página y mira cuál falla y por qué

**Lo que te llevas:** Todo el AAA se puede montar y ensayar con código abierto y usuarios simulados antes de que un empleado de verdad intente conectarse.

### 16. Operar, escalar y proteger el sistema AAA

Los números que dicen si el AAA está sano, cómo se duplica para que nadie se quede afuera, cómo se protege la llave de la red y cómo se diagnostica el «no me deja entrar».

- La telemetría del servidor: pedidos por segundo, rechazos por motivo, latencia y tiempo del directorio
- Registros que sirven: seguir un intento desde el equipo de red hasta el directorio
- Diagnosticar «no me deja entrar»: certificado vencido, reloj desfasado, clave cambiada, VLAN inexistente o servidor inalcanzable
- Alta disponibilidad: dos servidores o más, réplicas del directorio y la regla de respaldo en los equipos (la escala del RADIUS de banda ancha está en «Automatizar el BNG»)
- La mañana del lunes: todos los empleados a la vez y los certificados que vencen el mismo día
- Seguridad del propio AAA: redes de gestión, `Message-Authenticator` exigido, RadSec, secretos y certificados rotados
- Auditoría y datos personales: qué se guarda de cada conexión y por cuánto tiempo (la protección de datos en general está en «Protección de datos»)
- La hoja de ruta de Fibra Ejemplo: qué migrar primero hacia RadSec, EAP-TLS y TACACS+ cifrado

**Laboratorios**

- Tablero de un día: mira una jornada de autenticaciones en la sede, la VPN y las consolas, y encuentra la hora en que algo empezó a fallar y la causa
- Diagnostica cinco reclamos: lee el registro de cinco intentos fallidos y decide si es el certificado, la clave, el reloj, la política o la red
- El lunes a las 8: sube el número de empleados que se conectan a la vez, quita un servidor o haz lento el directorio, y mira la latencia, los rechazos y cuántos se quedan afuera

**Lo que te llevas:** El AAA es la llave de toda la red: se mide, se duplica, se protege y se audita como el sistema más crítico que es.
