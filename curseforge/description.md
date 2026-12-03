# FarmGod

*Farming tracker for WoW Forever · Tracker de farmeo para WoW Forever*

> ⚠️ **Needs a price addon: [Auctionator](https://www.curseforge.com/wow/addons/auctionator) or [TradeSkillMaster](https://www.curseforge.com/wow/addons/tradeskill-master)** for auction house prices. Without one, FarmGod still works, but values your loot at what a vendor pays.
>
> ⚠️ **Necesita un addon de precios: [Auctionator](https://www.curseforge.com/wow/addons/auctionator) o [TradeSkillMaster](https://www.curseforge.com/wow/addons/tradeskill-master)** para los precios de la casa de subastas. Sin ninguno, FarmGod funciona igual, pero valora el botín a lo que paga un vendedor.

### At a glance

- 💰 **Gold earned farming**: mining, skinning, herbalism, fishing… and killing mobs, valued with Auctionator or TSM prices
- ⭐ **Reputation gained**
- 💀 **Kills**
- 📈 **Experience**
- 👀 **Mark players who are also farming**: you're told when they show up, so you know when to change layer
- 📜 **Track the materials you need**, like a quest's objectives ("40 Thorium Ore")
- 🔨 **Crafting cost in any item's tooltip**, against its auction price, even for professions you don't have
- 🌿 **Herbs and minerals at once**: Find Herbs and Find Minerals by turns, and a **gathering HUD** with the minimap big and see-through
- ✨ **What's near you lights up**: veins, herbs, chests and quest objects glow softly as you get close, in the colour of your chance of a skill-up, and brighter when they're valuable
- 🗺️ **Map of your nodes** (off by default): the veins and herbs you've gathered, with a route through them, on the world map, the minimap and the HUD
- 📊 **Where the gold comes from**: gold per hour by zone, by source and by mob
- 🎒 **Bags, merchants and mail**: when your bags will be full, your greys sold with a click, materials sent to your bank character
- 🔔 **Alerts** for the items you want, and your session shared in the chat
- 🕒 **Gold per hour**, and a summary of your whole playing day

### De un vistazo

- 💰 **Oro ganado farmeando**: minería, desuello, herboristería, pesca… y matando bichos, valorado con los precios de Auctionator o TSM
- ⭐ **Reputación ganada**
- 💀 **Bichos matados (kills)**
- 📈 **Experiencia**
- 👀 **Marca a los jugadores que también están farmeando**: te avisa cuando aparecen, para saber cuándo cambiar de capa (layer)
- 📜 **Sigue los materiales que necesitas**, como si fueran los objetivos de una misión ("40 menas de torio")
- 🔨 **Coste de fabricación en el tooltip de cualquier objeto**, frente a su precio en subasta, aunque no tengas la profesión
- 🌿 **Hierbas y minerales a la vez**: Buscar hierbas y Buscar minerales por turnos, y un **HUD de recolección** con el minimapa en grande y transparente
- ✨ **Lo que tienes cerca brilla**: filones, hierbas, cofres y objetos de misión se iluminan suavemente al acercarte, del color de lo que te pueden subir la profesión, y con más fuerza si valen mucho
- 🗺️ **Mapa de tus nodos** (apagado de inicio): los filones y hierbas que has recogido, con una ruta que los une, en el mapa del mundo, el minimapa y el HUD
- 📊 **De dónde sale el oro**: oro por hora por zona, por origen y por bicho
- 🎒 **Bolsas, vendedores y correo**: cuándo se llenan tus bolsas, los grises vendidos con un clic y los materiales enviados a tu banquero
- 🔔 **Avisos** de los objetos que quieras, y tu sesión compartida en el chat
- 🕒 **Oro por hora**, y un resumen de toda tu jornada de juego

Everything is set up from the **minimap button** or `/farmgod`. English and Spanish.
Todo se configura desde el **botón del minimapa** o con `/farmgod`. En inglés y en español.

---

## In detail

### The session window

- The time, what the session is worth and your **gold per hour**. Fold it down to just that line if you like it clean.
- Your loot by family, the most valuable first: grey items, ores and gems, herbs, leather and hides, cloth, elementals, meat and fish, enchanting, other materials, recipes, green gear, blue and epic gear. Hover a family to see each item, how many and what it's worth.
- A small **kill counter** in the title bar. Hover it for kills an hour and gold a kill.
- **Reputation** gained with each faction, an hour, with a bar for your standing. Hover it for how long until the next standing at your pace.
- Nodes mined, herbs picked, skins, fish, XP an hour and skill-ups at the foot.
- The session starts by itself when you loot or gather something. It survives a /reload or a logout, and the time you're logged out doesn't count. If you want, it can also pause by itself when you loot nothing for a while (off by default, so your gold per hour counts the real time).

### Prices

- Auctionator, then TSM (DBMarket, or the price source you choose), or vendor prices only.
- Prices are read each time, never stored. Scan the auction house and your session (and your history) is worth today's prices. Close the auction house and FarmGod tells you what the session is worth now.
- For each family: auction price, vendor price or not counted. Green gear goes at vendor price by default, because greens are listed high and rarely sell. Blues and epics go at auction price. Grey items and items bound on pickup always go at what a vendor pays.
- Optionally take off the auction house's 5% cut, and use the better of the auction and vendor prices.

### Goals, like quest objectives

"40 Thorium Ore, 60 Thick Leather, 2 Arcane Crystals".
- Goals count what's in your bags (and your bank, if you want), with a bar in the window.
- Each step shows in yellow in the middle of the screen, as quest objectives do, and in green with the quest sound when a goal is met.
- Hover one to see how long the rest would take at your pace.
- Set them by dragging the item, shift-clicking it, typing its name, or with `/farmgod goal 40 [Thorium Ore]`.

### Your playing day

A summary of everything you play, session or not, until you've been away a few hours:
- the real **gold made** (what you have now against what you had) and per hour played;
- where it came from: looted gold, quests, vendors, mail, the auction house, trades;
- where it went: repairs and purchases, flights, trainers, the auction house;
- the loot you got, at today's prices;
- kills, nodes, quests, XP, reputation and the zones you played in.

Past days are kept, so you know what that six-hour evening of dungeons, farming and quests was really worth.

### Crafting cost in item tooltips

- Hover any item a profession makes: its **crafting cost** with your prices, and how much **cheaper (green) or dearer (red)** that is than its auction price.
- The profession and skill it takes (Leatherworking 300…), and the cost per unit when the recipe makes several.
- Hold **Shift** for each material: how many × its price. Each material goes at the cheaper of the auction house and a vendor that sells it (thread, vials, flux…). A material with no price shows "no price" instead of a wrong total.
- It works for professions none of your characters has, and with no recipe addon. The recipes come with FarmGod, from AtlasLoot Forever's data, including the ones Forever added. When an item has several recipes, it takes the cheapest.

### Gathering

- **Herbs and minerals together**: Find Herbs and Find Minerals by turns, every few seconds. Each change costs a global cooldown, so only out of combat, not while casting or looting, in the open world and, if you want, only while moving or mounted. If Forever lets both stay on, both stay on.
- **Gathering HUD**: the minimap big and see-through in the middle of the screen. The nodes it tracks, and GatherMate2's, lie around you where they are, with N, E, S and W around it. Choose its size, the nodes' opacity and how much of the map shows under them. Open it with a key, `/farmgod hud` or a middle click on the minimap button.
- **What's near you lights up**: ore veins, herbs, chests, quest objects and anything else you can use glow softly as you get close, each in its colour, and in grey what you can't gather yet. It's on from the start, as a faint halo. Choose a halo, rings or a beam, its size and how bright it is, and a sound if you want one, or turn it off in the Gathering tab or with `/farmgod glow`. It uses the game's interact target: one thing at a time, the one your interact key would use, up to 15 m. If you use Lueur, FarmGod leaves this to it.
- **Skill-up colours**: veins and herbs glow orange, yellow, green or grey by your chance of a skill-up, as recipes do, and red when you can't gather them yet. What your gear adds counts. Or by what they are, if you'd rather.
- **Valuable things**: a vein or herb whose item is worth 3 gold or more (you choose), or gives an item on your alert list, glows bigger and brighter, with rings and a sound of its own.
- **Map of your nodes** (off by default; tick it in the Gathering tab): each vein and herb you gather is noted where you stood, for all your characters. On the world map they come with a route through them; on the minimap and the HUD, the ones around you. The ones you emptied lately show in grey with the minutes since, until you change layer: on another one they're full. On the minimap they're a ring, so you still see the game's dot if one grows back. With GatherMate2 on, FarmGod leaves the known ones to it.

### Where the gold comes from

Each session notes where its loot came from. The Earnings tab adds it up over your sessions, at today's prices:
- **By zone**: gold per hour in each one, counting only the time you spent there.
- **By source**: mining, herbs, skinning, fishing, pickpocketing and mobs, with what a vein, a herb or a mob is worth.
- **By mob**: the ones that pay best, and what each one leaves.

### Bags, merchants and mail

- **Bags**: free slots at the foot of the window and when they'll be full at your pace; a warning when only a few are left, and when they're full.
- **One bag in the menu bar**: your backpack at the end of the game's menu bar, instead of the whole bag bar; the other bags and the key ring come out over it when you need them. On by default; `/farmgod bag` gives you the bag bar back.
- **Your greys sold** with a button next to the merchant, or by themselves when you open one.
- **To your bank character**: a button next to the mailbox sends it the families you choose, 12 items a letter.
- **Item alerts**: the items you want to be told of when they drop, whatever they're worth: a sound and their name in the middle of the screen.
- **Share your session** in your group's or guild's chat: its time, what it's worth, gold per hour and its best loot.

### Player notes: who's farming your layer

- Note a player ("Farmer", "Bot"…) from their right-click menu, or with `/farmgod note Farmer` on your target.
- When a noted player shows up near you (their nameplate, your target or your mouse), FarmGod tells you they're on your layer, and the window lists who was seen lately.
- Changing layer clears the list. The note also shows in their tooltip.

### Also

- The history of your last 30 sessions, at today's prices.
- A chat message when something you loot is worth 5 gold or more (you set how much).
- Works in dungeons too: your loot and rolls won, your share of the gold, and your group's kills.

Made for WoW Forever (game version 1.60.1). Forever hides some things from addons in combat and leaves out some game events: FarmGod works around both. Recipes from AtlasLoot Forever (GPL), with thanks.

---

## En detalle

### La ventana de la sesión

- El tiempo, lo que vale la sesión y tu **oro por hora**. Si la quieres limpia, pliégala y se queda solo esa línea.
- Tu botín por familias, la más valiosa primero: objetos grises, menas y gemas, hierbas, cuero y pieles, telas, elementales, carne y pescado, encantamiento, otros materiales, recetas, equipo verde, equipo azul y épico. Pasa el ratón por una familia para ver cada objeto, cuántos llevas y lo que vale.
- Un **contador de bichos matados** pequeño en la barra de título. Al pasar el ratón: bichos por hora y oro por bicho.
- La **reputación** ganada con cada facción, por hora, con una barra de tu nivel. Al pasar el ratón: cuánto tardarías en el siguiente nivel a tu ritmo.
- Abajo: nodos de minería, hierbas, pieles, peces, experiencia por hora y subidas de habilidad.
- La sesión empieza sola cuando despojas o recolectas algo. Aguanta un /reload o salir del juego, y el tiempo desconectado no cuenta. Si quieres, también puede pausarse sola cuando pasas un rato sin despojar nada (viene apagado, para que el oro por hora cuente el tiempo real).

### Precios

- Auctionator y, si no tiene el objeto, TSM (DBMarket o la fuente de precios que elijas); o solo precio de vendedor.
- Los precios se leen cada vez, nunca se guardan. Escanea la casa de subastas y la sesión (y el historial) vale con los precios de hoy. Al cerrar la casa de subastas, FarmGod te dice cuánto vale ahora la sesión.
- Para cada familia: precio de subasta, precio de vendedor o no contarla. El equipo verde va por defecto a precio de vendedor, porque en subasta se anuncia caro y casi no se vende. El azul y el épico, a precio de subasta. Los grises y lo que se liga al recogerlo, siempre a lo que paga un vendedor.
- Opcional: descontar el 5% de la casa de subastas y quedarte con lo mejor entre subasta y vendedor.

### Objetivos, como los de una misión

"40 menas de torio, 60 de cuero grueso, 2 cristales arcanos".
- Cuentan lo que llevas en las bolsas (y en el banco, si quieres), con una barra en la ventana.
- Cada avance sale en amarillo en el centro de la pantalla, como en las misiones, y en verde con el sonido de misión cuando lo cumples.
- Al pasar el ratón: cuánto tardarías en el resto a tu ritmo.
- Se ponen arrastrando el objeto, con Mayús+clic, escribiendo su nombre o con `/farmgod objetivo 40 [Mena de torio]`.

### Tu jornada de juego

Un resumen de todo lo que juegas, haya sesión o no, hasta que pasas unas horas desconectado:
- el **oro ganado de verdad** (lo que tienes ahora menos lo que tenías al empezar) y por hora jugada;
- de dónde vino: oro despojado, misiones, vendedores, correo, casa de subastas, comercio;
- a dónde fue: reparaciones y compras, vuelos, instructores, casa de subastas;
- el botín conseguido, a precios de hoy;
- bichos, nodos, misiones, experiencia, reputación y las zonas por las que pasaste.

Las jornadas anteriores se guardan, así sabes cuánto te dejó de verdad esa tarde de seis horas de mazmorras, farmeo y misiones.

### Coste de fabricación en los tooltips

- Pasa el ratón por cualquier objeto que haga una profesión: su **coste de fabricación** con tus precios, y cuánto sale **más barato (en verde) o más caro (en rojo)** que comprarlo en subasta.
- La profesión y el nivel que hacen falta (Peletería 300…), y el coste por unidad cuando la receta crea varios.
- Con **Mayús**, cada material: cantidad × precio. Cada material va a lo más barato entre la casa de subastas y un vendedor que lo venda (hilo, viales, fundente…). Si a un material le falta el precio, sale "sin precio" en vez de un total falso.
- Funciona con profesiones que no tiene ninguno de tus personajes y sin ningún addon de recetas. Las recetas van dentro de FarmGod, con los datos de AtlasLoot Forever, también las que ha añadido Forever. Si un objeto tiene varias recetas, se queda con la más barata.

### Recolección

- **Hierbas y minerales a la vez**: Buscar hierbas y Buscar minerales por turnos, cada pocos segundos. Cada cambio gasta un tiempo de reutilización global, así que solo fuera de combate, sin estar lanzando ni despojando, en el mundo abierto y, si quieres, solo en movimiento o montado. Si Forever deja los dos encendidos, se quedan los dos.
- **HUD de recolección**: el minimapa en grande y transparente en el centro de la pantalla. Los nodos que rastrea, y los de GatherMate2, quedan a tu alrededor donde están, con N, E, S y O alrededor. Eliges su tamaño, la opacidad de los nodos y cuánto se ve del mapa debajo. Se abre con una tecla, con `/farmgod hud` o con el clic central en el botón del minimapa.
- **Lo que tienes cerca brilla**: los filones, hierbas, cofres, objetos de misión y todo lo demás que se pueda usar se iluminan suavemente al acercarte, cada uno de su color, y en gris lo que aún no puedes recoger. Viene encendido, con un halo tenue. Eliges un halo, aros o una columna de luz, su tamaño y su opacidad, y un sonido si quieres; o lo apagas en la pestaña Recolección o con `/farmgod brillo`. Usa el objetivo de interacción del juego: una cosa cada vez, la que cogería la tecla de interactuar, hasta 15 m. Si usas Lueur, FarmGod se lo deja a él.
- **Colores de subida**: los filones y hierbas brillan en naranja, amarillo, verde o gris según lo que te pueden subir la profesión, como las recetas, y en rojo si aún no puedes recogerlos. Cuenta lo que te da el equipo. O por lo que son, si lo prefieres.
- **Lo valioso**: un filón o una hierba cuyo objeto vale 3 de oro o más (tú eliges), o que da un objeto de tu lista de avisos, brilla más grande y más fuerte, con aros y un sonido propio.
- **Mapa de tus nodos** (apagado de inicio; se enciende en la pestaña Recolección): cada filón y cada hierba que recoges se apunta donde estabas, para todos tus personajes. En el mapa del mundo salen con una ruta que los une; en el minimapa y el HUD, los que tienes alrededor. Los que vaciaste hace poco salen en gris, con los minutos que han pasado, hasta que cambias de capa: en otra están llenos. En el minimapa son un aro, así que si vuelve a salir ves el punto del juego. Si usas GatherMate2, FarmGod le deja a él los conocidos.

### De dónde sale el oro

Cada sesión apunta de dónde sale su botín. La pestaña Rendimiento lo suma de tus sesiones, a precios de hoy:
- **Por zona**: el oro por hora en cada una, contando solo el tiempo que pasaste allí.
- **Por origen**: minería, hierbas, desuello, pesca, robos y bichos, con lo que vale un filón, una hierba o un bicho.
- **Por bicho**: los que más dan, y lo que deja cada uno.

### Bolsas, vendedores y correo

- **Bolsas**: los huecos libres abajo en la ventana y cuándo se llenan a tu ritmo; un aviso cuando quedan pocos y cuando se llenan.
- **Una sola bolsa en la barra de menús**: la mochila al final de la barra de menús del juego, en lugar de toda la barra de bolsas; las demás bolsas y el llavero salen encima cuando los necesitas. Viene encendido; `/farmgod bolsa` te devuelve la barra de bolsas.
- **Tus grises vendidos** con un botón junto al vendedor, o solos al abrirlo.
- **A tu banquero**: un botón junto al buzón le envía las familias que elijas, 12 objetos por carta.
- **Avisos de objetos**: los que quieres que te avise cuando caigan, valgan lo que valgan: un sonido y su nombre en el centro de la pantalla.
- **Comparte tu sesión** en el chat de tu grupo o tu hermandad: su tiempo, lo que vale, el oro por hora y su mejor botín.

### Notas a jugadores: quién farmea tu capa

- Ponle una nota a un jugador ("Farmer", "Bot"…) desde su menú del clic derecho, o con `/farmgod nota Farmer` sobre tu objetivo.
- Cuando un jugador con nota aparece cerca (su placa de nombre, tu objetivo o el ratón encima), FarmGod te avisa de que está en tu capa, y la ventana lista a los que has visto hace poco.
- Al cambiar de capa, la lista se vacía. La nota también sale en su tooltip.

### Además

- El historial de tus últimas 30 sesiones, a precios de hoy.
- Un aviso en el chat cuando despojas algo que vale 5 de oro o más (tú eliges cuánto).
- También funciona en mazmorras: tu botín y lo que ganas en las tiradas, tu parte del oro y los bichos de todo el grupo.

Hecho para WoW Forever (versión del juego 1.60.1). Forever esconde algunas cosas a los addons en combate y no tiene algunos eventos del juego: FarmGod sortea las dos cosas. Recetas de AtlasLoot Forever (GPL), con nuestro agradecimiento.
