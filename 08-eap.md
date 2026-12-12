---
titulo: "EAP: un sobre para cualquier método de autenticación"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
posicion: "Capítulo 08 de 16"
url: https://aaramirez.github.io/radius-y-aaa/08-eap.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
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
