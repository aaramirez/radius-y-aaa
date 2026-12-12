---
titulo: "El secreto compartido y sus grietas: MD5, Message-Authenticator y Blast-RADIUS"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
posicion: "Capítulo 05 de 16"
url: https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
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
