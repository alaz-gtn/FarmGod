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
