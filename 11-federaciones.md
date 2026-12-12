---
titulo: "Federaciones: eduroam y OpenRoaming"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
posicion: "Capítulo 11 de 16"
url: https://aaramirez.github.io/radius-y-aaa/11-federaciones.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
---

# Federaciones: eduroam y OpenRoaming

*Una estudiante llega a una universidad de otro país, abre la laptop y está conectada sin pedirle nada a nadie. Un cliente de Fibra Ejemplo pasa por un aeropuerto lejano y su teléfono entra solo al Wi-Fi. Detrás de los dos hay una federación: miles de organizaciones que no comparten contraseñas, solo una cadena de proxies RADIUS y unas reglas comunes.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/11-federaciones.html.

Es un lunes de marzo. Una estudiante de `universidad.example`, una universidad ficticia de la federación, llega de intercambio a otra universidad en otro país. En la puerta de la biblioteca abre su laptop y ve la red `eduroam`. No tiene usuario en esa universidad, nadie le dio una contraseña de invitada, y aun así en tres segundos está conectada, con la misma identidad y la misma contraseña que usa en su casa. La universidad que la recibe nunca vio esa contraseña.

El mismo día, en una plaza de la ciudad, el teléfono de un turista se conecta solo al Wi-Fi público que acaba de instalar Fibra Ejemplo, sin portal, sin formulario y sin que el turista toque nada. Fibra Ejemplo no lo conoce: el teléfono traía un perfil de su propio operador, al otro lado del mundo.

Los dos casos usan lo que vimos en los capítulos anteriores, puesto a escala mundial: el *realm* y los proxies del [capítulo 7](https://aaramirez.github.io/radius-y-aaa/07-proxies-realms-y-radsec.html), el sobre EAP del [capítulo 8](https://aaramirez.github.io/radius-y-aaa/08-eap.html) y los túneles del [capítulo 9](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html). Este capítulo cuenta cómo se organizan miles de organizaciones para que eso funcione.

> **Imagínalo así.** Piensa en un pasaporte. Cuando llegas a un aeropuerto extranjero, el agente de migración no tiene tu ficha ni sabe quién eres; tampoco la necesita. Mira el pasaporte, comprueba que lo emitió un país en el que confía y, si hace falta, consulta con ese país. El que da fe de ti es tu país, no el aeropuerto. Y el aeropuerto anota que entraste, con un número de documento que solo tu país sabe a quién corresponde. En una federación de Wi-Fi, tu institución o tu operador es tu país, el lugar que visitas es el aeropuerto y la cadena de proxies es la consulta entre los dos.

## eduroam: universidades de todo el mundo y una jerarquía de proxies

**eduroam** (*education roaming*, itinerancia para la educación) nació en 2002 en la comunidad europea de redes académicas, a partir de una propuesta de Klaas Wierenga, de la red académica neerlandesa. La idea era simple: si cada universidad ya tenía un servidor RADIUS para sus estudiantes, bastaba con conectarlos entre sí para que cualquiera pudiera usar el Wi-Fi de cualquier otra. Hoy eduroam está disponible en más de cien países y territorios, en universidades, centros de investigación, bibliotecas y hasta en estaciones de tren y aeropuertos. Su arquitectura está descrita en la **[RFC 7593](https://www.rfc-editor.org/rfc/rfc7593)** (2015).

eduroam funciona con tres niveles de servidores RADIUS, organizados como el sistema de nombres de dominio:

- **El servidor de cada institución.** Autentica a sus propios usuarios y reenvía hacia arriba los pedidos de dominios ajenos. Es el servidor de `universidad.example` o, si Fibra Ejemplo fuera parte, el suyo.
- **El servidor nacional.** Cada país tiene un **operador de itinerancia nacional** (*National Roaming Operator*, NRO), casi siempre la red académica del país, con servidores que conocen a todas las instituciones de ese país por su dominio.
- **El nivel superior** (*top-level*): servidores repartidos en tres continentes que conocen a todos los servidores nacionales por la terminación del dominio (`.nl`, `.uk`, `.edu`…) y se pasan entre ellos los pedidos intercontinentales.

Cuando la estudiante abre su laptop en la biblioteca, el punto de acceso le pregunta a la universidad que la recibe. Esa universidad no conoce el dominio `universidad.example`, así que lo manda a su servidor nacional; el nacional tampoco lo conoce y lo sube al nivel superior; el nivel superior sabe a qué país pertenece y lo baja al nacional de ese país, que lo entrega al servidor de `universidad.example`. La respuesta vuelve por el mismo camino, salto por salto, como en el capítulo 7.

*Diagrama: **La jerarquía de eduroam.** Tres niveles de servidores RADIUS en forma de árbol. Abajo, las instituciones de dos países: a la izquierda, la universidad que visita la estudiante; a la derecha, `universidad.example`, su universidad. En el medio, el servidor nacional de cada país. Arriba, el nivel superior, con servidores en tres continentes unidos entre sí. Una línea naranja marca el viaje del pedido de la estudiante: del punto de acceso de la biblioteca a la institución visitada, de ahí al nacional, al nivel superior, al nacional del otro país y a su universidad; y una línea verde, la respuesta que vuelve por el mismo camino.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/11-federaciones.html#11-diagrama-1))

Lo notable es lo que **no** pasa: la universidad visitada no recibe una lista de estudiantes de otras universidades, no guarda contraseñas ajenas y no tiene que firmar un acuerdo con cada una. Solo firma uno, con su red nacional, y acepta las reglas comunes de eduroam: anunciar la red con el nombre `eduroam`, usar WPA2 o WPA3-Enterprise y no cobrar el acceso.

*Diagrama: **Un pedido de eduroam, salto por salto.** Cinco participantes: la laptop de la estudiante, el punto de acceso de la biblioteca, el servidor de la universidad visitada, la cadena de proxies (nacional, nivel superior y nacional del otro país, dibujados como uno) y el servidor de `universidad.example`; el tiempo corre hacia abajo. ① La laptop manda su identidad externa `anonymous@universidad.example`. ② El punto de acceso arma el Access-Request y el servidor visitado le agrega `Operator-Name`. ③ El pedido sube y baja por la cadena hasta la casa de la estudiante. ④ Las rondas de EAP-TTLS viajan de punta a punta: el túnel termina en `universidad.example` y ningún proxy lo abre. ⑤ El Access-Accept vuelve con la clave para el punto de acceso y un `Chargeable-User-Identity` opaco. ⑥ El servidor visitado elige la VLAN de invitados de eduroam y el punto de acceso abre la puerta. A la derecha, cuántos saltos hace cada ronda.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/11-federaciones.html#11-diagrama-2))

## Lo que viaja y lo que no

En una federación, cada salto es una organización distinta. Por eso importa mucho qué datos viajan y quién puede verlos.

**La identidad externa es anónima.** La laptop manda `anonymous@universidad.example`: la parte después de la arroba es la que necesitan los proxies para saber adónde mandar el pedido, y la parte de antes no le importa a nadie en el camino. La identidad verdadera y la contraseña van **dentro del túnel** de PEAP o EAP-TTLS, o no existen, si el método es EAP-TLS. El túnel termina en el servidor de la casa del usuario: ni la universidad visitada ni los servidores nacionales lo pueden abrir.

**Chargeable-User-Identity** ([RFC 4372](https://www.rfc-editor.org/rfc/rfc4372), atributo 89, identidad del usuario a quien se cobra). Sin conocer al usuario, el lugar visitado a veces necesita reconocerlo: para contar cuántas personas distintas usaron su red, para limitar a quien abusa o para responder ante una denuncia. La solución es un **seudónimo**: el punto de acceso pide uno mandando el atributo con un solo byte nulo, y el servidor de la casa contesta, en el Access-Accept, con un valor opaco que es siempre el mismo para esa persona en ese lugar, pero que no revela quién es. Si hace falta saber quién estuvo detrás de un seudónimo, el lugar visitado se lo pregunta a la institución de la casa, la única que puede deshacerlo.

**Operator-Name** ([RFC 5580](https://www.rfc-editor.org/rfc/rfc5580), atributo 126, nombre del operador). Es el viaje inverso: el servidor de la casa quiere saber **dónde** está su usuario, por estadística, por seguridad o por un acuerdo de cobro. El lugar visitado se identifica con un atributo que empieza con un número que dice qué tipo de nombre sigue: `1` para un dominio, como `1fibraejemplo.example`. La misma RFC define atributos para la ubicación del lugar, que en eduroam son opcionales.

**La VLAN la decide el lugar visitado.** El servidor de la casa no conoce la red del lugar, así que no tiene sentido que mande una VLAN. El lugar visitado pone a los visitantes de eduroam en su propia red de invitados, con salida a Internet y sin acceso a sus sistemas internos. Si un Access-Accept ajeno trae una VLAN, el servidor visitado la ignora.

> **Un caso real.** Un operador FTTH de la región montó el Wi-Fi de un congreso universitario y, para facilitar las cosas, configuró su servidor RADIUS para aceptar cualquier `Access-Accept` que viniera de la federación tal cual, con todos sus atributos. Una universidad mandaba en sus respuestas una VLAN de su propia red interna, pensada para sus edificios. En el congreso, ese número de VLAN era el de la red de administración de los puntos de acceso, y los estudiantes de esa universidad terminaron en ella. Nadie hizo daño, pero la lección quedó: en una federación, el servidor del lugar visitado **filtra** las respuestas que vienen de afuera y se queda solo con lo que le corresponde decidir a la casa del usuario: sí o no, la clave y el seudónimo.

## OpenRoaming: la federación de la Wireless Broadband Alliance

eduroam resolvió el problema para la educación. Faltaba el resto: cafés, aeropuertos, centros comerciales, estadios, plazas públicas y operadores de telecomunicaciones, donde el Wi-Fi público suele ser un portal con formulario, una contraseña en un cartel o directamente nada. **OpenRoaming** es la respuesta de la **Wireless Broadband Alliance** (WBA), la asociación de operadores y fabricantes de Wi-Fi, que lo lanzó en 2020 a partir de un proyecto que había empezado Cisco el año anterior.

OpenRoaming reparte los papeles en dos:

- El **proveedor de la red de acceso** (*Access Network Provider*, ANP): el que tiene el Wi-Fi. Un aeropuerto, una cadena de cafés, una ciudad o un operador como Fibra Ejemplo con sus plazas.
- El **proveedor de identidad** (*Identity Provider*, IdP): el que conoce a la persona. Un operador móvil o de banda ancha, un fabricante de teléfonos, una empresa con sus empleados, o una institución de eduroam que se sumó.

A diferencia de eduroam, OpenRoaming no usa una jerarquía de proxies por país. Usa tres piezas que vienen de los capítulos anteriores y de la sección siguiente: **Passpoint**, para que el teléfono sepa si un punto de acceso lo acepta antes de conectarse; **RadSec** (RADIUS sobre TLS, capítulo 7), para que los servidores de un ANP y de un IdP que nunca se vieron hablen de forma segura por Internet; y una **PKI propia de la WBA**: cada miembro tiene un certificado emitido por esa infraestructura, y es lo que le permite al ANP confiar en un IdP que acaba de encontrar.

Las reglas de OpenRoaming piden más que las de eduroam en un punto: la privacidad. La identidad externa tiene que ser anónima cuando el método lo permite, el ANP **debe** pedir `Chargeable-User-Identity` en todos sus pedidos y debe identificarse con `Operator-Name`, con un tipo de nombre propio de la WBA. Y hay una distinción económica que se anuncia en el propio punto de acceso: el número de consorcio `5A-03-BA` significa «acceso sin cobro al proveedor de identidad», y `BA-A2-D0`, «acceso con acuerdo de pago». El resto del número codifica políticas, como el nivel de calidad o qué tipo de identidades se aceptan.

## Passpoint (Hotspot 2.0): el teléfono pregunta antes de conectarse

En eduroam, el teléfono reconoce la red por el nombre: `eduroam`. Con OpenRoaming eso no alcanza: cada lugar quiere su propio nombre de red (`Aeropuerto-WiFi`, `FibraEjemplo-Plaza`) y el teléfono no puede probar uno por uno todos los que ve. **Passpoint**, la certificación de la Wi-Fi Alliance conocida también como **Hotspot 2.0**, resuelve eso desde 2012 con una norma del IEEE, la **802.11u**, que permite **preguntarle al punto de acceso antes de asociarse**.

Funciona en tres pasos:

1. **El anuncio.** El punto de acceso pone en sus balizas un elemento que dice «soy Passpoint» y hasta tres **identificadores de consorcio** (*Roaming Consortium Organization Identifier*, RCOI), números que representan a una federación o a un grupo de proveedores: `5A-03-BA-00-00` para OpenRoaming sin cobro, `00-1B-C5-04-60` para eduroam.
2. **La pregunta.** Si al teléfono no le alcanza con eso, usa **ANQP** (*Access Network Query Protocol*, protocolo de consulta de la red de acceso), que viaja en tramas de gestión antes de la asociación, para preguntar: ¿qué dominios aceptas (la lista de **NAI realms**, con el método EAP de cada uno)?, ¿qué consorcios?, ¿qué redes móviles (sus códigos de país y de operador)?, ¿de quién es esta red (la lista de dominios del operador)?
3. **La decisión.** El teléfono compara las respuestas con su **perfil Passpoint**, que le instaló su proveedor de identidad: su dominio de casa, los consorcios a los que pertenece, su credencial (certificado, usuario y contraseña, o la SIM) y la CA del servidor. Si hay coincidencia, se conecta solo, sin preguntarle nada a la persona. Si el dominio del operador de la red coincide con el de su casa, sabe que está en casa y no de visita, y lo prefiere.

*Diagrama: **Passpoint: preguntar antes de conectarse.** Tres participantes: el teléfono de un cliente de Fibra Ejemplo con su perfil Passpoint, el punto de acceso de una plaza y, a la derecha, el servidor RADIUS del lugar; el tiempo corre hacia abajo. ① La baliza anuncia Passpoint y los consorcios `5A-03-BA-00-00` y `00-1B-C5-04-60`. ② El teléfono pregunta por ANQP qué dominios y redes móviles acepta el punto de acceso. ③ La respuesta trae la lista de dominios, entre ellos `fibraejemplo.example`, y la lista de dominios del operador. ④ El teléfono compara con su perfil y decide: es su casa. ⑤ Se asocia y empieza EAP como en el capítulo 10, sin que la persona haga nada. Las flechas verdes son tramas 802.11 antes de la asociación; la rosada, EAP y RADIUS.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/11-federaciones.html#11-diagrama-3))

Passpoint exige WPA2 o WPA3-Enterprise: no hay Passpoint con contraseña compartida ni con red abierta. Esa es una ventaja que casi nadie nota: el Wi-Fi público con Passpoint **está cifrado**, con una clave distinta por persona, mientras que la red abierta con portal de un café no lo está.

Configura un punto de acceso y mira qué teléfonos se conectan solos.

> **Laboratorio interactivo: ¿Me aceptan aquí?**
>
> Configura lo que anuncia un punto de acceso Passpoint de una plaza de Fibra Ejemplo: los consorcios, los dominios que acepta, las redes móviles y los dominios del operador. Mira cuáles de cinco teléfonos se conectan solos, cuáles se sienten en casa, cuáles de visita y cuáles no se conectan, y por qué.
>
> Simplificado: un teléfono real también mira la señal, las preferencias de su perfil y si la red está saturada. Los números de consorcio son los públicos de OpenRoaming y eduroam; los dominios y la red móvil 001-01 (la de pruebas) son de ejemplo.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/11-federaciones.html#11-lab-1

## RadSec y descubrimiento por DNS: cómo se encuentran miles de servidores

En la jerarquía de eduroam, cada servidor conoce solo a su padre y a sus hijos, y los secretos compartidos se configuran a mano en cada par. Funciona, pero tiene dos límites. El primero es la seguridad: RADIUS por UDP entre organizaciones, por Internet, arrastra los problemas del [capítulo 5](https://aaramirez.github.io/radius-y-aaa/05-el-secreto-compartido.html). El segundo es la escala: cada salto suma tiempo y un punto de falla, y el nivel superior ve pasar el tráfico de todo el mundo.

La salida, para eduroam y para OpenRoaming, es **RadSec** con **descubrimiento por DNS** ([RFC 7585](https://www.rfc-editor.org/rfc/rfc7585)), que el capítulo 7 explicó en detalle: el servidor del lugar visitado busca en el DNS del dominio del usuario un registro **NAPTR** que dice «para este servicio, pregunta a este nombre», luego un registro **SRV** con el servidor y el puerto (el 2083 de RadSec) y se conecta directo, por TLS, al servidor de la casa del usuario. No hay jerarquía ni secretos compartidos: hay certificados. Y para que cualquiera no pueda publicar un registro y hacerse pasar por servidor de una federación, cada federación tiene su PKI: el servidor encontrado tiene que presentar un certificado de esa PKI.

Cada federación usa su propia etiqueta en el registro NAPTR: eduroam, `x-eduroam:radius.tls`; OpenRoaming, la estándar `aaa+auth:radius.tls.tcp`. Un mismo dominio puede tener las dos, si su institución participa en ambas.

### Práctica (en la terminal): Encuentra el servidor de una federación en el DNS

En el capítulo 7 seguiste la búsqueda de un dominio de eduroam; ahora vas a ver un dominio que está en las dos federaciones. Vas a consultar, con el servicio público de DNS sobre HTTPS de Google, los registros que publica una organización real del Reino Unido que participa en eduroam y en OpenRoaming. Es una consulta de DNS, como la que hace tu navegador al abrir una página; no te conectas a ningún servidor RADIUS.

```
# Windows (PowerShell)
curl.exe -s "https://dns.google/resolve?name=jisc.ac.uk&type=NAPTR"
curl.exe -s "https://dns.google/resolve?name=_radsec._tcp.roaming.ja.net&type=SRV"
curl.exe -s "https://dns.google/resolve?name=_radsec._tcp.openroaming.eduroam.uk&type=SRV"

# macOS y Linux
curl -s "https://dns.google/resolve?name=jisc.ac.uk&type=NAPTR"
curl -s "https://dns.google/resolve?name=_radsec._tcp.roaming.ja.net&type=SRV"
curl -s "https://dns.google/resolve?name=_radsec._tcp.openroaming.eduroam.uk&type=SRV"
```

1. En la primera respuesta, busca los campos `data`: cada uno es un registro NAPTR. Anota la etiqueta del servicio y el nombre que viene después.
2. En la segunda y la tercera, anota el puerto y los nombres de los servidores.
3. Si tienes `dig` (macOS y Linux), compara con `dig NAPTR jisc.ac.uk +short`.

**Qué observar:** el dominio tiene dos registros NAPTR, uno con `x-eduroam:radius.tls` (eduroam) y otro con `aaa+auth:radius.tls.tcp` (OpenRoaming), cada uno apuntando a un nombre `_radsec._tcp…` distinto. Los SRV devuelven varios servidores, todos en el puerto **2083**, el de RadSec: un ANP que reciba un pedido de un usuario de ese dominio sabe, sin configuración previa, a qué servidores conectarse y por qué puerto. Los nombres y la cantidad de servidores pueden cambiar con el tiempo: son datos vivos de esa organización.

## Fibra Ejemplo en OpenRoaming: las plazas y sus clientes

Fibra Ejemplo tiene dos razones para entrar en OpenRoaming, una por cada papel.

**Como lugar que recibe (ANP).** Los puntos de acceso de las plazas, como `AP-PLAZA-1`, hoy muestran una red abierta con un portal donde la gente escribe su correo. El portal molesta, la red abierta no cifra y Fibra Ejemplo tiene que guardar correos que no necesita. Con OpenRoaming, los mismos puntos de acceso anuncian, además, una red Passpoint con los consorcios de OpenRoaming sin cobro y de eduroam. Los visitantes con perfil (clientes de operadores móviles, usuarios de algunos teléfonos, estudiantes de eduroam) entran solos y cifrados. El servidor RADIUS de las plazas les da una VLAN de solo Internet con un límite de ancho de banda, pide el seudónimo y se identifica con su `Operator-Name`. Fibra Ejemplo no conoce a nadie, y no lo necesita.

**Como proveedor de identidad (IdP).** Los cien mil clientes de banda ancha de Fibra Ejemplo, como Carmen Díaz en Las Acacias, podrían llevar su identidad en el teléfono. La aplicación de clientes les instala un perfil Passpoint con el dominio `fibraejemplo.example`, un certificado propio y la CA del servidor, y desde ese día su teléfono se conecta solo en cualquier lugar del mundo que anuncie OpenRoaming. Para Fibra Ejemplo es un servicio que suma al plan de casa; el costo es operar un servidor de identidad con RadSec, un certificado de la PKI de la WBA y las reglas de privacidad de la federación.

Las dos cosas tienen consecuencias para el sistema AAA de Irene. Los pedidos de las plazas no son de la sede: van a servidores separados de `aaa-1`, o al menos a una política aparte, para que un pico de visitantes en un festival no afecte el Wi-Fi de los empleados. Las respuestas que vienen de afuera se filtran, como en el caso real de arriba. Y el registro de contabilidad guarda el seudónimo, no la identidad, durante el plazo que pida la ley.

*Diagrama: **Fibra Ejemplo en los dos papeles de OpenRoaming.** A la izquierda, la plaza: el punto de acceso `AP-PLAZA-1`, que anuncia Passpoint con los consorcios de OpenRoaming y eduroam, y el servidor RADIUS de las plazas. Arriba en el centro, el DNS, que el servidor consulta para encontrar el servidor de la casa de cada visitante (NAPTR y SRV). Al centro, Internet, con las conexiones RadSec (TLS por el puerto 2083) y la PKI de la WBA que firma los certificados de todos. A la derecha, dos proveedores de identidad: un operador móvil de otro país, al que pertenece el turista, y el propio servidor de identidad de Fibra Ejemplo, al que llegan los pedidos de sus clientes cuando están de viaje. Abajo, en gris, `aaa-1` y `aaa-2` de la sede, separados del tráfico de las plazas.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/11-federaciones.html#11-diagrama-4))

Recorre el camino de distintas personas en distintos lugares.

> **Laboratorio interactivo: Viaja con tu identidad**
>
> Elige una persona (una estudiante de eduroam, un turista con perfil de su operador móvil, Carmen Díaz con el perfil de Fibra Ejemplo) y un lugar (una universidad de otro país, una plaza de Fibra Ejemplo, un aeropuerto lejano). Avanza salto por salto y mira qué servidor recibe el pedido, qué ve en cada salto y cómo vuelve la respuesta, con su seudónimo.
>
> Los lugares, las instituciones y los operadores son de ejemplo. Los números de los seudónimos (CUI) son inventados: cada lugar recibe uno distinto para la misma persona.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/11-federaciones.html#11-lab-2

### Práctica (en la terminal): Una federación en tu computadora

Vas a usar el proyecto de ejemplo del curso (`aaa-ejemplo`, con su entorno de Python instalado como dice su `README.md`). Su solución del capítulo levanta, dentro del mismo programa y en `127.0.0.1`, el proxy de la plaza, un proxy de federación, `aaa-1` y el servidor de `universidad.example`, y manda pedidos como si vinieran de `AP-PLAZA-1`. Los secretos y contraseñas son de laboratorio. En la carpeta `aaa-ejemplo`, con el entorno activado:

```
python -m cap11.solucion
```

1. Sigue el pedido de la estudiante de `universidad.example`: anota por qué proxies pasa.
2. Compara con el pedido de una persona de Fibra Ejemplo en la misma plaza.
3. Mira el pedido de un dominio que nadie reclama y dónde se rechaza.
4. Al final, lee qué vio el servidor de la universidad.

**Qué observar:** el pedido de la estudiante sale del proxy de la plaza hacia el proxy de la federación y de ahí a su universidad, y la respuesta vuelve por el mismo camino: el servidor de la universidad lo recibe con `Operator-Name = 1fibraejemplo.example` y dos `Proxy-State`, uno por cada proxy. La respuesta trae un `Chargeable-User-Identity` que es el mismo en cada visita y no dice quién es. La persona de Fibra Ejemplo se queda en casa, en `aaa-1`, y el dominio desconocido se rechaza en el proxy de la federación, sin molestar a nadie más. El ejemplo usa RADIUS con secretos y contraseñas simples, como la jerarquía clásica; en una federación real los pedidos llevan EAP y viajan por RadSec.

## La red móvil también autentica por Wi-Fi: EAP-SIM y EAP-AKA

Hay un proveedor de identidad que ya tiene una credencial en cada teléfono, sin instalar nada: el operador móvil, con la **SIM**. La tarjeta SIM (*Subscriber Identity Module*, módulo de identidad del suscriptor) guarda una clave secreta que comparte con el operador y que nunca sale de ella. La red móvil la usa para autenticar al teléfono cada vez que se conecta a una antena. Tres métodos EAP llevan esa misma autenticación al Wi-Fi:

- **EAP-SIM** ([RFC 4186](https://www.rfc-editor.org/rfc/rfc4186), tipo 18): usa el mecanismo de la red 2G. Hoy es de compatibilidad.
- **EAP-AKA** ([RFC 4187](https://www.rfc-editor.org/rfc/rfc4187), tipo 23): usa la **AKA** (*Authentication and Key Agreement*, autenticación y acuerdo de claves) de 3G y 4G, en la que el teléfono también comprueba que la red es la de su operador.
- **EAP-AKA'** (EAP-AKA prima; [RFC 5448](https://www.rfc-editor.org/rfc/rfc5448), actualizada por la [RFC 9048](https://www.rfc-editor.org/rfc/rfc9048); tipo 50): la versión mejorada que usan 4G y 5G.

La identidad tiene una forma fija que los proxies saben enrutar: un número derivado de la SIM y un dominio que dice a qué operador pertenece, como `…@wlan.mnc001.mcc001.3gppnetwork.org`, donde los números son el código de país (MCC) y el de operador (MNC). Como ese número identifica a la persona, los métodos usan **seudónimos** que cambian en cada autenticación, para que un espía en el aire no pueda seguir a nadie.

El camino del pedido es el de siempre: el punto de acceso pregunta por RADIUS, el pedido llega por proxies (o por OpenRoaming) al servidor AAA del operador móvil, y ese servidor consulta la base de suscriptores de la red móvil con **Diameter**, el protocolo de la red móvil que es tema del [capítulo 13](https://aaramirez.github.io/radius-y-aaa/13-diameter-en-movil.html). Para Fibra Ejemplo, que va a vender telefonía móvil sobre la red de otro operador, esto abre una puerta interesante: sus futuros clientes móviles podrían entrar solos al Wi-Fi de las plazas con su SIM, y su tráfico se descargaría de la red móvil.

*Diagrama: **De la SIM al Wi-Fi.** De izquierda a derecha: el teléfono con su SIM; el punto de acceso de una plaza, con el que habla EAP-AKA' sobre la red local; el servidor RADIUS de las plazas, que mira el dominio `wlan.mnc….mcc….3gppnetwork.org` y reenvía; el servidor AAA del operador móvil, que recibe por RADIUS; y la base de suscriptores de la red móvil, a la que el servidor AAA le pide los vectores de autenticación por Diameter. Las flechas rosadas son RADIUS; la violeta, Diameter (capítulo 13). Abajo, lo que viaja en el aire: un seudónimo, no el número de la SIM.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/11-federaciones.html#11-diagrama-5))

> **En la práctica.** Cuando alguien de una universidad visitante dice «eduroam no me conecta aquí», la mayoría de las veces el problema no está en el lugar que lo recibe, sino en la configuración de su equipo o en su casa: una identidad sin dominio (`maria` en vez de `maria@universidad.example`), que ningún proxy sabe adónde mandar; un perfil configurado a mano sin la CA de su institución; o una contraseña vencida, que solo su institución puede ver. Por eso eduroam recomienda configurar los equipos con el instalador oficial (eduroam CAT, `cat.eduroam.org`), que pone el dominio, el método y la validación del servidor correctos. En el servidor del lugar visitado, el registro muestra si el pedido salió hacia la federación y qué volvió; con eso alcanza para saber de qué lado está el problema.

La idea que cierra este capítulo: **en una federación nadie guarda las claves de todos. Cada organización autentica a los suyos, el lugar visitado solo pregunta, y la cadena de proxies o el DNS llevan el pedido a casa y la respuesta de vuelta.**

### Pruébate

- **¿Cuáles son los tres niveles de servidores de eduroam?**
  Respuesta: El servidor de cada institución, el servidor nacional de cada país y el nivel superior, con servidores en tres continentes que conectan los nacionales entre sí.
- **¿Por qué la identidad externa puede ser `anonymous@universidad.example` y aun así llegar a destino?**
  Respuesta: Porque los proxies solo necesitan el dominio (lo que va después de la arroba) para saber adónde mandar el pedido; la identidad verdadera viaja dentro del túnel, que termina en el servidor de la casa.
- **¿Para qué sirve `Chargeable-User-Identity`?**
  Respuesta: Para que el lugar visitado reconozca a un mismo usuario con un seudónimo estable sin saber quién es; solo la institución de la casa puede asociarlo a una persona.
- **¿Quién decide la VLAN de un visitante en una federación y por qué?**
  Respuesta: El lugar visitado, porque es el único que conoce su red; si la respuesta de afuera trae una VLAN, la ignora.
- **¿Qué permite Passpoint que no permite reconocer la red por su nombre?**
  Respuesta: Que el teléfono pregunte al punto de acceso, antes de asociarse, qué consorcios, dominios y redes móviles acepta, y se conecte solo si coinciden con su perfil, aunque la red tenga cualquier nombre.
- **¿Qué tres piezas usa OpenRoaming para que un lugar y un proveedor de identidad que no se conocen confíen entre sí?**
  Respuesta: Passpoint en el punto de acceso, RadSec con descubrimiento por DNS entre los servidores, y certificados de la PKI de la WBA.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué son los códigos MCC y MNC y quién los asigna?
   Pista: busca «Mobile Country Code UIT-T E.212».
2. ¿Qué es GAS (*Generic Advertisement Service*) en 802.11u y por qué ANQP viaja dentro de él?
   Pista: busca «802.11u GAS ANQP».
3. ¿Qué es la «descarga de tráfico» (*Wi-Fi offload*) y por qué les interesa a los operadores móviles?
   Pista: busca «mobile data offload Wi-Fi Passpoint».
4. ¿Qué es la Online Sign-Up de Passpoint Release 2 y qué problema resuelve?
   Pista: busca «Passpoint Release 2 online sign-up».
5. ¿Qué es DNSSEC y por qué ayudaría al descubrimiento de servidores RadSec por DNS?
   Pista: busca «DNSSEC [RFC 7585](https://www.rfc-editor.org/rfc/rfc7585) RADIUS dynamic discovery».

### Para saber más

- [RFC 7593: la arquitectura de eduroam (inglés)](https://www.rfc-editor.org/rfc/rfc7593) · norma
- [Dónde hay eduroam (eduroam.org, inglés)](https://eduroam.org/where/) · referencia
- [WBA OpenRoaming Wireless Federation, borrador del IETF (inglés)](https://datatracker.ietf.org/doc/draft-tomas-openroaming/) · referencia
- [Passpoint (Wi-Fi Alliance, inglés)](https://www.wi-fi.org/discover-wi-fi/passpoint) · referencia
- [RFC 4372: Chargeable User Identity (inglés)](https://www.rfc-editor.org/rfc/rfc4372) · norma
- [RFC 5580: Operator-Name y ubicación en RADIUS y Diameter (inglés)](https://www.rfc-editor.org/rfc/rfc5580) · norma
