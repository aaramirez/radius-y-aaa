---
titulo: "Contar y cambiar en caliente: accounting, CoA y Disconnect"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
posicion: "Capítulo 06 de 16"
url: https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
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
