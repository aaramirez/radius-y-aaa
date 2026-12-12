---
titulo: "Probar quién eres: contraseñas, desafíos y certificados"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
posicion: "Capítulo 02 de 16"
url: https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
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
