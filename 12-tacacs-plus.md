---
titulo: "TACACS+: quién administra los equipos de red y qué comandos puede escribir"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
posicion: "Capítulo 12 de 16"
url: https://aaramirez.github.io/radius-y-aaa/12-tacacs-plus.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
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
