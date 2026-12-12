---
titulo: "Diameter en la red móvil: autenticar, cobrar y aplicar políticas en 4G y 5G"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
posicion: "Capítulo 13 de 16"
url: https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
---

# Diameter en la red móvil: autenticar, cobrar y aplicar políticas en 4G y 5G

*La red móvil también responde las tres preguntas, pero no puede darse el lujo de un pedido suelto por UDP: necesita conexiones que nunca se cortan, mensajes que van en las dos direcciones y un saldo que se descuenta mientras navegas. Este capítulo abre Diameter, el sucesor de RADIUS, y muestra qué cambia cuando Fibra Ejemplo empieza a vender telefonía móvil.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html.

Lunes, 9:30, sala de reuniones de Fibra Ejemplo. Fernando, el gerente de tecnología, trae la noticia: el acuerdo con un operador móvil está firmado y en seis meses Fibra Ejemplo venderá líneas móviles con su propia marca, prepago y postpago, sobre la red de ese operador. Mira a Irene, que es la dueña del sistema AAA de la empresa: «Ya tenemos dos servidores RADIUS para la sede y dos para la banda ancha. ¿Nos sirven para el móvil?».

Irene contesta con una pregunta: «¿Quién va a llevar la cuenta del saldo de un prepago mientras navega por el centro?». Ahí está el problema. Una sesión de datos móvil puede durar días, el teléfono cambia de antena cada pocos minutos y el saldo tiene que bajar en tiempo real, de modo que cuando llega a cero la red reaccione en segundos, no al día siguiente. Para eso la red móvil no usa RADIUS: usa **Diameter**. Este capítulo explica por qué, cómo se ve y qué parte de ese trabajo le toca a Fibra Ejemplo.

## Por qué RADIUS no alcanzaba, y qué trajo Diameter

RADIUS nació para los bancos de módems de los años noventa: un usuario llama, el equipo pregunta una vez, el servidor contesta y casi no se vuelven a hablar hasta que el usuario cuelga. Cuando los operadores móviles quisieron usarlo para sus redes de datos, a fines de esa década, chocaron con sus límites:

- **Viaja por UDP**, sin conexión: cada pedido es un papelito suelto, y quien pregunta solo descubre que el servidor está caído cuando un pedido real no tiene respuesta.
- **Habla casi solo en una dirección.** El equipo pregunta y el servidor responde. Que el servidor le hable al equipo por su cuenta llegó tarde, con el CoA y su puerto aparte (capítulo [Contar y cambiar en caliente](https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html)).
- **Los atributos miden un byte de largo** y caben, como mucho, 253 bytes por atributo; hay solo 256 códigos de atributo y 256 identificadores por conversación.
- **La seguridad es el secreto compartido con MD5**, salto por salto (capítulo [El secreto compartido y sus grietas](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html)).

**Diameter** («diámetro», un juego de palabras: el diámetro es el doble del radio, *radius*) es el protocolo que el IETF diseñó para reemplazarlo. Su versión actual es la **[RFC 6733](https://www.rfc-editor.org/rfc/rfc6733)**, de 2012, que reemplazó a la [RFC 3588](https://www.rfc-editor.org/rfc/rfc3588) original de 2003. No es compatible con RADIUS byte por byte, pero conserva sus ideas: pedidos y respuestas, pares de atributo y valor, aplicaciones para cada uso y la misma separación entre autenticar, autorizar y contar.

> **Imagínalo así.** RADIUS se parece a una ventanilla de trámites: cada persona llega con su papel, espera la respuesta y se va; si la ventanilla está cerrada, lo descubre al llegar. Diameter se parece a la línea directa entre dos oficinas que trabajan juntas todo el día: se presentan una vez al conectar («soy la sucursal Norte, atiendo cobros y políticas»), dejan la línea abierta, cada tanto preguntan «¿sigues ahí?» aunque no haya trabajo, y cualquiera de las dos puede hablar primero cuando lo necesita.

### Pares, presentación y vigilancia

En Diameter, cada servidor o equipo es un **nodo** (*node*) y dos nodos conectados directamente son **pares** (*peers*). La conexión entre pares viaja sobre **TCP** (*Transmission Control Protocol*, protocolo de control de transmisión) o sobre **SCTP** (*Stream Control Transmission Protocol*, protocolo de transmisión con control de flujos), el protocolo de transporte que prefieren las redes de telefonía porque admite varias direcciones por extremo y sobrevive a la caída de una de ellas. El puerto es el **3868**; con cifrado **TLS** (*Transport Layer Security*, seguridad de la capa de transporte) o **DTLS** (TLS sobre datagramas) desde el primer byte, el **5658**.

La vida de una conexión entre pares tiene cuatro momentos, y cada uno es un par de mensajes:

1. **CER/CEA** (*Capabilities-Exchange-Request/Answer*, pedido y respuesta de intercambio de capacidades). Apenas se abre la conexión, cada par dice quién es (`Origin-Host`, su nombre, y `Origin-Realm`, su dominio) y qué **aplicaciones** atiende. Si no tienen ninguna en común, la conexión se cierra.
2. **Los mensajes de trabajo**: pedidos de autenticación, de políticas o de cobro, en cualquier dirección.
3. **DWR/DWA** (*Device-Watchdog-Request/Answer*, pedido y respuesta de vigilancia). Si la línea pasa un rato sin tráfico (30 segundos es el valor que recomienda la [RFC 3539](https://www.rfc-editor.org/rfc/rfc3539)), un par pregunta «¿sigues ahí?». Si no hay respuesta, da la conexión por caída y manda el trabajo pendiente por otro par.
4. **DPR/DPA** (*Disconnect-Peer-Request/Answer*, pedido y respuesta de desconexión): la despedida ordenada, por ejemplo antes de un mantenimiento.

*Diagrama: **La vida de una conexión Diameter entre dos pares.** A la izquierda, el **PGW** del operador anfitrión; a la derecha, el servidor de cobro de Fibra Ejemplo; el tiempo corre hacia abajo. Primero se abre la conexión TCP o SCTP (punteada). ① y ② son la presentación: CER con el nombre, el dominio y las aplicaciones, y CEA con el resultado `2001`. ③ y ④ son trabajo: un pedido de cobro y su respuesta, por la misma conexión. ⑤ y ⑥, la vigilancia: tras 30 segundos sin tráfico, DWR y DWA. ⑦ es un pedido que manda el servidor por su cuenta, sin que nadie le pregunte. ⑧ y ⑨, la despedida con DPR y DPA. A la derecha, cada fase; abajo, lo que RADIUS hace distinto en cada una.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html#13-diagrama-1))

### El mensaje: una cabecera de 20 bytes y una lista de AVP

Como en RADIUS, un mensaje Diameter es una cabecera fija y una lista de pares de atributo y valor, que aquí se llaman **AVP** (*Attribute-Value Pair*, par atributo-valor). La cabecera también mide 20 bytes, pero los reparte de otra manera:

| Campo | Tamaño | Qué dice |
|---|---|---|
| Versión | 1 byte | Siempre 1 |
| Longitud | 3 bytes | El mensaje completo puede medir hasta 16 MB |
| Banderas | 1 byte | `R` (es un pedido), `P` (puede pasar por proxies), `E` (es un error), `T` (es un reenvío después de una caída) |
| Código de comando | 3 bytes | Qué mensaje es: 257 para CER/CEA, 280 para DWR/DWA, 272 para el control de crédito |
| Aplicación | 4 bytes | A qué aplicación pertenece: 0 para la base, 4 para el control de crédito |
| Salto a salto | 4 bytes | Empareja pedido y respuesta en cada salto (como el identificador de RADIUS, pero con 4.000 millones de valores) |
| Punta a punta | 4 bytes | Detecta duplicados entre el origen y el destino final |

Cada AVP lleva un código de 4 bytes, unas banderas, un largo y, si es de un organismo como el **3GPP** (*3rd Generation Partnership Project*, el consorcio que escribe las normas móviles), su número. La bandera `M` (*mandatory*, obligatorio) dice «si no entiendes este AVP, rechaza el mensaje», al revés de RADIUS. Un AVP también puede **agrupar** (*grouped*) a otros, como una carpeta con fichas.

El resultado de cada pedido viaja en el AVP `Result-Code`. Los que empiezan con 2 son éxito (`2001`, *DIAMETER_SUCCESS*); con 3, problemas de enrutamiento (`3002`, no se pudo entregar); con 4, fallas transitorias (`4012`, se acabó el crédito); con 5, fallas permanentes (`5030`, usuario desconocido).

|  | RADIUS | Diameter |
|---|---|---|
| Transporte | UDP, sin conexión | TCP o SCTP, conexión permanente entre pares |
| Quién habla primero | El equipo; el servidor solo con CoA, por otro puerto | Cualquiera de los dos, por la misma conexión |
| Saber si el otro vive | Status-Server, si está encendido | DWR/DWA, siempre |
| Código de atributo | 1 byte (256 valores) | 4 bytes |
| Atributo desconocido | Se ignora | Si lleva `M`, se rechaza el mensaje |
| Seguridad | Secreto compartido y MD5 | TLS, DTLS o IPsec entre pares |

## Aplicaciones e interfaces: S6a para autenticar al teléfono

Diameter por sí solo es un sobre. Lo que hace cada conversación lo define una **aplicación** (*application*), con su número, sus comandos y sus AVP. El IETF definió unas pocas, como la de control de crédito; el 3GPP, decenas: una por cada **interfaz** (*interface*), el par de funciones de la red móvil que conversan, con nombres cortos de letra y número.

En el núcleo 4G, el **EPC** (*Evolved Packet Core*, núcleo de paquetes evolucionado), las piezas que importan aquí son cinco. El curso «Cómo funciona un telco» las presenta en [La red móvil: 4G y 5G por dentro](https://aaramirez.github.io/telco/24-la-red-movil.html); aquí basta con su papel en el AAA:

- El **MME** (*Mobility Management Entity*, entidad de gestión de la movilidad) es quien recibe al teléfono cuando se enciende. En el lenguaje de este curso, es el equipo que controla la puerta.
- El **HSS** (*Home Subscriber Server*, servidor de abonados) guarda la clave secreta de cada SIM y el perfil de cada línea: es el servidor de autenticación y el directorio a la vez.
- El **PGW** (*PDN Gateway*, pasarela hacia las redes de datos) da la dirección IP y deja pasar el tráfico. Es el pariente móvil del BNG, y dentro de él vive el **PCEF** (*Policy and Charging Enforcement Function*, función que aplica políticas y cobro).
- El **PCRF** (*Policy and Charging Rules Function*, función de reglas de políticas y cobro) decide la velocidad y las reglas de cada sesión.
- El **OCS** (*Online Charging System*, sistema de cobro en línea) lleva el saldo y lo descuenta en tiempo real.

*Diagrama: **Las interfaces Diameter del núcleo 4G.** A la izquierda, el teléfono y la antena (eNodeB), en la franja del acceso. En el centro, el núcleo: el MME, el SGW y el PGW con su PCEF adentro. A la derecha, en la franja de sistemas, los servidores que contestan: el HSS, el PCRF y el OCS. Las líneas gruesas son el camino de los datos del cliente hacia Internet. Las líneas de color, rotuladas, son Diameter: **S6a** entre el MME y el HSS (autenticar y bajar el perfil), **Gx** entre el PGW y el PCRF (políticas), **Gy** entre el PGW y el OCS (saldo) y **Rx** entre el PCRF y la red de voz. Abajo, punteada, la interfaz **SGi** por donde el PGW puede preguntarle a un RADIUS externo.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html#13-diagrama-2))

**S6a** es la interfaz entre el MME y el HSS, y la define la norma **3GPP TS 29.272**. Cuando un teléfono se enciende y pide entrar, el MME no conoce su clave: la tiene el HSS. Entonces:

1. El MME manda un **AIR** (*Authentication-Information-Request*, pedido de información de autenticación) con la identidad de la SIM, el **IMSI** (*International Mobile Subscriber Identity*, identidad internacional del abonado móvil).
2. El HSS contesta con un **AIA**: uno o más **vectores de autenticación** (*authentication vectors*): un desafío al azar, la respuesta que se espera de la SIM, una prueba de que la red es legítima y las claves de cifrado. Es el desafío y respuesta del capítulo [Probar quién eres](https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html), pero el HSS nunca manda la clave secreta: manda desafíos ya calculados.
3. El MME le pasa el desafío al teléfono, compara la respuesta de la SIM con la esperada y, si coincide, manda un **ULR** (*Update-Location-Request*, pedido de actualización de ubicación): «este abonado está ahora conmigo».
4. El HSS contesta con un **ULA** que trae el **perfil del abonado** (*subscription data*): a qué redes de datos puede conectarse, con qué velocidad máxima y si puede usar el roaming. Es la autorización.

S6a tiene además mensajes que van del HSS al MME, sin que nadie pregunte: el **CLR** (*Cancel-Location-Request*) le dice a un MME que olvide a un abonado porque se registró en otro lado, y el **IDR** (*Insert-Subscriber-Data-Request*) le cambia el perfil en caliente. Es exactamente lo que Diameter permite y RADIUS no hacía con naturalidad.

## Gx: el PCRF le dice a la red qué reglas tiene cada sesión

Cuando el teléfono ya está registrado y abre una sesión de datos, el PGW tiene que saber qué velocidad darle y qué reglas aplicar. No lo decide solo: lo pregunta por **Gx** al PCRF, en la aplicación que define la norma **3GPP TS 29.212**.

Gx usa los mismos comandos que el control de crédito: **CCR** (*Credit-Control-Request*, pedido de control de crédito) y **CCA** (*Credit-Control-Answer*, su respuesta), con el código de comando 272. Lo que cambia es la aplicación y el significado de los AVP.

- Al abrir la sesión, el PGW manda un **CCR-I** (inicial) con el IMSI, el número de teléfono y la red de datos pedida.
- El PCRF contesta un **CCA-I** con las **reglas de cobro y políticas** (*PCC rules*, *Policy and Charging Control rules*): una velocidad máxima, reglas para ciertos tráficos (la voz con prioridad, una aplicación que no consume saldo) y los **disparadores** (*event triggers*) que piden volver a preguntar si algo cambia.
- Si algo cambia de su lado (el cliente compró una bolsa o se le acabó la de alta velocidad), el PCRF manda por su cuenta un **RAR** (*Re-Auth-Request*, pedido de reautorización) con las reglas nuevas, y el PGW contesta un **RAA**.

Ese RAR es el equivalente móvil del CoA que el curso «BNG» usa para cambiar el plan de una casa de 200 a 500 megas sin cortar la sesión ([Cambiar en caliente](https://aaramirez.github.io/bng/06-cambiar-en-caliente.html)). La diferencia es de forma: en RADIUS, el servidor se convierte en cliente y le escribe al equipo por otro puerto; en Diameter, el PCRF usa la misma conexión de siempre.

## Gy: la cuota que se pide, se gasta y se renueva

El cobro en línea es lo que hizo indispensable a Diameter. Un cliente prepago con 500 MB que navega a 20 Mbps los gasta en tres minutos y medio: la red tiene que descontar mientras navega y reaccionar en cuanto se acaba.

La interfaz se llama **Gy** y usa la aplicación de **control de crédito** (*Diameter Credit-Control Application*, número de aplicación 4). La definió la **[RFC 4006](https://www.rfc-editor.org/rfc/rfc4006)**, de 2005, y hoy la reemplaza la **[RFC 8506](https://www.rfc-editor.org/rfc/rfc8506)**, de 2019, que corrige y aclara el texto sin cambiar la idea; el 3GPP la adapta para el cobro móvil en su norma TS 32.299. Del lado de la red, quien pregunta es el PCEF dentro del PGW; del otro, el OCS.

La idea central es la **cuota** (*quota*): el OCS no le dice al PGW «este cliente tiene 500 MB», sino «te reservo 50 MB; cuando los gastes, vuelve». Así nunca se entrega más de lo que hay, y el saldo queda reservado en el OCS mientras se usa.

> **Imagínalo así.** Piensa en una barra de bocadillos con fichas. El cliente tiene saldo en su tarjeta, pero el mozo no le sirve toda la noche a cuenta: le da diez fichas, y cuando se le acaban, el cliente vuelve a la caja a pedir diez más, que la caja descuenta de su saldo. Cuando el saldo no alcanza para diez, la caja le da las que quedan y le avisa: «son las últimas». Cuando se terminan, el mozo ya sabe qué hacer: deja de servir o lo manda a la caja a recargar.

Una sesión de datos prepago recorre tres tipos de pedido, todos CCR con su CCA:

1. **CCR-I** (*INITIAL_REQUEST*, `CC-Request-Type` = 1), al abrir la sesión. El PGW pide unidades con el AVP `Requested-Service-Unit`. El OCS mira el saldo, reserva una parte y la entrega en `Granted-Service-Unit`, por ejemplo 50 MB, con un `Validity-Time`: vuelve antes de una hora aunque no la hayas gastado.
2. **CCR-U** (*UPDATE_REQUEST*, tipo 2), cada vez que la cuota se gasta o está por gastarse. El PGW informa cuánto se usó en `Used-Service-Unit` y pide más. El OCS descuenta lo usado del saldo, libera lo que sobró de la reserva y entrega una cuota nueva.
3. **CCR-T** (*TERMINATION_REQUEST*, tipo 3), al cerrar la sesión. El PGW informa el último consumo y el OCS cierra la cuenta.

Cuando el saldo no alcanza para una cuota completa, el OCS entrega lo que queda y agrega el AVP `Final-Unit-Indication`: «estas son las últimas unidades». Adentro va qué hacer cuando se gasten, en `Final-Unit-Action`: `TERMINATE` (0, cerrar la sesión), `REDIRECT` (1, mandar al cliente a una página, normalmente la de recarga) o `RESTRICT_ACCESS` (2, dejar pasar solo ciertos destinos). Si el cliente pide más cuando ya no hay nada, el OCS contesta con el resultado `4012`, *DIAMETER_CREDIT_LIMIT_REACHED*.

*Diagrama: **Una sesión prepago por Gy hasta que se acaba el saldo.** Tres participantes: el teléfono, el PGW (con su PCEF) y el OCS de Fibra Ejemplo; el tiempo corre hacia abajo y a la derecha se ve el saldo. ① El teléfono abre una sesión de datos. ② El PGW manda un CCR-I pidiendo unidades y ③ el OCS reserva 50 MB de los 120 que hay y los entrega. ④ El cliente navega. ⑤ Gastados los 50 MB, CCR-U con `Used-Service-Unit` = 50 MB y ⑥ el OCS descuenta y entrega otros 50. ⑦ Al gastarlos, otro CCR-U, y ⑧ el OCS entrega los 20 MB que quedan con `Final-Unit-Indication` y la acción `REDIRECT`. ⑨ Al gastarse, el PGW manda al teléfono al portal de recarga. ⑩ Al cerrar la sesión, CCR-T con el último consumo. A la derecha, el saldo baja de 120 a 0 MB en escalones.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html#13-diagrama-3))

Hay un detalle de diseño que conviene conocer: ¿qué hace el PGW si el OCS no contesta? Lo decide el AVP `Credit-Control-Failure-Handling`, que el OCS manda al empezar: `TERMINATE` (cortar), `CONTINUE` (dejar navegar y cobrar después) o `RETRY_AND_TERMINATE` (probar con otro OCS y, si tampoco, cortar). El PGW espera la respuesta un tiempo fijo, el temporizador **Tx**, que la RFC sugiere en 10 segundos. Es la misma decisión de negocio que el capítulo [Operar, escalar y proteger](https://aaramirez.github.io/radius-y-aaa/16-operar-escalar-y-proteger.html) plantea para el Wi-Fi de la sede: ¿dejar afuera a todos o dejar pasar sin control mientras el servidor vuelve?

Mira una sesión entera, pedido por pedido, y lo que pasa cuando se acaba el saldo.

> **Laboratorio interactivo: Se acaba el saldo**
>
> Elige el saldo del cliente prepago, el tamaño de la cuota que entrega el OCS y a qué velocidad navega. Avanza pedido por pedido (o deja correr el reloj) y mira cada CCR y CCA de Gy con sus AVP, el saldo y la reserva en el OCS. Cuando lleguen las últimas unidades, cambia la acción final (cortar, redirigir o restringir) y mira qué le pide el PCRF al PGW por Gx.
>
> Los mensajes están resumidos: un CCR real lleva además Session-Id, Origin-Host, Origin-Realm, el número de línea y otros AVP. Los tiempos son de ejemplo.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html#13-lab-1

### Práctica (en la terminal): Sigue una sesión prepago en el simulador de Gy

Vas a correr el simulador de Gy del proyecto de ejemplo del curso: un PGW y un OCS que se mandan los mensajes del control de crédito en tu computadora, sin red. Necesitas el proyecto `aaa-ejemplo` instalado con su entorno virtual (su `README.md` explica cómo).

Con el entorno activado, dentro de la carpeta `aaa-ejemplo`, los comandos son iguales en Windows, macOS y Linux:

```
python -m diameter.gy --saldo-mb 25 --cuota-mb 10 --accion redirect
python -m diameter.gy --saldo-mb 25 --cuota-mb 10 --accion redirect --hex
python -m cap13.solucion
```

1. Con el primero, una línea prepago de 25 MB navega con cuotas de 10 MB. Busca la presentación (`CER` y `CEA`, con `Auth-Application-Id = 4`), el `CCR` con `CC-Request-Type = INITIAL_REQUEST (1)` y la primera cuota concedida: `CC-Total-Octets = 10,000,000 bytes (10.0 MB)`.
2. Sigue los `CCR` de tipo `UPDATE_REQUEST (2)`: cada uno informa lo usado en `Used-Service-Unit`. Encuentra la respuesta que concede solo 5 MB con `Final-Unit-Indication` y `Final-Unit-Action = REDIRECT (1)`, y la siguiente, con `Result-Code = 4012 DIAMETER_CREDIT_LIMIT_REACHED`. El resumen final dice `14 mensajes (5 CCR), 25 MB usados, saldo final 0 MB`.
3. Con `--hex`, ubica en los primeros 20 bytes del primer `CCR` (`01 00 01 50 c0 00 01 10 00 00 00 04 …`) la versión, la longitud (336), las banderas (`c0`: pedido y apto para proxy), el comando (`0x110`, 272) y la aplicación (4).
4. La solución repite la línea con `TERMINATE` y `REDIRECT` en una tabla y compara el cobro con RADIUS.

**Qué observar:** la cuota se autoriza **antes** de usarse, así que el saldo nunca se pasa: cuando no alcanza para 10 MB, el OCS da los 5 que quedan y avisa que son los últimos. En medio aparece un par `DWR`/`DWA`: la vigilancia entre pares, aunque haya trabajo. Con `REDIRECT` la sesión no se corta, pasa a la política de recarga, que en la red real cambia el PCRF por Gx. La comparación final con RADIUS muestra la diferencia de fondo: la contabilidad de RADIUS cuenta lo que ya se usó y, para cortar a tiempo, el servidor tiene que mandar un CoA o un Disconnect.

## Agentes Diameter, roaming y una red de confianza con grietas

En una red pequeña, cada PGW podría tener una conexión directa con cada PCRF y cada OCS. En un operador con decenas de PGW y varios servidores de cada tipo, eso es una maraña. Diameter resuelve el problema con **agentes** (*agents*): nodos intermedios que reciben mensajes y los llevan a su destino según el dominio. La [RFC 6733](https://www.rfc-editor.org/rfc/rfc6733) define cuatro tipos: **relay** (retransmisor, pasa el mensaje según su `Destination-Realm`), **proxy** (además puede cambiarlo), **redirect** (contesta «el que buscas está en tal nodo») y **translation** (traduce, por ejemplo, a RADIUS).

En la práctica, cada operador pone en el centro de su núcleo un **DRA** (*Diameter Routing Agent*, agente de enrutamiento Diameter) que concentra las conexiones y reparte la carga, con la misma idea de los proxies por *realm* del capítulo [Proxies, realms y RadSec](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html). Los dominios del 3GPP tienen una forma fija, como `epc.mnc001.mcc001.3gppnetwork.org`.

### El roaming

Cuando una persona viaja a otro país y su teléfono se registra en una red extranjera, el MME de esa red tiene que hablar por S6a con el HSS del operador de origen, que es el único que tiene la clave de la SIM. Esos mensajes cruzan entre operadores por el **IPX** (*IP Packet Exchange*, intercambio de paquetes IP), una red privada de interconexión entre operadores que administran proveedores especializados bajo las reglas de la **GSMA** (la asociación mundial de operadores móviles). En el borde de cada operador hay un **DEA** (*Diameter Edge Agent*, agente Diameter de borde), el único punto por donde entran y salen los mensajes de otras redes.

*Diagrama: **Una visitante en roaming: S6a cruza dos operadores.** A la izquierda, la red visitada en otro país, con su antena, su MME y su DEA de borde. En el centro, la red de interconexión IPX, con un agente que enruta por dominio. A la derecha, la red de origen, con su DEA, su DRA central y su HSS. El pedido de autenticación (flechas de color) sale del MME visitado, cruza los dos DEA y el IPX y llega al HSS por el dominio de la SIM; la respuesta vuelve por el mismo camino. En rojo, dos riesgos: un mensaje falso que entra por el IPX haciéndose pasar por otro operador, y el filtro del DEA que debería detenerlo.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html#13-diagrama-4))

### Los riesgos de una red de confianza

Diameter heredó de las redes de telefonía viejas una suposición peligrosa: **dentro de la red de interconexión, todos son de confianza.** La conexión entre pares puede ir cifrada con TLS o IPsec, pero esa protección es salto por salto. Un mensaje que llega desde el IPX con un `Origin-Realm` de otro operador se cree, porque Diameter no trae una firma de punta a punta que pruebe de dónde salió.

Los investigadores y la propia GSMA documentaron lo que puede hacer quien consigue acceso a esa red: pedir la ubicación de un abonado ajeno, mandar un `Cancel-Location` falso que deja a un teléfono sin servicio o bajar un perfil para cometer fraude. Son los problemas que tuvo antes la señalización de la telefonía, **SS7** (*Signalling System No. 7*, sistema de señalización número 7).

La defensa es la de cualquier frontera: el DEA filtra según la interfaz y el sentido (un operador visitado puede pedir vectores, no cambiar perfiles), comprueba que el dominio de origen coincida con la conexión y anota todo; el mercado ofrece cortafuegos de señalización para eso. La lección vale también para RADIUS: una red privada no es una red segura.

## 5G: funciones que se llaman por HTTP/2, y lo que sigue usando Diameter

El núcleo 5G, que el 3GPP describe en la norma TS 23.501, cambió la forma de conversar. En lugar de interfaces punto a punto con Diameter, usa una **arquitectura basada en servicios** (*Service-Based Architecture*, SBA): cada función de red ofrece un conjunto de servicios por **HTTP/2**, la versión del protocolo de la web que permite muchos pedidos a la vez por la misma conexión, con datos en **JSON** (*JavaScript Object Notation*, notación de objetos de JavaScript). Las funciones se encuentran preguntando a un directorio, la **NRF** (*Network Repository Function*, función de repositorio de red).

Las piezas del AAA cambian de nombre y de idioma, pero no de papel:

| Papel | 4G (Diameter) | 5G (servicios sobre HTTP/2) |
|---|---|---|
| Controlar la puerta | MME | **AMF** (*Access and Mobility Management Function*, función de gestión del acceso y la movilidad) |
| Autenticar y guardar el perfil | HSS, por S6a | **AUSF** (*Authentication Server Function*, función de servidor de autenticación) y **UDM** (*Unified Data Management*, gestión unificada de datos) |
| Decidir las políticas | PCRF, por Gx | **PCF** (*Policy Control Function*, función de control de políticas) |
| Cobrar en línea | OCS, por Gy | **CHF** (*Charging Function*, función de cobro), con el servicio `Nchf` |
| Proteger la frontera con otros operadores | DEA | **SEPP** (*Security Edge Protection Proxy*, proxy de protección del borde) |

El SEPP es la corrección de lo que falló en el roaming de 4G: entre dos SEPP los mensajes van protegidos de punta a punta y el SEPP de llegada comprueba que vengan de quien dicen venir.

Diameter no desapareció. Muchas redes 5G arrancaron **no autónomas** (*Non-Standalone*, NSA): radio 5G con el núcleo 4G y todo su Diameter. El roaming con redes 4G sigue pasando por S6a, la voz sobre 4G y su plataforma, el **IMS** (*IP Multimedia Subsystem*, subsistema multimedia IP), usan Diameter, y las redes conviven años con funciones que hablan los dos idiomas.

## RADIUS en la red móvil: el APN privado de la empresa

Hay un rincón de la red móvil donde RADIUS sigue en su elemento, y es justo donde se cruza con el AAA corporativo de este curso. Una empresa puede contratar un **APN privado** (*Access Point Name*, nombre del punto de acceso): una red de datos móvil propia, a la que solo entran sus líneas, que en lugar de salir a Internet llega a la red de la empresa.

Cuando una de esas líneas abre una sesión, el PGW puede actuar como **cliente RADIUS** y preguntarle al servidor de la empresa por la interfaz **SGi** (norma 3GPP TS 29.061): un Access-Request con el número de la línea, el IMSI y, si los hay, un usuario y una clave. El servidor contesta Access-Accept (a veces con la dirección IP de la línea) o Access-Reject, y después recibe la contabilidad. Para él, el PGW es un equipo de red más.

Fibra Ejemplo lo va a usar para sus propios técnicos. Las tabletas de Jorge, Marta y Raúl llevan una SIM de la propia operadora con un APN privado, `campo.fibraejemplo.example`; cuando una tableta se conecta, el PGW del operador anfitrión le pregunta a `aaa-1`, el mismo servidor de la sede y la VPN, si esa línea sigue habilitada. Si una tableta se pierde, Irene la da de baja en un solo lugar y deja de entrar por el móvil, por la VPN y por el Wi-Fi a la vez.

## Fibra Ejemplo como operador móvil virtual

Fibra Ejemplo no va a construir antenas: será un **OMV** (operador móvil virtual; en inglés *MVNO*, *Mobile Virtual Network Operator*), una empresa que vende líneas con su marca sobre la red de otro, el **operador anfitrión** (*host operator*). Entre «revender con otra marca» y «tener todo menos las antenas» hay un abanico, y lo que se elige define qué parte del AAA queda en cada lado:

- **OMV liviano** (*light MVNO*): el anfitrión pone todo, SIM, HSS, PCRF y OCS incluidos; el OMV, la marca, la venta y la atención.
- **OMV con cobro propio**: el saldo lo lleva un OCS del OMV, conectado por Gy al PGW del anfitrión, que pone lo demás.
- **OMV completo** (*full MVNO*): su propio código de red, SIM, HSS, PCRF y OCS; del anfitrión, la radio y a veces el PGW.

Fernando y Silvana, la arquitecta de sistemas, eligen el camino del medio para empezar: SIM y HSS del anfitrión, y un OCS propio para tener libertad comercial en el prepago. Así, el AAA del móvil de Fibra Ejemplo queda repartido así:

| Pieza | Quién la pone | Protocolo con el otro lado |
|---|---|---|
| Radio, MME, SGW y PGW | Operador anfitrión | — |
| SIM y HSS (autenticar la línea) | Operador anfitrión | — |
| PCRF (velocidad y reglas) | Operador anfitrión, con los planes que le pasa Fibra Ejemplo | — |
| OCS (saldo prepago y bolsas) | Fibra Ejemplo, `ocs-1` y `ocs-2` | Diameter Gy, desde el PGW del anfitrión |
| RADIUS del APN privado de los técnicos | Fibra Ejemplo, `aaa-1` y `aaa-2` | RADIUS por SGi |
| Facturación, venta y atención | Fibra Ejemplo | Registros de consumo que entrega el anfitrión |

Irene se queda con dos tareas nuevas: que `ocs-1` y `ocs-2` acepten conexiones Diameter solo desde los nodos del anfitrión, por TLS y a través de su propio agente de borde, y que la decisión de qué pasa si los dos OCS se caen (`Credit-Control-Failure-Handling`) se escriba con el área comercial antes del lanzamiento, no la noche del problema.

Compara los dos protocolos haciendo el mismo trabajo.

> **Laboratorio interactivo: RADIUS frente a Diameter**
>
> Manda el mismo trabajo (autenticar una sesión, contar su consumo y cambiarle las reglas a mitad de camino) por RADIUS y por Diameter, lado a lado. Cuenta los mensajes y las conexiones. Después haz caer el servidor principal en el segundo que elijas y mira cuánto tarda cada protocolo en darse cuenta, cuántos pedidos quedan esperando y por dónde sigue el trabajo.
>
> Simplificado: RADIUS descubre la caída cuando un pedido agota sus intentos y marca el servidor como caído 60 s; después vuelve a probar con un pedido real. Diameter, en silencio, manda un DWR tras Tw sin tráfico y cambia de par si pasa otro Tw sin respuesta (RFC 3539); los pedidos pendientes se reenvían al otro par con la bandera T. Además, cada aplicación tiene su propio temporizador (en Gy, Tx, de 10 s) que puede mandar un pedido al otro par antes de que la vigilancia termine.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html#13-lab-2

> **Un caso real.** Un operador móvil virtual de la región lanzó su prepago con un OCS propio, conectado por Gy a la red del operador anfitrión. En la configuración inicial, el `Credit-Control-Failure-Handling` quedó en `CONTINUE`, puesto «para no molestar a los clientes» durante las pruebas. Meses después, una actualización dejó al OCS mudo una noche: los PGW esperaron sus diez segundos y siguieron dejando navegar a todos sin descontar nada. Fue una noche de datos regalados a toda la base prepago. El operador cambió la regla a `RETRY_AND_TERMINATE` con un segundo OCS en otro sitio, y agregó una alarma por sesiones abiertas sin pedidos de cuota.

> **En la práctica.** Cuando un cliente prepago dice «tengo saldo y no navego», el problema puede estar en tres lugares, y cada uno deja una huella distinta. Si el OCS registró un `4012` (crédito agotado) para esa línea, el saldo que ve el cliente no es el que ve el OCS: una recarga que no llegó o una bolsa vencida. Si el OCS no tiene ni un pedido de esa línea, el problema está antes: la sesión no se abrió, y es un asunto de cobertura, del perfil en el HSS o del APN. Y si el OCS entregó cuota pero el cliente navega lento, es una regla de velocidad del PCRF, no del saldo.

La idea con la que cierra este capítulo: **la red móvil nunca se apaga, así que su AAA tampoco: pares que se vigilan sin parar, mensajes en las dos direcciones y un saldo que se descuenta en cuotas mientras el cliente navega.**

### Pruébate

- **¿Qué tres diferencias de diseño separan a Diameter de RADIUS?**
  Respuesta: Conexiones permanentes entre pares sobre TCP o SCTP (no UDP suelto); cualquiera de los dos habla primero por la misma conexión (en RADIUS, el CoA va por otro puerto), y los pares se vigilan con DWR/DWA.
- **¿Para qué sirven CER/CEA y DWR/DWA?**
  Respuesta: CER/CEA es la presentación al abrir la conexión: cada par dice quién es y qué aplicaciones atiende. DWR/DWA es la vigilancia: si la línea pasa un rato sin tráfico, un par pregunta si el otro sigue ahí, y si no contesta, da la conexión por caída.
- **En S6a, ¿el HSS le manda al MME la clave secreta de la SIM?**
  Respuesta: No. Le manda vectores de autenticación ya calculados: un desafío, la respuesta esperada, la prueba de que la red es legítima y las claves de cifrado. La clave secreta nunca sale del HSS.
- **Un cliente prepago tiene 120 MB y el OCS entrega cuotas de 50 MB. ¿Cuántos CCR manda el PGW si el cliente gasta todo y después cierra la sesión?**
  Respuesta: Cuatro: un CCR-I (recibe 50), un CCR-U (informa 50, recibe 50), otro CCR-U (informa 50, recibe los últimos 20 con Final-Unit-Indication) y un CCR-T al cerrar (informa los 20).
- **¿Qué mensaje de Gx equivale al CoA de RADIUS, y en qué se diferencia su forma?**
  Respuesta: El RAR (Re-Auth-Request) que manda el PCRF al PGW con las reglas nuevas. En RADIUS el servidor se vuelve cliente y escribe al equipo por otro puerto (3799); en Diameter el PCRF usa la misma conexión de siempre.
- **¿Por qué el núcleo 5G no reemplazó del todo a Diameter?**
  Respuesta: Porque muchas redes 5G son no autónomas y usan el núcleo 4G, el roaming con redes 4G sigue pasando por S6a, el IMS de la voz usa Diameter y las redes conviven durante años con funciones que hablan los dos idiomas.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué son los flujos (*streams*) de SCTP y qué problema de bloqueo de TCP evitan?
   Pista: busca «SCTP streams head-of-line blocking [RFC 9260](https://www.rfc-editor.org/rfc/rfc9260)».
2. ¿Cómo calcula una SIM su respuesta en la autenticación AKA y qué son los algoritmos Milenage?
   Pista: busca «3GPP Milenage AKA».
3. ¿Qué son el MCC y el MNC, y cómo se arma con ellos el IMSI de una SIM?
   Pista: busca «estructura del IMSI MCC MNC MSIN».
4. ¿Qué es el *zero rating* y qué discusión de neutralidad de red generó?
   Pista: busca «zero rating neutralidad de red».
5. ¿Qué es un CDR y cómo se usa en la facturación diferida del postpago, frente al cobro en línea del prepago?
   Pista: busca «offline charging CDR Rf Ga».

### Para saber más

- [RFC 6733: Diameter Base Protocol (inglés)](https://www.rfc-editor.org/rfc/rfc6733) · norma
- [RFC 8506: Diameter Credit-Control Application (inglés)](https://www.rfc-editor.org/rfc/rfc8506) · norma
- [3GPP TS 29.272: interfaces S6a y S6d con el HSS (inglés)](https://www.3gpp.org/DynaReport/29272.htm) · norma
- [3GPP TS 29.212: control de políticas por Gx (inglés)](https://www.3gpp.org/DynaReport/29212.htm) · norma
- [3GPP TS 23.501: arquitectura del sistema 5G (inglés)](https://www.3gpp.org/DynaReport/23501.htm) · norma
- [La red móvil: 4G y 5G por dentro, capítulo 24 de Cómo funciona un telco](https://aaramirez.github.io/telco/24-la-red-movil.html) · lectura
