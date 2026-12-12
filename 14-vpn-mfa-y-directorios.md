---
titulo: "VPN, segundo factor y directorios: lo que está detrás del servidor AAA"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
posicion: "Capítulo 14 de 16"
url: https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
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
