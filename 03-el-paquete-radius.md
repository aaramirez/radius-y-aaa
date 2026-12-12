---
titulo: "El paquete RADIUS: pedido, respuesta y atributos en bytes"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
posicion: "Capítulo 03 de 16"
url: https://aaramirez.github.io/radius-y-aaa/03-el-paquete-radius.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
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
