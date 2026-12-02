# FreeRADIUS, eapol_test, hostapd y tac_plus-ng (opcional, capítulo 15)

El resto del proyecto corre en Windows, macOS y Linux solo con Python. Esta guía es **opcional** y es para quien quiera ver los servidores de código abierto que se usan de verdad. Necesita Linux, o WSL en Windows ([instalar WSL](https://learn.microsoft.com/es-es/windows/wsl/install)), o macOS con Homebrew. Sin Docker. Todo escucha en `127.0.0.1` y usa los usuarios y secretos **de laboratorio** del curso.

> Estas configuraciones se escribieron para FreeRADIUS 3.2 (Debian y Ubuntu recientes) y tac_plus-ng; no se probaron en la máquina donde se preparó el curso. Si tu versión se queja, la salida de `freeradius -X` dice en qué línea.

## 1. FreeRADIUS

**Debian, Ubuntu o WSL:**

```
sudo apt update
sudo apt install freeradius freeradius-utils eapoltest
```

**macOS** ([fórmula de Homebrew](https://formulae.brew.sh/formula/freeradius-server)): `brew install freeradius-server`. Las rutas cambian a `$(brew --prefix)/etc/raddb/` y el programa se llama `radiusd`. `eapol_test` no viene en Homebrew: en macOS haz solo las pruebas con `radtest` y `radclient`.

Agrega los clientes y los usuarios del curso (Debian y Ubuntu):

```
sudo sh -c 'cat clients.conf >> /etc/freeradius/3.0/clients.conf'
sudo sh -c 'cat authorize /etc/freeradius/3.0/mods-config/files/authorize > /tmp/authorize && mv /tmp/authorize /etc/freeradius/3.0/mods-config/files/authorize'
sudo systemctl stop freeradius
sudo freeradius -X
```

`freeradius -X` lo deja en primer plano y muestra cada pedido por dentro. En otra terminal:

```
radtest graciela graciela-lab-2026 127.0.0.1 0 testing123
radtest -t chap graciela graciela-lab-2026 127.0.0.1 0 testing123
radtest -t mschap beatriz beatriz-lab-2026 127.0.0.1 0 testing123
echo 'User-Name = "graciela", User-Password = "graciela-lab-2026", Message-Authenticator = 0x00' | radclient -x 127.0.0.1 auth testing123
```

**Qué observar:** en la terminal de `freeradius -X`, el pedido pasa por `authorize` (el módulo `files` encuentra a graciela y agrega la VLAN), `authenticate` (PAP, CHAP o MS-CHAPv2) y `post-auth`; el `Access-Accept` trae los tres `Tunnel-*`. Es el mismo recorrido que muestra `python -m radius.servidor --detalle`. Si mandas un pedido sin `Message-Authenticator`, `require_message_authenticator = yes` hace que el servidor lo descarte, como `--exigir-ma`.

## 2. EAP con eapol_test

`eapol_test` (del proyecto [wpa_supplicant](https://w1.fi/wpa_supplicant/)) hace de laptop y de punto de acceso a la vez: es la forma de probar EAP sin hardware Wi-Fi. FreeRADIUS trae EAP activado con certificados de prueba en `/etc/freeradius/3.0/certs/`.

```
eapol_test -c eapol_test-peap.conf -a 127.0.0.1 -s testing123
```

Para EAP-TLS hacen falta los certificados de cliente de prueba de FreeRADIUS (`cd /etc/freeradius/3.0/certs && sudo make client`):

```
eapol_test -c eapol_test-tls.conf -a 127.0.0.1 -s testing123
```

**Qué observar:** `SUCCESS` al final, las rondas de `Access-Challenge` con los fragmentos de TLS (como en `python -m eap.recorrido_tls`) y la `MSK` que imprime `eapol_test`. Quita `ca_cert` del archivo de PEAP y mira que sigue funcionando: eso es exactamente lo que aprovecha un punto de acceso falso.

## 3. hostapd (solo Linux con Wi-Fi o radios virtuales)

[hostapd](https://w1.fi/hostapd/) convierte una tarjeta Wi-Fi en un punto de acceso WPA2-Enterprise que le pregunta a FreeRADIUS. Sin tarjeta, Linux puede crear radios virtuales (`sudo modprobe mac80211_hwsim radios=2`). No funciona en WSL ni en macOS.

```
sudo hostapd hostapd.conf
```

Cambia `interface=` por el nombre de tu interfaz (`iw dev` la muestra) y conéctate desde otro equipo, o desde la segunda radio virtual con `wpa_supplicant`.

## 4. tac_plus-ng

[tac_plus-ng](https://github.com/MarcJHuber/event-driven-servers) es un servidor TACACS+ de código abierto. Se compila desde el código fuente (sigue el README del repositorio). Con él instalado:

```
tac_plus-ng -P tac_plus-ng.cfg
tac_plus-ng tac_plus-ng.cfg
```

En otra terminal, desde la carpeta `aaa-ejemplo` y con el entorno de Python activado:

```
python -m tacacs.cliente --usuario daniela --clave daniela-lab-2026 --equipo OLT-NORTE-1 "show version" "configure terminal"
python -m tacacs.cliente --usuario rodrigo --clave rodrigo-lab-2026 --equipo AGR-NORTE-1 "configure terminal" "reload"
```

**Qué observar:** el mismo cliente del curso habla con un servidor de verdad: la operadora no puede configurar y el ingeniero no puede reiniciar.

## 5. Para seguir

- [Documentación de FreeRADIUS](https://www.freeradius.org/documentation/): `sites-available/default` (las secciones `authorize`, `authenticate`, `post-auth` y `accounting`), `mods-available/eap` y `mods-available/ldap`.
- [radsecproxy](https://github.com/radsecproxy/radsecproxy): una pasarela RadSec (RADIUS sobre TLS) para equipos que solo hablan UDP (capítulo 07).
