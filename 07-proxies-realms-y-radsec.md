---
titulo: "Proxies, realms y RadSec: RADIUS entre organizaciones"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
posicion: "Capítulo 07 de 16"
url: https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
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
