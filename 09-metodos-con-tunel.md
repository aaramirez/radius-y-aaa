---
titulo: "EAP-TLS, PEAP y EAP-TTLS: certificados y túneles"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
posicion: "Capítulo 09 de 16"
url: https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
---

# EAP-TLS, PEAP y EAP-TTLS: certificados y túneles

*EAP es el sobre; aquí se abren las cartas que de verdad se usan. Certificados en los dos lados, o un túnel cifrado que protege una contraseña, y el descuido de un segundo que convierte cualquier túnel en un regalo para un punto de acceso falso.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html.

Es lunes en la sede de Fibra Ejemplo. Graciela, que administra el directorio y el Wi-Fi de la sede, recibe tres mensajes antes de las nueve. El primero es de un vendedor nuevo: su laptop le pregunta si «confía en el certificado `aaa.fibraejemplo.example`» y no sabe qué contestar. El segundo es de Irene, de seguridad, dueña del sistema AAA corporativo: quiere que los equipos de la empresa entren al Wi-Fi sin contraseña, solo con su certificado. El tercero es una alerta: alguien vio en el estacionamiento una red que se llama igual que la de la sede, `FibraEjemplo-Sede`, con una señal más fuerte que la verdadera.

Los tres mensajes son el mismo tema. En el [capítulo 8](https://aaramirez.github.io/radius-y-aaa/08-eap.html) vimos que **EAP** (*Extensible Authentication Protocol*, protocolo de autenticación extensible) es un sobre: el punto de acceso lo lleva sin abrirlo y solo la laptop y el servidor AAA leen lo que va adentro. Pero el sobre no dice qué carta lleva. Este capítulo abre las cartas que se usan en las empresas: **EAP-TLS**, **PEAP**, **EAP-TTLS** y **TEAP**. Todas tienen algo en común, un túnel cifrado con **TLS** (*Transport Layer Security*, seguridad de la capa de transporte), y todas fallan del mismo modo cuando nadie comprueba con quién se abrió ese túnel.

> **Imagínalo así.** Piensa en una ventanilla de banco con vidrio blindado y un cajón para pasar papeles. Antes de pasar tus documentos por el cajón, miras el gafete del cajero: ¿es empleado del banco, con la foto y el sello correctos? Si lo es, le pasas tu documento (o tu contraseña) con tranquilidad, porque el cajón es privado. Ahora imagina a alguien que monta una ventanilla idéntica en la vereda de enfrente, con el mismo vidrio y el mismo cajón. El cajón sigue siendo privado, pero privado **con el impostor**. El vidrio no te protege; lo que te protege es mirar el gafete. En EAP, el vidrio es el túnel TLS y el gafete es el certificado del servidor.

## EAP-TLS: certificados en los dos lados

En **EAP-TLS** ([RFC 5216](https://www.rfc-editor.org/rfc/rfc5216), tipo EAP 13) no hay contraseñas. El servidor AAA tiene un **certificado** (*certificate*), un documento digital que dice «esta clave pública pertenece a `aaa.fibraejemplo.example`» firmado por una **autoridad de certificación** (*Certificate Authority*, CA) en la que la laptop confía. La laptop también tiene el suyo: «esta clave pública pertenece al equipo `LAP-0412` de Fibra Ejemplo», firmado por la misma CA o por otra que el servidor acepta. Durante el saludo TLS cada lado presenta su certificado y demuestra que tiene la **clave privada** (*private key*) que le corresponde, firmando algo con ella. Nadie dice un secreto en voz alta: cada uno prueba que posee algo que no sale nunca de su equipo.

Esa es la razón de que EAP-TLS sea el método más fuerte. Un espía no puede robar una contraseña porque no viaja ninguna, y un punto de acceso falso no consigue nada reutilizable: a lo sumo ve el certificado del cliente, que es público por diseño. Y es la razón de que sea el más trabajoso, porque **cada equipo** necesita su certificado y su clave privada, instalados, protegidos y renovados antes de vencer. Una empresa con 300 empleados, sus laptops, sus teléfonos y sus tabletas, tiene que repartir y cuidar cientos de certificados. La última sección del capítulo trata ese trabajo.

La conversación tiene cuatro momentos, que vale la pena reconocer en cualquier captura:

1. **Identidad.** El punto de acceso pregunta «¿quién eres?» con un EAP-Request/Identity, y la laptop contesta con una identidad externa, idealmente `anonymous@fibraejemplo.example`. Esa identidad solo sirve para que RADIUS sepa a qué servidor y a qué política mandar el pedido.
2. **Inicio.** El servidor contesta «hablemos EAP-TLS» con un mensaje casi vacío que lleva prendida la bandera *Start*.
3. **Saludo TLS.** La laptop manda su **ClientHello**, el servidor responde con su certificado y le pide el suyo, la laptop manda su certificado y su firma, y los dos terminan con un **Finished**. Todo eso viaja en pedazos dentro de mensajes EAP, y cada pedazo, dentro de un Access-Challenge o un Access-Request de RADIUS.
4. **Resultado.** El servidor manda un Access-Accept con EAP-Success adentro y, junto con él, la clave para el punto de acceso.

*Diagrama: **Un EAP-TLS completo, con TLS 1.2.** Tres participantes: la laptop (el suplicante), el punto de acceso y el servidor `aaa-1`; el tiempo corre hacia abajo. Entre la laptop y el punto de acceso, EAP viaja sobre la red local (flechas verdes); entre el punto de acceso y `aaa-1`, el mismo EAP va metido en RADIUS (flechas rosadas). En ① y ② se pide y se da la identidad externa; en ③ el servidor propone EAP-TLS; de ④ a ⑦ va el saludo TLS, con el certificado del servidor partido en varios pedazos que la laptop confirma uno por uno; en ⑧ el servidor cierra el saludo; en ⑨ RADIUS entrega el Access-Accept con la clave para el punto de acceso, y en ⑩ la laptop recibe el EAP-Success. A la derecha, cuántas idas y vueltas cuesta cada fase.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html#09-diagrama-1))

Los pedazos importan. Una cadena de certificados pesa entre 2 y 5 kilobytes, y un paquete RADIUS no debería pasar de unos 1.200 bytes de EAP para no fragmentarse en la red. Por eso el servidor parte su mensaje (la bandera *More fragments* dice «hay más») y espera un mensaje vacío de la laptop por cada pedazo antes de mandar el siguiente. Cada pedazo es una ida y vuelta completa por la red: un EAP-TLS con certificados grandes puede costar diez o doce idas y vueltas. Si el servidor está lejos, se nota.

### Práctica (en la terminal): Abre un EAP-TLS real en Wireshark

Vas a descargar una captura pública de la biblioteca de ejemplos de **Wireshark**, el analizador de tráfico gratuito, y a recorrer un EAP-TLS completo hecho por una laptop contra un punto de acceso. No captura nada de tu red: solo abre un archivo. Necesitas Wireshark instalado.

```
# Windows (PowerShell)
curl.exe -L -o wpa-eap-tls.pcap.gz https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/wpa-eap-tls.pcap.gz

# macOS y Linux
curl -L -o wpa-eap-tls.pcap.gz https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/wpa-eap-tls.pcap.gz
```

1. Abre el archivo con Wireshark (lee el `.gz` sin descomprimirlo) y escribe el filtro `eap`.
2. Mira la trama 4: es el EAP-Response/Identity. Anota la identidad que manda la laptop.
3. Mira las tramas 7, 9, 11 y 13: son los pedazos del servidor. Abre la capa **Extensible Authentication Protocol** y busca las banderas (*Flags*) y el largo total del mensaje TLS.
4. Cambia el filtro a `tls.handshake.type == 11` (el mensaje *Certificate*) y abre los certificados: del servidor y del cliente.

**Qué observar:** la identidad viaja en claro y es un nombre de usuario real, no `anonymous`: esta captura es de un equipo de laboratorio sin privacidad configurada. El servidor manda unos 3.600 bytes de TLS en cuatro pedazos de 1.024, cada uno con la bandera *More fragments* menos el último, y la laptop contesta cada uno con un EAP vacío. Y el certificado **del cliente** también se lee completo, con su nombre: con TLS 1.0, 1.1 o 1.2, ese certificado viaja sin cifrar. La sección siguiente explica por qué TLS 1.3 lo esconde. Al final verás el EAP-Success y, después, cuatro tramas EAPOL-Key: el saludo de cuatro pasos del [capítulo 10](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html).

## EAP-TLS con TLS 1.3: menos rondas y más privacidad

La captura de la práctica muestra los dos defectos de EAP-TLS con las versiones viejas de TLS. Cuesta muchas rondas, y el certificado del cliente viaja a la vista: quien escuche el aire de la sede puede leer el nombre de cada equipo y, si el certificado lleva el nombre de la persona, saber quién entró, a qué hora y desde qué piso.

La **[RFC 9190](https://www.rfc-editor.org/rfc/rfc9190)** (2022) define cómo usar EAP-TLS con **TLS 1.3**, la versión de 2018 que rediseñó el saludo. Los cambios que importan aquí son dos. El primero: en TLS 1.3, apenas el servidor manda su primer mensaje, los dos lados ya tienen una clave, y **todo lo que sigue va cifrado**, incluidos los certificados. El del servidor y el del cliente dejan de verse en el aire, y esa privacidad no cuesta ninguna ronda extra: con las versiones viejas, esconder el certificado del cliente exigía un segundo saludo dentro del primero, que casi nadie configuraba. El segundo: si la laptop ya se autenticó antes, puede **reanudar** (*resume*) la sesión con un billete que le dio el servidor, sin mandar certificados ni partirlos en pedazos. La reanudación ahorra muchas idas y vueltas, y se nota cada vez que alguien camina por la sede y su teléfono vuelve a conectarse.

TLS 1.3 obligó a un ajuste. En TLS 1.2, el último mensaje del servidor dejaba claro que el saludo había terminado; en TLS 1.3 el servidor puede seguir mandando cosas después, como los billetes de reanudación. Para que la laptop sepa que ya no vendrá nada más, el servidor manda un único byte, el **0x00**, cifrado dentro del túnel: es el «listo, terminé», y la laptop lo confirma con un mensaje vacío antes del EAP-Success.

La clave que deja la conversación también cambia de origen. Con TLS 1.2, los dos lados la calculan con la función de TLS a partir del secreto del saludo y la etiqueta `client EAP encryption`; con TLS 1.3, la sacan del **exportador de claves** (*key exporter*) de TLS con la etiqueta `EXPORTER_EAP_TLS_Key_Material`. En los dos casos salen 128 bytes: los primeros 64 son la **MSK** (*Master Session Key*, clave maestra de sesión), que viaja al punto de acceso, y los otros 64, la **EMSK** (*Extended MSK*, MSK extendida), que se reserva para otros usos. TLS por dentro, con sus claves efímeras y sus funciones de derivación, está en [«Criptografía»](https://aaramirez.github.io/criptografia/temario.html).

Recorre los tres casos paso a paso. Cambia de versión y mira qué se ve en el aire y cuántos mensajes cuesta.

> **Laboratorio interactivo: EAP-TLS paso a paso**
>
> Elige TLS 1.2, TLS 1.3 o una reanudación con TLS 1.3 y avanza mensaje por mensaje, del EAP-Request/Identity al Access-Accept. En cada paso mira quién habla, qué lleva el mensaje, qué puede leer el punto de acceso y qué puede leer alguien que escucha el aire. Fíjate en el certificado del cliente: en qué versión se lee y en cuál no.
>
> Simplificado: los tamaños son de una cadena de certificados típica (unos 3.600 bytes del servidor) y los pedazos, de 1.024 bytes. La clave que se muestra al final es inventada.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html#09-lab-1

## PEAP: un túnel TLS y adentro MS-CHAPv2

EAP-TLS pide un certificado en cada equipo. Muchas empresas, sobre todo las que ya tienen **Active Directory**, el directorio de Microsoft donde viven los usuarios y las contraseñas, prefirieron otro camino: que solo el servidor tenga certificado y que el usuario entre con la misma contraseña que usa para abrir su sesión de Windows. Para eso nació **PEAP** (*Protected EAP*, EAP protegido), escrito por Microsoft, Cisco y RSA a comienzos de los dos mil. No llegó a ser RFC: lo describe una especificación pública de Microsoft y un borrador del IETF que quedó como referencia. Es el tipo EAP 25.

PEAP funciona en dos fases:

- **Fase 1, el túnel.** La laptop y el servidor hacen un saludo TLS, pero solo el servidor presenta certificado. Al terminar hay un túnel cifrado entre la laptop y el servidor AAA, que atraviesa el punto de acceso sin que este pueda leerlo.
- **Fase 2, adentro del túnel.** Por ese túnel corre **otra** conversación EAP, casi siempre **EAP-MSCHAPv2**: el desafío y respuesta de Microsoft que vimos en el [capítulo 2](https://aaramirez.github.io/radius-y-aaa/02-probar-quien-eres.html). El usuario prueba que conoce su contraseña sin mandarla, y el servidor contesta con su propia prueba de que también la conoce.

La identidad también tiene dos capas. Afuera, en el EAP-Response/Identity, va `anonymous@fibraejemplo.example`; adentro del túnel, donde nadie la ve, va la identidad verdadera, `graciela@fibraejemplo.example`. Así, un espía en el aire sabe que alguien de Fibra Ejemplo se conectó, pero no quién.

PEAP es el método más común en redes corporativas porque lo traen todos los sistemas operativos y porque reutiliza lo que la empresa ya tiene: el directorio y sus contraseñas. Su debilidad es la que vimos en el capítulo 2: **MS-CHAPv2 está roto**. Quien capture un desafío y su respuesta puede reducir el problema a encontrar una sola clave DES, algo que hoy es cuestión de horas con equipo especializado, sin importar lo larga que sea la contraseña. Dentro del túnel eso no importa, porque el espía no ve el MS-CHAPv2. Fuera del túnel, o dentro de un túnel con el impostor, importa todo.

PEAP agrega una protección más: el **enlace criptográfico** (*cryptobinding*), un valor que demuestra que la fase 1 y la fase 2 ocurrieron con el mismo servidor. Sin él, alguien podría reenviar la conversación interna por otro túnel. Conviene exigirlo cuando el servidor y los equipos lo soportan.

*Diagrama: **Cuatro métodos, uno dentro de otro.** Cada columna es un método, dibujado como cajas anidadas de afuera hacia adentro. Afuera de todo, la red local o el aire, donde se ve la identidad externa. En EAP-TLS, la caja de adentro es el saludo TLS con certificado en los dos lados, y ahí termina. En PEAP y en EAP-TTLS, la caja TLS solo tiene certificado del servidor y adentro va una segunda conversación: MS-CHAPv2 en PEAP, PAP en EAP-TTLS. En TEAP, el túnel lleva dos conversaciones seguidas, primero la del equipo y después la del usuario, unidas por un enlace criptográfico. Abajo de cada columna, qué tiene que guardar el servidor para verificar.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html#09-diagrama-2))

## EAP-TTLS: el túnel con PAP adentro

**EAP-TTLS** (*Tunneled TLS*, TLS con túnel; [RFC 5281](https://www.rfc-editor.org/rfc/rfc5281), tipo EAP 21) tiene la misma idea que PEAP, pero es más flexible adentro: en lugar de una segunda conversación EAP, el túnel lleva **atributos** con el mismo formato de RADIUS. Eso le permite llevar métodos viejos que no son EAP: CHAP, MS-CHAPv2 o el más simple de todos, **PAP** (*Password Authentication Protocol*, protocolo de autenticación por contraseña), donde la contraseña viaja tal cual.

Mandar la contraseña tal cual suena mal, pero adentro de un túnel bien validado tiene una ventaja enorme, la del dilema del almacén del capítulo 2. Con MS-CHAPv2, el servidor tiene que guardar la contraseña en claro o su **hash NT**, que para un atacante vale lo mismo que la contraseña. Con PAP dentro de TTLS, el servidor recibe la contraseña y la puede comprobar como lo hace cualquier sitio web moderno: contra un **hash lento** como bcrypt o Argon2, o pasándosela al directorio con un **LDAP bind** (*Lightweight Directory Access Protocol*, el protocolo para consultar directorios, que el [capítulo 14](https://aaramirez.github.io/radius-y-aaa/14-vpn-mfa-y-directorios.html) trata a fondo). El servidor nunca necesita guardar nada que sirva para entrar en otro lado.

Por eso EAP-TTLS con PAP es la opción preferida de muchas universidades y de los directorios que no son de Microsoft. Su debilidad es el reverso de esa ventaja: si el túnel se abre con un impostor, el impostor recibe **la contraseña en claro**, sin necesidad de romper nada.

### Un aviso sobre la palabra «túnel»

En PEAP y en EAP-TTLS, el túnel termina en el servidor AAA, no en el punto de acceso. Cuando hay proxies en el camino, como en las federaciones del [capítulo 11](https://aaramirez.github.io/radius-y-aaa/11-federaciones.html), el túnel atraviesa todos los proxies y termina en el servidor de la casa del usuario. Ningún proxy intermedio ve la contraseña. Esa es una de las razones por las que los túneles hicieron posible que universidades de todo el mundo compartieran su Wi-Fi.

## TEAP y EAP-FAST: el equipo y el usuario en la misma conexión

Hay una pregunta que ni PEAP ni EAP-TTLS responden bien: **¿la laptop es de la empresa?** Con PEAP, cualquier equipo con la contraseña de Graciela entra como Graciela, sea su laptop corporativa o la computadora de un cibercafé. Con EAP-TLS se sabe qué equipo es, pero no quién lo está usando. Muchas empresas resolvían esto autenticando dos veces: el equipo al encenderse, con su certificado, y el usuario al iniciar sesión, con su contraseña. Son dos conexiones distintas, y RADIUS no tiene manera de saber que la segunda vino del mismo equipo que la primera.

**TEAP** (*Tunnel Extensible Authentication Protocol*, protocolo EAP con túnel; tipo EAP 55) lo resuelve con un túnel que lleva **varias conversaciones encadenadas**: primero el equipo prueba quién es (con su certificado), luego el usuario (con su contraseña o con su propio certificado), y un enlace criptográfico ata las dos al mismo túnel. El servidor puede decidir con las dos respuestas a la vez: «equipo de la empresa y usuaria del NOC» entra a la red del NOC; «usuaria del NOC en un equipo desconocido» entra a la red de invitados. A esta idea se le llama **encadenamiento EAP** (*EAP chaining*).

TEAP se publicó en 2014 como [RFC 7170](https://www.rfc-editor.org/rfc/rfc7170) y en febrero de 2026 se reemplazó por la **[RFC 9930](https://www.rfc-editor.org/rfc/rfc9930)**, que corrige errores de la primera versión que hacían que distintas implementaciones no se entendieran. Windows lo incluye desde 2020 y lo soportan FreeRADIUS y las plataformas comerciales de control de acceso.

**EAP-FAST** (*Flexible Authentication via Secure Tunneling*, autenticación flexible por túnel seguro; [RFC 4851](https://www.rfc-editor.org/rfc/rfc4851), tipo 43) es el antecesor de TEAP, creado por Cisco. Su particularidad era que podía abrir el túnel sin certificado de servidor, con una credencial previa llamada **PAC** (*Protected Access Credential*, credencial de acceso protegido) que se repartía la primera vez. Hoy se ve en redes con equipos de Cisco más antiguos; para una red nueva, TEAP ocupa su lugar.

Un último detalle técnico: la **[RFC 9427](https://www.rfc-editor.org/rfc/rfc9427)** (2023) define cómo usar PEAP, EAP-TTLS, EAP-FAST y TEAP sobre TLS 1.3, lo mismo que la [RFC 9190](https://www.rfc-editor.org/rfc/rfc9190) hizo para EAP-TLS. La versión de TLS es una casilla más que revisar en el servidor y en los equipos.

## El error clásico: no validar el certificado del servidor

Volvamos al estacionamiento de la sede. La red `FibraEjemplo-Sede` falsa es un **gemelo malvado** (*evil twin*): un punto de acceso con el mismo nombre que el verdadero, más cerca y con más señal, conectado a un servidor RADIUS del atacante. Las laptops y los teléfonos buscan su red por el nombre y eligen la que se oye mejor. Un teléfono que pasa por el estacionamiento se asocia al gemelo y empieza su EAP como siempre.

Lo que pasa después depende de **una sola casilla**: si el teléfono comprueba el certificado del servidor.

- **Sin validar.** El gemelo presenta un certificado cualquiera, hecho por el atacante esa mañana. El teléfono no lo mira, abre el túnel con el impostor y le entrega lo que tenga adentro: con PEAP, el desafío y la respuesta MS-CHAPv2, que el atacante rompe después en su casa; con EAP-TTLS y PAP, directamente la contraseña.
- **Validando.** El teléfono comprueba dos cosas: que el certificado esté firmado por la CA que configuró la empresa, y que el nombre del servidor sea el esperado, `aaa.fibraejemplo.example`. El certificado del atacante falla las dos, el teléfono corta el saludo y el atacante se queda sin nada.
- **Con EAP-TLS.** Aunque el teléfono no validara, no hay contraseña que robar. Pero validar sigue siendo necesario: sin validación, el teléfono podría quedar conectado a la red del atacante y darle tráfico.

*Diagrama: **El gemelo malvado en el estacionamiento.** A la izquierda, el teléfono de un empleado. Arriba, el camino verdadero: el punto de acceso de la sede y el servidor `aaa-1`, con el certificado firmado por la CA de Fibra Ejemplo. Abajo, el camino falso: un punto de acceso del atacante con el mismo nombre de red y una señal más fuerte, conectado a un RADIUS propio con un certificado hecho por él. En el centro, la casilla que decide: si el teléfono valida la CA y el nombre del servidor, la flecha hacia el gemelo se corta; si no valida, el túnel se abre con el impostor y por él sale el desafío MS-CHAPv2 (con PEAP) o la contraseña (con EAP-TTLS y PAP).* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html#09-diagrama-3))

¿Por qué tantas redes no validan? Porque es lo más cómodo. Cuando un usuario configura el Wi-Fi a mano, muchos sistemas muestran un aviso del tipo «¿confías en este certificado?», y la gente aprieta «Aceptar» igual que acepta las cookies. Otros sistemas, si nadie configura la CA, aceptan el primer certificado que ven y lo recuerdan (*trust on first use*, confiar en el primer uso), lo que protege después pero no el primer día. Y algunos administradores, para que «funcione con todos los equipos», publican instrucciones que dicen literalmente «en la opción Certificado de CA, elija No validar».

El remedio es configurar la validación **desde la empresa**, no dejarla en manos del usuario: un perfil de Wi-Fi que llega a cada equipo con la CA correcta y el nombre exacto del servidor, por la herramienta de administración de equipos o con un instalador como el que usa eduroam, que verás en el capítulo 11. **WPA3-Enterprise** (*Wi-Fi Protected Access 3*, la versión 3 de la certificación de seguridad del Wi-Fi) apunta en la misma dirección: exige que el equipo valide el certificado del servidor y define cuándo se puede dejar que el usuario lo acepte a mano, una opción llamada **UOSC** (*User Override of Server Certificate*, anulación del certificado del servidor por el usuario), que el propio certificado del servidor puede prohibir.

Ponte del lado del atacante en un laboratorio simulado: el gemelo existe solo en la página.

> **Laboratorio interactivo: El punto de acceso falso**
>
> Monta un gemelo malvado de la red `FibraEjemplo-Sede` y elige cómo está configurado el teléfono de un empleado: PEAP sin validar, PEAP validando, EAP-TTLS con PAP sin validar o EAP-TLS. Prueba también qué pasa si el usuario acepta el aviso del certificado. Mira qué obtiene el atacante en cada caso y cuánto le cuesta convertirlo en una contraseña.
>
> Laboratorio simulado: el gemelo malvado existe solo en esta página. Los tiempos para romper MS-CHAPv2 son órdenes de magnitud, no mediciones.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html#09-lab-2

### Práctica (en la terminal): EAP-TLS y el servidor falso con el código de ejemplo

Vas a usar el proyecto de ejemplo del curso (`aaa-ejemplo`, que se descarga de la portada del curso, con su entorno de Python instalado como dice su `README.md`). Su recorrido EAP-TLS hace un saludo TLS de verdad entre una laptop y `aaa-1` simulados, con certificados de una CA de laboratorio, y muestra cada mensaje como lo vería el punto de acceso. No usa la red: todo pasa dentro del programa. En la carpeta `aaa-ejemplo`, con el entorno activado:

```
python -m eap.recorrido_tls
python -m eap.recorrido_tls --tls12
python -m eap.recorrido_tls --servidor-falso
python -m eap.recorrido_tls --servidor-falso --sin-validar
python -m cap09.solucion
```

1. Corre el recorrido con TLS 1.3 y después con TLS 1.2. Cuenta los pedidos RADIUS y busca la línea que dice si un espía ve el certificado de la laptop.
2. Corre las dos versiones con servidor falso: primero la laptop valida el certificado; después no.
3. Corre la solución del capítulo, que repite lo mismo con PEAP.

**Qué observar:** con TLS 1.2 el certificado de la laptop viaja sin cifrar y con TLS 1.3, no; los pedazos llevan las banderas de largo y de «hay más», y al final de TLS 1.3 aparece el byte `0x00`. Con el servidor falso y la validación activa, la laptop corta con «unable to get local issuer certificate» (no conoce a quien firmó ese certificado) y no entrega nada. Sin validar, se une a la red del atacante: con EAP-TLS no regala ninguna contraseña, pero con PEAP, como muestra la solución, entrega su MS-CHAPv2, y un diccionario encuentra la contraseña débil.

Mira ahora qué hace tu propia computadora cuando el nombre del servidor no coincide. Lo vas a probar con un sitio web, porque el certificado de un servidor web y el de un servidor RADIUS se validan igual.

### Práctica (en la terminal): Valida un certificado como lo hace el suplicante

Vas a usar **openssl**, la herramienta de línea de comandos de TLS, para abrir un saludo TLS con un servidor público y pedirle que valide el certificado contra el nombre esperado. En Windows usa la terminal **Git Bash**, que trae openssl. Solo te conectas a un sitio web público, como lo haría tu navegador.

```
# Windows (Git Bash), macOS y Linux
openssl s_client -connect www.rfc-editor.org:443 -servername www.rfc-editor.org -verify_hostname www.rfc-editor.org -brief </dev/null
openssl s_client -connect www.rfc-editor.org:443 -servername www.rfc-editor.org -verify_hostname aaa.fibraejemplo.example -brief </dev/null
openssl s_client -connect www.rfc-editor.org:443 -servername www.rfc-editor.org -verify_hostname aaa.fibraejemplo.example -verify_return_error -brief </dev/null
```

1. Corre el primer comando: le pides a openssl que compruebe que el certificado sea del nombre correcto. Anota la línea `Verification:`.
2. Corre el segundo: ahora le dices que esperas hablar con `aaa.fibraejemplo.example`. Anota el error y fíjate si la conexión se establece igual.
3. Corre el tercero, que agrega `-verify_return_error`: «si la validación falla, corta».

**Qué observar:** en el primero, `Verification: OK` y la cadena firmada por una CA pública. En el segundo aparece `verify error:num=62:hostname mismatch` («el nombre no coincide») y, sin embargo, la línea siguiente dice `CONNECTION ESTABLISHED`: openssl avisa pero sigue, exactamente como un suplicante mal configurado que muestra un aviso y deja pasar. En el tercero el saludo se corta con `certificate verify failed`: así se comporta un suplicante bien configurado frente a un gemelo malvado. Las palabras exactas cambian un poco según la versión de openssl.

## Repartir certificados a cientos de equipos

Validar el certificado del servidor y, sobre todo, usar EAP-TLS, obliga a tener una **PKI** (*Public Key Infrastructure*, infraestructura de clave pública): quién emite los certificados, cómo llegan a cada equipo, cuándo vencen y cómo se anulan. Para la red interna no hace falta, ni conviene, comprar certificados a una CA pública: cualquier persona puede comprar un certificado público para un nombre propio, y una laptop que confía en «cualquier CA pública» confiaría también en el certificado del atacante para `wifi-gratis.example`. Lo correcto es una **CA propia** (*private CA*) de la empresa, en la que solo confían los equipos de la empresa.

En Fibra Ejemplo, Irene y Graciela montan la PKI así:

- **Una CA raíz** que vive apagada, guardada fuera de línea, y que solo firma a la CA que trabaja.
- **Una CA emisora** que firma los certificados del día a día: el de `aaa-1` y `aaa-2` (con el nombre `aaa.fibraejemplo.example`) y el de cada laptop y teléfono de la empresa. Todos los certificados de los ejemplos del curso son de laboratorio.
- **Inscripción automática** (*auto-enrollment*): cada equipo pide su certificado solo, sin que nadie copie archivos. Hay varios protocolos públicos para eso: **SCEP** (*Simple Certificate Enrollment Protocol*, protocolo simple de inscripción de certificados, [RFC 8894](https://www.rfc-editor.org/rfc/rfc8894)), **EST** (*Enrollment over Secure Transport*, inscripción sobre transporte seguro, [RFC 7030](https://www.rfc-editor.org/rfc/rfc7030)) y las políticas de grupo del directorio de Microsoft. En los teléfonos y las laptops administrados, una herramienta de **gestión de dispositivos móviles** (*Mobile Device Management*, MDM) entrega en un solo paquete el certificado, la CA y el perfil de Wi-Fi con la validación ya puesta.
- **Renovación** antes de vencer, automática, con avisos para los equipos que no se renuevan.
- **Revocación** (*revocation*): cuando se pierde una laptop, su certificado se anula. El servidor AAA lo sabe consultando la lista de certificados revocados (**CRL**, *Certificate Revocation List*) o preguntando por **OCSP** (*Online Certificate Status Protocol*, protocolo de estado de certificados en línea).

*Diagrama: **La vida de un certificado de equipo.** De izquierda a derecha: la CA raíz, fuera de línea, firma una sola vez a la CA emisora; la laptop nueva genera su clave privada, que nunca sale de ella, y pide un certificado por inscripción automática; la CA emisora lo firma y la herramienta de administración entrega también la CA y el perfil de Wi-Fi. Con eso la laptop hace EAP-TLS contra `aaa-1`. Abajo, el ciclo que no se puede olvidar: la renovación antes de vencer y la revocación cuando el equipo se pierde, que `aaa-1` consulta en cada autenticación.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html#09-diagrama-4))

> **Un caso real.** Un operador FTTH de la región renovó un viernes el certificado de su servidor RADIUS corporativo, que vencía el lunes. El nuevo lo emitió otra CA, porque la anterior había cambiado de proveedor. El lunes a las ocho, los equipos que validaban bien el certificado (justamente los mejor configurados) se negaron a conectarse al Wi-Fi: la CA nueva no estaba en sus perfiles. Los que no validaban nada se conectaron sin problema. La mesa de ayuda pasó la mañana diciendo «acepte el aviso», es decir, enseñando a la gente a caer en un gemelo malvado. La lección tiene dos partes: la CA del servidor se cambia distribuyendo **antes** la nueva a todos los perfiles, con semanas de margen, y el vencimiento del certificado del servidor se vigila como una alarma del NOC, no como una fecha en un calendario personal.

## Cuál elegir según la empresa, los equipos y el riesgo

No hay un método mejor para todos. Hay preguntas que ordenan la decisión:

| Pregunta | Si la respuesta es sí | Método que encaja |
|---|---|---|
| ¿Los equipos son de la empresa y están administrados? | Se puede repartir un certificado a cada uno | **EAP-TLS**, con TLS 1.3 si los equipos lo soportan |
| ¿Hay que saber a la vez qué equipo y qué persona? | Equipo de la empresa y usuario del directorio | **TEAP** con encadenamiento |
| ¿El directorio es Active Directory y los equipos son de todo tipo? | Contraseña del directorio, sin certificado en cada equipo | **PEAP** con MS-CHAPv2, con validación obligatoria por perfil |
| ¿Las contraseñas deben guardarse con *hash* lento o validarse con LDAP? | El servidor necesita ver la contraseña | **EAP-TTLS** con PAP, con validación obligatoria por perfil |
| ¿Es una red pública o de invitados? | No hay credenciales de la empresa | Ninguno de estos: portal de invitados o federación (capítulo 11) |

En la sede de Fibra Ejemplo, Irene decide un plan en dos etapas. Las laptops y teléfonos de la empresa pasan a EAP-TLS, con certificados que reparte la herramienta de administración. Mientras tanto, la red sigue aceptando PEAP para los equipos que todavía no tienen certificado, pero solo con perfiles que obligan a validar `aaa.fibraejemplo.example`, y los PEAP entran a una VLAN con menos permisos. La meta es apagar PEAP en un año. Las impresoras y las cámaras, que no saben hacer nada de esto, son tema del capítulo siguiente.

> **En la práctica.** Cuando alguien llama a la mesa de ayuda porque «el Wi-Fi me pide aceptar un certificado», la respuesta correcta casi nunca es «acéptelo». Si el equipo es de la empresa, el aviso significa que su perfil no tiene la CA o que algo cambió en el servidor, y hay que revisarlo. Si el aviso aparece en un lugar raro (el estacionamiento, un café cercano), puede ser un gemelo malvado: se le pide a la persona que no acepte y se avisa a seguridad. En el servidor AAA, las autenticaciones que empiezan y nunca terminan, con el saludo TLS cortado por el cliente, son la huella de equipos que rechazan el certificado: un pico de esas después de un cambio dice que el cambio rompió algo.

La idea con la que cierra este capítulo es simple de decir y fácil de olvidar: **un túnel cifra la conversación, pero no dice con quién se habla. Lo dice el certificado del servidor, y alguien tiene que mirarlo.**

### Pruébate

- **¿Qué diferencia de fondo hay entre EAP-TLS y PEAP?**
  Respuesta: En EAP-TLS los dos lados prueban su identidad con certificados y no viaja ninguna contraseña; en PEAP solo el servidor tiene certificado, se abre un túnel TLS y adentro el usuario prueba su contraseña con MS-CHAPv2.
- **¿Por qué con TLS 1.3 el certificado del cliente ya no se ve en el aire?**
  Respuesta: Porque en TLS 1.3 los dos lados tienen una clave desde el primer mensaje del servidor y cifran todo lo que sigue, incluidos los certificados, sin rondas extra; con TLS 1.2 el certificado del cliente viaja sin cifrar.
- **¿Qué ventaja tiene EAP-TTLS con PAP para guardar las contraseñas?**
  Respuesta: El servidor recibe la contraseña dentro del túnel y puede compararla con un *hash* lento como bcrypt o validarla con el directorio por LDAP, sin guardar la contraseña en claro ni su hash NT.
- **Un teléfono con PEAP se conecta a un gemelo malvado y no valida el certificado. ¿Qué obtiene el atacante?**
  Respuesta: El desafío y la respuesta MS-CHAPv2 del usuario, que puede romper después fuera de línea porque MS-CHAPv2 se reduce a una sola clave DES.
- **¿Qué dos cosas debe comprobar el suplicante del certificado del servidor?**
  Respuesta: Que esté firmado por la CA que configuró la empresa y que el nombre sea el del servidor esperado, como `aaa.fibraejemplo.example`.
- **¿Qué problema resuelve TEAP que PEAP no resuelve?**
  Respuesta: Autenticar en la misma conexión al equipo y al usuario, unidos por un enlace criptográfico, para decidir con las dos identidades a la vez.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué es un certificado comodín (*wildcard*) y por qué no se recomienda para el servidor RADIUS?
   Pista: busca «wildcard certificate EAP server RADIUS».
2. ¿Qué es el secreto hacia adelante (*forward secrecy*) en TLS y qué tiene que ver con las claves efímeras?
   Pista: busca «perfect forward secrecy ECDHE».
3. ¿Qué es un módulo TPM y cómo protege la clave privada de una laptop para EAP-TLS?
   Pista: busca «TPM key attestation certificado de equipo».
4. ¿Qué son las extensiones *Extended Key Usage* de un certificado y cuáles se esperan en un servidor RADIUS?
   Pista: busca «EKU server authentication EAP certificate».
5. ¿Cómo funciona OCSP *stapling* y por qué ayuda cuando el equipo todavía no tiene red?
   Pista: busca «OCSP stapling EAP-TLS [RFC 9190](https://www.rfc-editor.org/rfc/rfc9190)».

### Para saber más

- [RFC 9190: EAP-TLS 1.3 (inglés)](https://www.rfc-editor.org/rfc/rfc9190) · norma
- [RFC 5216: The EAP-TLS Authentication Protocol (inglés)](https://www.rfc-editor.org/rfc/rfc5216) · norma
- [RFC 5281: EAP-TTLSv0 (inglés)](https://www.rfc-editor.org/rfc/rfc5281) · norma
- [RFC 9930: TEAP versión 1 (inglés)](https://www.rfc-editor.org/rfc/rfc9930) · norma
- [RFC 9427: métodos EAP basados en TLS con TLS 1.3 (inglés)](https://www.rfc-editor.org/rfc/rfc9427) · norma
- [Cambios de EAP en Windows 11, con la validación del certificado en WPA3-Enterprise (Microsoft)](https://learn.microsoft.com/windows-server/networking/technologies/extensible-authentication-protocol/windows-11-changes) · referencia
