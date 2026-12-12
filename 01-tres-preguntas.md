---
titulo: "Quién eres, qué puedes y cuánto usaste: la idea de AAA"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
posicion: "Capítulo 01 de 16"
url: https://aaramirez.github.io/radius-y-aaa/01-tres-preguntas.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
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
