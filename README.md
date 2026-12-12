# FarmGod

Addon de sesiones de farmeo para WoW Forever (en CurseForge: proyecto 1818570, autor **wowforeverplus**), hermano de HunterGod y MageGod, con la misma ventana de opciones en dorado. Sirve para cualquier clase: minería, herboristería, desuello, pesca o matar bichos.

- **Sesiones**: empieza sola al despojar o recolectar algo (o con el botón de play), se pausa, se reanuda, se termina (va al historial) o se pone a cero. Si lo activas en las opciones (viene apagado desde la 1.0.1, para que el oro por hora cuente el tiempo real), se pausa sola tras un rato sin despojar nada (10 minutos), quita ese rato de su tiempo y sigue con el próximo botín. Aguanta un `/reload` o salir del juego; el tiempo desconectado no cuenta.
- **Lo que vale**: el oro despojado y el botín por familias (objetos grises, menas y gemas, hierbas, cuero y pieles, telas, elementales, carne y pescado, encantamiento, otros materiales, recetas, equipo verde, equipo azul y épico, otros), la más valiosa primero, con oro por hora. Al pasar el ratón por una familia salen sus objetos, cuántos y lo que vale cada uno.
- **Precios**: de Auctionator o de TSM (los dos están instalados en Forever; TSM trae datos de Forever-EU de su aplicación). Se leen cada vez, no se guardan: después de escanear la casa de subastas, la sesión y el historial valen con los precios nuevos, y al cerrar la casa de subastas dice cuánto vale ahora la sesión. Los grises, lo que se liga al recogerlo y el equipo verde van por lo que paga un vendedor: en subasta los verdes se anuncian caros, muchos no se venden y el precio por ID no distingue el sufijo (del Oso, del Mono). El equipo azul y épico va a precio de subasta, que es más fiable. Se cambia por familia en la pestaña Familias. Opciones: fuente (Auctionator y luego TSM, solo uno, o solo vendedor), qué precio de TSM, lo mejor entre subasta y vendedor, descontar el 5% de la casa de subastas, y para cada familia si va por subasta, por vendedor o no cuenta.
- **Bichos matados**: una calavera pequeña con el número en la barra de título, junto al reloj, que se ve también con la ventana plegada. Al pasar el ratón: por hora, cuántos despojaste y cuánto vale cada bicho. Forever cierra el registro de combate, pero avisa de una muerte de tres maneras: su evento `PARTY_KILL` (golpes de gracia tuyos o de tu grupo; en mazmorras no dice quién murió, pero llega), "¡Has matado a X!" y "X muere, ganas N de experiencia". Los avisos de maneras distintas en el mismo segundo y medio son la misma muerte. Si el juego no dijera nada, cuenta al menos los bichos que despojas.
- **Reputación**: con la ventana desplegada y bajo las familias, hasta 3 facciones con las que has ganado reputación en la sesión.
  - Cada una sale en el color de su nivel, con lo ganado, lo que da por hora y una barrita de cuánto llevas del nivel.
  - Al pasar el ratón: dónde estás (Amistoso 800/6.000), cuánto falta para el siguiente nivel y cuánto tardarías a ese ritmo.
  - También sale en la jornada y en los tooltips del historial.
  - Se lee de las propias facciones del juego, comparando lo que tienes con lo que había, y no de los mensajes del chat. Tras cada pantalla de carga espera 5 segundos antes de contar: en ese rato el juego va rellenando las facciones, y la primera versión contaba eso como reputación ganada.
- **Contadores**: abajo, nodos de minería, hierbas, desuellos, peces, robos, experiencia por hora y subidas de habilidad.
- **Mazmorras**: cuenta igual. Tu botín (también lo que ganas en las tiradas), tu parte del oro en grupo y las muertes de todo el grupo. El equipo verde va por lo que paga un vendedor y el azul y épico a precio de subasta (salvo el que se liga al recogerlo, a vendedor); se cambia en Familias. Si una sesión empieza dentro, el historial la guarda con el nombre de la mazmorra. Si no quieres que un jefe largo o un wipe la pausen por inactividad, sube los minutos de la pausa o ponlos a 0.
- **Objetivos**: "40 menas de torio, 60 de cuero grueso, 2 cristales arcanos". Cuentan lo que llevas en las bolsas (y en el banco, si quieres), como los objetivos de una misión: salen en la ventana con su barra, cada paso aparece en amarillo en el centro de la pantalla y, al cumplirlo, en verde con el sonido de las misiones. Al pasar el ratón dice cuánto llevas de ese objeto en la sesión y cuánto tardarías en el resto a ese ritmo. Se ponen en la pestaña Objetivos (arrastrando el objeto, con Mayús+clic o escribiendo su nombre o su ID) o con `/farmgod objetivo 40 [Mena de torio]`.
- **Notas a jugadores**: "Farmer", "Bot"… para saber quién farmea tu capa. Un jugador con nota que ves (su placa de nombre, tu objetivo o el ratón encima) está en tu capa: lo dice en el chat, en naranja en el centro de la pantalla y con el sonido de aviso de banda (no repite al mismo en 5 minutos), y la ventana de la sesión lista abajo a los vistos en los últimos 10 minutos ("En tu capa: Yamcha Pérez (Farmer) 2 min"). El cambio de capa de Forever (`SHARD_TRANSFER`) vacía esa lista; `/farmgod capa` lo hace a mano. La nota sale también en su tooltip. Se ponen con clic derecho en el jugador (su retrato, el de tu objetivo o su nombre en el chat), seleccionándolo y `/farmgod nota Farmer`, o en la pestaña Notas. Valen para todos tus personajes. En Forever los nombres son "Nombre Apellido" sin reino (lo midió LayerSwap); en combate Forever puede esconderlos y entonces no se leen. Para ver de lejos a los de tu facción hacen falta las placas de aliados (Mayús+V).
- **Coste de fabricación en los tooltips** (desde la 1.1.0): para cualquier objeto que haga una profesión, aunque no la tenga ningún personaje.
  - El coste de sus materiales con los precios de FarmGod. Cada material va a lo más barato entre la subasta y un vendedor que lo venda: el vendedor sale de la caché de vendedores de Auctionator o de `VendorBuy` de TSM.
  - La diferencia con su precio en subasta, en verde si sale más barato fabricarlo y en rojo si no.
  - La profesión y el nivel, y el coste por unidad si la receta crea varios.
  - Con Mayús, el desglose de los materiales; un material sin precio sale como "sin precio".
  - Si un objeto tiene varias recetas, coge la más barata con todos los precios.
  - Las recetas están en `FarmGod/Recipes.lua`, que genera `tools/gen_recipes.py` con los datos de AtlasLoot Forever (AtlasLootClassic, GPL): solo su tabla Classic, que incluye las recetas propias de Forever. Son 2.010 objetos. Se comprobaron tres recetas contra Wowhead Forever: Fundir bronce, Agua de fuego destilada y Cuero basto (6 de cuero grueso). En el juego no hace falta AtlasLoot ni ningún addon de recetas.
  - Se apaga en la pestaña Precios.
- **Recolección** (pestaña propia, desde la 1.2.0):
  - **Alternar rastreos** (`TrackSwap.lua`): enciende cada pocos segundos el que esté apagado de Buscar hierbas y Buscar minerales, con `C_Minimap.SetTracking`, que en Forever funciona sin clic.
    - Cada cambio gasta un tiempo de reutilización global, así que solo actúa fuera de combate, sin lanzar ni despojar, vivo, sin vuelo, en el mundo abierto y, por opción, solo en movimiento (por defecto) o montado.
    - Si Forever deja los dos encendidos a la vez, se quedan y deja de alternar.
    - Viene apagado; se enciende con `/farmgod alternar` o con una tecla.
  - **HUD** (`Hud.lua`): saca el minimapa de su esquina, lo pone en grande en el centro (un % del alto de la pantalla) y le pone una máscara propia (`media/hud_*.tga`, de `tools/make_hud.py`) para ocultar o atenuar el mapa bajo los nodos.
    - Oculta los botones del minimapa y la esquina mientras está abierto. Los puntos de GatherMate2 se recolocan solos con el tamaño del minimapa.
    - Al cerrarlo, todo vuelve como estaba: padre, anclajes, tamaño, escala, alfa, capa, ratón y máscara (la redonda del juego si no se puede leer la que tenía).
    - Se abre con una tecla (`Bindings.xml`), con `/farmgod hud` o con el clic central en el botón del minimapa.
  - **Brillo** (`Glow.lua`, desde la 1.3.0): ilumina lo que tienes cerca (filones, hierbas, cofres y objetos de misión), como hace Lueur, pero con código e imágenes propios (`media/glow_*.tga`, de `tools/make_glow.py`). Lueur no tiene licencia, así que no se copia nada suyo.
    - Usa el objetivo de interacción del juego, la unidad `softinteract`. Cambia unas CVars del soft targeting para que el juego le dé placa de nombre, y pone la luz en esa placa. Por eso brilla un objeto cada vez, el que cogería la tecla de interactuar, y solo hasta 15 m: Forever lo suelta más lejos.
    - Qué es lo dice el cursor que el juego pondría encima (`SetUnitCursorTexture` contra `GetFileIDFromPath("Interface\\Cursor\\…")`): Mine, GatherHerbs, Quest… Con "Unable" delante sale en gris. Los cofres se reconocen por el nombre, y los objetos de misión también con `C_QuestLog.UnitIsRelatedToActiveQuest`.
    - Guarda tus valores en `FarmGodDB.glowSaved` y te los devuelve al apagarlo y al salir del juego. En combate espera a que acabe. Si Lueur está cargado, no toca nada.
    - `SoftTargetNameplateInteract` da placa a lo que use la tecla de interactuar, también a los PNJ y a los cuerpos que se pueden despojar o desollar, y con barra de vida (12 dic 2026, "activa las barras de vida de los npc"). Desde la 1.5.4 (`ObjectPlates`) se pone a 0 cuando el objetivo es una criatura o un cuerpo (`UnitIsGameObject` false y `UnitExists` true), y a 1 cuando es un objeto; sin nada delante se queda como estaba. En combate no se puede cambiar: se apaga en `PLAYER_REGEN_DISABLED`, cuando aún se puede (el bloqueo empieza después del evento), y vuelve al acabar. Mientras dura el combate no brilla nada y la pestaña lo dice (`GLOW_FIGHT`).
    - Un objeto del mundo no "existe" para `UnitExists("softinteract")`, que da false: lo que dice que está ahí es `UnitIsGameObject`. La 1.3.0 miraba `UnitExists` y no iluminaba nada. Si `GetNamePlateForUnit("softinteract")` no da placa, la busca entre las placas en pantalla (`NAME_PLATE_UNIT_ADDED`). El cursor puede llegar como número de archivo, como ruta o como atlas.
    - Viene encendido desde la 1.3.1, con la luz al 30 % (`db.glow.alpha`). La 1.3.0 lo traía apagado y lo guardó así, por eso la versión 4 de los ajustes lo enciende una vez.
    - Desde la 1.4.0 también ilumina "cualquier otra cosa que se pueda usar" (`db.glow.other`, en violeta), como Lueur. Antes venía apagado y no salía nada sobre un objeto del suelo en el desierto (2 dic 2026); la versión 5 de los ajustes lo enciende una vez. Cada luz se dibuja dos veces: la mitad sumada (ADD, que se ve en suelo oscuro) y la otra mitad como tinte (BLEND, que se ve en arena y nieve, donde sumar luz apenas cambia nada). En suelo oscuro, las dos juntas son como la luz sumada entera.
    - **Color de subida** (desde la 1.4.0, `db.glow.colours = "skill"`): el ID del objeto sale del sexto trozo de su GUID y `Nodes.lua` dice qué nivel pide. Tu nivel sale de `GetSkillLineInfo` (por el nombre en inglés y en el idioma del cliente, más lo que suma el equipo) y de la línea "Tu habilidad en Minería ha aumentado a N". Naranja hasta 25 por encima, amarillo hasta 50, verde hasta 100, gris después, rojo si no llegas. A 300 ya no hay nada que aprender: vuelve a los colores por tipo.
    - **Lo valioso** (`db.glow.rich`, 3 de oro): el objeto principal del nodo (de `Nodes.lua`) valorado como en la sesión, o uno de la lista de avisos. Sale más grande, con más luz, con aros y con el sonido de aviso de banda.
  - **Datos de los nodos** (`Nodes.lua`): 90 nodos (hierbas y filones) con su ID, el nivel que piden y el objeto que dan. Los objetos y lo que dan salen de la base de datos Classic de cmangos (GPL); el nivel, de los tooltips de Wowhead Classic y Forever, comprobados uno a uno el 2026-12-02. Se quitaron siete objetos de misión que piden Herboristería 1 y un filón de arcanita sin usar. Las listas de Wowhead no se dejan leer (protección contra bots); sus tooltips sí.
  - La brújula del HUD giraba al revés con el minimapa giratorio (restaba la orientación en vez de sumarla): arreglado en la 1.4.0.
- **Rendimiento** (`Stats.lua`, desde la 1.4.0): cada sesión guarda su botín por zona (con el tiempo en cada una), por origen (`ns.LootSource`: la ventana de botín abierta; minería, hierbas, desuello, pesca, robos, bichos u otro) y por bicho (el ID del `Creature-…` y su nombre si es tu objetivo, el ratón o el objetivo de interacción). El tiempo va a la zona cada 5 segundos, al cambiar de zona y al pausar o terminar (`s.mark`). Las sesiones de antes no tienen nada de esto: una que siga abierta desde la 1.3.x empieza a contar desde ahí.
- **Bolsas** (`Bags.lua`): los huecos libres de las bolsas normales (no las de un solo tipo), cuándo se llenan al ritmo de la sesión (en cuanto se han ido 2 huecos y pasado 2 minutos; si se vacían, vuelve a empezar) y un aviso al quedar 4 y al llenarse.
- **Una sola bolsa en el menú** (`MenuBag.lua`, pedido el 2 dic 2026; `db.bags.menu`, encendido por defecto desde la 1.4.1, porque en la 1.4.0 venía apagado y no salía; la versión 6 de los ajustes lo enciende una vez y el chat lo dice al entrar; `/farmgod bolsa` o `bolsas`): la barra de bolsas de Forever no se pliega (`BagsBar.hideExpandToggle`). Con esto, la mochila del juego (`MainMenuBarBackpackButton`, al 80 %) pasa a un marco propio hijo de `MicroMenu`, después de su último botón según la orientación y el orden del Edit Mode, y `MicroMenu.BorderArt` se ensancha por ese lado para que quede dentro. `BagsBar` va a un padre oculto. Las demás bolsas y el llavero van a un marco propio que sale encima al pasar el ratón por la mochila o al llevar en el cursor una bolsa o un carcaj (`INVTYPE_BAG`/`INVTYPE_QUIVER`), y se va 0,4 s después.
    - No se llama a nada de Blizzard ni se escribe en sus tablas (nada de `AddButton`, `layoutIndex` ni `Layout()`), porque el Edit Mode corre código seguro y un valor de un addon leído ahí contamina las barras de acción. Solo hay `hooksecurefunc` sobre `MicroMenu.Layout` y `MainMenuBarBackpackButton.SetPoint` (cuando el juego vuelve a colocar su barra, la mochila vuelve al menú). Al apagarlo, la cadena de `BagsBar` se rehace a mano con su `isHorizontal`, `direction` y `bagPadding`.
    - En vehículo o en un duelo de mascotas (`MicroMenu` con otro padre) la bolsa se esconde. En combate, si algo está protegido, espera a `PLAYER_REGEN_ENABLED`. Con Bartender4, Dominos, ElvUI, NDui o DragonflightUI no hace nada.
    - El código de Blizzard de Forever es la rama `forever` de github.com/Gethe/wow-ui-source (tipo de juego "camelot", interfaz Mainline).
- **Vendedor** (`Vendor.lua`): botón junto al vendedor (`UIPanelButtonTemplate`, a la derecha de `MerchantFrame`) que vende los grises de uno en uno cada 0,15 s; si cierras el vendedor, para. Opcional: venderlos solos al abrirlo (viene apagado).
- **Banquero** (`Mail.lua`): botón junto al buzón que manda al personaje que digas las familias que marques, sin nada ligado ni bloqueado: hasta 12 objetos por carta (`ClickSendMailItemButton` y `SendMail`) y una carta por clic, para no depender de que el juego deje enviar varias seguidas. Mira todas las bolsas que llevas, también la de componentes (la bolsa 5, `ns.LastBag()`): hasta la 1.4.3 se la saltaba, y allí Forever guarda las hierbas y la tela (4 dic 2026).
- **Compartir** (`Share.lua`): una línea en el chat de la banda, el grupo o la hermandad (o el canal que elijas) con el tiempo, lo que vale, por hora, nodos, bichos y los mejores objetos como enlaces mientras quepan en 255 caracteres. El dinero va en texto (12g 34s / 12o 34p): el chat quita los iconos.
- **Avisos de objetos** (`Watch.lua`, `FarmGodDB.watch`, para toda la cuenta): al despojar uno, una línea en el chat, su nombre en morado en el centro de la pantalla y el sonido de aviso de banda, haya sesión o no.
- **Aviso de botín gordo**: en el chat, lo que valga 5 de oro o más (se cambia en las opciones).
- **Jornada**: el resumen de todo lo que juegas, haya sesión o no. Cuenta desde que te conectas hasta que pasas más de 3 horas desconectado (se cambia, y se puede empezar otra a mano). Incluye:
  - el oro ganado de verdad (el que tienes ahora menos el que tenías al empezar) y por hora jugada;
  - de dónde vino: oro despojado, misiones, ventas a vendedor, correo, comercio, subasta;
  - a dónde fue: compras y reparaciones, envíos, subasta, instructores, vuelos;
  - aparte, el botín a precios de hoy (lo que ya vendiste está en el oro: no se suman);
  - bichos, nodos, misiones, experiencia, sesiones de farmeo y zonas.

  El oro se reparte según la ventana que estaba abierta al moverse (la del botín, el vendedor, el buzón…). Están la pestaña Jornada con las 20 anteriores, `/farmgod jornada` y una línea en el botón del minimapa.
- **Historial**: las últimas 30 sesiones por personaje, con sus familias, valoradas con los precios de hoy.

## Cómo cuenta

- El botín, de las líneas "Recibes botín" del chat, construidas con las frases del propio juego (vale en cualquier idioma). No cuenta lo que recibe otro ni lo que te dan (misiones, compras).
- El oro, de las líneas de "Despojas X de oro" (también con los iconos de monedas); en grupo, tu parte, sin lo que va al banco de hermandad.
- Los nodos, por el nombre del hechizo al recolectar (Forever tiene varios ID para cada uno: 2575 Minería, 2366 Herboristería, 8613 Desuello; los saqué de `ForeverAuras/SpellNameData.lua` y de GatherMate2). Los peces, porque el botín es de pesca. Los bichos, por el botín de un `Creature-...` que no viene de un nodo, sin repetir el mismo cuerpo.
- Las familias, por la clase y subclase del objeto en el juego y, para los materiales del clásico, por una lista de IDs, por si Forever guarda alguno en otro sitio.

## En Forever

Registrar un evento que el cliente no tiene da un error, y ese error corta el resto del archivo. El 2026-11-20 le pasó a `Session.lua`: tras entrar al juego, la sesión no leía el botín y el reloj no avanzaba. Desde entonces todos los eventos van por `ns.Listen`, que se salta el que falte y lo apunta para `/farmgod eventos`. Las pruebas comprueban que ningún archivo registra eventos de otra forma y cargan el addon en un cliente al que le faltan varios.

## Carpetas

- `FarmGod/`: el addon tal como se instala en `_forever_\Interface\AddOns`. En este PC esa carpeta es una unión (junction) a esta, así que los cambios llegan al juego sin copiar nada: con `/reload` basta. Un `/reload` también carga los archivos nuevos: el 2026-11-20 cargó `Day.lua` y `Rep.lua`, creados con el juego abierto.
- `tools/`: `test_addon.py` (pruebas con lupa), `gen_recipes.py` (las recetas, desde AtlasLoot Forever) y `make_logo.py` (logo, icono del minimapa y los iconos blancos de los botones de la ventana; necesita pillow).
- `curseforge/`: logo, descripción y registro de cambios para la página del proyecto.
- `release/`: los zips que se suben a CurseForge (no van al repositorio).
- `.github/workflows/release.yml`: la publicación al subir una etiqueta.

## Sacar una versión nueva

1. Cambia `## Version:` en `FarmGod/FarmGod.toc` y añade su entrada en `curseforge/changelog.md` (en inglés, como la descripción de `curseforge/description.md`).
2. Pasa las pruebas en los dos idiomas.
3. Haz commit, crea la etiqueta `v<versión>` y súbela: `git tag v1.0.1` y `git push origin main v1.0.1`.
4. GitHub Actions (`.github/workflows/release.yml`) prueba el addon y lo sube a CurseForge con su nota de cambios. Lo hace `tools/publish.py`, con el proyecto de `## X-Curse-Project-ID` del TOC y la clave de CurseForge en el secreto `CF_API_KEY` del repositorio.
5. Para ver el zip sin subirlo: `python -I tools/build_zip.py`, o `python -I tools/publish.py --dry-run`.

## Probar

`python -I tools/test_addon.py FarmGod enUS` y lo mismo con `esES`.

## Comandos

`/farmgod` (o `/farmeo`) abre las opciones. `empezar | pausa | terminar | reiniciar`, `informe`, `objetivo 40 [objeto]`, `nota Farmer` (a tu objetivo; `nota quitar`, o sola para la lista), `capa`, `historial`, `precios`, `mostrar`, `desbloquear | bloquear`, `boton`, `jornada`, `hud`, `alternar`, `brillo`, `aviso [objeto]`, `compartir [hermandad | grupo | decir]`, `vender`, `bolsa`, `banco`, `eventos` (los eventos que este cliente no tiene) y `ayuda`. En inglés: `start | pause | stop | reset`, `report`, `goal`, `note`, `layer`, `history`, `prices`, `show`, `unlock | lock`, `button`, `day`, `hud`, `swap`, `glow`, `alert`, `share`, `sell`, `bag`, `bank`, `events`, `help`.

El botón del minimapa: clic izquierdo muestra u oculta la ventana, Mayús+clic empieza o pausa, clic derecho abre las opciones.
