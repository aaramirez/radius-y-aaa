---
titulo: "Operar, escalar y proteger el sistema AAA"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
posicion: "Capítulo 16 de 16"
url: https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
---

# Operar, escalar y proteger el sistema AAA

*Cuando el AAA funciona, nadie lo ve; cuando falla, nadie entra a nada. Este capítulo trata del día a día de ese sistema: los números que dicen si está sano, los registros que permiten seguir un intento de punta a punta, cómo se diagnostica el «no me deja entrar», cómo se duplica para que nadie se quede afuera, cómo se protege la llave de la red y qué se guarda de cada conexión.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html.

Lunes, 8:05. En la mesa de ayuda interna de Fibra Ejemplo suena el teléfono, y después otro, y otro. «El Wi-Fi no me deja entrar.» A las 8:20 son cuarenta personas, todas del tercer y cuarto piso. Graciela, que administra el directorio y el Wi-Fi de la sede, mira primero lo obvio: los puntos de acceso están encendidos, `aaa-1` y `aaa-2` contestan, el directorio responde. La mayoría de la sede navega. Pero cuarenta laptops reciben un rechazo tras otro.

La causa, que este capítulo cuenta más adelante, se encontró en doce minutos, porque el sistema AAA de Fibra Ejemplo tiene lo que hace falta para encontrarla: números que se miran todos los días, registros que cuentan cada intento con su motivo y un procedimiento para el «no me deja entrar». Este último capítulo trata de eso, de operar el AAA como lo que es, la llave de toda la red: medirlo, seguirlo, duplicarlo, protegerlo y auditarlo.

> **Imagínalo así.** Piensa en la cerrajería de un hotel grande. No basta con que las tarjetas abran: el jefe de seguridad mira cada mañana cuántas tarjetas fallaron y en qué puertas, guarda el registro de quién abrió qué y a qué hora, tiene una segunda central por si se corta la primera y sabe que, el día que llega un congreso, quinientas personas van a hacer el registro de entrada a la vez. Y guarda bajo llave el aparato que graba las tarjetas, porque quien lo tenga abre todas las puertas.

## La telemetría del servidor: pedidos por segundo, rechazos por motivo, latencia y tiempo del directorio

La **telemetría** (*telemetry*) es la medición automática y continua de un sistema, enviada a un lugar donde se guarda y se mira. El curso «Automatizar el BNG» explica en [Operar y elegir](https://aaramirez.github.io/automatizacion-del-bng/16-operar-y-elegir.html) cómo se mide un servidor RADIUS con las **cuatro señales doradas** (*four golden signals*: tráfico, errores, latencia y saturación), con Prometheus y Grafana como ejemplos del mercado y con la regla de oro de no etiquetar por cliente. Todo eso vale aquí. Lo que cambia en el AAA corporativo son los números concretos que Irene pone en su tablero:

| Señal | En `aaa-1` y `aaa-2` | Por qué importa en la sede |
|---|---|---|
| **Tráfico** | Pedidos por segundo, separados por puerta: Wi-Fi y cable, VPN, consolas (en `tacacs-1` y `tacacs-2`) | El lunes a las 8 y después del almuerzo hay picos; un pico a las 3 de la mañana en la VPN es sospechoso |
| **Errores** | Rechazos por motivo: contraseña, certificado vencido, certificado desconocido, cuenta bloqueada, sin grupo, segundo factor rechazado o vencido | Un motivo que de golpe sube dice qué cambió; los rechazos por contraseña en ráfaga dicen que alguien está probando |
| **Latencia** | Tiempo de respuesta p50, p95 y p99, por puerta | El Wi-Fi tolera poco; la VPN con aprobación en el teléfono tolera más (capítulo [VPN, segundo factor y directorios](https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html)) |
| **Saturación** | Pedidos en espera, conexiones al directorio en uso, sesiones EAP a medio terminar | Una sesión EAP ocupa memoria hasta que termina o vence; miles a medias son una alarma |

Hay un número que el AAA corporativo agrega y que la banda ancha casi no mira: **el tiempo del directorio**. Cada autenticación de la sede hace una o dos consultas LDAP; cada PEAP con Active Directory, una consulta más por el dominio. Si el directorio tarda, todo tarda, y el servidor RADIUS parece lento aunque no lo sea. Por eso el tablero muestra, al lado de la latencia de `aaa-1`, la latencia de sus consultas al directorio y la de sus pedidos al servicio de segundo factor. Cuando la línea de `aaa-1` sube junto con la del directorio, el problema está en el directorio.

Mira un día entero de la sede y busca la hora en que algo empezó a fallar.

> **Laboratorio interactivo: Tablero de un día**
>
> Una jornada de autenticaciones de Fibra Ejemplo en seis gráficas: pedidos por puerta (sede, VPN y consolas), rechazos por motivo, latencia de `aaa-1`, tiempo del directorio, tiempo del segundo factor y sesiones EAP a medio terminar. Mueve el cursor por las horas, mira los valores de cada momento y encuentra cuándo empezó el problema y cuál fue la primera señal. Después elige la causa.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html#16-lab-1

## Registros que sirven: seguir un intento desde el equipo de red hasta el directorio

Las métricas dicen que algo anda mal; los **registros** (*logs*) dicen qué y a quién. Para el AAA, un registro útil tiene una línea por intento, con los mismos campos siempre, en un formato que una máquina pueda filtrar (casi siempre **JSON**, *JavaScript Object Notation*, notación de objetos de JavaScript). En FreeRADIUS, el módulo `linelog` escribe esa línea en `post-auth` y en `Post-Auth-Type REJECT`, con los campos que se le pidan. Un intento de la laptop de Graciela quedaría así:

```
{"hora": "2026-11-30T08:14:03.512-04:00", "servidor": "aaa-1", "puerta": "sede",
 "nas": "AP-SEDE-07", "nas_ip": "10.10.60.17", "mac": "3C-22-FB-41-9A-07",
 "identidad_externa": "anonymous@fibraejemplo.example", "identidad": "graciela",
 "metodo": "EAP-TLS", "resultado": "accept", "motivo": null, "grupo": "ti",
 "vlan": "130", "ms_total": 41, "ms_directorio": 9, "sesion": "8C1F-00A2-11F3"}
```

Los campos que permiten seguir un intento de punta a punta son cuatro:

- **El equipo de red** (`nas` y su dirección), que dice por dónde entró.
- **La dirección MAC** del equipo (`Calling-Station-Id`), que el punto de acceso también registra en su propio sistema.
- **Las dos identidades**: la externa, que viaja a la vista y suele ser anónima, y la interna, la real, que solo conoce el servidor después de abrir el túnel (capítulo [EAP](https://aaramirez.github.io/radius-y-aaa/08-eap.html)). Un registro que solo guarda la externa dice «anonymous» trescientas veces y no sirve para nada.
- **El identificador de sesión** que el servidor pone en `Class` y que el punto de acceso devuelve en cada registro de contabilidad (capítulo [Contar y cambiar en caliente](https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html)). Con él, la autenticación de las 8:14 se une con la contabilidad de toda la mañana.

Con esos campos, una sola búsqueda junta lo que pasó en el punto de acceso, en `aaa-1`, en el directorio y en el servicio de segundo factor. Tres cuidados hacen que sirvan: **la hora**, con zona horaria y sincronizada en todos los equipos, o el orden de los eventos miente; **ningún secreto**, ni contraseñas ni claves de sesión, aunque el modo de depuración las muestre; y **el motivo de cada rechazo**, con palabras que soporte entienda, no solo «reject».

*Diagrama: **Un intento, cuatro registros, una búsqueda.** Cinco participantes: la laptop, `AP-SEDE-07`, `aaa-1`, el directorio y, a la derecha, el sistema de registros; el tiempo corre hacia abajo. ① La laptop se asocia al punto de acceso, que registra su MAC. ② El punto de acceso manda el Access-Request a `aaa-1` con la MAC en `Calling-Station-Id`. ③ `aaa-1` abre el túnel y consulta el directorio por la identidad interna, `graciela`; el directorio registra la búsqueda de la cuenta de servicio. ④ `aaa-1` contesta Access-Accept con un `Class` y registra la línea con las dos identidades, el grupo, la VLAN y los milisegundos de cada tramo. ⑤ El punto de acceso manda el Start de contabilidad con el mismo `Class`. Cada registro viaja al sistema de registros, donde una búsqueda por la MAC o por la identidad los muestra todos en orden.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html#16-diagrama-1))

### Práctica (en la terminal): Sigue un día de registros simulados de la sede

El proyecto `aaa-ejemplo` trae un día de registros simulados de `aaa-1`, en JSON, una línea por intento. Vas a contar los rechazos por motivo, encontrar la hora en que algo cambió y seguir a una persona por todos sus intentos. Todo corre en tu computadora.

Con el entorno activado, dentro de la carpeta `aaa-ejemplo`, los comandos son iguales en Windows, macOS y Linux. El primero genera el día (`salida/registros-dia.jsonl`) y su resumen; los otros dos leen ese archivo con Python.

```
python -m cap16.solucion
python -c "import json,collections; c=collections.Counter(json.loads(l)['motivo'] for l in open('salida/registros-dia.jsonl',encoding='utf-8') if json.loads(l)['resultado']=='reject'); print(c.most_common())"
python -c "import json,collections; c=collections.Counter((json.loads(l)['servidor'],json.loads(l)['ts'][11:13]) for l in open('salida/registros-dia.jsonl',encoding='utf-8') if 'directorio' in json.loads(l)['motivo']); print(sorted(c.items()))"
```

1. Mira el tablero que imprime la solución: una fila cada 15 minutos con los pedidos, el porcentaje de rechazos, la latencia p95 y el motivo principal. Busca la primera fila marcada como anomalía.
2. Con el segundo comando, cuenta los rechazos del día por motivo.
3. Con el tercero, mira en qué servidor y a qué hora aparecen los rechazos por el directorio.
4. Al final del tablero, la solución clasifica cinco reclamos de «no me deja entrar»; compáralos con la tabla de la sección siguiente.

**Qué observar:** el día tiene 8301 autenticaciones y un rechazo normal de alrededor del 3,5 %, casi todo por contraseñas mal escritas. A las 10:30 aparece la anomalía: el rechazo sube al 12,8 % y la latencia p95 pasa de unos 45 ms a más de 4.000, con el motivo «tiempo de espera del directorio». El conteo del día da 218 rechazos por contraseña, 71 por el directorio, 60 por certificado vencido y 4 por código de segundo factor; los 71 del directorio son todos de `aaa-1`, entre las 10 y las 11 (25 y 46). Un solo servidor y una sola dependencia: el directorio que usa `aaa-1`, la misma historia del laboratorio «Tablero de un día».

## Diagnosticar «no me deja entrar»

«No me deja entrar» es el reclamo más común del AAA y el que más se resuelve a ciegas: reiniciar la laptop, olvidar la red, volver a escribir la contraseña. Casi siempre la causa es una de cinco, y cada una deja una huella distinta en el registro del servidor:

| Causa | Qué ve la persona | Qué dice el registro de `aaa-1` | Qué se hace |
|---|---|---|---|
| **Certificado vencido** (de la laptop o del servidor) | Rechazo inmediato, o la laptop «no confía» en la red | Alerta TLS `certificate expired`; el intento termina a mitad del túnel | Renovar el certificado; revisar cuántos más vencen ese día |
| **Reloj desfasado** | Igual que un certificado vencido, o códigos TOTP que nunca sirven | Certificado «todavía no válido»; TOTP fuera de ventana; Kerberos o el dominio que rechazan | Sincronizar la hora (NTP) en la laptop, en el servidor o en el controlador del dominio |
| **Clave cambiada** | «Usuario o contraseña incorrectos» | Rechazo por contraseña; a menudo, muchos seguidos desde la misma MAC | La persona cambió la clave en el directorio y el teléfono o la laptop guardaron la vieja: actualizarla en el equipo; si hay muchos intentos, mirar si la cuenta se bloqueó |
| **Política o VLAN** | Se conecta, pero no navega o no llega a lo que necesita | Access-Accept con una VLAN o un grupo que no son los esperados, o con una VLAN que el switch no tiene | Revisar los grupos de la persona y la tabla de grupos a atributos; comprobar que la VLAN exista en ese equipo |
| **Servidor inalcanzable** | La conexión tarda y falla, sin mensaje claro | Nada: no hay ni una línea de ese equipo de red | Revisar la red de gestión, el secreto del equipo en `clients.conf` y la regla de respaldo del equipo |

El orden de las preguntas es el del recorrido del pedido, el mismo que el capítulo [Montar el AAA](https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html) usó para leer el modo de depuración: ¿llegó el pedido al servidor?, ¿encontró a la persona?, ¿falló el túnel o la credencial?, ¿qué contestó?, ¿qué hizo el equipo con la respuesta? Dos de las cinco causas, la VLAN inexistente y el servidor inalcanzable, se parecen mucho desde la laptop y son opuestas en el registro: una tiene un Access-Accept perfecto y la otra no tiene nada.

*Diagrama: **El árbol del «no me deja entrar».** Arriba, el reclamo. Primera pregunta: ¿hay una línea de ese equipo de red en el registro de `aaa-1`? Si no, la rama de la red: secreto o dirección del equipo en `clients.conf`, red de gestión, cortafuegos. Si sí, segunda pregunta: ¿el resultado fue un rechazo? Si fue un rechazo, se mira el motivo: certificado vencido o desconocido, reloj (certificado todavía no válido o TOTP fuera de ventana), contraseña o cuenta bloqueada, sin grupo. Si fue una aceptación, la rama de la política: ¿la VLAN y el grupo son los esperados?, ¿existe esa VLAN en el switch o el punto de acceso? En cada hoja, el dato del registro que la confirma.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html#16-diagrama-2))

> **Laboratorio interactivo: Diagnostica cinco reclamos**
>
> Cinco personas de Fibra Ejemplo llaman a la mesa de ayuda. Para cada una tienes lo que dice y las líneas del registro de `aaa-1` de sus últimos intentos. Decide si es el certificado, la clave, el reloj, la política o la red, y mira qué dato del registro lo confirmaba.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html#16-lab-2

### Práctica (en la terminal): Revisa el reloj y el vencimiento de un certificado

Dos de las cinco causas tienen que ver con el tiempo: certificados vencidos y relojes desfasados. Vas a mirar cómo está sincronizado el reloj de tu computadora y cuándo vence el certificado de un sitio público, con Python, que ya tienes instalado para el proyecto del curso. Solo lees: no cambias nada.

```
# Windows (PowerShell)
w32tm /stripchart /computer:time.windows.com /samples:3 /dataonly
python -c "import ssl,socket; s=ssl.create_default_context().wrap_socket(socket.create_connection(('www.rfc-editor.org',443)),server_hostname='www.rfc-editor.org'); c=s.getpeercert(); print('desde:', c['notBefore']); print('hasta:', c['notAfter'])"

# macOS
sntp time.apple.com
python3 -c "import ssl,socket; s=ssl.create_default_context().wrap_socket(socket.create_connection(('www.rfc-editor.org',443)),server_hostname='www.rfc-editor.org'); c=s.getpeercert(); print('desde:', c['notBefore']); print('hasta:', c['notAfter'])"

# Linux
timedatectl
python3 -c "import ssl,socket; s=ssl.create_default_context().wrap_socket(socket.create_connection(('www.rfc-editor.org',443)),server_hostname='www.rfc-editor.org'); c=s.getpeercert(); print('desde:', c['notBefore']); print('hasta:', c['notAfter'])"
```

1. Con el primer comando, mira cuánto difiere tu reloj del de un servidor de hora público. En Windows y en macOS, la diferencia aparece en segundos (con signo: adelantado o atrasado); en Linux, `timedatectl` dice si el reloj está sincronizado (`System clock synchronized`) y con qué servicio.
2. Con el segundo, anota las fechas «desde» y «hasta» del certificado y cuántos días le quedan.
3. Piensa qué pasaría si el reloj de una laptop estuviera atrasado una semana con respecto a la fecha «desde» de un certificado recién emitido.

**Qué observar:** el reloj debería estar sincronizado con un servidor de hora y desviado, como mucho, unas fracciones de segundo. El certificado del sitio dura pocos meses: la web pasó a certificados cortos que se renuevan solos. En el Wi-Fi corporativo, los certificados de las laptops suelen durar uno o dos años, y si se emitieron todos el mismo día, vencen todos el mismo día. Un reloj atrasado hace que un certificado nuevo parezca «todavía no válido»: la misma falla, vista desde el otro lado.

## Alta disponibilidad: dos servidores, réplicas del directorio y la regla de respaldo

Un solo servidor AAA es un **punto único de falla** (*single point of failure*): si se cae, nadie entra a nada. Fibra Ejemplo tiene dos de cada uno (`aaa-1` y `aaa-2`, `tacacs-1` y `tacacs-2`), en máquinas distintas y, idealmente, en salas distintas. La escala del RADIUS de banda ancha, con sus tormentas de reconexión cuando vuelve la luz, está en el curso «Automatizar el BNG», en [Cuando vuelve la luz](https://aaramirez.github.io/automatizacion-del-bng/13-cuando-vuelve-la-luz.html); aquí los números son más chicos, pero las ideas son las mismas:

- **Los dos servidores trabajan.** La mitad de los equipos de la sede tiene `aaa-1` como principal y la otra mitad, `aaa-2`. Así los dos se usan todos los días y cada uno es el respaldo del otro, en lugar de un respaldo que pasa el año ocioso y nadie sabe si funciona.
- **Los equipos saben quién está vivo.** Con `Status-Server` encendido (capítulo [Proxies, realms y RadSec](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html)), un punto de acceso descubre que `aaa-1` se cayó sin gastar pedidos de personas reales.
- **El directorio también se duplica.** Dos servidores RADIUS que le preguntan al mismo directorio caen juntos si el directorio cae. Los directorios del mercado (Active Directory, OpenLDAP) se **replican**: cada controlador tiene una copia completa y se sincronizan entre sí. `aaa-1` le pregunta a la réplica más cercana y, si no contesta, a otra.
- **El servidor que no puede autenticar no dice que está vivo.** Si `aaa-1` no llega a ningún directorio, debe dejar de contestar los `Status-Server`, para que los equipos pasen a `aaa-2`. Un servidor que contesta «estoy vivo» y después rechaza a todos es peor que uno caído.
- **El segundo factor tiene su propio plan.** Si el servicio de segundo factor (en la nube, muchas veces) no responde, ¿la VPN deja entrar solo con contraseña o no deja entrar a nadie? Lo decide Irene con la dirección, por escrito, y con distinta respuesta para la VPN de los técnicos que para las consolas de los routers.

Queda la última línea de defensa: la **regla de respaldo** en los propios equipos de red, para cuando ningún servidor responde. Los switches y los controladores de Wi-Fi de casi todos los fabricantes tienen alguna forma de ella:

- **Una VLAN crítica** (*critical VLAN*): si RADIUS no responde, el puerto pasa a una VLAN limitada, por ejemplo con acceso solo al correo y a la intranet, en lugar de quedar cerrado.
- **Mantener lo que ya estaba**: las sesiones abiertas siguen; solo las nuevas esperan.
- **La cuenta local de emergencia** en los routers y switches, para entrar a la consola cuando `tacacs-1` y `tacacs-2` no responden (capítulo [TACACS+](https://aaramirez.github.io/radius-y-aaa/12-tacacs-plus.html)), guardada en sobre cerrado y con alarma cada vez que se usa.

*Diagrama: **El AAA de la sede, duplicado.** A la izquierda, los equipos de red de la sede en dos grupos: la mitad con `aaa-1` como principal y la otra mitad con `aaa-2`; en la franja de abajo, los routers y switches con `tacacs-1` y `tacacs-2`. En el centro, en la red de gestión `10.10.0.0/16`, los cuatro servidores, en dos salas. A la derecha, dos réplicas del directorio que se sincronizan entre sí, y el servicio de segundo factor. Las flechas sólidas son el camino normal; las punteadas, el respaldo. Abajo, en cada equipo de red, la regla para cuando nadie responde: VLAN crítica en los switches, sesiones que se mantienen en los puntos de acceso y la cuenta local de emergencia en los routers.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html#16-diagrama-3))

## La mañana del lunes: todos a la vez, y los certificados que vencen el mismo día

Volvamos al lunes. La sede de Fibra Ejemplo tiene un pico todos los lunes: entre las 7:50 y las 8:20 llegan unas 250 personas, cada una con una laptop y un teléfono que se conectan solos al entrar al edificio. Con EAP-TLS, cada conexión son entre 6 y 10 idas y vueltas entre el punto de acceso y `aaa-1`, más una consulta al directorio. Repartidas en media hora, son 500 autenticaciones: menos de una por segundo, nada para un servidor actual. El problema aparece cuando se juntan. Si el controlador del Wi-Fi se reinicia a las 8:05, o se corta y vuelve la red de un piso, todos esos equipos se reconectan en el mismo minuto: ocho o diez autenticaciones por segundo, cada una con su consulta al directorio, y muchas más si en lugar de una sede son varias.

El cuello de botella casi nunca es el procesador del servidor RADIUS: es **lo que el servidor espera**. Si el directorio tarda 200 milisegundos por consulta y `aaa-1` tiene 10 conexiones abiertas con él, no puede hacer más de 50 consultas por segundo, por más rápido que sea. Los pedidos se encolan, cada uno tarda más y, si la espera pasa el tiempo de espera del punto de acceso, el punto de acceso reintenta, lo que agrega más pedidos a la cola. Es la misma espiral de la tormenta de sesiones de la banda ancha, en pequeño.

La causa del lunes de Graciela fue otra, y es un clásico: **los certificados que vencen el mismo día**. Un año antes, cuando la sede pasó a EAP-TLS, la herramienta de administración de equipos emitió en una sola tarde los certificados de las laptops del tercer y cuarto piso, con un año de vigencia. Vencieron todos el domingo a la noche. La renovación automática debía haberlos reemplazado un mes antes, pero esas laptops no se conectaban a la red de administración desde que esos pisos trabajan más desde casa. El registro de `aaa-1` lo decía en cada línea: `certificate expired`, siempre las mismas cuarenta MAC, desde las 7:52.

La corrección inmediata fue dejar entrar a esas laptops a la red de invitados para que alcanzaran el servidor de certificados y se renovaran. La corrección de fondo tiene tres partes que conviene copiar:

- **Repartir los vencimientos.** Emitir los certificados con vigencias escalonadas, para que nunca venzan cientos el mismo día.
- **Vigilar lo que va a vencer.** Una alarma con los certificados que vencen en los próximos 30 días, por equipo, y otra para el certificado del propio servidor, que si vence deja afuera a todos.
- **Probar el lunes antes del lunes.** Con las herramientas del capítulo [Montar el AAA](https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html), una prueba de carga que simule 250 llegadas en media hora, con el directorio lento y con un servidor apagado.

> **Laboratorio interactivo: El lunes a las 8**
>
> Sube el número de empleados que llegan entre las 7:50 y las 8:20, júntalos en pocos minutos (como si el controlador del Wi-Fi se reiniciara), quita un servidor, haz lento el directorio o haz vencer un grupo de certificados. Mira la latencia de `aaa-1` y `aaa-2`, los reintentos de los puntos de acceso, los rechazos y cuántas personas se quedan afuera, minuto a minuto.
>
> Modelo simplificado: cada persona trae una laptop y un teléfono; cada autenticación EAP-TLS hace una consulta al directorio por una de las 10 conexiones que cada servidor tiene abiertas con él, y cada servidor atiende hasta 150 autenticaciones por segundo de procesador. Si un pedido espera más de 5 s, el punto de acceso lo da por perdido y reintenta, pero el servidor igual lo procesa; después de tres intentos el equipo deja de probar. Las laptops con el certificado vencido reintentan cada 30 s. «Se conectan en 1 min» es, por ejemplo, el controlador de Wi-Fi que se reinicia a las 8:05.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html#16-lab-3

## Seguridad del propio AAA

El servidor AAA decide quién entra a toda la red, así que quien lo controla controla todo. Su seguridad se resume en una lista que Irene revisa cada trimestre, y que junta lo que el curso fue diciendo capítulo por capítulo:

- **Red de gestión.** `aaa-1`, `aaa-2`, `tacacs-1` y `tacacs-2` viven en la red de gestión `10.10.0.0/16`, y solo los equipos de red y los administradores llegan a sus puertos. Un cortafuegos delante deja pasar RADIUS solo desde los clientes declarados, TACACS+ solo desde los routers y la administración solo desde las máquinas del equipo de Irene.
- **`Message-Authenticator` exigido en todos los clientes** y `limit_proxy_state`, la corrección de Blast-RADIUS (capítulo [El secreto compartido y sus grietas](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html)), con un contador de pedidos sin firma que debe valer cero.
- **RadSec donde se pueda.** Todo RADIUS que cruce una red que no es de Fibra Ejemplo (los puntos de Wi-Fi de las plazas hacia OpenRoaming, un servicio de segundo factor en la nube) va dentro de TLS (capítulo [Proxies, realms y RadSec](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html)).
- **Secretos únicos y rotados.** Un secreto por equipo, largo y al azar, guardado en un gestor de secretos y no en una planilla; rotado cuando sale alguien del equipo que lo conocía y, en cualquier caso, con un calendario.
- **Certificados con dueño y fecha.** El certificado del servidor, la autoridad que firma los de las laptops y las claves privadas, con una persona responsable, un inventario de vencimientos y un procedimiento de renovación probado.
- **Mínimo privilegio en el directorio.** La cuenta de servicio de `aaa-1` solo lee, solo en las ramas que necesita, y no puede iniciar sesión en ninguna computadora.
- **Los administradores del AAA, con su propio AAA.** Entrar a `aaa-1` exige segundo factor y queda registrado; cambiar una política pasa por revisión, como cualquier cambio de código (las configuraciones se guardan en un repositorio).
- **TACACS+ cifrado de verdad.** El cifrado clásico de TACACS+ es débil (capítulo [TACACS+](https://aaramirez.github.io/radius-y-aaa/12-tacacs-plus.html)); donde los equipos lo admitan, TACACS+ sobre TLS 1.3, y mientras tanto, la red de gestión aislada.

Los temas generales de la seguridad informática (gestión de vulnerabilidades, endurecimiento de servidores, respuesta a incidentes) están en el curso [Seguridad informática](https://aaramirez.github.io/seguridad-informatica/temario.html).

## Auditoría y datos personales: qué se guarda de cada conexión y por cuánto tiempo

El registro de un sistema AAA es, también, un registro de personas: quién se conectó, desde qué equipo, en qué piso, a qué hora, cuánto tiempo y cuánto tráfico. Con la contabilidad del Wi-Fi se puede reconstruir dónde estuvo cada empleado durante el día; con la de la VPN, desde qué dirección trabajó cada técnico. Eso es valioso ante un incidente de seguridad y es, a la vez, un dato personal que hay que cuidar.

Las reglas de protección de datos de cada país cambian en el detalle, pero comparten principios que se aplican directamente al AAA. El curso [Protección de datos](https://aaramirez.github.io/proteccion-de-datos/temario.html) los trata en general; aquí, cómo se traducen:

- **Finalidad.** El registro existe para la seguridad de la red y para resolver problemas, y se dice así en la política interna que conocen los empleados. No se usa para controlar horarios de trabajo sin que esa finalidad se haya decidido y comunicado aparte.
- **Minimización.** Se guarda lo que sirve: identidad, equipo, MAC, punto de acceso, horas, resultado y motivo. No las URL visitadas, que el AAA ni siquiera ve, ni las contraseñas, ni las claves de sesión.
- **Plazo.** Cada tipo de registro tiene un plazo de conservación escrito, y al vencer se borra o se agrega (por ejemplo, contar conexiones por piso y por hora, sin nombres). Un ejemplo razonable: los registros detallados, unos meses; los de las consolas de los equipos de red, más tiempo, porque son la evidencia de quién cambió qué.
- **Acceso.** Pocos pueden consultar los registros con nombres, y cada consulta queda, a su vez, registrada.
- **Exactitud y seguridad.** Los registros se guardan con la hora sincronizada y fuera de los propios servidores AAA, para que nadie que comprometa `aaa-1` pueda borrar sus huellas.

En los lugares donde el AAA atiende a personas de afuera, como los puntos de Wi-Fi de las plazas que Fibra Ejemplo suma a OpenRoaming (capítulo [eduroam y OpenRoaming](https://aaramirez.github.io/radius-y-aaa/11-federaciones.html)), el cuidado es mayor: la identidad suele venir anónima o con un identificador opaco como `Chargeable-User-Identity`, y conviene guardarla así.

## La hoja de ruta de Fibra Ejemplo

Con todo el curso a la vista, Irene escribe el plan de los próximos dos años. No se puede hacer todo a la vez, así que el orden lo decide el riesgo: primero lo que hoy está más expuesto y cuesta menos cerrar.

1. **Primer trimestre: cerrar lo que ya está abierto.** Exigir `Message-Authenticator` y `limit_proxy_state` en cada cliente de `aaa-1` y `aaa-2`, empezando por los que ya firman; actualizar o reemplazar los equipos que no saben firmar. Encender `Status-Server`. Poner el tablero y las alarmas de este capítulo, incluido el inventario de certificados por vencer.
2. **Primer semestre: las consolas.** Terminar el paso de los 150 equipos de red a TACACS+ con `tacacs-1` y `tacacs-2`, con autorización por comando y contabilidad, y retirar la clave de administrador compartida. Cuenta local de emergencia en sobre cerrado.
3. **Primer año: el Wi-Fi.** Pasar las laptops y los teléfonos de la empresa a EAP-TLS con certificados escalonados; dejar PEAP solo para lo que todavía no tiene certificado, con validación obligatoria del servidor, y apagarlo al final del año. Las impresoras y cámaras, por MAB con perfilado, en su VLAN.
4. **Primer año: la VPN.** Segundo factor con coincidencia de números, tiempos de espera ajustados y límites de intentos; evaluar el paso a un proveedor de identidad único para la VPN y las aplicaciones web.
5. **Segundo año: RadSec y TACACS+ con TLS.** RadSec hacia OpenRoaming y hacia todo servicio externo; RadSec dentro de la sede para los equipos que lo admitan, con una pasarela para los que no. TACACS+ sobre TLS 1.3 en los routers que lo soporten.
6. **Siempre: el laboratorio.** Cada cambio de esta lista se ensaya antes en el laboratorio del capítulo [Montar el AAA](https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html), con su batería de pruebas, y se despliega por grupos de equipos, no todos a la vez.

*Diagrama: **La hoja de ruta del AAA de Fibra Ejemplo.** Una línea de tiempo de dos años, de izquierda a derecha, con cuatro carriles: protocolo (RADIUS), Wi-Fi y cable, VPN y consolas. En el primer trimestre, en el carril de RADIUS, «Message-Authenticator exigido, Status-Server y tablero». En el primer semestre, en consolas, «TACACS+ en los 150 equipos y fin de la clave compartida». Durante el primer año, en Wi-Fi, «EAP-TLS con certificados escalonados; PEAP solo con validación» y, en VPN, «segundo factor con coincidencia de números». En el segundo año, «RadSec hacia afuera y dentro de la sede» y «TACACS+ sobre TLS 1.3». Debajo de todo, una franja continua: «cada cambio pasa antes por el laboratorio y se despliega por grupos».* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html#16-diagrama-4))

> **Un caso real.** Un operador FTTH de la región tenía su RADIUS corporativo y su TACACS+ en dos máquinas virtuales que corrían en el mismo servidor físico, con el directorio en un tercer equipo. Una actualización del firmware de ese servidor físico, hecha un sábado a la mañana, dejó las dos máquinas apagadas durante dos horas. Ningún empleado notó nada en el Wi-Fi, porque era sábado; pero el NOC no pudo entrar a la consola de ningún router durante una falla de un enlace troncal, porque nadie recordaba dónde estaba la cuenta local de emergencia. El operador separó los servidores en dos equipos físicos en salas distintas, guardó las cuentas de emergencia en un gestor de secretos con acceso de guardia y agregó una prueba trimestral: apagar un servidor a propósito, en horario de oficina, y mirar qué pasa.

> **En la práctica.** Un tablero del AAA no necesita veinte gráficas. Con cuatro números se detecta casi todo: autenticaciones por minuto por puerta (comparadas con el mismo día de la semana anterior), rechazos por motivo, latencia p95 de `aaa-1` y `aaa-2` junto con la del directorio, y certificados que vencen en los próximos 30 días. Cuando uno de esos números se mueve sin explicación, el registro dice por qué; cuando se mueven todos a la vez, mira primero lo que comparten: el directorio, la red de gestión o la hora.

La idea con la que cierra este capítulo, y el curso: **el AAA es la llave de toda la red: se mide, se duplica, se protege y se audita como el sistema más crítico que es.**

### Pruébate

- **¿Por qué el tablero del AAA corporativo muestra el tiempo del directorio al lado de la latencia del servidor RADIUS?**
  Respuesta: Porque cada autenticación hace una o más consultas al directorio y el servidor espera esas respuestas: si el directorio tarda, el servidor parece lento aunque no lo sea. Si las dos líneas suben juntas, el problema está en el directorio.
- **¿Qué cuatro campos permiten seguir un intento desde el punto de acceso hasta el directorio?**
  Respuesta: El equipo de red por donde entró, la dirección MAC del equipo (Calling-Station-Id), las dos identidades (la externa, anónima, y la interna, real) y el identificador de sesión que el servidor pone en Class y que vuelve en la contabilidad.
- **Una persona se conecta al Wi-Fi pero no navega, y el registro de `aaa-1` muestra un Access-Accept. ¿Qué causa descartas y dónde miras?**
  Respuesta: Se descartan el certificado, la clave, el reloj y el servidor inalcanzable, porque la autenticación funcionó. Se mira la política: si la VLAN o el grupo de la respuesta son los esperados y si esa VLAN existe en el switch o el punto de acceso.
- **¿Por qué un servidor AAA que no llega al directorio debería dejar de contestar los Status-Server?**
  Respuesta: Porque si sigue diciendo «estoy vivo», los equipos de red le siguen mandando pedidos y él rechaza o no contesta a todos, en lugar de pasar al otro servidor. Uno que dice estar vivo y no autentica es peor que uno caído.
- **¿Qué tres cambios evitan que se repita el lunes de los certificados vencidos?**
  Respuesta: Repartir los vencimientos con vigencias escalonadas, vigilar con una alarma los certificados que vencen en los próximos 30 días (y el del propio servidor) y probar el pico del lunes con una prueba de carga antes de que pase.
- **¿Por qué los registros del AAA se guardan fuera de los propios servidores AAA?**
  Respuesta: Para que quien comprometa `aaa-1` no pueda borrar sus huellas, y para que la evidencia sobreviva aunque el servidor se pierda.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué es un percentil como el p95 o el p99 y por qué se usa en lugar del promedio para medir la latencia?
   Pista: busca «latencia percentil p99 promedio engañoso».
2. ¿Qué es la teoría de colas y qué dice la fórmula de Little sobre la relación entre llegadas, espera y pedidos en cola?
   Pista: busca «ley de Little teoría de colas».
3. ¿Cómo funciona la replicación entre controladores de dominio de Active Directory y qué es un sitio de AD?
   Pista: busca «Active Directory replication sites».
4. ¿Qué es un gestor de secretos y cómo rota claves de forma automática?
   Pista: busca «secrets manager rotación automática HashiCorp Vault».
5. ¿Por qué los certificados de los sitios web pasaron de durar varios años a pocos meses, y qué decidió el CA/Browser Forum?
   Pista: busca «CA/Browser Forum certificate lifetime 47 days».

### Para saber más

- [El módulo linelog de FreeRADIUS 3.2, mods-available/linelog (inglés)](https://github.com/FreeRADIUS/freeradius-server/blob/v3.2.x/raddb/mods-available/linelog) · código
- [RFC 5997: uso de Status-Server en RADIUS (inglés)](https://www.rfc-editor.org/rfc/rfc5997) · norma
- [Operar y elegir, capítulo 16 de Automatizar el BNG](https://aaramirez.github.io/automatizacion-del-bng/16-operar-y-elegir.html) · lectura
- [Cuando vuelve la luz: escala y alta disponibilidad de RADIUS, capítulo 13 de Automatizar el BNG](https://aaramirez.github.io/automatizacion-del-bng/13-cuando-vuelve-la-luz.html) · lectura
- [Monitoreo de sistemas distribuidos, del libro de SRE de Google (inglés)](https://sre.google/sre-book/monitoring-distributed-systems/) · lectura
