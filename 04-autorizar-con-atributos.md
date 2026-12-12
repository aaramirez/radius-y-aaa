---
titulo: "Autorizar con atributos: diccionarios, VSA y políticas"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
posicion: "Capítulo 04 de 16"
url: https://aaramirez.github.io/radius-y-aaa/04-autorizar-con-atributos.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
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
