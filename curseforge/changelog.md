# 1.6.1

- **Fixed: disenchanting counted twice.** An item you looted and then disenchanted stayed in the session and the day, and its dust was added on top. Now the dust takes the item's place: the item leaves the session and the day (and its zone, source and mob in Earnings) and the dust goes in. Disenchanting something they didn't count (bought, or looted another day) adds nothing.

# 1.6.0

- **Your characters' gold on your bags' gold**: put the mouse on the gold of your backpack (or of the combined bags) and a tooltip shows each of your characters' gold, the most first, and the total. Each character's gold is noted when you log in with it, so one shows once you've played it with this version. You can turn it off in the Bags & alerts tab.
- `/farmgod gold` (`/farmgod oro` in Spanish) says it in the chat, and `/farmgod gold forget Name` takes off a character you deleted.

# 1.5.4

- **Fixed: health bars over the NPCs you walked up to.** To put its light on a vein or a herb, the glow asks the game for a nameplate on whatever your interact key would use, and the game gave one to vendors, quest givers and the bodies you can loot or skin too, with their health bar. Now only objects get it. In a fight nothing lights up: the bodies around you would get a bar too, and the game doesn't let that setting change until the fight ends.

# 1.5.3

- **The tracking reminder is back in your class addon's row.** With the ...God addon of your class on (MageGod on a mage, HunterGod on a hunter...), that addon shows the Find Herbs / Find Minerals reminder in its own row, as before 1.5.0, and FarmGod shows nothing. FarmGod's own button only shows when no addon of your class is on.

# 1.5.2

- **Fixed: the tracking reminder still didn't show for some.** It only reminded you of Find Herbs or Find Minerals when it found them in the minimap's tracking list. Now, like the class addons, it goes by the spells you know, and a click casts the spell.
- **/farmgod tracking** says why the reminder shows or not.

# 1.5.1

- **Fixed: the tracking reminder never showed.** It kept quiet whenever another tracking was on, and the town entries of the tracking list (flight master, mailbox...) are on by default. Now only another tracking spell, like Track Beasts, keeps it quiet.

# 1.5.0

- **Tracking reminder**: when neither Find Herbs nor Find Minerals is on out in the world, a small button shows the one you had on last, and a click puts it on. It stays away in a fight, in dungeons, on a flight, while the two alternate and when you picked another tracking. You can move it (/farmgod unlock) and turn it off in the Gathering tab. While it's on, the ...God class addons leave their own reminder to it, so you never get two.

# 1.4.4

- **Fixed: the mailbox button left your reagent bag behind.** It only looked in the backpack and the four bags, and Forever keeps herbs, cloth and other materials in the reagent bag. Now it sends those too. Finding a goal's item by its name looks there as well.

# 1.4.3

- **No more map of your nodes**: FarmGod no longer notes the veins and herbs you gather, and draws nothing for them on the world map, the minimap or the HUD (no icons, rings, minutes, last time or route). What earlier versions noted is forgotten when you update. The glow when you get close stays as it was.

# 1.4.2

- **The map of your nodes is off from the start**: the veins and herbs you've gathered no longer show on the world map, the minimap or the HUD. That means no icons, no minutes since you emptied them, no tooltip with the last time and no route. Updating turns it off once. FarmGod still notes them, so if you want them back, tick where in the Gathering tab.

# 1.4.1

- **One bag in the menu bar is on from the start**: in 1.4.0 it came off and nobody found it. Your backpack is now at the end of the game's menu bar, and the other bags and the key ring come out over it while the mouse is on it. The first time, the chat says so. If you'd rather have the bag bar, `/farmgod bag` (or the Bags & alerts tab) gives it back, and it stays that way.
- `/farmgod bags` works too (and `/farmgod bolsas` in Spanish).

# 1.4.0

- **Skill-up colours**: veins and herbs now glow in the colour of your chance of a skill-up, as the game colours recipes: orange sure, yellow likely, green now and then, grey never, and red if you can't gather them yet (what your gear adds counts). With nothing left to learn, or if you'd rather, they're coloured by what they are, as before.
- **Valuable things light up more**: a vein or herb whose item is worth 3 gold or more (you choose) glows bigger and brighter, with rings and a sound of its own. The price comes from Auctionator or TSM, so it follows the market.
- **Anything else you can use lights up too**, in violet: objects on the ground, mailboxes, books. Untick "Anything else you can use" in the Gathering tab if you'd only have veins, herbs, chests and quest objects.
- **The light shows on bright ground**: half of it is laid on the scene as a tint, so it no longer fades away on sand or snow. On dark ground it looks as before.
- **Map of your nodes**: every vein and herb you gather is noted where you stood, for all your characters. They show on the world map with a route through them, and on the minimap and the HUD. The ones you emptied in the last 10 minutes show in grey with the minutes since, so you don't go back to an empty spot; when you change layer (or log in) they're back in colour, as on another layer they're full. On the minimap they're a ring, so the game's own dot shows through if one has grown back, and one you see full in front of you is back in colour too. With GatherMate2 on, FarmGod leaves the known ones to it and shows just the route and the ones you emptied lately.
- **Earnings tab**: where your gold comes from, over your sessions at today's prices. Gold per hour in each zone; each source (mining, herbs, skinning, fishing, pickpocketing, mobs) with what a vein, a herb or a mob is worth; and the mobs that pay best.
- **Bags**: free slots at the foot of the session window and when they'll be full at your pace, and a warning when only 4 slots are left and when they're full.
- **Sell your greys**: a button next to the merchant sells your grey items, one at a time. Or let them sell by themselves when you open a merchant (off by default).
- **One bag in the menu bar** (`/farmgod bag`, or the Bags & alerts tab; off by default): Forever's bag bar can't be folded, so FarmGod can put your backpack at the end of the game's menu bar instead, inside its frame. The other bags and the key ring come out over it while the mouse is on it, or while you carry a bag to put on. It's still the game's own backpack: Bagnon and combined bags open from it as before.
- **Send to your bank character**: name it in the new Bags & alerts tab, and a button next to the mailbox sends it the families you tick (ores, herbs, leather, cloth...), 12 items a letter.
- **Share your session**: `/farmgod share` (or the Session tab) says in your group's or guild's chat what the session is worth, its gold per hour and its best loot.
- **Item alerts**: a list of items you want to be told of when they drop, whatever they're worth (Arcane Crystal, Essence of Fire...): a sound and their name in the middle of the screen. `/farmgod alert [item]` or the Bags & alerts tab.
- Fixed: with a rotating minimap, the HUD's compass letters turned the wrong way.

# 1.3.1

- **Fixed: nothing lit up.** FarmGod asked the game whether the thing in front of you was there in a way that always says no for veins, herbs and chests. Now it asks the right way, it also looks for the object's nameplate among the ones on screen, and it reads the cursor in every form the game gives it. If the game gives the object no nameplate, the Gathering tab says so.
- **The glow is on from the start**: no need to turn it on. If you'd rather not have it, untick it in the Gathering tab or type `/farmgod glow`.
- **A much lighter glow**: the light now shows at 30 % by default, and a new **Opacity** slider in the Gathering tab sets it from 10 % to 100 %.
- If the light shows as a solid green square, the game hasn't found its pictures: that happens when the addon updates with the game open. Close the game and open it again (a /reload isn't enough for new files).

# 1.3.0

- **What you near lights up** (Gathering tab): ore veins, herbs, chests and quest objects glow as you get close, coloured by what they are, and in grey when you can't gather them yet. You choose a halo, rings or a beam, its size and height, how far (up to 15 m) and where (right ahead, ahead or all around), and a sound when a new vein, herb or chest lights up. It uses the game's interact target, so one thing lights up at a time: the one your interact key would use. For that it changes a few of the game's settings, and gives yours back when you turn it off or log out. If you use Lueur, FarmGod leaves this to it. Off by default; `/farmgod glow` turns it on.

# 1.2.0

- **Gathering tab** in the options.
- **Herbs and minerals together**: FarmGod alternates Find Herbs and Find Minerals every few seconds (3 by default). Each change costs a global cooldown, so it only does it out of combat, when you're not casting or looting, in the open world and, if you want, only while moving or mounted. If Forever lets both stay on, it leaves both on and stops alternating. Off by default; `/farmgod swap` or a key turns it on.
- **Gathering HUD**: the minimap big and see-through in the middle of the screen, so the nodes it tracks, and GatherMate2's, lie around you where they are. It shows N, E, S and W around it and hides the minimap's buttons while it's on. You choose its size, the nodes' opacity and how much of the map shows under them (hidden, faint or whole). Open it with a key (Key Bindings, AddOns, FarmGod), `/farmgod hud` or a middle click on the minimap button. Closing it puts the minimap back as it was.

# 1.1.0

- **Crafting cost in item tooltips**: for any item a profession makes, even if none of your characters has that profession. You get what its materials cost with your Auctionator or TSM prices (each at the cheaper of the auction house and a vendor that sells it), and how much cheaper or dearer that is than buying it at the auction house, in green or red. You also see the profession and skill it takes, and the cost per unit when the recipe makes several. Hold Shift to see each material. A material without a price shows "no price" instead of a wrong total. The recipes come with FarmGod, from AtlasLoot Forever's data, including the recipes Forever added. No recipe addon needed. You can turn it off in the Prices tab.
- The session no longer pauses by itself after 10 minutes with nothing looted, so your gold per hour counts the real time. It's an option now (Session tab), off by default.

# 1.0.0

- First release: farming sessions with gold per hour, loot by family valued with Auctionator or TSM, a kill counter and reputation gained.
- Goals like quest objectives ("40 Thorium Ore").
- Your playing day: gold made, where it came from and where it went.
- Notes on players, to know when one is farming your layer.
- English and Spanish.
