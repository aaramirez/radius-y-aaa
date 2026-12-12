---
titulo: "802.1X: la puerta en el Wi-Fi empresarial y en el puerto del switch"
curso: "RADIUS y AAA: autenticar, autorizar y contar"
posicion: "Capítulo 10 de 16"
url: https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html
autor: "Alexander A. Ramírez M."
licencia: "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.es)"
---

# 802.1X: la puerta en el Wi-Fi empresarial y en el puerto del switch

*En la sede de Fibra Ejemplo, enchufar un cable o estar cerca de una antena no da acceso a nada. El puerto empieza cerrado y solo se abre después de que EAP termina bien. Este capítulo cuenta cómo funciona esa puerta en el Wi-Fi y en el switch, qué pasa con lo que no sabe autenticarse y qué hace la red cuando RADIUS no contesta.*

> Versión en Markdown de la página, para leerla con un asistente de IA. Los laboratorios y diagramas interactivos están en https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html.

Un martes a las once, un visitante espera en la sala de reuniones del tercer piso de la sede de Fibra Ejemplo. Aburrido, ve una toma de red en la pared, saca un cable de su mochila y conecta su laptop. La luz del puerto se enciende, pero la laptop no recibe dirección: el switch no deja pasar nada. A los pocos segundos aparece en la pantalla una red de invitados con un portal que le pide un código de la recepción. En el mismo piso, la impresora conectada a otra toma idéntica imprime sin problemas, y la laptop de Graciela, enchufada en su escritorio, entró a su red en dos segundos sin que ella escribiera nada.

Tres tomas iguales, tres resultados distintos. La diferencia no está en el cable: está en una norma que decide **qué se conecta antes de dejarlo hablar**. Es **IEEE 802.1X**, el control de acceso a la red por puerto, y es la que convierte cada toma de la pared y cada antena del techo en una puerta con portero. En los capítulos [8](https://aaramirez.github.io/radius-y-aaa/08-eap.html) y [9](https://aaramirez.github.io/radius-y-aaa/09-metodos-con-tunel.html) vimos el sobre (EAP) y las cartas (EAP-TLS, PEAP, EAP-TTLS). Aquí vemos la puerta donde se usan.

> **Imagínalo así.** Piensa en la entrada de un edificio con torniquete. El torniquete empieza trabado. Junto a él hay un intercomunicador: el visitante habla, el guardia del torniquete no decide nada, solo pasa la conversación a la oficina de seguridad del último piso, que tiene la lista de quién puede entrar. Si la oficina dice «sí, y va al piso 3», el torniquete se destraba y la tarjeta del ascensor marca el piso 3. Si dice «no», el torniquete sigue trabado. Y para el repartidor que no tiene tarjeta, hay una regla aparte: se lo reconoce por el uniforme. Pero un uniforme se puede copiar.

## El trío de 802.1X: suplicante, autenticador y servidor

**802.1X** es una norma del **IEEE** (*Institute of Electrical and Electronics Engineers*, Instituto de Ingenieros Eléctricos y Electrónicos), la organización que escribe las normas de las redes locales: Ethernet es la 802.3 y Wi-Fi, la 802.11. La primera versión de 802.1X es de 2001 y la vigente, de 2020. Su idea cabe en una frase: **un puerto de red no deja pasar tráfico hasta que el equipo conectado se autentica**. Define tres papeles, los mismos del torniquete:

- El **suplicante** (*supplicant*): el programa del equipo que quiere entrar. Lo traen Windows, macOS, Linux, Android e iOS, y en Linux suele ser `wpa_supplicant`.
- El **autenticador** (*authenticator*): el equipo de red que controla la puerta. En Wi-Fi es el punto de acceso, como `AP-SEDE-07`; en el cable, el switch, como `SW-SEDE-3`. No decide: pasa la conversación y obedece.
- El **servidor de autenticación** (*authentication server*): el que decide, casi siempre un servidor RADIUS. En la sede son `aaa-1` y `aaa-2`.

Lo interesante es el puerto. 802.1X divide cada puerto en dos puertas lógicas. La **puerta no controlada** (*uncontrolled port*) siempre está abierta, pero solo deja pasar los mensajes de autenticación. La **puerta controlada** (*controlled port*) lleva todo lo demás, el tráfico de verdad, y empieza **cerrada**. Cuando el servidor dice «sí», el autenticador la abre y, si la respuesta trae una VLAN, la pone en esa VLAN. Cuando la sesión termina, o cuando el servidor manda un CoA de desconexión (el [capítulo 6](https://aaramirez.github.io/radius-y-aaa/06-contar-y-cambiar.html)), la cierra otra vez.

*Diagrama: **Un puerto, dos puertas.** A la izquierda, la laptop con su suplicante. En el centro, el switch `SW-SEDE-3`, con el puerto 14 dibujado como dos puertas: arriba, la puerta no controlada, siempre abierta, por la que solo pasa EAPOL; abajo, la puerta controlada, cerrada con un candado, por la que pasaría todo lo demás (DHCP, la web, el correo). A la derecha, `aaa-1`, al que el switch le pasa la conversación por RADIUS. Abajo, el mismo puerto después de un Access-Accept: la puerta controlada abierta y conectada a la VLAN 110 de empleados.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html#10-diagrama-1))

## EAPOL: EAP sobre la red local, antes de tener dirección IP

Hay un problema de huevo y gallina. Para autenticarse, la laptop tiene que conversar; pero la laptop todavía no tiene dirección IP, porque para pedirla tendría que pasar por la puerta cerrada. 802.1X lo resuelve con **EAPOL** (*EAP over LAN*, EAP sobre la red local): EAP metido directamente en tramas Ethernet o Wi-Fi, sin IP de por medio. Las tramas EAPOL se reconocen por su **tipo de trama** (*EtherType*) `0x888E` y van dirigidas a una dirección especial, `01:80:C2:00:00:03`, que los switches no reenvían: la conversación se queda entre la laptop y el primer equipo de red.

EAPOL tiene pocos tipos de mensaje, y con ellos alcanza:

| Tipo | Nombre | Para qué |
|---|---|---|
| 0 | EAPOL-Packet | Lleva un mensaje EAP adentro: identidad, método, éxito o fracaso |
| 1 | EAPOL-Start | El suplicante dice «estoy aquí, autentícame», sin esperar a que le pregunten |
| 2 | EAPOL-Logoff | El suplicante dice «me voy»; el autenticador cierra la puerta |
| 3 | EAPOL-Key | Lleva las claves: el saludo de cuatro pasos del Wi-Fi |
| 5 | EAPOL-MKA | Las claves de MACsec, el cifrado del cable (no lo usa la sede) |

La conversación completa junta lo de los capítulos anteriores: EAPOL entre la laptop y el punto de acceso, RADIUS entre el punto de acceso y `aaa-1`, y al final la clave y la VLAN.

*Diagrama: **802.1X en el Wi-Fi de la sede, de la asociación a la dirección IP.** Cuatro participantes: la laptop de Andrés, `AP-SEDE-07`, `aaa-1` y el servidor DHCP de la VLAN; el tiempo corre hacia abajo. ① La laptop se asocia a la red `FibraEjemplo-Sede` (802.11, sin cifrar todavía). ② Manda un EAPOL-Start. ③ y ④ Pedido y respuesta de identidad, y el punto de acceso arma el Access-Request. ⑤ Las rondas del método (EAP-TLS) en EAPOL de un lado y en Access-Challenge del otro. ⑥ `aaa-1` contesta Access-Accept con la VLAN y la clave maestra (MSK) cifrada. ⑦ El punto de acceso entrega el EAP-Success. ⑧ Los cuatro mensajes EAPOL-Key del saludo de cuatro pasos. ⑨ Recién ahora se abre la puerta controlada y la laptop pide su dirección por DHCP. A la derecha, las fases: asociación, autenticación, claves y red.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html#10-diagrama-2))

### Práctica (en la terminal): Mira cómo se autentica tu Wi-Fi

Vas a pedirle a tu sistema operativo el detalle de la red Wi-Fi a la que estás conectado, sin cambiar nada. Si tu computadora tiene Wi-Fi y estás en tu casa, verás una red con contraseña; si estás en una oficina o en una universidad, probablemente una red con 802.1X.

```
# Windows (PowerShell)
netsh wlan show interfaces
netsh wlan show profiles

# macOS
system_profiler SPAirPortDataType

# Linux
nmcli -f NAME,TYPE,DEVICE connection show --active
nmcli -f 802-11-wireless-security.key-mgmt,802-1x.eap,802-1x.anonymous-identity connection show "NOMBRE-DE-LA-RED"
```

1. Busca la línea de autenticación o seguridad: en Windows, *Autenticación*; en macOS, *Security*; en Linux, `key-mgmt`.
2. En Windows, `show profiles` lista las redes que tu equipo recuerda: fíjate si alguna dice algo distinto de una clave compartida.
3. En Linux, cambia `NOMBRE-DE-LA-RED` por el nombre que te dio el primer comando.

**Qué observar:** en una red de casa verás «WPA2-Personal», «WPA3-Personal» o, en Linux, `wpa-psk` o `sae`: todos los equipos usan la misma contraseña. En una red con 802.1X verás «WPA2-Enterprise» o «WPA3-Enterprise» (`wpa-eap` en Linux) y, si la red está bien configurada, el método EAP (`tls`, `peap` o `ttls`) y una identidad anónima. La palabra *Enterprise* es la marca de que detrás hay EAP y un servidor RADIUS.

## Wi-Fi WPA2 y WPA3-Enterprise: de la clave de EAP al saludo de cuatro pasos

En el Wi-Fi de una casa, todos los equipos comparten una contraseña. De ella sale una **clave maestra** (*Pairwise Master Key*, PMK) que es **la misma para todos**, y cada vez que un equipo se conecta, el router y el equipo hacen el **saludo de cuatro pasos** (*four-way handshake*) para fabricar con esa PMK una clave nueva solo para esa conexión. El capítulo [«El Wi-Fi de la casa»](https://aaramirez.github.io/telco/25-el-wi-fi-de-la-casa.html) de «Cómo funciona un telco» cuenta ese saludo, WPA2, WPA3 y SAE. Aquí solo importa la diferencia: con una contraseña compartida, **cualquiera que la conozca y capture el saludo de un compañero puede calcular su clave de cifrado** y leer su tráfico.

**WPA2-Enterprise** y **WPA3-Enterprise** (*Wi-Fi Protected Access*, acceso protegido Wi-Fi; las certificaciones de la **Wi-Fi Alliance**, la asociación de fabricantes que certifica los equipos) cambian el origen de la PMK: ya no sale de una contraseña compartida, sale de **EAP**. Al final de cada EAP-TLS, PEAP o EAP-TTLS, la laptop y `aaa-1` tienen la misma MSK de 64 bytes, calculada por separado. `aaa-1` se la manda al punto de acceso en el Access-Accept, partida en dos atributos de fabricante de Microsoft, `MS-MPPE-Recv-Key` y `MS-MPPE-Send-Key`, y cifrada con el secreto RADIUS. Los dos lados toman los primeros 32 bytes de la MSK como PMK, y desde ahí el saludo de cuatro pasos es el mismo de siempre.

El saludo usa la PMK y dos números al azar, el **ANonce** del punto de acceso y el **SNonce** de la laptop, más las dos direcciones MAC, para fabricar la **PTK** (*Pairwise Transient Key*, clave transitoria de la pareja). La PTK se parte en tres: una clave para firmar los mensajes del saludo (**KCK**, *Key Confirmation Key*), otra para cifrar la entrega de la clave de grupo (**KEK**, *Key Encryption Key*) y la que cifra los datos (**TK**, *Temporal Key*). En el tercer mensaje, el punto de acceso entrega además la **GTK** (*Group Temporal Key*, clave temporal de grupo), la que se usa para los mensajes a todos.

*Diagrama: **De dónde sale la clave de cada uno.** Dos columnas. A la izquierda, Wi-Fi con contraseña compartida: la contraseña de la red da una sola PMK para todos los equipos, y cada uno fabrica su PTK con el saludo; quien conozca la contraseña y vea el saludo de otro puede calcular su PTK. A la derecha, WPA2 o WPA3-Enterprise: cada persona hace su propio EAP con `aaa-1`, que deja una MSK distinta para cada una; de ahí sale su PMK, y de la PMK, con el saludo de cuatro pasos, su PTK (partida en KCK, KEK y TK). Abajo, común a los dos: la GTK, la clave de grupo que entrega el punto de acceso a todos.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html#10-diagrama-3))

La consecuencia práctica es la que pedía Irene: **cada empleado termina con su propia clave**, y saber la clave de uno no sirve para leer a otro. Además, cuando una persona deja la empresa, se desactiva su cuenta o se revoca su certificado, y no hay que cambiar la contraseña del Wi-Fi a los otros 299.

Sigue la clave paso a paso. Elige a distintos empleados y compara.

> **Laboratorio interactivo: De EAP a la clave del Wi-Fi**
>
> Elige un empleado de la sede y sigue su clave: la MSK que deja EAP-TLS, la PMK que toman el punto de acceso y la laptop, los dos números al azar del saludo de cuatro pasos y la clave de cifrado que resulta. Cambia de empleado y mira que todo cambia. Después cambia a «contraseña compartida» y mira qué pasa con la PMK.
>
> Simplificado: la MSK es inventada y la derivación usa HMAC-SHA-256 en lugar de la función exacta de 802.11i, pero la estructura es la misma: MSK → PMK → PTK (KCK, KEK y TK) con los dos números al azar y las dos direcciones MAC.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html#10-lab-1

### Práctica (en la terminal): El saludo de cuatro pasos después de EAP-TLS

Usa la misma captura pública del capítulo 9 (`wpa-eap-tls.pcap.gz`, de la biblioteca de ejemplos de Wireshark). Si no la tienes, descárgala de nuevo. Solo abres un archivo.

```
# Windows (PowerShell)
curl.exe -L -o wpa-eap-tls.pcap.gz https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/wpa-eap-tls.pcap.gz

# macOS y Linux
curl -L -o wpa-eap-tls.pcap.gz https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/wpa-eap-tls.pcap.gz
```

1. Abre el archivo en Wireshark y escribe el filtro `eapol`.
2. Ubica el EAP-Success (trama 21) y las cuatro tramas EAPOL-Key que lo siguen (22 a 25).
3. En cada EAPOL-Key, abre **802.1X Authentication** y mira *Key Information*, *Key Nonce* y *Key MIC*.

**Qué observar:** el saludo empieza justo después del EAP-Success: sin EAP no hay PMK y sin PMK no hay saludo. El primer mensaje (del punto de acceso) trae un *Key Nonce* lleno, el ANonce, y el *Key MIC* en ceros, porque todavía no hay clave para firmar; el segundo trae el SNonce de la laptop y ya viene firmado; el tercero tiene las banderas *Install* y *Encrypted Key Data*, porque lleva la GTK cifrada con la KEK; el cuarto es la confirmación. Lo que sigue en la captura va cifrado con la TK: Wireshark lo muestra como datos protegidos, salvo que le des la clave. Los números de trama pueden variar si abres el archivo con otro filtro activo.

## WPA3-Enterprise de 192 bits y el roaming rápido entre puntos de acceso

WPA3-Enterprise tiene tres modos. El más común, **WPA3-Enterprise** a secas, es WPA2-Enterprise con dos obligaciones nuevas: la **protección de las tramas de gestión** (*Protected Management Frames*, PMF), que impide que un atacante desconecte equipos con tramas falsas de «adiós», y la validación del certificado del servidor que vimos en el capítulo 9. El **modo de transición** deja convivir equipos viejos y nuevos en la misma red. Y el **modo de 192 bits** (*WPA3-Enterprise 192-bit*) sube todo un escalón para organizaciones con requisitos altos, como gobiernos o bancos: obliga a usar EAP-TLS con curvas elípticas de 384 bits o RSA de 3.072 bits o más, cifra con **GCMP-256** y firma con HMAC-SHA-384. En ese modo la PMK sale de los primeros 48 bytes de la MSK en lugar de 32. Para la sede de Fibra Ejemplo, Irene elige WPA3-Enterprise normal con modo de transición mientras quedan laptops viejas.

El otro tema de este escalón es el **roaming** (itinerancia): Graciela camina por el pasillo con una videollamada abierta y su teléfono pasa de `AP-SEDE-07` a `AP-SEDE-08`. En una casa, cambiar de nodo cuesta repetir el saludo de cuatro pasos, unas decenas de milisegundos. En la sede, si cada cambio repitiera el EAP-TLS completo con `aaa-1`, serían diez o más idas y vueltas hasta el servidor, y la llamada se cortaría. Hay tres formas de evitarlo:

- **Cache de PMK** (*PMK caching*): si el teléfono vuelve a un punto de acceso por el que ya pasó, los dos recuerdan la PMK y saltan directo al saludo de cuatro pasos.
- **Cache oportunista** (*Opportunistic Key Caching*, OKC): el controlador de los puntos de acceso comparte la PMK entre todos ellos, así que basta haberse autenticado en uno. No es una norma del IEEE, pero la implementan muchos fabricantes.
- **802.11r** (*Fast BSS Transition*, transición rápida): la norma que prepara las claves de antemano en los puntos de acceso vecinos, de modo que el cambio no repite ni el EAP ni el saludo completo. «Cómo funciona un telco» lo cuenta para la casa; en la empresa es lo que hace posible una llamada de voz por Wi-Fi caminando por el edificio.

## El puerto del switch: uno o varios equipos por puerto

En el cable las cosas parecen más simples, porque una toma de pared es un solo puerto del switch. Pero detrás de una toma puede haber más de un equipo: el caso típico es el **teléfono IP**, que tiene un pequeño switch adentro y una segunda toma por la que se conecta la computadora del escritorio. Si el puerto solo admite un equipo, ¿quién entra?

Los switches ofrecen varios **modos de anfitrión** (*host modes*), con nombres que cambian según el fabricante pero ideas comunes:

- **Un solo equipo** (*single-host*): el primero que se autentica es el único que puede usar el puerto. Si aparece otra dirección MAC, el switch la bloquea o cierra el puerto. Es el más estricto.
- **Varios equipos con el primero** (*multi-host*): el primero se autentica y, desde ahí, el puerto queda abierto para cualquiera que venga detrás. Es cómodo y débil: alguien con un switch pequeño puede colgarse del equipo autenticado.
- **Un dominio de datos y uno de voz** (*multi-domain*): un equipo en la VLAN de voz (el teléfono) y uno en la de datos (la computadora), cada uno con su propia autenticación.
- **Cada equipo con su autenticación** (*multi-auth*): todos los que se conecten detrás del puerto se autentican por separado, cada uno con su VLAN o sus permisos.

En la sede, Graciela usa el modo de datos y voz en los escritorios. El teléfono IP aprende cuál es la VLAN de voz por **LLDP-MED** (*Link Layer Discovery Protocol, Media Endpoint Discovery*, el protocolo con que los equipos de una red local se presentan entre sí), se autentica y entra a la VLAN 150 de voz; la computadora de atrás hace su propio 802.1X y entra a la VLAN de su grupo. El servidor distingue al teléfono porque su respuesta trae un atributo del fabricante que dice «esto es voz».

## MAB: lo que no sabe hacer 802.1X, y por qué una MAC no es una identidad

La impresora del piso 3 no tiene suplicante. Tampoco las cámaras de seguridad, el control de acceso de las puertas, el aire acondicionado del centro de datos ni el reloj de marcar entrada. Si el puerto exige 802.1X, ninguno de esos equipos entra. Para ellos los switches tienen **MAB** (*MAC Authentication Bypass*, autenticación por dirección MAC, el nombre que popularizó Cisco y que hoy usan casi todos): si el equipo no contesta EAPOL, el switch toma su **dirección MAC**, el número de 48 bits grabado en su tarjeta de red, y se la presenta a RADIUS como si fuera un usuario.

*Diagrama: **MAB para la impresora del piso 3.** Tres participantes: la impresora, el switch `SW-SEDE-3` y `aaa-1`; el tiempo corre hacia abajo. ① La impresora se conecta y empieza a mandar tramas (por ejemplo, un pedido DHCP), que el switch no deja pasar. ② El switch le pide la identidad por EAPOL, una, dos, tres veces, y no recibe respuesta. ③ Pasado el tiempo de espera, el switch toma la MAC de la primera trama, `a0-b1-c2-d3-e4-f5`. ④ Manda un Access-Request con esa MAC como usuario y como contraseña. ⑤ `aaa-1` la busca en su lista de equipos registrados y contesta Access-Accept con la VLAN 140 de impresoras y el filtro `solo-impresion`. ⑥ El switch abre el puerto. Abajo, en naranja: lo que viajó como «contraseña» es la misma MAC, que cualquiera puede leer en una etiqueta o en una captura.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html#10-diagrama-4))

En la sede, la impresora del piso 3 está registrada en `aaa-1` con su MAC, `a0-b1-c2-d3-e4-f5`, en el grupo de impresoras: VLAN 140 y un filtro que solo deja hablar con el servidor de impresión. Funciona, y es necesario. Pero hay que decirlo claro: **una dirección MAC no es una identidad**. Está impresa en una etiqueta debajo de la impresora, viaja en claro en cada trama y cualquier laptop puede copiarla con un comando. MAB no autentica: **reconoce**. Por eso los equipos que entran por MAB van siempre a VLAN propias con permisos mínimos.

La defensa que acompaña a MAB es el **perfilado de equipos** (*device profiling*): el switch o la plataforma de control de acceso observan cómo se comporta el equipo y lo comparan con lo que dice ser. Una impresora pide su dirección con un conjunto de opciones DHCP propio de impresoras, se presenta por LLDP como impresora y su fabricante coincide con los primeros tres bytes de su MAC. Una laptop con Windows pide la dirección con otras opciones, abre conexiones a servidores de actualizaciones y tiene otro navegador. Si la MAC de la impresora aparece en un equipo que se comporta como laptop, la red la manda a cuarentena con un CoA.

Prueba el ataque en un laboratorio simulado: la impresora y la laptop existen solo en la página.

> **Laboratorio interactivo: Falsifica la MAC**
>
> Copia la dirección MAC de la impresora del piso 3 en una laptop y conéctala a otro puerto. Mira qué obtiene con MAB solo, con perfilado de equipos y con la impresora todavía conectada. Fíjate en qué dato delata a la laptop.
>
> Laboratorio simulado: la impresora, la laptop y el switch existen solo en esta página. Las listas de opciones DHCP son ejemplos típicos de cada tipo de equipo.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html#10-lab-2

### Práctica (en la terminal): MAB y perfilado contra el servidor de ejemplo

Vas a usar el proyecto de ejemplo del curso (`aaa-ejemplo`, que se descarga de la portada del curso, con su entorno de Python instalado como dice su `README.md`) para hacer, en tu propia computadora, lo que hace el switch `SW-SEDE-3` con 802.1X y con MAB. El cliente `radclient` del proyecto se presenta ante el servidor como si fuera el switch. Todo corre en `127.0.0.1` y los secretos son de laboratorio. Abre dos terminales en la carpeta `aaa-ejemplo`, con el entorno activado.

```
python -m radius.servidor
python -m radius.radclient auth rodrigo rodrigo-lab-2026 --nas SW-SEDE-3
python -m radius.radclient auth a0-b1-c2-d3-e4-f5 a0-b1-c2-d3-e4-f5 --nas SW-SEDE-3 --mac A0-B1-C2-D3-E4-F5
python -m radius.radclient auth 02-99-88-77-66-55 02-99-88-77-66-55 --nas SW-SEDE-3 --mac 02-99-88-77-66-55
python -m radius.servidor --perfilado
python -m radius.radclient auth a0-b1-c2-d3-e4-f5 a0-b1-c2-d3-e4-f5 --nas SW-SEDE-3 --mac A0-B1-C2-D3-E4-F5 --atributo W-Perfil-Equipo=laptop-windows
```

1. En la primera terminal, arranca el servidor `aaa-1` con la primera línea y déjalo corriendo.
2. En la segunda, corre las tres líneas siguientes: una persona, la impresora del piso 3 por MAB (usuario y contraseña son su MAC) y un equipo cuya MAC no está registrada.
3. Detén el servidor con Ctrl+C y arráncalo con `--perfilado`.
4. Corre la última línea: la MAC de la impresora, pero el switch dice, con un atributo de la marca W, que el equipo parece una laptop con Windows.

**Qué observar:** Rodrigo entra a la VLAN 120 del NOC; la impresora, a la VLAN 140 con el filtro `solo-impresion`; el equipo desconocido recibe un Access-Reject, y el switch lo mandaría a la VLAN de invitados. Con el perfilado activo, la misma MAC y la misma «contraseña» terminan en la VLAN 999 de cuarentena: el servidor comparó lo que esperaba de esa cuenta con lo que vio el switch. Si repites la última línea con el servidor sin `--perfilado`, la laptop entra a la VLAN de impresoras como si fuera la impresora: eso es MAB solo. El proyecto trae también `python -m eap.claves_wifi`, que recorre en la terminal el camino de la MSK a la clave de cifrado, como el laboratorio de arriba.

## VLAN de invitados, de cuarentena y la regla de respaldo cuando RADIUS no responde

Un puerto con 802.1X no tiene solo dos estados, abierto o cerrado. En la práctica tiene varios destinos posibles, y cada uno responde a una situación:

| Situación | Qué hace el switch | En la sede |
|---|---|---|
| Autenticación correcta | La VLAN y el filtro que diga la respuesta | 110 empleados, 120 NOC, 130 TI y seguridad, 150 voz |
| Equipo sin suplicante, MAC registrada | MAB y la VLAN de su grupo | 140 impresoras |
| Equipo sin suplicante ni MAC registrada | **VLAN de invitados** (*guest VLAN*) | 900 invitados, solo Internet, con portal |
| Autenticación fallida | Nada, o una **VLAN de fallo** (*auth-fail VLAN*) restringida | Nada: se rechaza |
| Equipo sospechoso | **VLAN de cuarentena** por CoA (capítulo 6) | 999 cuarentena |
| RADIUS no responde | **Regla de respaldo** (*critical VLAN*): una VLAN mínima para que la gente trabaje | 110 con el filtro básico |

La última fila merece atención, porque es la que decide qué pasa un mal día. Si `aaa-1` y `aaa-2` dejan de responder (una caída del centro de datos, un corte de la red de gestión, un certificado vencido), un switch sin regla de respaldo **deja a todos afuera**: los que ya estaban adentro siguen hasta que su sesión vence, pero cualquier equipo que se conecte de nuevo queda con el puerto cerrado. En una sede de 300 personas, eso es un incidente mayor a las 8 de la mañana.

La regla de respaldo dice: «si ningún servidor RADIUS contesta, pon los puertos nuevos en esta VLAN, con estos permisos, y cuando RADIUS vuelva, autentícalos otra vez». Es una decisión de riesgo, no técnica. Abrir de más un día de falla es mejor que dejar a todos afuera, pero solo si lo que queda abierto es mínimo y si la vuelta a la normalidad es automática. En la sede, Graciela configura la VLAN 110 con el filtro de empleados básico: nadie llega a la red de gestión mientras RADIUS esté caído. Los teléfonos ya autenticados siguen en la VLAN de voz, y las impresoras se quedan donde estaban.

Hay un detalle de tiempos que confunde a la mesa de ayuda. El switch espera la respuesta EAPOL del equipo varias veces, unos 30 segundos cada vez según la configuración típica, antes de concluir que el equipo no sabe 802.1X y pasar a MAB o a la VLAN de invitados. Una impresora puede tardar más de un minuto en tener red después de enchufarla. Se puede invertir el orden (MAB primero y 802.1X después) o acortar los tiempos, y cada opción tiene su costo.

Conecta cada tipo de equipo y prueba también qué pasa con RADIUS caído.

> **Laboratorio interactivo: Abre el puerto**
>
> Conecta a un switch simulado de la sede una laptop con certificado, un teléfono IP con una computadora detrás, la impresora del piso 3 y un equipo desconocido. Mira qué método usa cada uno, cuánto tarda, a qué VLAN entra y qué ve RADIUS. Después apaga los dos servidores RADIUS y vuelve a conectar todo, con y sin regla de respaldo.
>
> Tiempos de ejemplo: tres esperas de EAPOL de 30 s antes de probar MAB y tres intentos de 5 s antes de dar por caído a RADIUS. Cada fabricante tiene sus valores y se pueden cambiar.
>
> Se usa en la página: https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html#10-lab-3

## Control de acceso a la red: perfiles, postura y CoA

802.1X responde a la pregunta «¿quién eres?». Una empresa quiere saber más antes de abrir la puerta: ¿qué equipo es?, ¿es de la empresa?, ¿tiene el antivirus al día?, ¿el sistema operativo tiene los parches?, ¿desde qué piso y a qué hora se conecta? Juntar esas respuestas y decidir con ellas es el trabajo del **control de acceso a la red** (*Network Access Control*, NAC).

Una plataforma NAC es, en el fondo, un servidor RADIUS con tres capacidades más:

- **Perfilado**: reconoce cada equipo por su comportamiento (opciones DHCP, LLDP, el fabricante de la MAC, el navegador), como en la sección de MAB.
- **Postura** (*posture*): un pequeño programa en la laptop, o una consulta a la herramienta de administración de equipos, informa si el equipo cumple las reglas de la empresa: disco cifrado, antivirus activo, parches recientes.
- **CoA** (*Change of Authorization*, cambio de autorización; [RFC 5176](https://www.rfc-editor.org/rfc/rfc5176), el capítulo 6): cuando algo cambia, la plataforma no espera a la próxima conexión. Si la postura falla o el perfilado detecta una MAC falsificada, manda un CoA al switch o al punto de acceso y el equipo pasa a cuarentena en segundos.

*Diagrama: **El control de acceso de la sede.** A la izquierda, los equipos conectados: laptops, teléfonos IP, la impresora y los equipos de invitados. En el centro, la red de la sede: los puntos de acceso y los switches, que preguntan por RADIUS y aplican VLAN y filtros. A la derecha, la plataforma de control de acceso con `aaa-1` y `aaa-2`, alimentada por tres fuentes: el directorio (quién es la persona), el perfilado (qué es el equipo) y la postura (si cumple las reglas). Abajo, las VLAN de la sede como franjas: 110, 120, 130, 140, 150, 900 y 999. Una flecha naranja de la plataforma al switch: el CoA que mueve un equipo a cuarentena.* ([ver el diagrama](https://aaramirez.github.io/radius-y-aaa/10-ochocientos-dos-uno-x.html#10-diagrama-5))

En el mercado hay plataformas de los dos tipos. **PacketFence** es una plataforma NAC libre y de código abierto que combina un servidor RADIUS (FreeRADIUS por dentro), perfilado, portal de invitados y CoA. Entre las comerciales se encuentran Cisco ISE, Aruba ClearPass, Forescout o FortiNAC, como ejemplos. Ninguna es «la que usa» la sede de Fibra Ejemplo: en este curso, el papel de NAC lo hacen `aaa-1` y `aaa-2`, y el [capítulo 15](https://aaramirez.github.io/radius-y-aaa/15-montar-los-servidores.html) monta su versión con herramientas libres.

> **Un caso real.** Un operador FTTH de la región activó 802.1X en todos los puertos de su edificio administrativo un viernes por la tarde, con la regla de «un solo equipo por puerto». El lunes, los teléfonos IP funcionaban, pero las computadoras conectadas detrás de ellos no tenían red: el switch veía dos MAC en el mismo puerto y bloqueaba la segunda. Además, las impresoras tardaban casi dos minutos en aparecer, porque el switch esperaba tres veces 30 segundos la respuesta EAPOL antes de probar MAB. La corrección fue cambiar los escritorios al modo de datos y voz, poner MAB primero en los puertos de impresoras y cámaras, y, sobre todo, hacer el cambio piso por piso, empezando en «modo monitor»: el switch autentica y registra, pero deja pasar todo, hasta que los registros muestran que nadie se quedaría afuera.

> **En la práctica.** Cuando alguien dice «enchufé el cable y no tengo red», lo primero es saber en qué estado quedó el puerto: el switch lo muestra con un comando (en casi todas las marcas, algo como «mostrar sesiones de autenticación del puerto»). Si el puerto espera EAPOL y no recibe nada, el equipo no tiene suplicante activo o no tiene el perfil. Si pasó a MAB y fue rechazado, la MAC no está registrada. Si está autorizado pero en la VLAN de invitados, la laptop no es de la empresa o perdió su certificado. Y si todos los puertos nuevos del piso quedaron cerrados a la vez, no es la laptop: es RADIUS, y hay que mirar `aaa-1` y `aaa-2` antes que cualquier otra cosa.

La idea que cierra este capítulo: **con 802.1X, la red no da acceso por estar enchufado o cerca. El puerto se abre después de autenticar, cada usuario recibe su propia clave, y lo que no sabe autenticarse entra solo a lo mínimo.**

### Pruébate

- **¿Cuáles son los tres papeles de 802.1X y quién decide?**
  Respuesta: El suplicante (el equipo que quiere entrar), el autenticador (el punto de acceso o el switch, que controla el puerto) y el servidor de autenticación (RADIUS), que es el único que decide.
- **¿Por qué EAPOL no necesita dirección IP?**
  Respuesta: Porque viaja directamente en tramas Ethernet o Wi-Fi, con su propio tipo de trama (0x888E), entre el equipo y el primer equipo de red; la dirección IP se pide recién cuando la puerta controlada se abre.
- **¿De dónde sale la PMK en WPA2-Enterprise y por qué eso hace que cada empleado tenga su propia clave?**
  Respuesta: De la MSK que deja el EAP de cada persona (los primeros 32 bytes), que es distinta en cada autenticación; con contraseña compartida, en cambio, la PMK es la misma para todos.
- **¿Qué viaja como usuario y como contraseña en MAB?**
  Respuesta: La dirección MAC del equipo en los dos campos; por eso MAB solo reconoce el equipo y no lo autentica.
- **¿Qué hace la regla de respaldo cuando RADIUS no responde?**
  Respuesta: Pone los puertos nuevos en una VLAN mínima definida de antemano para que la gente pueda trabajar, y los vuelve a autenticar cuando RADIUS vuelve.
- **¿Qué agrega una plataforma NAC a un servidor RADIUS?**
  Respuesta: Perfilado de equipos, revisión de postura (si el equipo cumple las reglas) y CoA para cambiar en caliente lo que puede hacer un equipo.

### Para investigar

*Estas preguntas no se responden en el capítulo: búscalas por tu cuenta.*

1. ¿Qué es MACsec (IEEE 802.1AE) y cómo usa 802.1X para cifrar el cable entre la computadora y el switch?
   Pista: busca «MACsec MKA 802.1X-2010».
2. ¿Qué son las opciones DHCP y por qué la lista de la opción 55 sirve para reconocer el sistema operativo de un equipo?
   Pista: busca «DHCP fingerprinting option 55».
3. ¿Qué son las direcciones MAC aleatorias de los teléfonos modernos y qué problema le crean a MAB y a los portales de invitados?
   Pista: busca «MAC randomization Wi-Fi privacy enterprise».
4. ¿Qué es GCMP-256 y en qué se diferencia de CCMP, el cifrado de WPA2?
   Pista: busca «GCMP-256 vs CCMP-128».
5. ¿Qué es la suite CNSA y por qué define el modo de 192 bits de WPA3?
   Pista: busca «CNSA suite WPA3 192-bit».

### Para saber más

- [WPA3 y la seguridad del Wi-Fi (Wi-Fi Alliance, inglés)](https://www.wi-fi.org/discover-wi-fi/security) · referencia
- [El Wi-Fi de la casa, capítulo 25 de Cómo funciona un telco](https://aaramirez.github.io/telco/25-el-wi-fi-de-la-casa.html) · lectura
- [RFC 3580: guía de uso de RADIUS con IEEE 802.1X (inglés)](https://www.rfc-editor.org/rfc/rfc3580) · norma
- [hostapd: autenticador y servidor de Wi-Fi de código abierto (inglés)](https://w1.fi/hostapd/) · herramienta
- [PacketFence: control de acceso a la red de código abierto (inglés)](https://www.packetfence.org/) · herramienta
