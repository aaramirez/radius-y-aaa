# RADIUS y AAA: autenticar, autorizar y contar

> Cómo una red decide quién entra, qué puede hacer y cuánto usó: RADIUS a fondo (paquetes, atributos, secreto compartido, contabilidad, CoA, proxies, RadSec y Blast-RADIUS), EAP y 802.1X en Wi-Fi y en switches, eduroam y OpenRoaming, TACACS+ para administrar equipos, Diameter en la red móvil, VPN, MFA y directorios, y cómo se monta y se opera todo con FreeRADIUS, hostapd y tac_plus.

Autor: Alexander A. Ramírez M.. Licencia: CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es). Sitio: https://aaramirez.github.io/radius-y-aaa/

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

---

# Quién eres, qué puedes y cuánto usaste: la idea de AAA

*Cada vez que una red te deja entrar, un servidor que nadie ve hizo tres preguntas: quién eres, qué puedes hacer y cuánto usaste. Este capítulo separa esas preguntas, presenta a los cuatro actores de toda conversación AAA y recorre las cinco puertas que Fibra Ejemplo tiene que proteger en su propia casa.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/01-tres-preguntas.html.

Lunes, 8:12 de la mañana, en la sede de Fibra Ejemplo. Andrés, el vendedor de la tienda del centro, vino a una reunión del área comercial. Abre la laptop en el segundo piso y elige la red `FibraEjemplo-Sede`. La computadora le pide usuario y contraseña, Andrés los escribe y en dos segundos está conectado. Abre el sistema de ventas: funciona. Intenta abrir la consola de un router por curiosidad: la conexión no llega a ningún lado.

Tres pisos más abajo, en el centro de operaciones, Daniela entrega el turno de noche. Antes de irse escribe un comando en un router de la central Norte y el router lo acepta. Si Andrés escribiera ese mismo comando en ese mismo router, el router lo rechazaría, y además dejaría anotado que alguien lo intentó.

Ni Andrés ni Daniela vieron a nadie decidir. Pero alguien decidió, en milésimas de segundo, tres cosas sobre cada uno: **quién es**, **qué puede hacer** y **qué hizo**. Esa decisión la toma un servidor que vive en un rack de la red de gestión, y la persona que responde por él es Irene, del área de seguridad. Este curso trata de ese servidor, de los protocolos que usa y de lo que pasa cuando algo falla. Este primer capítulo dibuja el mapa.

## La analogía del edificio de oficinas

> **Imagínalo así.** Piensa en un edificio de oficinas grande. En la entrada hay una recepción: muestras tu documento, la recepcionista lo mira, mira tu cara y te reconoce, o no. Si te reconoce, te entrega una tarjeta. La tarjeta no abre todas las puertas: abre el piso de tu área, la cafetería y el estacionamiento, pero no la sala de servidores ni la oficina de la gerencia. Y cada vez que pasas por un torniquete, el torniquete anota tu tarjeta y la hora. Al final del mes, el edificio sabe quién entró, a qué pisos y cuántas horas estuvo.

En el edificio hay tres trabajos distintos, y cada uno lo hace una pieza distinta:

- **La recepción comprueba quién eres.** Mira el documento y lo compara con la cara. No decide a qué piso vas.
- **La tarjeta dice qué puedes hacer.** La programaron con tus permisos. La puerta de cada piso solo la lee y obedece: se abre o no se abre.
- **El torniquete anota lo que hiciste.** No juzga ni impide: registra.

Si el edificio confundiera esos tres trabajos, aparecerían problemas raros. Una recepción que también tuviera que abrir cada puerta sería un cuello de botella; una tarjeta que no supiera de quién es no serviría para auditar; un torniquete que decidiera quién pasa se volvería una segunda recepción, con criterios distintos a la primera.

Las redes hacen exactamente lo mismo, con otros nombres.

*Diagrama: **Tres preguntas, tres trabajos.** Tres columnas, una por pregunta, cada una con su color. Arriba, la escena del edificio: la recepción que mira el documento, la tarjeta que abre ciertos pisos y el torniquete que anota la hora. Debajo, lo mismo en la red: el servidor comprueba la contraseña o el certificado (autenticación); la respuesta dice a qué VLAN entra y qué comandos puede escribir (autorización); el equipo de red manda un registro al empezar, mientras dura y al terminar (contabilidad). Abajo de cada columna, qué responde cada una: sí o no; una lista de permisos; una línea de tiempo con números.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/01-tres-preguntas.html#01-diagrama-2))

## Autenticar, autorizar y contar

A esas tres preguntas se les llama **AAA** (*Authentication, Authorization and Accounting*, autenticación, autorización y contabilidad). Se pronuncia «triple A», y cada A es una pregunta distinta.

**Autenticación** (*authentication*): ¿eres quien dices ser? La persona, o su equipo, presenta una **identidad** (*identity*), por ejemplo un nombre de usuario, y una **credencial** (*credential*), algo que prueba que esa identidad es suya: una contraseña, un código del teléfono, un certificado. La respuesta es sí o no. No dice nada de lo que vas a poder hacer.

**Autorización** (*authorization*): ¿qué puedes hacer? Una vez que se sabe quién eres, se decide qué te toca: a qué red entras, qué servidores alcanzas, a qué velocidad, por cuánto tiempo, qué comandos puedes escribir en un router. La respuesta no es un sí o un no, sino una **lista de permisos**.

**Contabilidad** (*accounting*): ¿qué hiciste y cuánto usaste? La red deja registros: cuándo empezó la conexión, cuánto duró, cuántos datos pasaron, qué comando se escribió y en qué equipo. La palabra en español suena a dinero, y a veces lo es (en la banda ancha y en la red móvil se cobra con esos registros), pero en una empresa sirve sobre todo para **auditar**: saber quién estaba conectado cuando pasó algo.

### Por qué conviene separarlas

En la práctica las tres preguntas suelen viajar juntas: la misma respuesta que dice «sí, eres Andrés» dice también «entras a la red de ventas». Pero conviene pensarlas separadas por tres razones.

**Cambian a ritmos distintos.** La contraseña de Andrés cambia una vez al año. Sus permisos cambian cuando cambia de puesto. Los registros se escriben cada minuto. Si una sola pieza mezclara las tres cosas, cada cambio tocaría a las otras dos.

**Las puede responder gente distinta.** El directorio de la empresa sabe quién es Andrés y cuál es su contraseña. Quién puede entrar a qué red lo decide seguridad, con Irene. Los registros los consulta auditoría, o el NOC cuando investiga un incidente. Separar las preguntas permite que cada área sea dueña de la suya.

**Fallan de maneras distintas.** «Usuario o contraseña incorrectos» es una falla de autenticación. «Me conecté, pero no me abre el sistema de ventas» es casi siempre una falla de autorización: la red sabe quién eres, pero te mandó al lugar equivocado. «No sabemos quién estaba conectado a las tres de la mañana» es una falla de contabilidad. Quien atiende el reclamo y sabe distinguirlas, sabe dónde buscar.

Hay un orden natural: primero se autentica, después se autoriza y la contabilidad corre mientras dura la sesión. Se puede autenticar sin autorizar nada especial (todos los autenticados reciben lo mismo) y se puede contar sin autenticar (un punto de Wi-Fi abierto que solo registra cuántos equipos se conectaron), pero autorizar a alguien a quien no se autenticó es dar permisos a un desconocido.

Pon a prueba la distinción con situaciones de todos los días.

> **Laboratorio interactivo: ¿Cuál de las tres?**
>
> Quince situaciones del día en Fibra Ejemplo. Para cada una, elige si responde a la autenticación, a la autorización o a la contabilidad, y mira por qué. Al final, el laboratorio te dice cuáles confundiste y qué pista de la situación te habría ayudado.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/01-tres-preguntas.html#01-lab-1

## Los actores de toda conversación AAA

Cuando Andrés se conecta al Wi-Fi de la sede, intervienen cuatro piezas. Son las mismas cuando Daniela entra a un router, cuando Jorge abre la VPN desde la calle o cuando un cliente de banda ancha enciende su ONT. Cambian los nombres y los protocolos, no los papeles.

**El usuario o su equipo.** Quien quiere entrar: la laptop de Andrés, el teléfono de un invitado, la computadora de Daniela abriendo una consola. En las normas de redes con puerta se le llama **suplicante** (*supplicant*), el que suplica entrar, y es el software del equipo que presenta la identidad y la credencial.

**El que controla la puerta.** El equipo de red que tiene al usuario enfrente y que puede dejarlo pasar o no: el punto de acceso del Wi-Fi, el puerto del switch, el concentrador de la VPN, el propio router en el que Daniela escribe. En RADIUS se le llama **NAS** (*Network Access Server*, servidor de acceso a la red); el nombre viene de la época de los módems, y aunque hoy casi nunca es un «servidor», se quedó. Lo importante es lo que **no** hace: no sabe quién es Andrés ni qué permisos tiene. Pregunta.

**El servidor AAA.** El que recibe la pregunta del NAS y decide: comprueba la credencial, elige los permisos y guarda los registros. En Fibra Ejemplo son dos, `aaa-1` y `aaa-2`, en la red de gestión `10.10.0.0/16`, para que si uno cae el otro responda. Es la pieza de Irene.

**El directorio detrás.** El lugar donde viven las identidades: la lista de empleados, sus contraseñas (o algo derivado de ellas) y los grupos a los que pertenecen. Suele ser un **directorio** (*directory*) que se consulta con **LDAP** (*Lightweight Directory Access Protocol*, protocolo ligero de acceso a directorios), como Active Directory u OpenLDAP, que aquí aparecen como ejemplos del mercado. En Fibra Ejemplo lo administra Graciela, que también es la responsable del Wi-Fi de la sede. El servidor AAA no debería ser dueño de las identidades: le pregunta al directorio, y así una persona tiene una sola contraseña para todo.

*Diagrama: **Una conversación AAA de punta a punta.** Cuatro participantes de izquierda a derecha: la laptop de Andrés, el punto de acceso del segundo piso (el NAS), `aaa-1` y el directorio; el tiempo corre hacia abajo. ① La laptop presenta su identidad y su credencial al punto de acceso. ② El punto de acceso no decide: le pregunta a `aaa-1`. ③ `aaa-1` consulta al directorio si la contraseña es correcta y a qué grupos pertenece Andrés. ④ El directorio responde: correcta, grupo «ventas». ⑤ `aaa-1` contesta «sí» con los permisos: la red de ventas. ⑥ El punto de acceso abre la puerta y pone a la laptop en esa red. ⑦ Mientras dura la conexión, el punto de acceso le manda a `aaa-1` los registros de inicio, de avance y de fin. A la derecha, qué pregunta responde cada tramo: autenticación (② a ④), autorización (⑤ y ⑥) y contabilidad (⑦).* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/01-tres-preguntas.html#01-diagrama-3))

Fíjate en una consecuencia del diagrama: **el usuario nunca habla directamente con el servidor AAA.** La laptop habla con el punto de acceso, y el punto de acceso con el servidor. Eso tiene dos ventajas. El servidor queda escondido en una red a la que el usuario no llega, y cualquier equipo de red, de cualquier marca, puede usar el mismo servidor si habla el mismo protocolo. Y tiene un costo: el NAS tiene que ser de confianza, porque es el que traslada la pregunta y el que aplica la respuesta. Si el NAS miente, o si alguien se hace pasar por él, el servidor no se entera. El capítulo [El secreto compartido](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html) trata cómo se protege esa relación y por qué la protección clásica envejeció mal.

## Por qué centralizar

Podría hacerse todo sin servidor. El Wi-Fi de una casa funciona así: una sola clave, escrita en el router, que conocen todos. Cada router de una red chica puede tener su propio usuario `admin` con su contraseña. ¿Para qué un servidor aparte?

Mira las cuentas de Fibra Ejemplo sin él. Tiene unos 150 routers, switches y OLT que administra el NOC, decenas de puntos de acceso en la sede, un concentrador de VPN y 300 empleados. Si cada equipo guardara sus propios usuarios, habría que dar de alta a cada persona del NOC en 150 equipos; cada cambio de contraseña serían 150 cambios; y el día que alguien deja la empresa, habría que acordarse de borrarlo en 150 lugares. Siempre queda uno sin borrar. En la práctica, lo que pasa es peor: se crea un solo usuario compartido, `admin`, con la misma contraseña en todos los equipos, escrita en una planilla que circula por correo. Nadie sabe quién escribió cada comando, y cambiar esa contraseña es tan trabajoso que nunca se cambia.

Con un servidor central las cuentas se dan vuelta:

- **Una identidad por persona, no una por equipo.** Daniela entra a los 150 equipos con su propio usuario y su propia contraseña, la misma del correo y del Wi-Fi.
- **Un solo lugar para dar de baja.** Cuando alguien se va, Graciela lo desactiva en el directorio y, en ese instante, deja de entrar al Wi-Fi, a la VPN y a todos los routers.
- **Una sola política.** Quién puede qué se escribe una vez, en el servidor, y no en la configuración de cada equipo.
- **Un solo registro.** Todos los equipos le cuentan al mismo servidor quién entró y qué hizo. Cuando algo se rompe a las tres de la mañana, hay un solo lugar donde buscar.

*Diagrama: **Sin servidor central y con servidor central.** Dos mitades. A la izquierda, tres equipos de red (un router, un switch y un punto de acceso), cada uno con su propia lista de usuarios dibujada al lado; las listas no coinciden y en una sigue apareciendo una persona que ya se fue. Arriba, el costo: dar de baja a alguien son 150 cambios. A la derecha, los mismos tres equipos sin listas, unidos por flechas a `aaa-1` y `aaa-2`, que a su vez consultan un único directorio; la persona que se fue está tachada en un solo lugar. Arriba, el costo: un cambio. Una franja abajo recuerda el precio de centralizar: si los servidores no responden, nadie entra, y por eso son dos y cada equipo conserva una cuenta local de emergencia.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/01-tres-preguntas.html#01-diagrama-4))

Centralizar tiene un precio, y conviene decirlo desde el primer capítulo: **si el servidor AAA no responde, nadie entra.** Por eso nunca es uno solo, por eso vive en una red protegida y por eso cada equipo conserva una cuenta local de emergencia, guardada bajo llave, para el día en que no hay a quién preguntar. Los capítulos [TACACS+](https://aaramirez.github.io/radius-y-aaa/12-tacacs-plus.html) y [Operar, escalar y proteger](https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html) vuelven sobre ese precio.

### Práctica (en la terminal): ¿Tu Wi-Fi le pregunta a alguien?

Vas a mirar cómo se autentica la red Wi-Fi a la que está conectada tu computadora. Solo se lee la configuración de tu propio equipo: no cambia nada. Si usas cable, en Windows y en Linux la segunda línea muestra las redes guardadas.

```
# Windows (PowerShell)
netsh wlan show interfaces
netsh wlan show profiles

# macOS
system_profiler SPAirPortDataType

# Linux
nmcli -f IN-USE,SSID,SECURITY device wifi list
nmcli -f NAME,TYPE connection show
```

1. En Windows, busca la línea «Autenticación» (*Authentication*) de la red actual. En macOS, busca «Security» bajo «Current Network Information». En Linux, mira la columna `SECURITY` de la red marcada con un asterisco.
2. Compara con la tabla de abajo.

| Lo que dice | Qué significa |
|---|---|
| `WPA2-Personal`, `WPA3-Personal`, `WPA2 Personal`, o solo `WPA2` en Linux | Una clave compartida, la misma para todos. El punto de acceso decide solo; no hay servidor AAA |
| `WPA2-Enterprise`, `WPA3-Enterprise`, `WPA2 Enterprise`, `WPA2 802.1X` en Linux | Cada persona entra con su propia identidad. El punto de acceso le pregunta a un servidor AAA (casi siempre por RADIUS) |
| `Abierta`, `Open`, `None`, o la columna vacía en Linux | Sin clave. Puede haber un portal web después, pero el Wi-Fi en sí no autentica |

**Qué observar:** en tu casa casi seguro verás «Personal»: hay una sola clave y nadie lleva la cuenta de quién la usa. En una oficina, una universidad o un aeropuerto con eduroam verás «Enterprise»: detrás del punto de acceso hay un servidor que responde las tres preguntas para cada persona. El nombre exacto de cada campo cambia un poco con la versión del sistema y el idioma.

## De los módems de los noventa a hoy

La historia explica por qué el protocolo más usado para AAA tiene un nombre que suena antiguo.

A comienzos de los años noventa, conectarse a Internet era marcar un número de teléfono con un **módem** (*modem*, modulador-demodulador), el aparato que convertía los datos en sonidos que viajaban por la línea telefónica. Del otro lado, el proveedor tenía **bancos de módems** (*modem banks*): armarios con decenas de módems que atendían las llamadas. Cada banco tenía que decidir si quien llamaba era cliente, y cada proveedor tenía muchos bancos.

En 1991, Merit Network, la organización que operaba una red académica en Michigan, pidió propuestas para resolver ese problema. Livingston Enterprises, un fabricante de esos equipos, propuso un protocolo para que sus servidores de acceso PortMaster le preguntaran a un servidor central. Lo escribió Steve Willens, y se llamó **RADIUS** (*Remote Authentication Dial-In User Service*, servicio de autenticación remota de usuarios por marcación). El «*Dial-In*» del nombre es exactamente eso: los usuarios que llamaban por teléfono.

El protocolo se volvió estándar del **IETF** (*Internet Engineering Task Force*, grupo de trabajo de ingeniería de Internet), la organización que publica las normas de Internet como documentos numerados llamados **RFC** (*Request for Comments*, solicitud de comentarios). La primera, la **[RFC 2058](https://www.rfc-editor.org/rfc/rfc2058)**, salió en enero de 1997; la versión que se usa hoy es la **[RFC 2865](https://www.rfc-editor.org/rfc/rfc2865)**, de junio de 2000. La contabilidad quedó en un documento aparte, hoy la **[RFC 2866](https://www.rfc-editor.org/rfc/rfc2866)**.

Los módems desaparecieron, pero el problema que resolvía RADIUS no: un equipo que tiene al usuario enfrente y necesita preguntarle a otro qué hacer con él. Por eso RADIUS siguió vivo en cada nueva puerta que apareció:

- **La banda ancha**: el **BNG** (*Broadband Network Gateway*, pasarela de red de banda ancha) de un operador le pregunta a RADIUS por cada casa que se conecta.
- **El Wi-Fi empresarial**: desde los primeros años de la década de 2000, cada punto de acceso le pregunta a RADIUS por cada empleado.
- **El puerto del switch**: el mismo mecanismo, en el cable de cada escritorio.
- **La VPN**: el concentrador le pregunta a RADIUS por cada persona que entra desde afuera.
- **Las federaciones**: eduroam, desde 2003, encadena servidores RADIUS de universidades de todo el mundo.

Sobrevivió por tres razones que también son sus defectos. Es **simple**: un paquete corto por **UDP** (*User Datagram Protocol*, protocolo de datagramas de usuario), sin conexión previa. Es **extensible**: cualquiera puede agregar atributos nuevos sin cambiar el protocolo. Y está **en todas partes**: casi cualquier equipo de red del mercado lo habla. Esa misma simplicidad dejó su seguridad atada a **MD5** (*Message Digest 5*, resumen de mensaje 5), una función criptográfica de comienzos de los noventa, y eso tuvo consecuencias en 2024, como cuenta el capítulo [El secreto compartido](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html).

*Diagrama: **Treinta y cinco años de RADIUS.** Una línea de tiempo de izquierda a derecha, de 1991 a hoy. Arriba, los hitos del protocolo: la propuesta de Livingston para Merit (1991), la primera RFC (2058, 1997), la [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865) (2000), las extensiones para EAP ([RFC 3579](https://www.rfc-editor.org/rfc/rfc3579), [2003](https://www.rfc-editor.org/rfc/rfc2003)), RadSec sobre TLS ([RFC 6614](https://www.rfc-editor.org/rfc/rfc6614), [2012](https://www.rfc-editor.org/rfc/rfc2012)), el ataque Blast-RADIUS (2024) y la propuesta del IETF para dejar de usarlo sin protección. Debajo, en otro color, las puertas que se fueron sumando: módems, banda ancha, Wi-Fi empresarial con 802.1X, eduroam y la VPN. Las puertas de abajo cambian de tecnología; la pregunta de arriba sigue siendo la misma.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/01-tres-preguntas.html#01-diagrama-5))

### Práctica (en la terminal): Lee el acta de nacimiento de RADIUS

Vas a descargar el texto de la [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865) desde el sitio oficial de las RFC y buscar en él quién la escribió, qué puerto le asignaron y quién inventó el protocolo. Es un archivo de texto público.

```
# Windows (PowerShell)
curl.exe -s -o rfc2865.txt https://www.rfc-editor.org/rfc/rfc2865.txt
Select-String -Path rfc2865.txt -Pattern 'Livingston|Merit|Willens' | Select-Object -First 8
Select-String -Path rfc2865.txt -Pattern '1645|1812' | Select-Object -First 4
Select-String -Path rfc2865.txt -Pattern 'Access-Request|Access-Accept|Access-Reject|Access-Challenge' | Measure-Object

# macOS y Linux
curl -s -o rfc2865.txt https://www.rfc-editor.org/rfc/rfc2865.txt
grep -E 'Livingston|Merit|Willens' rfc2865.txt | head -8
grep -E '1645|1812' rfc2865.txt | head -4
grep -cE 'Access-Request|Access-Accept|Access-Reject|Access-Challenge' rfc2865.txt
```

1. En la primera búsqueda, mira la cabecera del documento (las empresas de los autores) y la sección de agradecimientos.
2. En la segunda, lee por qué el puerto «oficial» es el 1812 y no el 1645.
3. La última línea cuenta cuántas líneas del documento nombran los cuatro mensajes de acceso.

**Qué observar:** los autores trabajaban en Livingston y en Merit, y el agradecimiento nombra a Steve Willens y a los PortMaster. El texto explica que los primeros servidores usaban el puerto 1645, que chocaba con otro servicio, y que el asignado oficialmente es el 1812: por eso todavía hay equipos configurados con el 1645 y servidores que escuchan en los dos. Los cuatro mensajes aparecen en más de doscientas líneas: son el corazón del protocolo, y el capítulo [El paquete RADIUS](https://aaramirez.github.io/radius-y-aaa/03-el-paquete-radius.html) los abre byte por byte.

## El mapa de protocolos

RADIUS es el más conocido, pero no está solo. Este curso recorre seis protocolos, y conviene ubicarlos desde ahora para no confundirlos. La clave es preguntar **entre quiénes** habla cada uno.

| Protocolo | Entre quiénes habla | Para qué | En el curso |
|---|---|---|---|
| **RADIUS** | El NAS y el servidor AAA | Las tres preguntas para quien entra a una red | Capítulos 3 a 7 |
| **EAP** (*Extensible Authentication Protocol*, protocolo de autenticación extensible) | El usuario y el servidor AAA, pasando por el NAS sin que este lo lea | Llevar cualquier método de autenticación (contraseña, certificado, tarjeta SIM) dentro de un sobre | Capítulos 8 y 9 |
| **802.1X** (la norma IEEE de control de acceso por puerto) | El usuario y el NAS, en la red local, antes de tener dirección IP | Mantener cerrado el puerto del switch o el Wi-Fi hasta que EAP termine bien | Capítulos 10 y 11 |
| **TACACS+** (*Terminal Access Controller Access-Control System Plus*, sistema de control de acceso para controladores de terminales, versión ampliada) | El router o switch y su servidor | Las tres preguntas para quien **administra** el equipo, comando por comando | Capítulo 12 |
| **Diameter** (un juego de palabras: el doble del radio) | Los nodos de la red móvil entre sí | AAA y cobro en tiempo real en 4G, y parte de 5G | Capítulo 13 |
| **LDAP** | El servidor AAA y el directorio | Preguntar quién es alguien y a qué grupos pertenece | Capítulo 14 |

Dos ideas ordenan la tabla. La primera: **los protocolos se apilan, no compiten.** Cuando Andrés se conecta al Wi-Fi de la sede, su laptop habla 802.1X con el punto de acceso; adentro de 802.1X viaja EAP; el punto de acceso mete ese EAP dentro de RADIUS para llevarlo a `aaa-1`; y `aaa-1` le pregunta al directorio por LDAP. Cuatro protocolos en una sola conexión, cada uno en su tramo.

La segunda: **cada uno tiene su terreno.** RADIUS es para entrar a una red. TACACS+ es para administrar equipos, porque autoriza cada comando por separado y viaja sobre **TCP** (*Transmission Control Protocol*, protocolo de control de transmisión), con conexión. Diameter es para la red móvil, donde los servidores conversan sin parar en las dos direcciones. Hay zonas grises (se puede administrar un router con RADIUS, y muchos lo hacen), y los capítulos de cada uno explican cuándo conviene cuál.

*Diagrama: **Dónde vive cada protocolo.** Una conexión al Wi-Fi de la sede dibujada como tramos de izquierda a derecha: la laptop, el punto de acceso, `aaa-1` y el directorio. Encima de cada tramo, el protocolo que lo recorre, en capas: entre la laptop y el punto de acceso, 802.1X sobre la red local y EAP adentro; entre el punto de acceso y `aaa-1`, RADIUS sobre UDP con el mismo EAP adentro; entre `aaa-1` y el directorio, LDAP sobre TCP. EAP es la única capa que va de punta a punta: es el sobre que el punto de acceso traslada sin abrir. Debajo, en gris, los otros dos mundos del curso: un router que le pregunta a `tacacs-1` por TACACS+ sobre TCP, y dos nodos de la red móvil que hablan Diameter.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/01-tres-preguntas.html#01-diagrama-6))

## Fibra Ejemplo y sus cinco puertas

Fibra Ejemplo es el operador ficticio de los cursos de Telco: unos cien mil clientes de fibra en tres ciudades. Sus clientes de banda ancha se autentican con RADIUS cada vez que su ONT se conecta al BNG, con los servidores `radius-1` y `radius-2` que mantiene Ramiro. Esa historia, con sus sesiones, sus planes y sus órdenes de corte y reconexión, está contada en [BNG: la puerta de banda ancha](https://aaramirez.github.io/bng/temario.html) y, desde el código, en [Automatizar el BNG](https://aaramirez.github.io/automatizacion-del-bng/temario.html). Aquí la usaremos solo para comparar.

Este curso mira otra cosa: **la propia casa del operador**. Además de dar acceso a sus clientes, Fibra Ejemplo tiene que proteger el acceso a su red y a su gente. Irene lo resume en una lista de cinco puertas, y el curso le diseña, monta y opera el sistema AAA de cada una.

**1. El Wi-Fi de la sede.** Trescientos empleados, sus laptops y teléfonos, en la red `FibraEjemplo-Sede`, con **WPA2-Enterprise** y **WPA3-Enterprise** (los modos del Wi-Fi en que cada persona entra con su propia identidad). Pregunta el punto de acceso; responde `aaa-1` por RADIUS, con EAP adentro; detrás está el directorio de Graciela. Los invitados tienen su propia red, separada. La red de cable de los escritorios usa el mismo mecanismo en cada puerto del switch.

**2. Las consolas de los equipos.** Unos 150 routers, switches y OLT, como `OLT-NORTE-1` o `AGR-NORTE-1`, que administran Rodrigo, Daniela, Beatriz y el resto del NOC. Pregunta cada equipo; responde `tacacs-1` por TACACS+, que autoriza cada comando y anota quién lo escribió.

**3. La VPN de los técnicos.** Jorge, Marta, Raúl y los demás técnicos de campo entran desde la calle a los sistemas internos con una **VPN** (*Virtual Private Network*, red privada virtual), un túnel cifrado por Internet. Pregunta el concentrador de la VPN; responde `aaa-2` por RADIUS, con un segundo factor en el teléfono.

**4. El Wi-Fi público de las plazas.** Puntos de acceso que Fibra Ejemplo instaló en plazas de sus ciudades y que quiere sumar a **OpenRoaming**, la federación de Wi-Fi público con la que un teléfono se conecta solo, con la identidad de su proveedor. Pregunta el punto de la plaza; el pedido viaja por RADIUS de un servidor a otro hasta el proveedor de identidad del visitante, que puede estar en otro país.

**5. El móvil.** Un acuerdo para vender telefonía móvil como **operador móvil virtual** (*MVNO*, *Mobile Virtual Network Operator*), sobre la red de otro operador. Pregunta el núcleo de la red móvil; las respuestas viajan por Diameter, y una parte la pone Fibra Ejemplo y otra el dueño de la red.

*Diagrama: **Las cinco puertas de Fibra Ejemplo.** A la izquierda, quién quiere entrar en cada puerta: un empleado con su laptop, una persona del NOC con su consola, un técnico en la calle, un visitante en una plaza y un cliente móvil. En el medio, el equipo que controla cada puerta: el punto de acceso de la sede, un router de la red, el concentrador de VPN, el punto de Wi-Fi de la plaza y el núcleo móvil del operador anfitrión. A la derecha, en la red de gestión `10.10.0.0/16`, a quién le pregunta cada uno: `aaa-1` y `aaa-2` (RADIUS) para la sede, la VPN y la plaza; `tacacs-1` y `tacacs-2` (TACACS+) para las consolas; y Diameter hacia el operador anfitrión para el móvil. Detrás de todos, el directorio. En gris, abajo, la sexta puerta que no es de este curso: la ONT de un cliente, el BNG y `radius-1`, que se estudian en «BNG».* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/01-tres-preguntas.html#01-diagrama-1))

Las cinco puertas no se protegen igual, y elegir para cada una es lo que hace Irene durante todo el curso: qué método de autenticación, qué permisos, qué registros, qué pasa si el servidor no responde. Prueba tú.

> **Laboratorio interactivo: Las cinco puertas**
>
> Elige una puerta de Fibra Ejemplo y una persona que intenta entrar. Mira quién pregunta, a quién, con qué protocolo y por qué puerto, dónde está guardada la respuesta y qué registro queda. Compara dos puertas y fíjate en lo que cambia y en lo que se repite.
>
> Las direcciones y los nombres de los servidores son del ejemplo del curso. Los puertos son los registrados en la IANA para cada protocolo.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/01-tres-preguntas.html#01-lab-2

> **Un caso real.** Un operador FTTH de la región tenía la misma contraseña de administrador en todos sus routers y switches desde hacía años, guardada en una planilla compartida. Cuando una persona del equipo de red dejó la empresa, alguien propuso cambiarla y la idea se descartó: eran demasiados equipos para hacerlo en una noche y había scripts que la tenían escrita. Meses después, un cambio de configuración tiró un enlace de madrugada y no hubo forma de saber quién lo hizo, porque todos entraban con el mismo usuario. El proyecto que siguió no fue técnicamente difícil: un par de servidores AAA, una cuenta por persona, autorización por perfil y registro de cada comando. Lo difícil fue encontrar todos los scripts con la contraseña vieja. La lección: la cuenta compartida no ahorra trabajo, lo pospone hasta el peor momento.

> **En la práctica.** Cuando alguien de la sede llama diciendo «el Wi-Fi no me deja entrar», las tres preguntas ordenan la conversación. Si el mensaje es «usuario o contraseña incorrectos», es autenticación: contraseña vencida, cuenta bloqueada, certificado vencido o la laptop con la hora mal. Si se conecta pero «no le abre nada», es autorización: entró a la red equivocada o su grupo no tiene permiso para ese sistema. Si la queja llega días después («¿quién estaba conectado anoche en el tercer piso?»), es contabilidad, y la respuesta está en los registros del servidor, no en el punto de acceso.

La idea con la que cierra este capítulo es la que se repite en todos los que siguen: **toda red con puerta responde las mismas tres preguntas; los protocolos cambian, las preguntas no.**

### Pruébate

- **¿Qué diferencia hay entre autenticar y autorizar?**
  Respuesta: Autenticar es comprobar que alguien es quien dice ser, y la respuesta es sí o no. Autorizar es decidir qué puede hacer una vez que se sabe quién es, y la respuesta es una lista de permisos.
- **Andrés se conecta al Wi-Fi de la sede, pero no puede abrir el sistema de ventas. ¿Cuál de las tres preguntas falló, probablemente?**
  Respuesta: La autorización: la red ya sabe quién es (si no, no se habría conectado), pero lo puso en una red o con permisos que no alcanzan ese sistema.
- **¿Cuáles son los cuatro actores de una conversación AAA y qué hace el NAS?**
  Respuesta: El usuario o su equipo, el equipo que controla la puerta (NAS), el servidor AAA y el directorio. El NAS tiene al usuario enfrente, le pregunta al servidor qué hacer y aplica la respuesta, pero no decide solo.
- **¿Por qué el usuario no habla directamente con el servidor AAA?**
  Respuesta: Porque el servidor queda en una red protegida a la que el usuario no llega, y porque así cualquier equipo de red que hable el protocolo puede usar el mismo servidor. El NAS es el intermediario.
- **Nombra dos ventajas de centralizar la autenticación de los 150 equipos del NOC y el precio que se paga.**
  Respuesta: Ventajas: una identidad por persona en lugar de una cuenta compartida, un solo lugar para dar de baja, una sola política y un solo registro de quién hizo qué. El precio: si el servidor no responde, nadie entra; por eso se duplica y cada equipo guarda una cuenta local de emergencia.
- **¿Por qué RADIUS lleva «*Dial-In*» en el nombre?**
  Respuesta: Porque nació a comienzos de los noventa para los bancos de módems de los proveedores, a los que los usuarios llamaban por teléfono.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué es el principio de mínimo privilegio y cómo se relaciona con la autorización?
   Pista: busca «principle of least privilege».
2. ¿Cómo funcionaba una conexión por módem telefónico y qué velocidad alcanzaba un módem V.90?
   Pista: busca «módem V.90 56 kbps».
3. ¿Qué diferencia hay entre los modos *Personal* y *Enterprise* de WPA2 en cómo se genera la clave que cifra el Wi-Fi?
   Pista: busca «WPA2-PSK vs WPA2-Enterprise PMK».
4. ¿Qué es el IETF, cómo se aprueba una RFC y qué diferencia hay entre una RFC «estándar» y una «informativa»?
   Pista: busca «IETF standards track informational RFC».
5. ¿Qué es un sistema de gestión de identidades (IAM) y en qué se diferencia de un servidor AAA de red?
   Pista: busca «identity and access management vs AAA».

### Para saber más

- [AAA y RADIUS, capítulo 20 de Cómo funciona un telco](https://aaramirez.github.io/telco/20-aaa-y-radius.html) · lectura
- [BNG, capítulo «RADIUS a fondo»: las tres preguntas en la banda ancha](https://aaramirez.github.io/bng/05-radius.html) · lectura
- [RFC 2865: Remote Authentication Dial In User Service (inglés)](https://www.rfc-editor.org/rfc/rfc2865) · norma
- [RFC 2866: RADIUS Accounting (inglés)](https://www.rfc-editor.org/rfc/rfc2866) · norma
- [Arquitectura de los sistemas de un telco: dónde vive el sistema RADIUS en el mapa](https://aaramirez.github.io/arquitectura-de-sistemas-telco/temario.html) · curso

---

# Probar quién eres: contraseñas, desafíos y certificados

*Demostrar una identidad por la red es más difícil que en una ventanilla: todo lo que viaja se puede copiar. Este capítulo recorre las formas de probar quién eres sin regalar la prueba en el camino (PAP, CHAP, MS-CHAPv2 y certificados) y muestra por qué cada una decide qué tiene que guardar el servidor y, por lo tanto, qué se puede robar.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html.

Irene tiene sobre la mesa dos pedidos que se contradicen. El primero viene de auditoría: «las contraseñas de los empleados no pueden estar guardadas en claro en ningún servidor; si alguien roba la base, no debe poder leerlas». El segundo viene de Graciela: «el Wi-Fi de la sede y la VPN tienen que seguir funcionando con las laptops y los teléfonos que ya tenemos, sin reinstalar nada».

Parecen pedidos de áreas distintas, pero chocan en un punto técnico que casi nadie mira: **la forma en que un equipo prueba la contraseña por la red decide cómo tiene que guardarla el servidor.** Hay métodos que obligan al servidor a conocer la contraseña tal cual, y otros que le permiten guardar solo una huella. Hay métodos en los que un espía con una captura puede adivinarla en su casa, y otros en los que no hay contraseña que adivinar.

Este capítulo recorre esos métodos de los más viejos a los más fuertes, con la pregunta de Irene siempre presente: si mañana alguien se lleva una copia de la base de `aaa-1`, ¿qué se llevó?

## Algo que sabes, algo que tienes, algo que eres

Para probar una identidad hay tres tipos de prueba, que se llaman **factores de autenticación** (*authentication factors*):

- **Algo que sabes**: una contraseña, un PIN, la respuesta a una pregunta. Es lo más barato y lo más común. Su problema es que se puede contar, adivinar, copiar o reutilizar en otro sitio.
- **Algo que tienes**: un teléfono que muestra un código, una tarjeta inteligente, una llave USB de seguridad, un **certificado digital** guardado en la laptop. Para usarlo hay que tenerlo en la mano o en el equipo. Su problema es que se pierde o se roba.
- **Algo que eres**: la huella digital, la cara, el iris. Se llaman datos **biométricos** (*biometrics*). Casi nunca viajan por la red: el teléfono o la laptop los comprueban en el propio equipo y, si coinciden, liberan una credencial de otro tipo (una clave guardada, un certificado).

Los factores se combinan porque cada uno falla de una manera distinta. Un ladrón que vio tu contraseña por encima del hombro no tiene tu teléfono; uno que se robó tu teléfono no sabe tu PIN. Pedir dos factores de tipos distintos se llama **autenticación multifactor** (*MFA*, *Multi-Factor Authentication*) o **de dos factores**. Dos contraseñas no son dos factores: son dos veces el mismo tipo de prueba.

*Diagrama: **Los tres factores y cómo se combinan.** Tres círculos que se cruzan: «algo que sabes» (contraseña, PIN), «algo que tienes» (teléfono con códigos, tarjeta, certificado en la laptop) y «algo que eres» (huella, cara). Donde se cruzan «sabes» y «tienes», el ejemplo de la VPN de los técnicos: contraseña más el código del teléfono. Donde se cruzan «tienes» y «eres», el teléfono que libera su certificado con la huella. A la derecha, una nota con trampa: dos contraseñas siguen siendo un solo factor. Debajo de la nota, cómo suele fallar cada factor: se adivina o se reutiliza; se pierde o se roba; no se puede cambiar si se filtra.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html#02-diagrama-1))

En Fibra Ejemplo, la VPN de los técnicos pide contraseña y un código del teléfono: dos factores. El Wi-Fi de la sede, hoy, pide solo contraseña. Los capítulos [EAP-TLS, PEAP y EAP-TTLS](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html) y [VPN, segundo factor y directorios](https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html) muestran cómo se suma el segundo factor sin cambiar los equipos de red. Este capítulo se queda en el primer factor, la contraseña, y en el certificado, porque ahí se juega la decisión del almacén.

## PAP: la contraseña viaja y el servidor la compara

El método más simple es el que cualquiera inventaría: el usuario manda su nombre y su contraseña, y el servidor los compara con lo que tiene guardado. Se llama **PAP** (*Password Authentication Protocol*, protocolo de autenticación por contraseña) y nació en los años noventa para **PPP** (*Point-to-Point Protocol*, protocolo punto a punto), el protocolo con que los módems hablaban con el banco de módems del proveedor.

En PPP, PAP manda la contraseña **en claro**: cualquiera que escuche la línea la lee. Pero cuando el NAS la reenvía al servidor por RADIUS, ya no viaja en claro. RADIUS la mete en el atributo `User-Password` **ocultada**: la mezcla con una cifra que sale del secreto compartido entre el NAS y el servidor y del número al azar de la cabecera del pedido. El capítulo [El secreto compartido](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html) muestra la cuenta byte por byte; aquí basta con saber que solo quien conoce el secreto puede deshacer la mezcla.

*Diagrama: **PAP de punta a punta.** Tres participantes: el equipo del usuario, el NAS (un concentrador o un punto de acceso) y `aaa-1`; el tiempo corre hacia abajo. ① El equipo manda usuario y contraseña al NAS; en el PPP original, en claro (una lupa sobre la flecha muestra que se lee). ② El NAS arma un Access-Request con `User-Name` y la contraseña ocultada con el secreto compartido en `User-Password`. ③ `aaa-1` deshace la mezcla con el mismo secreto, obtiene la contraseña y la compara con lo guardado; puede guardar solo una huella lenta de la contraseña y calcularla en el momento. ④ Responde Access-Accept o Access-Reject. ⑤ El NAS deja pasar o no. A la derecha, quién ve la contraseña en algún momento: el equipo, el NAS y el servidor.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html#02-diagrama-2))

PAP tiene una virtud que sorprende: **es el método que mejor protege el almacén.** Como al servidor le llega la contraseña tal cual, puede guardar solo una **huella** (*hash*) calculada con una función lenta y con sal, como bcrypt, PBKDF2 o Argon2, y repetir el cálculo con lo que llega para comparar. Si alguien roba la base, se lleva huellas difíciles de revertir.

Y tiene dos defectos serios. El primero: **la contraseña existe, entera, en el NAS y en el servidor durante cada intento**, y viaja protegida solo por el secreto compartido y MD5. Quien tenga el secreto y una captura del tráfico entre el NAS y el servidor recupera la contraseña. El segundo: si el tramo entre el usuario y el NAS no está cifrado (el PPP de los módems, una consola sin cifrar), la contraseña viaja a la vista.

Por eso PAP «a secas» casi no se usa hacia los usuarios. Se usa, y mucho, **dentro de un túnel cifrado**: la laptop abre primero un canal cifrado con **TLS** (*Transport Layer Security*, seguridad de la capa de transporte), el mismo protocolo que protege las páginas web, con el servidor y, adentro, manda la contraseña como en PAP. Es la idea de **EAP-TTLS** (*EAP Tunneled TLS*, EAP con túnel TLS), que el capítulo [EAP-TLS, PEAP y EAP-TTLS](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html) desarrolla.

## CHAP: desafío y respuesta

Para no mandar la contraseña, en 1996 se publicó un método más ingenioso: **CHAP** (*Challenge Handshake Authentication Protocol*, protocolo de autenticación por desafío), en la **[RFC 1994](https://www.rfc-editor.org/rfc/rfc1994)**. La idea se entiende con una analogía.

> **Imagínalo así.** Imagina una contraseña de bar clandestino que no quieres decir en voz alta, porque el de la mesa de al lado escucha. El portero, en lugar de preguntarte la contraseña, te dice un número al azar: «treinta y siete». Tú haces una cuenta secreta que solo conocen él y tú, mezclando la contraseña con el treinta y siete, y respondes «noventa y dos». El portero hace la misma cuenta y, si le da noventa y dos, te deja pasar. El de la mesa de al lado oyó «treinta y siete» y «noventa y dos», pero mañana el portero dirá otro número y esa respuesta ya no sirve.

En CHAP, el número al azar se llama **desafío** (*challenge*) y la cuenta secreta es la función **MD5** (*Message Digest 5*, resumen de mensaje 5), una **función hash** (*hash function*): toma cualquier cantidad de bytes y devuelve una huella de 16 bytes, de manera que es fácil calcular la huella y muy difícil volver de la huella a lo que la produjo. La respuesta es:

**respuesta = MD5(identificador + contraseña + desafío)**

El **identificador** (*identifier*) es un número de un byte que acompaña a cada desafío para emparejarlo con su respuesta. El desafío lo inventa el que controla la puerta, distinto cada vez, y puede repetirse durante la conexión para comprobar que del otro lado sigue estando la misma persona.

Dentro de RADIUS, la conversación queda así: el NAS inventa el desafío y se lo manda al equipo del usuario; el equipo calcula la respuesta y la devuelve; el NAS mete la respuesta en el atributo `CHAP-Password` (un byte de identificador y los 16 de la respuesta) y el desafío en `CHAP-Challenge`, y le pregunta al servidor. Si el desafío mide justo 16 bytes, el NAS puede ahorrarse el atributo `CHAP-Challenge` y usar como desafío el **autenticador** de la cabecera, el número al azar que todo Access-Request ya lleva ([RFC 2865](https://www.rfc-editor.org/rfc/rfc2865)). El servidor busca la contraseña de ese usuario, hace la misma cuenta y compara.

*Diagrama: **CHAP dentro de RADIUS.** Tres participantes: el equipo del usuario, el NAS y `aaa-1`; el tiempo corre hacia abajo. ① El NAS manda un desafío al azar con su identificador (7). ② El equipo calcula MD5(7 + contraseña + desafío) y devuelve solo esos 16 bytes. ③ El NAS arma el Access-Request con `CHAP-Password` (el 7 y la respuesta) y `CHAP-Challenge` (el desafío). ④ `aaa-1` busca la contraseña **en claro**, hace la misma cuenta y compara. ⑤ Access-Accept o Access-Reject. Sobre las flechas ① y ②, una lupa: lo que un espía puede copiar (el desafío y la respuesta, nunca la contraseña). A la derecha, en naranja, el costo: el servidor tiene que conocer la contraseña tal cual.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html#02-diagrama-3))

Escríbelo tú y mira lo que ve un espía.

> **Laboratorio interactivo: Desafío y respuesta**
>
> Escribe una contraseña y pide un desafío al servidor: mira la respuesta CHAP calculada con MD5, byte por byte. Después ponte del lado del espía, que copió el desafío y la respuesta: intenta reutilizar la respuesta con un desafío nuevo y pruébale un diccionario de contraseñas comunes. Cambia la contraseña por una que esté en el diccionario y por una larga y rara, y compara.
>
> Diccionario del espía (veinte contraseñas comunes y algunas de la empresa):
>
> El MD5 se calcula de verdad en tu navegador; la velocidad del atacante es un orden de magnitud para una tarjeta gráfica común, no una medición.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html#02-lab-1

El laboratorio deja ver las dos caras de CHAP.

**Lo que gana**: la contraseña no viaja nunca, ni en claro ni ocultada. Y una respuesta copiada no sirve otra vez, porque el siguiente desafío será otro. Eso último se llama **resistencia a la repetición** (*replay protection*).

**Lo que pierde**: dos cosas, una visible y otra no tanto. La visible: con el desafío y la respuesta, un espía puede **probar contraseñas en su casa**, sin hablar con ningún servidor, a la velocidad que dé su computadora. Si la contraseña es una palabra común, la encuentra. Eso se llama **ataque de diccionario fuera de línea** (*offline dictionary attack*), y es la amenaza que más importa de aquí en adelante. La menos visible: **el servidor tiene que conocer la contraseña tal cual** para hacer la cuenta. No puede guardar una huella lenta, porque de una huella no se puede volver a la contraseña para mezclarla con el desafío. CHAP protege el cable y desprotege el almacén.

### Práctica (en la terminal): Calcula una respuesta CHAP y pruébale un diccionario

Vas a calcular con Python la respuesta CHAP de Andrés para un desafío fijo, comprobar que una contraseña distinta da otra respuesta y hacer, en tu propia computadora, lo que haría un espía con lo que viajó. Todo es local y con contraseñas de laboratorio. Con el proyecto del curso instalado, compara además con su función `chap_respuesta`.

```
# Windows
python -c "import hashlib; print(hashlib.md5(bytes([7]) + b'andres-lab-2026' + bytes.fromhex('1a2b3c4d5e6f708192a3b4c5d6e7f801')).hexdigest())"
python -c "import hashlib; print(hashlib.md5(bytes([7]) + b'andres-lab-2027' + bytes.fromhex('1a2b3c4d5e6f708192a3b4c5d6e7f801')).hexdigest())"
python -c "import hashlib; d=bytes.fromhex('1a2b3c4d5e6f708192a3b4c5d6e7f801'); r='92e607de79d03b9a4960e2561195b3bb'; print([p for p in ['123456','fibra2026','andres2026','andres-lab-2026','qwerty'] if hashlib.md5(bytes([7])+p.encode()+d).hexdigest()==r])"
python -c "from radius.chap import chap_respuesta; print(chap_respuesta(7, 'andres-lab-2026', bytes.fromhex('1a2b3c4d5e6f708192a3b4c5d6e7f801')).hex())"

# macOS y Linux
python3 -c "import hashlib; print(hashlib.md5(bytes([7]) + b'andres-lab-2026' + bytes.fromhex('1a2b3c4d5e6f708192a3b4c5d6e7f801')).hexdigest())"
python3 -c "import hashlib; print(hashlib.md5(bytes([7]) + b'andres-lab-2027' + bytes.fromhex('1a2b3c4d5e6f708192a3b4c5d6e7f801')).hexdigest())"
python3 -c "import hashlib; d=bytes.fromhex('1a2b3c4d5e6f708192a3b4c5d6e7f801'); r='92e607de79d03b9a4960e2561195b3bb'; print([p for p in ['123456','fibra2026','andres2026','andres-lab-2026','qwerty'] if hashlib.md5(bytes([7])+p.encode()+d).hexdigest()==r])"
python3 -c "from radius.chap import chap_respuesta; print(chap_respuesta(7, 'andres-lab-2026', bytes.fromhex('1a2b3c4d5e6f708192a3b4c5d6e7f801')).hex())"
```

1. La primera línea es la respuesta que mandaría la laptop de Andrés: anótala.
2. La segunda cambia un solo carácter de la contraseña: compara las dos respuestas.
3. La tercera es el espía: tiene el identificador, el desafío y la respuesta, y prueba cinco contraseñas.
4. La cuarta corre dentro de la carpeta del proyecto, con su entorno activado: debe dar lo mismo que la primera.

**Qué observar:** la respuesta de Andrés es `92e607de79d03b9a4960e2561195b3bb`, y cambiar un carácter da una respuesta que no se parece en nada (`0b3b104c…`): por eso no se puede «acercar» a la contraseña de a poco. Pero el espía la encontró en la lista, sin hablar con ningún servidor. Con cinco palabras tarda nada; con un diccionario de millones, una computadora común tarda segundos o minutos. La única defensa de CHAP es que la contraseña no esté en ningún diccionario.

### Práctica (en la terminal): Encuentra PAP y CHAP en una captura pública

El wiki de Wireshark, el analizador de tráfico gratuito, publica capturas de ejemplo. Vas a abrir una con tráfico RADIUS de laboratorio y comparar un pedido con PAP y uno con CHAP. Necesitas **Wireshark** instalado (gratuito para Windows, macOS y Linux); no capturas nada de tu red, solo abres un archivo.

```
# Windows (PowerShell)
curl.exe -L -o radius_localhost.pcapng https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/radius_localhost.pcapng

# macOS y Linux
curl -L -o radius_localhost.pcapng https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/radius_localhost.pcapng
```

1. Abre el archivo en Wireshark y escribe el filtro `radius.id == 97`. Abre el Access-Request y despliega sus atributos: busca `User-Name` y `User-Password`.
2. Cambia el filtro a `radius.id == 168` y abre el Access-Request: busca `CHAP-Password` y fíjate en su largo.
3. En ese mismo pedido, busca un atributo `CHAP-Challenge`, y mira el campo `Authenticator` de la cabecera.

**Qué observar:** en el pedido 97, el usuario `steve` viaja a la vista y `User-Password` es una tira de 16 bytes sin sentido: la contraseña está ahí, ocultada con el secreto compartido (Wireshark la mostraría si le dieras el secreto). En el pedido 168 no hay `User-Password` sino `CHAP-Password`, de 19 bytes: 2 de cabecera, 1 de identificador y los 16 de la respuesta MD5. Y no hay `CHAP-Challenge`: el desafío es el autenticador de 16 bytes de la cabecera, el atajo que permite la [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865). Con ese par, un espía podría probarle un diccionario, como en la práctica anterior.

## MS-CHAPv2 y su caída

Microsoft quiso mejorar CHAP para sus redes y publicó su propia versión, **MS-CHAP**, y después **MS-CHAPv2** (*Microsoft Challenge Handshake Authentication Protocol version 2*), descrito en la **[RFC 2759](https://www.rfc-editor.org/rfc/rfc2759)** del año 2000. Es la versión que más se usa todavía, porque viene en todos los sistemas operativos y porque está detrás de **PEAP** (*Protected EAP*, EAP protegido), el método de Wi-Fi empresarial más común en redes con Active Directory.

MS-CHAPv2 agregó dos cosas buenas a CHAP. La primera, **autenticación mutua** (*mutual authentication*): no solo el usuario prueba que conoce la contraseña; el servidor también le devuelve una prueba de que la conoce, así el usuario sabe que no habla con un impostor. La segunda: **el servidor no necesita la contraseña en claro**, le alcanza con una huella de ella, el **hash NT** (*NT hash*), que es la misma que guarda Active Directory: la función MD4 aplicada a la contraseña escrita en UTF-16.

El problema está en cómo usa ese hash. La cuenta, simplificada, es esta:

1. El servidor manda un desafío de 16 bytes y el usuario agrega otro suyo, también de 16. Con los dos desafíos y el nombre del usuario, los dos calculan un resumen de **8 bytes** con **SHA-1** (*Secure Hash Algorithm 1*, algoritmo de hash seguro 1), otra función hash.
2. El hash NT de la contraseña mide 16 bytes. Se le agregan 5 ceros para llegar a 21 y se corta en **tres pedazos de 7 bytes**.
3. Cada pedazo se usa como clave de **DES** (*Data Encryption Standard*, estándar de cifrado de datos), un algoritmo de cifrado de los años setenta con claves de 56 bits, para cifrar los mismos 8 bytes del paso 1.
4. La respuesta son los tres resultados pegados: 24 bytes.

*Diagrama: **Por qué MS-CHAPv2 equivale a una sola clave DES.** Arriba, el hash NT de la contraseña (16 bytes) con cinco ceros agregados al final, en una barra de 21 bytes partida en tres tramos de 7: K1, K2 y K3. K3 tiene 2 bytes desconocidos y 5 ceros conocidos. Debajo, tres cajas DES que cifran el mismo resumen de 8 bytes, cada una con su clave, y producen los tres pedazos de la respuesta. Abajo, el costo para un atacante que tiene una captura: K3, 65.536 intentos (un instante); K1 y K2, 2⁵⁶ intentos cada una, pero se prueban a la vez porque cifran el mismo texto: en total, como romper una sola clave DES. Al final, en naranja, la consecuencia: quien recupera K1, K2 y K3 tiene el hash NT completo, y con él puede autenticarse como el usuario sin conocer la contraseña.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html#02-diagrama-4))

Mira el diagrama con ojos de atacante que tiene una captura (el desafío y la respuesta):

- **El tercer pedazo es casi gratis.** De sus 7 bytes, 5 son ceros que todos conocen. Quedan 2 bytes desconocidos: 65.536 posibilidades, que una computadora prueba en un instante.
- **Los otros dos se atacan juntos.** Cada uno es una clave DES de 56 bits, pero como los dos cifran el mismo texto, se prueba cada clave posible una sola vez y se compara contra los dos resultados. El trabajo total es el de romper **una** clave DES: 2⁵⁶ intentos.
- **El resultado es el hash NT, no la contraseña.** Y en MS-CHAPv2 el hash NT vale tanto como la contraseña: con él se calcula cualquier respuesta futura. No hace falta averiguar la contraseña.

En 2012, en la conferencia DEF CON, Moxie Marlinspike y David Hulton mostraron que, con hardware especializado, se recorren todas las claves DES en alrededor de un día, sin importar lo larga que sea la contraseña. Ese mismo año, Microsoft publicó un aviso de seguridad que recomienda no usar MS-CHAPv2 sin protección: solo dentro de un túnel cifrado como PEAP, con el certificado del servidor validado. La fuerza de la contraseña, que en CHAP era la única defensa, aquí deja de importar.

Hay una lección de diseño que vale para todo el curso: MS-CHAPv2 es seguro **solo dentro de un túnel en el que el usuario comprobó con quién habla**. Si la laptop no valida el certificado del servidor, un punto de acceso falso puede abrir el túnel, recibir el MS-CHAPv2 y llevárselo a romper. El capítulo [EAP-TLS, PEAP y EAP-TTLS](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html) lo muestra con un gemelo malvado del Wi-Fi de la sede.

## El dilema del almacén

Ahora se puede contestar la pregunta de Irene. Cada método obliga al servidor a guardar algo distinto, y lo que se guarda es lo que se puede robar.

| Cómo guarda el servidor la contraseña | PAP (y EAP-TTLS con PAP) | CHAP | MS-CHAPv2 (y PEAP) | Si roban la base… |
|---|---|---|---|---|
| **En claro** (o cifrada de forma reversible) | Sí | Sí | Sí | se llevan las contraseñas, listas para usar aquí y en cualquier otro sitio donde la persona repita |
| **Hash NT** (MD4, sin sal, como Active Directory) | Sí: calcula el hash de lo que llega y compara | No | Sí | se llevan algo que en MS-CHAPv2 vale como la contraseña, y que se rompe rápido si la contraseña es débil |
| **Hash lento con sal** (bcrypt, PBKDF2, Argon2) | Sí | No | No | se llevan huellas que cuestan mucho revertir, una por una |
| **No hay contraseña** (certificados, EAP-TLS) | — | — | — | se llevan, como mucho, certificados públicos: nada que sirva para entrar |

La tabla tiene una consecuencia incómoda: **el método más viejo y más simple, PAP, es el único compatible con el mejor almacén**, siempre que viaje dentro de un túnel. Y los métodos de desafío y respuesta, pensados para proteger el cable, obligan a debilitar el almacén. Un **hash con sal** (*salted hash*) es una huella calculada sobre la contraseña junto con un valor al azar propio de cada usuario, la **sal** (*salt*), para que dos personas con la misma contraseña tengan huellas distintas y no sirvan tablas precalculadas; uno **lento** está hecho a propósito para que cada intento cueste, y así un diccionario de millones de palabras tarde años en vez de minutos.

Así se ve la decisión en Fibra Ejemplo. El directorio de Graciela es compatible con Active Directory y guarda el hash NT de cada empleado: eso habilita PEAP con MS-CHAPv2 en el Wi-Fi, que funciona con todos los equipos sin instalar nada. Irene acepta, con tres condiciones: que MS-CHAPv2 vaya siempre dentro del túnel de PEAP, que todas las laptops validen el certificado de `aaa-1` y que el plan a mediano plazo sea pasar las laptops de la empresa a certificados. El proyecto del curso refleja la mezcla: en su archivo de usuarios de laboratorio, unos tienen la contraseña en claro, Beatriz tiene solo el hash NT e Irene solo un hash lento, y cada uno puede entrar solo con los métodos que su almacén permite.

> **Laboratorio interactivo: Matriz de compatibilidad**
>
> Elige cómo guarda el servidor las contraseñas (en claro, con hash NT, con bcrypt o sin contraseñas, solo certificados) y mira qué métodos de autenticación quedan posibles y cuáles se rompen. Después simula un robo de la base y mira qué se lleva el ladrón en cada caso y cuánto le cuesta convertirlo en una contraseña.
>
> Los valores de la base son de laboratorio. El hash NT es MD4 de la contraseña en UTF-16; el de bcrypt es un ejemplo con el formato real ($2b$, costo 12, 22 caracteres de sal y 31 de huella).
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html#02-lab-2

### Práctica (en la terminal): El almacén en acción con el servidor del curso

Vas a levantar el servidor RADIUS del proyecto del curso, `aaa-1` en tu propia computadora, y pedirle que autentique a tres empleados con métodos distintos. En su archivo de laboratorio, Andrés tiene la contraseña en claro, Beatriz solo el hash NT e Irene solo un hash lento (PBKDF2). Necesitas el proyecto descargado e instalado según su README. En una terminal, dentro de la carpeta del proyecto y con el entorno activado:

```
python -m radius.servidor --detalle
```

En otra terminal, en la misma carpeta y con el entorno activado:

```
python -m radius.radclient auth andres andres-lab-2026 --metodo chap
python -m radius.radclient auth beatriz beatriz-lab-2026 --metodo chap
python -m radius.radclient auth beatriz beatriz-lab-2026 --metodo mschapv2
python -m radius.radclient auth irene irene-lab-2026 --metodo mschapv2
python -m radius.radclient auth irene irene-lab-2026
```

1. En cada línea, mira el resultado final y, si es un rechazo, el `Reply-Message` con el motivo.
2. En la terminal del servidor, busca la etapa `authorize`: dice qué métodos son posibles para cada usuario según cómo está guardada su contraseña.
3. Compara el tiempo que tarda la última respuesta con el de las demás. La solución del capítulo, `python -m cap02.solucion`, repite estas pruebas y además ataca una respuesta MS-CHAPv2 de laboratorio.

**Qué observar:** Andrés entra por CHAP porque el servidor tiene su contraseña en claro. Beatriz no entra por CHAP (el servidor no tiene la contraseña) pero sí por MS-CHAPv2, que trabaja con el hash NT. Irene no entra ni por CHAP ni por MS-CHAPv2: solo por PAP, la última línea. Y esa respuesta tarda bastante más que las otras (decenas de milisegundos en vez de uno), porque el servidor recalcula a propósito un hash lento: ese mismo costo, multiplicado por millones de intentos, es lo que frena a quien roba la base. Es la tabla de esta sección, funcionando.

## Certificados: una identidad firmada por alguien en quien confías

Todos los métodos anteriores comparten un punto débil: hay un secreto (la contraseña o su hash) que tienen las dos partes, y que se puede adivinar, robar o reutilizar. Los **certificados** cambian el juego.

> **Imagínalo así.** Un pasaporte no prueba nada por sí solo: cualquiera puede imprimir una libreta azul. Lo que lo hace creíble es que lo emitió un Estado en el que el aeropuerto confía, con sellos y firmas que el aeropuerto sabe verificar. Y para usarlo hay que ser la persona de la foto. El aeropuerto no necesita llamar a tu país cada vez: le basta con comprobar la firma y comparar la cara.

Un **certificado digital** (*digital certificate*) es un documento electrónico, en el formato **X.509**, que dice «esta **clave pública** pertenece a esta identidad» y está firmado por una **autoridad de certificación** (*CA*, *Certificate Authority*), alguien en quien las dos partes confían. La identidad puede ser una persona (`graciela@fibraejemplo.example`), un equipo (la laptop de Graciela) o un servidor (`aaa-1`).

La clave pública tiene una pareja, la **clave privada** (*private key*), que nunca sale del equipo. Para probar su identidad, el equipo no manda ningún secreto: firma un dato fresco con su clave privada, y el servidor comprueba la firma con la clave pública que viene en el certificado. Cómo funciona esa matemática y cómo se arma una **infraestructura de clave pública** (*PKI*, *Public Key Infrastructure*) está en el curso [Criptografía](https://aaramirez.github.io/criptografia/temario.html); aquí importan las consecuencias.

*Diagrama: **Una identidad firmada.** A la izquierda, una cadena de tres certificados de arriba abajo: la autoridad raíz de Fibra Ejemplo, una autoridad intermedia y, abajo, dos certificados hermanos: el de `aaa-1` y el de la laptop de Graciela. Flechas de firma bajan de cada autoridad al certificado que emitió. A la derecha, un certificado abierto, campo por campo: sujeto (a quién pertenece), clave pública, emisor (quién lo firmó), vigencia (desde y hasta), usos permitidos y la firma del emisor. Debajo, una llave cerrada con candado: la clave privada, que se queda en la laptop y nunca viaja. En el centro, las dos verificaciones que hace cada lado: la laptop comprueba que el certificado de `aaa-1` lo firmó una autoridad en la que confía, y `aaa-1` hace lo mismo con el de la laptop.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html#02-diagrama-5))

Con certificados en los dos lados, que es lo que hace **EAP-TLS** (*EAP Transport Layer Security*, EAP con TLS):

- **No hay nada que adivinar.** Una captura del tráfico no le sirve a un espía para probar un diccionario: no hay contraseña.
- **El servidor no guarda secretos de los usuarios.** Guarda la lista de autoridades en las que confía y, si quiere, una lista de certificados revocados. Robar su base no da acceso.
- **La identidad la prueba el equipo, no la memoria de la persona.** No hay contraseñas vencidas un lunes por la mañana ni contraseñas anotadas en un papel.

Tienen su costo, y no es menor: hay que emitir un certificado para cada equipo, instalarlo, renovarlo antes de que venza y revocarlo cuando el equipo se pierde. Un certificado vencido deja sin red a quien lo tenía, aunque todo lo demás esté bien. El capítulo [EAP-TLS, PEAP y EAP-TTLS](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html) trata cómo se reparten y se renuevan a cientos de equipos.

Y hay un uso de los certificados que no es opcional ni siquiera cuando el usuario entra con contraseña: **el certificado del servidor**. En PEAP y en EAP-TTLS, la laptop abre un túnel con `aaa-1` y le manda la contraseña adentro. Si no comprueba que el certificado del otro lado es de verdad el de `aaa-1`, firmado por la autoridad correcta, le puede estar entregando la contraseña a un impostor.

Si quieres ver uno, abre cualquier sitio con HTTPS, haz clic en el ícono a la izquierda de la dirección y busca el certificado: verás el sujeto, el emisor, las fechas de validez y la cadena hasta una autoridad raíz que tu navegador trae de fábrica. El de un servidor RADIUS tiene la misma forma; la diferencia es que su autoridad suele ser propia de la empresa, y por eso cada laptop tiene que tenerla instalada y configurada como la única válida para el Wi-Fi.

## Identidad de usuario o identidad de equipo

Hasta aquí se habló de «quién eres» como si siempre fuera una persona. Pero en la red de una empresa hay tres identidades posibles, y elegir cuál se autentica cambia lo que se puede hacer.

**La persona.** Graciela se autentica con su usuario y su contraseña, o con un certificado personal. La red sabe que es Graciela, esté en la laptop que esté. Sirve para dar permisos según el puesto y para auditar. Su límite: antes de que Graciela inicie sesión, la laptop no tiene red, y hay tareas que la laptop hace sola al encenderse (actualizaciones, políticas del dominio).

**El equipo.** La laptop se autentica con su propio certificado, emitido cuando la empresa la entregó. La red sabe que es una laptop de la empresa, aunque nadie haya iniciado sesión. Sirve para que el equipo tenga red desde que enciende y para que una laptop personal, aunque la use un empleado con su contraseña correcta, no entre a la red interna. Su límite: no dice quién la está usando.

**Los dos.** Algunos métodos autentican primero el equipo y después la persona, en la misma conexión, y la red decide con las dos respuestas: «laptop de la empresa y usuaria del NOC» entra a la red del NOC; «laptop personal y usuaria del NOC», a la de invitados. Es lo que hacen métodos como TEAP, que el capítulo [EAP-TLS, PEAP y EAP-TTLS](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html) presenta.

Hay un cuarto caso que se cuela en toda red: **los equipos sin persona**. Una impresora, una cámara, un teléfono IP no tienen a nadie que escriba una contraseña, y muchos no saben guardar un certificado. Se los reconoce por su dirección física, la **MAC** (*Media Access Control*, control de acceso al medio), que no es una prueba de nada porque se puede copiar. El capítulo [802.1X](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html) muestra cómo se los trata sin abrirles la puerta a todos.

| Qué se autentica | Con qué, típicamente | Qué sabe la red | Para qué sirve |
|---|---|---|---|
| La persona | Contraseña (PEAP, EAP-TTLS) o certificado personal | Quién es | Permisos por puesto y auditoría |
| El equipo | Certificado del equipo (EAP-TLS) | Que es un equipo de la empresa | Red desde el arranque; bloquear equipos personales |
| Los dos | Encadenados en la misma conexión (TEAP) | Quién y con qué equipo | Permisos según la combinación |
| Un equipo sin persona | Su dirección MAC (MAB) | Casi nada: la MAC se copia | Impresoras y cámaras, con permisos mínimos |

> **Un caso real.** Un operador de la región tenía el Wi-Fi corporativo con PEAP y MS-CHAPv2 desde hacía años, y las laptops estaban configuradas para «no validar el certificado del servidor», porque así se había resuelto un problema de instalación al principio. En una prueba de seguridad contratada, el equipo de pruebas instaló en el estacionamiento un punto de acceso con el mismo nombre de red. En una mañana obtuvo las respuestas MS-CHAPv2 de una docena de empleados, y en pocos días, con un servicio de cómputo en la nube, sus hashes NT. Nadie había hecho nada mal según su propio criterio: las contraseñas cumplían la política de complejidad. El cambio tuvo dos pasos: primero, distribuir a todas las laptops la autoridad de certificación propia y exigir la validación del servidor; después, migrar las laptops de la empresa a EAP-TLS con certificados de equipo. La lección: con MS-CHAPv2, la fuerza de la contraseña no protege; protege el túnel, y solo si se valida.

> **En la práctica.** Cuando alguien pregunta «¿qué método usamos en el Wi-Fi?», la respuesta útil no es una sigla sino tres datos: qué viaja (una contraseña, una respuesta a un desafío o una firma con certificado), dentro de qué (un túnel TLS validado o nada) y qué guarda el servidor (la contraseña, un hash NT, un hash lento o ningún secreto). Con esos tres datos se sabe qué riesgo se corre si alguien captura el tráfico y qué riesgo si alguien roba la base. Y antes de cambiar la forma de guardar las contraseñas en el directorio, conviene mirar la matriz: puede apagar de golpe el Wi-Fi de todas las laptops que usan PEAP.

La frase con la que Irene le contestó a auditoría resume el capítulo: **el método de autenticación decide qué tiene que saber el servidor; elegirlo es también elegir qué se puede robar.**

### Pruébate

- **¿Por qué una contraseña y una pregunta de seguridad no son autenticación de dos factores?**
  Respuesta: Porque las dos son «algo que sabes». Dos factores tienen que ser de tipos distintos, por ejemplo una contraseña y un código del teléfono.
- **En CHAP la contraseña nunca viaja. ¿Por qué entonces el servidor tiene que guardarla en claro?**
  Respuesta: Porque para verificar tiene que calcular MD5(identificador + contraseña + desafío) con la misma contraseña, y de una huella lenta no se puede volver a la contraseña para hacer esa cuenta.
- **Un espía capturó un desafío CHAP y su respuesta. ¿Puede usar esa respuesta para entrar mañana? ¿Qué sí puede hacer?**
  Respuesta: No puede reutilizarla, porque mañana el desafío será otro. Sí puede probar contraseñas en su computadora hasta encontrar una que dé la misma respuesta: un ataque de diccionario fuera de línea.
- **¿Por qué se dice que romper MS-CHAPv2 equivale a romper una sola clave DES?**
  Respuesta: Porque la respuesta son tres cifrados DES del mismo texto con tres pedazos del hash NT: el tercero tiene solo 2 bytes desconocidos y los otros dos se prueban a la vez, así que el trabajo total es recorrer una vez las 2⁵⁶ claves DES. Y el resultado, el hash NT, alcanza para autenticarse.
- **Auditoría exige guardar las contraseñas con bcrypt. ¿Qué métodos quedan posibles para el Wi-Fi?**
  Respuesta: Solo los que hacen llegar la contraseña al servidor, como PAP dentro de un túnel (EAP-TTLS con PAP), o los que no usan contraseña, como EAP-TLS con certificados. CHAP y MS-CHAPv2 (y por lo tanto PEAP con MS-CHAPv2) dejan de funcionar.
- **¿Qué ventaja tiene autenticar la laptop con un certificado de equipo además de la persona?**
  Respuesta: Que la red sabe que es un equipo de la empresa aunque nadie haya iniciado sesión, así tiene red desde que enciende, y que una laptop personal no entra a la red interna aunque el empleado use su contraseña correcta.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué es MD4, quién la diseñó y desde cuándo se la considera rota?
   Pista: busca «MD4 [RFC 6150](https://www.rfc-editor.org/rfc/rfc6150)».
2. ¿Qué diferencia hay entre bcrypt, PBKDF2 y Argon2, y cuál recomienda hoy OWASP para guardar contraseñas?
   Pista: busca «OWASP Password Storage Cheat Sheet».
3. ¿Qué es Kerberos y por qué Active Directory lo prefiere a NTLM para iniciar sesión en la red?
   Pista: busca «Kerberos vs NTLM».
4. ¿Qué son las llaves de seguridad FIDO2 y por qué se dice que resisten el *phishing*?
   Pista: busca «FIDO2 WebAuthn phishing resistant».
5. ¿Por qué el NIST desaconseja obligar a cambiar las contraseñas cada cierto tiempo?
   Pista: busca «NIST SP 800-63B password expiration».

### Para saber más

- [RFC 1994: PPP Challenge Handshake Authentication Protocol (CHAP) (inglés)](https://www.rfc-editor.org/rfc/rfc1994) · norma
- [RFC 2759: Microsoft PPP CHAP Extensions, Version 2 (inglés)](https://www.rfc-editor.org/rfc/rfc2759) · norma
- [Aviso de seguridad 2743314 de Microsoft sobre MS-CHAPv2 sin encapsular (inglés)](https://learn.microsoft.com/en-us/security-updates/securityadvisories/2012/2743314) · lectura
- [Tabla de compatibilidad entre métodos y formas de guardar contraseñas, de los autores de FreeRADIUS (inglés)](https://deployingradius.com/documents/protocols/compatibility.html) · referencia
- [NIST SP 800-63B: autenticadores y su ciclo de vida (inglés)](https://pages.nist.gov/800-63-4/sp800-63b.html) · norma

---

# El paquete RADIUS: pedido, respuesta y atributos en bytes

*Cuando un invitado se conecta al Wi-Fi de la sede, el punto de acceso manda 156 bytes por UDP y recibe unos cien de vuelta. Este capítulo abre esos bytes: los cuatro mensajes de acceso, la cabecera de 20 bytes, los atributos uno tras otro, los reintentos de un protocolo sin conexión y cómo leer todo eso en Python y en Wireshark.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/03-el-paquete-radius.html.

Martes, 10:40, en la recepción de la sede de Fibra Ejemplo. Un proveedor llega a una reunión y la recepcionista le entrega una tarjeta con un usuario y una contraseña: `invitado-0412`. El proveedor elige la red `FibraEjemplo-Invitados`, escribe los datos en la página que se abre y navega.

Graciela, que administra el Wi-Fi, tiene abierta en su pantalla una captura del tráfico entre el punto de acceso `AP-SEDE-07` y el servidor `aaa-1`. Lo que vio el proveedor como «escribí la contraseña y entré» son, en la captura, dos líneas: un paquete de 156 bytes que va del punto de acceso al servidor y uno de 110 que vuelve. En hexadecimal parecen ruido. Pero tienen una forma fija, y quien la conoce puede leer en ellos quién pidió entrar, desde qué equipo, por qué red, y qué le contestó el servidor.

Este capítulo enseña a leerlos. No hace falta memorizar números: hace falta entender la forma, que es siempre la misma. Con eso, cualquier servidor, cualquier biblioteca y cualquier captura se vuelven legibles.

## La conversación mínima

**RADIUS** (*Remote Authentication Dial-In User Service*, servicio de autenticación remota de usuarios por marcación) está definido en la **[RFC 2865](https://www.rfc-editor.org/rfc/rfc2865)**. La conversación de acceso tiene un pedido y tres respuestas posibles:

- **Access-Request** (pedido de acceso): el NAS, el equipo que controla la puerta, le pregunta al servidor si deja pasar a alguien, y le cuenta lo que sabe: quién dice ser, con qué credencial, desde qué equipo y por qué puerta.
- **Access-Accept** (acceso aceptado): «sí, y estas son sus condiciones». Las condiciones (la red, el tiempo, los filtros) viajan en el mismo mensaje.
- **Access-Reject** (acceso rechazado): «no». Puede traer un texto con el motivo, pero el NAS no lo necesita para actuar.
- **Access-Challenge** (desafío): «todavía no sé; necesito otro dato». El NAS le pide ese dato al usuario y vuelve a preguntar. Es la base de **EAP** (*Extensible Authentication Protocol*, protocolo de autenticación extensible) y del segundo factor, y tiene su sección más abajo.

> **Imagínalo así.** Piensa en una ventanilla que atiende por formulario. Quien llega llena un formulario con casillas numeradas, le pone un número de trámite y lo deja en la ventanilla. La oficina de atrás lo estudia y devuelve otro formulario con el mismo número de trámite: un sello verde con las condiciones, un sello rojo, o una nota que dice «falta un dato, complete esta casilla y vuelva a presentar». Nadie habla: todo va por formularios con casillas, y cada casilla tiene su número.

En la red, el formulario es el **paquete** (*packet*), las casillas son los **atributos** (*attributes*) y el número de trámite es el **identificador**. Fíjate en algo que la analogía deja claro: el servidor nunca habla primero. En la conversación de acceso, siempre pregunta el NAS y siempre responde el servidor. (Hay una excepción que se verá en el capítulo [Contar y cambiar](https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html): los mensajes con que el servidor le cambia algo al NAS en medio de una sesión.)

*Diagrama: **Las cuatro respuestas posibles.** Tres participantes: el equipo del invitado, el punto de acceso `AP-SEDE-07` (el NAS) y `aaa-1`; el tiempo corre hacia abajo. ① El invitado escribe usuario y contraseña. ② El punto de acceso manda un Access-Request con el identificador 42. Debajo, tres finales en carriles separados: ③a Access-Accept con la red de invitados y el tiempo, y el punto de acceso abre el paso; ③b Access-Reject, y el invitado ve «usuario o contraseña incorrectos»; ③c Access-Challenge con un `State`, el punto de acceso pide otro dato y ④ vuelve a preguntar con un Access-Request nuevo (identificador 43) que devuelve el mismo `State`. Todas las respuestas llevan el mismo identificador que su pedido, y todo viaja por UDP al puerto 1812 del servidor. A la derecha, la regla de la conversación.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/03-el-paquete-radius.html#03-diagrama-1))

## La cabecera de 20 bytes

Todo paquete RADIUS, de cualquier tipo, empieza igual: veinte bytes con cuatro campos. Después vienen los atributos.

| Bytes | Campo | Qué dice |
|---|---|---|
| 1 | **Código** (*Code*) | Qué clase de mensaje es |
| 1 | **Identificador** (*Identifier*) | El número de trámite: empareja cada respuesta con su pedido |
| 2 | **Largo** (*Length*) | Cuántos bytes mide el paquete entero, cabecera incluida |
| 16 | **Autenticador** (*Authenticator*) | En el pedido, un número al azar; en la respuesta, una firma |

**El código** es un número de 0 a 255. Los de la conversación de acceso y la contabilidad son pocos y conviene reconocerlos de vista:

| Código | Mensaje | Norma |
|---|---|---|
| 1 | Access-Request | [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865) |
| 2 | Access-Accept | [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865) |
| 3 | Access-Reject | [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865) |
| 4 | Accounting-Request | [RFC 2866](https://www.rfc-editor.org/rfc/rfc2866) |
| 5 | Accounting-Response | [RFC 2866](https://www.rfc-editor.org/rfc/rfc2866) |
| 11 | Access-Challenge | [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865) |
| 12 | Status-Server | [RFC 5997](https://www.rfc-editor.org/rfc/rfc5997) |
| 40 a 45 | Disconnect y CoA, con sus confirmaciones | [RFC 5176](https://www.rfc-editor.org/rfc/rfc5176) |

**El identificador** es un solo byte: va de 0 a 255. El NAS elige uno distinto para cada pedido que tiene pendiente, y el servidor lo copia en la respuesta. Así el NAS sabe a qué pedido corresponde cada respuesta, aunque lleguen desordenadas. Que sea un solo byte tiene consecuencias, que se ven en la sección de UDP.

**El largo** ocupa dos bytes y cuenta el paquete completo. La norma fija un mínimo de 20 (un paquete sin atributos, solo la cabecera) y un máximo de 4.096. Si llegan más bytes de los que dice el largo, los de más se ignoran; si llegan menos, el paquete se descarta.

**El autenticador** son 16 bytes y cambian de sentido según la dirección:

- En el **Access-Request**, es un **número al azar** que el NAS inventa para cada pedido, y que no debería poder adivinarse. Se llama **autenticador de pedido** (*Request Authenticator*). Sirve para dos cosas: como ingrediente para ocultar la contraseña en `User-Password`, y como «desafío» que la respuesta tiene que tener en cuenta.
- En la **respuesta**, es una **firma**: el servidor calcula el MD5 del paquete de respuesta, del autenticador del pedido y del **secreto compartido** (*shared secret*), una clave que solo conocen ese NAS y ese servidor. Se llama **autenticador de respuesta** (*Response Authenticator*). El NAS repite la cuenta y, si no coincide, descarta la respuesta: puede ser falsa o puede ser de otro pedido.

La cuenta exacta de esa firma, sus debilidades y el ataque Blast-RADIUS de 2024, que la aprovecha, son el tema del capítulo [El secreto compartido](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html). Aquí alcanza con la idea: **el pedido lleva un número al azar y la respuesta lleva una firma que depende de ese número y del secreto.**

*Diagrama: **La cabecera de un Access-Request, byte por byte.** Una regla de 20 casillas, una por byte. La primera, `01`, es el código (Access-Request); la segunda, `2a`, el identificador (42); la tercera y la cuarta, `00 9c`, el largo (156 bytes); las dieciséis siguientes, `3f 8e 1c 07 …`, el autenticador al azar. Debajo, el mismo esquema para la respuesta: código `02` (Access-Accept), el mismo identificador `2a`, el largo `00 6e` (110 bytes) y, en lugar del número al azar, una firma. Una flecha une los dos autenticadores: la firma de la respuesta se calcula con el número al azar del pedido y el secreto compartido. A la derecha, los atributos, que empiezan en el byte 21.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/03-el-paquete-radius.html#03-diagrama-2))

## Atributos: fichas de una carpeta

Después de la cabecera vienen los atributos, uno detrás de otro, hasta completar el largo del paquete. Cada uno tiene la misma forma, que se conoce como **TLV** (*Type-Length-Value*, tipo, largo y valor):

- **Tipo** (*Type*), 1 byte: qué atributo es. `1` es `User-Name`, `4` es `NAS-IP-Address`, `80` es `Message-Authenticator`.
- **Largo** (*Length*), 1 byte: cuánto mide el atributo entero, **contando estos dos bytes**.
- **Valor** (*Value*): el contenido, de largo menos 2 bytes.

> **Imagínalo así.** Imagina una carpeta llena de fichas de cartulina. Cada ficha tiene arriba, a la izquierda, un número que dice de qué es (1: nombre; 4: oficina que la manda), al lado cuántos centímetros mide, y después el contenido. Para leer la carpeta no necesitas saber de antemano cuántas fichas hay ni en qué orden vienen: lees el número, lees el tamaño, lees el contenido y saltas a la siguiente. Si encuentras una ficha con un número que no conoces, igual sabes cuánto mide, y la puedes saltar sin perderte.

Esa última frase es la clave de por qué RADIUS sobrevivió treinta años: **un equipo que no conoce un atributo puede saltarlo**, porque el largo le dice dónde empieza el siguiente. Así se pudieron agregar cientos de atributos nuevos sin cambiar el protocolo ni romper los equipos viejos. El capítulo [Autorizar con atributos](https://aaramirez.github.io/radius-y-aaa/04-autorizar-con-atributos.html) muestra el costo de esa tolerancia: un equipo que ignora en silencio un atributo importante.

Hay tres reglas más que conviene saber:

- **El valor mide como mucho 253 bytes**, porque el largo es un solo byte (255 como máximo) y ya incluye los dos de tipo y largo.
- **El orden casi nunca importa.** Los atributos pueden venir en cualquier orden, salvo los que se repiten con un sentido de secuencia (varios `Reply-Message` forman un solo texto) y unos pocos casos especiales.
- **Un atributo puede repetirse**, si su definición lo permite. Uno que debe aparecer una sola vez y aparece dos es un error.

El número de tipo es un byte: hay 255 tipos posibles, y a comienzos de la década de 2010 ya quedaban pocos libres. Cómo se resolvió (atributos extendidos y atributos de fabricante) está en el capítulo [Autorizar con atributos](https://aaramirez.github.io/radius-y-aaa/04-autorizar-con-atributos.html).

*Diagrama: **Un atributo es tipo, largo y valor.** Arriba, tres atributos del pedido del invitado dibujados como fichas: `01 0f` y las letras de `invitado-0412` (13 bytes de valor + 2 = 15); `04 06` y `0a 0a 3c 11`, que es la dirección `10.10.60.17`; `3d 06` y `00 00 00 13`, que es el número 19, «Wi-Fi IEEE 802.11». Debajo, cómo se recorre la lista: una flecha salta de ficha en ficha usando solo el largo, y una ficha con un tipo desconocido (gris) se salta igual. Abajo, los límites: el largo es un byte, así que un valor mide como mucho 253.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/03-el-paquete-radius.html#03-diagrama-3))

Ahora abre el paquete del invitado, byte por byte.

> **Laboratorio interactivo: Descifra el paquete**
>
> Llega el Access-Request del invitado en hexadecimal, tal como lo vio Graciela en la captura. Pasa el cursor (o el dedo, o el teclado) por cada byte y mira a qué campo de la cabecera o a qué atributo pertenece, qué parte del atributo es (tipo, largo o valor) y qué significa. Cambia a la respuesta del servidor y busca la VLAN y el tiempo de sesión.
>
> Ir a un campo:
>
> Los paquetes son de laboratorio, armados con el código del curso y el secreto `lab-secreto-ap-sede`. Con las flechas del teclado te mueves byte por byte.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/03-el-paquete-radius.html#03-lab-1

## Por qué UDP: puertos, reintentos y duplicados

RADIUS viaja sobre **UDP** (*User Datagram Protocol*, protocolo de datagramas de usuario): el NAS arma el paquete y lo manda, sin abrir antes una conexión, sin saludo previo y sin confirmación de que llegó. Si el paquete se pierde, UDP no hace nada.

La RFC explica por qué se eligió así, y sus razones eran buenas para la época. Un servidor que atiende a cientos de NAS no quiere mantener una conexión abierta con cada uno. Los pedidos son chicos y caben en un solo paquete. Y si el servidor principal no contesta, el NAS quiere pasar rápido al de respaldo, en lugar de esperar a que una conexión se rinda. Con UDP, **la responsabilidad de reintentar es del NAS**, y el servidor puede olvidar cada pedido apenas lo contesta.

### Los puertos

El servidor escucha en dos puertos UDP asignados por la **IANA** (*Internet Assigned Numbers Authority*, autoridad de números asignados de Internet): el **1812** para la autenticación y el **1813** para la contabilidad. Los primeros servidores usaban el 1645 y el 1646, que chocaban con otros servicios registrados; la RFC dice que el oficial es el 1812, pero todavía hay equipos configurados con los viejos, y muchos servidores escuchan en los cuatro por si acaso. Un NAS que pregunta al 1645 a un servidor que solo escucha en el 1812 no recibe respuesta, y el síntoma es el mismo que el de un servidor caído.

### Reintentos

Como UDP no avisa si el paquete llegó, el NAS espera un tiempo y, si no hay respuesta, **retransmite** (*retransmits*): manda el mismo pedido otra vez. Muchos equipos esperan entre 2 y 5 segundos y repiten dos o tres veces antes de declarar al servidor caído y probar con el de respaldo. En Fibra Ejemplo, `AP-SEDE-07` pregunta primero a `aaa-1` y después a `aaa-2`.

Una retransmisión lleva **el mismo identificador y el mismo autenticador** que el original: es exactamente el mismo pedido. Si el NAS cambiara el autenticador, el servidor lo vería como un pedido nuevo.

### Duplicados

Aquí aparece el problema sutil. Una retransmisión puede llegar al servidor por dos motivos distintos: porque se perdió el pedido (y el servidor nunca lo vio) o porque se perdió **la respuesta** (y el servidor ya lo vio, decidió y contestó). En el segundo caso, el servidor recibe un **duplicado** (*duplicate*).

La [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865) dice cómo reconocerlo: mismo origen (dirección IP y puerto UDP del NAS) y mismo identificador, dentro de un plazo corto. La **[RFC 5080](https://www.rfc-editor.org/rfc/rfc5080)**, que reúne correcciones de una década de uso, agrega el autenticador a la comparación y una recomendación: ante un duplicado, **devolver la misma respuesta**, guardada, sin volver a decidir. Si el servidor volviera a decidir, y en el medio cambió algo (una contraseña, un grupo), el mismo pedido tendría dos respuestas distintas.

*Diagrama: **Una respuesta perdida y su retransmisión.** Dos participantes: `AP-SEDE-07` y `aaa-1`, este con una pequeña caché de respuestas recientes; el tiempo corre hacia abajo. ① El punto de acceso manda el Access-Request con identificador 42 y su autenticador. ② `aaa-1` decide, guarda la respuesta en la caché y contesta Access-Accept, pero la respuesta se pierde (una cruz en la flecha). ③ Pasan 3 segundos sin respuesta y el punto de acceso retransmite el mismo pedido: mismo identificador y mismo autenticador. ④ `aaa-1` lo reconoce por el origen, el identificador y el autenticador, y ⑤ devuelve los mismos bytes desde la caché, sin volver a consultar el directorio. A la izquierda, el reloj del punto de acceso: el invitado esperó 3 segundos de más.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/03-el-paquete-radius.html#03-diagrama-4))

### El identificador de 256 valores

Un byte de identificador quiere decir que un NAS puede tener, como mucho, **256 pedidos pendientes a la vez** desde un mismo puerto de origen hacia un mismo servidor. Para un punto de acceso de la sede, que autentica a unas decenas de personas por minuto, sobra. Para un equipo grande que autentica miles de sesiones por segundo después de un corte de luz, no alcanza: ese equipo abre varios puertos de origen y reparte los pedidos entre ellos, y cada puerto tiene sus propios 256 identificadores. Un NAS que reutiliza un identificador antes de recibir la respuesta del pedido anterior confunde al servidor, que puede tomar el pedido nuevo por un duplicado del viejo.

> **Laboratorio interactivo: Pierde un paquete**
>
> Mueve la pérdida de la red, el tiempo de espera del punto de acceso y el número de reintentos. Mira un pedido de ejemplo intento por intento: cuáles se pierden a la ida, cuáles a la vuelta, y cómo el servidor reconoce los duplicados por el identificador. Después mira mil pedidos: cuántos fallan, cuánto esperan los usuarios y cuántos duplicados recibe el servidor. Al final, sube los pedidos pendientes a la vez y mira cuántos puertos de origen necesita el NAS.
>
> Simulación con una ida y vuelta de 20 ms y pérdidas independientes en cada sentido. Los mil pedidos usan siempre la misma semilla, para que puedas comparar al mover un control.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/03-el-paquete-radius.html#03-lab-2

## Los atributos de todo pedido

Cada puerta de Fibra Ejemplo pregunta cosas distintas, pero hay un puñado de atributos que aparece en casi todos los Access-Request. La norma exige pocos: **al menos uno** entre `NAS-IP-Address` y `NAS-Identifier`, y **exactamente una** credencial (`User-Password`, `CHAP-Password`, un `State` de una ronda anterior o, como se verá con EAP, un `EAP-Message`). Recomienda `User-Name` y algo que diga el puerto. El resto son pistas para el servidor, que puede usarlas o no.

| Atributo | Tipo | Qué dice | En el pedido del invitado |
|---|---|---|---|
| `User-Name` | 1 | Quién dice ser | `invitado-0412` |
| `NAS-IP-Address` | 4 | La dirección IP del NAS que pregunta | `10.10.60.17` |
| `NAS-Identifier` | 32 | El nombre del NAS, como texto | `AP-SEDE-07` |
| `NAS-Port-Type` | 61 | Qué clase de puerta es: Wi-Fi (19), Ethernet (15), virtual (5) para la VPN… | `19`, Wireless - IEEE 802.11 |
| `Called-Station-Id` | 30 | A qué se llamó: en Wi-Fi, la dirección física del punto de acceso y el nombre de la red | `00-00-5E-00-53-17:FibraEjemplo-Invitados` |
| `Calling-Station-Id` | 31 | Quién llamó: en Wi-Fi y en el switch, la dirección física del equipo del usuario | `00-00-5E-00-53-4B` |

Los dos últimos tienen nombres que vienen del teléfono, como todo en RADIUS: *called* es el número al que se llamó y *calling* el número que llamó. En la época de los módems eran literalmente números de teléfono. Hoy, la **[RFC 3580](https://www.rfc-editor.org/rfc/rfc3580)**, que describe cómo se usa RADIUS con 802.1X, fija el formato para redes locales: la dirección **MAC** (*Media Access Control*, control de acceso al medio) en mayúsculas, con guiones, y en Wi-Fi, el nombre de la red después de dos puntos.

Con esos seis atributos, el servidor ya puede responder preguntas útiles. ¿El pedido viene del Wi-Fi o de la VPN? Lo dice `NAS-Port-Type`. ¿Por qué red entró? Lo dice el final de `Called-Station-Id`, y por eso el servidor puede rechazar a un invitado que intenta entrar por `FibraEjemplo-Sede`. ¿Desde qué equipo? `Calling-Station-Id` sirve para el registro y para buscar un equipo perdido, aunque, como se verá, una dirección MAC se puede copiar y no prueba nada.

La misma lista cambia de contenido según la puerta. En la VPN de los técnicos, `NAS-Port-Type` es «virtual» y `Calling-Station-Id` suele ser la dirección IP pública desde la que se conectó Jorge. En el puerto de un switch, `NAS-Port-Type` es Ethernet y el puerto físico viaja en `NAS-Port` o `NAS-Port-Id`. Y en la banda ancha, el BNG llena casi los mismos atributos con datos de la línea del cliente: el capítulo «RADIUS a fondo» de [BNG](https://aaramirez.github.io/bng/05-radius.html) muestra el pedido de una casa de Las Acacias.

### Práctica (en la terminal): Mira los bytes de tus propios pedidos

Vas a levantar el servidor RADIUS del proyecto del curso, `aaa-1` en tu computadora, y mandarle pedidos como si fueras distintas puertas de la sede, con la opción que muestra cada paquete en hexadecimal. Necesitas el proyecto descargado e instalado según su README. En una terminal, dentro de la carpeta del proyecto y con el entorno activado:

```
python -m radius.servidor --detalle
```

En otra terminal, en la misma carpeta y con el entorno activado:

```
python -m radius.radclient auth graciela graciela-lab-2026 --hex
python -m radius.radclient auth graciela graciela-lab-2026 --nas AP-SEDE-07 --ssid FibraEjemplo-Sede --mac 00-00-5E-00-53-4B --hex
python -m radius.radclient auth jorge jorge-lab-2026 --nas VPN-1 --codigo 000000 --hex
```

1. En el primer pedido, encuentra en el volcado hexadecimal el código (`01`), el identificador, el largo y el comienzo de los atributos en el byte 21 (la fila `0010`, quinta columna).
2. En el segundo, busca `NAS-Port-Type`, `Called-Station-Id` y `Calling-Station-Id`, y compara el largo del paquete con el del primero.
3. En el tercero, mira qué cambia en los atributos cuando la puerta es la VPN, y cuántas idas y vueltas hay hasta el resultado. La solución completa del capítulo, que arma el mismo pedido con `struct` y con `pyrad`, se corre con `python -m cap03.solucion`.

**Qué observar:** el primer pedido es el más corto, porque no dice por qué puerta llega. El segundo suma la clase de puerta (19, Wi-Fi), el punto de acceso con el nombre de la red y la dirección física de la laptop: el servidor contesta lo mismo, con la VLAN 130 del grupo de Graciela (TI), pero ahora podría decidir según la red. En el tercero, la puerta es «virtual» (5) y la conversación tiene dos rondas: la contraseña es correcta, así que el servidor no rechaza ni acepta sino que manda un Access-Challenge con un `State` y el texto «Escribe el código de 6 dígitos…»; `radclient` manda entonces un Access-Request nuevo, con otro identificador, el código y el mismo `State`, y como `000000` no es el código de Jorge, llega el Access-Reject con el motivo. Cada respuesta repite el identificador de su pedido.

## Access-Challenge: cuando el servidor necesita una ronda más

A veces el servidor no puede decidir con lo que trae el pedido. La contraseña de Jorge es correcta, pero la VPN exige además un código del teléfono. Para eso existe el **Access-Challenge** (código 11).

El servidor lo manda con dos atributos importantes:

- **`State`** (tipo 24): un valor opaco que el servidor inventa para recordar en qué punto quedó la conversación. El NAS no lo entiende ni lo modifica: lo guarda y lo devuelve tal cual en el pedido siguiente.
- **`Reply-Message`** (tipo 18): un texto para mostrarle al usuario, como «Escriba el código de su aplicación».

El NAS le pide el dato al usuario y manda un Access-Request **nuevo**, con un identificador nuevo, el dato en la credencial y el mismo `State`. El servidor reconoce la conversación por el `State`, comprueba el código y ahora sí responde Accept o Reject. Puede haber varias rondas: cada una es un pedido y una respuesta completos.

La RFC es estricta con lo que puede viajar en un Access-Challenge: solo `Reply-Message`, `State`, atributos de fabricante, `Idle-Timeout`, `Session-Timeout` y `Proxy-State`. Nada de permisos: todavía no se autorizó a nadie.

*Diagrama: **Dos rondas con Access-Challenge: la VPN de Jorge.** Tres participantes: la laptop de Jorge, el concentrador `VPN-1` y `aaa-2`; el tiempo corre hacia abajo. ① Jorge escribe usuario y contraseña. ② El concentrador manda un Access-Request (identificador 17) con `User-Password`. ③ `aaa-2` comprueba la contraseña y responde Access-Challenge con `State` = `a71f…` y `Reply-Message` «Escriba el código». ④ El concentrador le muestra el mensaje a Jorge, que escribe el código de su teléfono. ⑤ Nuevo Access-Request (identificador 18) con el código y el mismo `State`. ⑥ `aaa-2` reconoce la conversación por el `State`, comprueba el código y responde Access-Accept con las redes que Jorge puede alcanzar. A la derecha, las dos rondas marcadas: cada una es un pedido y una respuesta completos, con su propio identificador.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/03-el-paquete-radius.html#03-diagrama-5))

El mismo mecanismo, repetido muchas veces, es el que lleva EAP: cada mensaje de EAP viaja dentro de un Access-Request o de un Access-Challenge, y una autenticación con certificados puede necesitar diez rondas. El capítulo [EAP](https://aaramirez.github.io/radius-y-aaa/08-eap.html) lo recorre, y el capítulo [VPN, segundo factor y directorios](https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html) vuelve sobre el código del teléfono y sobre qué pasa cuando el usuario tarda más que la paciencia del NAS.

## Leer y armar paquetes en Python

Con la forma de la cabecera y de los atributos, leer un paquete RADIUS es un ejercicio corto. Python trae el módulo **`struct`**, que convierte bytes en números y números en bytes según un formato. El formato de la cabecera es `!BBH16s`: el `!` dice «orden de red», con el byte más significativo primero; `B` es un byte sin signo (el código y el identificador); `H` son dos bytes sin signo (el largo); y `16s` son 16 bytes tal cual (el autenticador).

### Práctica (en la terminal): Lee el paquete del invitado con `struct`

Vas a guardar un programa corto de Python que lee, a mano, el Access-Request del invitado que abre este capítulo. Solo usa la biblioteca estándar. Copia este programa en un archivo llamado `leer_paquete.py`:

```
import struct

# Un Access-Request de laboratorio: el invitado de la recepción en el Wi-Fi de la sede
datos = bytes.fromhex(
    "012a009c3f8e1c07a2d94b6e5c10f7a83b2e9d41"
    "5012c6c66414300c3c20d0604fe5442b84b0"
    "010f696e76697461646f2d30343132"
    "04060a0a3c11"
    "3d0600000013"
    "1e2a30302d30302d35452d30302d35332d31373a4669627261456a656d706c6f2d496e76697461646f73"
    "1f1330302d30302d35452d30302d35332d3442"
    "200c41502d534544452d3037"
    "0212890b821098a42672e949ca0f4a9be646"
)

codigo, ident, largo, autenticador = struct.unpack("!BBH16s", datos[:20])
print("código:", codigo, "| identificador:", ident, "| largo:", largo, "bytes")
print("autenticador:", autenticador.hex())

NOMBRES = {1: "User-Name", 2: "User-Password", 4: "NAS-IP-Address",
           30: "Called-Station-Id", 31: "Calling-Station-Id", 32: "NAS-Identifier",
           61: "NAS-Port-Type", 80: "Message-Authenticator"}

i = 20
while i < largo:
    tipo, l = datos[i], datos[i + 1]
    valor = datos[i + 2:i + l]
    if tipo == 4:
        legible = ".".join(str(b) for b in valor)
    elif tipo == 61:
        legible = struct.unpack("!I", valor)[0]
    elif tipo in (2, 80):
        legible = valor.hex() + "  (no es texto)"
    else:
        legible = valor.decode()
    print(f"{tipo:3}  {NOMBRES.get(tipo, '?'):22} largo {l:3}  {legible}")
    i += l
```

Después córrelo en la carpeta donde lo guardaste:

```
# Windows
python leer_paquete.py

# macOS y Linux
python3 leer_paquete.py
```

1. Compara la primera línea con la cabecera de la sección anterior: código 1, identificador 42, largo 156.
2. Recorre la lista de atributos: el bucle `while` es la carpeta de fichas, que salta usando solo el largo.
3. Borra la línea de `61` del diccionario `NOMBRES` y vuelve a correrlo.

**Qué observar:** salen ocho atributos, en el orden en que viajan, y el primero es `Message-Authenticator`, la firma que el capítulo [El secreto compartido](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html) explica (y que conviene que vaya primero). `User-Password` no es legible: está ocultada con el secreto compartido. Sin la línea del 61, el programa no sabe cómo se llama ese atributo y muestra un `?`, pero sigue leyendo los siguientes sin perderse: es la tolerancia del TLV, que permite saltar lo que no se conoce. En la consola de Windows, alguna tilde puede verse rara; no afecta la lectura.

En un programa de verdad no hace falta escribir la tabla de nombres a mano: se usa un **diccionario** (*dictionary*), un archivo de texto con el nombre, el número y el tipo de cada atributo, como los que trae FreeRADIUS. La biblioteca pública **pyrad** lee esos diccionarios y arma o desarma paquetes con nombres en lugar de números. Con el diccionario del proyecto del curso, el mismo paquete se lee así, y además se recupera la contraseña, porque pyrad sabe deshacer la mezcla si le das el secreto:

```
from pyrad.dictionary import Dictionary
from pyrad.packet import AuthPacket

p = AuthPacket(packet=datos, secret=b"lab-secreto-ap-sede",
               dict=Dictionary("radius/datos/dictionary"))
for nombre in p.keys():
    print(nombre, p[nombre])
print(p.PwDecrypt(p["User-Password"][0]))   # bienvenido-0412
```

Dos advertencias prácticas. La primera: el cliente y el servidor de pyrad usan una función del sistema (`select.poll`) que no existe en Windows, así que en Windows conviene usar pyrad solo para armar y leer paquetes, como aquí. El proyecto del curso hace eso mismo con su propio módulo `radius/paquete.py`, escrito con `struct` para que se pueda leer entero, y lo usan su servidor y su `radclient`. La segunda: la contraseña de ese ejemplo apareció en claro con solo conocer el secreto. Guárdalo para el capítulo 5.

## Ver RADIUS de verdad en Wireshark

**Wireshark**, el analizador de tráfico gratuito, entiende RADIUS y muestra cada campo con su nombre. Es la herramienta para ver qué se dijo realmente entre un NAS y un servidor cuando dos personas no se ponen de acuerdo sobre «quién falló». Para practicar no hace falta capturar nada: el wiki de Wireshark publica capturas de ejemplo.

### Práctica (en la terminal): Una captura pública, campo por campo

Vas a descargar una captura de laboratorio con tráfico RADIUS entre un cliente y un servidor en la misma máquina, y leerla campo por campo. Necesitas **Wireshark** instalado (gratuito para Windows, macOS y Linux); solo abres un archivo.

```
# Windows (PowerShell)
curl.exe -L -o radius_localhost.pcapng https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/radius_localhost.pcapng

# macOS y Linux
curl -L -o radius_localhost.pcapng https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/radius_localhost.pcapng
```

1. Abre el archivo en Wireshark, escribe el filtro `radius.id == 97` y elige el primer paquete. En el panel del medio, despliega «RADIUS Protocol»: busca `Code`, `Packet identifier`, `Length` y `Authenticator`, y después la lista «Attribute Value Pairs».
2. Haz clic en el campo `Length` y mira qué bytes se resaltan en el panel de abajo. Haz lo mismo con un atributo.
3. Elige la respuesta (el segundo paquete con ese identificador): compara su `Code`, su identificador y sus atributos.
4. Cambia el filtro a `radius.code == 11` y abre el primer paquete: busca el atributo `State`. Luego filtra `radius.id == 104` y busca el mismo `State` en el pedido siguiente.

**Qué observar:** el pedido 97 es un Access-Request de 75 bytes con cinco atributos (`User-Name`, `User-Password`, `NAS-IP-Address`, `NAS-Port` y `Message-Authenticator`), y la respuesta, un Access-Accept con el mismo identificador. Al hacer clic en un campo, Wireshark resalta sus bytes: es el laboratorio de este capítulo con un paquete real. El código 11 es un Access-Challenge que lleva un `State` de 16 bytes, y el pedido 104 lo devuelve idéntico: así sabe el servidor que es la segunda ronda de la misma conversación (aquí, un EAP con desafío). La captura usa direcciones de una red de prueba y un usuario de ejemplo.

> **Un caso real.** Un operador de la región cambió los puntos de acceso de su sede por otros de una marca distinta. Desde el primer día, una parte de los empleados tardaba más de diez segundos en conectarse al Wi-Fi, y algunos no se conectaban nunca. Los registros del servidor mostraban todos los pedidos aceptados en milisegundos. Una captura en el puerto del servidor resolvió el misterio: cada pedido llegaba tres veces, con el mismo identificador y el mismo autenticador, y la respuesta salía las tres veces. Las respuestas se perdían en el camino de vuelta porque un cortafuegos entre la sede y el centro de datos tenía una regla que dejaba pasar UDP hacia el 1812 pero solo esperaba la respuesta durante un segundo, y los equipos nuevos mandaban sus pedidos desde puertos de origen que el cortafuegos rotaba. La lección: con UDP, «el servidor respondió» y «el NAS recibió la respuesta» son dos cosas distintas, y solo una captura en los dos extremos dice cuál falló.

> **En la práctica.** Ante un «no me conecta», tres preguntas sobre los paquetes ordenan el diagnóstico. ¿Llegó el Access-Request al servidor? Si no llegó, el problema es de red, de puerto (1812 o 1645) o de un cortafuegos. ¿El servidor lo contestó y con qué código? Si contestó Reject, el motivo está en el registro del servidor; si contestó Accept, hay que mirar los atributos. ¿El NAS recibió la respuesta y la aceptó? Si el servidor ve el mismo identificador una y otra vez, las respuestas no están llegando o el NAS las descarta, casi siempre porque el secreto compartido no coincide.

La idea que se lleva este capítulo es la que Graciela anotó en la primera página de su cuaderno: **un paquete RADIUS es una cabecera fija y una lista de atributos; quien entiende los bytes entiende cualquier servidor y cualquier biblioteca.**

### Pruébate

- **¿Qué cuatro campos tiene la cabecera de un paquete RADIUS y cuánto mide cada uno?**
  Respuesta: Código (1 byte), identificador (1 byte), largo (2 bytes) y autenticador (16 bytes): 20 bytes en total.
- **¿Qué diferencia hay entre el autenticador de un Access-Request y el de un Access-Accept?**
  Respuesta: En el pedido es un número al azar que inventa el NAS; en la respuesta es una firma que calcula el servidor con MD5 sobre la respuesta, el autenticador del pedido y el secreto compartido.
- **Un atributo empieza con los bytes `20 0c`. ¿Qué atributo es y cuántos bytes mide su valor?**
  Respuesta: Tipo 0x20 = 32, `NAS-Identifier`; largo 0x0c = 12, así que el valor mide 12 − 2 = 10 bytes (por ejemplo, `AP-SEDE-07`).
- **¿Por qué un equipo puede saltar un atributo que no conoce sin perderse en el resto del paquete?**
  Respuesta: Porque cada atributo dice su propio largo: el equipo sabe dónde termina y dónde empieza el siguiente, aunque no sepa qué significa.
- **El servidor recibe dos pedidos con el mismo origen, el mismo identificador y el mismo autenticador, separados por tres segundos. ¿Qué pasó y qué debe hacer?**
  Respuesta: Es una retransmisión: probablemente se perdió su respuesta. Debe devolver la misma respuesta que ya dio, sin volver a decidir.
- **¿Para qué sirve el atributo `State` en un Access-Challenge?**
  Respuesta: Para que el servidor reconozca la siguiente ronda de la misma conversación: el NAS lo devuelve sin cambios en el Access-Request siguiente.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Por qué los protocolos de Internet eligieron el orden *big-endian* y qué procesadores comunes usan el orden contrario?
   Pista: busca «network byte order little endian x86».
2. ¿Qué tamaño máximo puede tener un paquete UDP sin fragmentarse en una red Ethernet, y qué pasa con un paquete RADIUS que lo supera?
   Pista: busca «MTU 1500 fragmentación IP UDP».
3. ¿Qué es la entropía de un número al azar y por qué un autenticador predecible debilita a RADIUS?
   Pista: busca «RADIUS Request Authenticator unpredictable [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865) section 3».
4. ¿Cómo funcionan los filtros de visualización de Wireshark y qué diferencia hay con los filtros de captura?
   Pista: busca «Wireshark display filter vs capture filter».
5. ¿Qué es un cortafuegos con estado (*stateful firewall*) y cómo trata una «conversación» UDP si no hay conexión?
   Pista: busca «stateful firewall UDP timeout».

### Para saber más

- [RFC 2865: Remote Authentication Dial In User Service (inglés)](https://www.rfc-editor.org/rfc/rfc2865) · norma
- [RFC 5080: problemas comunes de las implementaciones de RADIUS, con duplicados y reintentos (inglés)](https://www.rfc-editor.org/rfc/rfc5080) · norma
- [RFC 3580: RADIUS con 802.1X, con el formato de Called-Station-Id y Calling-Station-Id (inglés)](https://www.rfc-editor.org/rfc/rfc3580) · norma
- [Registro de tipos de paquetes y atributos RADIUS de la IANA (inglés)](https://www.iana.org/assignments/radius-types/radius-types.xhtml) · referencia
- [Capturas de ejemplo del wiki de Wireshark (inglés)](https://wiki.wireshark.org/SampleCaptures) · herramienta
- [Automatizar el BNG, capítulo «Un servidor RADIUS para el BNG en Python»: el mismo paquete en la banda ancha](https://aaramirez.github.io/automatizacion-del-bng/03-radius-en-bytes.html) · lectura

---

# Autorizar con atributos: diccionarios, VSA y políticas

*Un Access-Accept no es solo un «sí»: lleva escrito qué puede hacer cada persona, a qué red entra, por cuánto tiempo y con qué filtros. Este capítulo enseña a leer y a escribir esa respuesta: los diccionarios que ponen nombre a cada número, la VLAN dinámica, los atributos de cada fabricante, los extendidos y las políticas que dan permisos distintos a la misma persona según dónde, cuándo y con qué equipo se conecta.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/04-autorizar-con-atributos.html.

Miércoles, 9:15. Rodrigo, ingeniero de guardia del NOC, llega a la sede con su laptop, la enchufa en el puerto del escritorio del segundo piso y entra a la red del NOC, desde donde alcanza los sistemas de gestión de los equipos. A las 13:00 baja a almorzar, abre la misma laptop en el Wi-Fi de la cafetería y, otra vez, está en la red del NOC. A las 22:30, desde su casa, abre la VPN y le llega una dirección del grupo de direcciones del NOC con un filtro distinto. A las 3:10 de la madrugada, en una guardia, entra a la consola de un router y el router le da permisos de operador, no de administrador.

Rodrigo es el mismo en las cuatro escenas, con el mismo usuario y la misma contraseña. Lo que cambia es **la respuesta**. En cada caso, el servidor AAA le contestó al equipo que preguntaba con un Access-Accept distinto, lleno de atributos distintos, y cada equipo hizo lo que esos atributos decían.

El capítulo anterior abrió los bytes de un paquete. Este se dedica a lo que viaja en la respuesta: cómo se escribe, quién decide qué se escribe y qué pasa cuando el equipo que la recibe no entiende una parte.

## El diccionario: nombre, número y tipo de dato

En el cable, un atributo es un número de tipo, un largo y unos bytes. El número `27` no dice «tiempo máximo de sesión» en ningún lado; los cuatro bytes `00 00 70 80` no dicen «ocho horas». Para que una persona o un programa los entienda hace falta un **diccionario** (*dictionary*): un archivo de texto que, para cada atributo, dice su **nombre**, su **número** y su **tipo de dato** (*data type*), y que puede darles nombre a los valores posibles.

El formato más usado es el de FreeRADIUS, que entienden también la biblioteca pyrad y el proyecto del curso. Estas son unas líneas del diccionario del proyecto, `radius/datos/dictionary`:

```
ATTRIBUTE   User-Password            2    string   encrypt=1
ATTRIBUTE   Filter-Id                11   string
ATTRIBUTE   Class                    25   octets
ATTRIBUTE   Vendor-Specific          26   octets
ATTRIBUTE   Session-Timeout          27   integer
ATTRIBUTE   Tunnel-Type              64   integer  has_tag
ATTRIBUTE   Tunnel-Private-Group-Id  81   string   has_tag
VALUE       Tunnel-Type       VLAN       13
VALUE       NAS-Port-Type     Ethernet   15
```

Cada línea `ATTRIBUTE` tiene la palabra clave, el nombre, el número y el tipo. Algunas llevan una marca al final: `encrypt=1` avisa que el valor viaja ocultado con el secreto compartido; `has_tag` avisa que el valor empieza con un byte de **etiqueta** (*tag*), que se verá con la VLAN. Las líneas `VALUE` les ponen nombre a los números de un atributo entero: `Tunnel-Type = VLAN` viaja como el número 13.

El tipo decide cómo se convierten los bytes en un valor legible. La **[RFC 8044](https://www.rfc-editor.org/rfc/rfc8044)** reunió en un solo documento los tipos de datos de RADIUS, que estaban dispersos en muchas normas:

| Tipo | Qué es | Cómo viaja | Ejemplo |
|---|---|---|---|
| `string` (texto) | Letras | Los bytes del texto, sin terminador | `Filter-Id = "empleados-basico"` |
| `octets` | Bytes sin interpretar | Tal cual | `Class`, una nota que el equipo no lee |
| `integer` | Entero sin signo de 32 bits | 4 bytes, el más significativo primero | `Session-Timeout = 28800`: `00 00 70 80` |
| `ipaddr` | Dirección IPv4 | 4 bytes | `10.10.60.17`: `0a 0a 3c 11` |
| `date` | Fecha y hora | Segundos desde el 1 de enero de 1970, en 4 bytes | `Event-Timestamp` |
| `ipv6prefix` | Prefijo IPv6 | Un byte reservado, un byte con el largo del prefijo y el prefijo | `Delegated-IPv6-Prefix` |

*Diagrama: **El diccionario pone nombre a los números.** Arriba, una línea de diccionario partida en sus cuatro campos: la palabra `ATTRIBUTE`, el nombre `Session-Timeout`, el número `27` y el tipo `integer`. En el centro, el cable, donde solo viajan bytes: `1b 06 00 00 70 80`. A la izquierda, `aaa-1` usa el diccionario para **escribir**: de «Session-Timeout = 28800» a esos seis bytes. A la derecha, el punto de acceso `AP-SEDE-07` usa su propio diccionario para **leer**: de los bytes a «la sesión dura ocho horas». Abajo, en gris, un tercer programa sin esa línea en su diccionario: ve los mismos bytes y solo puede decir «atributo 27, 4 bytes: 00 00 70 80».* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/04-autorizar-con-atributos.html#04-diagrama-1))

La consecuencia práctica es una sola, y conviene grabarla: **el servidor y el equipo de red tienen que coincidir en los números**. Si el servidor tiene un diccionario más nuevo con un atributo que el equipo no conoce, el equipo recibe bytes que no sabe interpretar, y lo que hace con ellos lo decide su fabricante. La última sección del capítulo vuelve sobre eso.

## Autorizar es responder con atributos

La autenticación termina con un sí o un no. La autorización es todo lo que viene **adentro** del sí. Estos cuatro atributos estándar de la [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865) aparecen en casi cualquier Access-Accept, en el Wi-Fi, en el switch o en la VPN:

| Atributo | Número | Tipo | Qué le dice al equipo |
|---|---|---|---|
| `Session-Timeout` | 27 | `integer` | Cuántos segundos puede durar la sesión como máximo. Al cumplirse, el equipo la cierra, o le pide al usuario que se vuelva a autenticar |
| `Idle-Timeout` | 28 | `integer` | Cuántos segundos sin tráfico se toleran antes de cerrar |
| `Filter-Id` | 11 | `string` | El **nombre** de un filtro (una lista de qué se permite y qué no) que ya está configurado en el equipo |
| `Class` | 25 | `octets` | Una nota del servidor que el equipo no interpreta y devuelve tal cual en cada registro de contabilidad |

Así se ven en la respuesta que recibe `AP-SEDE-07` cuando Andrés, de ventas, se conecta al Wi-Fi de la sede:

```
Access-Accept   aaa-1 -> AP-SEDE-07
  Tunnel-Type             = VLAN
  Tunnel-Medium-Type      = IEEE-802
  Tunnel-Private-Group-Id = "110"
  Filter-Id               = "empleados-basico"
  Session-Timeout         = 28800
  Acct-Interim-Interval   = 300
  W-Perfil-Wifi           = "empleado"
  Class                   = "aaa-1;grupo=ventas;usuario=andres"
```

Tres detalles para leerla.

**`Filter-Id` es un nombre, no una regla.** El servidor no manda «permitir el puerto 443 hacia el sistema de ventas, bloquear la red de gestión»; manda `empleados-basico`, y el equipo busca en su propia configuración qué significa ese nombre. Es lo mismo que hace un BNG con el nombre del plan. La ventaja es que las reglas se cambian una vez en los equipos y no en la ficha de cada persona. El costo es que el nombre tiene que existir en cada equipo: un `Filter-Id` desconocido puede dejar al usuario sin filtro, sin red o con un filtro por defecto, según la marca.

**`Session-Timeout` no siempre echa al usuario.** Ocho horas después, el punto de acceso no corta a Andrés en medio de una llamada: si el servidor agrega `Termination-Action = RADIUS-Request`, al vencer el tiempo el equipo vuelve a autenticar en silencio, y así el servidor tiene la oportunidad de revisar si Andrés sigue siendo empleado y sigue en ventas. En la red de invitados, en cambio, el tiempo vence y se acabó.

**`Class` es una nota para después.** El servidor escribe ahí lo que necesitará cuando lleguen los registros de contabilidad (el servidor que decidió, el grupo y el usuario), y la RFC pide que el equipo la devuelva sin tocarla. Así, quien procesa la contabilidad sabe de quién es cada registro sin volver a consultar el directorio. El capítulo [Contar y cambiar](https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html) la usa.

El resto de la respuesta, la VLAN y el atributo de la marca W, tienen sección propia.

## La VLAN dinámica

Una **VLAN** (*Virtual Local Area Network*, red de área local virtual) es una red separada que comparte los mismos cables y los mismos switches que las demás. En la sede de Fibra Ejemplo, cada grupo de personas tiene la suya, y cada una tiene sus propias reglas de qué puede alcanzar:

| VLAN | Quiénes | Qué alcanzan |
|---|---|---|
| 110 | Empleados de oficina: ventas, finanzas, técnicos en la sede | Correo, sistemas de oficina, Internet |
| 120 | NOC | Además, los sistemas de gestión de la red |
| 130 | TI y seguridad | Además, los servidores y la administración |
| 140 | Impresoras | Solo el servidor de impresión |
| 900 | Invitados | Solo Internet, con ancho de banda limitado |
| 999 | Cuarentena | Solo el servidor de actualizaciones |

La forma antigua de repartir VLAN era fija: cada puerto del switch se configuraba en una VLAN, y la VLAN dependía del escritorio, no de la persona. Con **802.1X**, la norma del IEEE que mantiene cerrado el puerto hasta que el usuario se autentica, y RADIUS se hace al revés: el puerto empieza cerrado, la persona se autentica y **el servidor dice en la respuesta a qué VLAN va**. Rodrigo entra a la 120 en cualquier escritorio y en cualquier punto de acceso. A eso se le llama **VLAN dinámica** (*dynamic VLAN assignment*).

No hay un atributo que se llame «VLAN». La **[RFC 3580](https://www.rfc-editor.org/rfc/rfc3580)**, que describe cómo usar RADIUS con 802.1X, reutilizó tres atributos que existían para otra cosa, los de **túneles** de la **[RFC 2868](https://www.rfc-editor.org/rfc/rfc2868)**, y les dio este sentido:

- `Tunnel-Type` (64) = `VLAN` (13): «lo que sigue es una VLAN».
- `Tunnel-Medium-Type` (65) = `IEEE-802` (6): «sobre una red Ethernet o Wi-Fi».
- `Tunnel-Private-Group-Id` (81) = `"120"`: el número de VLAN, **escrito como texto**, entre 1 y 4094.

Los tres van juntos, siempre. Uno solo no le dice nada al switch. Y los tres tienen el byte de etiqueta que avisaba el diccionario con `has_tag`: sirve para agrupar atributos que hablan del mismo túnel cuando hay varios. Para una sola VLAN, la RFC pide que la etiqueta sea cero. En bytes, la VLAN de Rodrigo es esto:

```
40 06 00 00 00 0d     Tunnel-Type: etiqueta 00, valor 13 (VLAN)
41 06 00 00 00 06     Tunnel-Medium-Type: etiqueta 00, valor 6 (IEEE-802)
51 05 31 32 30        Tunnel-Private-Group-Id: "120"
```

En `Tunnel-Private-Group-Id` el proyecto del curso omite la etiqueta, y la RFC lo permite: si el primer byte del valor es mayor que `1F`, no es una etiqueta sino el primer carácter. El `1` de `120` es `31`.

*Diagrama: **La VLAN dinámica de Rodrigo.** Cuatro participantes: la laptop de Rodrigo, el switch `SW-SEDE-1`, `aaa-1` y el directorio; el tiempo corre hacia abajo. ① Rodrigo enchufa la laptop y el puerto queda cerrado: solo deja pasar la autenticación. ② La laptop se presenta. ③ El switch pregunta a `aaa-1` con un Access-Request. ④ `aaa-1` consulta al directorio: contraseña correcta, grupo «noc». ⑤ `aaa-1` responde Access-Accept con los tres atributos `Tunnel-*` (VLAN 120), `Filter-Id` `noc-gestion` y el tiempo de sesión. ⑥ El switch pone el puerto en la VLAN 120 y aplica el filtro. ⑦ La laptop pide su dirección y la recibe de la red del NOC. A la derecha, en naranja, lo que puede salir mal: si la VLAN 120 no existe en ese switch, el resultado depende de la marca.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/04-autorizar-con-atributos.html#04-diagrama-2))

Hay un requisito que se olvida seguido: **la VLAN tiene que existir en el equipo**. El servidor puede decir «120», pero si el switch del tercer piso no tiene la VLAN 120 configurada, no puede poner el puerto en ella. Unos equipos rechazan la sesión, otros la dejan en una VLAN por defecto y otros registran el error y siguen. La VLAN dinámica centraliza la decisión, no la configuración de los switches.

### Práctica (en la terminal): La misma persona, distintas puertas

Vas a levantar el servidor RADIUS del proyecto del curso y pedirle acceso para la misma persona desde distintas puertas de la sede, y para un invitado por la red equivocada. Necesitas el proyecto descargado e instalado según su README. En una terminal, dentro de la carpeta del proyecto y con el entorno activado:

```
python -m radius.servidor --detalle
```

En otra terminal, en la misma carpeta y con el entorno activado:

```
python -m radius.radclient auth rodrigo rodrigo-lab-2026 --nas SW-SEDE-1
python -m radius.radclient auth rodrigo rodrigo-lab-2026 --nas AP-SEDE-07 --ssid FibraEjemplo-Sede
python -m radius.radclient auth rodrigo rodrigo-lab-2026 --nas RT-LAB-1
python -m radius.radclient auth mariela mariela-lab-2026 --nas AP-SEDE-07 --ssid FibraEjemplo-Sede
python -m radius.radclient auth invitado-0412 bienvenido-0412 --nas AP-SEDE-07 --ssid FibraEjemplo-Sede
```

1. En las dos primeras, busca los tres atributos `Tunnel-*` y el `Filter-Id`.
2. En la tercera, mira qué cambia cuando quien pregunta es un router y no un switch.
3. Compara la respuesta de Mariela, de finanzas, con la de Rodrigo.
4. En la última, lee el `Reply-Message` del rechazo.

**Qué observar:** Rodrigo recibe la VLAN 120 y el filtro `noc-gestion` en el switch y en el Wi-Fi: la VLAN sigue a la persona, no al escritorio. En el router no hay VLAN que valga: recibe `Service-Type = Administrative-User` y `W-Rol-Admin = operador`, el permiso para administrar el equipo. Mariela recibe la VLAN 110 y el filtro `empleados-basico`. El invitado es rechazado aunque su contraseña es correcta: su grupo solo entra por `FibraEjemplo-Invitados`, y fuera del horario de 7:00 a 20:00 el motivo del rechazo será la hora. La solución completa del capítulo se corre con `python -m cap04.solucion`.

## El atributo 26: cada fabricante y sus subatributos

Los atributos estándar cubren lo que todos los equipos hacen igual. Pero cada fabricante tiene funciones propias que ninguna norma describe: un perfil de Wi-Fi con su calidad de servicio, un rol de administración con sus niveles, un límite de ancho de banda por usuario. Para eso, desde la primera RFC, RADIUS reservó una caja: el atributo 26, **Vendor-Specific** (específico del fabricante). Adentro, cada fabricante mete los suyos, los **VSA** (*Vendor-Specific Attributes*, atributos específicos del fabricante).

La caja tiene esta forma:

- **Tipo** `26` y **largo** de toda la caja.
- **Número de fabricante** (*Vendor-Id*), 4 bytes: el número que la **IANA** (*Internet Assigned Numbers Authority*, autoridad de números asignados de Internet) le asignó en su registro de empresas, los **PEN** (*Private Enterprise Numbers*, números privados de empresa).
- Adentro, uno o más **subatributos** con la forma que recomienda la norma: un byte de **tipo del fabricante** (*vendor type*), un byte de largo y el valor.

En la sede de Fibra Ejemplo, los switches y los puntos de acceso son de la **marca W**, un fabricante **ficticio** del curso, con un número inventado, el 4000000003, que en hexadecimal es `ee 6b 28 03`. Su diccionario está en el proyecto, en `radius/datos/dictionary.marca_w`, y tiene la misma forma que el estándar con dos palabras clave más:

```
VENDOR        Marca-W   4000000003
BEGIN-VENDOR  Marca-W
ATTRIBUTE     W-Perfil-Wifi        1   string
ATTRIBUTE     W-ACL                2   string
ATTRIBUTE     W-Rol-Admin          3   integer
ATTRIBUTE     W-Perfil-Equipo      4   string
ATTRIBUTE     W-Ancho-Banda-Kbps   5   integer
END-VENDOR    Marca-W
```

Con ese diccionario, los bytes `1a 10 ee 6b 28 03 01 0a 65 6d 70 6c 65 61 64 6f` se leen como `W-Perfil-Wifi = "empleado"`. Sin él, un programa solo puede decir «atributo 26, fabricante 4000000003, subatributo 1, ocho bytes», y ni siquiera sabe si esos ocho bytes son un texto o un número.

*Diagrama: **Una caja 26 por dentro.** Una barra de bytes de izquierda a derecha: `1a` (tipo 26) y `10` (largo 16) en los colores de tipo y largo; `ee 6b 28 03`, el número de fabricante 4000000003, en otro color; y adentro el subatributo: `01` (subtipo 1), `0a` (largo 10) y las ocho letras de `empleado`. Debajo, la cuenta: 2 + 4 + 2 + 8 = 16. Abajo, dos lecturas de los mismos bytes: con el diccionario de la marca W, «W-Perfil-Wifi = empleado»; sin él, «Vendor-4000000003-Attr-1 = 65 6d 70 6c 65 61 64 6f». Abajo, una nota: los números de fabricante reales los asigna la IANA; el de la marca W es inventado.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/04-autorizar-con-atributos.html#04-diagrama-3))

Los fabricantes reales tienen sus números y sus diccionarios públicos, y conviene reconocer algunos como ejemplos del mercado: Cisco (9) mete casi todo en un solo subatributo de texto, `Cisco-AVPair`, con pares «clave=valor» que solo entiende su equipo; Aruba (14823) define, entre otros, `Aruba-User-Role`, el rol que el controlador aplica al usuario; Microsoft (311) define los atributos que lleva MS-CHAPv2 dentro de RADIUS y las claves que deja EAP para cifrar el Wi-Fi. En la banda ancha, cada marca de BNG pide el plan del cliente con su propio VSA, y cómo se escribe un mismo plan para varias marcas es el tema del capítulo [Diccionarios y VSA](https://aaramirez.github.io/automatizacion-del-bng/04-diccionarios-y-vsa.html) de «Automatizar el BNG».

Hay dos sorpresas que conviene conocer. Algunos fabricantes **no siguen la forma recomendada** y usan dos o cuatro bytes para el subtipo; el diccionario lo declara con una opción `format=` en la línea `VENDOR`, y el programa que lee tiene que respetarla o leerá basura. Y el VSA, como todo atributo, cabe en 253 bytes: menos los 4 del número de fabricante y los 2 del subatributo, quedan 247 para el valor.

> **Laboratorio interactivo: Lee el diccionario**
>
> Llega una respuesta de `aaa-1` con varias cajas 26 que se ven como bytes sin nombre. Carga el diccionario de la marca W, edítalo o escribe uno tú, y mira cómo cada caja se vuelve un nombre y un valor. Prueba con un número de fabricante equivocado, con un subtipo que no está en el diccionario o con un tipo de dato cambiado, y mira qué lee el programa.
>
> Formato de FreeRADIUS: `VENDOR nombre número`, y entre `BEGIN-VENDOR` y `END-VENDOR`, líneas `ATTRIBUTE nombre subtipo tipo` (string, integer, ipaddr u octets).
>
> La respuesta es la que recibe el punto de acceso para el invitado de la recepción, con cinco cajas 26: cuatro de la marca W (ficticia, número 4000000003) y una de Aruba (14823), un fabricante real cuyo diccionario público trae FreeRADIUS.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/04-autorizar-con-atributos.html#04-lab-2

### Práctica (en la terminal): Diccionarios públicos de VLAN y de fabricantes de Wi-Fi

Los diccionarios de FreeRADIUS, el servidor RADIUS de código abierto más usado, son archivos de texto públicos. Vas a buscar en ellos los atributos de la VLAN dinámica y algunos atributos de fabricantes de equipos de Wi-Fi y de red. Solo lees archivos públicos.

```
# Windows (PowerShell)
curl.exe -s https://raw.githubusercontent.com/FreeRADIUS/freeradius-server/v3.2.x/share/dictionary.rfc2868 | Select-String 'Tunnel-Type|Tunnel-Medium|Private-Group'
curl.exe -s https://raw.githubusercontent.com/FreeRADIUS/freeradius-server/v3.2.x/share/dictionary.rfc3580 | Select-String 'VLAN'
curl.exe -s https://raw.githubusercontent.com/FreeRADIUS/freeradius-server/v3.2.x/share/dictionary.aruba | Select-String 'VENDOR|User-Role|User-Vlan'
curl.exe -s https://raw.githubusercontent.com/FreeRADIUS/freeradius-server/v3.2.x/share/dictionary.cisco | Select-String '^VENDOR|AVPair'

# macOS y Linux
curl -s https://raw.githubusercontent.com/FreeRADIUS/freeradius-server/v3.2.x/share/dictionary.rfc2868 | grep -E 'Tunnel-Type|Tunnel-Medium|Private-Group'
curl -s https://raw.githubusercontent.com/FreeRADIUS/freeradius-server/v3.2.x/share/dictionary.rfc3580 | grep VLAN
curl -s https://raw.githubusercontent.com/FreeRADIUS/freeradius-server/v3.2.x/share/dictionary.aruba | grep -E 'VENDOR|User-Role|User-Vlan'
curl -s https://raw.githubusercontent.com/FreeRADIUS/freeradius-server/v3.2.x/share/dictionary.cisco | grep -E '^VENDOR|AVPair'
```

1. En la primera, anota el número y el tipo de cada atributo de túnel, y busca la marca que dice que llevan etiqueta.
2. En la segunda, busca el valor que la [RFC 3580](https://www.rfc-editor.org/rfc/rfc3580) le agregó a `Tunnel-Type`.
3. En la tercera y la cuarta, anota el número de fabricante y los atributos que aparecen.

**Qué observar:** los tres atributos de túnel son el 64, el 65 y el 81, con la marca `has_tag`; el 81 es un `string`, por eso la VLAN viaja como texto. La [RFC 3580](https://www.rfc-editor.org/rfc/rfc3580) solo agregó un valor, `VLAN` = 13, a un atributo que ya existía: así se resolvió la VLAN dinámica sin inventar atributos nuevos. Aruba es el fabricante 14823 y tiene un atributo para el rol y otros para la VLAN por número o por nombre: una forma propia de hacer lo mismo que los `Tunnel-*`. Cisco es el 9, y `Cisco-AVPair` es el subatributo 1, un texto que lleva adentro pares «clave=valor».

## Los atributos extendidos y los que no caben en 253 bytes

El formato de atributo de RADIUS tiene dos límites que en los años noventa parecían lejanos: **255 tipos** posibles, porque el tipo es un byte, y **253 bytes** de valor, porque el largo también lo es. A comienzos de la década de 2010, el IETF calculó que los tipos estándar libres se acabarían en pocos años, y cada vez más usos necesitaban valores largos: certificados, listas, textos de políticas.

La **[RFC 6929](https://www.rfc-editor.org/rfc/rfc6929)**, de 2013, resolvió los dos problemas sin romper los equipos viejos. Tomó seis números de tipo que estaban reservados y los convirtió en puertas a espacios nuevos:

- **241, 242, 243 y 244** son **atributos extendidos** (*Extended-Type*). Después del largo llevan un byte más, el **tipo extendido**, y recién después el valor. Así, cada uno de los cuatro abre 240 tipos nuevos disponibles. Se nombran con un punto: `241.1` es el tipo extendido 1 dentro del 241.
- **245 y 246** son **atributos extendidos largos** (*Long-Extended-Type*). Además del tipo extendido, llevan un byte de **banderas** cuyo primer bit, **M** (*More*, hay más), avisa que el valor sigue en el atributo siguiente. Encadenando varios, un valor puede medir mucho más que 253 bytes.
- Dentro de cada uno, el tipo extendido **26** es una caja de fabricante nueva (`241.26`, `245.26`…), para los fabricantes que también necesitan más espacio o valores largos.

La misma RFC agregó tipos de datos nuevos, como `tlv` (un atributo que lleva otros adentro, para agrupar) y `integer64` (enteros de 64 bits, para contadores que no deberían dar la vuelta).

*Diagrama: **Tres formas de atributo, de la más vieja a la más nueva.** Tres barras de bytes, una debajo de otra. Arriba, el atributo clásico: tipo, largo y valor de hasta 253 bytes. En el medio, el extendido (241): tipo 241, largo, un byte de tipo extendido y el valor, de hasta 252 bytes; se nombra `241.N`. Abajo, el extendido largo (245): tipo 245, largo, tipo extendido, un byte de banderas con el bit M encendido y un pedazo del valor, seguido de otro atributo 245 igual que continúa el valor, este con el bit M apagado porque es el último. A la derecha de cada barra, cuántos tipos ofrece: 255 en el clásico; 240 más por cada uno de los cuatro extendidos y de los dos largos.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/04-autorizar-con-atributos.html#04-diagrama-4))

¿Qué hace un equipo viejo, que no conoce la [RFC 6929](https://www.rfc-editor.org/rfc/rfc6929), cuando recibe un atributo 241? Lo mismo que con cualquier tipo desconocido: lee su largo y lo salta. Por eso la extensión fue posible. Y por eso los atributos extendidos todavía son raros en la práctica: un servidor puede mandarlos, pero muchos equipos de red en uso no los entienden, y los ignoran.

## Políticas: dónde, cuándo y con qué equipo

Hasta aquí, el servidor decidía con un solo dato: el grupo de la persona. Las cuatro escenas de Rodrigo del comienzo muestran que eso no alcanza. Una **política** (*policy*) es la regla que combina varios datos del pedido para decidir qué atributos van en la respuesta, o si va un rechazo. Los datos más usados son cuatro:

- **Quién**: el usuario y sus grupos en el directorio.
- **Dónde**: qué equipo pregunta (`NAS-Identifier`, `NAS-IP-Address`), qué clase de puerta es (`NAS-Port-Type`) y, en Wi-Fi, por qué red (el final de `Called-Station-Id`).
- **Cuándo**: la hora y el día. Los invitados de la sede, por ejemplo, solo entran de 7:00 a 20:00.
- **Con qué**: qué equipo usa la persona, según su certificado (de la empresa o no), su dirección física o lo que el switch observó de él (el capítulo [802.1X](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html) llama **perfilado** a eso).

Con esos cuatro datos, la política de Fibra Ejemplo para Rodrigo queda así:

| Dónde se conecta | Quién pregunta | Lo que recibe |
|---|---|---|
| Puerto del switch o Wi-Fi de la sede | `SW-SEDE-1`, `AP-SEDE-07` | VLAN 120, filtro `noc-gestion`, sesión de 8 horas |
| VPN desde la calle | `VPN-1` | Contraseña más segundo factor; direcciones del grupo `vpn-noc` y el filtro `vpn-noc` |
| Consola de un router por RADIUS | `RT-LAB-1` | `Service-Type = Administrative-User` y `W-Rol-Admin = operador` |
| Wi-Fi de invitados | `AP-SEDE-07` con `FibraEjemplo-Invitados` | Rechazo: no es un invitado |

*Diagrama: **Cómo decide la política.** Un árbol de decisión de izquierda a derecha. A la izquierda, el pedido con sus datos: usuario, equipo que pregunta, clase de puerta, red y hora. Primer nivel: ¿la contraseña es correcta? Si no, rechazo. Segundo nivel: ¿qué puerta es? Cuatro ramas: Wi-Fi o switch, VPN, consola de un equipo y Wi-Fi público. En la rama Wi-Fi, dos preguntas más: ¿es la red que le corresponde a su grupo? y ¿está dentro de su horario? Al final de cada rama, la respuesta en atributos, con colores: VLAN y filtro; grupo de direcciones y filtro de VPN; rol de administración; tiempo y ancho de banda. Los rechazos, en naranja, debajo de cada pregunta que puede fallar.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/04-autorizar-con-atributos.html#04-diagrama-5))

Dos consejos de diseño que valen para cualquier servidor. El primero: **la política vive en un solo lugar**. Si una parte de las reglas está en el servidor y otra en la configuración de cada switch, nadie sabe de verdad qué puede hacer Rodrigo. El segundo: **ante la duda, el permiso más chico**. Si un pedido llega de un equipo que el servidor no reconoce como de ninguna puerta conocida, la respuesta debería ser un rechazo o la red de invitados, nunca la red del NOC.

Arma tú las respuestas.

> **Laboratorio interactivo: Arma la respuesta**
>
> Elige un empleado de Fibra Ejemplo (de ventas, del NOC, de TI o un invitado), el lugar desde donde se conecta y la hora. Agrega o quita atributos del Access-Accept y mira a qué VLAN entra, qué sistemas puede alcanzar y cuánto dura su sesión. Prueba a mandar una VLAN que el switch no tiene o un filtro con un nombre que no existe, y mira qué pasa según cómo se comporte el equipo.
>
> Los grupos, VLAN y filtros son los del proyecto del curso (`radius/datos/sede.toml`). Sin VLAN en la respuesta, el puerto queda en su VLAN por defecto, que en la sede es la 110.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/04-autorizar-con-atributos.html#04-lab-1

## Cuando el equipo ignora lo que no entiende

La tolerancia del formato TLV, que permite saltar un atributo desconocido, tiene una cara peligrosa: **el equipo puede ignorar en silencio un atributo importante**, y el servidor no se entera.

La [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865) dice que un cliente «puede ignorar» los atributos de tipo desconocido. La [RFC 5080](https://www.rfc-editor.org/rfc/rfc5080) corrigió el tiro con una distinción: si un Access-Accept trae un atributo estándar que el equipo no conoce, lo prudente es tratarlo como un rechazo, porque podría ser una condición del servicio que el equipo no sabe cumplir; si trae un atributo de fabricante desconocido, lo normal es ignorarlo. Y si el atributo que el equipo no puede cumplir es el `Service-Type`, la [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865) es tajante: debe tratar la respuesta como un rechazo. En la práctica, muchos equipos ignoran todo lo que no entienden, porque así venían de fábrica, y algunos permiten elegir.

Tres situaciones típicas en una red como la de la sede:

- **Un VSA de otra marca.** Fibra Ejemplo compra un punto de acceso de otro fabricante y lo agrega al Wi-Fi. El servidor le sigue mandando `W-Ancho-Banda-Kbps = 10000` a los invitados. El equipo nuevo no conoce la marca W, ignora el atributo, y los invitados navegan sin límite. Nadie ve un error: la sesión funciona.
- **Una VLAN que no existe.** El servidor manda la VLAN 120 a un switch recién instalado en el que nadie creó esa VLAN. Según la marca, el switch rechaza la sesión, la deja en su VLAN por defecto o la deja sin red.
- **Un filtro con un nombre nuevo.** Seguridad crea en el servidor el filtro `noc-gestion-v2`, pero lo configura solo en la mitad de los switches. En la otra mitad, el `Filter-Id` no existe.

La regla que se desprende es simple, aunque cueste aplicarla: **antes de confiar en un atributo, probarlo en cada modelo de equipo que lo va a recibir**. Mirar en el equipo, después de la autenticación, qué VLAN, qué filtro y qué límites aplicó de verdad, y no lo que el servidor cree haber mandado. Un servidor que responde bien no garantiza una red que obedece bien.

> **Un caso real.** Un operador de la región migró el Wi-Fi corporativo de una marca de puntos de acceso a otra en un fin de semana. El lunes, todo parecía funcionar: los empleados se conectaban y navegaban. Dos semanas después, una auditoría encontró que los invitados de la recepción podían alcanzar la red de impresoras y algunos servidores internos. El servidor RADIUS seguía mandando, como siempre, el rol de invitado en un atributo de fabricante de la marca vieja, y los equipos nuevos lo ignoraban sin decir nada; la VLAN, que viajaba en los atributos estándar, sí se aplicaba, pero la VLAN de invitados no tenía filtros propios porque siempre se había confiado en el rol. La corrección tuvo dos partes: traducir la política al diccionario de la marca nueva y, sobre todo, agregar a las pruebas de cada cambio una verificación en el propio equipo de lo que aplicó a cada perfil. La lección: el silencio de un equipo ante un atributo desconocido no es una confirmación.

> **En la práctica.** Cuando alguien dice «me conecté pero no me abre tal sistema», la respuesta está casi siempre en los atributos. Primero, en el registro del servidor: qué VLAN, qué filtro y qué rol le mandó a esa persona, y por qué regla de la política. Después, en el equipo de red: qué aplicó de verdad. Si los dos coinciden, el problema es la regla (la persona está en un grupo que no tiene ese permiso); si no coinciden, el problema es el equipo (una VLAN que no existe, un filtro con otro nombre, un atributo que no entiende).

La frase que Irene escribió en la primera página de la política del Wi-Fi resume el capítulo: **la autorización viaja como atributos en la respuesta: el servidor decide y el equipo de red solo obedece lo que entiende.**

### Pruébate

- **¿Qué cuatro datos dice un diccionario de RADIUS sobre cada atributo, y para qué sirven las líneas `VALUE`?**
  Respuesta: La palabra clave `ATTRIBUTE`, el nombre, el número y el tipo de dato (más marcas como `encrypt=1` o `has_tag`). Las líneas `VALUE` ponen nombre a los valores de un atributo entero, como `Tunnel-Type = VLAN`, que viaja como 13.
- **¿Qué tres atributos asignan una VLAN según la [RFC 3580](https://www.rfc-editor.org/rfc/rfc3580), y por qué no basta con mandar uno?**
  Respuesta: `Tunnel-Type = VLAN` (13), `Tunnel-Medium-Type = IEEE-802` (6) y `Tunnel-Private-Group-Id` con el número de VLAN como texto. Van siempre juntos: cada uno solo no dice que se trata de una VLAN en una red Ethernet o Wi-Fi.
- **El servidor manda `Filter-Id = "empleados-basico"`. ¿Qué tiene que pasar en el punto de acceso para que funcione?**
  Respuesta: Tiene que existir en su configuración un filtro con ese nombre: el servidor manda el nombre, no las reglas.
- **Una caja 26 empieza con `1a 0c ee 6b 28 03 05 06`. ¿Qué fabricante es, qué subatributo y cuántos bytes mide su valor?**
  Respuesta: Número de fabricante 0xee6b2803 = 4000000003, la marca W ficticia; subtipo 5 (`W-Ancho-Banda-Kbps`); largo del subatributo 6, así que el valor mide 4 bytes, un entero.
- **¿Qué problema resolvieron los atributos extendidos de la [RFC 6929](https://www.rfc-editor.org/rfc/rfc6929) y cómo pueden convivir con equipos que no los conocen?**
  Respuesta: Que se acababan los 255 tipos y que los valores no podían pasar de 253 bytes. Usan tipos reservados (241 a 246) con un byte de tipo extendido y, en los largos, un bit para encadenar; un equipo viejo los salta por su largo como a cualquier atributo desconocido.
- **Rodrigo entra al Wi-Fi de la sede y a la consola de un router con el mismo usuario. ¿Por qué recibe respuestas distintas?**
  Respuesta: Porque la política mira, además de quién es, qué equipo pregunta y qué clase de puerta es: al Wi-Fi le responde con VLAN y filtro; al router, con `Service-Type = Administrative-User` y un rol de administración.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué es el etiquetado 802.1Q y cuántos bits tiene el identificador de VLAN en una trama Ethernet?
   Pista: busca «IEEE 802.1Q VLAN tag 12 bits».
2. ¿Qué es una lista de control de acceso (ACL) descargable y en qué se diferencia de un `Filter-Id`?
   Pista: busca «downloadable ACL RADIUS».
3. ¿Cómo pide una empresa su número de fabricante (PEN) a la IANA y cuántos hay asignados hoy?
   Pista: busca «IANA Private Enterprise Number request».
4. ¿Qué significa el par `shell:priv-lvl=15` de `Cisco-AVPair` y qué son los niveles de privilegio de un router?
   Pista: busca «Cisco privilege level 15 RADIUS».
5. ¿Qué diferencia hay entre el control de acceso basado en roles (RBAC) y el basado en atributos (ABAC)?
   Pista: busca «RBAC vs ABAC».

### Para saber más

- [RFC 3580: IEEE 802.1X y RADIUS, con la VLAN dinámica (inglés)](https://www.rfc-editor.org/rfc/rfc3580) · norma
- [RFC 6929: RADIUS Protocol Extensions, los atributos extendidos (inglés)](https://www.rfc-editor.org/rfc/rfc6929) · norma
- [RFC 8044: tipos de datos de RADIUS (inglés)](https://www.rfc-editor.org/rfc/rfc8044) · norma
- [Diccionarios de FreeRADIUS en GitHub (inglés)](https://github.com/FreeRADIUS/freeradius-server/tree/v3.2.x/share) · referencia
- [Automatizar el BNG, capítulo «Diccionarios y VSA»: el mismo mecanismo con los planes de banda ancha](https://aaramirez.github.io/automatizacion-del-bng/04-diccionarios-y-vsa.html) · lectura

---

# El secreto compartido y sus grietas: MD5, Message-Authenticator y Blast-RADIUS

*Entre cada equipo de red y su servidor RADIUS hay una sola cosa en común: una clave que nadie más debería conocer. Este capítulo muestra qué protege esa clave, qué deja a la vista, cómo la rompió en 2024 un ataque con colisiones de MD5 y qué cambió desde entonces.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html.

Martes, 9:15. Irene, la responsable de seguridad de Fibra Ejemplo y dueña del sistema AAA de la sede, abre una hoja de cálculo con una pregunta en la primera fila: «¿qué equipos le hablan a `aaa-1` sin firmar sus paquetes?». La lista tiene los dos concentradores de la VPN, los ocho switches de la sede, los veinticuatro puntos de acceso del Wi-Fi y un puñado de equipos viejos que nadie recuerda haber configurado. Cada fila tiene una columna que dice «Message-Authenticator: sí / no / no sé».

En julio de 2024 un grupo de investigadores mostró que un atacante bien ubicado en la red podía convertir el «no» de un servidor RADIUS en un «sí» sin conocer ninguna clave. Lo único que se lo impide es esa columna. Este capítulo explica por qué: qué protege el secreto compartido, qué no protege, cómo funciona el ataque y qué hay que hacer para cerrarlo.

> **Imagínalo así.** Imagina una notaría pequeña que manda cartas a sus clientes por un mensajero que no es de confianza. La notaría y cada cliente acordaron, en persona, una palabra secreta. Con ella hacen dos cosas: el cliente tapa con esa palabra el número de su cuenta antes de escribirlo, y la notaría, al responder, estampa al pie un sello que solo se puede fabricar conociéndola. El resto de la carta va escrito a la vista. Durante años el sello fue suficiente. Hasta que alguien descubrió que la máquina de sellos era tan vieja que, con paciencia y cálculo, se podía fabricar una carta distinta que daba exactamente el mismo sello.

## Un secreto por cada par de cliente y servidor

Ya conoces la conversación de **RADIUS** (*Remote Authentication Dial-In User Service*, servicio de autenticación remota de usuarios) del capítulo [El paquete RADIUS](https://aaramirez.github.io/radius-y-aaa/03-el-paquete-radius.html): el equipo de red, al que la norma llama **NAS** (*Network Access Server*, servidor de acceso a la red), manda un Access-Request; el servidor contesta Access-Accept, Access-Reject o Access-Challenge, todo por **UDP** (*User Datagram Protocol*, protocolo de datagramas de usuario) y sin cifrar.

En ese intercambio, el NAS y el servidor tienen una sola cosa en común: el **secreto compartido** (*shared secret*), una cadena de texto que se escribe a mano en la configuración de los dos lados y que nunca viaja por la red. La **[RFC 2865](https://www.rfc-editor.org/rfc/rfc2865)**, la norma de RADIUS del año 2000, no define ningún otro mecanismo de seguridad. No hay certificados, no hay usuario del equipo, no hay cifrado del canal. Todo lo que RADIUS protege, lo protege con ese secreto y con **MD5** (*Message-Digest algorithm 5*, algoritmo de resumen de mensajes 5).

MD5 es una **función de resumen** (*hash function*): recibe cualquier cantidad de bytes y devuelve siempre 16 bytes que parecen al azar. Si cambia un solo bit de la entrada, el resumen cambia por completo, y desde el resumen no se puede volver a la entrada. RADIUS usa esa propiedad de dos formas que verás en la sección siguiente. Cómo funciona MD5 por dentro, y por qué hoy se considera roto, está en el curso de [Criptografía](https://aaramirez.github.io/criptografia/temario.html); aquí basta con tratarlo como una caja que mezcla bytes.

La regla de la norma es simple: **el secreto es de un par**. `aaa-1` tiene una lista de clientes, cada uno con su dirección y su secreto. En Fibra Ejemplo, `VPN-1` usa `lab-secreto-vpn-1`, `SW-SEDE-1` usa `lab-secreto-sw-sede-1` y el punto de acceso `AP-SEDE-07`, `lab-secreto-ap-sede` (secretos de laboratorio y, como verás, malos a propósito). Un paquete de una dirección que no está en la lista se descarta sin contestar; también uno de una dirección conocida pero calculado con otro secreto: el servidor no puede saber si es un error o un intruso, y no le da pistas a ninguno de los dos.

*Diagrama: **Un secreto por par, no uno para todos.** En el centro, `aaa-1` y `aaa-2`, en la red de gestión `10.10.0.0/16`. A la izquierda, sus clientes RADIUS: `VPN-1`, `SW-SEDE-1` y los puntos de acceso de la sede, cada uno unido a los dos servidores por una línea con el nombre de su secreto. Arriba a la derecha, la tabla de clientes del servidor, con el secreto de cada equipo. Abajo, en naranja, lo que pasa cuando todos comparten un mismo secreto: quien lo obtiene de un equipo, por un respaldo olvidado o un técnico que se fue, puede hacerse pasar por cualquier equipo ante el servidor, o por el servidor ante cualquier equipo.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html#05-diagrama-1))

Esa última nota explica por qué la regla «un secreto por par» no es burocracia: el secreto es la única llave del sistema. El curso [Automatizar el BNG](https://aaramirez.github.io/automatizacion-del-bng/14-seguridad.html) aplica la misma regla a sus BNG, con una bóveda de secretos y una rotación sin cortes.

## Cómo se oculta User-Password y cómo se firma la respuesta

El secreto aparece en dos cálculos. Los dos usan el **autenticador** (*Authenticator*), los 16 bytes de la cabecera que el capítulo 3 dejó pendientes.

### Ocultar la clave del usuario

Cuando el método es **PAP** (*Password Authentication Protocol*, protocolo de autenticación por contraseña), la clave del usuario viaja dentro del Access-Request, en el atributo `User-Password` (número 2). El capítulo [Probar quién eres](https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html) explicó por qué a veces conviene que viaje. RADIUS no la manda en claro: la **oculta** (*hides*) así, según la sección 5.2 de la [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865):

1. El NAS elige para cada pedido un **autenticador de pedido** (*Request Authenticator*): 16 bytes al azar que van en la cabecera, a la vista de todos.
2. Rellena la clave con ceros hasta un múltiplo de 16 bytes (hasta 128 en total).
3. Calcula MD5 del secreto seguido del autenticador de pedido. Esos 16 bytes son una **máscara** (*mask*) que solo puede reproducir quien conoce el secreto.
4. Combina los primeros 16 bytes de la clave con la máscara mediante **XOR** (*exclusive or*, o exclusivo), la operación que deja un bit igual si los dos coinciden y lo invierte si no; aplicarla dos veces con la misma máscara devuelve el original.
5. Si la clave es más larga, el siguiente bloque usa como máscara MD5 del secreto seguido del bloque ya ocultado, y así hasta el final.

El servidor, que conoce el secreto y ve el autenticador de pedido en la cabecera, calcula la misma máscara y deshace el XOR. Un espía ve el autenticador, ve los bytes ocultos y no puede hacer nada con ellos sin el secreto. Como el autenticador de pedido cambia en cada paquete, la misma clave se ve distinta cada vez.

*Diagrama: **Cómo se oculta `User-Password`.** De izquierda a derecha, en dos filas, una por cada bloque de 16 bytes. Arriba, la clave rellenada con ceros, partida en el bloque p1 y el bloque p2. En la primera fila, el secreto y el autenticador de pedido entran en una caja MD5 y salen 16 bytes de máscara; la máscara y p1 entran en un XOR y sale c1. En la segunda fila, el secreto y c1 entran en otra caja MD5, y su salida, combinada con p2, da c2. A la derecha, el atributo que viaja: tipo 2, largo y los bytes c1 y c2. Debajo, en gris, lo que ve un espía: el autenticador de pedido, c1 y c2. Le falta solo una pieza, el secreto.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html#05-diagrama-2))

### Práctica (en la terminal): Oculta y recupera una clave como lo hace RADIUS

Vas a escribir en Python, sin bibliotecas externas, el cálculo de la [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865) para ocultar una clave, y comprobar que con el mismo secreto se recupera y con otro no. Todo corre en tu computadora. Guarda este programa como `ocultar.py`:

```
import hashlib, os

def ocultar(clave, secreto, autenticador):
    datos = clave + b"\x00" * (-len(clave) % 16)
    salida, anterior = b"", autenticador
    for i in range(0, len(datos), 16):
        mascara = hashlib.md5(secreto + anterior).digest()
        bloque = bytes(a ^ b for a, b in zip(datos[i:i+16], mascara))
        salida, anterior = salida + bloque, bloque
    return salida

def recuperar(oculta, secreto, autenticador):
    salida, anterior = b"", autenticador
    for i in range(0, len(oculta), 16):
        mascara = hashlib.md5(secreto + anterior).digest()
        salida += bytes(a ^ b for a, b in zip(oculta[i:i+16], mascara))
        anterior = oculta[i:i+16]
    return salida.rstrip(b"\x00")

clave = b"Clave-de-prueba-del-laboratorio"   # de laboratorio
secreto = b"lab-secreto-vpn-1"                # de laboratorio
for intento in (1, 2):
    autenticador = os.urandom(16)
    oculta = ocultar(clave, secreto, autenticador)
    print("autenticador:", autenticador.hex())
    print("viaja:       ", oculta.hex())
    print("con el secreto correcto:", recuperar(oculta, secreto, autenticador))
    print("con otro secreto:       ", recuperar(oculta, b"lab-secreto-sw-sede-1", autenticador))
```

```
# Windows (PowerShell)
python ocultar.py

# macOS y Linux
python3 ocultar.py
```

1. Mira cuántos bytes viajan para una clave de 31 caracteres.
2. Compara los bytes que viajan en el primer intento y en el segundo: la clave es la misma.
3. Mira qué sale cuando se recupera con el secreto de otro equipo.
4. Si ya instalaste el proyecto del curso, abre `radius/autenticador.py` y compara tu programa con sus funciones `ocultar_clave` y `revelar_clave`.

**Qué observar:** viajan 32 bytes, dos bloques de 16, porque la clave se rellena hasta el múltiplo siguiente. Los bytes cambian en cada intento porque cambia el autenticador de pedido, que va a la vista en la cabecera. Con el secreto correcto vuelve la clave exacta; con otro sale basura, sin ningún aviso de error: el servidor solo se entera de que la clave «no coincide», y por eso un secreto mal escrito en un equipo se ve, desde afuera, como si todos sus usuarios hubieran olvidado la contraseña.

### Firmar la respuesta

El segundo cálculo protege la respuesta. Cuando `aaa-1` contesta, no pone 16 bytes al azar en la cabecera: pone el **autenticador de respuesta** (*Response Authenticator*), que es

> MD5(código + identificador + largo + autenticador del pedido + atributos de la respuesta + secreto)

El NAS, al recibirla, rehace la cuenta con el autenticador del pedido que él mismo mandó y con su copia del secreto. Si el resultado coincide con lo que llegó, la respuesta es auténtica: la mandó alguien que conoce el secreto, contesta a este pedido y nadie la cambió en el camino. Si no coincide, la descarta en silencio.

Fíjate que el código del paquete, el byte que dice «Accept» o «Reject», está dentro de la cuenta. Por eso un atacante no puede simplemente cambiar ese byte: el autenticador dejaría de coincidir. Guarda esa idea, porque el ataque de 2024 la rodea por otro lado.

*Diagrama: **Qué protege el secreto en un Access-Request y en su respuesta.** Dos paquetes, uno debajo del otro, dibujados como tiras de casillas. Arriba, el Access-Request de `VPN-1` para Jorge: la cabecera con un autenticador de pedido al azar, y los atributos `User-Name`, `User-Password`, `NAS-IP-Address`, `Calling-Station-Id` y `NAS-Port-Type`. Solo la casilla de `User-Password` está sombreada como «oculta»; el resto, incluido el pedido entero, va en blanco: ni oculto ni firmado. Abajo, el Access-Accept de `aaa-1`: una llave que abarca todas sus casillas indica que el autenticador de respuesta las firma juntas, con el autenticador del pedido y el secreto. A la derecha, la leyenda: blanco a la vista, gris oculto con el secreto, la llave firmado con MD5.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html#05-diagrama-3))

## Lo que RADIUS no protege: el resto viaja a la vista

Mira otra vez la figura. En el Access-Request de la norma original, **solo la clave va oculta**. El resto del pedido no va ni oculto ni firmado: cualquiera que lo vea lo puede leer, y cualquiera que esté en el camino lo puede cambiar sin que el servidor lo note.

Lo que viaja a la vista en un día común de la sede de Fibra Ejemplo:

- **Quién**: `User-Name`, la cuenta de cada empleado o técnico (`jorge@fibraejemplo.example`).
- **Desde dónde**: `Calling-Station-Id`, la dirección física de la laptop o del teléfono; `Called-Station-Id`, el punto de acceso y el nombre de la red; `NAS-IP-Address` y `NAS-Port`, el equipo y el puerto.
- **Qué recibe**: en la respuesta, la VLAN de la sede (110 para empleados, 999 para cuarentena), los filtros, los tiempos de sesión y la clase que se repetirá en la contabilidad.
- **Cuánto usó**: la contabilidad completa del capítulo [Contar y cambiar](https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html): horas de entrada y salida, bytes y la dirección que tuvo cada sesión.

Algunos atributos sensibles de las respuestas se ocultan con variantes del mismo truco de la clave: `Tunnel-Password` y las claves de cifrado del Wi-Fi que el servidor le entrega al punto de acceso después de **EAP** (*Extensible Authentication Protocol*, protocolo de autenticación extensible), el tema del capítulo [EAP](https://aaramirez.github.io/radius-y-aaa/08-eap.html). Todas dependen del mismo secreto y del mismo MD5.

Hay una consecuencia más incómoda. Como el Access-Request no lleva firma, **un pedido falso solo necesita salir de una dirección que el servidor conozca**. Con PAP, el atacante necesita además el secreto para ocultar una clave que el servidor entienda. Pero con **CHAP** (*Challenge-Handshake Authentication Protocol*, protocolo de autenticación por desafío), el pedido no usa el secreto en ningún lado: quien pueda mandar paquetes desde la dirección de un switch puede fabricar pedidos CHAP perfectamente válidos y usar al servidor para probar contraseñas.

## Los ataques clásicos: adivinar el secreto y suplantar al servidor

Estas debilidades se conocen desde hace más de veinte años. La **[RFC 3579](https://www.rfc-editor.org/rfc/rfc3579)** les dedica su sección de seguridad, y ya en 2001 había análisis públicos que las enumeraban. Las dos que más importan:

**Adivinar el secreto con un diccionario.** Un atacante que capture un Access-Request y su respuesta tiene todo para probar secretos sin hablar con nadie: el código, el identificador, el largo, el autenticador del pedido y los atributos de la respuesta. Le falta solo el secreto. Prueba uno, calcula MD5 y compara con el autenticador de respuesta. Si no coincide, prueba el siguiente. Es un **ataque fuera de línea** (*offline attack*): no deja rastros en el servidor, no tiene límite de intentos y corre tan rápido como lo permita su hardware.

¿Cuánto tarda? Depende solo del secreto. El archivo de clientes de ejemplo de FreeRADIUS, un servidor de código abierto muy usado, lo dice sin rodeos: con una buena tarjeta gráfica, un aficionado prueba **todos** los secretos de 8 caracteres en cuestión de horas: el archivo calcula alrededor de un día. Un secreto que es una palabra, un nombre de la empresa con un año o un patrón de teclado cae en segundos, porque está en los diccionarios que circulan. Uno de 32 caracteres aleatorios no cae nunca.

> **Laboratorio interactivo: Adivina el secreto**
>
> Elige el secreto de un switch de la sede (corto, una palabra común o una cadena aleatoria larga) y el hardware del atacante. Mira cuántos secretos hay que probar y cuánto tardaría. Después aprieta «Capturar y atacar»: la página arma un Access-Request y su respuesta firmados con ese secreto y corre de verdad un ataque de diccionario contra ellos, aquí mismo, en tu navegador.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html#05-lab-1

**Suplantar al servidor.** Con el secreto en la mano, el atacante deja de ser un espía: puede contestar en lugar de `aaa-1`. Responde Access-Accept a quien quiera, con la VLAN que quiera, y el switch obedece, porque la firma es perfecta. También puede leer todas las claves PAP que pasen y las claves de Wi-Fi que el servidor le entrega a cada punto de acceso. Por eso un secreto filtrado no es un problema de un usuario: es el control completo de la puerta.

## Message-Authenticator: la firma HMAC que durante años fue opcional

En 2000, la **[RFC 2869](https://www.rfc-editor.org/rfc/rfc2869)** agregó un atributo para firmar paquetes completos, y en 2003 la **[RFC 3579](https://www.rfc-editor.org/rfc/rfc3579)**, la de EAP sobre RADIUS, lo precisó: **Message-Authenticator** (atributo 80). Ocupa 18 bytes: tipo, largo y 16 bytes de firma.

La firma es un **HMAC-MD5** (*Hash-based Message Authentication Code*, código de autenticación de mensajes basado en un resumen), definido en la **[RFC 2104](https://www.rfc-editor.org/rfc/rfc2104)**: una forma de usar una función de resumen con una clave que la mete dos veces, por dentro y por fuera, de modo que no se puede fabricar ni extender la firma sin la clave. La clave es el secreto compartido. El cálculo cubre el paquete entero: código, identificador, largo, el autenticador del pedido (en una respuesta, el del pedido que contesta) y todos los atributos, con los 16 bytes del propio Message-Authenticator puestos en cero mientras se calcula.

Tres diferencias con el autenticador de respuesta lo hacen mejor:

- **Firma también los pedidos.** Un Access-Request con Message-Authenticator no se puede cambiar ni fabricar sin el secreto, aunque sea CHAP.
- **Es un HMAC, no un MD5 «casero».** Las debilidades de MD5 que permiten fabricar colisiones no se trasladan a HMAC-MD5 de la misma forma: hasta hoy no hay un ataque práctico que falsifique un HMAC-MD5 sin conocer la clave.
- **Va en cualquier tipo de paquete.** También en Access-Accept, Access-Reject, Access-Challenge, Status-Server y los mensajes de cambio en caliente.

El problema no era el atributo: era la palabra «opcional». La [RFC 3579](https://www.rfc-editor.org/rfc/rfc3579) lo hizo obligatorio solo en los paquetes que llevan EAP. En PAP, CHAP, **MAB** (*MAC Authentication Bypass*, autenticación por dirección física, la que usan las impresoras de la sede, del capítulo [802.1X](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html)) y en casi todos los NAS que autentican una VPN con usuario y clave, durante más de veinte años la mayoría de los equipos no lo mandaban y la mayoría de los servidores no lo pedían.

*Diagrama: **Dos firmas en el mismo paquete.** Dos columnas. A la izquierda, el autenticador de respuesta: entra en MD5 el paquete con el secreto pegado al final; firma solo respuestas; viaja en la cabecera; obligatorio desde 1997. A la derecha, `Message-Authenticator`: entra en HMAC-MD5 el paquete con el secreto como clave; firma pedidos y respuestas; viaja como atributo 80 de 18 bytes; obligatorio solo con EAP hasta 2024. Una fila final, con los dos casos de Blast-RADIUS: el autenticador de respuesta se puede igualar con una colisión de MD5; el HMAC, no.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html#05-diagrama-4))

## Blast-RADIUS, explicado sin matemáticas

El 9 de julio de 2024, siete investigadores (Sharon Goldberg, Miro Haller, Nadia Heninger, Mike Milano, Dan Shumow, Marc Stevens y Adam Suhl) publicaron **Blast-RADIUS**, con el registro **CVE-2024-3596** (*Common Vulnerabilities and Exposures*, el catálogo público de fallas de seguridad) y un sitio propio, [blastradius.fail](https://www.blastradius.fail/). El artículo se tituló, sin anestesia, «RADIUS/UDP considered harmful» (RADIUS sobre UDP, considerado dañino).

El ataque necesita un **atacante en el camino** (*man-in-the-middle*), alguien que pueda leer, retener y cambiar los paquetes entre el NAS y el servidor: una máquina comprometida en la red de gestión, un enlace alquilado, un proxy de un tercero. No necesita el secreto ni ninguna clave de usuario, y no aprende ninguna. Lo que consigue es más grave: **que el NAS acepte un Access-Accept que el servidor nunca mandó**, con los atributos que el atacante quiera.

### La idea: dos cartas con el mismo sello

Una **colisión** (*collision*) de MD5 son dos entradas distintas que dan el mismo resumen. Se sabe fabricarlas desde 2004. Una **colisión de prefijo elegido** (*chosen-prefix collision*), conocida desde 2007, es más poderosa: el atacante elige dos comienzos distintos, por ejemplo «Access-Reject…» y «Access-Accept…», y calcula dos colas de bytes de aspecto aleatorio que, pegadas a cada comienzo, dan el mismo MD5. Y MD5 tiene otra propiedad: si dos entradas ya dan el mismo resultado intermedio, agregarles a las dos los mismos bytes al final (por ejemplo, el secreto) mantiene la igualdad.

Ahora junta eso con el autenticador de respuesta, que es MD5 de la respuesta seguida del secreto. Si el atacante logra que la respuesta verdadera, el Reject, contenga una de las colas, y prepara un Accept que contenga la otra, los dos paquetes darán el mismo autenticador de respuesta, **con el secreto que sea**, aunque el atacante nunca lo conozca. El NAS verificará la firma del Accept falso y la encontrará perfecta.

Falta un detalle: ¿cómo hace el atacante para que el servidor meta bytes elegidos por él dentro de su propia respuesta? Con **Proxy-State** (atributo 33), el que usan los proxies del capítulo [Proxies, realms y RadSec](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html) para dejar una marca en el pedido. La norma obliga al servidor a copiar cada Proxy-State del pedido, tal cual, en su respuesta. Es exactamente el lugar donde esconder la cola de la colisión.

*Diagrama: **Blast-RADIUS paso a paso.** Tres participantes: `VPN-1`, el atacante en el camino y `aaa-1`; el tiempo corre hacia abajo. ① Alguien intenta entrar a la VPN como `rodrigo@fibraejemplo.example` con una clave cualquiera, y `VPN-1` manda su Access-Request sin `Message-Authenticator`. ② El atacante lo retiene: lee el identificador y el autenticador de pedido, predice cómo será el Reject y arma el Accept que quiere. ③ Calcula la colisión entre los dos comienzos: el paso que lleva minutos. ④ Reenvía el pedido a `aaa-1` con un Proxy-State extra que lleva la cola del Reject. ⑤ `aaa-1` contesta Access-Reject, copia el Proxy-State y firma. ⑥ El atacante toma el autenticador de esa respuesta, lo pone en su Accept, que lleva la otra cola, y ⑦ se lo entrega a `VPN-1`, que verifica la firma y abre la sesión. A la derecha, el reloj: todo entre ① y ⑦ tiene que caber en la paciencia de `VPN-1`.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html#05-diagrama-5))

### ¿Es práctico?

En la prueba de concepto de los autores, calcular la colisión les tomaba de 3 a 6 minutos, y los NAS suelen esperar una respuesta entre 30 y 60 segundos. Pero aclaran por qué eso no tranquiliza: usaron código de hace quince años en procesadores de siete a diez años de antigüedad, cada paso del cálculo se reparte bien en muchas máquinas, y un atacante con presupuesto podría ir decenas o cientos de veces más rápido con tarjetas gráficas o hardware dedicado. Además, un NAS que espera mucho, como uno que pide un segundo factor por notificación en el teléfono (capítulo [VPN, segundo factor y directorios](https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html)), le regala tiempo al atacante.

Lo que el ataque **no** alcanza importa tanto como lo que sí:

- **EAP queda fuera**, porque la norma ya obligaba a llevar Message-Authenticator en todo paquete con EAP: el Wi-Fi empresarial y el 802.1X de los switches de la sede, si usan EAP, no son vulnerables a esta variante.
- **RadSec queda fuera**: si RADIUS viaja dentro de **TLS** (*Transport Layer Security*, seguridad de la capa de transporte), el atacante no puede leer ni cambiar los paquetes.
- **La contabilidad** tiene una debilidad teórica que los autores consideran difícil de aprovechar.

Lo que sí queda expuesto es todo lo demás: PAP, CHAP, MS-CHAP y MAB por UDP. En la sede de Fibra Ejemplo eso es la VPN de los técnicos, que pregunta con usuario y clave, y las impresoras y cámaras que entran por MAB. En la banda ancha de un operador son las sesiones de las casas, por eso los cursos de [BNG](https://aaramirez.github.io/bng/05-radius.html) y [Automatizar el BNG](https://aaramirez.github.io/automatizacion-del-bng/14-seguridad.html) tratan la misma corrección para sus BNG.

> **Laboratorio interactivo: Atacante en el camino**
>
> Ponte entre `VPN-1` y `aaa-1`. Elige cómo están configurados los dos lados (sin firma, con `Message-Authenticator` opcional o exigido), elige qué intenta el atacante (cambiar el byte del código o Blast-RADIUS) y mueve cuánto tarda en calcular la colisión. Avanza paso a paso y mira, en cada salto, quién comprueba qué y si la VPN termina abriéndole la puerta.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html#05-lab-2

## La corrección: exigir Message-Authenticator en cada paquete, y primero

La defensa inmediata que publicaron los autores y Alan DeKok, el responsable de FreeRADIUS, junto con los fabricantes, cabe en tres reglas:

1. **El servidor exige Message-Authenticator en todo Access-Request** y descarta en silencio los que no lo traen. Sin él, el atacante no puede agregar su Proxy-State: cualquier cambio en el pedido rompe la firma.
2. **El servidor pone Message-Authenticator en toda respuesta a un Access-Request, como primer atributo.** Así la cola de la colisión, que va en un Proxy-State más atrás, queda después de un HMAC que el atacante no puede reproducir.
3. **El NAS exige Message-Authenticator en toda respuesta** y descarta las que no lo traen o no lo tienen válido.

¿Por qué no basta con mandarlo? Porque mandarlo sin exigirlo **no protege nada**. Si el servidor acepta pedidos sin firma, el atacante borra el Message-Authenticator del pedido y el servidor contesta igual. Si el NAS acepta respuestas sin firma, el atacante entrega un Accept sin ella. La firma opcional es una puerta con cerradura que se abre empujando. En el laboratorio de la sección anterior, compara el caso «opcional» con el caso «sin firma»: el resultado es el mismo.

Los servidores se corrigieron primero, porque son pocos y los mantienen equipos de sistemas. FreeRADIUS, por ejemplo, agregó en sus versiones de julio de 2024 la opción `require_message_authenticator` por cliente (con el valor `auto`, que la activa sola en cuanto el cliente manda su primer pedido firmado) y `limit_proxy_state`, que descarta los Proxy-State en pedidos que vienen directo de un NAS, donde nunca deberían aparecer. El lado difícil son los NAS: switches, concentradores VPN y puntos de acceso viejos que no saben mandar ni exigir el atributo y que solo se corrigen con una actualización del fabricante, o con un reemplazo.

La orden de trabajo de Irene para la sede quedó así:

| Equipo | Qué hace hoy | Qué se hace |
|---|---|---|
| `aaa-1` y `aaa-2` | Actualizados; mandan Message-Authenticator primero | Exigirlo, cliente por cliente, empezando por los que ya lo mandan |
| `VPN-1` y `VPN-2` | PAP por UDP, sin firma | Actualizar el software y exigir la firma en los dos lados; es el riesgo mayor |
| Switches de la sede | 802.1X con EAP (protegido) y MAB sin firma | Exigir la firma también en MAB |
| Puntos de acceso | Solo EAP | Ya firman; confirmar que el servidor lo exige |
| Equipos sin dueño | Desconocido | Inventariar; si no saben firmar, a una red aislada o a reemplazo |

### Práctica (en la terminal): Mira al servidor del curso descartar un pedido sin firma

Vas a mandarle al servidor RADIUS mínimo del proyecto del curso el mismo pedido de VPN de Graciela con y sin `Message-Authenticator`, primero con el servidor en su modo normal, que no exige la firma, y después exigiéndola. El cliente se presenta como `VPN-1` y usa el secreto que ese equipo tiene en `radius/datos/sede.toml`. Todo corre en `127.0.0.1` y las claves y secretos son de laboratorio. Necesitas el proyecto `aaa-ejemplo` descargado de la página del curso, con su entorno virtual instalado como dice su `README.md`. Levanta el servidor en una terminal y, en otra con el mismo entorno, manda los dos pedidos:

```
python -m radius.servidor
python -m radius.radclient auth graciela graciela-lab-2026 --nas VPN-1
python -m radius.radclient auth graciela graciela-lab-2026 --nas VPN-1 --sin-ma
```

Detén el servidor con Ctrl+C, levántalo otra vez exigiendo la firma y repite los dos pedidos:

```
python -m radius.servidor --exigir-ma
python -m radius.radclient auth graciela graciela-lab-2026 --nas VPN-1
python -m radius.radclient auth graciela graciela-lab-2026 --nas VPN-1 --sin-ma
```

1. Con el servidor en su modo normal, compara las dos respuestas: ¿cambia algo que el pedido lleve la firma?
2. En la respuesta, mira en qué posición viene `Message-Authenticator`.
3. Con el servidor exigiendo la firma, mira qué pasa con el pedido sin ella y cuánto tarda el cliente en rendirse.
4. Lee en la terminal del servidor qué registró en cada caso, y busca en `radius/servidor.py` la línea que descarta el pedido sin firma.

**Qué observar:** sin exigir la firma, los dos pedidos reciben el mismo Access-Accept: ahí está el problema, porque un atacante puede quitarla y nadie lo nota. La respuesta trae `Message-Authenticator` como primer atributo, la corrección de 2024. Cuando el servidor la exige, el pedido sin ella no recibe respuesta ninguna, ni siquiera un rechazo: el cliente reintenta tres veces con los mismos bytes y se rinde, como si el servidor estuviera caído, y el servidor anota «DESCARTADO … pedido sin Message-Authenticator». Ese silencio es lo que verá un NAS viejo el día que el servidor empiece a exigir la firma, y por eso se activa equipo por equipo, mirando el registro.

## El fin anunciado de RADIUS sobre UDP

Las tres reglas cierran Blast-RADIUS, pero no cambian el fondo: RADIUS sigue dependiendo de MD5 y de un secreto que se escribe a mano, y sigue mandando a la vista quién se conecta, desde qué equipo y en qué lugar. Los autores del ataque lo dicen claramente: la solución de largo plazo es llevar RADIUS dentro de un canal cifrado y autenticado con criptografía moderna.

El **IETF** (*Internet Engineering Task Force*, grupo de trabajo de ingeniería de Internet), la organización que escribe las normas de Internet, ya estaba en eso. Su grupo **RADEXT** (*RADIUS Extensions*, extensiones de RADIUS) tiene en curso tres piezas, en estados distintos a fines de 2026:

- **RadSec**, RADIUS dentro de TLS (sobre TCP) o de **DTLS** (*Datagram Transport Layer Security*, la versión de TLS para UDP), existe desde 2012 y 2014 como normas experimentales, las [RFC 6614](https://www.rfc-editor.org/rfc/rfc6614) y [7360](https://www.rfc-editor.org/rfc/rfc7360). Una versión nueva que las une y las convierte en estándar, el borrador `draft-ietf-radext-radiusdtls-bis`, ya fue aprobada y espera en la cola de publicación del RFC Editor.
- **RADIUS/1.1**, publicado en abril de 2025 como la **[RFC 9765](https://www.rfc-editor.org/rfc/rfc9765)**, experimental: dentro de TLS, quita MD5 del protocolo por completo. El capítulo 7 lo explica.
- **«Deprecating Insecure Practices in RADIUS»** (retirar las prácticas inseguras de RADIUS), el borrador `draft-ietf-radext-deprecating-radius`, en su revisión 10 de julio de 2026, todavía en discusión en el grupo. Dice que RADIUS sobre UDP o TCP **no debe usarse fuera de redes seguras**, que todo sistema que mande RADIUS fuera de ellas debe hacerlo por RadSec o por un túnel como **IPsec** (*Internet Protocol Security*, seguridad del protocolo de Internet), con preferencia por RadSec, que Message-Authenticator debe ir primero en las respuestas, que MS-CHAP queda retirado salvo dentro de RadSec y, de forma llamativa, que mirando el sistema completo PAP es preferible a CHAP y MS-CHAP, y que lo mejor es evitar las contraseñas cuando se pueda, con métodos como EAP-TLS.

*Diagrama: **Treinta años de seguridad de RADIUS.** Una línea de tiempo de izquierda a derecha. 1997: primera norma de RADIUS, con el secreto y MD5. 2000: [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865) y [RFC 2869](https://www.rfc-editor.org/rfc/rfc2869), que agrega `Message-Authenticator`. 2003: [RFC 3579](https://www.rfc-editor.org/rfc/rfc3579), que lo exige solo con EAP. 2004 y 2007: primeras colisiones de MD5, y después las de prefijo elegido. 2012 y 2014: RadSec experimental sobre TLS y DTLS. Julio de 2024: Blast-RADIUS y la corrección de las tres reglas. Abril de 2025: [RFC 9765](https://www.rfc-editor.org/rfc/rfc9765), RADIUS/1.1. Fines de 2026: RadSec como estándar, en la cola de publicación, y el borrador que retira RADIUS sobre UDP de las redes abiertas, todavía en discusión. Arriba de la línea, lo que se rompió; abajo, lo que se corrigió.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html#05-diagrama-6))

### Práctica (en el navegador): Mira hoy en qué estado están las normas que retiran RADIUS sobre UDP

El **Datatracker** del IETF muestra, para cada borrador, su versión, su fecha y en qué etapa del camino a RFC está. Vas a mirar los tres documentos de la sección anterior. Solo lees páginas públicas.

1. Abre [draft-ietf-radext-deprecating-radius](https://datatracker.ietf.org/doc/draft-ietf-radext-deprecating-radius/) y anota la revisión, la fecha y el estado (*WG Document*, *Submitted to IESG*, *RFC Ed Queue* o un número de RFC).
2. Abre [draft-ietf-radext-radiusdtls-bis](https://datatracker.ietf.org/doc/draft-ietf-radext-radiusdtls-bis/) anota lo mismo y, en el texto del borrador, qué RFC dejaría obsoletas (*Obsoletes*).
3. Abre la [RFC 9765](https://datatracker.ietf.org/doc/rfc9765/) y anota su categoría (*Experimental*, *Proposed Standard* u otra).
4. En el primer borrador, busca la sección «MS-CHAP is Deprecated» y la frase que dice dónde no debe usarse RADIUS sobre UDP.

**Qué observar:** a fines de 2026, el borrador de retiro sigue como documento del grupo de trabajo (puede haber avanzado cuando leas esto), RadSec como estándar está en la cola del RFC Editor, listo para reemplazar a las [RFC 6614](https://www.rfc-editor.org/rfc/rfc6614) y [7360](https://www.rfc-editor.org/rfc/rfc7360), y RADIUS/1.1 ya es una RFC experimental. La frase clave dice que RADIUS sobre UDP y TCP no debe usarse fuera de redes seguras. Si alguno ya tiene número de RFC, la recomendación pasó de propuesta a norma, y los fabricantes la tomarán como requisito.

> **Un caso real.** Un operador FTTH de la región revisó su configuración en las semanas siguientes a Blast-RADIUS. Los servidores RADIUS se actualizaron en un fin de semana. Los equipos de red fueron otra historia: una parte de sus concentradores VPN y switches de oficina no sabía exigir `Message-Authenticator`, y uno de los enlaces entre una sede y el centro de datos pasaba por la red de un proveedor. El operador hizo tres cosas en orden: exigió la firma en el servidor, cliente por cliente, empezando por los equipos que ya la mandaban; metió el tramo que salía de su red dentro de un túnel cifrado, a la espera de equipos con RadSec; y puso en el plan de renovación los equipos que no se podían actualizar. La lección: la corrección del servidor es rápida, la de la flota es un proyecto, y mientras dura conviene saber exactamente qué tramos siguen expuestos.

> **En la práctica.** Cuando alguien pregunta «¿estamos protegidos contra Blast-RADIUS?», la respuesta útil no es sí o no: es una lista de pares cliente-servidor con tres datos cada uno. ¿El cliente manda `Message-Authenticator`? ¿El servidor lo exige para ese cliente? ¿El cliente exige el del servidor? Un par con las tres respuestas en «sí», o que viaja dentro de TLS, está cerrado. Uno que usa solo EAP está protegido por la norma vieja. Cualquier otro par que autentique con PAP, CHAP o MAB por UDP sigue abierto, aunque esté en una VLAN de gestión: una VLAN reduce quién puede ponerse en el camino, pero no lo impide.

Lo que te llevas: **el secreto compartido protege poco y con un algoritmo viejo: se exige la firma en todo paquete y se lleva RADIUS dentro de TLS.**

### Pruébate

- **¿Qué dos cosas protege el secreto compartido en RADIUS según la [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865)?**
  Respuesta: La clave del usuario en `User-Password`, que se oculta con una máscara MD5 del secreto y el autenticador de pedido, y la respuesta del servidor, que se firma con el autenticador de respuesta, un MD5 del paquete con el secreto al final.
- **¿Por qué un atacante no puede convertir un Access-Reject en Access-Accept cambiando solo el byte del código?**
  Respuesta: Porque el código está dentro del cálculo del autenticador de respuesta: si cambia, el MD5 que rehace el NAS no coincide y la respuesta se descarta.
- **¿Qué necesita un atacante para probar secretos fuera de línea, y de qué depende cuánto tarda?**
  Respuesta: Un Access-Request y su respuesta capturados (o un pedido propio con clave conocida). Prueba secretos calculando MD5 hasta que coincida; el tiempo depende del largo y del azar del secreto, no del servidor.
- **¿Qué papel cumple Proxy-State en Blast-RADIUS?**
  Respuesta: El servidor está obligado a copiarlo tal cual en su respuesta; el atacante lo agrega al pedido con la cola de una colisión de MD5, de modo que el Reject verdadero y su Accept falso tengan el mismo autenticador de respuesta.
- **¿Por qué mandar `Message-Authenticator` sin exigirlo no protege contra Blast-RADIUS?**
  Respuesta: Porque el atacante puede borrarlo del pedido o entregar una respuesta sin él, y si el otro lado no lo exige, acepta el paquete igual.
- **¿Por qué el Wi-Fi empresarial con EAP no era vulnerable a Blast-RADIUS?**
  Respuesta: Porque la [RFC 3579](https://www.rfc-editor.org/rfc/rfc3579) ya obligaba a llevar `Message-Authenticator` en todo paquete con EAP, y ese HMAC-MD5 de todo el paquete no se puede falsificar con una colisión de MD5.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué pasa si se usa la misma máscara para ocultar dos claves distintas, y por qué la norma pide que el autenticador de pedido sea impredecible y no se repita?
   Pista: busca «XOR one-time pad reuse» y la sección 3 de la [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865).
2. ¿Qué es la propiedad de extensión de longitud de MD5 y por qué HMAC no la sufre?
   Pista: busca «length extension attack Merkle-Damgård».
3. ¿Qué fue Flame y cómo usó una colisión de MD5 de prefijo elegido en 2012?
   Pista: busca «Flame malware MD5 collision certificate».
4. ¿Qué es hashcat y cómo se mide la velocidad de una tarjeta gráfica probando resúmenes por segundo?
   Pista: busca «hashcat benchmark MD5».
5. ¿Qué es la confianza cero (*zero trust*) y por qué choca con la idea de proteger RADIUS solo con una VLAN de gestión?
   Pista: busca «zero trust architecture NIST SP 800-207».
6. ¿Cómo se coordina la publicación de una vulnerabilidad entre investigadores, fabricantes y un organismo como el CERT/CC?
   Pista: busca «coordinated vulnerability disclosure CERT/CC».

### Para saber más

- [Blast-RADIUS: el sitio de los autores del ataque (inglés)](https://www.blastradius.fail/) · lectura
- [RFC 2865: RADIUS, sección 5.2 sobre User-Password (inglés)](https://www.rfc-editor.org/rfc/rfc2865) · norma
- [RFC 3579: RADIUS Support for EAP, sección 3.2 sobre Message-Authenticator (inglés)](https://www.rfc-editor.org/rfc/rfc3579) · norma
- [Deprecating Insecure Practices in RADIUS, borrador del IETF (inglés)](https://datatracker.ietf.org/doc/draft-ietf-radext-deprecating-radius/) · borrador
- [RFC 9765: RADIUS/1.1 (inglés)](https://www.rfc-editor.org/rfc/rfc9765) · norma
- [Seguridad, capítulo 14 de Automatizar el BNG](https://aaramirez.github.io/automatizacion-del-bng/14-seguridad.html) · curso

---

# Contar y cambiar en caliente: accounting, CoA y Disconnect

*RADIUS no termina cuando dice «adelante». Mientras dura la sesión, el equipo de red le manda postales con lo que pasa, y el servidor puede volver a hablarle para cambiar los permisos o cerrar la puerta sin esperar a que el usuario se vaya. Este capítulo abre las dos conversaciones: la que cuenta y la que cambia.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html.

Martes, 10:12. El antivirus de la sede de Fibra Ejemplo levanta una alarma: una laptop del área de finanzas está tocando, uno por uno, todos los puertos de las impresoras del tercer piso. Irene, la responsable de seguridad y dueña del sistema AAA de la sede, necesita dos cosas, y las necesita ya.

La primera es **saber**: desde cuándo está conectada esa laptop, por qué puerto o por qué punto de acceso, con qué cuenta y cuánto tráfico movió. La segunda es **actuar**: sacarla de la red de empleados ahora, sin bajar tres pisos a desenchufar un cable y sin apagar el switch entero.

Las dos cosas las hace RADIUS, con dos conversaciones nuevas. Hasta aquí, RADIUS solo hablaba al entrar. En este capítulo el equipo de red sigue hablando durante toda la sesión, para contar lo que pasa, y el servidor, por primera vez, habla sin que le pregunten, para cambiar lo que ya decidió.

> **Imagínalo así.** Vuelve al edificio de oficinas del capítulo 1. El torniquete no solo deja pasar: anota en un libro la hora de entrada, cada cierto rato marca «sigue adentro, en el piso 3» y, a la salida, la hora y cuántas horas estuvo. Si una noche se corta la luz, el libro queda con entradas sin salida, y a la mañana siguiente alguien tiene que cerrarlas. Y a veces es la administración la que llama a la recepción: «a la persona de la tarjeta 214, que ya está adentro, quítale el acceso al piso 5» o, si hace falta, «acompáñala a la salida». La recepción busca a la persona, cumple y contesta «hecho» o «no pude, y este es el motivo».

## La contabilidad: Start, Interim-Update y Stop

La tercera pregunta de **AAA** (*Authentication, Authorization and Accounting*, autenticación, autorización y contabilidad) es «¿cuánto usaste?», y en RADIUS se responde con la **contabilidad** (*accounting*): mensajes que el equipo de red le manda al servidor para contar la vida de cada sesión. La define la **[RFC 2866](https://www.rfc-editor.org/rfc/rfc2866)**, escrita en el año 2000 junto con la [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865) de la autenticación.

El que manda los registros es el mismo equipo que preguntó al entrar: el **NAS** (*Network Access Server*, servidor de acceso a la red), que en la sede de Fibra Ejemplo es un punto de acceso Wi-Fi como `AP-SEDE-07`, un switch como `SW-SEDE-3` o un concentrador de la red privada virtual como `VPN-1`. Lo recibe `aaa-1`, el servidor RADIUS de la sede, o su gemelo `aaa-2`.

La contabilidad usa su propio par de mensajes y su propio puerto:

- **Accounting-Request** (pedido de contabilidad, código 4): el NAS cuenta algo. Va al puerto **1813** de **UDP** (*User Datagram Protocol*, protocolo de datagramas de usuario), el transporte sin conexión que usa RADIUS desde el principio.
- **Accounting-Response** (respuesta de contabilidad, código 5): el servidor confirma «anotado». No lleva ninguna decisión, solo el acuse de recibo.

Qué clase de registro es lo dice el atributo **`Acct-Status-Type`** (número 40). Los tres valores de toda sesión son:

| Valor | Nombre | Cuándo lo manda el NAS | Qué lleva además |
|---|---|---|---|
| 1 | `Start` | Apenas se abre la sesión, después del Access-Accept | Quién, por dónde, el identificador de la sesión |
| 3 | `Interim-Update` | Cada cierto tiempo, mientras la sesión sigue | Los totales acumulados hasta ahora: tiempo, bytes y paquetes |
| 2 | `Stop` | Cuando la sesión termina | Los totales finales y el motivo del fin |

El **Interim-Update** (actualización intermedia) no estaba en la [RFC 2866](https://www.rfc-editor.org/rfc/rfc2866) original como tal: lo agregó la **[RFC 2869](https://www.rfc-editor.org/rfc/rfc2869)**, junto con el atributo **`Acct-Interim-Interval`** (número 85), con el que el servidor le dice al NAS, en el Access-Accept, cada cuántos segundos quiere un aviso. La norma pone un piso de 60 segundos y recomienda no bajar de 600. Fibra Ejemplo usa 600 en la sede: un aviso cada diez minutos por cada laptop, teléfono y túnel abierto.

Una regla de la [RFC 2866](https://www.rfc-editor.org/rfc/rfc2866) ordena todo lo demás: **el servidor solo contesta si pudo guardar el registro.** Si el disco está lleno o la base no responde, se calla, y el NAS reintenta. Así, un Accounting-Response quiere decir «está escrito», no «lo recibí». El curso «Automatizar el BNG» construye un receptor así en [Contabilidad y registros](https://aaramirez.github.io/automatizacion-del-bng/09-contabilidad-y-registros.html).

*Diagrama: **La contabilidad de una sesión de Wi-Fi.** Tres participantes: la laptop de Graciela, el punto de acceso `AP-SEDE-07` y el servidor `aaa-1`; el tiempo corre hacia abajo. Arriba, en gris, la autenticación que ya conoces (Access-Request y Access-Accept, que trae `Acct-Interim-Interval = 600` y un `Class`). ① El punto de acceso manda el Start al puerto 1813 y ② `aaa-1` contesta Accounting-Response después de escribirlo. ③ Cada diez minutos llega un Interim-Update con los contadores acumulados, y ④ su respuesta. ⑤ Graciela cierra la laptop: el punto de acceso manda el Stop con los totales y `Acct-Terminate-Cause = User-Request`, y ⑥ la última respuesta. A la derecha, las tres fases de la sesión y cuántos registros deja cada una.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html#06-diagrama-1))

Fíjate en lo que **no** hace la contabilidad: no decide nada. Si el servidor no contesta un Start, la sesión sigue igual; el NAS solo reintenta. La puerta la abrió el Access-Accept; la contabilidad es el libro del torniquete.

## Identificar la sesión: Acct-Session-Id, Class y los contadores

Un registro suelto no sirve de mucho. Para que el Start, los intermedios y el Stop cuenten la misma historia tienen que poder unirse, y para eso hay tres piezas.

**`Acct-Session-Id`** (número 44, identificador de sesión de contabilidad) es un texto que el NAS inventa al abrir la sesión y repite en todos sus registros. La [RFC 2866](https://www.rfc-editor.org/rfc/rfc2866) lo exige en cada Accounting-Request. Es único **dentro de ese NAS**, no en toda la red: dos puntos de acceso pueden repetir el mismo. Por eso la llave de una sesión en la base es el par «qué NAS» (`NAS-Identifier` o `NAS-IP-Address`) y «qué identificador». Un NAS cuidadoso le agrega la hora de arranque, para no repetir identificadores después de reiniciarse.

**`Class`** (número 25, clase) va en el sentido contrario. Lo pone el **servidor** en el Access-Accept, y el NAS lo devuelve sin tocarlo en cada registro de contabilidad de esa sesión. Para el NAS es una caja cerrada; para el servidor es una etiqueta que ata lo que se cuenta con lo que se decidió. `aaa-1` pone en `Class` algo como `grupo=ti;vlan=130;dec=7f3a91`: cuando llegue el Stop, sabrá qué política aplicó, aunque el directorio haya cambiado mientras tanto, y aunque el pedido haya pasado por proxies, como se ve en el capítulo [Proxies, realms y RadSec](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html).

**Los contadores** dicen cuánto. Cada intermedio y el Stop llevan los totales acumulados desde el Start, nunca la diferencia con el aviso anterior:

| Atributo | Número | Qué cuenta |
|---|---|---|
| `Acct-Session-Time` | 46 | Segundos desde que empezó la sesión |
| `Acct-Input-Octets` | 42 | Bytes que **entraron al NAS desde el usuario**: lo que el usuario subió |
| `Acct-Output-Octets` | 43 | Bytes que **salieron del NAS hacia el usuario**: lo que el usuario bajó |
| `Acct-Input-Packets` y `Acct-Output-Packets` | 47 y 48 | Lo mismo, en paquetes |
| `Acct-Input-Gigawords` y `Acct-Output-Gigawords` | 52 y 53 | Cuántas veces dio la vuelta el contador de bytes |
| `Acct-Terminate-Cause` | 49 | Solo en el Stop: por qué terminó |

Dos trampas clásicas viven en esa tabla. La primera es la **dirección**: «entrada» y «salida» se miran desde el NAS, no desde el usuario. Una descarga grande de la laptop de Graciela sube `Acct-Output-Octets`. Quien arma un reporte de «consumo de bajada» con `Input` lo arma al revés.

La segunda son los **gigawords**. Los contadores de bytes son números de 32 bits: llegan hasta 4.294.967.295 y vuelven a cero, como el cuentakilómetros de un auto viejo. Cuatro gibibytes (cerca de 4,3 GB) es poco para una jornada de videollamadas o una actualización del sistema. La [RFC 2869](https://www.rfc-editor.org/rfc/rfc2869) agregó los gigawords, que cuentan las vueltas. El total real es `Gigawords × 4.294.967.296 + Octets`. Una laptop que bajó 10 GB en el día manda `Acct-Output-Gigawords = 2` y `Acct-Output-Octets = 1.410.065.408`; si el procesador ignora el primero, registra 1,4 GB.

Y el motivo del fin. `Acct-Terminate-Cause` tiene 18 valores en la [RFC 2866](https://www.rfc-editor.org/rfc/rfc2866); en la sede aparecen sobre todo estos:

| Valor | Nombre | Qué pasó en la sede |
|---|---|---|
| 1 | `User-Request` | La laptop cerró la sesión: se apagó, se suspendió o se desconectó del Wi-Fi |
| 2 | `Lost-Carrier` | Se perdió el enlace: el cable se desenchufó o la señal de radio desapareció |
| 4 | `Idle-Timeout` | Pasó el tiempo de inactividad que fijó el servidor |
| 5 | `Session-Timeout` | Se cumplió la duración máxima que fijó el servidor |
| 6 | `Admin-Reset` | La cerró un administrador a propósito, por ejemplo con un Disconnect |
| 11 | `NAS-Reboot` | El NAS se reinició |

Dos atributos más importan cuando algo falla. **`Event-Timestamp`** (número 55, [RFC 2869](https://www.rfc-editor.org/rfc/rfc2869)) es la hora del evento puesta por el propio NAS, en segundos desde 1970: mejor que la hora de llegada, siempre que el NAS tenga la hora bien puesta. **`Acct-Delay-Time`** (número 41) son los segundos que el NAS lleva intentando entregar ese registro; como cambia en cada intento, cada reintento sale con un identificador de paquete nuevo, y el servidor no puede usar ese identificador para reconocer duplicados.

### Práctica (en la terminal): Lee los valores de la contabilidad en un diccionario público

FreeRADIUS, un servidor RADIUS de código abierto, publica en GitHub sus **diccionarios** (*dictionaries*), los archivos que traducen números a nombres. Vas a leer en tu pantalla el de la [RFC 2866](https://www.rfc-editor.org/rfc/rfc2866) y buscar los tipos de registro y los motivos de fin. Solo se lee un archivo público.

```
# Windows (PowerShell)
curl.exe -s https://raw.githubusercontent.com/FreeRADIUS/freeradius-server/v3.2.x/share/dictionary.rfc2866 | Select-String "Acct-Status-Type"
curl.exe -s https://raw.githubusercontent.com/FreeRADIUS/freeradius-server/v3.2.x/share/dictionary.rfc2866 | Select-String "Acct-Terminate-Cause"

# macOS y Linux
curl -s https://raw.githubusercontent.com/FreeRADIUS/freeradius-server/v3.2.x/share/dictionary.rfc2866 | grep "Acct-Status-Type"
curl -s https://raw.githubusercontent.com/FreeRADIUS/freeradius-server/v3.2.x/share/dictionary.rfc2866 | grep "Acct-Terminate-Cause"
```

1. En la primera salida, busca los valores 1, 2, 3, 7 y 8, y el que aparece marcado como duplicado.
2. En la segunda, cuenta los motivos de fin y ubica los seis de la tabla anterior.

**Qué observar:** `Acct-Status-Type` es el atributo 40 y tiene `Start` (1), `Stop` (2), `Interim-Update` (3), `Accounting-On` (7) y `Accounting-Off` (8); el 3 aparece dos veces, con el nombre viejo `Alive` marcado como duplicado, y un procesador tiene que aceptar los dos nombres. También hay un `Failed` (15) que casi ningún equipo manda. `Acct-Terminate-Cause` tiene 18 valores, del `User-Request` (1) al `Host-Request` (18): con ellos se responde, sin adivinar, por qué terminó cada sesión.

## Accounting-On y Accounting-Off: el equipo que se reinicia

El libro del torniquete tiene un punto débil: depende de que el NAS mande el Stop. Si `AP-SEDE-07` se reinicia de golpe por un corte de energía, sus quince sesiones abiertas mueren sin despedirse. En la base de `aaa-1` quedan quince filas **huérfanas** (*orphan sessions*): sesiones que figuran abiertas y ya no existen.

Para eso están los otros dos valores de `Acct-Status-Type`, que no hablan de una sesión sino del NAS entero:

- **`Accounting-On`** (7): «acabo de arrancar». Lo manda el NAS al encenderse, antes de abrir ninguna sesión. Para el servidor quiere decir: todo lo que tenías abierto de mí ya no existe; ciérralo.
- **`Accounting-Off`** (8): «me voy a apagar». Lo manda el NAS en un apagado ordenado, por ejemplo antes de actualizar su software. Quiere decir lo mismo, dicho antes.

El servidor responde a un Accounting-On cerrando todas las sesiones de ese NAS con el motivo `NAS-Reboot` y, como hora de fin, la del último aviso que recibió de cada una: es lo más cerca de la verdad que puede saber. Con un intervalo de diez minutos, el error es de diez minutos como mucho.

¿Y si el NAS no manda Accounting-On? Pasa más de lo que debería: equipos viejos, la opción apagada de fábrica o un Accounting-On que se perdió. Entonces el servidor necesita su propia regla: si una sesión pasa dos o tres intervalos sin avisos, se marca como dudosa y después se cierra por su cuenta. Un Start nuevo de la misma laptop (el mismo `Calling-Station-Id`, la dirección física del equipo) en otro punto de acceso también delata a la sesión vieja.

Un caso propio del Wi-Fi: el **roaming** (itinerancia), cuando la laptop pasa de un punto de acceso a otro. Si cada punto de acceso es su propio NAS, el viejo manda un Stop y el nuevo un Start, y una tarde de trabajo queda en cinco sesiones. Algunos equipos las unen con **`Acct-Multi-Session-Id`** (número 50); otros usan un controlador central que es el único NAS.

*Diagrama: **El mismo reinicio, con y sin Accounting-On.** Dos columnas con la misma línea de tiempo: tres sesiones abiertas en `AP-SEDE-07` (Graciela, Irene y Rodrigo) y un corte de energía a las 11:00. A la izquierda, el punto de acceso vuelve a las 11:03 y manda un Accounting-On: `aaa-1` cierra las tres sesiones al instante, con `NAS-Reboot` y la hora de su último aviso. A la derecha, el punto de acceso vuelve sin avisar: las tres filas siguen «abiertas» en la base, las laptops abren sesiones nuevas y durante media hora cada persona figura dos veces, hasta que la regla del servidor cierra las viejas por falta de avisos. Debajo, lo que ve quien consulta la base a las 11:10 en cada caso.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html#06-diagrama-2))

Pruébalo: conecta a tres personas, déjalas trabajar, desconecta a una y después corta la energía del punto de acceso.

> **Laboratorio interactivo: Línea de tiempo de una sesión**
>
> Conecta al Wi-Fi a tres empleados de la sede, avanza el reloj y mira cada registro de contabilidad con sus contadores. Desconecta a uno eligiendo el motivo. Después reinicia `AP-SEDE-07`, con y sin Accounting-On, y mira en la tabla de `aaa-1` qué sesiones quedan abiertas sin existir.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html#06-lab-1

## Para qué sirve la contabilidad fuera de la banda ancha

En un operador, la contabilidad suena a facturación, y en la banda ancha de Fibra Ejemplo se usa así (capítulo [RADIUS](https://aaramirez.github.io/bng/05-radius.html) del curso «BNG»). En la sede nadie paga por el Wi-Fi, y aun así la contabilidad es de lo más valioso que guarda `aaa-1`. Tiene tres usos.

**La auditoría del Wi-Fi y de los puertos.** Cada registro dice quién (`User-Name`), con qué equipo (`Calling-Station-Id`, la dirección **MAC**, *Media Access Control*, el identificador físico de la tarjeta de red), por dónde (`NAS-Identifier`, y en el Wi-Fi `Called-Station-Id`, que lleva la dirección del punto de acceso y el nombre de la red) y cuánto tiempo. Con eso Graciela, la administradora del directorio y del Wi-Fi de la sede, responde preguntas como «¿qué equipos usa esta cuenta?».

**El consumo de la VPN.** Los técnicos de campo, como Jorge, Marta y Raúl, entran desde la calle por la **VPN** (*Virtual Private Network*, red privada virtual) de `VPN-1`. Su contabilidad dice cuándo abrió cada uno, cuánto duró, cuánto tráfico movió y qué dirección interna recibió (`Framed-IP-Address`). Sirve para dimensionar los concentradores y para detectar una cuenta usada desde dos lugares a la vez.

**La evidencia ante incidentes.** Esta es la pregunta de Irene del martes: «¿quién tenía la dirección `10.110.3.57` a las 10:05?». La contabilidad la responde si se junta con otras fuentes: el registro del servidor de direcciones (**DHCP**, *Dynamic Host Configuration Protocol*, protocolo de configuración dinámica de equipos), que dice qué MAC tuvo esa dirección, y la contabilidad, que dice qué cuenta abrió sesión con esa MAC, en qué puerto y entre qué horas. Todos los registros terminan en un **SIEM** (*Security Information and Event Management*, gestión de información y eventos de seguridad), que junta los registros de toda la empresa para correlacionarlos.

Dos advertencias para que la evidencia valga. **La hora tiene que estar bien** en todos los equipos, sincronizada por **NTP** (*Network Time Protocol*, protocolo de hora de red): un punto de acceso con tres minutos de atraso convierte una correlación en una discusión. Y **la contabilidad solo cuenta lo que entró**: un intento rechazado no deja Start. Los rechazos quedan en el registro de autenticación del servidor, que es otra fuente y se guarda aparte (el capítulo [Operar, escalar y proteger](https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html) los junta).

*Diagrama: **De la postal al uso.** A la izquierda, en la franja de la red de la sede, los NAS que mandan contabilidad: `AP-SEDE-07`, `SW-SEDE-3` y `VPN-1`. En el centro, en la franja de sistemas, `aaa-1` y `aaa-2` reciben por el puerto 1813 y escriben en un almacén de sesiones. A la derecha, quién lee ese almacén y para qué: Graciela, para la auditoría del Wi-Fi y de los puertos; el equipo de redes, para el consumo y la capacidad de la VPN; Irene, que cruza las sesiones con los registros de DHCP en el SIEM para responder «quién tenía esta dirección a esta hora». Abajo, dos condiciones que valen para todo: la hora sincronizada por NTP y un plazo de guarda fijado de antemano.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html#06-diagrama-3))

Guardar quién estuvo dónde es guardar **datos personales**: cuánto tiempo y quién los consulta lo decide la política de la empresa con su área legal. El curso [Protección de datos](https://aaramirez.github.io/proteccion-de-datos/temario.html) trata esas reglas en general.

## Al revés: CoA-Request y Disconnect-Request

Volvamos a la laptop infectada. Irene ya sabe por la contabilidad que está en el puerto 14 de `SW-SEDE-3`, con la cuenta de un analista de finanzas, desde las 8:51. Ahora tiene que actuar, y RADIUS clásico no tiene cómo: el servidor solo habla cuando le preguntan, y el switch no va a preguntar nada hasta que la laptop se desconecte.

Lo resolvió la **[RFC 5176](https://www.rfc-editor.org/rfc/rfc5176)**, de 2008, que reemplazó a la [RFC 3576](https://www.rfc-editor.org/rfc/rfc3576) de 2003: **autorización dinámica** (*dynamic authorization*). Con ella, la conversación se invierte. El sistema que decide le habla al NAS sin que el NAS haya preguntado, y el NAS escucha. Para no confundir los papeles, la norma les pone nombres nuevos:

- El **DAC** (*Dynamic Authorization Client*, cliente de autorización dinámica) es el que manda la orden. En la sede, `aaa-1` o `aaa-2`, o una plataforma de control de acceso que habla con ellos.
- El **DAS** (*Dynamic Authorization Server*, servidor de autorización dinámica) es el NAS que la recibe: el switch, el punto de acceso o el concentrador de la VPN. Escucha en el puerto **3799** de UDP, que la **IANA** (*Internet Assigned Numbers Authority*, autoridad de números asignados de Internet) registró como `radius-dynauth`. Algunos fabricantes usan por omisión otro puerto, como el 1700, y hay que configurarlo igual en los dos lados.

Hay dos órdenes, cada una con su par de respuestas:

| Código | Mensaje | Qué dice |
|---|---|---|
| 43 | **CoA-Request** (*Change of Authorization*, cambio de autorización) | «A esta sesión, cámbiale esto» |
| 44 | CoA-ACK (confirmación) | «Hecho» |
| 45 | CoA-NAK (rechazo) | «No pude», con un `Error-Cause` |
| 40 | **Disconnect-Request** (pedido de desconexión) | «Cierra esta sesión» |
| 41 | Disconnect-ACK | «Cerrada» |
| 42 | Disconnect-NAK | «No pude cerrarla», con un `Error-Cause` |

Un CoA-Request lleva dos clases de atributos. Unos **identifican** la sesión: `Acct-Session-Id` (el más seguro, porque es único en ese NAS), `Calling-Station-Id` (la MAC), `NAS-Port-Id`, `User-Name` o `Framed-IP-Address`. Los otros dicen **qué cambiar**, y son los mismos que vendrían en un Access-Accept: un filtro (`Filter-Id`), un tiempo (`Session-Timeout`) o un atributo del fabricante. La norma pone dos reglas duras: el cambio es **todo o nada** (si el NAS no puede hacer una parte, no hace ninguna y contesta NAK) y un atributo que el NAS no entiende no se ignora, produce un NAK.

La seguridad del mensaje es la misma de RADIUS: el autenticador de 16 bytes se calcula con el **secreto compartido** (*shared secret*) de ese par y MD5, como en un Accounting-Request (el capítulo [El secreto compartido](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html) lo abre por dentro). Un CoA firmado con otro secreto se descarta en silencio. Y como un CoA grabado y repetido más tarde podría volver a cortar a alguien, la RFC recomienda agregar **`Event-Timestamp`** y que el NAS descarte los pedidos fuera de una ventana de tiempo, que la norma sugiere de 300 segundos. Otra razón para tener la hora sincronizada en toda la red.

*Diagrama: **Tres órdenes a una sesión abierta.** Tres participantes: `aaa-1` como cliente de autorización dinámica, `SW-SEDE-3` como servidor de autorización dinámica (puerto 3799) y la laptop del puerto 14; el tiempo corre hacia abajo. Arriba, un CoA directo: ① CoA-Request con `Acct-Session-Id` y `Filter-Id = "cuarentena"`; el switch aplica el filtro sin tocar la laptop y ② contesta CoA-ACK. En el medio, la reautenticación: ③ CoA-Request con `Service-Type = Authorize-Only` y `State`; ④ el switch contesta un CoA-NAK con `Error-Cause = 507` (no es un error: avisa que va a preguntar); ⑤ manda un Access-Request y ⑥ recibe un Access-Accept con la VLAN 999. Abajo, la desconexión: ⑦ Disconnect-Request; ⑧ el switch cierra la sesión y contesta Disconnect-ACK; ⑨ manda el Stop de contabilidad con `Acct-Terminate-Cause = Admin-Reset`. A la derecha, lo que nota la laptop en cada caso: nada, un corte de segundos, un corte y una autenticación nueva.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html#06-diagrama-4))

¿Quién puede mandar un CoA? Muy pocos, porque es la orden más poderosa del sistema. En la sede, cada switch, punto de acceso y concentrador tiene una lista de clientes de autorización dinámica con solo dos direcciones, `10.10.40.11` y `10.10.40.12`, las de `aaa-1` y `aaa-2`, cada una con su secreto. Un CoA desde cualquier otra máquina se descarta aunque traiga un secreto válido.

## Usos generales del CoA: reautenticar, cuarentena y despedidos

En la sede, el CoA aparece en tres situaciones. Todas tienen la misma forma: algo cambió **después** de que el usuario entró, y no se puede esperar a que se vaya.

**Mover a cuarentena.** El caso de Irene. Hay tres maneras de hacerlo, y lo que vive el usuario es distinto en cada una:

1. **Un filtro en caliente.** Un CoA con `Filter-Id = "cuarentena"`, el nombre de una lista de reglas que ya existe en el switch. La laptop sigue conectada, con la misma dirección y en la misma VLAN 110, pero solo puede llegar al servidor de actualizaciones del antivirus y a los servidores de nombres. Es lo más rápido y lo menos visible; exige que el switch sepa cambiar filtros en caliente.
2. **Reautenticar el puerto.** Un CoA con `Service-Type = Authorize-Only` (solo autorizar) le pide al switch que vuelva a preguntar. El switch contesta un NAK con el código 507 (*Request Initiated*, pedido iniciado), que en este caso no es un error, y manda un Access-Request nuevo. Si en `aaa-1` la laptop ya figura en cuarentena, la respuesta trae la **VLAN** (*Virtual LAN*, red local virtual) 999, aislada del resto. Cambiar de VLAN obliga a la laptop a pedir otra dirección, y muchos switches cortan el enlace un par de segundos para forzarla.
3. **Desconectar.** Un Disconnect-Request cierra la sesión. La laptop vuelve a autenticarse sola en segundos, y entra a donde diga la política en ese momento.

En los tres casos hay una trampa de orden, la misma que el curso «BNG» cuenta para los planes de los clientes: **primero se cambia la política en el servidor y después se manda la orden.** Si Irene manda un Disconnect sin marcar antes la laptop en `aaa-1`, la laptop vuelve a autenticarse y entra otra vez a la VLAN 110 como si nada. La orden funcionó; el resultado, no.

**Cerrar la sesión de un empleado que se fue.** Lunes, 9:00: recursos humanos avisa que un vendedor dejó la empresa esa mañana. Graciela deshabilita su cuenta en el directorio, pero el teléfono del vendedor sigue en el Wi-Fi de la sede y su laptop, en la VPN desde un café: las sesiones abiertas no preguntan de nuevo hasta que se cierran o vence su `Session-Timeout`, que puede ser de horas. La baja completa son dos pasos: deshabilitar la cuenta y mandar un Disconnect a cada sesión viva de esa persona, que se encuentran en la tabla que arma la contabilidad. Sin contabilidad, no se sabe a qué NAS mandarlos.

**Reautenticar después de un cambio de política.** Graciela mueve a una persona del grupo de ventas al del NOC en el directorio. La VLAN nueva le llegaría recién en su próxima conexión; un CoA de solo autorizar se la da ahora, sin pedirle que se desconecte.

Las plataformas de **NAC** (*Network Access Control*, control de acceso a la red) automatizan esto: reciben la alarma, cambian la política y mandan el CoA. PacketFence, de código abierto, es un ejemplo del mercado; el capítulo [802.1X](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html) las ubica en la puerta del switch.

Prueba las tres maneras con la laptop de finanzas, y prueba también el error de orden.

> **Laboratorio interactivo: Cuarentena en caliente**
>
> Un equipo de la sede aparece infectado. Elige si la política de `aaa-1` ya lo marca en cuarentena, qué sabe hacer el switch y qué orden mandas: un CoA con filtro, un CoA de reautenticación o un Disconnect. Mira los mensajes que viajan, lo que vive el usuario segundo a segundo y dónde termina la laptop.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html#06-lab-2

### Práctica (en la terminal): Cuenta una sesión y córtala desde el servidor de ejemplo

Vas a usar el proyecto de ejemplo del curso, `aaa-ejemplo` (se descarga de [aaa-ejemplo.zip](https://aaramirez.github.io/radius-y-aaa/aaa-ejemplo.zip); instálalo como dice su `README.md`, con su entorno virtual). Usarás tres terminales, cada una con el entorno activado: en la primera corre `aaa-1`, el servidor RADIUS mínimo; en la segunda, un switch simulado (`SW-SEDE-1`) que conecta a Graciela, manda su contabilidad y escucha órdenes en el puerto 3799; en la tercera, el cliente de línea de comandos manda las órdenes. Todo corre en `127.0.0.1` y las claves y secretos son de laboratorio.

```
# Windows (PowerShell)
cd aaa-ejemplo
.\.venv\Scripts\Activate.ps1
python -m radius.servidor --detalle
python -m radius.nas_simulado --nas SW-SEDE-1 --usuario graciela:graciela-lab-2026 --interim 5 --duracion 120
python -m radius.radclient coa --nas SW-SEDE-1 --sesion SW1-000001 --filtro cuarentena
python -m radius.radclient coa --nas SW-SEDE-1 --sesion SW1-000001 --vlan 4000
python -m radius.radclient coa --nas SW-SEDE-1 --sesion SW1-999999 --filtro cuarentena
python -m radius.radclient disconnect --nas SW-SEDE-1 --sesion SW1-000001
python -m radius.nas_simulado --nas SW-SEDE-1 --usuario graciela:graciela-lab-2026 --usuario andres:andres-lab-2026 --interim 5 --reiniciar-a 20

# macOS y Linux
cd aaa-ejemplo
source .venv/bin/activate
python -m radius.servidor --detalle
python -m radius.nas_simulado --nas SW-SEDE-1 --usuario graciela:graciela-lab-2026 --interim 5 --duracion 120
python -m radius.radclient coa --nas SW-SEDE-1 --sesion SW1-000001 --filtro cuarentena
python -m radius.radclient coa --nas SW-SEDE-1 --sesion SW1-000001 --vlan 4000
python -m radius.radclient coa --nas SW-SEDE-1 --sesion SW1-999999 --filtro cuarentena
python -m radius.radclient disconnect --nas SW-SEDE-1 --sesion SW1-000001
python -m radius.nas_simulado --nas SW-SEDE-1 --usuario graciela:graciela-lab-2026 --usuario andres:andres-lab-2026 --interim 5 --reiniciar-a 20
```

1. Arranca el servidor en la primera terminal y el switch simulado en la segunda. En la primera verás el Access-Accept con `Acct-Interim-Interval` y `Class`, el Start de la sesión `SW1-000001` y un Interim-Update cada cinco segundos con sus contadores.
2. En la tercera, manda los tres CoA y después el Disconnect, uno por uno, y lee la respuesta de cada uno y lo que dice el switch en la segunda terminal.
3. Cuando el switch termine, córrelo otra vez con la última línea, que conecta a dos personas y corta su energía a los 20 segundos. Mira en la primera terminal qué llega en lugar de los Stop.
4. Al terminar, detén el servidor con Ctrl+C. La carpeta `cap06/` del proyecto tiene la solución de la práctica.

**Qué observar:** el primer CoA vuelve con un ACK y el switch dice que la sesión sigue abierta con el filtro `cuarentena`: el usuario no se desconecta. El segundo vuelve con un NAK `Invalid-Attribute-Value` (407), porque la VLAN 4000 no existe en ese switch, y el tercero con `Session-Context-Not-Found` (503), porque esa sesión no existe. El Disconnect vuelve con un ACK y en el servidor aparece el Stop con la causa 6, `Admin-Reset`. En el reinicio no llega ningún Stop: llega un Accounting-On, y las dos sesiones quedan para que el servidor las cierre.

## ACK, NAK y Error-Cause: cuando el equipo no puede cumplir

Un NAK sin motivo no sirve para decidir. Por eso la [RFC 5176](https://www.rfc-editor.org/rfc/rfc5176) definió el atributo **`Error-Cause`** (número 101), que el NAS pone en sus rechazos y, en un caso, en una confirmación. Los códigos se agrupan por centenas: los **2xx** son avisos que no impiden la operación, los **4xx** dicen que el pedido tiene un problema y los **5xx**, que el problema está del lado del NAS o del camino.

| Código | Nombre en la norma | Qué quiere decir | Qué hace quien mandó la orden |
|---|---|---|---|
| 201 | *Residual Session Context Removed* | Solo en un Disconnect-ACK: la sesión ya no estaba, pero quedaban restos y se borraron | Nada: es un «hecho» con nota |
| 202 | *Invalid EAP Packet (Ignored)* | Venía un paquete EAP que el NAS no pudo usar | Revisar el pedido |
| 401 | *Unsupported Attribute* | El NAS no sabe cambiar ese atributo en caliente | Pasar a reautenticar o desconectar |
| 402 | *Missing Attribute* | Falta un atributo necesario, por ejemplo el que identifica la sesión o el `State` | Error del programa: corregir, no reintentar |
| 403 | *NAS Identification Mismatch* | El pedido dice ser para otro NAS | Buscar de nuevo dónde está la sesión |
| 404 | *Invalid Request* | El pedido está mal armado | Error del programa |
| 405 | *Unsupported Service* | El NAS no admite ese `Service-Type`, por ejemplo `Authorize-Only` | Usar otra orden |
| 406 | *Unsupported Extension* | El NAS no implementa esa extensión | Configuración |
| 407 | *Invalid Attribute Value* | El valor no sirve, por ejemplo un filtro que no existe en ese switch | Revisar la configuración del NAS |
| 501 | *Administratively Prohibited* | El NAS tiene prohibido atender ese pedido | Configuración |
| 502 | *Request Not Routable (Proxy)* | Un proxy no supo a qué NAS mandarlo | Revisar el proxy |
| 503 | *Session Context Not Found* | No hay ninguna sesión con esos datos | Nada que cortar: la sesión ya terminó o está en otro NAS |
| 504 | *Session Context Not Removable* | La sesión no se puede cerrar | Alarma |
| 505 | *Other Proxy Processing Error* | Otro error en un proxy | Reintentar más tarde |
| 506 | *Resources Unavailable* | El NAS está ocupado | Reintentar con una espera que crece |
| 507 | *Request Initiated* | Respuesta a `Authorize-Only`: el NAS va a preguntar él | Esperar su Access-Request |
| 508 | *Multiple Session Selection Unsupported* | Los datos apuntan a varias sesiones y el NAS no cambia varias a la vez | Identificar mejor, por `Acct-Session-Id` |

No hace falta memorizarla, pero sí distinguir tres familias de respuesta, porque cada una lleva a un camino distinto. **Reintentar** tiene sentido con el 506 y con el silencio: si no llega ninguna respuesta, la RFC deja claro que retransmitir es responsabilidad de quien mandó la orden, no del NAS. **Cambiar de estrategia** corresponde al 401, al 405 y al 407: el NAS no puede hacer eso, y se pasa de un filtro a una reautenticación o a una desconexión. **No hacer nada y anotar** es la respuesta al 503: la sesión ya no existe, y cuando la persona vuelva a conectarse recibirá la política nueva en su Access-Accept.

El 503 es el que más aparece en la sede, y casi siempre delata una tabla de sesiones atrasada: un Stop que no llegó o un roaming. Una contabilidad sana es lo que hace que los CoA den en el blanco.

### Práctica (en la terminal): Compara los códigos de error de la primera y la segunda versión del CoA

FreeRADIUS guarda en archivos separados los atributos de la [RFC 3576](https://www.rfc-editor.org/rfc/rfc3576), la primera versión del CoA, y los que agregó la [RFC 5176](https://www.rfc-editor.org/rfc/rfc5176). Vas a leer los dos en tu pantalla.

```
# Windows (PowerShell)
curl.exe -s https://raw.githubusercontent.com/FreeRADIUS/freeradius-server/v3.2.x/share/dictionary.rfc3576 | Select-String "Error-Cause|Service-Type"
curl.exe -s https://raw.githubusercontent.com/FreeRADIUS/freeradius-server/v3.2.x/share/dictionary.rfc5176 | Select-String "Error-Cause"

# macOS y Linux
curl -s https://raw.githubusercontent.com/FreeRADIUS/freeradius-server/v3.2.x/share/dictionary.rfc3576 | grep -E "Error-Cause|Service-Type"
curl -s https://raw.githubusercontent.com/FreeRADIUS/freeradius-server/v3.2.x/share/dictionary.rfc5176 | grep "Error-Cause"
```

1. En la primera salida, ubica el número del atributo `Error-Cause` y el valor de `Service-Type` llamado `Authorize-Only`.
2. En la segunda, mira qué dos códigos agregó la versión de 2008.

**Qué observar:** `Error-Cause` es el atributo 101 y `Authorize-Only` es el valor 17 de `Service-Type`, el de la reautenticación. La [RFC 3576](https://www.rfc-editor.org/rfc/rfc3576) traía casi toda la tabla; la [RFC 5176](https://www.rfc-editor.org/rfc/rfc5176) sumó `Invalid-Attribute-Value` (407) y `Multiple-Session-Selection-Unsupported` (508), justo los dos que nacen de la experiencia: valores que el equipo no conoce y órdenes que apuntan a más de una sesión.

## El CoA en la banda ancha está en «BNG» y en «Automatizar el BNG»

Todo esto vale también para las casas de los clientes, con otro NAS: el **BNG** (*Broadband Network Gateway*, pasarela de red de banda ancha). Allí el CoA sube a Elena de 200 a 500 Mbps, suspende a quien no pagó y lo reconecta, y lo manda el servicio de órdenes que construye Ramiro. Cómo se ve desde el BNG está en [Cambiar en caliente](https://aaramirez.github.io/bng/06-cambiar-en-caliente.html) del curso «BNG»; cómo se arma, se manda y se reintenta desde un programa, con la decisión para cada `Error-Cause`, en [CoA desde el código](https://aaramirez.github.io/automatizacion-del-bng/07-coa-desde-el-codigo.html) de «Automatizar el BNG». Cambian la escala y el dueño, no el protocolo.

> **Un caso real.** Un operador FTTH de la región descubrió en una auditoría que cuentas de Wi-Fi corporativo de personas que ya no trabajaban allí seguían en la contabilidad semanas después de su baja. Las cuentas estaban deshabilitadas en el directorio; el problema eran sesiones largas de teléfonos que nunca volvían a autenticarse. La corrección tuvo tres partes: un `Session-Timeout` de ocho horas para el Wi-Fi de empleados, un paso automático en la baja que busca las sesiones vivas de la persona y les manda un Disconnect, y un informe diario que cruza la contabilidad con las bajas del día anterior.

> **En la práctica.** Cuando alguien reporta «me sacaron de la red», la contabilidad dice qué pasó antes de que nadie adivine. Busca el Stop de su sesión y lee `Acct-Terminate-Cause`. Un `Admin-Reset` quiere decir que la cortó una orden: busca en el registro del servidor qué Disconnect se mandó y por qué. Un `Session-Timeout` o un `Idle-Timeout`, que se cumplió un tiempo que puso el servidor. Un `Lost-Carrier`, que se fue la señal o el cable. Un `NAS-Reboot`, que se reinició el equipo de red, y entonces no es un reclamo, es un incidente.

Lo que te llevas: **RADIUS no es solo preguntar al entrar: anota lo que pasa durante la sesión y puede cambiarla sin esperar a que el usuario vuelva a conectarse.** La contabilidad es el libro que permite saber y la autorización dinámica es el teléfono que permite actuar; y las dos se necesitan, porque una orden solo da en el blanco si el libro dice dónde está la sesión.

### Pruébate

- **¿Qué diferencia hay entre un Interim-Update y un Stop?**
  Respuesta: Los dos llevan los contadores acumulados desde el Start; el intermedio dice que la sesión sigue y el Stop que terminó, con los totales finales y el motivo en `Acct-Terminate-Cause`.
- **¿Por qué el servidor no contesta un Accounting-Request si no pudo guardarlo?**
  Respuesta: Porque la [RFC 2866](https://www.rfc-editor.org/rfc/rfc2866) hace que la respuesta signifique «está escrito». Si no contesta, el NAS reintenta y el registro no se pierde.
- **Una laptop bajó 6 GB y el reporte dice 1,7 GB. ¿Qué atributo se olvidó?**
  Respuesta: `Acct-Output-Gigawords`: el contador de 32 bits dio una vuelta (4.294.967.296 bytes) y hay que sumar las vueltas al valor de `Acct-Output-Octets`.
- **Un punto de acceso se reinicia y manda un Accounting-On. ¿Qué hace el servidor?**
  Respuesta: Cierra todas las sesiones abiertas de ese NAS con el motivo `NAS-Reboot` y la hora del último aviso de cada una.
- **Irene manda un Disconnect a la laptop infectada y la laptop vuelve a entrar a la VLAN de empleados. ¿Qué faltó?**
  Respuesta: Cambiar primero la política en el servidor: la laptop se autenticó de nuevo y recibió lo que la política seguía diciendo.
- **¿Qué significa un CoA-NAK con `Error-Cause = 503` y qué conviene hacer?**
  Respuesta: Que el NAS no encontró ninguna sesión con esos datos: la sesión ya terminó o está en otro equipo. No se reintenta; se anota y la persona recibirá la política nueva al volver a conectarse.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué es el roaming rápido en Wi-Fi (802.11r) y cómo cambia la cantidad de sesiones de contabilidad que deja una persona que camina por el edificio?
   Pista: busca «802.11r fast BSS transition RADIUS accounting».
2. ¿Cómo se protege un CoA con IPsec, que la [RFC 5176](https://www.rfc-editor.org/rfc/rfc5176) recomienda, y por qué casi nadie lo usa en la práctica?
   Pista: busca «[RFC 5176](https://www.rfc-editor.org/rfc/rfc5176) IPsec dynamic authorization».
3. ¿Qué es la precisión de NTP en una red local y qué pasa con los registros cuando un equipo pierde su servidor de hora durante días?
   Pista: busca «NTP clock drift network devices».
4. ¿Qué es un sistema SIEM por dentro y cómo correlaciona registros de distintas fuentes por hora y por dirección?
   Pista: busca «SIEM correlation rules».
5. ¿Cuánto tiempo exige la ley de tu país que un proveedor de Internet guarde los registros de quién tuvo cada dirección IP?
   Pista: busca «retención de datos de tráfico» y el nombre de tu país.

### Para saber más

- [RFC 2866: RADIUS Accounting (inglés)](https://www.rfc-editor.org/rfc/rfc2866) · norma
- [RFC 2869: RADIUS Extensions, con Interim-Update y los gigawords (inglés)](https://www.rfc-editor.org/rfc/rfc2869) · norma
- [RFC 5176: Dynamic Authorization Extensions to RADIUS (inglés)](https://www.rfc-editor.org/rfc/rfc5176) · norma
- [Cambiar en caliente, capítulo 6 del curso «BNG»](https://aaramirez.github.io/bng/06-cambiar-en-caliente.html) · lectura
- [Contabilidad y registros, capítulo 9 del curso «Automatizar el BNG»](https://aaramirez.github.io/automatizacion-del-bng/09-contabilidad-y-registros.html) · lectura

---

# Proxies, realms y RadSec: RADIUS entre organizaciones

*Un técnico de la contratista entra a la VPN de Fibra Ejemplo con la cuenta de su propia empresa, y nadie en Fibra Ejemplo conoce su clave. El pedido viaja por servidores de dos organizaciones y vuelve con un sí. Este capítulo abre ese viaje: el dominio que decide la ruta, los proxies que la recorren, cómo se nota que un servidor se cayó y cómo se protege el tramo que cruza Internet.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html.

Lunes, 7:10. Hugo, técnico de Cuadrillas del Valle, la contratista que instala para Fibra Ejemplo en Las Acacias, abre la VPN desde su portátil antes de salir a la primera orden del día. En el usuario no escribe una cuenta de Fibra Ejemplo, porque no la tiene: escribe `hugo@cuadrillasdelvalle.example` y la clave de su empresa. Dos segundos después está adentro, con acceso solo a lo que necesita un técnico de la contratista.

Nadie en Fibra Ejemplo conoce la clave de Hugo, ni debería conocerla. Cuando Hugo deja la contratista, la contratista da de baja su cuenta y Hugo pierde el acceso a la VPN de Fibra Ejemplo en el mismo minuto, sin que Irene, la responsable de seguridad y dueña del sistema AAA corporativo, tenga que enterarse. Eso es posible porque el pedido de la VPN no se responde en Fibra Ejemplo: se reenvía al servidor de la contratista, que es quien sabe si Hugo es Hugo.

Este capítulo cuenta ese reenvío: qué parte del nombre decide adónde va el pedido, qué hace cada servidor que lo pasa, cómo se nota que uno del camino se cayó y cómo se protege el tramo que cruza redes ajenas.

## La analogía del correo: el apellido después de la arroba

> **Imagínalo así.** Piensa en el correo interno de una empresa grande con oficinas en varias ciudades. Una carta dice «Hugo, oficina de Cuadrillas del Valle». La recepción de la sede no conoce a Hugo ni tiene por qué: mira solo lo que va después de la coma, la oficina, y la pone en la valija que va hacia allá. En la oficina de destino sí lo conocen y le entregan la carta. La respuesta vuelve por la misma cadena de valijas, en sentido contrario. Y cada valija va cerrada con un candado distinto, que solo tienen las dos oficinas que la intercambian.

En RADIUS, la carta es el **Access-Request** (pedido de acceso), la recepción es un **proxy RADIUS** (*RADIUS proxy*), un servidor que no decide sino que reenvía, y la oficina de destino es el **servidor de casa** (*home server*), el que guarda la cuenta. Lo que va después de la arroba se llama **realm** (dominio de autenticación). Y el candado de cada valija es el **secreto compartido** (*shared secret*) de cada tramo, que el capítulo [El secreto compartido](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html) abrió por dentro.

En una conversación AAA sin proxies hay tres actores: el usuario, el **NAS** (*Network Access Server*, servidor de acceso a la red), que es el equipo que controla la puerta (aquí, el concentrador `VPN-1`), y el servidor. Con proxies aparecen eslabones en el medio, y cada uno es cliente del siguiente y servidor del anterior.

## El NAI: `usuario@dominio`

El nombre que escribe Hugo tiene una forma con nombre propio: **NAI** (*Network Access Identifier*, identificador de acceso a la red). La norma vigente es la **[RFC 7542](https://www.rfc-editor.org/rfc/rfc7542)**, de 2015, y su regla central es corta: un NAI es una parte de usuario, una arroba y un realm, como `hugo@cuadrillasdelvalle.example`. El realm tiene la forma de un nombre de dominio de Internet, y conviene que lo sea de verdad: así cada organización usa el suyo y no hay dos iguales en el mundo.

Algunas reglas de la RFC que se notan en la operación:

- **Los proxies miran solo el realm.** La parte del usuario es asunto del servidor de casa; en el camino puede ir vacía o anónima, como `@cuadrillasdelvalle.example` o `anonymous@cuadrillasdelvalle.example`, y el pedido llega igual. El capítulo [EAP](https://aaramirez.github.io/radius-y-aaa/08-eap.html) usa esa idea para esconder el nombre real.
- **El nombre no se cambia en el camino.** Los nodos intermedios buscan el realm en su tabla tal como llega y reenvían el identificador sin modificarlo. Es el servidor de casa el que, si quiere, le quita el realm para buscar a `hugo` en su directorio.
- **Mayúsculas y minúsculas.** Con realms solo en ASCII, la mayoría de los servidores compara sin distinguir mayúsculas, y la RFC lo admite porque funciona en la práctica. Con letras fuera del ASCII, la comparación puede fallar.
- **Hasta 253 bytes.** Es el máximo que cabe en un atributo `User-Name` de RADIUS.
- **Nada de rutas escritas en el nombre.** Antes se usaban nombres «decorados» como `cuadrillas!hugo@socio.example`, que dictaban por qué servidores pasar. La [RFC 7542](https://www.rfc-editor.org/rfc/rfc7542) los desaconseja: una ruta escrita a mano en el nombre se rompe en cuanto un servidor cambia.

### La tabla de realms

Cada servidor que reenvía tiene una **tabla de realms**: a la izquierda el realm, a la derecha qué hacer con él. En `aaa-1` y `aaa-2`, los servidores AAA de la sede (`10.10.40.11` y `10.10.40.12`), la tabla de Fibra Ejemplo se ve así:

| Realm | Qué hace `aaa-1` | Quién responde |
|---|---|---|
| `fibraejemplo.example` | Lo atiende él mismo | `aaa-1`, contra el directorio que administra Graciela |
| *(sin realm)*, como `graciela` | Lo atiende él mismo, como si fuera `fibraejemplo.example` | `aaa-1` |
| `cuadrillasdelvalle.example` | Lo reenvía a `proxy-1` o `proxy-2`, que lo llevan a la contratista | El servidor de Cuadrillas del Valle |
| `movilsocio.example` | Lo reenvía a los proxies, que lo llevan al operador de la red móvil | El operador móvil con el que Fibra Ejemplo tiene el acuerdo |
| cualquier otro (`DEFAULT`) | Lo rechaza en el acto | `aaa-1`, con un Access-Reject |

Las dos últimas filas son decisiones de política. La fila sin realm existe porque los empleados escriben solo su nombre corto. La fila `DEFAULT` dice qué pasa con un realm que nadie conoce: en la sede se rechaza enseguida, para no mandar a Internet pedidos con nombres mal escritos. En los puntos de Wi-Fi públicos de las plazas, la misma fila apunta a una **federación** (*federation*), una red de proxies entre organizaciones que se aceptan mutuamente, como eduroam u OpenRoaming; cómo funcionan es el tema de [Federaciones](https://aaramirez.github.io/radius-y-aaa/11-federaciones.html).

*Diagrama: **Las rutas de RADIUS de Fibra Ejemplo.** Tres franjas de izquierda a derecha: la sede, el borde de Fibra Ejemplo e Internet. En la sede, los equipos que preguntan (`VPN-1`, `VPN-2`, los switches `SW-SEDE-1` a `8` y los puntos de acceso) le hablan por UDP a `aaa-1` y `aaa-2`, dentro de la red de gestión `10.10.0.0/16`. Esos dos atienden `fibraejemplo.example` contra el directorio y mandan lo ajeno a `proxy-1` y `proxy-2`, en el borde, con direcciones públicas de documentación. Desde el borde salen tres caminos por Internet, todos por RadSec: a Cuadrillas del Valle, al operador móvil socio y a la federación del Wi-Fi público. Las líneas finas son UDP dentro de la red propia; las gruesas, TLS por redes ajenas.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html#07-diagrama-1))

## El proxy por dentro

Sigamos el pedido de Hugo por cada eslabón. `VPN-1` arma un Access-Request con `User-Name = hugo@cuadrillasdelvalle.example`, la clave ocultada con su secreto `lab-secreto-vpn-1` (es de laboratorio) y lo manda a `aaa-1`. Desde ahí, cada servidor que reenvía hace cinco cosas.

**1. Busca el realm y elige el siguiente salto.** `aaa-1` ve `cuadrillasdelvalle.example` en su tabla y elige `proxy-1`. `proxy-1` lo busca en la suya y encuentra el servidor de la contratista.

**2. Arma un pedido nuevo.** El proxy no reenvía los mismos bytes. Arma otro paquete con su propio **identificador** (*Identifier*), el número de un byte que empareja pedido y respuesta, y su propio **autenticador de pedido** (*Request Authenticator*), los 16 bytes al azar del capítulo [El paquete RADIUS](https://aaramirez.github.io/radius-y-aaa/03-el-paquete-radius.html). Recuerda el par «pedido que me llegó, pedido que mandé» para poder devolver la respuesta.

**3. Vuelve a cerrar lo que iba cerrado.** El `User-Password` viaja ocultado con el secreto del tramo. El proxy lo destapa con el secreto que comparte con quien se lo mandó y lo vuelve a tapar con el del tramo siguiente. Lo mismo pasa con `Message-Authenticator`, la firma del paquete entero, que se recalcula en cada salto. La consecuencia es incómoda: **cada proxy del camino ve la clave en claro**. Por eso, entre organizaciones, la clave no debería viajar en PAP sino dentro de un túnel de EAP que solo abren el usuario y su servidor de casa ([EAP](https://aaramirez.github.io/radius-y-aaa/08-eap.html) y [Métodos con túnel](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html)).

**4. Agrega un `Proxy-State`.** Es el atributo 33 de la **[RFC 2865](https://www.rfc-editor.org/rfc/rfc2865)**: un dato opaco que el proxy pone al final del pedido, por ejemplo un número de turno propio. El servidor de casa no lo entiende ni le hace falta: lo copia, sin tocarlo, en su respuesta. Cuando la respuesta vuelve, el proxy reconoce su `Proxy-State`, lo quita y sabe a qué pedido original corresponde. Si en el camino hay dos proxies, el pedido llega al servidor de casa con dos `Proxy-State`, uno de cada uno, y cada uno quita el suyo al volver.

**5. Reescribe lo que su política diga.** Un proxy puede agregar atributos (por ejemplo, el nombre de quien opera la red, que se ve en [Federaciones](https://aaramirez.github.io/radius-y-aaa/11-federaciones.html)), quitar los que no deben salir de la casa y, a la vuelta, filtrar los atributos de autorización que llegan de afuera. Esto último importa: Fibra Ejemplo no deja que el servidor de la contratista decida en qué red de la VPN entra Hugo. Sus proxies quitan de la respuesta cualquier `Filter-Id` o atributo de túnel que venga de afuera, y `aaa-1` agrega los suyos, los de un técnico externo, como en [Autorizar con atributos](https://aaramirez.github.io/radius-y-aaa/04-autorizar-con-atributos.html).

La respuesta vuelve **por el mismo camino**, al revés: del servidor de la contratista a `proxy-1`, de `proxy-1` a `aaa-1` y de `aaa-1` a `VPN-1`, cada tramo con su secreto y su autenticador recalculado. Nadie puede saltarse un eslabón: `VPN-1` solo confía en respuestas firmadas por `aaa-1`, y `aaa-1` solo en las de sus proxies.

*Diagrama: **El pedido de Hugo a través de dos proxies.** Cuatro participantes: `VPN-1`, `aaa-1`, `proxy-1` y el servidor de Cuadrillas del Valle; el tiempo corre hacia abajo. ① `VPN-1` manda el Access-Request con identificador 17 y la clave ocultada con su secreto. ② `aaa-1` busca el realm, arma un pedido nuevo con identificador 203, vuelve a ocultar la clave con el secreto del tramo siguiente y agrega `Proxy-State = a1-5511`. ③ `proxy-1` hace lo mismo hacia la contratista, por RadSec, y agrega un segundo `Proxy-State = p1-0042`. ④ El servidor de la contratista verifica la clave y contesta Access-Accept copiando los dos `Proxy-State`. ⑤ `proxy-1` quita el suyo y filtra la autorización externa. ⑥ `aaa-1` quita el suyo, agrega la autorización de técnico externo y contesta a `VPN-1` con el identificador 17 original. A la derecha, el tramo y el secreto de cada salto.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html#07-diagrama-2))

Pruébalo con usuarios y tablas distintas. Fíjate en el que escribe mal su realm y en el que no escribe ninguno.

> **Laboratorio interactivo: Enruta el pedido**
>
> Elige un usuario o escribe uno, y decide qué filas de la tabla de realms están activas en `aaa-1`. Mira por qué servidores pasa el pedido, qué `Proxy-State` se agregan en cada salto y dónde termina el que no tiene dueño.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html#07-lab-1

### El `Proxy-State` y Blast-RADIUS

El `Proxy-State` tiene una propiedad que lo volvió famoso en 2024: el servidor lo devuelve tal cual, sin mirarlo. El ataque **Blast-RADIUS** usó justo eso: el atacante mete en el pedido un `Proxy-State` con bytes elegidos por él, el servidor los copia en la respuesta y esos bytes le sirven para fabricar una colisión de MD5. El capítulo [El secreto compartido](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html) cuenta el ataque completo. Aquí basta con la consecuencia para los proxies: los servidores corregidos exigen `Message-Authenticator` y, como FreeRADIUS con su opción `limit_proxy_state`, desconfían de un pedido que trae `Proxy-State` sin firma desde un equipo que no es un proxy.

## Servidores caídos: reintentos, *failover* y Status-Server

Un proxy depende de servidores que no controla. Si el servidor de la contratista se cae a las 7:00, cuando todos los técnicos abren la VPN, el problema no es solo de la contratista: `proxy-1` sigue mandándole pedidos, los pedidos no vuelven, `VPN-1` reintenta, y los técnicos ven una VPN que «piensa» y no entra.

RADIUS viaja por **UDP** (*User Datagram Protocol*, protocolo de datagramas de usuario), que no avisa cuando el otro lado no está. Quien pregunta solo se entera por el silencio: manda, espera unos segundos, reintenta y, después de varios intentos sin respuesta, da al servidor por caído y pasa al siguiente. Eso es el **failover** (paso al respaldo). El curso [Automatizar el BNG](https://aaramirez.github.io/automatizacion-del-bng/13-cuando-vuelve-la-luz.html) lo cuenta desde el BNG. En un proxy hay dos complicaciones más:

- **Un silencio no prueba que el servidor esté caído.** Puede estar vivo pero esperando a otro servidor más adelante en la cadena, o a un directorio lento. Si el proxy lo marca como caído por cada pedido lento, salta de un servidor a otro sin motivo.
- **Volver a probar cuesta pedidos reales.** Sin otra herramienta, la única forma de saber si un servidor caído volvió es mandarle un pedido de un usuario de verdad y ver si contesta. Si no volvió, ese usuario espera otra vez.

### Status-Server: «¿estás vivo?»

La solución es una pregunta que no es de ningún usuario: el **Status-Server**, código 12 de RADIUS, cuyas reglas de uso fija la **[RFC 5997](https://www.rfc-editor.org/rfc/rfc5997)**. El proxy le manda al servidor un paquete corto que solo pregunta «¿estás vivo?», y el servidor, si lo está, contesta con un Access-Accept en el puerto de autenticación (1812) o con un Accounting-Response en el de contabilidad (1813). Tres reglas de la RFC lo hacen confiable:

- **Lleva siempre `Message-Authenticator`.** Sin firma, cualquiera podría falsificar la respuesta y hacer creer que un servidor caído está vivo.
- **No se reenvía.** Un proxy que recibe un Status-Server contesta por sí mismo; nunca lo pasa al siguiente. Así cada pregunta mide un solo tramo.
- **No se repite igual.** Un Status-Server sin respuesta no se retransmite: se manda uno nuevo, con otro identificador.

Con Status-Server, el proxy combina dos señales. Cuando un pedido real no vuelve a tiempo, el servidor pasa a «dudoso» (FreeRADIUS lo llama *zombie*) y los pedidos nuevos van al otro. Mientras está dudoso, el proxy le manda Status-Server cada pocos segundos; si no contesta varios seguidos, lo marca como caído, y cuando vuelve a contestar, le devuelve su parte de la carga. Ningún usuario se usa como sonda. La norma pide que venga apagado por omisión, así que hay que encenderlo en cada proxy y en cada servidor.

*Diagrama: **Status-Server entre `proxy-1` y los dos servidores de la contratista.** Tres participantes: `proxy-1`, el servidor A y el servidor B de Cuadrillas del Valle; el tiempo corre hacia abajo. ① Los pedidos de los técnicos se reparten entre A y B. ② A se cae: un pedido real queda sin respuesta. ③ `proxy-1` marca a A como dudoso y manda los pedidos nuevos a B. ④ Le manda Status-Server a A cada pocos segundos, sin respuesta, y lo marca como caído. ⑤ A vuelve y contesta un Status-Server con Access-Accept. ⑥ `proxy-1` le devuelve su parte de los pedidos. A la derecha, cuántos pedidos de usuarios se pierden en cada fase: solo los que estaban en camino a A cuando cayó.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html#07-diagrama-3))

Compáralo con y sin Status-Server. Fíjate en lo que pasa sin él cuando el servidor caído tarda en volver.

> **Laboratorio interactivo: Se cae un servidor**
>
> El servidor A de la contratista se cae a los 10 segundos. Elige la carga, enciende o apaga Status-Server, mueve cada cuánto se manda y cuánto espera el proxy una respuesta, y decide cuándo vuelve A. Mira en la línea de tiempo cuántos pedidos de técnicos quedan sin respuesta y cuándo vuelve A a recibir carga.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html#07-lab-2

### Práctica (en la terminal): Un proxy por realm en tu computadora

Vas a levantar en tu propia computadora el proxy por realm del proyecto del curso (`proxy-1`), los dos servidores de la casa (`aaa-1` y `aaa-2`) y el servidor de otra organización con la que hay un acuerdo directo, que en el proyecto es `universidad.example` y ocupa el lugar que en este capítulo tiene la contratista. Después vas a mandar pedidos con el cliente de línea de comandos. Todo escucha en `127.0.0.1` y las claves son de laboratorio. Necesitas el proyecto `aaa-ejemplo` descargado de [su página](https://aaramirez.github.io/radius-y-aaa/aaa-ejemplo.zip) e instalado con su entorno virtual, como dice su `README.md`. Abre una terminal para cada servidor y otra para el cliente, todas en la carpeta del proyecto y con el entorno activado.

```
python -m radius.servidor
python -m radius.servidor --nombre aaa-2 --puerto 1822 --puerto-acct 1823
python -m radius.servidor --datos radius/datos/universidad.toml --nombre radius-universidad --puerto 1832 --puerto-acct 1833
python -m radius.proxy
```

En la terminal del cliente:

```
python -m radius.radclient auth estudiante-01@universidad.example estudiante-lab-2026 --servidor 127.0.0.1:1912
python -m radius.radclient auth estudiante-01@UNIVERSIDAD.example estudiante-lab-2026 --servidor 127.0.0.1:1912
python -m radius.radclient auth hugo@desconocido.example clave-de-laboratorio --servidor 127.0.0.1:1912
python -m radius.radclient auth graciela@fibraejemplo.example graciela-lab-2026 --servidor 127.0.0.1:1912
python -m radius.radclient status --servidor 127.0.0.1:1912
```

1. Abre `radius/datos/realms.toml` y busca la tabla de realms: qué servidores atienden `fibraejemplo.example`, adónde se reenvía `universidad.example` y qué pasa con un realm que no está.
2. Manda los dos primeros pedidos y mira, en la terminal del proxy, a qué servidor fue cada uno. El segundo lleva el realm en mayúsculas.
3. Manda el tercero, con un realm sin dueño, y el cuarto, de la casa.
4. Detén `aaa-1` con Ctrl+C, espera unos segundos mirando la terminal del proxy y manda otra vez el pedido de Graciela. Termina con el Status-Server al proxy.

**Qué observar:** el proxy no decide: reenvía según el realm y devuelve la respuesta al cliente. El realm en mayúsculas llega igual a `radius-universidad`, porque el proxy compara sin distinguirlas; el que no está en la tabla se rechaza en el propio proxy, sin salir. Como el proxy manda Status-Server cada dos segundos a cada servidor, en su terminal verás aparecer «aaa-1 MARCADO CAÍDO» poco después de detenerlo, y el siguiente pedido de Graciela va directo a `aaa-2`, sin perder ninguno. El Status-Server del final lo contesta el propio proxy: dice que `proxy-1` está vivo, no los servidores de detrás.

## RadSec: RADIUS dentro de TLS

Hasta aquí, cada tramo es RADIUS sobre UDP con un secreto compartido. Dentro de la red de gestión de Fibra Ejemplo eso es aceptable, con la firma exigida y secretos fuertes, como acordaron Noelia y Ramiro para los BNG en [Automatizar el BNG](https://aaramirez.github.io/automatizacion-del-bng/14-seguridad.html). Pero el tramo entre `proxy-1` y la contratista cruza Internet, y por Internet RADIUS sobre UDP tiene tres problemas que el capítulo [El secreto compartido](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html) ya mostró: los atributos viajan a la vista (el nombre, la dirección física del equipo, desde dónde se conecta), la protección depende de MD5 y de un secreto que se puede adivinar, y nada impide que alguien en el camino lea o intente cambiar los paquetes.

**RadSec** es el nombre corto de RADIUS dentro de **TLS** (*Transport Layer Security*, seguridad de la capa de transporte), el mismo cifrado de las páginas web con candado. Tiene dos variantes, las dos con la misma idea:

- **RADIUS sobre TLS** (**[RFC 6614](https://www.rfc-editor.org/rfc/rfc6614)**, de 2012): RADIUS viaja en una conexión **TCP** (*Transmission Control Protocol*, protocolo de control de transmisión) cifrada con TLS, en el puerto **TCP 2083**.
- **RADIUS sobre DTLS** (**[RFC 7360](https://www.rfc-editor.org/rfc/rfc7360)**, de 2014): **DTLS** (*Datagram Transport Layer Security*, TLS para datagramas) es la versión de TLS que funciona sobre UDP. Usa el puerto **UDP 2083** y conserva la forma de trabajo de RADIUS de siempre, con paquetes sueltos y reintentos; conviene a equipos que ya saben UDP y no quieren mantener conexiones.

Lo que cambia con RadSec:

- **Todo va cifrado.** Un espía en el camino ve dos direcciones, un puerto y paquetes cifrados de cierto tamaño. No ve nombres, ni direcciones físicas, ni contadores de contabilidad.
- **Certificados en lugar de secretos.** Cada punta presenta un **certificado** (*certificate*), una identidad firmada por una autoridad en la que la otra confía, y comprueba el de la otra: es TLS **mutuo** (*mutual TLS*). El secreto compartido de RADIUS no desaparece del paquete, porque el formato es el mismo, pero queda fijo en la palabra `radsec` y deja de proteger nada: la protección la da TLS. Cómo funcionan los certificados y la **PKI** (*Public Key Infrastructure*, infraestructura de clave pública) por dentro está en el curso de [Criptografía](https://aaramirez.github.io/criptografia/temario.html).
- **Una conexión, muchos pedidos.** Por la conexión TCP de RadSec viajan los pedidos de todos los técnicos, uno detrás de otro. TCP ya se encarga de reenviar lo que se pierde, así que el proxy no repite pedidos dentro de la misma conexión; para saber si la conexión sigue viva sin esperar a un usuario, se usa otra vez Status-Server.

Para equipos que no pueden cargar certificados, la **[RFC 9813](https://www.rfc-editor.org/rfc/rfc9813)**, de 2025, describe cómo usar TLS con **claves precompartidas** (*pre-shared keys*, PSK): una clave larga por equipo, configurada en las dos puntas, en lugar de certificados.

*Diagrama: **El tramo `proxy-1` – contratista, por RadSec.** Dos participantes: `proxy-1` y el servidor de Cuadrillas del Valle; el tiempo corre hacia abajo. En la apertura, la conexión TCP al puerto 2083 y el saludo TLS, donde las dos puntas se presentan y verifican sus certificados. Si un certificado no corresponde, la conexión se corta ahí y no viaja ningún RADIUS. Después, por la misma conexión cifrada, van varios Access-Request y sus respuestas, cada uno con su identificador, y un Status-Server de vez en cuando para comprobar que la conexión sigue viva. A la derecha, qué ve un espía en cada fase: el saludo, el tamaño de los paquetes y nada más.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html#07-diagrama-4))

### Cuándo vale la pena

RadSec cuesta: certificados que emitir, renovar y revocar, equipos que no siempre lo soportan y conexiones TCP que se comportan distinto en una tormenta de pedidos. La regla de Fibra Ejemplo es la misma que ya aplica a los BNG en [Automatizar el BNG](https://aaramirez.github.io/automatizacion-del-bng/14-seguridad.html): **dentro de la red de gestión propia, UDP con firma exigida y secretos fuertes; en cuanto RADIUS sale a una red ajena, RadSec.** Por eso en la figura del principio solo los tramos que salen de los proxies de borde van por TLS.

El IETF va más lejos. El borrador `draft-ietf-radext-radiusdtls-bis`, que reúne RadSec sobre TLS y sobre DTLS en una sola norma, fue aprobado como estándar y espera su publicación como RFC; las [RFC 6614](https://www.rfc-editor.org/rfc/rfc6614) y [7360](https://www.rfc-editor.org/rfc/rfc7360) eran experimentales. Y el borrador `draft-ietf-radext-deprecating-radius`, todavía en discusión en el grupo de trabajo a fines de 2026, propone que RADIUS sobre UDP y TCP sin cifrar no se use fuera de redes seguras. Mientras sigan siendo borradores, son el rumbo, no la norma; revisa su estado en el sitio del IETF antes de citarlos.

> **Laboratorio interactivo: UDP o TLS**
>
> Elige cómo viaja el pedido de Hugo entre `proxy-1` y la contratista: RADIUS sobre UDP con un secreto débil, con un secreto fuerte, RadSec o RADIUS/1.1. Mira el mismo paquete como lo manda el proxy y como lo ve un espía en una red pública, y prueba qué pasa si el espía cambia un byte.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html#07-lab-3

## Encontrar el servidor de otro dominio por DNS

Con una contratista y un socio móvil, la tabla de realms se escribe a mano. Con cientos de organizaciones, como en una federación, ya no se puede: cada una cambia de servidores cuando quiere. La **[RFC 7585](https://www.rfc-editor.org/rfc/rfc7585)**, de 2015, propone que cada organización publique en el **DNS** (*Domain Name System*, sistema de nombres de dominio) dónde están sus servidores RadSec, igual que publica dónde está su correo.

La búsqueda tiene tres pasos:

1. El proxy toma el realm del usuario y pide al DNS un registro **NAPTR** (*Naming Authority Pointer*, puntero de autoridad de nombres) de ese dominio. El registro dice qué servicio ofrece (por ejemplo `aaa+auth:radius.tls.tcp`, autenticación por RADIUS sobre TLS) y en qué nombre seguir buscando.
2. Con ese nombre pide un registro **SRV** (*service record*, registro de servicio), que da el nombre de los servidores, su puerto (2083) y su prioridad.
3. Pide las direcciones de esos servidores, abre la conexión TLS y comprueba que el certificado corresponde al realm.

El tercer paso es el importante: cualquiera puede publicar cualquier cosa en su DNS, así que lo que da confianza no es el registro sino el certificado, firmado por una autoridad que la federación reconoce. Las federaciones a veces usan etiquetas propias en lugar de `aaa+auth`: eduroam, por ejemplo, publica `x-eduroam:radius.tls`.

*Diagrama: **Del realm al servidor, en tres consultas.** De izquierda a derecha: el realm `cuadrillasdelvalle.example`; la consulta NAPTR, que devuelve el servicio `aaa+auth:radius.tls.tcp` y el nombre `_radsec._tcp.cuadrillasdelvalle.example`; la consulta SRV, que devuelve dos servidores con su prioridad y el puerto 2083; la consulta de direcciones, que devuelve `203.0.113.20` y `203.0.113.21`; y al final la conexión TLS, donde el certificado del servidor tiene que nombrar ese realm. Debajo, en naranja, lo que puede salir mal en cada paso: no hay registro (se usa la tabla manual o se rechaza), el servidor no responde (se prueba el siguiente por prioridad) o el certificado no corresponde (se corta sin mandar nada).* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html#07-diagrama-5))

### Práctica (en la terminal): Mira cómo publica una red académica sus servidores RadSec

Vas a hacer, con consultas DNS públicas y de solo lectura, los pasos 1 y 2 de la búsqueda para el realm `surf.nl`, de la red académica de los Países Bajos, que los publica para eduroam. En Windows, el comando `nslookup` no entiende NAPTR, así que esa consulta se hace con el servicio público de DNS sobre HTTPS de Google, que contesta en JSON.

```
# Windows (PowerShell)
curl.exe -s "https://dns.google/resolve?name=surf.nl&type=NAPTR"
Resolve-DnsName -Name _radsec._tcp.eduroam.nl -Type SRV

# macOS y Linux
dig +short NAPTR surf.nl
dig +short SRV _radsec._tcp.eduroam.nl
```

1. En la respuesta NAPTR, busca la etiqueta del servicio y el nombre que dice dónde seguir.
2. En la respuesta SRV, anota los servidores, su prioridad y su puerto.
3. Prueba la primera consulta con otro dominio académico que conozcas, por ejemplo `ed.ac.uk`.

**Qué observar:** el NAPTR de `surf.nl` dice `x-eduroam:radius.tls` y apunta a `_radsec._tcp.eduroam.nl`, el nombre del servicio RadSec de la federación del país, no a un servidor de la propia institución. El SRV devuelve dos servidores en el puerto 2083 con prioridades distintas: el de número menor es el primero y el otro, el respaldo. Es la misma tabla de realms de este capítulo, pero publicada en el DNS. Los nombres concretos pueden cambiar con el tiempo; la forma no.

## RADIUS/1.1: TLS sin MD5

RadSec cifra el viaje, pero por dentro el paquete sigue siendo el de 1997: el autenticador calculado con MD5, la clave ocultada con MD5 y el secreto fijo `radsec`. Dentro de un túnel TLS, todo eso es trabajo inútil y una dependencia de un algoritmo viejo que algunas organizaciones ya no pueden usar por política.

**RADIUS/1.1** es la respuesta del IETF, publicada como la **[RFC 9765](https://www.rfc-editor.org/rfc/rfc9765)** en abril de 2025, con categoría experimental. No cambia RADIUS sobre UDP: solo funciona dentro de RadSec. Las dos puntas lo acuerdan al abrir la conexión con **ALPN** (*Application-Layer Protocol Negotiation*, negociación del protocolo de aplicación), la misma extensión de TLS con que un navegador y un servidor web acuerdan qué versión de HTTP usar: si los dos anuncian `radius/1.1`, la conexión lo usa; si no, sigue con el RADIUS de siempre. Lo que cambia por dentro:

|  | RADIUS de siempre dentro de RadSec | RADIUS/1.1 |
|---|---|---|
| Versión de TLS | La que acuerden | TLS 1.3 o más nueva |
| Secreto compartido | Fijo, `radsec`; se sigue usando en los cálculos | Desaparece |
| Autenticadores de 16 bytes | Calculados con MD5 | Reemplazados por un número de 4 bytes (*Token*) que empareja pedido y respuesta; el resto queda reservado |
| Identificador de 1 byte | Empareja pedido y respuesta | Sin uso: lo reemplaza el Token |
| `Message-Authenticator` | Se calcula | No se manda |
| `User-Password` y claves | Ocultados con MD5 | Van tal cual: los protege TLS |

El Token de 4 bytes resuelve de paso un límite viejo: con un identificador de un byte, una conexión no puede tener más de 256 pedidos en vuelo, un techo que un proxy con mucho tráfico alcanza.

## Pasarelas RadSec para equipos que solo hablan UDP

Queda un problema práctico. Muchos equipos de red, puntos de acceso, switches y concentradores, solo saben RADIUS sobre UDP. Para llevarlos a RadSec sin cambiarlos se pone, cerca de ellos y dentro de la red propia, una **pasarela** (*gateway*): un proxy que recibe UDP de un lado y habla TLS del otro.

El ejemplo de código abierto más conocido es **radsecproxy**, nacido en las redes académicas del norte de Europa para eduroam y mantenido hoy como proyecto público. Es un proxy liviano: recibe RADIUS sobre UDP, TCP, TLS o DTLS, enruta por realm con una tabla parecida a la de este capítulo, habla Status-Server y descubre servidores por DNS. FreeRADIUS, que el capítulo [Montar los servidores](https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html) monta paso a paso, también habla RadSec, y varias plataformas comerciales de AAA lo traen; todos son ejemplos del mercado.

En Fibra Ejemplo, `proxy-1` y `proxy-2` cumplen ese papel: reciben de `aaa-1` y `aaa-2` por UDP dentro de la red de gestión y hablan RadSec hacia afuera. El día que un grupo de puntos de acceso de las plazas tenga que mandar sus pedidos por un enlace alquilado, la misma pieza, puesta a su lado, convierte ese tramo en TLS sin tocar los equipos.

> **Un caso real.** Un operador FTTH de la región tenía su Wi-Fi corporativo autenticado contra el servidor de una empresa del grupo, en otra ciudad, por RADIUS sobre UDP a través de un enlace contratado a un tercero. Nadie lo veía como un riesgo hasta que una revisión de seguridad capturó, en ese enlace, los nombres de usuario y las direcciones físicas de los equipos de todos los empleados, en texto claro. El arreglo fue poner una pasarela RadSec a cada lado del enlace, con certificados emitidos por la autoridad interna, sin cambiar ni un punto de acceso. La revisión siguiente, en el mismo enlace, vio solo una conexión TLS al puerto 2083.

> **En la práctica.** Cuando un usuario de otra organización dice que «no le entra», el primer paso es mirar el realm en el registro de `aaa-1`: un realm mal escrito se rechaza en casa y nunca sale. Si el realm es correcto, el segundo paso es el estado del proxy hacia esa organización: si su servidor está marcado como caído, el problema no está en Fibra Ejemplo, y lo que corresponde es avisarle a la otra parte. Por eso conviene tener, por cada organización a la que se reenvía, un contacto técnico escrito y una alarma que salte cuando sus servidores dejan de contestar Status-Server.

Hugo entra a la VPN cada mañana sin saber nada de esto. Su pedido pasa por `aaa-1`, por `proxy-1` y por el servidor de su empresa, cifrado en el tramo que cruza Internet, y vuelve en dos segundos; si un servidor de la contratista se cae, el proxy lo nota con Status-Server y manda su pedido al otro.

Lo que te llevas: **el dominio del usuario dice quién lo autentica; entre organizaciones, RADIUS viaja por TLS y con certificados.**

### Pruébate

- **¿Qué parte de `hugo@cuadrillasdelvalle.example` mira un proxy para decidir adónde reenviar, y quién mira el resto?**
  Respuesta: El realm, `cuadrillasdelvalle.example`. La parte del usuario es asunto del servidor de casa, que la busca en su directorio.
- **¿Para qué sirve el atributo `Proxy-State` y quién lo quita?**
  Respuesta: Lo agrega cada proxy al reenviar; el servidor de casa lo copia sin tocarlo en la respuesta, y el mismo proxy que lo puso lo quita al volver y lo usa para saber a qué pedido original corresponde.
- **¿Por qué cada proxy del camino puede ver una clave enviada con PAP?**
  Respuesta: Porque `User-Password` va ocultado con el secreto de cada tramo: el proxy lo destapa con el secreto del tramo anterior y lo vuelve a tapar con el del siguiente, así que en el medio lo tiene en claro.
- **¿Qué ventaja tiene Status-Server frente a esperar que falle un pedido real?**
  Respuesta: Permite saber si un servidor está vivo sin usar pedidos de usuarios: el proxy no gasta clientes para detectar la caída ni para comprobar la vuelta, y como lleva firma y no se reenvía, mide un solo tramo sin que nadie lo falsifique.
- **¿Qué protege RadSec que RADIUS sobre UDP no protege, y qué reemplaza al secreto compartido?**
  Respuesta: Cifra todo el paquete, también los atributos que antes viajaban a la vista, e impide cambiarlo en el camino. La identidad de cada punta la dan certificados (o claves precompartidas), y el secreto queda fijo en `radsec`.
- **¿Qué cambia RADIUS/1.1 respecto de RADIUS dentro de RadSec?**
  Respuesta: Exige TLS 1.3, elimina el secreto, MD5 y `Message-Authenticator`, reemplaza los autenticadores y el identificador por un Token de 4 bytes y manda las claves sin ocultar, porque las protege TLS. Se acuerda con ALPN al abrir la conexión.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué es la normalización Unicode NFC y por qué importa para comparar realms con letras fuera del ASCII?
   Pista: busca «Unicode normalization NFC» y la sección 2.6 de la [RFC 7542](https://www.rfc-editor.org/rfc/rfc7542).
2. ¿Qué es el bloqueo de cabeza de línea de TCP y por qué afecta a muchos pedidos que comparten una sola conexión?
   Pista: busca «TCP head-of-line blocking».
3. ¿Cómo revoca una autoridad un certificado antes de que venza, y qué son CRL y OCSP?
   Pista: busca «certificate revocation CRL OCSP».
4. ¿Qué es el temporizador de vigilancia (*watchdog*) de la [RFC 3539](https://www.rfc-editor.org/rfc/rfc3539) y por qué lo citan las normas de RadSec?
   Pista: busca «[RFC 3539](https://www.rfc-editor.org/rfc/rfc3539) watchdog AAA transport».
5. ¿Qué es DNSSEC y qué agregaría a la búsqueda de servidores de la [RFC 7585](https://www.rfc-editor.org/rfc/rfc7585)?
   Pista: busca «DNSSEC qué protege».

### Para saber más

- [RFC 7542: The Network Access Identifier (inglés)](https://www.rfc-editor.org/rfc/rfc7542) · norma
- [RFC 5997: Use of Status-Server Packets in RADIUS (inglés)](https://www.rfc-editor.org/rfc/rfc5997) · norma
- [RFC 6614: TLS Encryption for RADIUS (inglés)](https://www.rfc-editor.org/rfc/rfc6614) · norma
- [RFC 7585: Dynamic Peer Discovery for RADIUS/TLS and RADIUS/DTLS (inglés)](https://www.rfc-editor.org/rfc/rfc7585) · norma
- [RFC 9765: RADIUS/1.1 (inglés)](https://www.rfc-editor.org/rfc/rfc9765) · norma
- [RadSec over TLS and DTLS: el borrador que unifica RadSec, en el IETF (inglés)](https://datatracker.ietf.org/doc/draft-ietf-radext-radiusdtls-bis/) · borrador
- [radsecproxy (inglés)](https://radsecproxy.github.io/) · herramienta

---

# EAP: un sobre para cualquier método de autenticación

*El punto de acceso de la oficina no sabe si te autenticas con un certificado, con una contraseña o con la tarjeta SIM del teléfono, y no le hace falta saberlo. Este capítulo abre EAP, el sobre que lleva cualquier método a través de la red, mira cómo viaja dentro de RADIUS y sigue la clave que deja al final, la que después cifra tu Wi-Fi.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/08-eap.html.

Lunes, 8:10, en la sede de Fibra Ejemplo. Graciela, la administradora del directorio y del Wi-Fi de la sede, abre la laptop en el tercer piso. La laptop encuentra la red de la oficina y, sin que Graciela escriba nada, en dos segundos está adentro: con su VLAN, con su clave de cifrado y con una línea nueva en el registro de `aaa-1`. Entre la laptop y el servidor hubo una conversación de unos veinte mensajes. El punto de acceso del piso, `AP-SEDE-07`, los pasó todos de un lado a otro sin entender casi ninguno.

Esa conversación es **EAP**. En los capítulos anteriores, el equipo de red armaba el pedido con un usuario y una contraseña ([capítulo 3](https://aaramirez.github.io/radius-y-aaa/03-el-paquete-radius.html)), oculta con el secreto compartido ([capítulo 5](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html)). Con EAP deja de entender el método: solo lleva los mensajes. Este capítulo explica por qué, cómo son esos mensajes, cómo viajan dentro de RADIUS y qué queda al final además de un «sí»: una clave.

> **Imagínalo así.** Piensa en un cartero que lleva cartas entre una persona y un banco. Las cartas van en sobres cerrados. El cartero lee lo que está escrito afuera: de quién es, a qué oficina va y si es la primera carta o una respuesta. Lo de adentro no lo puede leer ni le hace falta: puede ser una firma, una pregunta de seguridad o un documento sellado. Si el banco cambia mañana su forma de comprobar la identidad, el cartero sigue igual. Y cuando el banco termina de comprobar, le manda al cartero, aparte y en otro sobre que solo él abre, la llave del buzón de esa persona.

## La analogía del sobre cerrado: por qué el equipo de red no lee el método

Antes de EAP, cada forma nueva de autenticar obligaba a cambiar a todos los que estaban en el medio: el servidor de acceso, el switch o el punto de acceso tenían que entender PAP, CHAP o el método de turno, porque eran ellos los que armaban el pedido para RADIUS. Una empresa que quería usar certificados tenía que esperar a que cada fabricante lo agregara a su software.

**EAP** (*Extensible Authentication Protocol*, protocolo de autenticación extensible) resolvió eso separando dos cosas: el **transporte**, que es llevar los mensajes, y el **método** (*method*), que es la forma concreta de demostrar la identidad. Nació en 1998 para las conexiones por módem con **PPP** (*Point-to-Point Protocol*, protocolo punto a punto), en la [RFC 2284](https://www.rfc-editor.org/rfc/rfc2284), y su versión actual es la **[RFC 3748](https://www.rfc-editor.org/rfc/rfc3748)**, de 2004. Hoy viaja sobre todo por la red local, cableada o Wi-Fi, gracias a 802.1X ([capítulo 10](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html)).

En EAP hay tres papeles, con nombres propios:

- El **par** (*peer*), también llamado **suplicante** (*supplicant*): el programa de la laptop o del teléfono que quiere entrar.
- El **autenticador** (*authenticator*): el equipo que controla la puerta, aquí `AP-SEDE-07`. Es el cartero.
- El **servidor de autenticación** (*authentication server*): `aaa-1`, el que de verdad comprueba. Es el banco.

El método vive solo en las dos puntas: en el suplicante y en el servidor. El autenticador funciona en **modo de paso** (*pass-through*): recibe un mensaje EAP de la laptop, lo mete en un paquete RADIUS, lo manda, y hace lo mismo al revés. No necesita saber si adentro hay un certificado o una contraseña. Por eso un mismo punto de acceso comprado hace diez años sirve para métodos que se inventaron después.

## Los mensajes de EAP: Request, Response, Success y Failure

EAP tiene solo cuatro clases de mensaje, que se distinguen por el primer byte, el **código** (*code*):

| Código | Mensaje | Quién lo manda | Qué dice |
|---|---|---|---|
| 1 | Request (pedido) | El servidor (o el autenticador, al empezar) | «Dime esto» o «resuelve esto» |
| 2 | Response (respuesta) | El suplicante | «Aquí está» |
| 3 | Success (éxito) | El servidor, a través del autenticador | «Quedaste autenticado» |
| 4 | Failure (fallo) | El servidor, a través del autenticador | «No» |

**En EAP pregunta el servidor y contesta el usuario**. La laptop nunca pide nada; responde, una vez por cada pedido, y espera el siguiente. Es una conversación en **paso cerrado** (*lock-step*): un mensaje a la vez, y no sale el siguiente hasta que llegue la respuesta del anterior. Si un pedido se pierde, lo repite el lado que pregunta; la laptop no retransmite nunca por su cuenta.

Cada mensaje tiene una cabecera de cuatro bytes:

- **Código** (1 byte): uno de los cuatro de la tabla.
- **Identificador** (*Identifier*, 1 byte): un número que empareja cada respuesta con su pedido. La respuesta lleva el mismo número del pedido que contesta.
- **Longitud** (*Length*, 2 bytes): cuánto mide el mensaje completo, cabecera incluida.
- **Datos**: en un Request o un Response, el primer byte de los datos es el **tipo** (*Type*), que dice qué se pide o qué método se usa, y detrás vienen los datos de ese tipo. Success y Failure no llevan nada más: miden exactamente 4 bytes.

Los tipos los asigna la **IANA** (*Internet Assigned Numbers Authority*, autoridad de números asignados de Internet) en un registro público. Algunos que vas a ver en este curso:

| Tipo | Nombre | Para qué |
|---|---|---|
| 1 | Identity | «¿Quién eres?» |
| 2 | Notification | Un aviso para mostrar al usuario |
| 3 | Nak | «Ese método no; prefiero estos» (solo en respuestas) |
| 4 | MD5-Challenge | Desafío y respuesta con MD5, parecido a CHAP |
| 13 | EAP-TLS | Certificados en las dos puntas ([RFC 5216](https://www.rfc-editor.org/rfc/rfc5216)) |
| 21 | EAP-TTLS | Túnel TLS con otro método adentro ([RFC 5281](https://www.rfc-editor.org/rfc/rfc5281)) |
| 25 | PEAP | Túnel TLS, casi siempre con MS-CHAPv2 adentro |
| 43 | EAP-FAST | Túnel con una credencial propia ([RFC 4851](https://www.rfc-editor.org/rfc/rfc4851)) |
| 55 | TEAP | Túnel que autentica al equipo y al usuario ([RFC 9930](https://www.rfc-editor.org/rfc/rfc9930)) |
| 254 | Expandido | Abre espacio para métodos de cada fabricante |

Los tipos 1 a 3 no autentican: organizan la conversación. Del 4 en adelante son métodos. El 254 es la salida para que cualquier organización registre métodos propios sin pedir un número de un byte: detrás del 254 vienen 3 bytes con el número del fabricante y 4 con el método.

*Diagrama: **Un mensaje EAP, por dentro y por fuera.** Arriba, la cabecera de un EAP-Response/Identity de Graciela, casilla por casilla: código `02`, identificador `5a`, longitud `00 23` (35 bytes), tipo `01` (Identity) y las letras de `anonymous@fibraejemplo.example`. Debajo, a la izquierda, un EAP-Success: solo cuatro bytes, `03 5a 00 04`. En la mitad inferior, el mismo mensaje en sus dos sobres de transporte: entre la laptop y el punto de acceso, dentro de una trama **EAPOL** sobre Ethernet o Wi-Fi; entre el punto de acceso y `aaa-1`, como valor del atributo `EAP-Message` (79) de un Access-Request, junto a `Message-Authenticator` (80). El mensaje EAP es el mismo en los dos tramos: lo único que cambia es el sobre exterior.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/08-eap.html#08-diagrama-1))

Entre la laptop y el punto de acceso todavía no hay dirección IP: la laptop no tiene permiso para hablar con nadie. Por eso ese tramo usa **EAPOL** (*EAP over LAN*, EAP sobre la red local), definido en la norma IEEE 802.1X, que mete el mensaje EAP directamente en una trama de la red local. El capítulo 10 lo trata a fondo; aquí basta con saber que es el sobre del primer tramo.

### Práctica (en la terminal): Lee mensajes EAP con Python

Vas a decodificar, con un programa de diez líneas y sin instalar nada más que Python, tres mensajes EAP reales, copiados de una captura pública de Wireshark que verás en la práctica siguiente. Guarda el programa como `leer_eap.py` en cualquier carpeta. Son los tres mensajes de un intento con la contraseña equivocada.

```
import struct
CODIGOS = {1: "Request", 2: "Response", 3: "Success", 4: "Failure"}
TIPOS = {1: "Identity", 2: "Notification", 3: "Nak", 4: "MD5-Challenge", 13: "EAP-TLS", 25: "PEAP"}
for h in ["0266000a017374657665", "016700160410ff0bf1d6e401a9cbe5b46eb943e5549a", "04670004"]:
    b = bytes.fromhex(h)
    codigo, ident, largo = struct.unpack(">BBH", b[:4])
    texto = f"{CODIGOS[codigo]:9} id={ident:3} largo={largo:3}"
    if codigo in (1, 2):
        texto += f" tipo={b[4]} ({TIPOS.get(b[4], '?')}) datos={b[5:].hex()}"
    print(texto)
```

```
# Windows
python leer_eap.py

# macOS y Linux
python3 leer_eap.py
```

1. Mira el código, el identificador y la longitud de cada mensaje.
2. En el primero, convierte los datos de hexadecimal a texto (`73 74 65 76 65`): es un nombre de usuario.
3. Compara el identificador de los tres mensajes.

**Qué observar:** el primero es un Response de tipo Identity con el usuario `steve`; el segundo, un Request de tipo 4 (MD5-Challenge) cuyos datos empiezan con `10`, el largo del desafío (16 bytes), y siguen los 16 bytes al azar; el tercero, un Failure de solo 4 bytes, sin tipo ni datos: la contraseña era mala. El Request lleva el identificador 103 (`0x67`) y el Failure también, porque cierra esa misma ronda; la respuesta de identidad, de la ronda anterior, lleva el 102 (`0x66`). El largo del primero es 10: 4 de cabecera, 1 de tipo y 5 letras.

## La negociación del método: lo que propone el servidor y lo que acepta el usuario

Si en EAP siempre pregunta el servidor, ¿quién elige el método? El servidor propone y el suplicante acepta o pide otro. La conversación típica empieza así:

1. El autenticador manda un **EAP-Request/Identity**: «¿quién eres?».
2. El suplicante contesta con un **EAP-Response/Identity** y un nombre.
3. Con ese nombre, el servidor decide qué método prefiere para ese usuario y manda el primer pedido de ese método, por ejemplo un **EAP-Request/EAP-TLS** con la marca de inicio.

Si el suplicante sabe hacer ese método, contesta y la conversación sigue. Si no, contesta con un **Nak** (tipo 3, «no lo acepto»), y en los datos del Nak pone la lista de los métodos que sí acepta, en su orden de preferencia. El servidor mira esa lista, elige el primero que también sabe hacer y vuelve a empezar con él. Si no hay ninguno en común, manda un **EAP-Failure** y se acabó.

La [RFC 3748](https://www.rfc-editor.org/rfc/rfc3748) pone dos reglas que evitan conversaciones eternas. La primera: el Nak solo vale como respuesta al pedido inicial de un método; una vez que el método empezó, ya no se puede cambiar a mitad de camino. La segunda: un Nak con el valor 0 quiere decir «no acepto ningún método», y el servidor no tiene a qué cambiar.

Que el servidor proponga primero tiene una consecuencia de seguridad: **el servidor decide el piso**. Si la política de Irene, la responsable de seguridad y dueña del sistema AAA corporativo, dice que en la red de empleados solo vale EAP-TLS, el servidor no ofrece otra cosa, y un suplicante que pide PEAP recibe un Failure. Al revés también funciona: si el servidor acepta métodos débiles «por compatibilidad», cualquier equipo puede pedirlos con un Nak. Por eso la lista de métodos aceptados es parte de la política, no un detalle de instalación. Los métodos que se usan de verdad, EAP-TLS, PEAP y EAP-TTLS, y cuál conviene en cada caso, son el tema del [capítulo 9](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html).

Un método para reconocer y descartar: **EAP-MD5** (el tipo 4). Es un desafío y respuesta como el CHAP del [capítulo 2](https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html): no autentica al servidor, se puede atacar con un diccionario si alguien captura el intercambio y, sobre todo, **no deja ninguna clave**. Para una red cableada de laboratorio puede servir; para Wi-Fi no, porque el Wi-Fi necesita la clave del final del capítulo para cifrar. La [RFC 4017](https://www.rfc-editor.org/rfc/rfc4017) lo dice de forma general: un método para redes inalámbricas tiene que autenticar en las dos direcciones y generar claves.

> **Laboratorio interactivo: Negocia el método**
>
> Marca qué métodos acepta el servidor y en qué orden los prefiere, y qué métodos sabe hacer la laptop. Mira la conversación que resulta: qué propone el servidor, cuándo la laptop contesta Nak y con qué lista, en qué ronda se ponen de acuerdo y cuándo termina en un EAP-Failure. Después deja a EAP-MD5 como único método en común y lee la advertencia.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/08-eap.html#08-lab-2

## EAP dentro de RADIUS: EAP-Message, Access-Challenge y las rondas que siguen

Entre el punto de acceso y `aaa-1`, los mensajes EAP viajan dentro de RADIUS. Las reglas están en la **[RFC 3579](https://www.rfc-editor.org/rfc/rfc3579)**, que agregó dos atributos:

- **`EAP-Message`** (atributo 79): lleva el mensaje EAP tal cual, byte por byte. Como un atributo RADIUS no puede llevar más de 253 bytes de valor, un mensaje EAP más largo se parte en varios atributos `EAP-Message` seguidos, y el que recibe los pega en orden.
- **`Message-Authenticator`** (atributo 80): la firma HMAC-MD5 del paquete completo con el secreto compartido. En el [capítulo 5](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html) era «la firma que durante años fue opcional»; con EAP nunca lo fue. La [RFC 3579](https://www.rfc-editor.org/rfc/rfc3579) obliga a ponerla en todo paquete que lleve `EAP-Message` y a descartar en silencio el que llegue sin ella. Por eso los ataques contra respuestas sin firma, como Blast-RADIUS, no alcanzan a las autenticaciones con EAP.

Un método como EAP-TLS necesita varias idas y vueltas, y RADIUS fue pensado para una sola pregunta y una sola respuesta. La pieza que los une es el **Access-Challenge** del [capítulo 3](https://aaramirez.github.io/radius-y-aaa/03-el-paquete-radius.html): cada mensaje EAP-Request que el servidor quiere hacerle llegar al suplicante viaja en un Access-Challenge, y cada respuesta del suplicante vuelve en un Access-Request nuevo. El servidor, que atiende a cientos de laptops a la vez, necesita saber a qué conversación pertenece cada Access-Request; para eso pone en cada Access-Challenge un atributo **`State`** (24), un valor que no significa nada para el punto de acceso, y el punto de acceso lo devuelve igual en el siguiente Access-Request. Es la ficha del turno.

Al final, el servidor manda la decisión en el mensaje RADIUS que corresponde, con el mensaje EAP de cierre adentro:

- **Access-Accept** con un `EAP-Message` que lleva el **EAP-Success**, más los atributos de autorización del [capítulo 4](https://aaramirez.github.io/radius-y-aaa/04-autorizar-con-atributos.html) (para Graciela, que es del grupo de TI, la VLAN 130) y las claves del enlace, que se ven más abajo.
- **Access-Reject** con un `EAP-Message` que lleva el **EAP-Failure**.

El punto de acceso obedece al mensaje RADIUS, no al EAP: abre o deja cerrado el puerto según sea Accept o Reject, y le pasa a la laptop el Success o el Failure que venía adentro.

En el arranque, lo común es que el punto de acceso le pida él mismo la identidad a la laptop; también puede pedirle a RADIUS que empiece, con un `EAP-Message` vacío de 2 bytes llamado **EAP-Start**. Y la laptop puede apurar las cosas con un **EAPOL-Start**: «aquí estoy, pregúntame».

*Diagrama: **Una autenticación EAP dentro de RADIUS.** Tres participantes: la laptop de Graciela (el suplicante), `AP-SEDE-07` (el autenticador) y `aaa-1` (el servidor); el tiempo corre hacia abajo. A la izquierda, entre la laptop y el punto de acceso, todo viaja en EAPOL; a la derecha, entre el punto de acceso y el servidor, en RADIUS por UDP 1812. ① La laptop manda EAPOL-Start. ② El punto de acceso pide la identidad. ③ La laptop contesta `anonymous@fibraejemplo.example` y ④ el punto de acceso la mete en un Access-Request con `EAP-Message` y `Message-Authenticator`. ⑤ `aaa-1` contesta con un Access-Challenge que trae el inicio de EAP-TLS y un `State`, y el punto de acceso se lo pasa a la laptop. ⑥ Siguen varias rondas del método, cada una un Access-Request y un Access-Challenge con el mismo `State`. ⑦ `aaa-1` manda el Access-Accept con EAP-Success, la VLAN 130 y las claves `MS-MPPE-Recv-Key` y `MS-MPPE-Send-Key`. ⑧ El punto de acceso le pasa el EAP-Success a la laptop y ⑨ los dos hacen el saludo de cuatro pasos con la clave recibida; recién entonces el puerto se abre. A la derecha, las fases y cuántas idas y vueltas cuesta cada una.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/08-eap.html#08-diagrama-2))

> **Laboratorio interactivo: Sigue el sobre**
>
> Elige el método y la identidad externa, y avanza mensaje por mensaje por una autenticación de Graciela, de la laptop al punto de acceso y de ahí a `aaa-1`. En cada salto, mira qué puede leer el punto de acceso, qué puede leer un espía en el cable de la sede y qué viaja cerrado. Compara EAP-TLS con TLS 1.2, EAP-TLS con TLS 1.3 y PEAP: en uno de ellos, el nombre de Graciela se ve.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/08-eap.html#08-lab-1

### Práctica (en la terminal): Mira EAP dentro de RADIUS en una captura pública

La página de capturas de ejemplo de Wireshark ofrece `radius_localhost.pcapng`, una captura hecha con FreeRADIUS y la herramienta `radtest` en una sola computadora: un usuario de prueba que se autentica con EAP-MD5, primero con una contraseña mala y después con la buena. Necesitas **Wireshark**, el analizador de tráfico gratuito ([descarga](https://www.wireshark.org/download.html)). Solo abres un archivo público.

```
# Windows (PowerShell)
curl.exe -L -o radius_localhost.pcapng https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/radius_localhost.pcapng

# macOS y Linux
curl -L -o radius_localhost.pcapng https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/radius_localhost.pcapng
```

1. Abre el archivo en Wireshark y escribe el filtro `eap`. Quedan los paquetes 1 a 8: dos intentos completos.
2. Abre el paquete 1 y despliega *RADIUS* y, dentro, el atributo `EAP-Message`: Wireshark muestra el mensaje EAP decodificado. Mira su código, su identificador y su tipo.
3. Abre el paquete 2 (Access-Challenge) y busca los atributos `EAP-Message`, `Message-Authenticator` y `State`. Copia el valor de `State`.
4. Abre el paquete 3 y busca otra vez `State`. Compara el identificador de RADIUS con el del paquete 1, y el identificador EAP con el del paquete 2.
5. Mira el último mensaje de cada intento: el 4 y el 8.

**Qué observar:** el `State` del paquete 3 es idéntico al del 2: así sabe el servidor que es la misma conversación. El identificador RADIUS sube de 103 a 104 porque cada Access-Request es un pedido nuevo, mientras que el identificador EAP de la respuesta repite el del pedido EAP que contesta (103): son dos contadores distintos, uno por sobre. El paquete 4 es un Access-Reject con un EAP-Failure de 4 bytes adentro; el 8, un Access-Accept con un EAP-Success. Todos los paquetes con `EAP-Message` llevan `Message-Authenticator`. Un detalle propio de `radtest`: también manda `User-Password`, algo que un punto de acceso real no hace con EAP. Al terminar, borra el archivo.

## La identidad externa y la interna: por qué conviene anonymous@dominio

Vuelve al primer intercambio: el EAP-Response/Identity. Ese nombre viaja **en claro**: lo ve el punto de acceso, lo ve cualquiera que capture el Wi-Fi en el aire antes de que haya cifrado y lo ven todos los servidores por los que pase el pedido. Y a la vez cumple una función: el punto de acceso lo copia en el atributo `User-Name` del Access-Request, y los servidores lo usan para decidir a quién le toca autenticar.

Los métodos con túnel, que el [capítulo 9](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html) abre por dentro, permiten separar esos dos papeles en dos identidades:

- La **identidad externa** (*outer identity*): la que va en el EAP-Response/Identity, a la vista. Solo tiene que decir **a qué dominio** pertenece el usuario, porque eso es lo que necesitan los servidores para enrutar el pedido. En Fibra Ejemplo es `anonymous@fibraejemplo.example`.
- La **identidad interna** (*inner identity*): la verdadera, `graciela@fibraejemplo.example`, que viaja dentro del túnel cifrado y solo ve `aaa-1`.

La parte de la derecha de la arroba es el **realm** (dominio) del **NAI** (*Network Access Identifier*, identificador de acceso a la red), el formato `usuario@dominio` que el [capítulo 7](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html) usa para enrutar pedidos entre organizaciones. La **[RFC 7542](https://www.rfc-editor.org/rfc/rfc7542)**, que define el NAI, recomienda justamente esto: que la identidad externa sea anónima, como `anonymous@dominio` o directamente `@dominio`, y que el nombre real vaya protegido adentro. Si Graciela viaja a otra ciudad y se conecta en la red de una organización amiga, el proxy de esa organización lee `fibraejemplo.example` y manda el pedido a `aaa-1`, sin enterarse de quién es.

¿Por qué no poner el nombre real afuera? Por **privacidad** (quién estuvo en qué piso o en qué aeropuerto lo puede anotar cualquiera con una antena), porque una lista de usuarios válidos es el primer paso para probar contraseñas y porque cada proxy en el camino guarda lo que ve.

Hay dos trampas. La primera: el servidor tiene que **comprobar que la identidad externa y la interna sean coherentes**, al menos en el dominio; si no, alguien podría poner `anonymous@otraempresa.example` afuera y una cuenta de Fibra Ejemplo adentro para confundir la contabilidad o las reglas de enrutamiento. La segunda es propia de **EAP-TLS** con **TLS 1.2**: ahí no hay túnel antes del certificado de la laptop, y ese certificado, que suele llevar el nombre de la persona, viaja en claro aunque la identidad externa sea anónima. Con TLS 1.3 el certificado de la laptop viaja cifrado; la [RFC 9190](https://www.rfc-editor.org/rfc/rfc9190) lo explica y el capítulo 9 lo compara.

*Diagrama: **Quién ve qué nombre.** Una fila con cuatro lugares por los que pasa la autenticación de Graciela cuando se conecta en una organización amiga: el aire del Wi-Fi, el punto de acceso de esa organización, su proxy RADIUS y `aaa-1` en Fibra Ejemplo. Debajo de cada uno, dos casillas: la identidad externa, `anonymous@fibraejemplo.example`, que todos pueden leer (en verde, porque no revela a la persona), y la identidad interna, `graciela@fibraejemplo.example`, que solo `aaa-1` abre (en las demás casillas dice «cerrado»). Una tercera fila, en naranja, muestra la excepción de EAP-TLS con TLS 1.2: el certificado de la laptop, con el nombre de Graciela, a la vista en las cuatro casillas. Una flecha arriba indica que los proxies enrutan solo con lo que está a la derecha de la arroba.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/08-eap.html#08-diagrama-3))

## Las claves que deja EAP: de la autenticación al cifrado del enlace

Hasta aquí, EAP parece un protocolo para decir «sí» o «no». Pero en el Wi-Fi empresarial deja algo más valioso: **una clave secreta que conocen solo la laptop y el servidor**, nacida durante la autenticación. Con ella se cifra después todo el tráfico entre la laptop y el punto de acceso, y cada empleado termina con una clave distinta, a diferencia del Wi-Fi de la casa, donde todos comparten la contraseña de la red.

La **[RFC 5247](https://www.rfc-editor.org/rfc/rfc5247)** describe esa jerarquía de claves. Todo método que sirva para redes inalámbricas termina con dos claves:

- La **MSK** (*Master Session Key*, clave maestra de sesión): al menos 64 bytes. Es la que se le entrega al autenticador para que cifre el enlace.
- La **EMSK** (*Extended Master Session Key*, clave maestra de sesión extendida): otros 64 bytes como mínimo, que **nunca salen** del servidor ni de la laptop. Queda reservada para usos futuros, como derivar otras claves.

Lo notable es que la laptop y `aaa-1` **calculan la MSK por separado**, cada uno a partir de lo que intercambiaron en el método (en EAP-TLS, del saludo TLS), y llegan al mismo resultado sin que la clave haya viajado nunca entre ellos. El que no la tiene es el punto de acceso, que no entendió nada del método. Por eso el servidor, al final, se la manda dentro del Access-Accept.

¿Cómo viaja esa clave? En dos atributos de fabricante (el atributo 26 del [capítulo 4](https://aaramirez.github.io/radius-y-aaa/04-autorizar-con-atributos.html)) que definió Microsoft hace décadas y que todo el mundo adoptó: **`MS-MPPE-Recv-Key`** (subatributo 17) y **`MS-MPPE-Send-Key`** (subatributo 16), con el número de fabricante 311 de Microsoft, descritos en la [RFC 2548](https://www.rfc-editor.org/rfc/rfc2548). La [RFC 5216](https://www.rfc-editor.org/rfc/rfc5216) fija el reparto para EAP-TLS: los primeros 32 bytes de la MSK van en `MS-MPPE-Recv-Key` y los 32 siguientes, en `MS-MPPE-Send-Key`. Las dos van **ocultas** con el secreto compartido del punto de acceso y el autenticador del pedido, con el mismo tipo de cálculo con MD5 que oculta `User-Password`.

Con la clave en la mano, el punto de acceso y la laptop la convierten en la **PMK** (*Pairwise Master Key*, clave maestra por pareja), los primeros 32 bytes de la MSK, y con ella hacen el **saludo de cuatro pasos** (*4-way handshake*), del que salen las claves que cifran cada trama. Ese saludo y las claves del Wi-Fi están en el [capítulo 10](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html).

*Diagrama: **De la autenticación a la clave del Wi-Fi.** De izquierda a derecha. En los extremos, la laptop de Graciela y `aaa-1` terminan el método (EAP-TLS) y cada uno calcula por su cuenta la MSK de 64 bytes y la EMSK de 64 bytes; la EMSK se queda en cada punta (en gris: «no sale»). En el centro, `aaa-1` parte la MSK en dos mitades de 32 bytes, las oculta con el secreto compartido de `AP-SEDE-07` y las manda en el Access-Accept como `MS-MPPE-Recv-Key` (bytes 0 a 31) y `MS-MPPE-Send-Key` (bytes 32 a 63). A la derecha, `AP-SEDE-07` las recupera, toma los primeros 32 bytes como PMK y hace con la laptop el saludo de cuatro pasos, del que sale la clave que cifra sus tramas. Abajo, una advertencia en naranja: en el tramo entre el punto de acceso y el servidor, la clave del Wi-Fi está protegida solo por el secreto compartido y MD5.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/08-eap.html#08-diagrama-4))

La clave que va a cifrar el Wi-Fi de Graciela viaja del servidor al punto de acceso protegida por el mismo esquema viejo del [capítulo 5](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html). Quien capture ese Access-Accept y conozca o adivine el secreto del punto de acceso puede recuperar la clave y descifrar el Wi-Fi de esa sesión. Es una razón más para que el tramo entre los puntos de acceso y RADIUS vaya por una red de gestión cerrada y, cuando sale de ella, por RadSec ([capítulo 7](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html)); y para que el secreto de los puntos de acceso sea largo y aleatorio. En los ejemplos de este curso es `lab-secreto-ap-sede`, que es de laboratorio y no protegería nada en una red real.

## Fragmentación: certificados que no caben en un paquete

Queda un problema práctico que en la operación aparece seguido. En EAP-TLS, el servidor manda su certificado y la cadena de autoridades que lo firmó, y la laptop manda el suyo. Juntos, esos mensajes TLS pueden medir de 2.000 a más de 5.000 bytes. Pero el tramo entre la laptop y el punto de acceso no admite tramas tan grandes, y la [RFC 3748](https://www.rfc-editor.org/rfc/rfc3748) solo garantiza que cualquier lugar por donde pase EAP acepte mensajes de **1.020 bytes**. EAP no fragmenta por su cuenta: cada método tiene que resolverlo.

EAP-TLS lo resuelve en la [RFC 5216](https://www.rfc-editor.org/rfc/rfc5216) con tres marcas, tres bits en un byte de **banderas** (*flags*) que va justo después del tipo:

- **L** (*Length included*, largo incluido): «en este fragmento te digo cuánto mide el mensaje TLS completo». Va en el primer fragmento, seguido de 4 bytes con el largo total.
- **M** (*More fragments*, más fragmentos): «hay más; espera». Va en todos los fragmentos menos el último.
- **S** (*Start*, inicio): «empecemos EAP-TLS». Va solo en el primer pedido del servidor.

Como EAP va en paso cerrado, cada fragmento necesita una respuesta antes de que salga el siguiente. La respuesta es un **acuse** (*acknowledgment*): un EAP-Response de tipo EAP-TLS sin datos. Un certificado de 3.000 bytes partido en fragmentos de 1.000 son tres idas y vueltas solo para entregarlo. El tamaño del fragmento lo elige el servidor, a veces con ayuda del atributo `Framed-MTU` que le manda el punto de acceso; FreeRADIUS, por ejemplo, usa por omisión fragmentos de 1.024 bytes.

Del lado de RADIUS hay un segundo nivel de partición: cada fragmento EAP de unos 1.000 bytes no cabe en un solo atributo de 253, así que viaja en cuatro o cinco atributos `EAP-Message` seguidos dentro del mismo Access-Challenge. Y un paquete RADIUS no puede pasar de **4.096 bytes**, lo que pone un techo a lo que se puede mandar de una vez.

*Diagrama: **Un certificado de 3.000 bytes, en tres niveles.** Arriba, el mensaje TLS completo del servidor: su certificado y la cadena, una barra de 3.000 bytes. En el medio, la misma barra partida en tres fragmentos EAP-TLS de 1.000 bytes: el primero con las banderas L y M y los 4 bytes del largo total, el segundo con M, el tercero sin banderas; entre cada uno, el acuse vacío de la laptop. Abajo, el primer fragmento ampliado como Access-Challenge: cuatro atributos `EAP-Message` (253 + 253 + 253 + 251 bytes) seguidos de `Message-Authenticator` y `State`. A la derecha, la cuenta: tres Access-Challenge y tres Access-Request solo para el certificado, y unos 1.100 bytes por paquete UDP, por debajo del tamaño en que la red empieza a fragmentar IP.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/08-eap.html#08-diagrama-5))

Ese último detalle explica una falla clásica. Si el servidor elige fragmentos demasiado grandes, el paquete UDP con el Access-Challenge pasa de los 1.500 bytes de una trama Ethernet y la red lo parte en fragmentos IP. Hay cortafuegos y enlaces que descartan esos fragmentos, y entonces la autenticación avanza bien dos o tres rondas y se queda muda justo cuando llega el certificado. En el registro del servidor se ve como un Access-Challenge que sale y un Access-Request que nunca vuelve; en la laptop, como un «no se puede conectar a esta red» sin más explicación.

> **Un caso real.** Un operador FTTH de la región migró el Wi-Fi de sus oficinas de contraseña compartida a EAP-TLS. En la primera sucursal remota, la mitad de las laptops no conectaba: el registro mostraba siempre la conversación cortada en la misma ronda. El nuevo certificado del servidor venía con una cadena de dos autoridades intermedias y la respuesta superaba los 1.500 bytes; un enlace de la sucursal descartaba los fragmentos IP. La solución tuvo dos partes: bajar el tamaño de fragmento de EAP en el servidor a unos 1.000 bytes y quitar de la cadena una intermedia que no hacía falta. La lección: en EAP-TLS, el tamaño del certificado es un parámetro de red.

### Práctica (en la terminal): Parte un certificado en fragmentos EAP-TLS

El proyecto de ejemplo del curso, `aaa-ejemplo` ([descarga](https://aaramirez.github.io/radius-y-aaa/aaa-ejemplo.zip)), trae en `eap/eap.py` las piezas de EAP, EAP-TLS y EAPOL, y en `eap/certificados.py` una fábrica de certificados de laboratorio que nunca deben usarse fuera de él. Vas a generar el certificado de `aaa-1` y el de su autoridad, partirlos como lo haría el servidor y ver cuántos atributos `EAP-Message` ocupa cada fragmento. Todo corre en tu computadora. Instala el proyecto con su entorno virtual, como dice su `README.md`, y guarda este programa como `fragmentos.py` en la carpeta principal del proyecto, junto a `eap/`.

```
import sys, tempfile
from cryptography import x509
from cryptography.hazmat.primitives.serialization import Encoding
from eap.certificados import generar
from eap.eap import Eap, REQUEST, TLS, fragmentar, en_atributos

tamano = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
with tempfile.TemporaryDirectory() as carpeta:
    rutas = generar(carpeta)
    certs = [x509.load_pem_x509_certificate(rutas[k].read_bytes()) for k in ("servidor", "ca")]
    tls = b"".join(c.public_bytes(Encoding.DER) for c in certs)
print(f"Certificado de aaa-1 + autoridad de laboratorio: {len(tls)} bytes, fragmentos de {tamano}")
for i, datos in enumerate(fragmentar(tls, tamano), start=1):
    eap = Eap(REQUEST, 40 + i, TLS, datos)
    crudo = eap.a_bytes()
    trozos = en_atributos(crudo)
    print(f"Access-Challenge {i}: {eap.describir():40} {len(crudo):5} B de EAP en {len(trozos)} EAP-Message {[len(t) for t in trozos]}")
```

```
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
python fragmentos.py
python fragmentos.py 300

# macOS y Linux
source .venv/bin/activate
python fragmentos.py
python fragmentos.py 300
```

1. En la primera corrida, con fragmentos de 1.000 bytes, anota cuánto mide la cadena y en cuántos `EAP-Message` viaja.
2. En la segunda, con fragmentos de 300, cuenta los Access-Challenge y mira las banderas de cada uno: `[LM]`, `[M]` o `[-]`.
3. Compara en cada fragmento los bytes de EAP con los de TLS y explica la diferencia.

**Qué observar:** los certificados de laboratorio usan curvas elípticas y la cadena mide menos de 1.000 bytes, así que con fragmentos de 1.000 cabe en un solo mensaje, sin banderas, aunque ocupa cuatro `EAP-Message`, porque ninguno pasa de 253 bytes. Con fragmentos de 300 salen cuatro Access-Challenge: el primero con L y M (y 4 bytes más con el largo total), los del medio con M y el último sin banderas, y cada uno costaría además un acuse de la laptop. Una cadena RSA con dos intermedias puede pesar 3.000 bytes: cuenta sus rondas.

> **En la práctica.** Cuando un empleado dice «el Wi-Fi no me deja entrar», el registro del servidor AAA cuenta la historia ronda por ronda. Si no hay ningún Access-Request con su nombre, el problema está antes de EAP: la laptop no encuentra la red o el punto de acceso no llega a RADIUS. Si hay un Access-Request con la identidad y después nada, mira el método: quizás el servidor propuso uno que la laptop no tiene y ella contestó Nak con una lista sin nada en común. Si la conversación avanza y se corta siempre en la misma ronda, piensa en la fragmentación. Y si termina en un Access-Reject con EAP-Failure, el método habló hasta el final y dijo que no: certificado vencido, contraseña equivocada o una política que no deja entrar. Los diagnósticos completos están en el [capítulo 16](https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html).

Lo que te llevas: **EAP separa el transporte del método: el equipo de red lleva el sobre y solo el servidor y el usuario lo abren.**

### Pruébate

- **¿Cuáles son los cuatro códigos de EAP y quién manda cada uno?**
  Respuesta: 1 Request (lo manda el servidor, o el autenticador al pedir la identidad), 2 Response (el suplicante), 3 Success y 4 Failure (el servidor, a través del autenticador).
- **¿Qué hace la laptop si el servidor le propone un método que no sabe hacer?**
  Respuesta: Contesta con un Nak (tipo 3) que lleva la lista de los métodos que sí acepta; el servidor elige uno de esa lista que también sepa hacer o, si no hay ninguno en común, manda un EAP-Failure.
- **¿Para qué sirve el atributo `State` en una autenticación EAP por RADIUS?**
  Respuesta: Para que el servidor sepa a qué conversación pertenece cada Access-Request: lo pone en cada Access-Challenge y el punto de acceso lo devuelve igual en el pedido siguiente.
- **¿Por qué Blast-RADIUS no afecta a las autenticaciones con EAP?**
  Respuesta: Porque la [RFC 3579](https://www.rfc-editor.org/rfc/rfc3579) obliga a poner `Message-Authenticator` en todo paquete con `EAP-Message` y a descartar los que llegan sin él; esa firma HMAC impide falsificar la respuesta.
- **¿Por qué conviene una identidad externa como `anonymous@fibraejemplo.example`?**
  Respuesta: Porque viaja en claro y la leen el punto de acceso, los proxies y cualquiera que capture el aire; basta con el dominio para enrutar el pedido, y el nombre real va protegido dentro del túnel.
- **Un certificado de 3.000 bytes se manda en fragmentos de 1.000. ¿Cuántas idas y vueltas EAP cuesta entregarlo y por qué?**
  Respuesta: Tres: cada fragmento va en un pedido y la laptop contesta cada uno con un acuse vacío antes de que salga el siguiente, porque EAP va en paso cerrado.
- **¿Por qué EAP-MD5 no sirve para el Wi-Fi empresarial?**
  Respuesta: Porque no autentica al servidor y no genera claves: el Wi-Fi necesita la MSK para cifrar el enlace.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué es la autenticación de clave por pareja y en qué se diferencia el Wi-Fi WPA2-Personal, con contraseña compartida, del Enterprise?
   Pista: busca «WPA2 Personal vs Enterprise PSK PMK».
2. ¿Qué es la MTU, por qué una trama Ethernet suele llevar como máximo 1.500 bytes y qué pasa con un paquete IP más grande?
   Pista: busca «MTU fragmentación IP 1500 bytes».
3. ¿Qué es un HMAC y por qué MD5 sigue siendo aceptable dentro de un HMAC aunque no lo sea como función de resumen sola?
   Pista: busca «HMAC-MD5 security [RFC 6151](https://www.rfc-editor.org/rfc/rfc6151)».
4. ¿Qué usos tiene hoy la EMSK, la clave que nunca sale del servidor ni del equipo?
   Pista: busca «EMSK root key [RFC 5295](https://www.rfc-editor.org/rfc/rfc5295)».
5. ¿Por qué muchos protocolos usan el número de fabricante de Microsoft (311) aunque no tengan nada que ver con Microsoft?
   Pista: busca la historia de MPPE y «[RFC 2548](https://www.rfc-editor.org/rfc/rfc2548) MS-MPPE keys 802.1X».

### Para saber más

- [RFC 3748: Extensible Authentication Protocol (inglés)](https://www.rfc-editor.org/rfc/rfc3748) · norma
- [RFC 3579: RADIUS Support for EAP (inglés)](https://www.rfc-editor.org/rfc/rfc3579) · norma
- [RFC 5216: The EAP-TLS Authentication Protocol (inglés)](https://www.rfc-editor.org/rfc/rfc5216) · norma, con la fragmentación en su sección 2.1.5
- [RFC 5247: EAP Key Management Framework (inglés)](https://www.rfc-editor.org/rfc/rfc5247) · norma
- [Registro de tipos de EAP de la IANA (inglés)](https://www.iana.org/assignments/eap-numbers/eap-numbers.xhtml) · referencia
- [Capturas de ejemplo de Wireshark (inglés)](https://wiki.wireshark.org/SampleCaptures) · herramienta

---

# EAP-TLS, PEAP y EAP-TTLS: certificados y túneles

*EAP es el sobre; aquí se abren las cartas que de verdad se usan. Certificados en los dos lados, o un túnel cifrado que protege una contraseña, y el descuido de un segundo que convierte cualquier túnel en un regalo para un punto de acceso falso.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html.

Es lunes en la sede de Fibra Ejemplo. Graciela, que administra el directorio y el Wi-Fi de la sede, recibe tres mensajes antes de las nueve. El primero es de un vendedor nuevo: su laptop le pregunta si «confía en el certificado `aaa.fibraejemplo.example`» y no sabe qué contestar. El segundo es de Irene, de seguridad, dueña del sistema AAA corporativo: quiere que los equipos de la empresa entren al Wi-Fi sin contraseña, solo con su certificado. El tercero es una alerta: alguien vio en el estacionamiento una red que se llama igual que la de la sede, `FibraEjemplo-Sede`, con una señal más fuerte que la verdadera.

Los tres mensajes son el mismo tema. En el [capítulo 8](https://aaramirez.github.io/radius-y-aaa/08-eap.html) vimos que **EAP** (*Extensible Authentication Protocol*, protocolo de autenticación extensible) es un sobre: el punto de acceso lo lleva sin abrirlo y solo la laptop y el servidor AAA leen lo que va adentro. Pero el sobre no dice qué carta lleva. Este capítulo abre las cartas que se usan en las empresas: **EAP-TLS**, **PEAP**, **EAP-TTLS** y **TEAP**. Todas tienen algo en común, un túnel cifrado con **TLS** (*Transport Layer Security*, seguridad de la capa de transporte), y todas fallan del mismo modo cuando nadie comprueba con quién se abrió ese túnel.

> **Imagínalo así.** Piensa en una ventanilla de banco con vidrio blindado y un cajón para pasar papeles. Antes de pasar tus documentos por el cajón, miras el gafete del cajero: ¿es empleado del banco, con la foto y el sello correctos? Si lo es, le pasas tu documento (o tu contraseña) con tranquilidad, porque el cajón es privado. Ahora imagina a alguien que monta una ventanilla idéntica en la vereda de enfrente, con el mismo vidrio y el mismo cajón. El cajón sigue siendo privado, pero privado **con el impostor**. El vidrio no te protege; lo que te protege es mirar el gafete. En EAP, el vidrio es el túnel TLS y el gafete es el certificado del servidor.

## EAP-TLS: certificados en los dos lados

En **EAP-TLS** ([RFC 5216](https://www.rfc-editor.org/rfc/rfc5216), tipo EAP 13) no hay contraseñas. El servidor AAA tiene un **certificado** (*certificate*), un documento digital que dice «esta clave pública pertenece a `aaa.fibraejemplo.example`» firmado por una **autoridad de certificación** (*Certificate Authority*, CA) en la que la laptop confía. La laptop también tiene el suyo: «esta clave pública pertenece al equipo `LAP-0412` de Fibra Ejemplo», firmado por la misma CA o por otra que el servidor acepta. Durante el saludo TLS cada lado presenta su certificado y demuestra que tiene la **clave privada** (*private key*) que le corresponde, firmando algo con ella. Nadie dice un secreto en voz alta: cada uno prueba que posee algo que no sale nunca de su equipo.

Esa es la razón de que EAP-TLS sea el método más fuerte. Un espía no puede robar una contraseña porque no viaja ninguna, y un punto de acceso falso no consigue nada reutilizable: a lo sumo ve el certificado del cliente, que es público por diseño. Y es la razón de que sea el más trabajoso, porque **cada equipo** necesita su certificado y su clave privada, instalados, protegidos y renovados antes de vencer. Una empresa con 300 empleados, sus laptops, sus teléfonos y sus tabletas, tiene que repartir y cuidar cientos de certificados. La última sección del capítulo trata ese trabajo.

La conversación tiene cuatro momentos, que vale la pena reconocer en cualquier captura:

1. **Identidad.** El punto de acceso pregunta «¿quién eres?» con un EAP-Request/Identity, y la laptop contesta con una identidad externa, idealmente `anonymous@fibraejemplo.example`. Esa identidad solo sirve para que RADIUS sepa a qué servidor y a qué política mandar el pedido.
2. **Inicio.** El servidor contesta «hablemos EAP-TLS» con un mensaje casi vacío que lleva prendida la bandera *Start*.
3. **Saludo TLS.** La laptop manda su **ClientHello**, el servidor responde con su certificado y le pide el suyo, la laptop manda su certificado y su firma, y los dos terminan con un **Finished**. Todo eso viaja en pedazos dentro de mensajes EAP, y cada pedazo, dentro de un Access-Challenge o un Access-Request de RADIUS.
4. **Resultado.** El servidor manda un Access-Accept con EAP-Success adentro y, junto con él, la clave para el punto de acceso.

*Diagrama: **Un EAP-TLS completo, con TLS 1.2.** Tres participantes: la laptop (el suplicante), el punto de acceso y el servidor `aaa-1`; el tiempo corre hacia abajo. Entre la laptop y el punto de acceso, EAP viaja sobre la red local (flechas verdes); entre el punto de acceso y `aaa-1`, el mismo EAP va metido en RADIUS (flechas rosadas). En ① y ② se pide y se da la identidad externa; en ③ el servidor propone EAP-TLS; de ④ a ⑦ va el saludo TLS, con el certificado del servidor partido en varios pedazos que la laptop confirma uno por uno; en ⑧ el servidor cierra el saludo; en ⑨ RADIUS entrega el Access-Accept con la clave para el punto de acceso, y en ⑩ la laptop recibe el EAP-Success. A la derecha, cuántas idas y vueltas cuesta cada fase.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html#09-diagrama-1))

Los pedazos importan. Una cadena de certificados pesa entre 2 y 5 kilobytes, y un paquete RADIUS no debería pasar de unos 1.200 bytes de EAP para no fragmentarse en la red. Por eso el servidor parte su mensaje (la bandera *More fragments* dice «hay más») y espera un mensaje vacío de la laptop por cada pedazo antes de mandar el siguiente. Cada pedazo es una ida y vuelta completa por la red: un EAP-TLS con certificados grandes puede costar diez o doce idas y vueltas. Si el servidor está lejos, se nota.

### Práctica (en la terminal): Abre un EAP-TLS real en Wireshark

Vas a descargar una captura pública de la biblioteca de ejemplos de **Wireshark**, el analizador de tráfico gratuito, y a recorrer un EAP-TLS completo hecho por una laptop contra un punto de acceso. No captura nada de tu red: solo abre un archivo. Necesitas Wireshark instalado.

```
# Windows (PowerShell)
curl.exe -L -o wpa-eap-tls.pcap.gz https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/wpa-eap-tls.pcap.gz

# macOS y Linux
curl -L -o wpa-eap-tls.pcap.gz https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/wpa-eap-tls.pcap.gz
```

1. Abre el archivo con Wireshark (lee el `.gz` sin descomprimirlo) y escribe el filtro `eap`.
2. Mira la trama 4: es el EAP-Response/Identity. Anota la identidad que manda la laptop.
3. Mira las tramas 7, 9, 11 y 13: son los pedazos del servidor. Abre la capa **Extensible Authentication Protocol** y busca las banderas (*Flags*) y el largo total del mensaje TLS.
4. Cambia el filtro a `tls.handshake.type == 11` (el mensaje *Certificate*) y abre los certificados: del servidor y del cliente.

**Qué observar:** la identidad viaja en claro y es un nombre de usuario real, no `anonymous`: esta captura es de un equipo de laboratorio sin privacidad configurada. El servidor manda unos 3.600 bytes de TLS en cuatro pedazos de 1.024, cada uno con la bandera *More fragments* menos el último, y la laptop contesta cada uno con un EAP vacío. Y el certificado **del cliente** también se lee completo, con su nombre: con TLS 1.0, 1.1 o 1.2, ese certificado viaja sin cifrar. La sección siguiente explica por qué TLS 1.3 lo esconde. Al final verás el EAP-Success y, después, cuatro tramas EAPOL-Key: el saludo de cuatro pasos del [capítulo 10](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html).

## EAP-TLS con TLS 1.3: menos rondas y más privacidad

La captura de la práctica muestra los dos defectos de EAP-TLS con las versiones viejas de TLS. Cuesta muchas rondas, y el certificado del cliente viaja a la vista: quien escuche el aire de la sede puede leer el nombre de cada equipo y, si el certificado lleva el nombre de la persona, saber quién entró, a qué hora y desde qué piso.

La **[RFC 9190](https://www.rfc-editor.org/rfc/rfc9190)** (2022) define cómo usar EAP-TLS con **TLS 1.3**, la versión de 2018 que rediseñó el saludo. Los cambios que importan aquí son dos. El primero: en TLS 1.3, apenas el servidor manda su primer mensaje, los dos lados ya tienen una clave, y **todo lo que sigue va cifrado**, incluidos los certificados. El del servidor y el del cliente dejan de verse en el aire, y esa privacidad no cuesta ninguna ronda extra: con las versiones viejas, esconder el certificado del cliente exigía un segundo saludo dentro del primero, que casi nadie configuraba. El segundo: si la laptop ya se autenticó antes, puede **reanudar** (*resume*) la sesión con un billete que le dio el servidor, sin mandar certificados ni partirlos en pedazos. La reanudación ahorra muchas idas y vueltas, y se nota cada vez que alguien camina por la sede y su teléfono vuelve a conectarse.

TLS 1.3 obligó a un ajuste. En TLS 1.2, el último mensaje del servidor dejaba claro que el saludo había terminado; en TLS 1.3 el servidor puede seguir mandando cosas después, como los billetes de reanudación. Para que la laptop sepa que ya no vendrá nada más, el servidor manda un único byte, el **0x00**, cifrado dentro del túnel: es el «listo, terminé», y la laptop lo confirma con un mensaje vacío antes del EAP-Success.

La clave que deja la conversación también cambia de origen. Con TLS 1.2, los dos lados la calculan con la función de TLS a partir del secreto del saludo y la etiqueta `client EAP encryption`; con TLS 1.3, la sacan del **exportador de claves** (*key exporter*) de TLS con la etiqueta `EXPORTER_EAP_TLS_Key_Material`. En los dos casos salen 128 bytes: los primeros 64 son la **MSK** (*Master Session Key*, clave maestra de sesión), que viaja al punto de acceso, y los otros 64, la **EMSK** (*Extended MSK*, MSK extendida), que se reserva para otros usos. TLS por dentro, con sus claves efímeras y sus funciones de derivación, está en [«Criptografía»](https://aaramirez.github.io/criptografia/temario.html).

Recorre los tres casos paso a paso. Cambia de versión y mira qué se ve en el aire y cuántos mensajes cuesta.

> **Laboratorio interactivo: EAP-TLS paso a paso**
>
> Elige TLS 1.2, TLS 1.3 o una reanudación con TLS 1.3 y avanza mensaje por mensaje, del EAP-Request/Identity al Access-Accept. En cada paso mira quién habla, qué lleva el mensaje, qué puede leer el punto de acceso y qué puede leer alguien que escucha el aire. Fíjate en el certificado del cliente: en qué versión se lee y en cuál no.
>
> Simplificado: los tamaños son de una cadena de certificados típica (unos 3.600 bytes del servidor) y los pedazos, de 1.024 bytes. La clave que se muestra al final es inventada.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html#09-lab-1

## PEAP: un túnel TLS y adentro MS-CHAPv2

EAP-TLS pide un certificado en cada equipo. Muchas empresas, sobre todo las que ya tienen **Active Directory**, el directorio de Microsoft donde viven los usuarios y las contraseñas, prefirieron otro camino: que solo el servidor tenga certificado y que el usuario entre con la misma contraseña que usa para abrir su sesión de Windows. Para eso nació **PEAP** (*Protected EAP*, EAP protegido), escrito por Microsoft, Cisco y RSA a comienzos de los dos mil. No llegó a ser RFC: lo describe una especificación pública de Microsoft y un borrador del IETF que quedó como referencia. Es el tipo EAP 25.

PEAP funciona en dos fases:

- **Fase 1, el túnel.** La laptop y el servidor hacen un saludo TLS, pero solo el servidor presenta certificado. Al terminar hay un túnel cifrado entre la laptop y el servidor AAA, que atraviesa el punto de acceso sin que este pueda leerlo.
- **Fase 2, adentro del túnel.** Por ese túnel corre **otra** conversación EAP, casi siempre **EAP-MSCHAPv2**: el desafío y respuesta de Microsoft que vimos en el [capítulo 2](https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html). El usuario prueba que conoce su contraseña sin mandarla, y el servidor contesta con su propia prueba de que también la conoce.

La identidad también tiene dos capas. Afuera, en el EAP-Response/Identity, va `anonymous@fibraejemplo.example`; adentro del túnel, donde nadie la ve, va la identidad verdadera, `graciela@fibraejemplo.example`. Así, un espía en el aire sabe que alguien de Fibra Ejemplo se conectó, pero no quién.

PEAP es el método más común en redes corporativas porque lo traen todos los sistemas operativos y porque reutiliza lo que la empresa ya tiene: el directorio y sus contraseñas. Su debilidad es la que vimos en el capítulo 2: **MS-CHAPv2 está roto**. Quien capture un desafío y su respuesta puede reducir el problema a encontrar una sola clave DES, algo que hoy es cuestión de horas con equipo especializado, sin importar lo larga que sea la contraseña. Dentro del túnel eso no importa, porque el espía no ve el MS-CHAPv2. Fuera del túnel, o dentro de un túnel con el impostor, importa todo.

PEAP agrega una protección más: el **enlace criptográfico** (*cryptobinding*), un valor que demuestra que la fase 1 y la fase 2 ocurrieron con el mismo servidor. Sin él, alguien podría reenviar la conversación interna por otro túnel. Conviene exigirlo cuando el servidor y los equipos lo soportan.

*Diagrama: **Cuatro métodos, uno dentro de otro.** Cada columna es un método, dibujado como cajas anidadas de afuera hacia adentro. Afuera de todo, la red local o el aire, donde se ve la identidad externa. En EAP-TLS, la caja de adentro es el saludo TLS con certificado en los dos lados, y ahí termina. En PEAP y en EAP-TTLS, la caja TLS solo tiene certificado del servidor y adentro va una segunda conversación: MS-CHAPv2 en PEAP, PAP en EAP-TTLS. En TEAP, el túnel lleva dos conversaciones seguidas, primero la del equipo y después la del usuario, unidas por un enlace criptográfico. Abajo de cada columna, qué tiene que guardar el servidor para verificar.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html#09-diagrama-2))

## EAP-TTLS: el túnel con PAP adentro

**EAP-TTLS** (*Tunneled TLS*, TLS con túnel; [RFC 5281](https://www.rfc-editor.org/rfc/rfc5281), tipo EAP 21) tiene la misma idea que PEAP, pero es más flexible adentro: en lugar de una segunda conversación EAP, el túnel lleva **atributos** con el mismo formato de RADIUS. Eso le permite llevar métodos viejos que no son EAP: CHAP, MS-CHAPv2 o el más simple de todos, **PAP** (*Password Authentication Protocol*, protocolo de autenticación por contraseña), donde la contraseña viaja tal cual.

Mandar la contraseña tal cual suena mal, pero adentro de un túnel bien validado tiene una ventaja enorme, la del dilema del almacén del capítulo 2. Con MS-CHAPv2, el servidor tiene que guardar la contraseña en claro o su **hash NT**, que para un atacante vale lo mismo que la contraseña. Con PAP dentro de TTLS, el servidor recibe la contraseña y la puede comprobar como lo hace cualquier sitio web moderno: contra un **hash lento** como bcrypt o Argon2, o pasándosela al directorio con un **LDAP bind** (*Lightweight Directory Access Protocol*, el protocolo para consultar directorios, que el [capítulo 14](https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html) trata a fondo). El servidor nunca necesita guardar nada que sirva para entrar en otro lado.

Por eso EAP-TTLS con PAP es la opción preferida de muchas universidades y de los directorios que no son de Microsoft. Su debilidad es el reverso de esa ventaja: si el túnel se abre con un impostor, el impostor recibe **la contraseña en claro**, sin necesidad de romper nada.

### Un aviso sobre la palabra «túnel»

En PEAP y en EAP-TTLS, el túnel termina en el servidor AAA, no en el punto de acceso. Cuando hay proxies en el camino, como en las federaciones del [capítulo 11](https://aaramirez.github.io/radius-y-aaa/11-federaciones.html), el túnel atraviesa todos los proxies y termina en el servidor de la casa del usuario. Ningún proxy intermedio ve la contraseña. Esa es una de las razones por las que los túneles hicieron posible que universidades de todo el mundo compartieran su Wi-Fi.

## TEAP y EAP-FAST: el equipo y el usuario en la misma conexión

Hay una pregunta que ni PEAP ni EAP-TTLS responden bien: **¿la laptop es de la empresa?** Con PEAP, cualquier equipo con la contraseña de Graciela entra como Graciela, sea su laptop corporativa o la computadora de un cibercafé. Con EAP-TLS se sabe qué equipo es, pero no quién lo está usando. Muchas empresas resolvían esto autenticando dos veces: el equipo al encenderse, con su certificado, y el usuario al iniciar sesión, con su contraseña. Son dos conexiones distintas, y RADIUS no tiene manera de saber que la segunda vino del mismo equipo que la primera.

**TEAP** (*Tunnel Extensible Authentication Protocol*, protocolo EAP con túnel; tipo EAP 55) lo resuelve con un túnel que lleva **varias conversaciones encadenadas**: primero el equipo prueba quién es (con su certificado), luego el usuario (con su contraseña o con su propio certificado), y un enlace criptográfico ata las dos al mismo túnel. El servidor puede decidir con las dos respuestas a la vez: «equipo de la empresa y usuaria del NOC» entra a la red del NOC; «usuaria del NOC en un equipo desconocido» entra a la red de invitados. A esta idea se le llama **encadenamiento EAP** (*EAP chaining*).

TEAP se publicó en 2014 como [RFC 7170](https://www.rfc-editor.org/rfc/rfc7170) y en febrero de 2026 se reemplazó por la **[RFC 9930](https://www.rfc-editor.org/rfc/rfc9930)**, que corrige errores de la primera versión que hacían que distintas implementaciones no se entendieran. Windows lo incluye desde 2020 y lo soportan FreeRADIUS y las plataformas comerciales de control de acceso.

**EAP-FAST** (*Flexible Authentication via Secure Tunneling*, autenticación flexible por túnel seguro; [RFC 4851](https://www.rfc-editor.org/rfc/rfc4851), tipo 43) es el antecesor de TEAP, creado por Cisco. Su particularidad era que podía abrir el túnel sin certificado de servidor, con una credencial previa llamada **PAC** (*Protected Access Credential*, credencial de acceso protegido) que se repartía la primera vez. Hoy se ve en redes con equipos de Cisco más antiguos; para una red nueva, TEAP ocupa su lugar.

Un último detalle técnico: la **[RFC 9427](https://www.rfc-editor.org/rfc/rfc9427)** (2023) define cómo usar PEAP, EAP-TTLS, EAP-FAST y TEAP sobre TLS 1.3, lo mismo que la [RFC 9190](https://www.rfc-editor.org/rfc/rfc9190) hizo para EAP-TLS. La versión de TLS es una casilla más que revisar en el servidor y en los equipos.

## El error clásico: no validar el certificado del servidor

Volvamos al estacionamiento de la sede. La red `FibraEjemplo-Sede` falsa es un **gemelo malvado** (*evil twin*): un punto de acceso con el mismo nombre que el verdadero, más cerca y con más señal, conectado a un servidor RADIUS del atacante. Las laptops y los teléfonos buscan su red por el nombre y eligen la que se oye mejor. Un teléfono que pasa por el estacionamiento se asocia al gemelo y empieza su EAP como siempre.

Lo que pasa después depende de **una sola casilla**: si el teléfono comprueba el certificado del servidor.

- **Sin validar.** El gemelo presenta un certificado cualquiera, hecho por el atacante esa mañana. El teléfono no lo mira, abre el túnel con el impostor y le entrega lo que tenga adentro: con PEAP, el desafío y la respuesta MS-CHAPv2, que el atacante rompe después en su casa; con EAP-TTLS y PAP, directamente la contraseña.
- **Validando.** El teléfono comprueba dos cosas: que el certificado esté firmado por la CA que configuró la empresa, y que el nombre del servidor sea el esperado, `aaa.fibraejemplo.example`. El certificado del atacante falla las dos, el teléfono corta el saludo y el atacante se queda sin nada.
- **Con EAP-TLS.** Aunque el teléfono no validara, no hay contraseña que robar. Pero validar sigue siendo necesario: sin validación, el teléfono podría quedar conectado a la red del atacante y darle tráfico.

*Diagrama: **El gemelo malvado en el estacionamiento.** A la izquierda, el teléfono de un empleado. Arriba, el camino verdadero: el punto de acceso de la sede y el servidor `aaa-1`, con el certificado firmado por la CA de Fibra Ejemplo. Abajo, el camino falso: un punto de acceso del atacante con el mismo nombre de red y una señal más fuerte, conectado a un RADIUS propio con un certificado hecho por él. En el centro, la casilla que decide: si el teléfono valida la CA y el nombre del servidor, la flecha hacia el gemelo se corta; si no valida, el túnel se abre con el impostor y por él sale el desafío MS-CHAPv2 (con PEAP) o la contraseña (con EAP-TTLS y PAP).* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html#09-diagrama-3))

¿Por qué tantas redes no validan? Porque es lo más cómodo. Cuando un usuario configura el Wi-Fi a mano, muchos sistemas muestran un aviso del tipo «¿confías en este certificado?», y la gente aprieta «Aceptar» igual que acepta las cookies. Otros sistemas, si nadie configura la CA, aceptan el primer certificado que ven y lo recuerdan (*trust on first use*, confiar en el primer uso), lo que protege después pero no el primer día. Y algunos administradores, para que «funcione con todos los equipos», publican instrucciones que dicen literalmente «en la opción Certificado de CA, elija No validar».

El remedio es configurar la validación **desde la empresa**, no dejarla en manos del usuario: un perfil de Wi-Fi que llega a cada equipo con la CA correcta y el nombre exacto del servidor, por la herramienta de administración de equipos o con un instalador como el que usa eduroam, que verás en el capítulo 11. **WPA3-Enterprise** (*Wi-Fi Protected Access 3*, la versión 3 de la certificación de seguridad del Wi-Fi) apunta en la misma dirección: exige que el equipo valide el certificado del servidor y define cuándo se puede dejar que el usuario lo acepte a mano, una opción llamada **UOSC** (*User Override of Server Certificate*, anulación del certificado del servidor por el usuario), que el propio certificado del servidor puede prohibir.

Ponte del lado del atacante en un laboratorio simulado: el gemelo existe solo en la página.

> **Laboratorio interactivo: El punto de acceso falso**
>
> Monta un gemelo malvado de la red `FibraEjemplo-Sede` y elige cómo está configurado el teléfono de un empleado: PEAP sin validar, PEAP validando, EAP-TTLS con PAP sin validar o EAP-TLS. Prueba también qué pasa si el usuario acepta el aviso del certificado. Mira qué obtiene el atacante en cada caso y cuánto le cuesta convertirlo en una contraseña.
>
> Laboratorio simulado: el gemelo malvado existe solo en esta página. Los tiempos para romper MS-CHAPv2 son órdenes de magnitud, no mediciones.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html#09-lab-2

### Práctica (en la terminal): EAP-TLS y el servidor falso con el código de ejemplo

Vas a usar el proyecto de ejemplo del curso (`aaa-ejemplo`, que se descarga de la portada del curso, con su entorno de Python instalado como dice su `README.md`). Su recorrido EAP-TLS hace un saludo TLS de verdad entre una laptop y `aaa-1` simulados, con certificados de una CA de laboratorio, y muestra cada mensaje como lo vería el punto de acceso. No usa la red: todo pasa dentro del programa. En la carpeta `aaa-ejemplo`, con el entorno activado:

```
python -m eap.recorrido_tls
python -m eap.recorrido_tls --tls12
python -m eap.recorrido_tls --servidor-falso
python -m eap.recorrido_tls --servidor-falso --sin-validar
python -m cap09.solucion
```

1. Corre el recorrido con TLS 1.3 y después con TLS 1.2. Cuenta los pedidos RADIUS y busca la línea que dice si un espía ve el certificado de la laptop.
2. Corre las dos versiones con servidor falso: primero la laptop valida el certificado; después no.
3. Corre la solución del capítulo, que repite lo mismo con PEAP.

**Qué observar:** con TLS 1.2 el certificado de la laptop viaja sin cifrar y con TLS 1.3, no; los pedazos llevan las banderas de largo y de «hay más», y al final de TLS 1.3 aparece el byte `0x00`. Con el servidor falso y la validación activa, la laptop corta con «unable to get local issuer certificate» (no conoce a quien firmó ese certificado) y no entrega nada. Sin validar, se une a la red del atacante: con EAP-TLS no regala ninguna contraseña, pero con PEAP, como muestra la solución, entrega su MS-CHAPv2, y un diccionario encuentra la contraseña débil.

Mira ahora qué hace tu propia computadora cuando el nombre del servidor no coincide. Lo vas a probar con un sitio web, porque el certificado de un servidor web y el de un servidor RADIUS se validan igual.

### Práctica (en la terminal): Valida un certificado como lo hace el suplicante

Vas a usar **openssl**, la herramienta de línea de comandos de TLS, para abrir un saludo TLS con un servidor público y pedirle que valide el certificado contra el nombre esperado. En Windows usa la terminal **Git Bash**, que trae openssl. Solo te conectas a un sitio web público, como lo haría tu navegador.

```
# Windows (Git Bash), macOS y Linux
openssl s_client -connect www.rfc-editor.org:443 -servername www.rfc-editor.org -verify_hostname www.rfc-editor.org -brief </dev/null
openssl s_client -connect www.rfc-editor.org:443 -servername www.rfc-editor.org -verify_hostname aaa.fibraejemplo.example -brief </dev/null
openssl s_client -connect www.rfc-editor.org:443 -servername www.rfc-editor.org -verify_hostname aaa.fibraejemplo.example -verify_return_error -brief </dev/null
```

1. Corre el primer comando: le pides a openssl que compruebe que el certificado sea del nombre correcto. Anota la línea `Verification:`.
2. Corre el segundo: ahora le dices que esperas hablar con `aaa.fibraejemplo.example`. Anota el error y fíjate si la conexión se establece igual.
3. Corre el tercero, que agrega `-verify_return_error`: «si la validación falla, corta».

**Qué observar:** en el primero, `Verification: OK` y la cadena firmada por una CA pública. En el segundo aparece `verify error:num=62:hostname mismatch` («el nombre no coincide») y, sin embargo, la línea siguiente dice `CONNECTION ESTABLISHED`: openssl avisa pero sigue, exactamente como un suplicante mal configurado que muestra un aviso y deja pasar. En el tercero el saludo se corta con `certificate verify failed`: así se comporta un suplicante bien configurado frente a un gemelo malvado. Las palabras exactas cambian un poco según la versión de openssl.

## Repartir certificados a cientos de equipos

Validar el certificado del servidor y, sobre todo, usar EAP-TLS, obliga a tener una **PKI** (*Public Key Infrastructure*, infraestructura de clave pública): quién emite los certificados, cómo llegan a cada equipo, cuándo vencen y cómo se anulan. Para la red interna no hace falta, ni conviene, comprar certificados a una CA pública: cualquier persona puede comprar un certificado público para un nombre propio, y una laptop que confía en «cualquier CA pública» confiaría también en el certificado del atacante para `wifi-gratis.example`. Lo correcto es una **CA propia** (*private CA*) de la empresa, en la que solo confían los equipos de la empresa.

En Fibra Ejemplo, Irene y Graciela montan la PKI así:

- **Una CA raíz** que vive apagada, guardada fuera de línea, y que solo firma a la CA que trabaja.
- **Una CA emisora** que firma los certificados del día a día: el de `aaa-1` y `aaa-2` (con el nombre `aaa.fibraejemplo.example`) y el de cada laptop y teléfono de la empresa. Todos los certificados de los ejemplos del curso son de laboratorio.
- **Inscripción automática** (*auto-enrollment*): cada equipo pide su certificado solo, sin que nadie copie archivos. Hay varios protocolos públicos para eso: **SCEP** (*Simple Certificate Enrollment Protocol*, protocolo simple de inscripción de certificados, [RFC 8894](https://www.rfc-editor.org/rfc/rfc8894)), **EST** (*Enrollment over Secure Transport*, inscripción sobre transporte seguro, [RFC 7030](https://www.rfc-editor.org/rfc/rfc7030)) y las políticas de grupo del directorio de Microsoft. En los teléfonos y las laptops administrados, una herramienta de **gestión de dispositivos móviles** (*Mobile Device Management*, MDM) entrega en un solo paquete el certificado, la CA y el perfil de Wi-Fi con la validación ya puesta.
- **Renovación** antes de vencer, automática, con avisos para los equipos que no se renuevan.
- **Revocación** (*revocation*): cuando se pierde una laptop, su certificado se anula. El servidor AAA lo sabe consultando la lista de certificados revocados (**CRL**, *Certificate Revocation List*) o preguntando por **OCSP** (*Online Certificate Status Protocol*, protocolo de estado de certificados en línea).

*Diagrama: **La vida de un certificado de equipo.** De izquierda a derecha: la CA raíz, fuera de línea, firma una sola vez a la CA emisora; la laptop nueva genera su clave privada, que nunca sale de ella, y pide un certificado por inscripción automática; la CA emisora lo firma y la herramienta de administración entrega también la CA y el perfil de Wi-Fi. Con eso la laptop hace EAP-TLS contra `aaa-1`. Abajo, el ciclo que no se puede olvidar: la renovación antes de vencer y la revocación cuando el equipo se pierde, que `aaa-1` consulta en cada autenticación.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html#09-diagrama-4))

> **Un caso real.** Un operador FTTH de la región renovó un viernes el certificado de su servidor RADIUS corporativo, que vencía el lunes. El nuevo lo emitió otra CA, porque la anterior había cambiado de proveedor. El lunes a las ocho, los equipos que validaban bien el certificado (justamente los mejor configurados) se negaron a conectarse al Wi-Fi: la CA nueva no estaba en sus perfiles. Los que no validaban nada se conectaron sin problema. La mesa de ayuda pasó la mañana diciendo «acepte el aviso», es decir, enseñando a la gente a caer en un gemelo malvado. La lección tiene dos partes: la CA del servidor se cambia distribuyendo **antes** la nueva a todos los perfiles, con semanas de margen, y el vencimiento del certificado del servidor se vigila como una alarma del NOC, no como una fecha en un calendario personal.

## Cuál elegir según la empresa, los equipos y el riesgo

No hay un método mejor para todos. Hay preguntas que ordenan la decisión:

| Pregunta | Si la respuesta es sí | Método que encaja |
|---|---|---|
| ¿Los equipos son de la empresa y están administrados? | Se puede repartir un certificado a cada uno | **EAP-TLS**, con TLS 1.3 si los equipos lo soportan |
| ¿Hay que saber a la vez qué equipo y qué persona? | Equipo de la empresa y usuario del directorio | **TEAP** con encadenamiento |
| ¿El directorio es Active Directory y los equipos son de todo tipo? | Contraseña del directorio, sin certificado en cada equipo | **PEAP** con MS-CHAPv2, con validación obligatoria por perfil |
| ¿Las contraseñas deben guardarse con *hash* lento o validarse con LDAP? | El servidor necesita ver la contraseña | **EAP-TTLS** con PAP, con validación obligatoria por perfil |
| ¿Es una red pública o de invitados? | No hay credenciales de la empresa | Ninguno de estos: portal de invitados o federación (capítulo 11) |

En la sede de Fibra Ejemplo, Irene decide un plan en dos etapas. Las laptops y teléfonos de la empresa pasan a EAP-TLS, con certificados que reparte la herramienta de administración. Mientras tanto, la red sigue aceptando PEAP para los equipos que todavía no tienen certificado, pero solo con perfiles que obligan a validar `aaa.fibraejemplo.example`, y los PEAP entran a una VLAN con menos permisos. La meta es apagar PEAP en un año. Las impresoras y las cámaras, que no saben hacer nada de esto, son tema del capítulo siguiente.

> **En la práctica.** Cuando alguien llama a la mesa de ayuda porque «el Wi-Fi me pide aceptar un certificado», la respuesta correcta casi nunca es «acéptelo». Si el equipo es de la empresa, el aviso significa que su perfil no tiene la CA o que algo cambió en el servidor, y hay que revisarlo. Si el aviso aparece en un lugar raro (el estacionamiento, un café cercano), puede ser un gemelo malvado: se le pide a la persona que no acepte y se avisa a seguridad. En el servidor AAA, las autenticaciones que empiezan y nunca terminan, con el saludo TLS cortado por el cliente, son la huella de equipos que rechazan el certificado: un pico de esas después de un cambio dice que el cambio rompió algo.

La idea con la que cierra este capítulo es simple de decir y fácil de olvidar: **un túnel cifra la conversación, pero no dice con quién se habla. Lo dice el certificado del servidor, y alguien tiene que mirarlo.**

### Pruébate

- **¿Qué diferencia de fondo hay entre EAP-TLS y PEAP?**
  Respuesta: En EAP-TLS los dos lados prueban su identidad con certificados y no viaja ninguna contraseña; en PEAP solo el servidor tiene certificado, se abre un túnel TLS y adentro el usuario prueba su contraseña con MS-CHAPv2.
- **¿Por qué con TLS 1.3 el certificado del cliente ya no se ve en el aire?**
  Respuesta: Porque en TLS 1.3 los dos lados tienen una clave desde el primer mensaje del servidor y cifran todo lo que sigue, incluidos los certificados, sin rondas extra; con TLS 1.2 el certificado del cliente viaja sin cifrar.
- **¿Qué ventaja tiene EAP-TTLS con PAP para guardar las contraseñas?**
  Respuesta: El servidor recibe la contraseña dentro del túnel y puede compararla con un *hash* lento como bcrypt o validarla con el directorio por LDAP, sin guardar la contraseña en claro ni su hash NT.
- **Un teléfono con PEAP se conecta a un gemelo malvado y no valida el certificado. ¿Qué obtiene el atacante?**
  Respuesta: El desafío y la respuesta MS-CHAPv2 del usuario, que puede romper después fuera de línea porque MS-CHAPv2 se reduce a una sola clave DES.
- **¿Qué dos cosas debe comprobar el suplicante del certificado del servidor?**
  Respuesta: Que esté firmado por la CA que configuró la empresa y que el nombre sea el del servidor esperado, como `aaa.fibraejemplo.example`.
- **¿Qué problema resuelve TEAP que PEAP no resuelve?**
  Respuesta: Autenticar en la misma conexión al equipo y al usuario, unidos por un enlace criptográfico, para decidir con las dos identidades a la vez.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué es un certificado comodín (*wildcard*) y por qué no se recomienda para el servidor RADIUS?
   Pista: busca «wildcard certificate EAP server RADIUS».
2. ¿Qué es el secreto hacia adelante (*forward secrecy*) en TLS y qué tiene que ver con las claves efímeras?
   Pista: busca «perfect forward secrecy ECDHE».
3. ¿Qué es un módulo TPM y cómo protege la clave privada de una laptop para EAP-TLS?
   Pista: busca «TPM key attestation certificado de equipo».
4. ¿Qué son las extensiones *Extended Key Usage* de un certificado y cuáles se esperan en un servidor RADIUS?
   Pista: busca «EKU server authentication EAP certificate».
5. ¿Cómo funciona OCSP *stapling* y por qué ayuda cuando el equipo todavía no tiene red?
   Pista: busca «OCSP stapling EAP-TLS [RFC 9190](https://www.rfc-editor.org/rfc/rfc9190)».

### Para saber más

- [RFC 9190: EAP-TLS 1.3 (inglés)](https://www.rfc-editor.org/rfc/rfc9190) · norma
- [RFC 5216: The EAP-TLS Authentication Protocol (inglés)](https://www.rfc-editor.org/rfc/rfc5216) · norma
- [RFC 5281: EAP-TTLSv0 (inglés)](https://www.rfc-editor.org/rfc/rfc5281) · norma
- [RFC 9930: TEAP versión 1 (inglés)](https://www.rfc-editor.org/rfc/rfc9930) · norma
- [RFC 9427: métodos EAP basados en TLS con TLS 1.3 (inglés)](https://www.rfc-editor.org/rfc/rfc9427) · norma
- [Cambios de EAP en Windows 11, con la validación del certificado en WPA3-Enterprise (Microsoft)](https://learn.microsoft.com/windows-server/networking/technologies/extensible-authentication-protocol/windows-11-changes) · referencia

---

# 802.1X: la puerta en el Wi-Fi empresarial y en el puerto del switch

*En la sede de Fibra Ejemplo, enchufar un cable o estar cerca de una antena no da acceso a nada. El puerto empieza cerrado y solo se abre después de que EAP termina bien. Este capítulo cuenta cómo funciona esa puerta en el Wi-Fi y en el switch, qué pasa con lo que no sabe autenticarse y qué hace la red cuando RADIUS no contesta.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html.

Un martes a las once, un visitante espera en la sala de reuniones del tercer piso de la sede de Fibra Ejemplo. Aburrido, ve una toma de red en la pared, saca un cable de su mochila y conecta su laptop. La luz del puerto se enciende, pero la laptop no recibe dirección: el switch no deja pasar nada. A los pocos segundos aparece en la pantalla una red de invitados con un portal que le pide un código de la recepción. En el mismo piso, la impresora conectada a otra toma idéntica imprime sin problemas, y la laptop de Graciela, enchufada en su escritorio, entró a su red en dos segundos sin que ella escribiera nada.

Tres tomas iguales, tres resultados distintos. La diferencia no está en el cable: está en una norma que decide **qué se conecta antes de dejarlo hablar**. Es **IEEE 802.1X**, el control de acceso a la red por puerto, y es la que convierte cada toma de la pared y cada antena del techo en una puerta con portero. En los capítulos [8](https://aaramirez.github.io/radius-y-aaa/08-eap.html) y [9](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html) vimos el sobre (EAP) y las cartas (EAP-TLS, PEAP, EAP-TTLS). Aquí vemos la puerta donde se usan.

> **Imagínalo así.** Piensa en la entrada de un edificio con torniquete. El torniquete empieza trabado. Junto a él hay un intercomunicador: el visitante habla, el guardia del torniquete no decide nada, solo pasa la conversación a la oficina de seguridad del último piso, que tiene la lista de quién puede entrar. Si la oficina dice «sí, y va al piso 3», el torniquete se destraba y la tarjeta del ascensor marca el piso 3. Si dice «no», el torniquete sigue trabado. Y para el repartidor que no tiene tarjeta, hay una regla aparte: se lo reconoce por el uniforme. Pero un uniforme se puede copiar.

## El trío de 802.1X: suplicante, autenticador y servidor

**802.1X** es una norma del **IEEE** (*Institute of Electrical and Electronics Engineers*, Instituto de Ingenieros Eléctricos y Electrónicos), la organización que escribe las normas de las redes locales: Ethernet es la 802.3 y Wi-Fi, la 802.11. La primera versión de 802.1X es de 2001 y la vigente, de 2020. Su idea cabe en una frase: **un puerto de red no deja pasar tráfico hasta que el equipo conectado se autentica**. Define tres papeles, los mismos del torniquete:

- El **suplicante** (*supplicant*): el programa del equipo que quiere entrar. Lo traen Windows, macOS, Linux, Android e iOS, y en Linux suele ser `wpa_supplicant`.
- El **autenticador** (*authenticator*): el equipo de red que controla la puerta. En Wi-Fi es el punto de acceso, como `AP-SEDE-07`; en el cable, el switch, como `SW-SEDE-3`. No decide: pasa la conversación y obedece.
- El **servidor de autenticación** (*authentication server*): el que decide, casi siempre un servidor RADIUS. En la sede son `aaa-1` y `aaa-2`.

Lo interesante es el puerto. 802.1X divide cada puerto en dos puertas lógicas. La **puerta no controlada** (*uncontrolled port*) siempre está abierta, pero solo deja pasar los mensajes de autenticación. La **puerta controlada** (*controlled port*) lleva todo lo demás, el tráfico de verdad, y empieza **cerrada**. Cuando el servidor dice «sí», el autenticador la abre y, si la respuesta trae una VLAN, la pone en esa VLAN. Cuando la sesión termina, o cuando el servidor manda un CoA de desconexión (el [capítulo 6](https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html)), la cierra otra vez.

*Diagrama: **Un puerto, dos puertas.** A la izquierda, la laptop con su suplicante. En el centro, el switch `SW-SEDE-3`, con el puerto 14 dibujado como dos puertas: arriba, la puerta no controlada, siempre abierta, por la que solo pasa EAPOL; abajo, la puerta controlada, cerrada con un candado, por la que pasaría todo lo demás (DHCP, la web, el correo). A la derecha, `aaa-1`, al que el switch le pasa la conversación por RADIUS. Abajo, el mismo puerto después de un Access-Accept: la puerta controlada abierta y conectada a la VLAN 110 de empleados.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html#10-diagrama-1))

## EAPOL: EAP sobre la red local, antes de tener dirección IP

Hay un problema de huevo y gallina. Para autenticarse, la laptop tiene que conversar; pero la laptop todavía no tiene dirección IP, porque para pedirla tendría que pasar por la puerta cerrada. 802.1X lo resuelve con **EAPOL** (*EAP over LAN*, EAP sobre la red local): EAP metido directamente en tramas Ethernet o Wi-Fi, sin IP de por medio. Las tramas EAPOL se reconocen por su **tipo de trama** (*EtherType*) `0x888E` y van dirigidas a una dirección especial, `01:80:C2:00:00:03`, que los switches no reenvían: la conversación se queda entre la laptop y el primer equipo de red.

EAPOL tiene pocos tipos de mensaje, y con ellos alcanza:

| Tipo | Nombre | Para qué |
|---|---|---|
| 0 | EAPOL-Packet | Lleva un mensaje EAP adentro: identidad, método, éxito o fracaso |
| 1 | EAPOL-Start | El suplicante dice «estoy aquí, autentícame», sin esperar a que le pregunten |
| 2 | EAPOL-Logoff | El suplicante dice «me voy»; el autenticador cierra la puerta |
| 3 | EAPOL-Key | Lleva las claves: el saludo de cuatro pasos del Wi-Fi |
| 5 | EAPOL-MKA | Las claves de MACsec, el cifrado del cable (no lo usa la sede) |

La conversación completa junta lo de los capítulos anteriores: EAPOL entre la laptop y el punto de acceso, RADIUS entre el punto de acceso y `aaa-1`, y al final la clave y la VLAN.

*Diagrama: **802.1X en el Wi-Fi de la sede, de la asociación a la dirección IP.** Cuatro participantes: la laptop de Andrés, `AP-SEDE-07`, `aaa-1` y el servidor DHCP de la VLAN; el tiempo corre hacia abajo. ① La laptop se asocia a la red `FibraEjemplo-Sede` (802.11, sin cifrar todavía). ② Manda un EAPOL-Start. ③ y ④ Pedido y respuesta de identidad, y el punto de acceso arma el Access-Request. ⑤ Las rondas del método (EAP-TLS) en EAPOL de un lado y en Access-Challenge del otro. ⑥ `aaa-1` contesta Access-Accept con la VLAN y la clave maestra (MSK) cifrada. ⑦ El punto de acceso entrega el EAP-Success. ⑧ Los cuatro mensajes EAPOL-Key del saludo de cuatro pasos. ⑨ Recién ahora se abre la puerta controlada y la laptop pide su dirección por DHCP. A la derecha, las fases: asociación, autenticación, claves y red.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html#10-diagrama-2))

### Práctica (en la terminal): Mira cómo se autentica tu Wi-Fi

Vas a pedirle a tu sistema operativo el detalle de la red Wi-Fi a la que estás conectado, sin cambiar nada. Si tu computadora tiene Wi-Fi y estás en tu casa, verás una red con contraseña; si estás en una oficina o en una universidad, probablemente una red con 802.1X.

```
# Windows (PowerShell)
netsh wlan show interfaces
netsh wlan show profiles

# macOS
system_profiler SPAirPortDataType

# Linux
nmcli -f NAME,TYPE,DEVICE connection show --active
nmcli -f 802-11-wireless-security.key-mgmt,802-1x.eap,802-1x.anonymous-identity connection show "NOMBRE-DE-LA-RED"
```

1. Busca la línea de autenticación o seguridad: en Windows, *Autenticación*; en macOS, *Security*; en Linux, `key-mgmt`.
2. En Windows, `show profiles` lista las redes que tu equipo recuerda: fíjate si alguna dice algo distinto de una clave compartida.
3. En Linux, cambia `NOMBRE-DE-LA-RED` por el nombre que te dio el primer comando.

**Qué observar:** en una red de casa verás «WPA2-Personal», «WPA3-Personal» o, en Linux, `wpa-psk` o `sae`: todos los equipos usan la misma contraseña. En una red con 802.1X verás «WPA2-Enterprise» o «WPA3-Enterprise» (`wpa-eap` en Linux) y, si la red está bien configurada, el método EAP (`tls`, `peap` o `ttls`) y una identidad anónima. La palabra *Enterprise* es la marca de que detrás hay EAP y un servidor RADIUS.

## Wi-Fi WPA2 y WPA3-Enterprise: de la clave de EAP al saludo de cuatro pasos

En el Wi-Fi de una casa, todos los equipos comparten una contraseña. De ella sale una **clave maestra** (*Pairwise Master Key*, PMK) que es **la misma para todos**, y cada vez que un equipo se conecta, el router y el equipo hacen el **saludo de cuatro pasos** (*four-way handshake*) para fabricar con esa PMK una clave nueva solo para esa conexión. El capítulo [«El Wi-Fi de la casa»](https://aaramirez.github.io/telco/25-el-wi-fi-de-la-casa.html) de «Cómo funciona un telco» cuenta ese saludo, WPA2, WPA3 y SAE. Aquí solo importa la diferencia: con una contraseña compartida, **cualquiera que la conozca y capture el saludo de un compañero puede calcular su clave de cifrado** y leer su tráfico.

**WPA2-Enterprise** y **WPA3-Enterprise** (*Wi-Fi Protected Access*, acceso protegido Wi-Fi; las certificaciones de la **Wi-Fi Alliance**, la asociación de fabricantes que certifica los equipos) cambian el origen de la PMK: ya no sale de una contraseña compartida, sale de **EAP**. Al final de cada EAP-TLS, PEAP o EAP-TTLS, la laptop y `aaa-1` tienen la misma MSK de 64 bytes, calculada por separado. `aaa-1` se la manda al punto de acceso en el Access-Accept, partida en dos atributos de fabricante de Microsoft, `MS-MPPE-Recv-Key` y `MS-MPPE-Send-Key`, y cifrada con el secreto RADIUS. Los dos lados toman los primeros 32 bytes de la MSK como PMK, y desde ahí el saludo de cuatro pasos es el mismo de siempre.

El saludo usa la PMK y dos números al azar, el **ANonce** del punto de acceso y el **SNonce** de la laptop, más las dos direcciones MAC, para fabricar la **PTK** (*Pairwise Transient Key*, clave transitoria de la pareja). La PTK se parte en tres: una clave para firmar los mensajes del saludo (**KCK**, *Key Confirmation Key*), otra para cifrar la entrega de la clave de grupo (**KEK**, *Key Encryption Key*) y la que cifra los datos (**TK**, *Temporal Key*). En el tercer mensaje, el punto de acceso entrega además la **GTK** (*Group Temporal Key*, clave temporal de grupo), la que se usa para los mensajes a todos.

*Diagrama: **De dónde sale la clave de cada uno.** Dos columnas. A la izquierda, Wi-Fi con contraseña compartida: la contraseña de la red da una sola PMK para todos los equipos, y cada uno fabrica su PTK con el saludo; quien conozca la contraseña y vea el saludo de otro puede calcular su PTK. A la derecha, WPA2 o WPA3-Enterprise: cada persona hace su propio EAP con `aaa-1`, que deja una MSK distinta para cada una; de ahí sale su PMK, y de la PMK, con el saludo de cuatro pasos, su PTK (partida en KCK, KEK y TK). Abajo, común a los dos: la GTK, la clave de grupo que entrega el punto de acceso a todos.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html#10-diagrama-3))

La consecuencia práctica es la que pedía Irene: **cada empleado termina con su propia clave**, y saber la clave de uno no sirve para leer a otro. Además, cuando una persona deja la empresa, se desactiva su cuenta o se revoca su certificado, y no hay que cambiar la contraseña del Wi-Fi a los otros 299.

Sigue la clave paso a paso. Elige a distintos empleados y compara.

> **Laboratorio interactivo: De EAP a la clave del Wi-Fi**
>
> Elige un empleado de la sede y sigue su clave: la MSK que deja EAP-TLS, la PMK que toman el punto de acceso y la laptop, los dos números al azar del saludo de cuatro pasos y la clave de cifrado que resulta. Cambia de empleado y mira que todo cambia. Después cambia a «contraseña compartida» y mira qué pasa con la PMK.
>
> Simplificado: la MSK es inventada y la derivación usa HMAC-SHA-256 en lugar de la función exacta de 802.11i, pero la estructura es la misma: MSK → PMK → PTK (KCK, KEK y TK) con los dos números al azar y las dos direcciones MAC.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html#10-lab-1

### Práctica (en la terminal): El saludo de cuatro pasos después de EAP-TLS

Usa la misma captura pública del capítulo 9 (`wpa-eap-tls.pcap.gz`, de la biblioteca de ejemplos de Wireshark). Si no la tienes, descárgala de nuevo. Solo abres un archivo.

```
# Windows (PowerShell)
curl.exe -L -o wpa-eap-tls.pcap.gz https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/wpa-eap-tls.pcap.gz

# macOS y Linux
curl -L -o wpa-eap-tls.pcap.gz https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/wpa-eap-tls.pcap.gz
```

1. Abre el archivo en Wireshark y escribe el filtro `eapol`.
2. Ubica el EAP-Success (trama 21) y las cuatro tramas EAPOL-Key que lo siguen (22 a 25).
3. En cada EAPOL-Key, abre **802.1X Authentication** y mira *Key Information*, *Key Nonce* y *Key MIC*.

**Qué observar:** el saludo empieza justo después del EAP-Success: sin EAP no hay PMK y sin PMK no hay saludo. El primer mensaje (del punto de acceso) trae un *Key Nonce* lleno, el ANonce, y el *Key MIC* en ceros, porque todavía no hay clave para firmar; el segundo trae el SNonce de la laptop y ya viene firmado; el tercero tiene las banderas *Install* y *Encrypted Key Data*, porque lleva la GTK cifrada con la KEK; el cuarto es la confirmación. Lo que sigue en la captura va cifrado con la TK: Wireshark lo muestra como datos protegidos, salvo que le des la clave. Los números de trama pueden variar si abres el archivo con otro filtro activo.

## WPA3-Enterprise de 192 bits y el roaming rápido entre puntos de acceso

WPA3-Enterprise tiene tres modos. El más común, **WPA3-Enterprise** a secas, es WPA2-Enterprise con dos obligaciones nuevas: la **protección de las tramas de gestión** (*Protected Management Frames*, PMF), que impide que un atacante desconecte equipos con tramas falsas de «adiós», y la validación del certificado del servidor que vimos en el capítulo 9. El **modo de transición** deja convivir equipos viejos y nuevos en la misma red. Y el **modo de 192 bits** (*WPA3-Enterprise 192-bit*) sube todo un escalón para organizaciones con requisitos altos, como gobiernos o bancos: obliga a usar EAP-TLS con curvas elípticas de 384 bits o RSA de 3.072 bits o más, cifra con **GCMP-256** y firma con HMAC-SHA-384. En ese modo la PMK sale de los primeros 48 bytes de la MSK en lugar de 32. Para la sede de Fibra Ejemplo, Irene elige WPA3-Enterprise normal con modo de transición mientras quedan laptops viejas.

El otro tema de este escalón es el **roaming** (itinerancia): Graciela camina por el pasillo con una videollamada abierta y su teléfono pasa de `AP-SEDE-07` a `AP-SEDE-08`. En una casa, cambiar de nodo cuesta repetir el saludo de cuatro pasos, unas decenas de milisegundos. En la sede, si cada cambio repitiera el EAP-TLS completo con `aaa-1`, serían diez o más idas y vueltas hasta el servidor, y la llamada se cortaría. Hay tres formas de evitarlo:

- **Cache de PMK** (*PMK caching*): si el teléfono vuelve a un punto de acceso por el que ya pasó, los dos recuerdan la PMK y saltan directo al saludo de cuatro pasos.
- **Cache oportunista** (*Opportunistic Key Caching*, OKC): el controlador de los puntos de acceso comparte la PMK entre todos ellos, así que basta haberse autenticado en uno. No es una norma del IEEE, pero la implementan muchos fabricantes.
- **802.11r** (*Fast BSS Transition*, transición rápida): la norma que prepara las claves de antemano en los puntos de acceso vecinos, de modo que el cambio no repite ni el EAP ni el saludo completo. «Cómo funciona un telco» lo cuenta para la casa; en la empresa es lo que hace posible una llamada de voz por Wi-Fi caminando por el edificio.

## El puerto del switch: uno o varios equipos por puerto

En el cable las cosas parecen más simples, porque una toma de pared es un solo puerto del switch. Pero detrás de una toma puede haber más de un equipo: el caso típico es el **teléfono IP**, que tiene un pequeño switch adentro y una segunda toma por la que se conecta la computadora del escritorio. Si el puerto solo admite un equipo, ¿quién entra?

Los switches ofrecen varios **modos de anfitrión** (*host modes*), con nombres que cambian según el fabricante pero ideas comunes:

- **Un solo equipo** (*single-host*): el primero que se autentica es el único que puede usar el puerto. Si aparece otra dirección MAC, el switch la bloquea o cierra el puerto. Es el más estricto.
- **Varios equipos con el primero** (*multi-host*): el primero se autentica y, desde ahí, el puerto queda abierto para cualquiera que venga detrás. Es cómodo y débil: alguien con un switch pequeño puede colgarse del equipo autenticado.
- **Un dominio de datos y uno de voz** (*multi-domain*): un equipo en la VLAN de voz (el teléfono) y uno en la de datos (la computadora), cada uno con su propia autenticación.
- **Cada equipo con su autenticación** (*multi-auth*): todos los que se conecten detrás del puerto se autentican por separado, cada uno con su VLAN o sus permisos.

En la sede, Graciela usa el modo de datos y voz en los escritorios. El teléfono IP aprende cuál es la VLAN de voz por **LLDP-MED** (*Link Layer Discovery Protocol, Media Endpoint Discovery*, el protocolo con que los equipos de una red local se presentan entre sí), se autentica y entra a la VLAN 150 de voz; la computadora de atrás hace su propio 802.1X y entra a la VLAN de su grupo. El servidor distingue al teléfono porque su respuesta trae un atributo del fabricante que dice «esto es voz».

## MAB: lo que no sabe hacer 802.1X, y por qué una MAC no es una identidad

La impresora del piso 3 no tiene suplicante. Tampoco las cámaras de seguridad, el control de acceso de las puertas, el aire acondicionado del centro de datos ni el reloj de marcar entrada. Si el puerto exige 802.1X, ninguno de esos equipos entra. Para ellos los switches tienen **MAB** (*MAC Authentication Bypass*, autenticación por dirección MAC, el nombre que popularizó Cisco y que hoy usan casi todos): si el equipo no contesta EAPOL, el switch toma su **dirección MAC**, el número de 48 bits grabado en su tarjeta de red, y se la presenta a RADIUS como si fuera un usuario.

*Diagrama: **MAB para la impresora del piso 3.** Tres participantes: la impresora, el switch `SW-SEDE-3` y `aaa-1`; el tiempo corre hacia abajo. ① La impresora se conecta y empieza a mandar tramas (por ejemplo, un pedido DHCP), que el switch no deja pasar. ② El switch le pide la identidad por EAPOL, una, dos, tres veces, y no recibe respuesta. ③ Pasado el tiempo de espera, el switch toma la MAC de la primera trama, `a0-b1-c2-d3-e4-f5`. ④ Manda un Access-Request con esa MAC como usuario y como contraseña. ⑤ `aaa-1` la busca en su lista de equipos registrados y contesta Access-Accept con la VLAN 140 de impresoras y el filtro `solo-impresion`. ⑥ El switch abre el puerto. Abajo, en naranja: lo que viajó como «contraseña» es la misma MAC, que cualquiera puede leer en una etiqueta o en una captura.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html#10-diagrama-4))

En la sede, la impresora del piso 3 está registrada en `aaa-1` con su MAC, `a0-b1-c2-d3-e4-f5`, en el grupo de impresoras: VLAN 140 y un filtro que solo deja hablar con el servidor de impresión. Funciona, y es necesario. Pero hay que decirlo claro: **una dirección MAC no es una identidad**. Está impresa en una etiqueta debajo de la impresora, viaja en claro en cada trama y cualquier laptop puede copiarla con un comando. MAB no autentica: **reconoce**. Por eso los equipos que entran por MAB van siempre a VLAN propias con permisos mínimos.

La defensa que acompaña a MAB es el **perfilado de equipos** (*device profiling*): el switch o la plataforma de control de acceso observan cómo se comporta el equipo y lo comparan con lo que dice ser. Una impresora pide su dirección con un conjunto de opciones DHCP propio de impresoras, se presenta por LLDP como impresora y su fabricante coincide con los primeros tres bytes de su MAC. Una laptop con Windows pide la dirección con otras opciones, abre conexiones a servidores de actualizaciones y tiene otro navegador. Si la MAC de la impresora aparece en un equipo que se comporta como laptop, la red la manda a cuarentena con un CoA.

Prueba el ataque en un laboratorio simulado: la impresora y la laptop existen solo en la página.

> **Laboratorio interactivo: Falsifica la MAC**
>
> Copia la dirección MAC de la impresora del piso 3 en una laptop y conéctala a otro puerto. Mira qué obtiene con MAB solo, con perfilado de equipos y con la impresora todavía conectada. Fíjate en qué dato delata a la laptop.
>
> Laboratorio simulado: la impresora, la laptop y el switch existen solo en esta página. Las listas de opciones DHCP son ejemplos típicos de cada tipo de equipo.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html#10-lab-2

### Práctica (en la terminal): MAB y perfilado contra el servidor de ejemplo

Vas a usar el proyecto de ejemplo del curso (`aaa-ejemplo`, que se descarga de la portada del curso, con su entorno de Python instalado como dice su `README.md`) para hacer, en tu propia computadora, lo que hace el switch `SW-SEDE-3` con 802.1X y con MAB. El cliente `radclient` del proyecto se presenta ante el servidor como si fuera el switch. Todo corre en `127.0.0.1` y los secretos son de laboratorio. Abre dos terminales en la carpeta `aaa-ejemplo`, con el entorno activado.

```
python -m radius.servidor
python -m radius.radclient auth rodrigo rodrigo-lab-2026 --nas SW-SEDE-3
python -m radius.radclient auth a0-b1-c2-d3-e4-f5 a0-b1-c2-d3-e4-f5 --nas SW-SEDE-3 --mac A0-B1-C2-D3-E4-F5
python -m radius.radclient auth 02-99-88-77-66-55 02-99-88-77-66-55 --nas SW-SEDE-3 --mac 02-99-88-77-66-55
python -m radius.servidor --perfilado
python -m radius.radclient auth a0-b1-c2-d3-e4-f5 a0-b1-c2-d3-e4-f5 --nas SW-SEDE-3 --mac A0-B1-C2-D3-E4-F5 --atributo W-Perfil-Equipo=laptop-windows
```

1. En la primera terminal, arranca el servidor `aaa-1` con la primera línea y déjalo corriendo.
2. En la segunda, corre las tres líneas siguientes: una persona, la impresora del piso 3 por MAB (usuario y contraseña son su MAC) y un equipo cuya MAC no está registrada.
3. Detén el servidor con Ctrl+C y arráncalo con `--perfilado`.
4. Corre la última línea: la MAC de la impresora, pero el switch dice, con un atributo de la marca W, que el equipo parece una laptop con Windows.

**Qué observar:** Rodrigo entra a la VLAN 120 del NOC; la impresora, a la VLAN 140 con el filtro `solo-impresion`; el equipo desconocido recibe un Access-Reject, y el switch lo mandaría a la VLAN de invitados. Con el perfilado activo, la misma MAC y la misma «contraseña» terminan en la VLAN 999 de cuarentena: el servidor comparó lo que esperaba de esa cuenta con lo que vio el switch. Si repites la última línea con el servidor sin `--perfilado`, la laptop entra a la VLAN de impresoras como si fuera la impresora: eso es MAB solo. El proyecto trae también `python -m eap.claves_wifi`, que recorre en la terminal el camino de la MSK a la clave de cifrado, como el laboratorio de arriba.

## VLAN de invitados, de cuarentena y la regla de respaldo cuando RADIUS no responde

Un puerto con 802.1X no tiene solo dos estados, abierto o cerrado. En la práctica tiene varios destinos posibles, y cada uno responde a una situación:

| Situación | Qué hace el switch | En la sede |
|---|---|---|
| Autenticación correcta | La VLAN y el filtro que diga la respuesta | 110 empleados, 120 NOC, 130 TI y seguridad, 150 voz |
| Equipo sin suplicante, MAC registrada | MAB y la VLAN de su grupo | 140 impresoras |
| Equipo sin suplicante ni MAC registrada | **VLAN de invitados** (*guest VLAN*) | 900 invitados, solo Internet, con portal |
| Autenticación fallida | Nada, o una **VLAN de fallo** (*auth-fail VLAN*) restringida | Nada: se rechaza |
| Equipo sospechoso | **VLAN de cuarentena** por CoA (capítulo 6) | 999 cuarentena |
| RADIUS no responde | **Regla de respaldo** (*critical VLAN*): una VLAN mínima para que la gente trabaje | 110 con el filtro básico |

La última fila merece atención, porque es la que decide qué pasa un mal día. Si `aaa-1` y `aaa-2` dejan de responder (una caída del centro de datos, un corte de la red de gestión, un certificado vencido), un switch sin regla de respaldo **deja a todos afuera**: los que ya estaban adentro siguen hasta que su sesión vence, pero cualquier equipo que se conecte de nuevo queda con el puerto cerrado. En una sede de 300 personas, eso es un incidente mayor a las 8 de la mañana.

La regla de respaldo dice: «si ningún servidor RADIUS contesta, pon los puertos nuevos en esta VLAN, con estos permisos, y cuando RADIUS vuelva, autentícalos otra vez». Es una decisión de riesgo, no técnica. Abrir de más un día de falla es mejor que dejar a todos afuera, pero solo si lo que queda abierto es mínimo y si la vuelta a la normalidad es automática. En la sede, Graciela configura la VLAN 110 con el filtro de empleados básico: nadie llega a la red de gestión mientras RADIUS esté caído. Los teléfonos ya autenticados siguen en la VLAN de voz, y las impresoras se quedan donde estaban.

Hay un detalle de tiempos que confunde a la mesa de ayuda. El switch espera la respuesta EAPOL del equipo varias veces, unos 30 segundos cada vez según la configuración típica, antes de concluir que el equipo no sabe 802.1X y pasar a MAB o a la VLAN de invitados. Una impresora puede tardar más de un minuto en tener red después de enchufarla. Se puede invertir el orden (MAB primero y 802.1X después) o acortar los tiempos, y cada opción tiene su costo.

Conecta cada tipo de equipo y prueba también qué pasa con RADIUS caído.

> **Laboratorio interactivo: Abre el puerto**
>
> Conecta a un switch simulado de la sede una laptop con certificado, un teléfono IP con una computadora detrás, la impresora del piso 3 y un equipo desconocido. Mira qué método usa cada uno, cuánto tarda, a qué VLAN entra y qué ve RADIUS. Después apaga los dos servidores RADIUS y vuelve a conectar todo, con y sin regla de respaldo.
>
> Tiempos de ejemplo: tres esperas de EAPOL de 30 s antes de probar MAB y tres intentos de 5 s antes de dar por caído a RADIUS. Cada fabricante tiene sus valores y se pueden cambiar.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html#10-lab-3

## Control de acceso a la red: perfiles, postura y CoA

802.1X responde a la pregunta «¿quién eres?». Una empresa quiere saber más antes de abrir la puerta: ¿qué equipo es?, ¿es de la empresa?, ¿tiene el antivirus al día?, ¿el sistema operativo tiene los parches?, ¿desde qué piso y a qué hora se conecta? Juntar esas respuestas y decidir con ellas es el trabajo del **control de acceso a la red** (*Network Access Control*, NAC).

Una plataforma NAC es, en el fondo, un servidor RADIUS con tres capacidades más:

- **Perfilado**: reconoce cada equipo por su comportamiento (opciones DHCP, LLDP, el fabricante de la MAC, el navegador), como en la sección de MAB.
- **Postura** (*posture*): un pequeño programa en la laptop, o una consulta a la herramienta de administración de equipos, informa si el equipo cumple las reglas de la empresa: disco cifrado, antivirus activo, parches recientes.
- **CoA** (*Change of Authorization*, cambio de autorización; [RFC 5176](https://www.rfc-editor.org/rfc/rfc5176), el capítulo 6): cuando algo cambia, la plataforma no espera a la próxima conexión. Si la postura falla o el perfilado detecta una MAC falsificada, manda un CoA al switch o al punto de acceso y el equipo pasa a cuarentena en segundos.

*Diagrama: **El control de acceso de la sede.** A la izquierda, los equipos conectados: laptops, teléfonos IP, la impresora y los equipos de invitados. En el centro, la red de la sede: los puntos de acceso y los switches, que preguntan por RADIUS y aplican VLAN y filtros. A la derecha, la plataforma de control de acceso con `aaa-1` y `aaa-2`, alimentada por tres fuentes: el directorio (quién es la persona), el perfilado (qué es el equipo) y la postura (si cumple las reglas). Abajo, las VLAN de la sede como franjas: 110, 120, 130, 140, 150, 900 y 999. Una flecha naranja de la plataforma al switch: el CoA que mueve un equipo a cuarentena.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html#10-diagrama-5))

En el mercado hay plataformas de los dos tipos. **PacketFence** es una plataforma NAC libre y de código abierto que combina un servidor RADIUS (FreeRADIUS por dentro), perfilado, portal de invitados y CoA. Entre las comerciales se encuentran Cisco ISE, Aruba ClearPass, Forescout o FortiNAC, como ejemplos. Ninguna es «la que usa» la sede de Fibra Ejemplo: en este curso, el papel de NAC lo hacen `aaa-1` y `aaa-2`, y el [capítulo 15](https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html) monta su versión con herramientas libres.

> **Un caso real.** Un operador FTTH de la región activó 802.1X en todos los puertos de su edificio administrativo un viernes por la tarde, con la regla de «un solo equipo por puerto». El lunes, los teléfonos IP funcionaban, pero las computadoras conectadas detrás de ellos no tenían red: el switch veía dos MAC en el mismo puerto y bloqueaba la segunda. Además, las impresoras tardaban casi dos minutos en aparecer, porque el switch esperaba tres veces 30 segundos la respuesta EAPOL antes de probar MAB. La corrección fue cambiar los escritorios al modo de datos y voz, poner MAB primero en los puertos de impresoras y cámaras, y, sobre todo, hacer el cambio piso por piso, empezando en «modo monitor»: el switch autentica y registra, pero deja pasar todo, hasta que los registros muestran que nadie se quedaría afuera.

> **En la práctica.** Cuando alguien dice «enchufé el cable y no tengo red», lo primero es saber en qué estado quedó el puerto: el switch lo muestra con un comando (en casi todas las marcas, algo como «mostrar sesiones de autenticación del puerto»). Si el puerto espera EAPOL y no recibe nada, el equipo no tiene suplicante activo o no tiene el perfil. Si pasó a MAB y fue rechazado, la MAC no está registrada. Si está autorizado pero en la VLAN de invitados, la laptop no es de la empresa o perdió su certificado. Y si todos los puertos nuevos del piso quedaron cerrados a la vez, no es la laptop: es RADIUS, y hay que mirar `aaa-1` y `aaa-2` antes que cualquier otra cosa.

La idea que cierra este capítulo: **con 802.1X, la red no da acceso por estar enchufado o cerca. El puerto se abre después de autenticar, cada usuario recibe su propia clave, y lo que no sabe autenticarse entra solo a lo mínimo.**

### Pruébate

- **¿Cuáles son los tres papeles de 802.1X y quién decide?**
  Respuesta: El suplicante (el equipo que quiere entrar), el autenticador (el punto de acceso o el switch, que controla el puerto) y el servidor de autenticación (RADIUS), que es el único que decide.
- **¿Por qué EAPOL no necesita dirección IP?**
  Respuesta: Porque viaja directamente en tramas Ethernet o Wi-Fi, con su propio tipo de trama (0x888E), entre el equipo y el primer equipo de red; la dirección IP se pide recién cuando la puerta controlada se abre.
- **¿De dónde sale la PMK en WPA2-Enterprise y por qué eso hace que cada empleado tenga su propia clave?**
  Respuesta: De la MSK que deja el EAP de cada persona (los primeros 32 bytes), que es distinta en cada autenticación; con contraseña compartida, en cambio, la PMK es la misma para todos.
- **¿Qué viaja como usuario y como contraseña en MAB?**
  Respuesta: La dirección MAC del equipo en los dos campos; por eso MAB solo reconoce el equipo y no lo autentica.
- **¿Qué hace la regla de respaldo cuando RADIUS no responde?**
  Respuesta: Pone los puertos nuevos en una VLAN mínima definida de antemano para que la gente pueda trabajar, y los vuelve a autenticar cuando RADIUS vuelve.
- **¿Qué agrega una plataforma NAC a un servidor RADIUS?**
  Respuesta: Perfilado de equipos, revisión de postura (si el equipo cumple las reglas) y CoA para cambiar en caliente lo que puede hacer un equipo.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué es MACsec (IEEE 802.1AE) y cómo usa 802.1X para cifrar el cable entre la computadora y el switch?
   Pista: busca «MACsec MKA 802.1X-2010».
2. ¿Qué son las opciones DHCP y por qué la lista de la opción 55 sirve para reconocer el sistema operativo de un equipo?
   Pista: busca «DHCP fingerprinting option 55».
3. ¿Qué son las direcciones MAC aleatorias de los teléfonos modernos y qué problema le crean a MAB y a los portales de invitados?
   Pista: busca «MAC randomization Wi-Fi privacy enterprise».
4. ¿Qué es GCMP-256 y en qué se diferencia de CCMP, el cifrado de WPA2?
   Pista: busca «GCMP-256 vs CCMP-128».
5. ¿Qué es la suite CNSA y por qué define el modo de 192 bits de WPA3?
   Pista: busca «CNSA suite WPA3 192-bit».

### Para saber más

- [WPA3 y la seguridad del Wi-Fi (Wi-Fi Alliance, inglés)](https://www.wi-fi.org/discover-wi-fi/security) · referencia
- [El Wi-Fi de la casa, capítulo 25 de Cómo funciona un telco](https://aaramirez.github.io/telco/25-el-wi-fi-de-la-casa.html) · lectura
- [RFC 3580: guía de uso de RADIUS con IEEE 802.1X (inglés)](https://www.rfc-editor.org/rfc/rfc3580) · norma
- [hostapd: autenticador y servidor de Wi-Fi de código abierto (inglés)](https://w1.fi/hostapd/) · herramienta
- [PacketFence: control de acceso a la red de código abierto (inglés)](https://www.packetfence.org/) · herramienta

---

# Federaciones: eduroam y OpenRoaming

*Una estudiante llega a una universidad de otro país, abre la laptop y está conectada sin pedirle nada a nadie. Un cliente de Fibra Ejemplo pasa por un aeropuerto lejano y su teléfono entra solo al Wi-Fi. Detrás de los dos hay una federación: miles de organizaciones que no comparten contraseñas, solo una cadena de proxies RADIUS y unas reglas comunes.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/11-federaciones.html.

Es un lunes de marzo. Una estudiante de `universidad.example`, una universidad ficticia de la federación, llega de intercambio a otra universidad en otro país. En la puerta de la biblioteca abre su laptop y ve la red `eduroam`. No tiene usuario en esa universidad, nadie le dio una contraseña de invitada, y aun así en tres segundos está conectada, con la misma identidad y la misma contraseña que usa en su casa. La universidad que la recibe nunca vio esa contraseña.

El mismo día, en una plaza de la ciudad, el teléfono de un turista se conecta solo al Wi-Fi público que acaba de instalar Fibra Ejemplo, sin portal, sin formulario y sin que el turista toque nada. Fibra Ejemplo no lo conoce: el teléfono traía un perfil de su propio operador, al otro lado del mundo.

Los dos casos usan lo que vimos en los capítulos anteriores, puesto a escala mundial: el *realm* y los proxies del [capítulo 7](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html), el sobre EAP del [capítulo 8](https://aaramirez.github.io/radius-y-aaa/08-eap.html) y los túneles del [capítulo 9](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html). Este capítulo cuenta cómo se organizan miles de organizaciones para que eso funcione.

> **Imagínalo así.** Piensa en un pasaporte. Cuando llegas a un aeropuerto extranjero, el agente de migración no tiene tu ficha ni sabe quién eres; tampoco la necesita. Mira el pasaporte, comprueba que lo emitió un país en el que confía y, si hace falta, consulta con ese país. El que da fe de ti es tu país, no el aeropuerto. Y el aeropuerto anota que entraste, con un número de documento que solo tu país sabe a quién corresponde. En una federación de Wi-Fi, tu institución o tu operador es tu país, el lugar que visitas es el aeropuerto y la cadena de proxies es la consulta entre los dos.

## eduroam: universidades de todo el mundo y una jerarquía de proxies

**eduroam** (*education roaming*, itinerancia para la educación) nació en 2002 en la comunidad europea de redes académicas, a partir de una propuesta de Klaas Wierenga, de la red académica neerlandesa. La idea era simple: si cada universidad ya tenía un servidor RADIUS para sus estudiantes, bastaba con conectarlos entre sí para que cualquiera pudiera usar el Wi-Fi de cualquier otra. Hoy eduroam está disponible en más de cien países y territorios, en universidades, centros de investigación, bibliotecas y hasta en estaciones de tren y aeropuertos. Su arquitectura está descrita en la **[RFC 7593](https://www.rfc-editor.org/rfc/rfc7593)** (2015).

eduroam funciona con tres niveles de servidores RADIUS, organizados como el sistema de nombres de dominio:

- **El servidor de cada institución.** Autentica a sus propios usuarios y reenvía hacia arriba los pedidos de dominios ajenos. Es el servidor de `universidad.example` o, si Fibra Ejemplo fuera parte, el suyo.
- **El servidor nacional.** Cada país tiene un **operador de itinerancia nacional** (*National Roaming Operator*, NRO), casi siempre la red académica del país, con servidores que conocen a todas las instituciones de ese país por su dominio.
- **El nivel superior** (*top-level*): servidores repartidos en tres continentes que conocen a todos los servidores nacionales por la terminación del dominio (`.nl`, `.uk`, `.edu`…) y se pasan entre ellos los pedidos intercontinentales.

Cuando la estudiante abre su laptop en la biblioteca, el punto de acceso le pregunta a la universidad que la recibe. Esa universidad no conoce el dominio `universidad.example`, así que lo manda a su servidor nacional; el nacional tampoco lo conoce y lo sube al nivel superior; el nivel superior sabe a qué país pertenece y lo baja al nacional de ese país, que lo entrega al servidor de `universidad.example`. La respuesta vuelve por el mismo camino, salto por salto, como en el capítulo 7.

*Diagrama: **La jerarquía de eduroam.** Tres niveles de servidores RADIUS en forma de árbol. Abajo, las instituciones de dos países: a la izquierda, la universidad que visita la estudiante; a la derecha, `universidad.example`, su universidad. En el medio, el servidor nacional de cada país. Arriba, el nivel superior, con servidores en tres continentes unidos entre sí. Una línea naranja marca el viaje del pedido de la estudiante: del punto de acceso de la biblioteca a la institución visitada, de ahí al nacional, al nivel superior, al nacional del otro país y a su universidad; y una línea verde, la respuesta que vuelve por el mismo camino.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/11-federaciones.html#11-diagrama-1))

Lo notable es lo que **no** pasa: la universidad visitada no recibe una lista de estudiantes de otras universidades, no guarda contraseñas ajenas y no tiene que firmar un acuerdo con cada una. Solo firma uno, con su red nacional, y acepta las reglas comunes de eduroam: anunciar la red con el nombre `eduroam`, usar WPA2 o WPA3-Enterprise y no cobrar el acceso.

*Diagrama: **Un pedido de eduroam, salto por salto.** Cinco participantes: la laptop de la estudiante, el punto de acceso de la biblioteca, el servidor de la universidad visitada, la cadena de proxies (nacional, nivel superior y nacional del otro país, dibujados como uno) y el servidor de `universidad.example`; el tiempo corre hacia abajo. ① La laptop manda su identidad externa `anonymous@universidad.example`. ② El punto de acceso arma el Access-Request y el servidor visitado le agrega `Operator-Name`. ③ El pedido sube y baja por la cadena hasta la casa de la estudiante. ④ Las rondas de EAP-TTLS viajan de punta a punta: el túnel termina en `universidad.example` y ningún proxy lo abre. ⑤ El Access-Accept vuelve con la clave para el punto de acceso y un `Chargeable-User-Identity` opaco. ⑥ El servidor visitado elige la VLAN de invitados de eduroam y el punto de acceso abre la puerta. A la derecha, cuántos saltos hace cada ronda.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/11-federaciones.html#11-diagrama-2))

## Lo que viaja y lo que no

En una federación, cada salto es una organización distinta. Por eso importa mucho qué datos viajan y quién puede verlos.

**La identidad externa es anónima.** La laptop manda `anonymous@universidad.example`: la parte después de la arroba es la que necesitan los proxies para saber adónde mandar el pedido, y la parte de antes no le importa a nadie en el camino. La identidad verdadera y la contraseña van **dentro del túnel** de PEAP o EAP-TTLS, o no existen, si el método es EAP-TLS. El túnel termina en el servidor de la casa del usuario: ni la universidad visitada ni los servidores nacionales lo pueden abrir.

**Chargeable-User-Identity** ([RFC 4372](https://www.rfc-editor.org/rfc/rfc4372), atributo 89, identidad del usuario a quien se cobra). Sin conocer al usuario, el lugar visitado a veces necesita reconocerlo: para contar cuántas personas distintas usaron su red, para limitar a quien abusa o para responder ante una denuncia. La solución es un **seudónimo**: el punto de acceso pide uno mandando el atributo con un solo byte nulo, y el servidor de la casa contesta, en el Access-Accept, con un valor opaco que es siempre el mismo para esa persona en ese lugar, pero que no revela quién es. Si hace falta saber quién estuvo detrás de un seudónimo, el lugar visitado se lo pregunta a la institución de la casa, la única que puede deshacerlo.

**Operator-Name** ([RFC 5580](https://www.rfc-editor.org/rfc/rfc5580), atributo 126, nombre del operador). Es el viaje inverso: el servidor de la casa quiere saber **dónde** está su usuario, por estadística, por seguridad o por un acuerdo de cobro. El lugar visitado se identifica con un atributo que empieza con un número que dice qué tipo de nombre sigue: `1` para un dominio, como `1fibraejemplo.example`. La misma RFC define atributos para la ubicación del lugar, que en eduroam son opcionales.

**La VLAN la decide el lugar visitado.** El servidor de la casa no conoce la red del lugar, así que no tiene sentido que mande una VLAN. El lugar visitado pone a los visitantes de eduroam en su propia red de invitados, con salida a Internet y sin acceso a sus sistemas internos. Si un Access-Accept ajeno trae una VLAN, el servidor visitado la ignora.

> **Un caso real.** Un operador FTTH de la región montó el Wi-Fi de un congreso universitario y, para facilitar las cosas, configuró su servidor RADIUS para aceptar cualquier `Access-Accept` que viniera de la federación tal cual, con todos sus atributos. Una universidad mandaba en sus respuestas una VLAN de su propia red interna, pensada para sus edificios. En el congreso, ese número de VLAN era el de la red de administración de los puntos de acceso, y los estudiantes de esa universidad terminaron en ella. Nadie hizo daño, pero la lección quedó: en una federación, el servidor del lugar visitado **filtra** las respuestas que vienen de afuera y se queda solo con lo que le corresponde decidir a la casa del usuario: sí o no, la clave y el seudónimo.

## OpenRoaming: la federación de la Wireless Broadband Alliance

eduroam resolvió el problema para la educación. Faltaba el resto: cafés, aeropuertos, centros comerciales, estadios, plazas públicas y operadores de telecomunicaciones, donde el Wi-Fi público suele ser un portal con formulario, una contraseña en un cartel o directamente nada. **OpenRoaming** es la respuesta de la **Wireless Broadband Alliance** (WBA), la asociación de operadores y fabricantes de Wi-Fi, que lo lanzó en 2020 a partir de un proyecto que había empezado Cisco el año anterior.

OpenRoaming reparte los papeles en dos:

- El **proveedor de la red de acceso** (*Access Network Provider*, ANP): el que tiene el Wi-Fi. Un aeropuerto, una cadena de cafés, una ciudad o un operador como Fibra Ejemplo con sus plazas.
- El **proveedor de identidad** (*Identity Provider*, IdP): el que conoce a la persona. Un operador móvil o de banda ancha, un fabricante de teléfonos, una empresa con sus empleados, o una institución de eduroam que se sumó.

A diferencia de eduroam, OpenRoaming no usa una jerarquía de proxies por país. Usa tres piezas que vienen de los capítulos anteriores y de la sección siguiente: **Passpoint**, para que el teléfono sepa si un punto de acceso lo acepta antes de conectarse; **RadSec** (RADIUS sobre TLS, capítulo 7), para que los servidores de un ANP y de un IdP que nunca se vieron hablen de forma segura por Internet; y una **PKI propia de la WBA**: cada miembro tiene un certificado emitido por esa infraestructura, y es lo que le permite al ANP confiar en un IdP que acaba de encontrar.

Las reglas de OpenRoaming piden más que las de eduroam en un punto: la privacidad. La identidad externa tiene que ser anónima cuando el método lo permite, el ANP **debe** pedir `Chargeable-User-Identity` en todos sus pedidos y debe identificarse con `Operator-Name`, con un tipo de nombre propio de la WBA. Y hay una distinción económica que se anuncia en el propio punto de acceso: el número de consorcio `5A-03-BA` significa «acceso sin cobro al proveedor de identidad», y `BA-A2-D0`, «acceso con acuerdo de pago». El resto del número codifica políticas, como el nivel de calidad o qué tipo de identidades se aceptan.

## Passpoint (Hotspot 2.0): el teléfono pregunta antes de conectarse

En eduroam, el teléfono reconoce la red por el nombre: `eduroam`. Con OpenRoaming eso no alcanza: cada lugar quiere su propio nombre de red (`Aeropuerto-WiFi`, `FibraEjemplo-Plaza`) y el teléfono no puede probar uno por uno todos los que ve. **Passpoint**, la certificación de la Wi-Fi Alliance conocida también como **Hotspot 2.0**, resuelve eso desde 2012 con una norma del IEEE, la **802.11u**, que permite **preguntarle al punto de acceso antes de asociarse**.

Funciona en tres pasos:

1. **El anuncio.** El punto de acceso pone en sus balizas un elemento que dice «soy Passpoint» y hasta tres **identificadores de consorcio** (*Roaming Consortium Organization Identifier*, RCOI), números que representan a una federación o a un grupo de proveedores: `5A-03-BA-00-00` para OpenRoaming sin cobro, `00-1B-C5-04-60` para eduroam.
2. **La pregunta.** Si al teléfono no le alcanza con eso, usa **ANQP** (*Access Network Query Protocol*, protocolo de consulta de la red de acceso), que viaja en tramas de gestión antes de la asociación, para preguntar: ¿qué dominios aceptas (la lista de **NAI realms**, con el método EAP de cada uno)?, ¿qué consorcios?, ¿qué redes móviles (sus códigos de país y de operador)?, ¿de quién es esta red (la lista de dominios del operador)?
3. **La decisión.** El teléfono compara las respuestas con su **perfil Passpoint**, que le instaló su proveedor de identidad: su dominio de casa, los consorcios a los que pertenece, su credencial (certificado, usuario y contraseña, o la SIM) y la CA del servidor. Si hay coincidencia, se conecta solo, sin preguntarle nada a la persona. Si el dominio del operador de la red coincide con el de su casa, sabe que está en casa y no de visita, y lo prefiere.

*Diagrama: **Passpoint: preguntar antes de conectarse.** Tres participantes: el teléfono de un cliente de Fibra Ejemplo con su perfil Passpoint, el punto de acceso de una plaza y, a la derecha, el servidor RADIUS del lugar; el tiempo corre hacia abajo. ① La baliza anuncia Passpoint y los consorcios `5A-03-BA-00-00` y `00-1B-C5-04-60`. ② El teléfono pregunta por ANQP qué dominios y redes móviles acepta el punto de acceso. ③ La respuesta trae la lista de dominios, entre ellos `fibraejemplo.example`, y la lista de dominios del operador. ④ El teléfono compara con su perfil y decide: es su casa. ⑤ Se asocia y empieza EAP como en el capítulo 10, sin que la persona haga nada. Las flechas verdes son tramas 802.11 antes de la asociación; la rosada, EAP y RADIUS.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/11-federaciones.html#11-diagrama-3))

Passpoint exige WPA2 o WPA3-Enterprise: no hay Passpoint con contraseña compartida ni con red abierta. Esa es una ventaja que casi nadie nota: el Wi-Fi público con Passpoint **está cifrado**, con una clave distinta por persona, mientras que la red abierta con portal de un café no lo está.

Configura un punto de acceso y mira qué teléfonos se conectan solos.

> **Laboratorio interactivo: ¿Me aceptan aquí?**
>
> Configura lo que anuncia un punto de acceso Passpoint de una plaza de Fibra Ejemplo: los consorcios, los dominios que acepta, las redes móviles y los dominios del operador. Mira cuáles de cinco teléfonos se conectan solos, cuáles se sienten en casa, cuáles de visita y cuáles no se conectan, y por qué.
>
> Simplificado: un teléfono real también mira la señal, las preferencias de su perfil y si la red está saturada. Los números de consorcio son los públicos de OpenRoaming y eduroam; los dominios y la red móvil 001-01 (la de pruebas) son de ejemplo.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/11-federaciones.html#11-lab-1

## RadSec y descubrimiento por DNS: cómo se encuentran miles de servidores

En la jerarquía de eduroam, cada servidor conoce solo a su padre y a sus hijos, y los secretos compartidos se configuran a mano en cada par. Funciona, pero tiene dos límites. El primero es la seguridad: RADIUS por UDP entre organizaciones, por Internet, arrastra los problemas del [capítulo 5](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html). El segundo es la escala: cada salto suma tiempo y un punto de falla, y el nivel superior ve pasar el tráfico de todo el mundo.

La salida, para eduroam y para OpenRoaming, es **RadSec** con **descubrimiento por DNS** ([RFC 7585](https://www.rfc-editor.org/rfc/rfc7585)), que el capítulo 7 explicó en detalle: el servidor del lugar visitado busca en el DNS del dominio del usuario un registro **NAPTR** que dice «para este servicio, pregunta a este nombre», luego un registro **SRV** con el servidor y el puerto (el 2083 de RadSec) y se conecta directo, por TLS, al servidor de la casa del usuario. No hay jerarquía ni secretos compartidos: hay certificados. Y para que cualquiera no pueda publicar un registro y hacerse pasar por servidor de una federación, cada federación tiene su PKI: el servidor encontrado tiene que presentar un certificado de esa PKI.

Cada federación usa su propia etiqueta en el registro NAPTR: eduroam, `x-eduroam:radius.tls`; OpenRoaming, la estándar `aaa+auth:radius.tls.tcp`. Un mismo dominio puede tener las dos, si su institución participa en ambas.

### Práctica (en la terminal): Encuentra el servidor de una federación en el DNS

En el capítulo 7 seguiste la búsqueda de un dominio de eduroam; ahora vas a ver un dominio que está en las dos federaciones. Vas a consultar, con el servicio público de DNS sobre HTTPS de Google, los registros que publica una organización real del Reino Unido que participa en eduroam y en OpenRoaming. Es una consulta de DNS, como la que hace tu navegador al abrir una página; no te conectas a ningún servidor RADIUS.

```
# Windows (PowerShell)
curl.exe -s "https://dns.google/resolve?name=jisc.ac.uk&type=NAPTR"
curl.exe -s "https://dns.google/resolve?name=_radsec._tcp.roaming.ja.net&type=SRV"
curl.exe -s "https://dns.google/resolve?name=_radsec._tcp.openroaming.eduroam.uk&type=SRV"

# macOS y Linux
curl -s "https://dns.google/resolve?name=jisc.ac.uk&type=NAPTR"
curl -s "https://dns.google/resolve?name=_radsec._tcp.roaming.ja.net&type=SRV"
curl -s "https://dns.google/resolve?name=_radsec._tcp.openroaming.eduroam.uk&type=SRV"
```

1. En la primera respuesta, busca los campos `data`: cada uno es un registro NAPTR. Anota la etiqueta del servicio y el nombre que viene después.
2. En la segunda y la tercera, anota el puerto y los nombres de los servidores.
3. Si tienes `dig` (macOS y Linux), compara con `dig NAPTR jisc.ac.uk +short`.

**Qué observar:** el dominio tiene dos registros NAPTR, uno con `x-eduroam:radius.tls` (eduroam) y otro con `aaa+auth:radius.tls.tcp` (OpenRoaming), cada uno apuntando a un nombre `_radsec._tcp…` distinto. Los SRV devuelven varios servidores, todos en el puerto **2083**, el de RadSec: un ANP que reciba un pedido de un usuario de ese dominio sabe, sin configuración previa, a qué servidores conectarse y por qué puerto. Los nombres y la cantidad de servidores pueden cambiar con el tiempo: son datos vivos de esa organización.

## Fibra Ejemplo en OpenRoaming: las plazas y sus clientes

Fibra Ejemplo tiene dos razones para entrar en OpenRoaming, una por cada papel.

**Como lugar que recibe (ANP).** Los puntos de acceso de las plazas, como `AP-PLAZA-1`, hoy muestran una red abierta con un portal donde la gente escribe su correo. El portal molesta, la red abierta no cifra y Fibra Ejemplo tiene que guardar correos que no necesita. Con OpenRoaming, los mismos puntos de acceso anuncian, además, una red Passpoint con los consorcios de OpenRoaming sin cobro y de eduroam. Los visitantes con perfil (clientes de operadores móviles, usuarios de algunos teléfonos, estudiantes de eduroam) entran solos y cifrados. El servidor RADIUS de las plazas les da una VLAN de solo Internet con un límite de ancho de banda, pide el seudónimo y se identifica con su `Operator-Name`. Fibra Ejemplo no conoce a nadie, y no lo necesita.

**Como proveedor de identidad (IdP).** Los cien mil clientes de banda ancha de Fibra Ejemplo, como Carmen Díaz en Las Acacias, podrían llevar su identidad en el teléfono. La aplicación de clientes les instala un perfil Passpoint con el dominio `fibraejemplo.example`, un certificado propio y la CA del servidor, y desde ese día su teléfono se conecta solo en cualquier lugar del mundo que anuncie OpenRoaming. Para Fibra Ejemplo es un servicio que suma al plan de casa; el costo es operar un servidor de identidad con RadSec, un certificado de la PKI de la WBA y las reglas de privacidad de la federación.

Las dos cosas tienen consecuencias para el sistema AAA de Irene. Los pedidos de las plazas no son de la sede: van a servidores separados de `aaa-1`, o al menos a una política aparte, para que un pico de visitantes en un festival no afecte el Wi-Fi de los empleados. Las respuestas que vienen de afuera se filtran, como en el caso real de arriba. Y el registro de contabilidad guarda el seudónimo, no la identidad, durante el plazo que pida la ley.

*Diagrama: **Fibra Ejemplo en los dos papeles de OpenRoaming.** A la izquierda, la plaza: el punto de acceso `AP-PLAZA-1`, que anuncia Passpoint con los consorcios de OpenRoaming y eduroam, y el servidor RADIUS de las plazas. Arriba en el centro, el DNS, que el servidor consulta para encontrar el servidor de la casa de cada visitante (NAPTR y SRV). Al centro, Internet, con las conexiones RadSec (TLS por el puerto 2083) y la PKI de la WBA que firma los certificados de todos. A la derecha, dos proveedores de identidad: un operador móvil de otro país, al que pertenece el turista, y el propio servidor de identidad de Fibra Ejemplo, al que llegan los pedidos de sus clientes cuando están de viaje. Abajo, en gris, `aaa-1` y `aaa-2` de la sede, separados del tráfico de las plazas.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/11-federaciones.html#11-diagrama-4))

Recorre el camino de distintas personas en distintos lugares.

> **Laboratorio interactivo: Viaja con tu identidad**
>
> Elige una persona (una estudiante de eduroam, un turista con perfil de su operador móvil, Carmen Díaz con el perfil de Fibra Ejemplo) y un lugar (una universidad de otro país, una plaza de Fibra Ejemplo, un aeropuerto lejano). Avanza salto por salto y mira qué servidor recibe el pedido, qué ve en cada salto y cómo vuelve la respuesta, con su seudónimo.
>
> Los lugares, las instituciones y los operadores son de ejemplo. Los números de los seudónimos (CUI) son inventados: cada lugar recibe uno distinto para la misma persona.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/11-federaciones.html#11-lab-2

### Práctica (en la terminal): Una federación en tu computadora

Vas a usar el proyecto de ejemplo del curso (`aaa-ejemplo`, con su entorno de Python instalado como dice su `README.md`). Su solución del capítulo levanta, dentro del mismo programa y en `127.0.0.1`, el proxy de la plaza, un proxy de federación, `aaa-1` y el servidor de `universidad.example`, y manda pedidos como si vinieran de `AP-PLAZA-1`. Los secretos y contraseñas son de laboratorio. En la carpeta `aaa-ejemplo`, con el entorno activado:

```
python -m cap11.solucion
```

1. Sigue el pedido de la estudiante de `universidad.example`: anota por qué proxies pasa.
2. Compara con el pedido de una persona de Fibra Ejemplo en la misma plaza.
3. Mira el pedido de un dominio que nadie reclama y dónde se rechaza.
4. Al final, lee qué vio el servidor de la universidad.

**Qué observar:** el pedido de la estudiante sale del proxy de la plaza hacia el proxy de la federación y de ahí a su universidad, y la respuesta vuelve por el mismo camino: el servidor de la universidad lo recibe con `Operator-Name = 1fibraejemplo.example` y dos `Proxy-State`, uno por cada proxy. La respuesta trae un `Chargeable-User-Identity` que es el mismo en cada visita y no dice quién es. La persona de Fibra Ejemplo se queda en casa, en `aaa-1`, y el dominio desconocido se rechaza en el proxy de la federación, sin molestar a nadie más. El ejemplo usa RADIUS con secretos y contraseñas simples, como la jerarquía clásica; en una federación real los pedidos llevan EAP y viajan por RadSec.

## La red móvil también autentica por Wi-Fi: EAP-SIM y EAP-AKA

Hay un proveedor de identidad que ya tiene una credencial en cada teléfono, sin instalar nada: el operador móvil, con la **SIM**. La tarjeta SIM (*Subscriber Identity Module*, módulo de identidad del suscriptor) guarda una clave secreta que comparte con el operador y que nunca sale de ella. La red móvil la usa para autenticar al teléfono cada vez que se conecta a una antena. Tres métodos EAP llevan esa misma autenticación al Wi-Fi:

- **EAP-SIM** ([RFC 4186](https://www.rfc-editor.org/rfc/rfc4186), tipo 18): usa el mecanismo de la red 2G. Hoy es de compatibilidad.
- **EAP-AKA** ([RFC 4187](https://www.rfc-editor.org/rfc/rfc4187), tipo 23): usa la **AKA** (*Authentication and Key Agreement*, autenticación y acuerdo de claves) de 3G y 4G, en la que el teléfono también comprueba que la red es la de su operador.
- **EAP-AKA'** (EAP-AKA prima; [RFC 5448](https://www.rfc-editor.org/rfc/rfc5448), actualizada por la [RFC 9048](https://www.rfc-editor.org/rfc/rfc9048); tipo 50): la versión mejorada que usan 4G y 5G.

La identidad tiene una forma fija que los proxies saben enrutar: un número derivado de la SIM y un dominio que dice a qué operador pertenece, como `…@wlan.mnc001.mcc001.3gppnetwork.org`, donde los números son el código de país (MCC) y el de operador (MNC). Como ese número identifica a la persona, los métodos usan **seudónimos** que cambian en cada autenticación, para que un espía en el aire no pueda seguir a nadie.

El camino del pedido es el de siempre: el punto de acceso pregunta por RADIUS, el pedido llega por proxies (o por OpenRoaming) al servidor AAA del operador móvil, y ese servidor consulta la base de suscriptores de la red móvil con **Diameter**, el protocolo de la red móvil que es tema del [capítulo 13](https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html). Para Fibra Ejemplo, que va a vender telefonía móvil sobre la red de otro operador, esto abre una puerta interesante: sus futuros clientes móviles podrían entrar solos al Wi-Fi de las plazas con su SIM, y su tráfico se descargaría de la red móvil.

*Diagrama: **De la SIM al Wi-Fi.** De izquierda a derecha: el teléfono con su SIM; el punto de acceso de una plaza, con el que habla EAP-AKA' sobre la red local; el servidor RADIUS de las plazas, que mira el dominio `wlan.mnc….mcc….3gppnetwork.org` y reenvía; el servidor AAA del operador móvil, que recibe por RADIUS; y la base de suscriptores de la red móvil, a la que el servidor AAA le pide los vectores de autenticación por Diameter. Las flechas rosadas son RADIUS; la violeta, Diameter (capítulo 13). Abajo, lo que viaja en el aire: un seudónimo, no el número de la SIM.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/11-federaciones.html#11-diagrama-5))

> **En la práctica.** Cuando alguien de una universidad visitante dice «eduroam no me conecta aquí», la mayoría de las veces el problema no está en el lugar que lo recibe, sino en la configuración de su equipo o en su casa: una identidad sin dominio (`maria` en vez de `maria@universidad.example`), que ningún proxy sabe adónde mandar; un perfil configurado a mano sin la CA de su institución; o una contraseña vencida, que solo su institución puede ver. Por eso eduroam recomienda configurar los equipos con el instalador oficial (eduroam CAT, `cat.eduroam.org`), que pone el dominio, el método y la validación del servidor correctos. En el servidor del lugar visitado, el registro muestra si el pedido salió hacia la federación y qué volvió; con eso alcanza para saber de qué lado está el problema.

La idea que cierra este capítulo: **en una federación nadie guarda las claves de todos. Cada organización autentica a los suyos, el lugar visitado solo pregunta, y la cadena de proxies o el DNS llevan el pedido a casa y la respuesta de vuelta.**

### Pruébate

- **¿Cuáles son los tres niveles de servidores de eduroam?**
  Respuesta: El servidor de cada institución, el servidor nacional de cada país y el nivel superior, con servidores en tres continentes que conectan los nacionales entre sí.
- **¿Por qué la identidad externa puede ser `anonymous@universidad.example` y aun así llegar a destino?**
  Respuesta: Porque los proxies solo necesitan el dominio (lo que va después de la arroba) para saber adónde mandar el pedido; la identidad verdadera viaja dentro del túnel, que termina en el servidor de la casa.
- **¿Para qué sirve `Chargeable-User-Identity`?**
  Respuesta: Para que el lugar visitado reconozca a un mismo usuario con un seudónimo estable sin saber quién es; solo la institución de la casa puede asociarlo a una persona.
- **¿Quién decide la VLAN de un visitante en una federación y por qué?**
  Respuesta: El lugar visitado, porque es el único que conoce su red; si la respuesta de afuera trae una VLAN, la ignora.
- **¿Qué permite Passpoint que no permite reconocer la red por su nombre?**
  Respuesta: Que el teléfono pregunte al punto de acceso, antes de asociarse, qué consorcios, dominios y redes móviles acepta, y se conecte solo si coinciden con su perfil, aunque la red tenga cualquier nombre.
- **¿Qué tres piezas usa OpenRoaming para que un lugar y un proveedor de identidad que no se conocen confíen entre sí?**
  Respuesta: Passpoint en el punto de acceso, RadSec con descubrimiento por DNS entre los servidores, y certificados de la PKI de la WBA.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué son los códigos MCC y MNC y quién los asigna?
   Pista: busca «Mobile Country Code UIT-T E.212».
2. ¿Qué es GAS (*Generic Advertisement Service*) en 802.11u y por qué ANQP viaja dentro de él?
   Pista: busca «802.11u GAS ANQP».
3. ¿Qué es la «descarga de tráfico» (*Wi-Fi offload*) y por qué les interesa a los operadores móviles?
   Pista: busca «mobile data offload Wi-Fi Passpoint».
4. ¿Qué es la Online Sign-Up de Passpoint Release 2 y qué problema resuelve?
   Pista: busca «Passpoint Release 2 online sign-up».
5. ¿Qué es DNSSEC y por qué ayudaría al descubrimiento de servidores RadSec por DNS?
   Pista: busca «DNSSEC [RFC 7585](https://www.rfc-editor.org/rfc/rfc7585) RADIUS dynamic discovery».

### Para saber más

- [RFC 7593: la arquitectura de eduroam (inglés)](https://www.rfc-editor.org/rfc/rfc7593) · norma
- [Dónde hay eduroam (eduroam.org, inglés)](https://eduroam.org/where/) · referencia
- [WBA OpenRoaming Wireless Federation, borrador del IETF (inglés)](https://datatracker.ietf.org/doc/draft-tomas-openroaming/) · referencia
- [Passpoint (Wi-Fi Alliance, inglés)](https://www.wi-fi.org/discover-wi-fi/passpoint) · referencia
- [RFC 4372: Chargeable User Identity (inglés)](https://www.rfc-editor.org/rfc/rfc4372) · norma
- [RFC 5580: Operator-Name y ubicación en RADIUS y Diameter (inglés)](https://www.rfc-editor.org/rfc/rfc5580) · norma

---

# TACACS+: quién administra los equipos de red y qué comandos puede escribir

*Entrar a la consola de un router es tener en la mano el servicio de miles de clientes. TACACS+ es el protocolo que decide quién entra, revisa cada comando antes de que se ejecute y anota todo lo que se escribió, en conversaciones separadas y sobre TCP. Este capítulo lo abre por dentro, con su cifrado viejo y su corrección nueva.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/12-tacacs-plus.html.

Un miércoles a las 3:07 de la mañana, el router de agregación `AGR-NORTE-1` de Fibra Ejemplo pierde la ruta hacia la red interna `10.30.0.0/16`, por la que los sistemas del centro de datos llegan a los equipos de la central Norte. Durante varios minutos, el NOC pierde de vista las OLT de Las Acacias y de los barrios vecinos, hasta que Beatriz, la jefa de turno, vuelve a poner la ruta sin saber quién la quitó. A las 8:00, en la reunión del NOC, Beatriz hace la pregunta de siempre: «¿alguien tocó algo?». Silencio. Hasta hace poco, la respuesta habría tardado días: los 150 equipos de la red tenían la misma cuenta `admin` con la misma contraseña, y cualquiera de las cuarenta personas que la conocían podía haber sido. Pero este año el NOC empezó a pasar sus equipos a un servidor central, y el `AGR-NORTE-1` fue de los primeros. Beatriz abre el registro del servidor `tacacs-1`, filtra por `AGR-NORTE-1` y por la hora, y en treinta segundos tiene el comando, la persona, la terminal desde la que lo escribió y el segundo exacto.

Este capítulo cuenta cómo se llega de un mundo al otro. El protocolo que lo hace posible es **TACACS+**, y su trabajo es distinto del que hace RADIUS en el Wi-Fi: no decide si alguien entra a la red, sino **qué puede hacer una persona dentro de un equipo de red**, comando por comando.

> **Imagínalo así.** Piensa en la sala de máquinas de un edificio. Antes, la llave colgaba de un clavo en la portería y cualquiera del personal la tomaba: nadie sabía quién había entrado ni qué había tocado. Ahora hay un encargado en la puerta con una lista. Primero te reconoce. Después, cada vez que quieres mover una palanca, le dices cuál y él te contesta «esa sí» o «esa no, no es de tu área». Y anota en un cuaderno cada palanca que moviste y a qué hora. Si una mañana el ascensor amanece apagado, se abre el cuaderno y se sabe quién fue en un minuto.

## El problema: 150 equipos con la misma clave de administrador

El NOC de Fibra Ejemplo administra unos 150 equipos: los dos routers del núcleo (`CORE-1` y `CORE-2`), los routers de agregación de cada central, los BNG, las 48 OLT y los switches de los centros de datos, todos en la red de gestión `10.10.0.0/16`. Cada uno tiene una consola a la que se entra por **SSH** (*Secure Shell*, intérprete de comandos seguro), el protocolo cifrado de acceso remoto, o, en emergencias, por un cable al puerto de consola.

La forma más simple de administrarlos es la peor: **una cuenta local en cada equipo**, la misma en todos, con la contraseña en una planilla compartida. Tiene cuatro problemas que crecen con la red:

- **Nadie es nadie.** Todos entran como `admin`. Los registros del equipo dicen «admin cambió la configuración», que no sirve para nada.
- **Las bajas no existen.** Cuando un técnico deja la empresa, sigue sabiendo la contraseña. Cambiarla en 150 equipos un viernes es un proyecto; por eso no se hace.
- **Todo o nada.** La cuenta `admin` puede todo, incluido borrar la configuración. El técnico de campo que solo necesita ver el estado de una OLT tiene el mismo poder que el ingeniero de guardia.
- **El cuaderno no existe.** Si algo se rompe a las 3 de la mañana, no hay forma de saber qué comando lo rompió.

La solución es la misma idea de todo el curso: **centralizar**. Cada equipo le pregunta a un servidor central quién es la persona, qué puede hacer y le cuenta qué hizo. En la sede de Fibra Ejemplo, Irene montó dos servidores para eso, `tacacs-1` y `tacacs-2`, separados de `aaa-1` y `aaa-2`, que atienden el Wi-Fi y la VPN.

*Diagrama: **Antes y después.** A la izquierda, antes: seis equipos de la red de gestión (`CORE-1`, `CORE-2`, `AGR-NORTE-1`, `BNG-NORTE-1`, `OLT-NORTE-1` y `OLT-NORTE-3`), cada uno con la misma cuenta `admin`, y una planilla compartida con la contraseña de la que salen flechas hacia cuarenta personas. A la derecha, después: los mismos equipos preguntan por TCP 49 a `tacacs-1` y `tacacs-2`, que consultan el directorio de la empresa; cada persona del NOC entra con su propia cuenta, y al costado de los servidores, el registro de contabilidad con cada comando. En un rincón de cada equipo, una cuenta local de emergencia en un sobre cerrado.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/12-tacacs-plus.html#12-diagrama-1))

## TACACS+ ([RFC 8907](https://www.rfc-editor.org/rfc/rfc8907)): TCP 49 y las tres preguntas separadas

TACACS+ tiene una historia larga para un protocolo que recién tiene RFC hace pocos años. El **TACACS** original (*Terminal Access Controller Access-Control System*, sistema de control de acceso del controlador de terminales) es de los años ochenta, de la red militar de los Estados Unidos, y quedó descrito en la [RFC 1492](https://www.rfc-editor.org/rfc/rfc1492) de 1993. A comienzos de los noventa, Cisco lo rediseñó por completo y lo llamó **TACACS+**: es otro protocolo, incompatible con el viejo, que se volvió el estándar de hecho para administrar equipos de red de todas las marcas. Durante casi treinta años se usó a partir de un borrador; la **[RFC 8907](https://www.rfc-editor.org/rfc/rfc8907)**, de septiembre de 2020, lo describió por fin tal como se usa, con categoría informativa.

Dos decisiones de diseño lo distinguen de RADIUS:

**Viaja sobre TCP, en el puerto 49.** Cada conversación es una conexión TCP, con entrega garantizada y en orden. No hay reintentos a ciegas ni identificadores de 256 valores como en RADIUS: si el servidor está caído, la conexión no se establece y el equipo lo sabe al instante. Un equipo puede abrir una conexión por cada conversación o mantener una sola para todas, con la bandera de **conexión única** (*single-connect*).

**Separa las tres preguntas.** En RADIUS, la autenticación y la autorización viajan juntas: el Access-Accept dice a la vez «sí, eres tú» y «esto es lo que puedes hacer». TACACS+ tiene tres tipos de conversación independientes, cada uno con sus propios mensajes:

| Pregunta | Tipo | Mensajes | Qué se responde |
|---|---|---|---|
| ¿Quién eres? | Autenticación (*authentication*), tipo 1 | START, REPLY, CONTINUE | PASS, FAIL o «dame más datos» (GETUSER, GETPASS, GETDATA) |
| ¿Puedes hacer esto? | Autorización (*authorization*), tipo 2 | REQUEST, RESPONSE | PASS_ADD, PASS_REPL, FAIL o ERROR |
| ¿Qué hiciste? | Contabilidad (*accounting*), tipo 3 | REQUEST, REPLY | SUCCESS o ERROR |

Separarlas tiene una ventaja que se aprovecha mucho: un equipo puede autenticar contra un servidor, autorizar contra otro y mandar la contabilidad a un tercero, y la autorización se puede preguntar muchas veces durante una misma sesión, una por cada comando.

Así se ve la conversación cuando Daniela, del turno de noche, entra por SSH a `CORE-2`:

1. El router manda un **START** de autenticación: «hay alguien en la terminal `tty1`, desde la dirección `10.10.40.34`».
2. `tacacs-1` contesta un **REPLY** con estado **GETUSER**: «pídele el usuario», con el texto que el router debe mostrar.
3. El router le muestra `Usuario:` a Daniela y manda su respuesta en un **CONTINUE**.
4. `tacacs-1` contesta **GETPASS**: «ahora la contraseña».
5. El router manda la contraseña en otro **CONTINUE**.
6. `tacacs-1` la comprueba contra el directorio (y, si la política lo pide, un segundo factor, como en el [capítulo 14](https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html)) y contesta **PASS**.
7. El router pide la autorización para abrir una consola (`service=shell`) y recibe sus atributos: el nivel de privilegio, el tiempo de inactividad.
8. El router manda la contabilidad del inicio: «Daniela entró a las 2:41».

*Diagrama: **Una sesión de TACACS+ en `CORE-2`.** Tres participantes: la terminal de Daniela (SSH), el router `CORE-2` y `tacacs-1`; el tiempo corre hacia abajo. En la autenticación, ① START, ② REPLY GETUSER, ③ CONTINUE con el usuario, ④ REPLY GETPASS, ⑤ CONTINUE con la contraseña y ⑥ REPLY PASS. En la autorización de la consola, ⑦ REQUEST con `service=shell` y su RESPONSE PASS_ADD con `priv-lvl=7`. Luego, por cada comando que escribe Daniela: ⑧ REQUEST con `cmd=show` y PASS_ADD, el comando se ejecuta; ⑨ REQUEST con `cmd=configure` y FAIL, el router muestra «comando no autorizado». En la contabilidad, ⑩ REQUEST START al entrar, un STOP por cada comando ejecutado y otro al salir. A la derecha, las tres conversaciones con sus colores.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/12-tacacs-plus.html#12-diagrama-2))

Cada paquete TACACS+ empieza con una **cabecera** de 12 bytes que dice la versión, el tipo (1, 2 o 3), el número de secuencia dentro de la conversación (el primer paquete es el 1, la respuesta el 2, y así), unas banderas, un **identificador de sesión** de 4 bytes elegido al azar y el largo del cuerpo. El cuerpo, con los datos, va «cifrado»; las comillas tienen razón de ser, y se explican más abajo.

## Autorizar comando por comando

Lo que hace a TACACS+ indispensable en un NOC es la **autorización por comando** (*command authorization*). Cuando está activa, el router no ejecuta nada sin preguntar. Cada línea que la persona escribe se convierte en un REQUEST de autorización con **pares atributo-valor** (*attribute-value pairs*, AV) que describen el comando: `service=shell`, `cmd=show`, `cmd-arg=ip`, `cmd-arg=route`. El servidor compara con la política y contesta en milisegundos. Si contesta FAIL, el router muestra un mensaje y el comando no se ejecuta.

En Fibra Ejemplo, Irene y Beatriz escribieron la política por roles, a partir de lo que cada persona necesita para su trabajo:

| Rol | Quién | Qué puede escribir | En qué equipos |
|---|---|---|---|
| Técnico de campo | Jorge, Marta, Raúl | Solo comandos de lectura (`show`), `ping` y `traceroute` | Las OLT de su zona |
| Operadora del NOC | Daniela | Lectura, `ping`, `traceroute` y limpiar contadores (`clear counters`); **no** entra al modo de configuración | Todos |
| Ingeniero de guardia | Rodrigo | Además, configurar rutas e interfaces; ni reiniciar el equipo ni borrar la configuración | Todos |
| Jefa de turno | Beatriz | Casi todo, incluido reiniciar un equipo | Todos |
| Nadie | — | Borrar la configuración guardada (`write erase`, `erase startup-config`) | Ninguno: se hace en el laboratorio |

Las reglas suelen escribirse como **expresiones regulares** (*regular expressions*), patrones de texto: «permitir `show .*`», «negar `.*erase.*`». El orden importa, y la regla por omisión también: en Fibra Ejemplo, lo que no está permitido explícitamente está negado.

Hay un detalle del lenguaje de los equipos que conviene conocer. Muchos routers tienen **niveles de privilegio** (*privilege levels*) del 0 al 15: el 1 permite mirar y el 15, todo. TACACS+ puede asignar un nivel al entrar (con el atributo `priv-lvl`), y para algunas organizaciones eso alcanza. Pero los niveles son gruesos: no distinguen entre «apagar el puerto de un cliente» y «apagar el enlace con el núcleo». La autorización por comando sí.

Escribe tú la política y ponla a prueba.

> **Laboratorio interactivo: Escribe la política**
>
> Define qué puede hacer cada rol del NOC de Fibra Ejemplo marcando categorías de comandos, elige una persona y un equipo y escribe comandos como si fueras ella. Mira cuáles acepta `tacacs-1`, cuáles rechaza, con qué regla, y qué línea queda en la contabilidad.
>
> Simplificado: un servidor real compara con expresiones regulares y puede tener reglas por grupo de equipos y por horario. Jorge trabaja en la zona de la central Norte, así que su rol solo alcanza a las OLT de esa central.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/12-tacacs-plus.html#12-lab-1

## La contabilidad de comandos: quién escribió qué, en qué equipo y a qué hora

Con la contabilidad activa, el router manda un REQUEST de contabilidad al servidor por cada evento: un **START** cuando alguien entra, un **STOP** cuando sale y, si se pidió, un STOP por cada comando ejecutado, con el texto completo del comando. Cada registro lleva el usuario, el equipo, la terminal, la dirección de origen, un identificador de tarea (`task_id`) que une el inicio y el fin, y las horas. Los equipos pueden mandar también un **WATCHDOG**, un aviso periódico de que la sesión sigue abierta.

Así se ven, en el registro de `tacacs-1`, unas líneas de la madrugada del miércoles (simplificadas):

```
2026-11-25 02:41:07  CORE-2       daniela  tty1  10.10.40.34  start  task_id=4410  service=shell
2026-11-25 02:41:22  CORE-2       daniela  tty1  10.10.40.34  stop   task_id=4411  cmd=show ip route summary
2026-11-25 02:58:40  OLT-NORTE-1  jorge    tty3  10.10.40.33  stop   task_id=4412  cmd=show interface gpon 0/5/3
2026-11-25 02:59:03  OLT-NORTE-1  jorge    tty3  10.10.40.33  stop   task_id=4398  service=shell  elapsed_time=1103
```

La contabilidad es **evidencia**. Para que valga como tal tiene que cumplir lo mismo que la contabilidad de RADIUS del [capítulo 6](https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html): la hora de todos los equipos sincronizada por NTP, un plazo de guarda definido, una copia en un sistema que los administradores de red no puedan editar (el **SIEM**, *Security Information and Event Management*, el sistema de gestión de eventos de seguridad, es el lugar habitual) y la regla de que nadie puede borrar sus propias líneas.

Un aviso importante: la contabilidad solo registra lo que pasa por el router con TACACS+ activo. Lo que se cambia por otros caminos, como una API o un sistema de automatización con su propia cuenta, deja huella en otro lado. El curso [«Gestores de OLT»](https://aaramirez.github.io/gestores-de-olt/temario.html) cuenta cómo se juntan los dos registros para que cada cambio tenga dueño.

Ahora ponte en el lugar de Beatriz el miércoles a las 8:00.

> **Laboratorio interactivo: ¿Quién cambió esto?**
>
> El router `AGR-NORTE-1` de Fibra Ejemplo perdió la ruta hacia la red `10.30.0.0/16` a las 3:07 de la mañana. Tienes la contabilidad de TACACS+ de toda la noche, con cientos de líneas de varios equipos y personas. Filtra por equipo, por persona, por hora y por texto, y encuentra el comando, la persona y la terminal.
>
> Registro simulado de la madrugada del miércoles 25 de noviembre de 2026. La cuenta `svc-respaldos` es la del sistema que copia las configuraciones cada noche.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/12-tacacs-plus.html#12-lab-2

## El cifrado de TACACS+ y su debilidad, y TACACS+ sobre TLS 1.3

TACACS+ tiene una ventaja sobre RADIUS que se repite en todos los manuales: **cifra el cuerpo entero** del paquete, no solo la contraseña. Eso es cierto a medias, y la [RFC 8907](https://www.rfc-editor.org/rfc/rfc8907) lo dice con honestidad: no lo llama cifrado, lo llama **ofuscación** (*obfuscation*), y advierte que no es seguro.

Funciona así. El equipo y el servidor comparten una **clave** secreta, como el secreto de RADIUS. Con el identificador de sesión, la clave, la versión y el número de secuencia, calculan un MD5; luego otro MD5 con lo mismo más el resultado anterior, y así hasta tener tantos bytes como el cuerpo. Esa tira de bytes, el **relleno** (*pad*), se combina byte a byte con el cuerpo mediante un **o exclusivo** (*XOR*). Del otro lado, el mismo cálculo deshace la operación.

*Diagrama: **El paquete TACACS+ por dentro, ayer y hoy.** Arriba, el paquete clásico por TCP 49: la cabecera de 12 bytes en claro (versión, tipo, secuencia, banderas, identificador de sesión y largo) y el cuerpo ofuscado. Debajo, cómo se fabrica el relleno: MD5 del identificador de sesión, la clave, la versión y la secuencia; luego MD5 de lo mismo más el resultado anterior, encadenados, y el XOR con el cuerpo. En naranja, las tres debilidades: la clave es la misma en muchos equipos, no hay firma que detecte un cambio y quien capture un paquete puede probar claves en su computadora. Abajo, el paquete con TACACS+ sobre TLS 1.3 por el puerto 300: el mismo paquete con la bandera «sin ofuscar» prendida, dentro de un túnel TLS con certificados en los dos lados.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/12-tacacs-plus.html#12-diagrama-3))

Las debilidades son tres, y se parecen a las de RADIUS del [capítulo 5](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html):

- **La cabecera va en claro**, con el tipo de paquete y el identificador de sesión. Un espía sabe qué clase de conversación es y la puede seguir.
- **No hay firma.** El XOR no detecta cambios: un atacante en el camino que cambie un bit del cuerpo cambia el mismo bit del texto original, y nadie se entera. Conociendo la estructura del mensaje, puede convertir un FAIL en un PASS sin saber la clave.
- **La clave se puede adivinar fuera de línea.** El cuerpo tiene una estructura conocida: los primeros bytes dicen qué acción es y cuánto miden el usuario, el puerto y la contraseña. Quien capture un solo paquete puede probar claves de un diccionario en su computadora hasta que el resultado «tenga sentido». Y como muchas organizaciones usan la misma clave en todos sus equipos, una clave descubierta abre todo.

### Práctica (en la terminal): Ofusca y rompe un paquete TACACS+ en tu computadora

Vas a guardar este programa de Python como `tacacs_ofuscado.py` y a correrlo. Arma el primer paquete de una autenticación (un START con usuario y contraseña, como lo manda un router), lo ofusca como dice la [RFC 8907](https://www.rfc-editor.org/rfc/rfc8907) con una clave de laboratorio corta y después hace de espía: prueba claves de un diccionario sobre el paquete capturado hasta encontrar la que «tiene sentido». No usa la red: todo pasa dentro del programa. Necesitas Python 3.

```
# TACACS+ ofuscado con MD5 (RFC 8907, sección 4.5). Todo es de laboratorio y corre solo en tu computadora.
import hashlib, os, struct

def relleno(session_id, clave, version, seq, n):
    sale, previo = b"", b""
    while len(sale) < n:
        previo = hashlib.md5(struct.pack("!I", session_id) + clave + bytes([version, seq]) + previo).digest()
        sale += previo
    return sale[:n]

def ofuscar(cuerpo, session_id, clave, version, seq):
    return bytes(a ^ b for a, b in zip(cuerpo, relleno(session_id, clave, version, seq, len(cuerpo))))

# 1. El router arma un START de autenticación PAP para la usuaria daniela
usuario, puerto, remoto, clave_usuario = b"daniela", b"tty1", b"10.10.40.34", b"Turno-Noche-7"
cuerpo = struct.pack("!BBBBBBBB", 1, 1, 2, 1, len(usuario), len(puerto), len(remoto), len(clave_usuario))
cuerpo += usuario + puerto + remoto + clave_usuario
session_id, version, seq = struct.unpack("!I", os.urandom(4))[0], 0xC1, 1
secreto = b"noc2024"                      # clave compartida de laboratorio, corta a propósito
cabecera = struct.pack("!BBBBII", version, 1, seq, 0, session_id, len(cuerpo))
paquete = cabecera + ofuscar(cuerpo, session_id, secreto, version, seq)
print("Lo que viaja por TCP 49:", paquete.hex())

# 2. Un espía con el paquete capturado prueba claves de un diccionario
v, t, s, f, sid, largo = struct.unpack("!BBBBII", paquete[:12])
diccionario = [b"cisco", b"tacacs", b"secreto", b"admin123", b"noc2023", b"noc2024", b"fibra"]
for intento in diccionario:
    claro = ofuscar(paquete[12:], sid, intento, v, s)
    accion, _, tipo, _, lu, lp, lr, ld = struct.unpack("!BBBBBBBB", claro[:8])
    if accion in (1, 2, 3, 4) and 8 + lu + lp + lr + ld == largo:
        print("Clave encontrada:", intento.decode())
        datos = claro[8:]
        print("Usuario:", datos[:lu].decode(), "| contraseña:", datos[lu + lp + lr:].decode())
        break
    print("Probé", intento.decode(), "y no cuadra")
```

```
# Windows (PowerShell)
python tacacs_ofuscado.py

# macOS y Linux
python3 tacacs_ofuscado.py
```

1. Corre el programa y mira la línea «Lo que viaja por TCP 49»: los primeros 24 caracteres hexadecimales son la cabecera, legible; el resto es el cuerpo ofuscado.
2. Mira cuántas claves prueba el espía antes de acertar y qué recupera.
3. Cambia `secreto` por una cadena larga y al azar (por ejemplo, de 30 caracteres) y vuelve a correrlo.

**Qué observar:** la cabecera empieza con `c10101`: versión, tipo 1 (autenticación) y secuencia 1, en claro. El espía no necesita romper MD5: le basta con que el cuerpo descifrado «cuadre» (una acción válida y largos que suman el total) para reconocer la clave correcta, y con ella lee el usuario y la contraseña de Daniela. Con una clave larga y al azar, el diccionario no la encuentra; pero las otras dos debilidades siguen ahí, y por eso la corrección de fondo no es una clave mejor, sino TLS. Las claves y contraseñas del programa son de laboratorio.

La corrección llegó en diciembre de 2025: la **[RFC 9887](https://www.rfc-editor.org/rfc/rfc9887)**, *TACACS+ over TLS 1.3*, que es una norma propuesta del IETF y actualiza la [RFC 8907](https://www.rfc-editor.org/rfc/rfc8907). Sus reglas son estrictas, y conviene conocerlas:

- TACACS+ viaja dentro de **TLS 1.3** como mínimo, en el **puerto TCP 300** (servicio `tacacss`), distinto del 49.
- La **autenticación mutua con certificados es obligatoria**: el equipo comprueba el certificado del servidor y el servidor, el del equipo. Las claves previamente compartidas son opcionales.
- Con TLS, **la ofuscación no se usa**: el equipo prende la bandera de «sin ofuscar» en cada paquete, y un servidor que reciba un paquete ofuscado dentro de TLS corta la sesión.
- El servidor TLS no acepta conexiones sin TLS en ese puerto, y un equipo **no debe volver a TCP 49** si TLS falla, para que un atacante no pueda forzar la versión vieja.

Para Fibra Ejemplo, la migración es un plan de varios años: los equipos nuevos deben soportar la [RFC 9887](https://www.rfc-editor.org/rfc/rfc9887) en su compra; mientras tanto, la red de gestión queda separada de todo lo demás, cada equipo con una clave distinta y larga, y `tacacs-1` y `tacacs-2` aceptan TCP 49 solo desde las direcciones de los equipos registrados.

## RADIUS o TACACS+ para administrar equipos

Muchos equipos de red aceptan los dos protocolos para su consola, y algunas organizaciones administran todo con RADIUS para tener un solo servidor. El servidor de ejemplo de este curso, de hecho, deja entrar al router `router-lab-1` por RADIUS, con un atributo de la marca W que dice su rol. ¿Qué se gana y qué se pierde?

|  | RADIUS | TACACS+ |
|---|---|---|
| Transporte | UDP 1812 y 1813, con reintentos | TCP 49 (o TLS en el 300) |
| Qué protege | Solo la contraseña (más la firma de los paquetes) | El cuerpo entero, ofuscado (o todo, con TLS) |
| Preguntas | Autenticación y autorización juntas | Las tres separadas |
| Autorización por comando | No: un rol o un nivel al entrar, con atributos | Sí: cada comando se pregunta |
| Contabilidad de comandos | Limitada, según el fabricante | Sí, cada comando con su texto |
| Uso típico | El acceso a la red: Wi-Fi, switches, VPN, banda ancha | La administración de los equipos de red |

La regla práctica que sigue Fibra Ejemplo: **RADIUS para que las personas y los equipos entren a la red; TACACS+ para que el personal técnico administre la red.** Para un equipo que solo habla RADIUS, se usa RADIUS con roles gruesos y se compensa con más registros en el propio equipo.

## La cuenta local de emergencia

Si todo depende de `tacacs-1` y `tacacs-2`, ¿qué pasa cuando los dos están caídos, o cuando la red de gestión se cortó justo en el enlace que lleva a ellos? Precisamente en ese momento alguien necesita entrar a un router para arreglarlo. Por eso cada equipo conserva una **cuenta local de emergencia** (*break-glass account*, la de «rompa el vidrio»), y el orden en que el equipo prueba los métodos importa mucho:

1. Primero, `tacacs-1`. Si contesta, **su respuesta es final**: si dice FAIL, la persona no entra, y el equipo **no** prueba la cuenta local.
2. Si `tacacs-1` no contesta en unos segundos, prueba `tacacs-2`.
3. Solo si ninguno contesta, el equipo acepta la cuenta local.

El punto 1 es el que más se configura mal: un equipo que prueba la cuenta local también cuando el servidor dice que no le regala la puerta a quien conozca la clave de emergencia. Y la cuenta de emergencia tiene sus propias reglas: una contraseña larga y distinta en cada equipo, guardada en un **gestor de secretos** (*vault*) o en un sobre cerrado, que se cambia después de cada uso; una alarma en el NOC cada vez que alguien entra con ella; y una revisión al día siguiente de qué se hizo, porque mientras el servidor está caído no hay contabilidad central.

*Diagrama: **Cuándo vale la cuenta de emergencia.** Un árbol de decisiones que empieza con «alguien entra a `CORE-2`». Primera pregunta: ¿contesta `tacacs-1`? Si contesta PASS, entra con su cuenta; si contesta FAIL, no entra, y en naranja la advertencia: no se prueba la cuenta local. Si no contesta, segunda pregunta: ¿contesta `tacacs-2`?, con las mismas dos salidas. Si tampoco contesta, la cuenta local de emergencia: entra con la clave del sobre, suena una alarma en el NOC y al día siguiente se cambia la clave y se revisa lo que se hizo.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/12-tacacs-plus.html#12-diagrama-4))

> **Un caso real.** Un operador FTTH de la región migró sus equipos a TACACS+ y configuró en todos el orden «primero el servidor, después la cuenta local». Meses después, una auditoría encontró que en un grupo de switches el orden estaba invertido por un error de la plantilla: la cuenta local se probaba **primero**, y solo si fallaba se consultaba al servidor. Nadie lo había notado porque casi nadie conocía la clave local, que era la misma en todos los equipos desde la instalación. Esos switches no dejaban contabilidad cuando se entraba con la cuenta local. La corrección incluyó revisar la plantilla, cambiar la clave local por una distinta en cada equipo guardada en un gestor de secretos, y agregar una prueba automática que entra a cada equipo con una cuenta rechazada a propósito y verifica que **no** pueda entrar.

## Servidores de código abierto y plataformas comerciales

Para montar `tacacs-1` y `tacacs-2` hay opciones libres maduras. **tac_plus** es el servidor que Cisco publicó como código libre en los noventa; la versión que mantiene Shrubbery Networks sigue en uso. **tac_plus** y **tac_plus-ng**, del proyecto *event-driven-servers* de Marc Huber, son reescrituras modernas: `tac_plus-ng` agrega reglas más expresivas, consultas a directorios LDAP y perfiles por grupo y por equipo. Entre las plataformas comerciales que hacen TACACS+, además de RADIUS y control de acceso, están Cisco ISE o Aruba ClearPass, como ejemplos. El [capítulo 15](https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html) monta `tac_plus` junto con FreeRADIUS para la sede de Fibra Ejemplo.

Antes de eso, puedes ver el protocolo funcionar en tu propia computadora con el servidor mínimo del proyecto de ejemplo del curso.

### Práctica (en la terminal): Autoriza comandos contra el TACACS+ de ejemplo

Vas a usar el proyecto de ejemplo del curso (`aaa-ejemplo`, con su entorno de Python instalado como dice su `README.md`): un servidor TACACS+ mínimo, `tacacs-1`, con los roles del NOC de Fibra Ejemplo en `tacacs/politica.toml`, y un cliente que hace de equipo de red. Todo corre en `127.0.0.1` y las claves son de laboratorio. El servidor escucha en el puerto 4949 y no en el 49, porque en Linux y macOS los puertos menores que 1024 piden permisos de administrador. Abre dos terminales en la carpeta `aaa-ejemplo`, con el entorno activado.

```
python -m tacacs.servidor --detalle
python -m tacacs.cliente --usuario daniela --clave daniela-lab-2026 --equipo OLT-NORTE-1 "show ont info 0/5/3" "configure terminal"
python -m tacacs.cliente --usuario rodrigo --clave rodrigo-lab-2026 --equipo AGR-NORTE-1 "show ip route" "configure terminal" "no ip route 10.30.0.0 255.255.0.0 10.10.1.2" "reload"
python -m tacacs.cliente --usuario beatriz --clave beatriz-lab-2026 --equipo CORE-1 "reload" "write erase"
python -m tacacs.cliente --usuario jorge --clave jorge-lab-2026 --equipo OLT-NORTE-1 --mostrar-bytes "show version"
python -m cap12.solucion
```

1. En la primera terminal, arranca el servidor con `--detalle`. Déjalo corriendo.
2. En la segunda, corre las tres sesiones de Daniela, Rodrigo y Beatriz y anota qué comandos pasan y cuáles no, y con qué regla.
3. Corre la sesión de Jorge con `--mostrar-bytes` y mira la cabecera y el cuerpo de un paquete.
4. Corre la solución del capítulo: compara los cuatro roles y busca, en una noche simulada de contabilidad, quién borró la ruta del `AGR-NORTE-1`.

**Qué observar:** cada comando es una conversación de autorización aparte. Daniela puede mirar pero no configurar; Rodrigo cambia rutas pero no reinicia; Beatriz puede reiniciar, pero `write erase` se niega para todos. Con `--mostrar-bytes`, la cabecera empieza con `c1 01 01`, a la vista, y el cuerpo en el cable no se parece al cuerpo en claro: es la ofuscación con MD5 de la sección anterior. La contabilidad queda en `registros/tacacs-1-contabilidad.jsonl`. El servidor es mínimo: sirve para leer el protocolo, no para una red real.

> **En la práctica.** Cuando alguien del NOC dice «el router no me deja entrar», hay tres respuestas posibles y el servidor las distingue. Si el registro de `tacacs-1` muestra un FAIL de autenticación, es la contraseña o el segundo factor. Si muestra un PASS de autenticación y un FAIL de autorización de `service=shell`, la persona existe pero su rol no tiene acceso a ese equipo. Y si el registro no muestra nada, el pedido nunca llegó: el router no alcanza al servidor, la clave compartida de ese equipo no coincide o el equipo no está registrado. En el último caso, la persona entrará con la cuenta de emergencia solo si **ningún** servidor contesta; si uno contesta con error de clave, no.

La idea con la que cierra este capítulo: **para administrar equipos se autoriza cada comando y se registra cada orden; la cuenta compartida es la puerta que se cierra primero.**

### Pruébate

- **¿Qué separa TACACS+ que RADIUS junta?**
  Respuesta: La autenticación y la autorización: en RADIUS viajan en el mismo Access-Accept; en TACACS+ son conversaciones distintas, y la autorización se puede preguntar una vez por cada comando.
- **¿Por qué TACACS+ usa TCP y qué ventaja da?**
  Respuesta: Porque cada conversación es una conexión con entrega garantizada y en orden; si el servidor está caído, el equipo lo sabe al instante en lugar de esperar reintentos.
- **¿Qué lleva un REQUEST de autorización de un comando?**
  Respuesta: Pares atributo-valor que describen el comando, como `service=shell`, `cmd=show` y `cmd-arg=ip`, además del usuario, el equipo y la terminal.
- **¿Por qué la [RFC 8907](https://www.rfc-editor.org/rfc/rfc8907) habla de ofuscación y no de cifrado?**
  Respuesta: Porque el cuerpo se combina con un relleno hecho con MD5 y la clave compartida, sin firma: no detecta cambios y permite probar claves fuera de línea con un paquete capturado.
- **¿Qué cambia la [RFC 9887](https://www.rfc-editor.org/rfc/rfc9887)?**
  Respuesta: TACACS+ viaja dentro de TLS 1.3 en el puerto 300, con certificados en los dos lados, sin ofuscación y sin volver a TCP 49 si TLS falla.
- **Si `tacacs-1` contesta FAIL, ¿el equipo debe probar la cuenta local de emergencia?**
  Respuesta: No. La cuenta local solo vale cuando ningún servidor contesta; un FAIL del servidor es una respuesta final.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué es una expresión regular y por qué un patrón mal escrito puede autorizar más comandos de los que se quería?
   Pista: busca «regex anchors ^ $ autorización de comandos».
2. ¿Qué es un ataque de inversión de bits (*bit flipping*) y por qué funciona contra un cifrado con XOR sin firma?
   Pista: busca «bit flipping attack stream cipher integrity».
3. ¿Qué es un gestor de secretos (*vault*) y cómo se rotan las contraseñas de emergencia automáticamente?
   Pista: busca «privileged access management break glass password rotation».
4. ¿Qué es NETCONF y por qué la automatización de redes también necesita su propio control de acceso?
   Pista: busca «NETCONF NACM [RFC 8341](https://www.rfc-editor.org/rfc/rfc8341)».

### Para saber más

- [RFC 8907: The TACACS+ Protocol (inglés)](https://www.rfc-editor.org/rfc/rfc8907) · norma
- [RFC 9887: TACACS+ sobre TLS 1.3 (inglés)](https://www.rfc-editor.org/rfc/rfc9887) · norma
- [tac_plus de Shrubbery Networks (inglés)](https://www.shrubbery.net/tac_plus/) · herramienta
- [event-driven-servers: tac_plus y tac_plus-ng (inglés)](https://github.com/MarcJHuber/event-driven-servers) · herramienta

---

# Diameter en la red móvil: autenticar, cobrar y aplicar políticas en 4G y 5G

*La red móvil también responde las tres preguntas, pero no puede darse el lujo de un pedido suelto por UDP: necesita conexiones que nunca se cortan, mensajes que van en las dos direcciones y un saldo que se descuenta mientras navegas. Este capítulo abre Diameter, el sucesor de RADIUS, y muestra qué cambia cuando Fibra Ejemplo empieza a vender telefonía móvil.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html.

Lunes, 9:30, sala de reuniones de Fibra Ejemplo. Fernando, el gerente de tecnología, trae la noticia: el acuerdo con un operador móvil está firmado y en seis meses Fibra Ejemplo venderá líneas móviles con su propia marca, prepago y postpago, sobre la red de ese operador. Mira a Irene, que es la dueña del sistema AAA de la empresa: «Ya tenemos dos servidores RADIUS para la sede y dos para la banda ancha. ¿Nos sirven para el móvil?».

Irene contesta con una pregunta: «¿Quién va a llevar la cuenta del saldo de un prepago mientras navega por el centro?». Ahí está el problema. Una sesión de datos móvil puede durar días, el teléfono cambia de antena cada pocos minutos y el saldo tiene que bajar en tiempo real, de modo que cuando llega a cero la red reaccione en segundos, no al día siguiente. Para eso la red móvil no usa RADIUS: usa **Diameter**. Este capítulo explica por qué, cómo se ve y qué parte de ese trabajo le toca a Fibra Ejemplo.

## Por qué RADIUS no alcanzaba, y qué trajo Diameter

RADIUS nació para los bancos de módems de los años noventa: un usuario llama, el equipo pregunta una vez, el servidor contesta y casi no se vuelven a hablar hasta que el usuario cuelga. Cuando los operadores móviles quisieron usarlo para sus redes de datos, a fines de esa década, chocaron con sus límites:

- **Viaja por UDP**, sin conexión: cada pedido es un papelito suelto, y quien pregunta solo descubre que el servidor está caído cuando un pedido real no tiene respuesta.
- **Habla casi solo en una dirección.** El equipo pregunta y el servidor responde. Que el servidor le hable al equipo por su cuenta llegó tarde, con el CoA y su puerto aparte (capítulo [Contar y cambiar en caliente](https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html)).
- **Los atributos miden un byte de largo** y caben, como mucho, 253 bytes por atributo; hay solo 256 códigos de atributo y 256 identificadores por conversación.
- **La seguridad es el secreto compartido con MD5**, salto por salto (capítulo [El secreto compartido y sus grietas](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html)).

**Diameter** («diámetro», un juego de palabras: el diámetro es el doble del radio, *radius*) es el protocolo que el IETF diseñó para reemplazarlo. Su versión actual es la **[RFC 6733](https://www.rfc-editor.org/rfc/rfc6733)**, de 2012, que reemplazó a la [RFC 3588](https://www.rfc-editor.org/rfc/rfc3588) original de 2003. No es compatible con RADIUS byte por byte, pero conserva sus ideas: pedidos y respuestas, pares de atributo y valor, aplicaciones para cada uso y la misma separación entre autenticar, autorizar y contar.

> **Imagínalo así.** RADIUS se parece a una ventanilla de trámites: cada persona llega con su papel, espera la respuesta y se va; si la ventanilla está cerrada, lo descubre al llegar. Diameter se parece a la línea directa entre dos oficinas que trabajan juntas todo el día: se presentan una vez al conectar («soy la sucursal Norte, atiendo cobros y políticas»), dejan la línea abierta, cada tanto preguntan «¿sigues ahí?» aunque no haya trabajo, y cualquiera de las dos puede hablar primero cuando lo necesita.

### Pares, presentación y vigilancia

En Diameter, cada servidor o equipo es un **nodo** (*node*) y dos nodos conectados directamente son **pares** (*peers*). La conexión entre pares viaja sobre **TCP** (*Transmission Control Protocol*, protocolo de control de transmisión) o sobre **SCTP** (*Stream Control Transmission Protocol*, protocolo de transmisión con control de flujos), el protocolo de transporte que prefieren las redes de telefonía porque admite varias direcciones por extremo y sobrevive a la caída de una de ellas. El puerto es el **3868**; con cifrado **TLS** (*Transport Layer Security*, seguridad de la capa de transporte) o **DTLS** (TLS sobre datagramas) desde el primer byte, el **5658**.

La vida de una conexión entre pares tiene cuatro momentos, y cada uno es un par de mensajes:

1. **CER/CEA** (*Capabilities-Exchange-Request/Answer*, pedido y respuesta de intercambio de capacidades). Apenas se abre la conexión, cada par dice quién es (`Origin-Host`, su nombre, y `Origin-Realm`, su dominio) y qué **aplicaciones** atiende. Si no tienen ninguna en común, la conexión se cierra.
2. **Los mensajes de trabajo**: pedidos de autenticación, de políticas o de cobro, en cualquier dirección.
3. **DWR/DWA** (*Device-Watchdog-Request/Answer*, pedido y respuesta de vigilancia). Si la línea pasa un rato sin tráfico (30 segundos es el valor que recomienda la [RFC 3539](https://www.rfc-editor.org/rfc/rfc3539)), un par pregunta «¿sigues ahí?». Si no hay respuesta, da la conexión por caída y manda el trabajo pendiente por otro par.
4. **DPR/DPA** (*Disconnect-Peer-Request/Answer*, pedido y respuesta de desconexión): la despedida ordenada, por ejemplo antes de un mantenimiento.

*Diagrama: **La vida de una conexión Diameter entre dos pares.** A la izquierda, el **PGW** del operador anfitrión; a la derecha, el servidor de cobro de Fibra Ejemplo; el tiempo corre hacia abajo. Primero se abre la conexión TCP o SCTP (punteada). ① y ② son la presentación: CER con el nombre, el dominio y las aplicaciones, y CEA con el resultado `2001`. ③ y ④ son trabajo: un pedido de cobro y su respuesta, por la misma conexión. ⑤ y ⑥, la vigilancia: tras 30 segundos sin tráfico, DWR y DWA. ⑦ es un pedido que manda el servidor por su cuenta, sin que nadie le pregunte. ⑧ y ⑨, la despedida con DPR y DPA. A la derecha, cada fase; abajo, lo que RADIUS hace distinto en cada una.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html#13-diagrama-1))

### El mensaje: una cabecera de 20 bytes y una lista de AVP

Como en RADIUS, un mensaje Diameter es una cabecera fija y una lista de pares de atributo y valor, que aquí se llaman **AVP** (*Attribute-Value Pair*, par atributo-valor). La cabecera también mide 20 bytes, pero los reparte de otra manera:

| Campo | Tamaño | Qué dice |
|---|---|---|
| Versión | 1 byte | Siempre 1 |
| Longitud | 3 bytes | El mensaje completo puede medir hasta 16 MB |
| Banderas | 1 byte | `R` (es un pedido), `P` (puede pasar por proxies), `E` (es un error), `T` (es un reenvío después de una caída) |
| Código de comando | 3 bytes | Qué mensaje es: 257 para CER/CEA, 280 para DWR/DWA, 272 para el control de crédito |
| Aplicación | 4 bytes | A qué aplicación pertenece: 0 para la base, 4 para el control de crédito |
| Salto a salto | 4 bytes | Empareja pedido y respuesta en cada salto (como el identificador de RADIUS, pero con 4.000 millones de valores) |
| Punta a punta | 4 bytes | Detecta duplicados entre el origen y el destino final |

Cada AVP lleva un código de 4 bytes, unas banderas, un largo y, si es de un organismo como el **3GPP** (*3rd Generation Partnership Project*, el consorcio que escribe las normas móviles), su número. La bandera `M` (*mandatory*, obligatorio) dice «si no entiendes este AVP, rechaza el mensaje», al revés de RADIUS. Un AVP también puede **agrupar** (*grouped*) a otros, como una carpeta con fichas.

El resultado de cada pedido viaja en el AVP `Result-Code`. Los que empiezan con 2 son éxito (`2001`, *DIAMETER_SUCCESS*); con 3, problemas de enrutamiento (`3002`, no se pudo entregar); con 4, fallas transitorias (`4012`, se acabó el crédito); con 5, fallas permanentes (`5030`, usuario desconocido).

|  | RADIUS | Diameter |
|---|---|---|
| Transporte | UDP, sin conexión | TCP o SCTP, conexión permanente entre pares |
| Quién habla primero | El equipo; el servidor solo con CoA, por otro puerto | Cualquiera de los dos, por la misma conexión |
| Saber si el otro vive | Status-Server, si está encendido | DWR/DWA, siempre |
| Código de atributo | 1 byte (256 valores) | 4 bytes |
| Atributo desconocido | Se ignora | Si lleva `M`, se rechaza el mensaje |
| Seguridad | Secreto compartido y MD5 | TLS, DTLS o IPsec entre pares |

## Aplicaciones e interfaces: S6a para autenticar al teléfono

Diameter por sí solo es un sobre. Lo que hace cada conversación lo define una **aplicación** (*application*), con su número, sus comandos y sus AVP. El IETF definió unas pocas, como la de control de crédito; el 3GPP, decenas: una por cada **interfaz** (*interface*), el par de funciones de la red móvil que conversan, con nombres cortos de letra y número.

En el núcleo 4G, el **EPC** (*Evolved Packet Core*, núcleo de paquetes evolucionado), las piezas que importan aquí son cinco. El curso «Cómo funciona un telco» las presenta en [La red móvil: 4G y 5G por dentro](https://aaramirez.github.io/telco/24-la-red-movil.html); aquí basta con su papel en el AAA:

- El **MME** (*Mobility Management Entity*, entidad de gestión de la movilidad) es quien recibe al teléfono cuando se enciende. En el lenguaje de este curso, es el equipo que controla la puerta.
- El **HSS** (*Home Subscriber Server*, servidor de abonados) guarda la clave secreta de cada SIM y el perfil de cada línea: es el servidor de autenticación y el directorio a la vez.
- El **PGW** (*PDN Gateway*, pasarela hacia las redes de datos) da la dirección IP y deja pasar el tráfico. Es el pariente móvil del BNG, y dentro de él vive el **PCEF** (*Policy and Charging Enforcement Function*, función que aplica políticas y cobro).
- El **PCRF** (*Policy and Charging Rules Function*, función de reglas de políticas y cobro) decide la velocidad y las reglas de cada sesión.
- El **OCS** (*Online Charging System*, sistema de cobro en línea) lleva el saldo y lo descuenta en tiempo real.

*Diagrama: **Las interfaces Diameter del núcleo 4G.** A la izquierda, el teléfono y la antena (eNodeB), en la franja del acceso. En el centro, el núcleo: el MME, el SGW y el PGW con su PCEF adentro. A la derecha, en la franja de sistemas, los servidores que contestan: el HSS, el PCRF y el OCS. Las líneas gruesas son el camino de los datos del cliente hacia Internet. Las líneas de color, rotuladas, son Diameter: **S6a** entre el MME y el HSS (autenticar y bajar el perfil), **Gx** entre el PGW y el PCRF (políticas), **Gy** entre el PGW y el OCS (saldo) y **Rx** entre el PCRF y la red de voz. Abajo, punteada, la interfaz **SGi** por donde el PGW puede preguntarle a un RADIUS externo.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html#13-diagrama-2))

**S6a** es la interfaz entre el MME y el HSS, y la define la norma **3GPP TS 29.272**. Cuando un teléfono se enciende y pide entrar, el MME no conoce su clave: la tiene el HSS. Entonces:

1. El MME manda un **AIR** (*Authentication-Information-Request*, pedido de información de autenticación) con la identidad de la SIM, el **IMSI** (*International Mobile Subscriber Identity*, identidad internacional del abonado móvil).
2. El HSS contesta con un **AIA**: uno o más **vectores de autenticación** (*authentication vectors*): un desafío al azar, la respuesta que se espera de la SIM, una prueba de que la red es legítima y las claves de cifrado. Es el desafío y respuesta del capítulo [Probar quién eres](https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html), pero el HSS nunca manda la clave secreta: manda desafíos ya calculados.
3. El MME le pasa el desafío al teléfono, compara la respuesta de la SIM con la esperada y, si coincide, manda un **ULR** (*Update-Location-Request*, pedido de actualización de ubicación): «este abonado está ahora conmigo».
4. El HSS contesta con un **ULA** que trae el **perfil del abonado** (*subscription data*): a qué redes de datos puede conectarse, con qué velocidad máxima y si puede usar el roaming. Es la autorización.

S6a tiene además mensajes que van del HSS al MME, sin que nadie pregunte: el **CLR** (*Cancel-Location-Request*) le dice a un MME que olvide a un abonado porque se registró en otro lado, y el **IDR** (*Insert-Subscriber-Data-Request*) le cambia el perfil en caliente. Es exactamente lo que Diameter permite y RADIUS no hacía con naturalidad.

## Gx: el PCRF le dice a la red qué reglas tiene cada sesión

Cuando el teléfono ya está registrado y abre una sesión de datos, el PGW tiene que saber qué velocidad darle y qué reglas aplicar. No lo decide solo: lo pregunta por **Gx** al PCRF, en la aplicación que define la norma **3GPP TS 29.212**.

Gx usa los mismos comandos que el control de crédito: **CCR** (*Credit-Control-Request*, pedido de control de crédito) y **CCA** (*Credit-Control-Answer*, su respuesta), con el código de comando 272. Lo que cambia es la aplicación y el significado de los AVP.

- Al abrir la sesión, el PGW manda un **CCR-I** (inicial) con el IMSI, el número de teléfono y la red de datos pedida.
- El PCRF contesta un **CCA-I** con las **reglas de cobro y políticas** (*PCC rules*, *Policy and Charging Control rules*): una velocidad máxima, reglas para ciertos tráficos (la voz con prioridad, una aplicación que no consume saldo) y los **disparadores** (*event triggers*) que piden volver a preguntar si algo cambia.
- Si algo cambia de su lado (el cliente compró una bolsa o se le acabó la de alta velocidad), el PCRF manda por su cuenta un **RAR** (*Re-Auth-Request*, pedido de reautorización) con las reglas nuevas, y el PGW contesta un **RAA**.

Ese RAR es el equivalente móvil del CoA que el curso «BNG» usa para cambiar el plan de una casa de 200 a 500 megas sin cortar la sesión ([Cambiar en caliente](https://aaramirez.github.io/bng/06-cambiar-en-caliente.html)). La diferencia es de forma: en RADIUS, el servidor se convierte en cliente y le escribe al equipo por otro puerto; en Diameter, el PCRF usa la misma conexión de siempre.

## Gy: la cuota que se pide, se gasta y se renueva

El cobro en línea es lo que hizo indispensable a Diameter. Un cliente prepago con 500 MB que navega a 20 Mbps los gasta en tres minutos y medio: la red tiene que descontar mientras navega y reaccionar en cuanto se acaba.

La interfaz se llama **Gy** y usa la aplicación de **control de crédito** (*Diameter Credit-Control Application*, número de aplicación 4). La definió la **[RFC 4006](https://www.rfc-editor.org/rfc/rfc4006)**, de 2005, y hoy la reemplaza la **[RFC 8506](https://www.rfc-editor.org/rfc/rfc8506)**, de 2019, que corrige y aclara el texto sin cambiar la idea; el 3GPP la adapta para el cobro móvil en su norma TS 32.299. Del lado de la red, quien pregunta es el PCEF dentro del PGW; del otro, el OCS.

La idea central es la **cuota** (*quota*): el OCS no le dice al PGW «este cliente tiene 500 MB», sino «te reservo 50 MB; cuando los gastes, vuelve». Así nunca se entrega más de lo que hay, y el saldo queda reservado en el OCS mientras se usa.

> **Imagínalo así.** Piensa en una barra de bocadillos con fichas. El cliente tiene saldo en su tarjeta, pero el mozo no le sirve toda la noche a cuenta: le da diez fichas, y cuando se le acaban, el cliente vuelve a la caja a pedir diez más, que la caja descuenta de su saldo. Cuando el saldo no alcanza para diez, la caja le da las que quedan y le avisa: «son las últimas». Cuando se terminan, el mozo ya sabe qué hacer: deja de servir o lo manda a la caja a recargar.

Una sesión de datos prepago recorre tres tipos de pedido, todos CCR con su CCA:

1. **CCR-I** (*INITIAL_REQUEST*, `CC-Request-Type` = 1), al abrir la sesión. El PGW pide unidades con el AVP `Requested-Service-Unit`. El OCS mira el saldo, reserva una parte y la entrega en `Granted-Service-Unit`, por ejemplo 50 MB, con un `Validity-Time`: vuelve antes de una hora aunque no la hayas gastado.
2. **CCR-U** (*UPDATE_REQUEST*, tipo 2), cada vez que la cuota se gasta o está por gastarse. El PGW informa cuánto se usó en `Used-Service-Unit` y pide más. El OCS descuenta lo usado del saldo, libera lo que sobró de la reserva y entrega una cuota nueva.
3. **CCR-T** (*TERMINATION_REQUEST*, tipo 3), al cerrar la sesión. El PGW informa el último consumo y el OCS cierra la cuenta.

Cuando el saldo no alcanza para una cuota completa, el OCS entrega lo que queda y agrega el AVP `Final-Unit-Indication`: «estas son las últimas unidades». Adentro va qué hacer cuando se gasten, en `Final-Unit-Action`: `TERMINATE` (0, cerrar la sesión), `REDIRECT` (1, mandar al cliente a una página, normalmente la de recarga) o `RESTRICT_ACCESS` (2, dejar pasar solo ciertos destinos). Si el cliente pide más cuando ya no hay nada, el OCS contesta con el resultado `4012`, *DIAMETER_CREDIT_LIMIT_REACHED*.

*Diagrama: **Una sesión prepago por Gy hasta que se acaba el saldo.** Tres participantes: el teléfono, el PGW (con su PCEF) y el OCS de Fibra Ejemplo; el tiempo corre hacia abajo y a la derecha se ve el saldo. ① El teléfono abre una sesión de datos. ② El PGW manda un CCR-I pidiendo unidades y ③ el OCS reserva 50 MB de los 120 que hay y los entrega. ④ El cliente navega. ⑤ Gastados los 50 MB, CCR-U con `Used-Service-Unit` = 50 MB y ⑥ el OCS descuenta y entrega otros 50. ⑦ Al gastarlos, otro CCR-U, y ⑧ el OCS entrega los 20 MB que quedan con `Final-Unit-Indication` y la acción `REDIRECT`. ⑨ Al gastarse, el PGW manda al teléfono al portal de recarga. ⑩ Al cerrar la sesión, CCR-T con el último consumo. A la derecha, el saldo baja de 120 a 0 MB en escalones.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html#13-diagrama-3))

Hay un detalle de diseño que conviene conocer: ¿qué hace el PGW si el OCS no contesta? Lo decide el AVP `Credit-Control-Failure-Handling`, que el OCS manda al empezar: `TERMINATE` (cortar), `CONTINUE` (dejar navegar y cobrar después) o `RETRY_AND_TERMINATE` (probar con otro OCS y, si tampoco, cortar). El PGW espera la respuesta un tiempo fijo, el temporizador **Tx**, que la RFC sugiere en 10 segundos. Es la misma decisión de negocio que el capítulo [Operar, escalar y proteger](https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html) plantea para el Wi-Fi de la sede: ¿dejar afuera a todos o dejar pasar sin control mientras el servidor vuelve?

Mira una sesión entera, pedido por pedido, y lo que pasa cuando se acaba el saldo.

> **Laboratorio interactivo: Se acaba el saldo**
>
> Elige el saldo del cliente prepago, el tamaño de la cuota que entrega el OCS y a qué velocidad navega. Avanza pedido por pedido (o deja correr el reloj) y mira cada CCR y CCA de Gy con sus AVP, el saldo y la reserva en el OCS. Cuando lleguen las últimas unidades, cambia la acción final (cortar, redirigir o restringir) y mira qué le pide el PCRF al PGW por Gx.
>
> Los mensajes están resumidos: un CCR real lleva además Session-Id, Origin-Host, Origin-Realm, el número de línea y otros AVP. Los tiempos son de ejemplo.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html#13-lab-1

### Práctica (en la terminal): Sigue una sesión prepago en el simulador de Gy

Vas a correr el simulador de Gy del proyecto de ejemplo del curso: un PGW y un OCS que se mandan los mensajes del control de crédito en tu computadora, sin red. Necesitas el proyecto `aaa-ejemplo` instalado con su entorno virtual (su `README.md` explica cómo).

Con el entorno activado, dentro de la carpeta `aaa-ejemplo`, los comandos son iguales en Windows, macOS y Linux:

```
python -m diameter.gy --saldo-mb 25 --cuota-mb 10 --accion redirect
python -m diameter.gy --saldo-mb 25 --cuota-mb 10 --accion redirect --hex
python -m cap13.solucion
```

1. Con el primero, una línea prepago de 25 MB navega con cuotas de 10 MB. Busca la presentación (`CER` y `CEA`, con `Auth-Application-Id = 4`), el `CCR` con `CC-Request-Type = INITIAL_REQUEST (1)` y la primera cuota concedida: `CC-Total-Octets = 10,000,000 bytes (10.0 MB)`.
2. Sigue los `CCR` de tipo `UPDATE_REQUEST (2)`: cada uno informa lo usado en `Used-Service-Unit`. Encuentra la respuesta que concede solo 5 MB con `Final-Unit-Indication` y `Final-Unit-Action = REDIRECT (1)`, y la siguiente, con `Result-Code = 4012 DIAMETER_CREDIT_LIMIT_REACHED`. El resumen final dice `14 mensajes (5 CCR), 25 MB usados, saldo final 0 MB`.
3. Con `--hex`, ubica en los primeros 20 bytes del primer `CCR` (`01 00 01 50 c0 00 01 10 00 00 00 04 …`) la versión, la longitud (336), las banderas (`c0`: pedido y apto para proxy), el comando (`0x110`, 272) y la aplicación (4).
4. La solución repite la línea con `TERMINATE` y `REDIRECT` en una tabla y compara el cobro con RADIUS.

**Qué observar:** la cuota se autoriza **antes** de usarse, así que el saldo nunca se pasa: cuando no alcanza para 10 MB, el OCS da los 5 que quedan y avisa que son los últimos. En medio aparece un par `DWR`/`DWA`: la vigilancia entre pares, aunque haya trabajo. Con `REDIRECT` la sesión no se corta, pasa a la política de recarga, que en la red real cambia el PCRF por Gx. La comparación final con RADIUS muestra la diferencia de fondo: la contabilidad de RADIUS cuenta lo que ya se usó y, para cortar a tiempo, el servidor tiene que mandar un CoA o un Disconnect.

## Agentes Diameter, roaming y una red de confianza con grietas

En una red pequeña, cada PGW podría tener una conexión directa con cada PCRF y cada OCS. En un operador con decenas de PGW y varios servidores de cada tipo, eso es una maraña. Diameter resuelve el problema con **agentes** (*agents*): nodos intermedios que reciben mensajes y los llevan a su destino según el dominio. La [RFC 6733](https://www.rfc-editor.org/rfc/rfc6733) define cuatro tipos: **relay** (retransmisor, pasa el mensaje según su `Destination-Realm`), **proxy** (además puede cambiarlo), **redirect** (contesta «el que buscas está en tal nodo») y **translation** (traduce, por ejemplo, a RADIUS).

En la práctica, cada operador pone en el centro de su núcleo un **DRA** (*Diameter Routing Agent*, agente de enrutamiento Diameter) que concentra las conexiones y reparte la carga, con la misma idea de los proxies por *realm* del capítulo [Proxies, realms y RadSec](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html). Los dominios del 3GPP tienen una forma fija, como `epc.mnc001.mcc001.3gppnetwork.org`.

### El roaming

Cuando una persona viaja a otro país y su teléfono se registra en una red extranjera, el MME de esa red tiene que hablar por S6a con el HSS del operador de origen, que es el único que tiene la clave de la SIM. Esos mensajes cruzan entre operadores por el **IPX** (*IP Packet Exchange*, intercambio de paquetes IP), una red privada de interconexión entre operadores que administran proveedores especializados bajo las reglas de la **GSMA** (la asociación mundial de operadores móviles). En el borde de cada operador hay un **DEA** (*Diameter Edge Agent*, agente Diameter de borde), el único punto por donde entran y salen los mensajes de otras redes.

*Diagrama: **Una visitante en roaming: S6a cruza dos operadores.** A la izquierda, la red visitada en otro país, con su antena, su MME y su DEA de borde. En el centro, la red de interconexión IPX, con un agente que enruta por dominio. A la derecha, la red de origen, con su DEA, su DRA central y su HSS. El pedido de autenticación (flechas de color) sale del MME visitado, cruza los dos DEA y el IPX y llega al HSS por el dominio de la SIM; la respuesta vuelve por el mismo camino. En rojo, dos riesgos: un mensaje falso que entra por el IPX haciéndose pasar por otro operador, y el filtro del DEA que debería detenerlo.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html#13-diagrama-4))

### Los riesgos de una red de confianza

Diameter heredó de las redes de telefonía viejas una suposición peligrosa: **dentro de la red de interconexión, todos son de confianza.** La conexión entre pares puede ir cifrada con TLS o IPsec, pero esa protección es salto por salto. Un mensaje que llega desde el IPX con un `Origin-Realm` de otro operador se cree, porque Diameter no trae una firma de punta a punta que pruebe de dónde salió.

Los investigadores y la propia GSMA documentaron lo que puede hacer quien consigue acceso a esa red: pedir la ubicación de un abonado ajeno, mandar un `Cancel-Location` falso que deja a un teléfono sin servicio o bajar un perfil para cometer fraude. Son los problemas que tuvo antes la señalización de la telefonía, **SS7** (*Signalling System No. 7*, sistema de señalización número 7).

La defensa es la de cualquier frontera: el DEA filtra según la interfaz y el sentido (un operador visitado puede pedir vectores, no cambiar perfiles), comprueba que el dominio de origen coincida con la conexión y anota todo; el mercado ofrece cortafuegos de señalización para eso. La lección vale también para RADIUS: una red privada no es una red segura.

## 5G: funciones que se llaman por HTTP/2, y lo que sigue usando Diameter

El núcleo 5G, que el 3GPP describe en la norma TS 23.501, cambió la forma de conversar. En lugar de interfaces punto a punto con Diameter, usa una **arquitectura basada en servicios** (*Service-Based Architecture*, SBA): cada función de red ofrece un conjunto de servicios por **HTTP/2**, la versión del protocolo de la web que permite muchos pedidos a la vez por la misma conexión, con datos en **JSON** (*JavaScript Object Notation*, notación de objetos de JavaScript). Las funciones se encuentran preguntando a un directorio, la **NRF** (*Network Repository Function*, función de repositorio de red).

Las piezas del AAA cambian de nombre y de idioma, pero no de papel:

| Papel | 4G (Diameter) | 5G (servicios sobre HTTP/2) |
|---|---|---|
| Controlar la puerta | MME | **AMF** (*Access and Mobility Management Function*, función de gestión del acceso y la movilidad) |
| Autenticar y guardar el perfil | HSS, por S6a | **AUSF** (*Authentication Server Function*, función de servidor de autenticación) y **UDM** (*Unified Data Management*, gestión unificada de datos) |
| Decidir las políticas | PCRF, por Gx | **PCF** (*Policy Control Function*, función de control de políticas) |
| Cobrar en línea | OCS, por Gy | **CHF** (*Charging Function*, función de cobro), con el servicio `Nchf` |
| Proteger la frontera con otros operadores | DEA | **SEPP** (*Security Edge Protection Proxy*, proxy de protección del borde) |

El SEPP es la corrección de lo que falló en el roaming de 4G: entre dos SEPP los mensajes van protegidos de punta a punta y el SEPP de llegada comprueba que vengan de quien dicen venir.

Diameter no desapareció. Muchas redes 5G arrancaron **no autónomas** (*Non-Standalone*, NSA): radio 5G con el núcleo 4G y todo su Diameter. El roaming con redes 4G sigue pasando por S6a, la voz sobre 4G y su plataforma, el **IMS** (*IP Multimedia Subsystem*, subsistema multimedia IP), usan Diameter, y las redes conviven años con funciones que hablan los dos idiomas.

## RADIUS en la red móvil: el APN privado de la empresa

Hay un rincón de la red móvil donde RADIUS sigue en su elemento, y es justo donde se cruza con el AAA corporativo de este curso. Una empresa puede contratar un **APN privado** (*Access Point Name*, nombre del punto de acceso): una red de datos móvil propia, a la que solo entran sus líneas, que en lugar de salir a Internet llega a la red de la empresa.

Cuando una de esas líneas abre una sesión, el PGW puede actuar como **cliente RADIUS** y preguntarle al servidor de la empresa por la interfaz **SGi** (norma 3GPP TS 29.061): un Access-Request con el número de la línea, el IMSI y, si los hay, un usuario y una clave. El servidor contesta Access-Accept (a veces con la dirección IP de la línea) o Access-Reject, y después recibe la contabilidad. Para él, el PGW es un equipo de red más.

Fibra Ejemplo lo va a usar para sus propios técnicos. Las tabletas de Jorge, Marta y Raúl llevan una SIM de la propia operadora con un APN privado, `campo.fibraejemplo.example`; cuando una tableta se conecta, el PGW del operador anfitrión le pregunta a `aaa-1`, el mismo servidor de la sede y la VPN, si esa línea sigue habilitada. Si una tableta se pierde, Irene la da de baja en un solo lugar y deja de entrar por el móvil, por la VPN y por el Wi-Fi a la vez.

## Fibra Ejemplo como operador móvil virtual

Fibra Ejemplo no va a construir antenas: será un **OMV** (operador móvil virtual; en inglés *MVNO*, *Mobile Virtual Network Operator*), una empresa que vende líneas con su marca sobre la red de otro, el **operador anfitrión** (*host operator*). Entre «revender con otra marca» y «tener todo menos las antenas» hay un abanico, y lo que se elige define qué parte del AAA queda en cada lado:

- **OMV liviano** (*light MVNO*): el anfitrión pone todo, SIM, HSS, PCRF y OCS incluidos; el OMV, la marca, la venta y la atención.
- **OMV con cobro propio**: el saldo lo lleva un OCS del OMV, conectado por Gy al PGW del anfitrión, que pone lo demás.
- **OMV completo** (*full MVNO*): su propio código de red, SIM, HSS, PCRF y OCS; del anfitrión, la radio y a veces el PGW.

Fernando y Silvana, la arquitecta de sistemas, eligen el camino del medio para empezar: SIM y HSS del anfitrión, y un OCS propio para tener libertad comercial en el prepago. Así, el AAA del móvil de Fibra Ejemplo queda repartido así:

| Pieza | Quién la pone | Protocolo con el otro lado |
|---|---|---|
| Radio, MME, SGW y PGW | Operador anfitrión | — |
| SIM y HSS (autenticar la línea) | Operador anfitrión | — |
| PCRF (velocidad y reglas) | Operador anfitrión, con los planes que le pasa Fibra Ejemplo | — |
| OCS (saldo prepago y bolsas) | Fibra Ejemplo, `ocs-1` y `ocs-2` | Diameter Gy, desde el PGW del anfitrión |
| RADIUS del APN privado de los técnicos | Fibra Ejemplo, `aaa-1` y `aaa-2` | RADIUS por SGi |
| Facturación, venta y atención | Fibra Ejemplo | Registros de consumo que entrega el anfitrión |

Irene se queda con dos tareas nuevas: que `ocs-1` y `ocs-2` acepten conexiones Diameter solo desde los nodos del anfitrión, por TLS y a través de su propio agente de borde, y que la decisión de qué pasa si los dos OCS se caen (`Credit-Control-Failure-Handling`) se escriba con el área comercial antes del lanzamiento, no la noche del problema.

Compara los dos protocolos haciendo el mismo trabajo.

> **Laboratorio interactivo: RADIUS frente a Diameter**
>
> Manda el mismo trabajo (autenticar una sesión, contar su consumo y cambiarle las reglas a mitad de camino) por RADIUS y por Diameter, lado a lado. Cuenta los mensajes y las conexiones. Después haz caer el servidor principal en el segundo que elijas y mira cuánto tarda cada protocolo en darse cuenta, cuántos pedidos quedan esperando y por dónde sigue el trabajo.
>
> Simplificado: RADIUS descubre la caída cuando un pedido agota sus intentos y marca el servidor como caído 60 s; después vuelve a probar con un pedido real. Diameter, en silencio, manda un DWR tras Tw sin tráfico y cambia de par si pasa otro Tw sin respuesta (RFC 3539); los pedidos pendientes se reenvían al otro par con la bandera T. Además, cada aplicación tiene su propio temporizador (en Gy, Tx, de 10 s) que puede mandar un pedido al otro par antes de que la vigilancia termine.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html#13-lab-2

> **Un caso real.** Un operador móvil virtual de la región lanzó su prepago con un OCS propio, conectado por Gy a la red del operador anfitrión. En la configuración inicial, el `Credit-Control-Failure-Handling` quedó en `CONTINUE`, puesto «para no molestar a los clientes» durante las pruebas. Meses después, una actualización dejó al OCS mudo una noche: los PGW esperaron sus diez segundos y siguieron dejando navegar a todos sin descontar nada. Fue una noche de datos regalados a toda la base prepago. El operador cambió la regla a `RETRY_AND_TERMINATE` con un segundo OCS en otro sitio, y agregó una alarma por sesiones abiertas sin pedidos de cuota.

> **En la práctica.** Cuando un cliente prepago dice «tengo saldo y no navego», el problema puede estar en tres lugares, y cada uno deja una huella distinta. Si el OCS registró un `4012` (crédito agotado) para esa línea, el saldo que ve el cliente no es el que ve el OCS: una recarga que no llegó o una bolsa vencida. Si el OCS no tiene ni un pedido de esa línea, el problema está antes: la sesión no se abrió, y es un asunto de cobertura, del perfil en el HSS o del APN. Y si el OCS entregó cuota pero el cliente navega lento, es una regla de velocidad del PCRF, no del saldo.

La idea con la que cierra este capítulo: **la red móvil nunca se apaga, así que su AAA tampoco: pares que se vigilan sin parar, mensajes en las dos direcciones y un saldo que se descuenta en cuotas mientras el cliente navega.**

### Pruébate

- **¿Qué tres diferencias de diseño separan a Diameter de RADIUS?**
  Respuesta: Conexiones permanentes entre pares sobre TCP o SCTP (no UDP suelto); cualquiera de los dos habla primero por la misma conexión (en RADIUS, el CoA va por otro puerto), y los pares se vigilan con DWR/DWA.
- **¿Para qué sirven CER/CEA y DWR/DWA?**
  Respuesta: CER/CEA es la presentación al abrir la conexión: cada par dice quién es y qué aplicaciones atiende. DWR/DWA es la vigilancia: si la línea pasa un rato sin tráfico, un par pregunta si el otro sigue ahí, y si no contesta, da la conexión por caída.
- **En S6a, ¿el HSS le manda al MME la clave secreta de la SIM?**
  Respuesta: No. Le manda vectores de autenticación ya calculados: un desafío, la respuesta esperada, la prueba de que la red es legítima y las claves de cifrado. La clave secreta nunca sale del HSS.
- **Un cliente prepago tiene 120 MB y el OCS entrega cuotas de 50 MB. ¿Cuántos CCR manda el PGW si el cliente gasta todo y después cierra la sesión?**
  Respuesta: Cuatro: un CCR-I (recibe 50), un CCR-U (informa 50, recibe 50), otro CCR-U (informa 50, recibe los últimos 20 con Final-Unit-Indication) y un CCR-T al cerrar (informa los 20).
- **¿Qué mensaje de Gx equivale al CoA de RADIUS, y en qué se diferencia su forma?**
  Respuesta: El RAR (Re-Auth-Request) que manda el PCRF al PGW con las reglas nuevas. En RADIUS el servidor se vuelve cliente y escribe al equipo por otro puerto (3799); en Diameter el PCRF usa la misma conexión de siempre.
- **¿Por qué el núcleo 5G no reemplazó del todo a Diameter?**
  Respuesta: Porque muchas redes 5G son no autónomas y usan el núcleo 4G, el roaming con redes 4G sigue pasando por S6a, el IMS de la voz usa Diameter y las redes conviven durante años con funciones que hablan los dos idiomas.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué son los flujos (*streams*) de SCTP y qué problema de bloqueo de TCP evitan?
   Pista: busca «SCTP streams head-of-line blocking [RFC 9260](https://www.rfc-editor.org/rfc/rfc9260)».
2. ¿Cómo calcula una SIM su respuesta en la autenticación AKA y qué son los algoritmos Milenage?
   Pista: busca «3GPP Milenage AKA».
3. ¿Qué son el MCC y el MNC, y cómo se arma con ellos el IMSI de una SIM?
   Pista: busca «estructura del IMSI MCC MNC MSIN».
4. ¿Qué es el *zero rating* y qué discusión de neutralidad de red generó?
   Pista: busca «zero rating neutralidad de red».
5. ¿Qué es un CDR y cómo se usa en la facturación diferida del postpago, frente al cobro en línea del prepago?
   Pista: busca «offline charging CDR Rf Ga».

### Para saber más

- [RFC 6733: Diameter Base Protocol (inglés)](https://www.rfc-editor.org/rfc/rfc6733) · norma
- [RFC 8506: Diameter Credit-Control Application (inglés)](https://www.rfc-editor.org/rfc/rfc8506) · norma
- [3GPP TS 29.272: interfaces S6a y S6d con el HSS (inglés)](https://www.3gpp.org/DynaReport/29272.htm) · norma
- [3GPP TS 29.212: control de políticas por Gx (inglés)](https://www.3gpp.org/DynaReport/29212.htm) · norma
- [3GPP TS 23.501: arquitectura del sistema 5G (inglés)](https://www.3gpp.org/DynaReport/23501.htm) · norma
- [La red móvil: 4G y 5G por dentro, capítulo 24 de Cómo funciona un telco](https://aaramirez.github.io/telco/24-la-red-movil.html) · lectura

---

# VPN, segundo factor y directorios: lo que está detrás del servidor AAA

*El servidor AAA casi nunca trabaja solo. Detrás de la VPN de los técnicos hay un servidor RADIUS que le pregunta al directorio quién es cada uno y a qué grupos pertenece, y a un servicio de segundo factor si de verdad es él. Este capítulo sigue ese pedido de punta a punta, mira por qué una notificación lenta puede dejar a alguien afuera y explica cómo los grupos del directorio se convierten en permisos.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html.

Martes, 7:50, en una esquina de Las Acacias. Jorge, técnico de campo de Fibra Ejemplo, tiene que revisar la configuración de una caja antes de abrirla, y para eso necesita entrar a la red de gestión desde su laptop. Abre la VPN, escribe su usuario y su contraseña, y espera la notificación en el teléfono para aprobar la entrada. El teléfono tiene poca señal. La notificación llega a los veinte segundos; Jorge la aprueba. La VPN ya le había dicho «autenticación fallida». Lo intenta otra vez y le llegan dos notificaciones juntas.

No es un error de Jorge ni de un solo sistema. Entre su laptop y el «sí» hay cuatro piezas en cadena: el concentrador de VPN, el servidor RADIUS, el directorio y el servicio de segundo factor, cada una con su propio reloj. Este capítulo recorre esa cadena y cómo los grupos del directorio se vuelven permisos.

> **Imagínalo así.** Piensa en la recepción de un edificio de oficinas. El guardia de la puerta (el concentrador de VPN) no conoce a nadie: llama por el interno a la recepción (el servidor AAA). La recepción tampoco guarda la lista del personal: la consulta en el registro de Recursos Humanos (el directorio), que dice si la persona trabaja ahí y en qué área. Para las áreas sensibles, la recepción además llama al celular de la persona y le pide que confirme que es ella (el segundo factor). Si esa llamada tarda demasiado, el guardia se cansa de esperar en el interno y cuelga, aunque al final la persona haya dicho que sí.

## La VPN de los técnicos: IKEv2 con EAP, y la VPN sobre TLS

Una **VPN** (*Virtual Private Network*, red privada virtual) es un túnel cifrado que lleva a una computadora que está en la calle hasta adentro de la red de la empresa, como si estuviera enchufada en la oficina. La puerta de ese túnel es el **concentrador de VPN** (*VPN concentrator*), el equipo que recibe los túneles de todos. Fibra Ejemplo tiene dos, `VPN-1` y `VPN-2`. Para el servidor AAA, el concentrador es un equipo de red más, un cliente RADIUS como un punto de acceso o un switch: pregunta por cada persona que quiere entrar y obedece la respuesta.

Hay dos familias de VPN, y las dos le preguntan a RADIUS, cada una a su manera.

### IPsec con IKEv2: el túnel que lleva EAP adentro

**IPsec** (*Internet Protocol Security*, seguridad del protocolo de Internet) cifra los paquetes en la capa de red. Antes de cifrar, las dos puntas tienen que ponerse de acuerdo en las claves y comprobar quién es quién; eso lo hace **IKEv2** (*Internet Key Exchange version 2*, intercambio de claves de Internet, versión 2), que define la **[RFC 7296](https://www.rfc-editor.org/rfc/rfc7296)**. IKEv2 sabe autenticar con certificados en los dos lados, pero para las personas tiene una opción mejor: llevar **EAP** adentro, el mismo sobre del capítulo [EAP](https://aaramirez.github.io/radius-y-aaa/08-eap.html). Así el concentrador no necesita entender el método: mete los mensajes EAP del usuario en RADIUS y se los pasa a `aaa-1`, como hace un punto de acceso con 802.1X.

La conversación tiene dos tramos y dos protocolos:

1. **IKE_SA_INIT.** La laptop y el concentrador intercambian números y acuerdan una clave para cifrar el resto de la conversación. Todavía nadie sabe quién es el otro.
2. **IKE_AUTH, primera parte.** El concentrador se identifica con su certificado, que la laptop comprueba (es el mismo cuidado que el capítulo [EAP-TLS, PEAP y EAP-TTLS](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html) exige con el certificado del servidor). La laptop no manda su propia prueba: dice «quiero usar EAP» y presenta una identidad.
3. **EAP por RADIUS.** Desde aquí, cada mensaje EAP de la laptop viaja dentro de IKEv2 hasta el concentrador, y del concentrador a `aaa-1` dentro de un Access-Request con `EAP-Message`. Las respuestas vuelven en Access-Challenge. Puede ser EAP-TLS con el certificado de la laptop o un método con contraseña.
4. **Access-Accept.** Al terminar, `aaa-1` manda el Access-Accept con los permisos y la clave que dejó EAP (la MSK). El concentrador y la laptop usan esa clave para la última prueba de IKE_AUTH: así cada uno demuestra que el otro participó de la misma autenticación.

*Diagrama: **Una VPN IKEv2 con EAP y RADIUS.** Cuatro participantes: la laptop de Jorge, `VPN-1`, `aaa-1` y el directorio; el tiempo corre hacia abajo. ① y ② son IKE_SA_INIT: las dos puntas acuerdan una clave, sin saber todavía quién es el otro. ③ La laptop pide entrar con EAP y presenta su identidad; ④ el concentrador responde con su certificado y la pasa a RADIUS. ⑤ `aaa-1` contesta con un Access-Challenge que trae el método EAP. ⑥ Siguen las rondas del método, cada una dentro de IKEv2 hacia la laptop y dentro de RADIUS hacia el servidor. ⑦ `aaa-1` consulta el directorio: ¿la persona existe, está activa y en qué grupos está? ⑧ Access-Accept con la clave de EAP y los permisos. ⑨ La última prueba de IKE_AUTH, firmada con esa clave, y el túnel queda abierto. A la izquierda, en violeta, lo que viaja en IKEv2; a la derecha, en rosa, lo que viaja en RADIUS.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html#14-diagrama-1))

### La VPN sobre TLS: usuario, contraseña y RADIUS detrás

La otra familia usa **TLS** (*Transport Layer Security*, seguridad de la capa de transporte), el mismo cifrado que protege las páginas web. Es la que muchos llaman «VPN SSL»: un cliente en la laptop, o a veces el navegador, abre una conexión cifrada con el concentrador y el túnel viaja por ella. Ejemplos del mercado son OpenVPN, que es de código abierto, y los productos de los fabricantes de cortafuegos.

En estas VPN, lo más común es que el usuario escriba su usuario y su contraseña dentro de la conexión TLS ya cifrada, y que el concentrador se los pase a RADIUS en un Access-Request con `User-Password`, es decir, con **PAP** (*Password Authentication Protocol*, protocolo de autenticación por contraseña). Suena peor de lo que es: hasta el concentrador va dentro de TLS, y de ahí a `aaa-1`, por la red de gestión, oculta con el secreto y con `Message-Authenticator` exigido o dentro de RadSec (capítulos [El secreto compartido y sus grietas](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html) y [Proxies, realms y RadSec](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html)). A cambio, PAP permite que `aaa-1` compruebe la contraseña en el directorio sin guardarla.

## El segundo factor por RADIUS: un código o una aprobación

Una contraseña se puede adivinar, robar con un correo falso o reutilizar de otra filtración. Por eso la VPN de Fibra Ejemplo pide un **segundo factor** (*second factor*), algo que la persona tiene, además de lo que sabe: el teléfono. Al conjunto se le dice **MFA** (*Multi-Factor Authentication*, autenticación de varios factores). El capítulo [Probar quién eres](https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html) explica los factores; aquí interesa cómo se agrega uno sin cambiar el concentrador, que solo sabe hablar RADIUS.

Hay dos maneras, y las dos usan piezas de RADIUS que ya conoces.

**Con un código y Access-Challenge.** El servidor comprueba la contraseña y, en lugar de aceptar, contesta un **Access-Challenge** con un `Reply-Message` («Escribe el código de tu aplicación») y un atributo `State`, una ficha que identifica esta conversación. El concentrador le muestra el mensaje a Jorge, que escribe los seis dígitos que ve en su teléfono. El concentrador manda un segundo Access-Request con el código en `User-Password` y el mismo `State`. Con eso el servidor sabe que es la segunda vuelta de la misma persona, comprueba el código y recién entonces acepta. Es la ronda extra que el capítulo [El paquete RADIUS](https://aaramirez.github.io/radius-y-aaa/03-el-paquete-radius.html) presentó con Access-Challenge.

**Con una aprobación en el teléfono** (*push*). El servidor comprueba la contraseña, le pide al servicio de segundo factor que mande una notificación al teléfono de Jorge y **se queda esperando** sin contestar al concentrador hasta que Jorge toque «Aprobar» o «Rechazar». No hace falta ninguna ronda extra de RADIUS: para el concentrador es un pedido normal que tarda en contestarse. Ahí está su comodidad y su problema.

*Diagrama: **Dos formas de pedir el segundo factor por RADIUS.** Cuatro participantes: la laptop de Jorge, `VPN-1`, `aaa-1` y el servicio de segundo factor con el teléfono. Arriba, con código: ① Access-Request con usuario y contraseña; `aaa-1` comprueba la contraseña en el directorio; ② Access-Challenge con «Escribe el código» y un `State`; ③ Jorge escribe los seis dígitos; ④ segundo Access-Request con el código y el mismo `State`; ⑤ Access-Accept. Abajo, con aprobación: ⑥ Access-Request con usuario y contraseña; ⑦ `aaa-1` le pide al servicio que notifique al teléfono y espera; ⑧ Jorge aprueba; ⑨ el servicio contesta «aprobado» y ⑩ `aaa-1` manda el Access-Accept. A la derecha, una barra con el reloj del concentrador: en la forma con código cada pedido dura menos de un segundo; en la de aprobación, uno solo dura lo que tarde Jorge.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html#14-diagrama-2))

## Tiempos de espera: cuando la notificación tarda más que la paciencia del equipo

Todo cliente RADIUS tiene un **tiempo de espera** (*timeout*): cuánto aguarda una respuesta antes de dar el pedido por perdido. Para un punto de acceso, unos pocos segundos tienen sentido, porque un servidor sano contesta en milisegundos y RADIUS va por UDP, donde los paquetes se pierden. Muchos equipos traen de fábrica entre 3 y 5 segundos, con 2 o 3 reintentos. Para una VPN con aprobación en el teléfono, ese valor es un desastre.

Mira lo que le pasó a Jorge a las 7:50, con `VPN-1` configurado en 5 segundos y 3 intentos en total:

- A los 0 segundos, `VPN-1` manda el pedido; `aaa-1` comprueba la contraseña y dispara la notificación.
- A los 5 segundos, sin respuesta, `VPN-1` reenvía el mismo pedido. Si `aaa-1` no reconoce el duplicado, dispara **otra** notificación.
- A los 10 segundos, el tercer intento.
- A los 15 segundos, `VPN-1` se rinde y le muestra a Jorge «autenticación fallida».
- A los 20 segundos llega la notificación al teléfono, que tenía poca señal. Jorge aprueba. `aaa-1` manda un Access-Accept que nadie espera.

La notificación es la parte más lenta de toda la cadena, y la que más varía: depende de la señal del teléfono, de los servicios de notificaciones de los fabricantes de teléfonos y, sobre todo, de la persona, que puede tener el teléfono en el bolsillo. Las correcciones son conocidas, y conviene aplicarlas juntas:

- **Subir el tiempo de espera del concentrador** a 30 o 60 segundos para ese servidor, con un solo intento o con reintentos que el servidor reconozca como duplicados. Los fabricantes de servicios de segundo factor lo indican en sus guías de integración.
- **Reconocer los duplicados en el servidor.** Un reenvío con el mismo identificador, el mismo autenticador y el mismo origen es el mismo pedido: no debe disparar otra notificación (capítulo [El paquete RADIUS](https://aaramirez.github.io/radius-y-aaa/03-el-paquete-radius.html)).
- **No poner un balanceador que mande cada reintento a un servidor distinto.** Si el reenvío cae en `aaa-2`, que no sabe nada del primero, la notificación se duplica sí o sí.
- **Ofrecer la alternativa del código.** Si la notificación no llega, Jorge puede escribir el código que su aplicación genera sin señal, con la forma de Access-Challenge.

Las notificaciones duplicadas son, además, un riesgo. Un atacante con la contraseña de alguien puede intentar entrar una y otra vez hasta que la persona, cansada, apriete «Aprobar»: es la **fatiga de MFA** (*MFA fatigue*), detrás de intrusiones conocidas. Las defensas son limitar los intentos por persona y por hora, mostrar en la notificación desde dónde se intenta entrar y pedir que la persona escriba en el teléfono un número que aparece en la pantalla de la VPN (la **coincidencia de números**, *number matching*), algo que un atacante remoto no puede ver.

> **Laboratorio interactivo: Entra a la VPN**
>
> Jorge abre la VPN desde la calle. Mueve el tiempo de espera y los reintentos de `VPN-1`, cuánto tarda el directorio y cuánto tarda la notificación en llegar y Jorge en aprobarla. Elige si `aaa-1` reconoce los duplicados. Mira el pedido viajar del concentrador a RADIUS, al directorio y al segundo factor, y descubre dónde se pierde el tiempo, cuántas notificaciones recibe Jorge y si al final entra.
>
> Los tiempos son de ejemplo. En el modo de código, «responde» es el tiempo que tarda Jorge en leer y escribir los seis dígitos.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html#14-lab-1

## Códigos de un solo uso: TOTP, y por qué el SMS es el factor más débil

Los seis dígitos que muestra la aplicación del teléfono de Jorge no vienen de ningún servidor: el teléfono los calcula solo, sin señal. La receta es pública y se llama **TOTP** (*Time-based One-Time Password*, contraseña de un solo uso basada en el tiempo), que define la **[RFC 6238](https://www.rfc-editor.org/rfc/rfc6238)**.

El día que Jorge activó su segundo factor, el servidor generó una **semilla** (*seed* o *secret*), una clave secreta de 20 bytes al azar, y se la pasó al teléfono con un código QR. Desde entonces los dos la guardan. Para calcular el código del momento:

1. Toman la hora actual en segundos desde el 1 de enero de 1970 y la dividen por 30. El resultado, sin decimales, es el número de **ventana** (*time step*): cambia cada 30 segundos.
2. Calculan un **HMAC** (*Hash-based Message Authentication Code*, código de autenticación de mensajes basado en una función *hash*) con la semilla y ese número. Por omisión se usa SHA-1; la RFC también admite SHA-256 y SHA-512.
3. Recortan el resultado a un número de seis dígitos, con el método de la [RFC 4226](https://www.rfc-editor.org/rfc/rfc4226), la de **HOTP** (el mismo código basado en un contador en lugar del reloj).

El servidor hace el mismo cálculo y compara. Como el reloj del teléfono puede estar algo adelantado o atrasado, suele aceptar también la ventana anterior y la siguiente: un código vale, en la práctica, hasta un minuto y medio. Y una vez usado, un buen servidor lo marca para que no se pueda repetir dentro de esa ventana.

*Diagrama: **De dónde salen los seis dígitos de TOTP.** Dos columnas idénticas, el teléfono de Jorge a la izquierda y `aaa-1` a la derecha, que no se hablan. Arriba, en cada una, la misma semilla secreta, guardada el día del alta. En el medio, cada una toma su propio reloj y lo divide por 30 para obtener el número de ventana. Debajo, las dos calculan HMAC-SHA-1 con la semilla y la ventana, y recortan el resultado a seis dígitos. Abajo, los dos números coinciden. A la derecha, una regla con las ventanas de 30 segundos: la actual en color y la anterior y la siguiente en gris, aceptadas por si los relojes difieren un poco.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html#14-diagrama-3))

### Práctica (en la terminal): Calcula un código TOTP con el vector de prueba de la RFC

La [RFC 6238](https://www.rfc-editor.org/rfc/rfc6238) trae, al final, una tabla de vectores de prueba: una semilla conocida, unas horas fijas y los códigos que debe dar cada una. Vas a calcular el primero con la biblioteca estándar de Python y después con el código de ejemplo del curso, y comprobar que coinciden. No necesitas ninguna cuenta: la semilla es la de la norma.

Con el entorno activado, dentro de la carpeta `aaa-ejemplo` (su `README.md` explica cómo instalarlo), los comandos son iguales en Windows, macOS y Linux. Los dos primeros calculan el vector de la norma; los otros tres hacen entrar a Jorge a la VPN contra el servidor del curso, que escucha en `127.0.0.1`. Deja `python -m radius.servidor` corriendo en una terminal y usa otra para el resto.

```
python -c "import hmac,hashlib,struct; k=b'12345678901234567890'; h=hmac.new(k,struct.pack('>Q',59//30),hashlib.sha1).digest(); o=h[-1]&15; print(str((struct.unpack('>I',h[o:o+4])[0]&0x7fffffff)%10**8).zfill(8))"
python -c "import pyotp,base64; print(pyotp.TOTP(base64.b32encode(b'12345678901234567890').decode(),digits=8).at(59))"
python -m radius.servidor
python -c "import pyotp; print(pyotp.TOTP('JBSWY3DPEHPK3PXPJBSWY3DPEHPK3PXP').now())"
python -m radius.radclient auth jorge jorge-lab-2026 --nas VPN-1
```

1. El primer comando hace a mano los tres pasos de la sección: divide el tiempo 59 por 30 (ventana 1), calcula HMAC-SHA-1 con la semilla de la norma (`12345678901234567890`) y recorta a 8 dígitos, como en la tabla de la RFC. Debe imprimir `94287082`.
2. El segundo pide lo mismo a `pyotp`, la biblioteca que usa el servidor del curso. La semilla va codificada en Base32, que es como la llevan los códigos QR.
3. Levanta el servidor y, en otra terminal, calcula el código de ahora de Jorge con su semilla de laboratorio (cuarto comando).
4. Con el último, `VPN-1` pregunta por Jorge. El servidor contesta un `Access-Challenge` y el programa te pide el código: escribe el que calculaste. Si tardas más de un minuto, calcula otro.
5. Corre otra vez el último comando y escribe el mismo código, antes de que cambie.

**Qué observar:** los dos primeros comandos dan `94287082`, el valor de la [RFC 6238](https://www.rfc-editor.org/rfc/rfc6238) para el tiempo 59 con SHA-1: la receta es pública y no depende de ningún servidor. En la VPN, la primera respuesta es `Access-Challenge` con `State` y `Reply-Message = 'Escribe el código de 6 dígitos de tu aplicación'`; el segundo `Access-Request` lleva el código en `User-Password` (oculto con el secreto) y **el mismo `State`**, y la respuesta es `Access-Accept` con `Framed-Pool = 'vpn-tecnicos'` y `Filter-Id = 'vpn-tecnicos'`. La segunda vez, con el mismo código todavía vigente, llega `Access-Reject` con «código de segundo factor ya usado»: el servidor anota cada código que acepta y no lo recibe de nuevo, así que a quien lo vio por encima del hombro de Jorge no le sirve.

### El SMS, el factor más débil

Muchos servicios mandan el código por **SMS** (*Short Message Service*, servicio de mensajes cortos). Es cómodo, porque no hay que instalar nada, pero es la forma más débil de segundo factor, y quien trabaja en un operador lo entiende mejor que nadie:

- **El cambio de SIM** (*SIM swap*). Un atacante convence a un agente de atención, con datos robados, de que perdió el teléfono y necesita un chip nuevo con el mismo número. Desde ese momento, los SMS le llegan a él. Lucía, que atiende en el centro de contacto, es la primera barrera contra ese fraude.
- **La red de señalización**. Los mensajes viajan por redes de operadores con las debilidades que el capítulo [Diameter en la red móvil](https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html) contó para el roaming.
- **El engaño** (*phishing*). El código se puede pedir con un sitio falso que lo reenvía al real en tiempo real, igual que un TOTP.

Por eso la guía de identidad digital del NIST de los Estados Unidos (SP 800-63B) trata el SMS como un autenticador «restringido». TOTP es mejor, porque no depende de la red, pero también se puede pedir con un sitio falso. Los únicos factores que resisten ese engaño son los que comprueban con quién están hablando, como las llaves de seguridad y las claves de acceso (*passkeys*) de **FIDO2**, que firman con una clave atada al nombre del sitio. Esas, en cambio, no pasan por RADIUS: viven en el mundo del inicio de sesión web, que cierra este capítulo.

## LDAP: preguntarle al directorio quién es y a qué grupos pertenece

Hasta aquí, `aaa-1` «comprobaba la contraseña» sin decir contra qué. En Fibra Ejemplo, `aaa-1` no guarda contraseñas propias: se las pregunta al **directorio** (*directory*), la base de datos donde viven los empleados, sus cuentas, sus contraseñas protegidas y sus grupos. Lo administra Graciela. El idioma para preguntarle es **LDAP** (*Lightweight Directory Access Protocol*, protocolo ligero de acceso a directorios), cuya versión 3 define la **[RFC 4511](https://www.rfc-editor.org/rfc/rfc4511)**.

> **Imagínalo así.** Un directorio es como la guía interna de una empresa grande, ordenada como un árbol: la empresa, sus áreas, las personas de cada área. Cada persona tiene una ficha con campos (nombre, correo, teléfono, área) y una dirección única dentro del árbol, que dice dónde está la ficha, del mismo modo que «Fibra Ejemplo, Personas, Jorge» dice dónde buscarla en un archivo de carpetas.

Cada ficha se llama **entrada** (*entry*) y su dirección es el **DN** (*Distinguished Name*, nombre distinguido), que se lee de la hoja a la raíz: `uid=jorge,ou=personas,dc=fibraejemplo,dc=example`. Cada entrada tiene **atributos** (*attributes*), como `cn` (nombre completo) o `mail`. Los grupos también son entradas, en su propia rama (`ou=grupos`), con un atributo `member` que lista a sus integrantes; algunos directorios, como Active Directory, agregan en cada persona el atributo inverso, `memberOf`. LDAP usa el puerto TCP **389**, y su versión cifrada, el **636** (LDAP sobre TLS, a veces llamado LDAPS); también se puede empezar en el 389 y cifrar con la operación **StartTLS**. Sin cifrado, una contraseña que viaja hacia el directorio va a la vista, así que entre `aaa-1` y el directorio siempre se cifra.

Las operaciones de LDAP que usa un servidor AAA son dos:

- **Bind** (vincular): presentarse ante el directorio con un DN y una contraseña. Si el directorio la acepta, la contraseña es correcta.
- **Search** (buscar): pedir las entradas que cumplen un **filtro** (*filter*) dentro de una rama del árbol, por ejemplo `(uid=jorge)`, y los atributos que interesan.

Con eso, autenticar a Jorge con PAP son tres pasos, que el módulo de LDAP de FreeRADIUS y casi todos los servidores RADIUS hacen igual:

1. `aaa-1` se presenta con su propia **cuenta de servicio** (*service account*), una cuenta del directorio que solo puede leer (en el laboratorio, `cn=lector-aaa,dc=fibraejemplo,dc=example`), y busca `(uid=jorge)` en `ou=personas`. Así obtiene el DN de Jorge y comprueba que la cuenta esté activa. Con una segunda búsqueda en `ou=grupos`, `(member=uid=jorge,ou=personas,…)`, obtiene sus grupos.
2. `aaa-1` hace un segundo bind, ahora con el DN de Jorge y la contraseña que él escribió. Si el directorio lo acepta, la contraseña es correcta. `aaa-1` nunca la vio guardada: solo se la presentó al dueño.
3. Con la respuesta del bind y los grupos de la búsqueda, `aaa-1` decide y contesta al concentrador.

*Diagrama: **Autenticar con LDAP: buscar, vincular y decidir.** Tres participantes: `VPN-1`, `aaa-1` y el directorio; el tiempo corre hacia abajo. ① `VPN-1` manda el Access-Request de Jorge con usuario y contraseña (PAP, dentro del túnel TLS y luego oculta con el secreto). ② `aaa-1` abre una conexión cifrada con el directorio y se presenta con su cuenta de servicio, de solo lectura (bind). ③ Busca `(uid=jorge)` en `ou=personas` y ④ recibe el DN de Jorge. ⑤ Busca en `ou=grupos` los grupos que lo tienen como `member` y ⑥ recibe uno: `tecnicos`. ⑦ `aaa-1` hace un segundo bind con el DN de Jorge y la contraseña recibida, y ⑧ el directorio contesta «correcto». ⑨ `aaa-1` traduce el grupo en permisos y manda el Access-Accept. A la derecha, qué responde cada tramo: quién es (②–⑥), si la contraseña es correcta (⑦–⑧) y qué puede hacer (⑨).* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html#14-diagrama-4))

### Práctica (en la terminal): Pregúntale a un directorio LDAP

Vas a hacer las dos operaciones de un servidor AAA, buscar y vincular, contra un directorio. El directorio público de pruebas que suele usarse para esto no respondió al preparar el curso, así que vas a usar el directorio simulado del proyecto `aaa-ejemplo`: un LDAP de verdad en sus operaciones (la biblioteca `ldap3`), que vive dentro del programa y solo lo ves tú. Con el entorno activado, los comandos son iguales en Windows, macOS y Linux.

```
python -m directorio.ldap_local
python -c "from directorio.ldap_local import DirectorioLocal; d=DirectorioLocal(); print(d.grupo('jorge')); print(d.autenticar('jorge','jorge-lab-2026')); print(d.autenticar('jorge','otra')); d.mover('jorge','noc'); print(d.grupo('jorge'))"
python -m cap14.solucion
```

1. El primero lista a las personas del directorio `dc=fibraejemplo,dc=example`, su grupo y lo que el servidor AAA traduce de cada grupo: VLAN, red de la VPN y rol de TACACS+.
2. El segundo hace las operaciones de `aaa-1`, una por línea: busca el grupo de Jorge con la cuenta de servicio de solo lectura, hace un bind con su contraseña, otro con una contraseña falsa y, como haría Graciela con su cuenta de administración, lo mueve al grupo `noc`.
3. La solución recorre la VPN de Jorge con TOTP, mueve a Mariela de `finanzas` a `noc` y prueba CHAP y MS-CHAPv2 contra el directorio.

**Qué observar:** el segundo comando imprime `tecnicos`, `True`, `False` y `noc`: el bind dice si la contraseña es correcta sin que el servidor AAA la vea guardada. En la solución, al mover a Mariela, su VLAN pasa de 110 a 120 y su rol de TACACS+ de «sin consola» a «operador» sin tocar el servidor AAA; la VPN sigue cerrada porque el grupo `noc` exige un segundo factor que ella no tiene registrado. Al final, CHAP y MS-CHAPv2 terminan en `Access-Reject`: CHAP necesita la contraseña en claro y MS-CHAPv2 el hash NT, y un directorio LDAP no entrega ninguno de los dos.

## Active Directory y MS-CHAPv2: por qué el servidor RADIUS tiene que unirse al dominio

En muchas empresas el directorio es **Active Directory** (AD), el de Microsoft, que habla LDAP pero tiene sus propias reglas. Con PAP no hay problema: `aaa-1` hace un bind con la contraseña de Jorge y AD contesta sí o no. El problema aparece con **PEAP**, el método más común en el Wi-Fi de las empresas con AD, que adentro de su túnel usa **MS-CHAPv2** (capítulos [Probar quién eres](https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html) y [EAP-TLS, PEAP y EAP-TTLS](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html)).

MS-CHAPv2 es un desafío y respuesta: la contraseña no viaja, viaja una respuesta calculada a partir de su ***hash* NT** (una huella de la contraseña que Windows usa desde hace décadas). Para comprobarla, el servidor necesita ese hash. Y AD, con buen criterio, **no se lo entrega a nadie** por LDAP: ni a la cuenta de servicio de `aaa-1` ni a un administrador que lo pida.

La salida es que el servidor RADIUS **se una al dominio** (*domain join*), como si fuera una computadora más de la empresa. Una vez unido, puede pedirle a AD, por un canal propio de Windows llamado **Netlogon**, que compruebe una respuesta de MS-CHAPv2 sin revelarle el hash. Así trabaja el servidor de Microsoft para RADIUS, el **NPS** (*Network Policy Server*, servidor de políticas de red), un ejemplo del mercado. En Linux, FreeRADIUS se une al dominio con **Samba**, el software de código abierto que habla los protocolos de Windows, y su módulo `mschap` consulta cada respuesta con el programa `ntlm_auth`.

Ese diseño trae costos que conviene conocer antes de elegirlo:

- **El servidor RADIUS queda atado al dominio**: si pierde la relación de confianza con AD (una clave de máquina vencida, un reloj desfasado más de unos minutos), dejan de entrar todos los que usan PEAP.
- **MS-CHAPv2 es débil**: una captura de la conversación, sin túnel o con un túnel mal validado, se rompe probando una sola clave DES, como contó el capítulo [Probar quién eres](https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html). Por eso la validación del certificado del servidor no es opcional.
- **Windows mismo se aleja de él**: con *Credential Guard*, que las versiones recientes de Windows activan por omisión en muchos equipos de empresa, el inicio de sesión automático con MS-CHAPv2 en el Wi-Fi deja de funcionar, y Microsoft recomienda pasar a métodos con certificado.

Es una razón más para el plan de Irene: EAP-TLS con certificados en los equipos de la empresa, y PEAP solo como transición. Con EAP-TLS, `aaa-1` no necesita ninguna contraseña: comprueba el certificado y le pregunta al directorio, con una búsqueda simple, si la persona sigue activa y en qué grupos está.

## De los grupos del directorio a los atributos de la respuesta

El directorio dice a qué grupos pertenece cada persona. El equipo de red no entiende de grupos: entiende atributos (capítulo [Autorizar con atributos](https://aaramirez.github.io/radius-y-aaa/04-autorizar-con-atributos.html)). El trabajo del servidor AAA es **traducir**. En Fibra Ejemplo, Irene y Graciela escribieron una tabla con una fila por grupo y una columna por puerta:

| Grupo del directorio | Wi-Fi y cable de la sede | VPN de técnicos | Consolas de los equipos (TACACS+) |
|---|---|---|---|
| `ventas` y `finanzas` | VLAN 110 (empleados) | No entra | No entra |
| `tecnicos` | VLAN 110 (empleados) | `vpn-tecnicos`: solo las OLT y las cajas de su zona | Rol técnico: mirar y probar (`show`, `ping`, `traceroute`) |
| `noc` | VLAN 120 (NOC) | `vpn-noc`: la red de gestión completa | Rol operador: mirar, probar y limpiar contadores |
| `ti` y `seguridad` | VLAN 130 (sistemas) | `vpn-ti` y `vpn-seguridad`: servidores y consolas de administración | Rol jefa de turno, casi todo (`ti`), u operador (`seguridad`) |
| `cuarentena` | VLAN 999 (cuarentena) | No entra | No entra |

Los atributos son los de capítulos anteriores: los tres `Tunnel-*` para el Wi-Fi y los switches, `Framed-Pool` y `Filter-Id` para el concentrador de VPN, y los roles de TACACS+, que viajan por otro protocolo (capítulo [TACACS+](https://aaramirez.github.io/radius-y-aaa/12-tacacs-plus.html)) pero salen del mismo directorio. Así, cuando Graciela mueve a una persona de `tecnicos` a `noc`, cambian a la vez su VPN y sus consolas, sin tocar un solo equipo.

Hay tres reglas que evitan sorpresas:

- **Un orden de prioridad escrito.** Una persona puede estar en varios grupos. Si Rodrigo está en `noc` y en `cuarentena`, gana `cuarentena`: las reglas que quitan se evalúan antes que las que dan.
- **Rechazar por omisión.** Una persona que no está en ningún grupo con acceso a la VPN recibe un Access-Reject, no los permisos de un grupo «por defecto». Es la misma lección del `DEFAULT` peligroso que el curso «Automatizar el BNG» cuenta en [FreeRADIUS por dentro](https://aaramirez.github.io/automatizacion-del-bng/06-freeradius-por-dentro.html).
- **El cambio llega en la próxima autenticación.** Si Graciela saca a alguien de `noc` mientras tiene la VPN abierta, conserva sus permisos hasta reconectarse, salvo que `aaa-1` mande un CoA o un Disconnect (capítulo [Contar y cambiar en caliente](https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html)). Para una baja por despido, el procedimiento incluye las dos cosas: el directorio y el Disconnect.

> **Laboratorio interactivo: Grupos a permisos**
>
> Cambia de grupo del directorio, con las casillas de cada fila, a cinco empleados de Fibra Ejemplo y mira, en tres columnas, cómo cambian a la vez su VLAN en la sede, las redes que alcanzan por la VPN y los comandos que pueden escribir en las consolas. Pon a alguien en dos grupos que se contradicen y mira qué regla gana; deja a alguien sin grupo y mira qué recibe.
>
> Regla de prioridad: **cuarentena** gana sobre todo; después **ti**, **noc**, **tecnicos** y **ventas**. Sin ningún grupo, la respuesta es un Access-Reject.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html#14-lab-2

## AAA de red frente al inicio de sesión web, y los servicios RADIUS en la nube

Todo lo de este curso es **AAA de red**: un equipo de red (un punto de acceso, un switch, un concentrador de VPN, un router) pregunta si deja pasar a alguien. Las aplicaciones web de la empresa (el correo, el sistema de tickets, el portal de recursos humanos) resuelven el mismo problema con otras herramientas, pensadas para el navegador:

- **SAML** (*Security Assertion Markup Language*, lenguaje de marcado para afirmaciones de seguridad): la aplicación manda al navegador al **proveedor de identidad** (*identity provider*, IdP), que autentica a la persona y la devuelve a la aplicación con una afirmación firmada en XML que dice quién es y a qué grupos pertenece.
- **OpenID Connect** (OIDC): la misma idea, más moderna, sobre **OAuth 2.0** y con datos en JSON. Es lo que hay detrás de los botones «Entrar con…».

La diferencia de fondo es el intermediario. En RADIUS, el equipo de red está en el medio y pasa la credencial (o el sobre EAP) al servidor. En SAML y OIDC, la credencial nunca pasa por la aplicación: el navegador va directo al proveedor de identidad, que puede pedir el segundo factor que quiera, incluso una llave FIDO2 que resiste el engaño. Por eso las empresas tienden a mover el inicio de sesión a un solo proveedor de identidad y a dejar RADIUS para lo que solo habla RADIUS: los equipos de red.

Los dos mundos se juntan. Muchos **proveedores de identidad en la nube** ofrecen un servicio RADIUS, o un agente que traduce RADIUS a su API, para que la VPN y el Wi-Fi usen las mismas identidades y el mismo segundo factor que la web; también hay **RADIUS como servicio**. Ejemplos del mercado: la extensión de NPS para Microsoft Entra ID, el agente RADIUS de Okta o JumpCloud. Las preguntas para elegir son las de este capítulo: dónde vive la contraseña, cómo llega el segundo factor, cuánto espera el equipo y qué pasa si se corta Internet en la sede.

> **Un caso real.** Un operador FTTH de la región activó la aprobación en el teléfono para la VPN de sus técnicos sin tocar la configuración de sus concentradores, que esperaban 5 segundos con tres intentos y repartían los reintentos entre dos servidores RADIUS. Los técnicos recibían dos o tres notificaciones por intento, muchas entradas fallaban aunque las aprobaran y algunos aprendieron a «aprobar todo». Un mes después, una contraseña filtrada terminó en una entrada aprobada a las dos de la mañana por un técnico dormido. La corrección fue triple: tiempo de espera de 60 segundos con un solo intento al mismo servidor, coincidencia de números en la notificación y un límite de cinco intentos por persona y por hora.

La idea con la que cierra este capítulo: **el servidor AAA no debería ser dueño de las identidades: consulta el directorio, suma el segundo factor sin perder de vista el reloj del equipo y traduce grupos en permisos.**

### Pruébate

- **En una VPN IKEv2 con EAP, ¿qué papel hace el concentrador respecto del método EAP?**
  Respuesta: Un intermediario que no lo entiende: lleva el EAP de la laptop dentro de IKEv2 y lo pasa a RADIUS, como un punto de acceso en 802.1X, y al final usa la clave que dejó EAP para la última prueba de IKE_AUTH.
- **¿En qué se diferencian el segundo factor por código y por aprobación en el teléfono, vistos desde RADIUS?**
  Respuesta: Con código hay una ronda extra: Access-Challenge con Reply-Message y State, y un segundo Access-Request con el código. Con aprobación hay un solo pedido que el servidor deja sin contestar hasta que la persona aprueba, por eso depende del tiempo de espera del equipo.
- **`VPN-1` espera 5 segundos con tres intentos en total y la aprobación tarda 20. ¿Qué ve Jorge y por qué?**
  Respuesta: Ve «autenticación fallida» a los 15 segundos, porque el concentrador se rinde antes de que llegue la aprobación; si el servidor no reconoce los reintentos como duplicados, además recibe varias notificaciones.
- **¿Por qué un código TOTP se puede calcular sin señal?**
  Respuesta: Porque el teléfono y el servidor comparten una semilla desde el alta y los dos calculan el código con su propio reloj: HMAC de la semilla y el número de ventana de 30 segundos, recortado a seis dígitos. No hace falta que se comuniquen.
- **¿Para qué hace `aaa-1` dos binds distintos al autenticar a Jorge con LDAP?**
  Respuesta: El primero, con su cuenta de servicio de solo lectura, para buscar el DN y los grupos de Jorge; el segundo, con el DN de Jorge y la contraseña que escribió, para que el directorio diga si es correcta sin que `aaa-1` la vea guardada.
- **¿Por qué FreeRADIUS tiene que unirse al dominio de Active Directory para PEAP con MS-CHAPv2?**
  Respuesta: Porque comprobar una respuesta de MS-CHAPv2 exige el hash NT de la contraseña y AD no lo entrega por LDAP. Unido al dominio, el servidor le pide a AD que compruebe la respuesta por Netlogon (en Linux, con Samba, winbind y ntlm_auth).

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué es el intercambio Diffie-Hellman que hace IKE_SA_INIT y cómo pueden dos equipos acordar una clave sin haberla enviado nunca?
   Pista: busca «intercambio de claves Diffie-Hellman explicado».
2. ¿Por qué el tiempo en Unix se cuenta desde el 1 de enero de 1970 y qué es el problema del año 2038?
   Pista: busca «Unix epoch año 2038».
3. ¿Qué es el protocolo Kerberos y por qué Active Directory lo usa para iniciar sesión en Windows en lugar de mandar contraseñas?
   Pista: busca «Kerberos tickets Active Directory».
4. ¿Qué es WebAuthn y cómo registra un sitio web una llave de seguridad o una clave de acceso (*passkey*)?
   Pista: busca «WebAuthn registro credencial».
5. ¿Qué es el esquema de un directorio LDAP y qué son las clases de objeto como `inetOrgPerson`?
   Pista: busca «LDAP schema objectClass inetOrgPerson [RFC 2798](https://www.rfc-editor.org/rfc/rfc2798)».

### Para saber más

- [RFC 7296: Internet Key Exchange Protocol Version 2 (IKEv2), sección 2.16 sobre EAP (inglés)](https://www.rfc-editor.org/rfc/rfc7296#section-2.16) · norma
- [RFC 6238: TOTP, contraseñas de un solo uso basadas en el tiempo (inglés)](https://www.rfc-editor.org/rfc/rfc6238) · norma
- [RFC 4511: LDAP, el protocolo (inglés)](https://www.rfc-editor.org/rfc/rfc4511) · norma
- [NIST SP 800-63B: guías de autenticación digital (inglés)](https://pages.nist.gov/800-63-4/sp800-63b.html) · guía
- [Documentación de ldap3, la biblioteca de Python de la práctica (inglés)](https://ldap3.readthedocs.io/en/latest/) · referencia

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

---

# Operar, escalar y proteger el sistema AAA

*Cuando el AAA funciona, nadie lo ve; cuando falla, nadie entra a nada. Este capítulo trata del día a día de ese sistema: los números que dicen si está sano, los registros que permiten seguir un intento de punta a punta, cómo se diagnostica el «no me deja entrar», cómo se duplica para que nadie se quede afuera, cómo se protege la llave de la red y qué se guarda de cada conexión.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html.

Lunes, 8:05. En la mesa de ayuda interna de Fibra Ejemplo suena el teléfono, y después otro, y otro. «El Wi-Fi no me deja entrar.» A las 8:20 son cuarenta personas, todas del tercer y cuarto piso. Graciela, que administra el directorio y el Wi-Fi de la sede, mira primero lo obvio: los puntos de acceso están encendidos, `aaa-1` y `aaa-2` contestan, el directorio responde. La mayoría de la sede navega. Pero cuarenta laptops reciben un rechazo tras otro.

La causa, que este capítulo cuenta más adelante, se encontró en doce minutos, porque el sistema AAA de Fibra Ejemplo tiene lo que hace falta para encontrarla: números que se miran todos los días, registros que cuentan cada intento con su motivo y un procedimiento para el «no me deja entrar». Este último capítulo trata de eso, de operar el AAA como lo que es, la llave de toda la red: medirlo, seguirlo, duplicarlo, protegerlo y auditarlo.

> **Imagínalo así.** Piensa en la cerrajería de un hotel grande. No basta con que las tarjetas abran: el jefe de seguridad mira cada mañana cuántas tarjetas fallaron y en qué puertas, guarda el registro de quién abrió qué y a qué hora, tiene una segunda central por si se corta la primera y sabe que, el día que llega un congreso, quinientas personas van a hacer el registro de entrada a la vez. Y guarda bajo llave el aparato que graba las tarjetas, porque quien lo tenga abre todas las puertas.

## La telemetría del servidor: pedidos por segundo, rechazos por motivo, latencia y tiempo del directorio

La **telemetría** (*telemetry*) es la medición automática y continua de un sistema, enviada a un lugar donde se guarda y se mira. El curso «Automatizar el BNG» explica en [Operar y elegir](https://aaramirez.github.io/automatizacion-del-bng/16-operar-y-elegir.html) cómo se mide un servidor RADIUS con las **cuatro señales doradas** (*four golden signals*: tráfico, errores, latencia y saturación), con Prometheus y Grafana como ejemplos del mercado y con la regla de oro de no etiquetar por cliente. Todo eso vale aquí. Lo que cambia en el AAA corporativo son los números concretos que Irene pone en su tablero:

| Señal | En `aaa-1` y `aaa-2` | Por qué importa en la sede |
|---|---|---|
| **Tráfico** | Pedidos por segundo, separados por puerta: Wi-Fi y cable, VPN, consolas (en `tacacs-1` y `tacacs-2`) | El lunes a las 8 y después del almuerzo hay picos; un pico a las 3 de la mañana en la VPN es sospechoso |
| **Errores** | Rechazos por motivo: contraseña, certificado vencido, certificado desconocido, cuenta bloqueada, sin grupo, segundo factor rechazado o vencido | Un motivo que de golpe sube dice qué cambió; los rechazos por contraseña en ráfaga dicen que alguien está probando |
| **Latencia** | Tiempo de respuesta p50, p95 y p99, por puerta | El Wi-Fi tolera poco; la VPN con aprobación en el teléfono tolera más (capítulo [VPN, segundo factor y directorios](https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html)) |
| **Saturación** | Pedidos en espera, conexiones al directorio en uso, sesiones EAP a medio terminar | Una sesión EAP ocupa memoria hasta que termina o vence; miles a medias son una alarma |

Hay un número que el AAA corporativo agrega y que la banda ancha casi no mira: **el tiempo del directorio**. Cada autenticación de la sede hace una o dos consultas LDAP; cada PEAP con Active Directory, una consulta más por el dominio. Si el directorio tarda, todo tarda, y el servidor RADIUS parece lento aunque no lo sea. Por eso el tablero muestra, al lado de la latencia de `aaa-1`, la latencia de sus consultas al directorio y la de sus pedidos al servicio de segundo factor. Cuando la línea de `aaa-1` sube junto con la del directorio, el problema está en el directorio.

Mira un día entero de la sede y busca la hora en que algo empezó a fallar.

> **Laboratorio interactivo: Tablero de un día**
>
> Una jornada de autenticaciones de Fibra Ejemplo en seis gráficas: pedidos por puerta (sede, VPN y consolas), rechazos por motivo, latencia de `aaa-1`, tiempo del directorio, tiempo del segundo factor y sesiones EAP a medio terminar. Mueve el cursor por las horas, mira los valores de cada momento y encuentra cuándo empezó el problema y cuál fue la primera señal. Después elige la causa.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html#16-lab-1

## Registros que sirven: seguir un intento desde el equipo de red hasta el directorio

Las métricas dicen que algo anda mal; los **registros** (*logs*) dicen qué y a quién. Para el AAA, un registro útil tiene una línea por intento, con los mismos campos siempre, en un formato que una máquina pueda filtrar (casi siempre **JSON**, *JavaScript Object Notation*, notación de objetos de JavaScript). En FreeRADIUS, el módulo `linelog` escribe esa línea en `post-auth` y en `Post-Auth-Type REJECT`, con los campos que se le pidan. Un intento de la laptop de Graciela quedaría así:

```
{"hora": "2026-11-30T08:14:03.512-04:00", "servidor": "aaa-1", "puerta": "sede",
 "nas": "AP-SEDE-07", "nas_ip": "10.10.60.17", "mac": "3C-22-FB-41-9A-07",
 "identidad_externa": "anonymous@fibraejemplo.example", "identidad": "graciela",
 "metodo": "EAP-TLS", "resultado": "accept", "motivo": null, "grupo": "ti",
 "vlan": "130", "ms_total": 41, "ms_directorio": 9, "sesion": "8C1F-00A2-11F3"}
```

Los campos que permiten seguir un intento de punta a punta son cuatro:

- **El equipo de red** (`nas` y su dirección), que dice por dónde entró.
- **La dirección MAC** del equipo (`Calling-Station-Id`), que el punto de acceso también registra en su propio sistema.
- **Las dos identidades**: la externa, que viaja a la vista y suele ser anónima, y la interna, la real, que solo conoce el servidor después de abrir el túnel (capítulo [EAP](https://aaramirez.github.io/radius-y-aaa/08-eap.html)). Un registro que solo guarda la externa dice «anonymous» trescientas veces y no sirve para nada.
- **El identificador de sesión** que el servidor pone en `Class` y que el punto de acceso devuelve en cada registro de contabilidad (capítulo [Contar y cambiar en caliente](https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html)). Con él, la autenticación de las 8:14 se une con la contabilidad de toda la mañana.

Con esos campos, una sola búsqueda junta lo que pasó en el punto de acceso, en `aaa-1`, en el directorio y en el servicio de segundo factor. Tres cuidados hacen que sirvan: **la hora**, con zona horaria y sincronizada en todos los equipos, o el orden de los eventos miente; **ningún secreto**, ni contraseñas ni claves de sesión, aunque el modo de depuración las muestre; y **el motivo de cada rechazo**, con palabras que soporte entienda, no solo «reject».

*Diagrama: **Un intento, cuatro registros, una búsqueda.** Cinco participantes: la laptop, `AP-SEDE-07`, `aaa-1`, el directorio y, a la derecha, el sistema de registros; el tiempo corre hacia abajo. ① La laptop se asocia al punto de acceso, que registra su MAC. ② El punto de acceso manda el Access-Request a `aaa-1` con la MAC en `Calling-Station-Id`. ③ `aaa-1` abre el túnel y consulta el directorio por la identidad interna, `graciela`; el directorio registra la búsqueda de la cuenta de servicio. ④ `aaa-1` contesta Access-Accept con un `Class` y registra la línea con las dos identidades, el grupo, la VLAN y los milisegundos de cada tramo. ⑤ El punto de acceso manda el Start de contabilidad con el mismo `Class`. Cada registro viaja al sistema de registros, donde una búsqueda por la MAC o por la identidad los muestra todos en orden.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html#16-diagrama-1))

### Práctica (en la terminal): Sigue un día de registros simulados de la sede

El proyecto `aaa-ejemplo` trae un día de registros simulados de `aaa-1`, en JSON, una línea por intento. Vas a contar los rechazos por motivo, encontrar la hora en que algo cambió y seguir a una persona por todos sus intentos. Todo corre en tu computadora.

Con el entorno activado, dentro de la carpeta `aaa-ejemplo`, los comandos son iguales en Windows, macOS y Linux. El primero genera el día (`salida/registros-dia.jsonl`) y su resumen; los otros dos leen ese archivo con Python.

```
python -m cap16.solucion
python -c "import json,collections; c=collections.Counter(json.loads(l)['motivo'] for l in open('salida/registros-dia.jsonl',encoding='utf-8') if json.loads(l)['resultado']=='reject'); print(c.most_common())"
python -c "import json,collections; c=collections.Counter((json.loads(l)['servidor'],json.loads(l)['ts'][11:13]) for l in open('salida/registros-dia.jsonl',encoding='utf-8') if 'directorio' in json.loads(l)['motivo']); print(sorted(c.items()))"
```

1. Mira el tablero que imprime la solución: una fila cada 15 minutos con los pedidos, el porcentaje de rechazos, la latencia p95 y el motivo principal. Busca la primera fila marcada como anomalía.
2. Con el segundo comando, cuenta los rechazos del día por motivo.
3. Con el tercero, mira en qué servidor y a qué hora aparecen los rechazos por el directorio.
4. Al final del tablero, la solución clasifica cinco reclamos de «no me deja entrar»; compáralos con la tabla de la sección siguiente.

**Qué observar:** el día tiene 8301 autenticaciones y un rechazo normal de alrededor del 3,5 %, casi todo por contraseñas mal escritas. A las 10:30 aparece la anomalía: el rechazo sube al 12,8 % y la latencia p95 pasa de unos 45 ms a más de 4.000, con el motivo «tiempo de espera del directorio». El conteo del día da 218 rechazos por contraseña, 71 por el directorio, 60 por certificado vencido y 4 por código de segundo factor; los 71 del directorio son todos de `aaa-1`, entre las 10 y las 11 (25 y 46). Un solo servidor y una sola dependencia: el directorio que usa `aaa-1`, la misma historia del laboratorio «Tablero de un día».

## Diagnosticar «no me deja entrar»

«No me deja entrar» es el reclamo más común del AAA y el que más se resuelve a ciegas: reiniciar la laptop, olvidar la red, volver a escribir la contraseña. Casi siempre la causa es una de cinco, y cada una deja una huella distinta en el registro del servidor:

| Causa | Qué ve la persona | Qué dice el registro de `aaa-1` | Qué se hace |
|---|---|---|---|
| **Certificado vencido** (de la laptop o del servidor) | Rechazo inmediato, o la laptop «no confía» en la red | Alerta TLS `certificate expired`; el intento termina a mitad del túnel | Renovar el certificado; revisar cuántos más vencen ese día |
| **Reloj desfasado** | Igual que un certificado vencido, o códigos TOTP que nunca sirven | Certificado «todavía no válido»; TOTP fuera de ventana; Kerberos o el dominio que rechazan | Sincronizar la hora (NTP) en la laptop, en el servidor o en el controlador del dominio |
| **Clave cambiada** | «Usuario o contraseña incorrectos» | Rechazo por contraseña; a menudo, muchos seguidos desde la misma MAC | La persona cambió la clave en el directorio y el teléfono o la laptop guardaron la vieja: actualizarla en el equipo; si hay muchos intentos, mirar si la cuenta se bloqueó |
| **Política o VLAN** | Se conecta, pero no navega o no llega a lo que necesita | Access-Accept con una VLAN o un grupo que no son los esperados, o con una VLAN que el switch no tiene | Revisar los grupos de la persona y la tabla de grupos a atributos; comprobar que la VLAN exista en ese equipo |
| **Servidor inalcanzable** | La conexión tarda y falla, sin mensaje claro | Nada: no hay ni una línea de ese equipo de red | Revisar la red de gestión, el secreto del equipo en `clients.conf` y la regla de respaldo del equipo |

El orden de las preguntas es el del recorrido del pedido, el mismo que el capítulo [Montar el AAA](https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html) usó para leer el modo de depuración: ¿llegó el pedido al servidor?, ¿encontró a la persona?, ¿falló el túnel o la credencial?, ¿qué contestó?, ¿qué hizo el equipo con la respuesta? Dos de las cinco causas, la VLAN inexistente y el servidor inalcanzable, se parecen mucho desde la laptop y son opuestas en el registro: una tiene un Access-Accept perfecto y la otra no tiene nada.

*Diagrama: **El árbol del «no me deja entrar».** Arriba, el reclamo. Primera pregunta: ¿hay una línea de ese equipo de red en el registro de `aaa-1`? Si no, la rama de la red: secreto o dirección del equipo en `clients.conf`, red de gestión, cortafuegos. Si sí, segunda pregunta: ¿el resultado fue un rechazo? Si fue un rechazo, se mira el motivo: certificado vencido o desconocido, reloj (certificado todavía no válido o TOTP fuera de ventana), contraseña o cuenta bloqueada, sin grupo. Si fue una aceptación, la rama de la política: ¿la VLAN y el grupo son los esperados?, ¿existe esa VLAN en el switch o el punto de acceso? En cada hoja, el dato del registro que la confirma.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html#16-diagrama-2))

> **Laboratorio interactivo: Diagnostica cinco reclamos**
>
> Cinco personas de Fibra Ejemplo llaman a la mesa de ayuda. Para cada una tienes lo que dice y las líneas del registro de `aaa-1` de sus últimos intentos. Decide si es el certificado, la clave, el reloj, la política o la red, y mira qué dato del registro lo confirmaba.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html#16-lab-2

### Práctica (en la terminal): Revisa el reloj y el vencimiento de un certificado

Dos de las cinco causas tienen que ver con el tiempo: certificados vencidos y relojes desfasados. Vas a mirar cómo está sincronizado el reloj de tu computadora y cuándo vence el certificado de un sitio público, con Python, que ya tienes instalado para el proyecto del curso. Solo lees: no cambias nada.

```
# Windows (PowerShell)
w32tm /stripchart /computer:time.windows.com /samples:3 /dataonly
python -c "import ssl,socket; s=ssl.create_default_context().wrap_socket(socket.create_connection(('www.rfc-editor.org',443)),server_hostname='www.rfc-editor.org'); c=s.getpeercert(); print('desde:', c['notBefore']); print('hasta:', c['notAfter'])"

# macOS
sntp time.apple.com
python3 -c "import ssl,socket; s=ssl.create_default_context().wrap_socket(socket.create_connection(('www.rfc-editor.org',443)),server_hostname='www.rfc-editor.org'); c=s.getpeercert(); print('desde:', c['notBefore']); print('hasta:', c['notAfter'])"

# Linux
timedatectl
python3 -c "import ssl,socket; s=ssl.create_default_context().wrap_socket(socket.create_connection(('www.rfc-editor.org',443)),server_hostname='www.rfc-editor.org'); c=s.getpeercert(); print('desde:', c['notBefore']); print('hasta:', c['notAfter'])"
```

1. Con el primer comando, mira cuánto difiere tu reloj del de un servidor de hora público. En Windows y en macOS, la diferencia aparece en segundos (con signo: adelantado o atrasado); en Linux, `timedatectl` dice si el reloj está sincronizado (`System clock synchronized`) y con qué servicio.
2. Con el segundo, anota las fechas «desde» y «hasta» del certificado y cuántos días le quedan.
3. Piensa qué pasaría si el reloj de una laptop estuviera atrasado una semana con respecto a la fecha «desde» de un certificado recién emitido.

**Qué observar:** el reloj debería estar sincronizado con un servidor de hora y desviado, como mucho, unas fracciones de segundo. El certificado del sitio dura pocos meses: la web pasó a certificados cortos que se renuevan solos. En el Wi-Fi corporativo, los certificados de las laptops suelen durar uno o dos años, y si se emitieron todos el mismo día, vencen todos el mismo día. Un reloj atrasado hace que un certificado nuevo parezca «todavía no válido»: la misma falla, vista desde el otro lado.

## Alta disponibilidad: dos servidores, réplicas del directorio y la regla de respaldo

Un solo servidor AAA es un **punto único de falla** (*single point of failure*): si se cae, nadie entra a nada. Fibra Ejemplo tiene dos de cada uno (`aaa-1` y `aaa-2`, `tacacs-1` y `tacacs-2`), en máquinas distintas y, idealmente, en salas distintas. La escala del RADIUS de banda ancha, con sus tormentas de reconexión cuando vuelve la luz, está en el curso «Automatizar el BNG», en [Cuando vuelve la luz](https://aaramirez.github.io/automatizacion-del-bng/13-cuando-vuelve-la-luz.html); aquí los números son más chicos, pero las ideas son las mismas:

- **Los dos servidores trabajan.** La mitad de los equipos de la sede tiene `aaa-1` como principal y la otra mitad, `aaa-2`. Así los dos se usan todos los días y cada uno es el respaldo del otro, en lugar de un respaldo que pasa el año ocioso y nadie sabe si funciona.
- **Los equipos saben quién está vivo.** Con `Status-Server` encendido (capítulo [Proxies, realms y RadSec](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html)), un punto de acceso descubre que `aaa-1` se cayó sin gastar pedidos de personas reales.
- **El directorio también se duplica.** Dos servidores RADIUS que le preguntan al mismo directorio caen juntos si el directorio cae. Los directorios del mercado (Active Directory, OpenLDAP) se **replican**: cada controlador tiene una copia completa y se sincronizan entre sí. `aaa-1` le pregunta a la réplica más cercana y, si no contesta, a otra.
- **El servidor que no puede autenticar no dice que está vivo.** Si `aaa-1` no llega a ningún directorio, debe dejar de contestar los `Status-Server`, para que los equipos pasen a `aaa-2`. Un servidor que contesta «estoy vivo» y después rechaza a todos es peor que uno caído.
- **El segundo factor tiene su propio plan.** Si el servicio de segundo factor (en la nube, muchas veces) no responde, ¿la VPN deja entrar solo con contraseña o no deja entrar a nadie? Lo decide Irene con la dirección, por escrito, y con distinta respuesta para la VPN de los técnicos que para las consolas de los routers.

Queda la última línea de defensa: la **regla de respaldo** en los propios equipos de red, para cuando ningún servidor responde. Los switches y los controladores de Wi-Fi de casi todos los fabricantes tienen alguna forma de ella:

- **Una VLAN crítica** (*critical VLAN*): si RADIUS no responde, el puerto pasa a una VLAN limitada, por ejemplo con acceso solo al correo y a la intranet, en lugar de quedar cerrado.
- **Mantener lo que ya estaba**: las sesiones abiertas siguen; solo las nuevas esperan.
- **La cuenta local de emergencia** en los routers y switches, para entrar a la consola cuando `tacacs-1` y `tacacs-2` no responden (capítulo [TACACS+](https://aaramirez.github.io/radius-y-aaa/12-tacacs-plus.html)), guardada en sobre cerrado y con alarma cada vez que se usa.

*Diagrama: **El AAA de la sede, duplicado.** A la izquierda, los equipos de red de la sede en dos grupos: la mitad con `aaa-1` como principal y la otra mitad con `aaa-2`; en la franja de abajo, los routers y switches con `tacacs-1` y `tacacs-2`. En el centro, en la red de gestión `10.10.0.0/16`, los cuatro servidores, en dos salas. A la derecha, dos réplicas del directorio que se sincronizan entre sí, y el servicio de segundo factor. Las flechas sólidas son el camino normal; las punteadas, el respaldo. Abajo, en cada equipo de red, la regla para cuando nadie responde: VLAN crítica en los switches, sesiones que se mantienen en los puntos de acceso y la cuenta local de emergencia en los routers.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html#16-diagrama-3))

## La mañana del lunes: todos a la vez, y los certificados que vencen el mismo día

Volvamos al lunes. La sede de Fibra Ejemplo tiene un pico todos los lunes: entre las 7:50 y las 8:20 llegan unas 250 personas, cada una con una laptop y un teléfono que se conectan solos al entrar al edificio. Con EAP-TLS, cada conexión son entre 6 y 10 idas y vueltas entre el punto de acceso y `aaa-1`, más una consulta al directorio. Repartidas en media hora, son 500 autenticaciones: menos de una por segundo, nada para un servidor actual. El problema aparece cuando se juntan. Si el controlador del Wi-Fi se reinicia a las 8:05, o se corta y vuelve la red de un piso, todos esos equipos se reconectan en el mismo minuto: ocho o diez autenticaciones por segundo, cada una con su consulta al directorio, y muchas más si en lugar de una sede son varias.

El cuello de botella casi nunca es el procesador del servidor RADIUS: es **lo que el servidor espera**. Si el directorio tarda 200 milisegundos por consulta y `aaa-1` tiene 10 conexiones abiertas con él, no puede hacer más de 50 consultas por segundo, por más rápido que sea. Los pedidos se encolan, cada uno tarda más y, si la espera pasa el tiempo de espera del punto de acceso, el punto de acceso reintenta, lo que agrega más pedidos a la cola. Es la misma espiral de la tormenta de sesiones de la banda ancha, en pequeño.

La causa del lunes de Graciela fue otra, y es un clásico: **los certificados que vencen el mismo día**. Un año antes, cuando la sede pasó a EAP-TLS, la herramienta de administración de equipos emitió en una sola tarde los certificados de las laptops del tercer y cuarto piso, con un año de vigencia. Vencieron todos el domingo a la noche. La renovación automática debía haberlos reemplazado un mes antes, pero esas laptops no se conectaban a la red de administración desde que esos pisos trabajan más desde casa. El registro de `aaa-1` lo decía en cada línea: `certificate expired`, siempre las mismas cuarenta MAC, desde las 7:52.

La corrección inmediata fue dejar entrar a esas laptops a la red de invitados para que alcanzaran el servidor de certificados y se renovaran. La corrección de fondo tiene tres partes que conviene copiar:

- **Repartir los vencimientos.** Emitir los certificados con vigencias escalonadas, para que nunca venzan cientos el mismo día.
- **Vigilar lo que va a vencer.** Una alarma con los certificados que vencen en los próximos 30 días, por equipo, y otra para el certificado del propio servidor, que si vence deja afuera a todos.
- **Probar el lunes antes del lunes.** Con las herramientas del capítulo [Montar el AAA](https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html), una prueba de carga que simule 250 llegadas en media hora, con el directorio lento y con un servidor apagado.

> **Laboratorio interactivo: El lunes a las 8**
>
> Sube el número de empleados que llegan entre las 7:50 y las 8:20, júntalos en pocos minutos (como si el controlador del Wi-Fi se reiniciara), quita un servidor, haz lento el directorio o haz vencer un grupo de certificados. Mira la latencia de `aaa-1` y `aaa-2`, los reintentos de los puntos de acceso, los rechazos y cuántas personas se quedan afuera, minuto a minuto.
>
> Modelo simplificado: cada persona trae una laptop y un teléfono; cada autenticación EAP-TLS hace una consulta al directorio por una de las 10 conexiones que cada servidor tiene abiertas con él, y cada servidor atiende hasta 150 autenticaciones por segundo de procesador. Si un pedido espera más de 5 s, el punto de acceso lo da por perdido y reintenta, pero el servidor igual lo procesa; después de tres intentos el equipo deja de probar. Las laptops con el certificado vencido reintentan cada 30 s. «Se conectan en 1 min» es, por ejemplo, el controlador de Wi-Fi que se reinicia a las 8:05.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html#16-lab-3

## Seguridad del propio AAA

El servidor AAA decide quién entra a toda la red, así que quien lo controla controla todo. Su seguridad se resume en una lista que Irene revisa cada trimestre, y que junta lo que el curso fue diciendo capítulo por capítulo:

- **Red de gestión.** `aaa-1`, `aaa-2`, `tacacs-1` y `tacacs-2` viven en la red de gestión `10.10.0.0/16`, y solo los equipos de red y los administradores llegan a sus puertos. Un cortafuegos delante deja pasar RADIUS solo desde los clientes declarados, TACACS+ solo desde los routers y la administración solo desde las máquinas del equipo de Irene.
- **`Message-Authenticator` exigido en todos los clientes** y `limit_proxy_state`, la corrección de Blast-RADIUS (capítulo [El secreto compartido y sus grietas](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html)), con un contador de pedidos sin firma que debe valer cero.
- **RadSec donde se pueda.** Todo RADIUS que cruce una red que no es de Fibra Ejemplo (los puntos de Wi-Fi de las plazas hacia OpenRoaming, un servicio de segundo factor en la nube) va dentro de TLS (capítulo [Proxies, realms y RadSec](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html)).
- **Secretos únicos y rotados.** Un secreto por equipo, largo y al azar, guardado en un gestor de secretos y no en una planilla; rotado cuando sale alguien del equipo que lo conocía y, en cualquier caso, con un calendario.
- **Certificados con dueño y fecha.** El certificado del servidor, la autoridad que firma los de las laptops y las claves privadas, con una persona responsable, un inventario de vencimientos y un procedimiento de renovación probado.
- **Mínimo privilegio en el directorio.** La cuenta de servicio de `aaa-1` solo lee, solo en las ramas que necesita, y no puede iniciar sesión en ninguna computadora.
- **Los administradores del AAA, con su propio AAA.** Entrar a `aaa-1` exige segundo factor y queda registrado; cambiar una política pasa por revisión, como cualquier cambio de código (las configuraciones se guardan en un repositorio).
- **TACACS+ cifrado de verdad.** El cifrado clásico de TACACS+ es débil (capítulo [TACACS+](https://aaramirez.github.io/radius-y-aaa/12-tacacs-plus.html)); donde los equipos lo admitan, TACACS+ sobre TLS 1.3, y mientras tanto, la red de gestión aislada.

Los temas generales de la seguridad informática (gestión de vulnerabilidades, endurecimiento de servidores, respuesta a incidentes) están en el curso [Seguridad informática](https://aaramirez.github.io/seguridad-informatica/temario.html).

## Auditoría y datos personales: qué se guarda de cada conexión y por cuánto tiempo

El registro de un sistema AAA es, también, un registro de personas: quién se conectó, desde qué equipo, en qué piso, a qué hora, cuánto tiempo y cuánto tráfico. Con la contabilidad del Wi-Fi se puede reconstruir dónde estuvo cada empleado durante el día; con la de la VPN, desde qué dirección trabajó cada técnico. Eso es valioso ante un incidente de seguridad y es, a la vez, un dato personal que hay que cuidar.

Las reglas de protección de datos de cada país cambian en el detalle, pero comparten principios que se aplican directamente al AAA. El curso [Protección de datos](https://aaramirez.github.io/proteccion-de-datos/temario.html) los trata en general; aquí, cómo se traducen:

- **Finalidad.** El registro existe para la seguridad de la red y para resolver problemas, y se dice así en la política interna que conocen los empleados. No se usa para controlar horarios de trabajo sin que esa finalidad se haya decidido y comunicado aparte.
- **Minimización.** Se guarda lo que sirve: identidad, equipo, MAC, punto de acceso, horas, resultado y motivo. No las URL visitadas, que el AAA ni siquiera ve, ni las contraseñas, ni las claves de sesión.
- **Plazo.** Cada tipo de registro tiene un plazo de conservación escrito, y al vencer se borra o se agrega (por ejemplo, contar conexiones por piso y por hora, sin nombres). Un ejemplo razonable: los registros detallados, unos meses; los de las consolas de los equipos de red, más tiempo, porque son la evidencia de quién cambió qué.
- **Acceso.** Pocos pueden consultar los registros con nombres, y cada consulta queda, a su vez, registrada.
- **Exactitud y seguridad.** Los registros se guardan con la hora sincronizada y fuera de los propios servidores AAA, para que nadie que comprometa `aaa-1` pueda borrar sus huellas.

En los lugares donde el AAA atiende a personas de afuera, como los puntos de Wi-Fi de las plazas que Fibra Ejemplo suma a OpenRoaming (capítulo [eduroam y OpenRoaming](https://aaramirez.github.io/radius-y-aaa/11-federaciones.html)), el cuidado es mayor: la identidad suele venir anónima o con un identificador opaco como `Chargeable-User-Identity`, y conviene guardarla así.

## La hoja de ruta de Fibra Ejemplo

Con todo el curso a la vista, Irene escribe el plan de los próximos dos años. No se puede hacer todo a la vez, así que el orden lo decide el riesgo: primero lo que hoy está más expuesto y cuesta menos cerrar.

1. **Primer trimestre: cerrar lo que ya está abierto.** Exigir `Message-Authenticator` y `limit_proxy_state` en cada cliente de `aaa-1` y `aaa-2`, empezando por los que ya firman; actualizar o reemplazar los equipos que no saben firmar. Encender `Status-Server`. Poner el tablero y las alarmas de este capítulo, incluido el inventario de certificados por vencer.
2. **Primer semestre: las consolas.** Terminar el paso de los 150 equipos de red a TACACS+ con `tacacs-1` y `tacacs-2`, con autorización por comando y contabilidad, y retirar la clave de administrador compartida. Cuenta local de emergencia en sobre cerrado.
3. **Primer año: el Wi-Fi.** Pasar las laptops y los teléfonos de la empresa a EAP-TLS con certificados escalonados; dejar PEAP solo para lo que todavía no tiene certificado, con validación obligatoria del servidor, y apagarlo al final del año. Las impresoras y cámaras, por MAB con perfilado, en su VLAN.
4. **Primer año: la VPN.** Segundo factor con coincidencia de números, tiempos de espera ajustados y límites de intentos; evaluar el paso a un proveedor de identidad único para la VPN y las aplicaciones web.
5. **Segundo año: RadSec y TACACS+ con TLS.** RadSec hacia OpenRoaming y hacia todo servicio externo; RadSec dentro de la sede para los equipos que lo admitan, con una pasarela para los que no. TACACS+ sobre TLS 1.3 en los routers que lo soporten.
6. **Siempre: el laboratorio.** Cada cambio de esta lista se ensaya antes en el laboratorio del capítulo [Montar el AAA](https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html), con su batería de pruebas, y se despliega por grupos de equipos, no todos a la vez.

*Diagrama: **La hoja de ruta del AAA de Fibra Ejemplo.** Una línea de tiempo de dos años, de izquierda a derecha, con cuatro carriles: protocolo (RADIUS), Wi-Fi y cable, VPN y consolas. En el primer trimestre, en el carril de RADIUS, «Message-Authenticator exigido, Status-Server y tablero». En el primer semestre, en consolas, «TACACS+ en los 150 equipos y fin de la clave compartida». Durante el primer año, en Wi-Fi, «EAP-TLS con certificados escalonados; PEAP solo con validación» y, en VPN, «segundo factor con coincidencia de números». En el segundo año, «RadSec hacia afuera y dentro de la sede» y «TACACS+ sobre TLS 1.3». Debajo de todo, una franja continua: «cada cambio pasa antes por el laboratorio y se despliega por grupos».* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html#16-diagrama-4))

> **Un caso real.** Un operador FTTH de la región tenía su RADIUS corporativo y su TACACS+ en dos máquinas virtuales que corrían en el mismo servidor físico, con el directorio en un tercer equipo. Una actualización del firmware de ese servidor físico, hecha un sábado a la mañana, dejó las dos máquinas apagadas durante dos horas. Ningún empleado notó nada en el Wi-Fi, porque era sábado; pero el NOC no pudo entrar a la consola de ningún router durante una falla de un enlace troncal, porque nadie recordaba dónde estaba la cuenta local de emergencia. El operador separó los servidores en dos equipos físicos en salas distintas, guardó las cuentas de emergencia en un gestor de secretos con acceso de guardia y agregó una prueba trimestral: apagar un servidor a propósito, en horario de oficina, y mirar qué pasa.

> **En la práctica.** Un tablero del AAA no necesita veinte gráficas. Con cuatro números se detecta casi todo: autenticaciones por minuto por puerta (comparadas con el mismo día de la semana anterior), rechazos por motivo, latencia p95 de `aaa-1` y `aaa-2` junto con la del directorio, y certificados que vencen en los próximos 30 días. Cuando uno de esos números se mueve sin explicación, el registro dice por qué; cuando se mueven todos a la vez, mira primero lo que comparten: el directorio, la red de gestión o la hora.

La idea con la que cierra este capítulo, y el curso: **el AAA es la llave de toda la red: se mide, se duplica, se protege y se audita como el sistema más crítico que es.**

### Pruébate

- **¿Por qué el tablero del AAA corporativo muestra el tiempo del directorio al lado de la latencia del servidor RADIUS?**
  Respuesta: Porque cada autenticación hace una o más consultas al directorio y el servidor espera esas respuestas: si el directorio tarda, el servidor parece lento aunque no lo sea. Si las dos líneas suben juntas, el problema está en el directorio.
- **¿Qué cuatro campos permiten seguir un intento desde el punto de acceso hasta el directorio?**
  Respuesta: El equipo de red por donde entró, la dirección MAC del equipo (Calling-Station-Id), las dos identidades (la externa, anónima, y la interna, real) y el identificador de sesión que el servidor pone en Class y que vuelve en la contabilidad.
- **Una persona se conecta al Wi-Fi pero no navega, y el registro de `aaa-1` muestra un Access-Accept. ¿Qué causa descartas y dónde miras?**
  Respuesta: Se descartan el certificado, la clave, el reloj y el servidor inalcanzable, porque la autenticación funcionó. Se mira la política: si la VLAN o el grupo de la respuesta son los esperados y si esa VLAN existe en el switch o el punto de acceso.
- **¿Por qué un servidor AAA que no llega al directorio debería dejar de contestar los Status-Server?**
  Respuesta: Porque si sigue diciendo «estoy vivo», los equipos de red le siguen mandando pedidos y él rechaza o no contesta a todos, en lugar de pasar al otro servidor. Uno que dice estar vivo y no autentica es peor que uno caído.
- **¿Qué tres cambios evitan que se repita el lunes de los certificados vencidos?**
  Respuesta: Repartir los vencimientos con vigencias escalonadas, vigilar con una alarma los certificados que vencen en los próximos 30 días (y el del propio servidor) y probar el pico del lunes con una prueba de carga antes de que pase.
- **¿Por qué los registros del AAA se guardan fuera de los propios servidores AAA?**
  Respuesta: Para que quien comprometa `aaa-1` no pueda borrar sus huellas, y para que la evidencia sobreviva aunque el servidor se pierda.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué es un percentil como el p95 o el p99 y por qué se usa en lugar del promedio para medir la latencia?
   Pista: busca «latencia percentil p99 promedio engañoso».
2. ¿Qué es la teoría de colas y qué dice la fórmula de Little sobre la relación entre llegadas, espera y pedidos en cola?
   Pista: busca «ley de Little teoría de colas».
3. ¿Cómo funciona la replicación entre controladores de dominio de Active Directory y qué es un sitio de AD?
   Pista: busca «Active Directory replication sites».
4. ¿Qué es un gestor de secretos y cómo rota claves de forma automática?
   Pista: busca «secrets manager rotación automática HashiCorp Vault».
5. ¿Por qué los certificados de los sitios web pasaron de durar varios años a pocos meses, y qué decidió el CA/Browser Forum?
   Pista: busca «CA/Browser Forum certificate lifetime 47 days».

### Para saber más

- [El módulo linelog de FreeRADIUS 3.2, mods-available/linelog (inglés)](https://github.com/FreeRADIUS/freeradius-server/blob/v3.2.x/raddb/mods-available/linelog) · código
- [RFC 5997: uso de Status-Server en RADIUS (inglés)](https://www.rfc-editor.org/rfc/rfc5997) · norma
- [Operar y elegir, capítulo 16 de Automatizar el BNG](https://aaramirez.github.io/automatizacion-del-bng/16-operar-y-elegir.html) · lectura
- [Cuando vuelve la luz: escala y alta disponibilidad de RADIUS, capítulo 13 de Automatizar el BNG](https://aaramirez.github.io/automatizacion-del-bng/13-cuando-vuelve-la-luz.html) · lectura
- [Monitoreo de sistemas distribuidos, del libro de SRE de Google (inglés)](https://sre.google/sre-book/monitoring-distributed-systems/) · lectura
