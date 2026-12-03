local addonName, ns = ...
local L = ns.L

-- Settings: whatever is missing from the saved ones is filled in from here
local defaults = {
	session = {
		autoStart = true, -- looting or gathering with no session going starts one
		idlePause = false, -- pause by itself after a while with nothing looted (off: the clock keeps the real time)
		idleMinutes = 10, -- that while; the stretch with nothing looted doesn't count
		bigLoot = 5, -- gold: loot worth this much or more is said in the chat (0: never)
	},
	prices = {
		source = "auto", -- auto (Auctionator, then TSM) | auctionator | tsm | vendor
		tsm = "DBMarket", -- the TSM price source
		best = true, -- the better of the auction price and what a vendor pays
		cut = false, -- take off the auction house's 5%
		vendorFallback = true, -- no auction price: what a vendor pays
	},
	categories = {}, -- by family: auction | vendor | skip (Items.lua fills in each one's default)
	craft = {
		enabled = true, -- the crafting cost in item tooltips
	},
	goals = {
		announce = true, -- each step in the middle of the screen, as quests do
		bank = false, -- count what's in the bank too
	},
	-- Notes on players, for every character of the account: by lower-case name, { name, note,
	-- added, seen, zone, class }
	notes = {},
	noteAlerts = {
		enabled = true, -- a noted player seen: said in the chat
		center = true, -- and in the middle of the screen
		sound = true,
		minutes = 5, -- the same player isn't said again for this long
		near = true, -- the session window lists who was seen lately
		nearMinutes = 10,
	},
	tracker = {
		shown = true,
		onlyActive = false, -- hidden while there's no session
		locked = false, -- dragging the title bar moves it
		width = 250,
		scale = 100, -- %
		alpha = 80, -- the background, %
		rows = 8, -- families listed at most
		counts = true, -- nodes, fish, XP and skill-ups at the foot
		kills = true, -- the kills, small in the title bar
		rep = true, -- the reputation gained, under the families
		collapsed = false, -- just the time and the total
		bags = true, -- the free slots at the foot, and when they'll be full
	},
	bags = {
		warn = 4, -- said when this many slots or fewer are left (0: never)
		sound = false,
		menu = true, -- the backpack alone at the end of the game's menu bar, the other bags over it (MenuBag.lua)
	},
	day = {
		gapHours = 3, -- a playing day ends after this long logged out
	},
	-- Gathering: Find Herbs and Find Minerals by turns, and the HUD
	gather = {
		swap = false, -- alternate the two trackings
		interval = 3, -- seconds between two changes (each one costs a global cooldown)
		moving = true, -- only while moving: standing still you're gathering or fighting
		mounted = false, -- only while mounted
	},
	hud = {
		size = 80, -- % of the screen's height
		alpha = 90, -- the nodes' opacity, %
		background = "hidden", -- the map under the nodes: hidden | faint | map
		hideButtons = true, -- the minimap's buttons, while it's on
		compass = true, -- N, E, S, W around it
		combatClose = false,
	},
	-- What you near lights up (the game's interact target): see Glow.lua
	glow = {
		enabled = true, -- on from the start (1.3.1); it changes some of the game's settings: yours come back when it's off
		style = "halo", -- halo | ring | beam
		size = 100, -- %
		alpha = 30, -- % of the light that shows: it adds to the scene, so a little is plenty
		height = 0, -- up or down from the object's nameplate, in pixels
		range = 15, -- metres (Forever drops the target past 15)
		arc = 2, -- 0 right ahead, 1 ahead, 2 all around
		ore = true, herb = true, chest = true, quest = true,
		other = true, -- anything else you can use, as Lueur does (on from 1.4.0)
		unable = true, -- in grey what you can't gather yet
		sound = false, -- a ping when a new vein, herb or chest lights up
		colours = "skill", -- skill: veins and herbs by the chance of a skill-up, as recipes | kind
		rich = 3, -- gold: a vein or herb whose item is worth this much lights up more (0: never)
		richSound = true,
	},
	-- Where you've gathered (NodeMap.lua): by map, { x, y, kind, id, name, n, first, last }. For
	-- the whole account
	nodes = {},
	-- Off from 1.4.2: they're still noted, and shown only if you tick them (3 Dec 2026, "me dan igual")
	nodeMap = {
		world = false, -- on the world map
		minimap = false, -- on the minimap and the HUD
		route = false, -- a route through them on the world map
		recent = 10, -- minutes: the ones emptied lately in grey (0: no)
	},
	layerSince = 0, -- time() of your last layer change or login: what you emptied before isn't grey
	vendor = {
		button = true, -- a button by the merchant to sell your greys
		autoSell = false, -- sold by themselves when you open a merchant
	},
	mail = {
		button = true, -- a button by the mailbox
		to = "", -- your bank character
		families = { ore = true, herb = true, leather = true, cloth = true, elemental = true, enchanting = true },
	},
	share = {
		channel = "auto", -- auto (raid, group, guild) | party | raid | guild | say
	},
	-- Items you want to be told of when they drop: by item, its link (or true)
	watch = {},
	watchAlerts = { enabled = true, center = true, sound = true },
	minimapButton = { hide = false, angle = 220 },
	positions = {},
}
ns.defaults = defaults

-- Per character: the session going on and the ones before
local charDefaults = {
	current = nil,
	history = {},
	goals = {}, -- { id, need, link }, in the order you set them
	day = nil, -- the playing day going on (Day.lua)
	days = {}, -- the ones before, the last first
}

local function Fill(saved, default)
	for k, v in pairs(default) do
		if saved[k] == nil then
			saved[k] = type(v) == "table" and Fill({}, v) or v
		elseif type(v) == "table" and type(saved[k]) == "table" then
			Fill(saved[k], v)
		end
	end
	return saved
end

function ns.Print(msg)
	print(L.PREFIX .. msg)
end

-- Events by name. One the client doesn't have (Forever leaves some out) makes RegisterEvent throw
-- an error, which would stop the rest of the file that asked for it: it's skipped instead and
-- noted for /farmgod events
ns.missingEvents = {}
function ns.Listen(frame, ...)
	for i = 1, select("#", ...) do
		local event = select(i, ...)
		if not pcall(frame.RegisterEvent, frame, event) then ns.missingEvents[event] = true end
	end
end

function ns.ListenUnit(frame, event, ...)
	if not pcall(frame.RegisterUnitEvent, frame, event, ...) then ns.missingEvents[event] = true end
end

-- Forever hides some values from addons during combat
function ns.IsSecret(value)
	return issecretvalue and issecretvalue(value) or false
end

function ns.SpellName(id)
	if C_Spell and C_Spell.GetSpellName then return C_Spell.GetSpellName(id) end
	return (GetSpellInfo(id))
end

-- Copper as the game writes it: 12g 34s 56c, with the coins' colours. Short leaves out what
-- doesn't matter at that size
local GOLD, SILVER, COPPER = "|cffffd100g|r", "|cffc7c7cfs|r", "|cffeda55fc|r"
function ns.Money(copper, short)
	copper = floor((copper or 0) + 0.5)
	local sign = copper < 0 and "-" or ""
	copper = abs(copper)
	local g, s, c = floor(copper / 10000), floor(copper / 100) % 100, copper % 100
	if g >= 1000 or (short and g >= 100) then
		local digits = tostring(g):reverse():gsub("(%d%d%d)", "%1,"):reverse():gsub("^,", "")
		return sign .. digits .. GOLD
	end
	local parts = {}
	if g > 0 then parts[#parts + 1] = g .. GOLD end
	if s > 0 then parts[#parts + 1] = s .. SILVER end
	if c > 0 and not (short and g > 0) then parts[#parts + 1] = c .. COPPER end
	if #parts == 0 then parts[1] = "0" .. COPPER end
	return sign .. table.concat(parts, " ")
end

-- Seconds as a clock: 4:05 or 1:02:03
function ns.Clock(seconds)
	seconds = max(floor(seconds or 0), 0)
	local h, m, s = floor(seconds / 3600), floor(seconds / 60) % 60, seconds % 60
	if h > 0 then return format("%d:%02d:%02d", h, m, s) end
	return format("%d:%02d", m, s)
end

-- The addon's round font for titles, over the game's in case it can't load
ns.FONTS = {
	fredoka = "Interface\\AddOns\\FarmGod\\media\\FredokaOne-Regular.ttf",
}
-- One font object per size, shared by every text in that size. Each text loading the file itself
-- (SetFont on the FontString) left some of them undrawn in Forever: on 23 Nov 2026 the tabs Goals,
-- Notes and Day had their text, shown, at full alpha and with a width, yet nothing on screen
local fancyFonts = {}
function ns.FancyFont(fontString, size, flags)
	flags = flags or ""
	local key = size .. flags
	local font = fancyFonts[key]
	if not font then
		font = CreateFont("FarmGodFancy" .. size .. flags:gsub("%W", ""))
		font:SetFont(GameFontNormal:GetFont(), size, flags) -- the game's own, in case the round one can't load
		font:SetFont(ns.FONTS.fredoka, size, flags)
		fancyFonts[key] = font
	end
	-- The font object brings its own colour and shadow: the text keeps the ones it had
	local r, g, b, a = fontString:GetTextColor()
	local sx, sy = fontString:GetShadowOffset()
	local sr, sg, sb, sa = fontString:GetShadowColor()
	fontString:SetFontObject(font)
	if r then fontString:SetTextColor(r, g, b, a) end
	if sx then fontString:SetShadowOffset(sx, sy) end
	if sr then fontString:SetShadowColor(sr, sg, sb, sa) end
end

-- The thin letters of the window: the game's narrow Arial, over its usual font in case it isn't
-- there
local THIN_FONT = "Fonts\\ARIALN.TTF"
function ns.ThinFont(fontString, size)
	fontString:SetFont(GameFontNormal:GetFont(), size, "")
	fontString:SetFont(THIN_FONT, size, "")
end

-- One pixel of the screen in a frame's own units: an edge one UI unit wide comes out blurry, or
-- not at all, depending on your UI scale
function ns.OnePixel(frame)
	if not (PixelUtil and PixelUtil.GetPixelToUIUnitFactor) then return 1 end
	local scale = frame:GetEffectiveScale()
	if ns.IsSecret(scale) or not scale or scale <= 0 then return 1 end
	return PixelUtil.GetPixelToUIUnitFactor() / scale
end

-- Each module adds the function that redraws it; the options call them all
ns.refreshers = {}
function ns.RefreshAll()
	for _, refresh in ipairs(ns.refreshers) do
		refresh()
	end
end

-- Displays the player can drag around while they are unlocked
ns.movers = {}
ns.unlocked = false

function ns.PlaceFrame(frame)
	local p = ns.db.positions[frame.moverKey]
	if not p and frame.placeDefault and frame:placeDefault() then return end
	p = p or frame.defaultPoint
	frame:ClearAllPoints()
	frame:SetPoint(p[1], UIParent, p[2], p[3], p[4])
end

function ns.SavePosition(frame)
	local point, _, relPoint, x, y = frame:GetPoint()
	if x and not ns.IsSecret(x) then
		ns.db.positions[frame.moverKey] = { point, relPoint, x, y }
	end
end

-- While unlocked each display gets a box on top of it, big enough to grab
local function SizeHandle(frame)
	local w, h = frame:GetWidth() or 0, frame:GetHeight() or 0
	if ns.IsSecret(w) or ns.IsSecret(h) then w, h = 0, 0 end
	frame.mover:SetSize(max(w + 16, 140), max(h + 16, 44))
end

function ns.Movable(frame, key, defaultPoint, label)
	frame.moverKey = key
	frame.defaultPoint = defaultPoint
	frame:SetMovable(true)
	frame:SetClampedToScreen(true)
	local handle = CreateFrame("Frame", nil, frame)
	handle:SetPoint("CENTER")
	handle:SetFrameLevel(frame:GetFrameLevel() + 20)
	handle:EnableMouse(true)
	handle:RegisterForDrag("LeftButton")
	handle:SetScript("OnDragStart", function()
		if not InCombatLockdown() then frame:StartMoving() end
	end)
	handle:SetScript("OnDragStop", function()
		frame:StopMovingOrSizing()
		ns.SavePosition(frame)
	end)
	local box = handle:CreateTexture(nil, "BACKGROUND")
	box:SetAllPoints()
	box:SetColorTexture(0.95, 0.76, 0.31, 0.35)
	local name = handle:CreateFontString(nil, "OVERLAY", "GameFontNormal")
	name:SetPoint("CENTER")
	name:SetText(label)
	handle:Hide()
	frame.mover = handle
	ns.movers[key] = frame
	ns.PlaceFrame(frame)
end

function ns.SetUnlocked(on)
	if InCombatLockdown() then
		ns.Print(L.NOT_IN_COMBAT)
		return
	end
	ns.unlocked = on
	if not on then
		for _, frame in pairs(ns.movers) do ns.PlaceFrame(frame) end
	end
	ns.RefreshAll() -- while unlocked the displays show, so the boxes fit them
	for _, frame in pairs(ns.movers) do
		SizeHandle(frame)
		frame.mover:SetShown(on)
	end
	ns.Print(on and L.UNLOCKED or L.LOCKED)
end

-- Slash command words: each module adds its own
ns.commands = {}

local function Help()
	for _, line in ipairs(L.HELP) do
		print(line)
	end
end

ns.commands.unlock = function() ns.SetUnlocked(true) end
ns.commands.desbloquear = ns.commands.unlock
ns.commands.lock = function() ns.SetUnlocked(false) end
ns.commands.bloquear = ns.commands.lock
ns.commands.help = Help
ns.commands.ayuda = Help

-- Which events this client doesn't have
local function Events()
	local missing = {}
	for event in pairs(ns.missingEvents) do missing[#missing + 1] = event end
	table.sort(missing)
	ns.Print(#missing == 0 and L.EVENTS_ALL or format(L.EVENTS_MISSING, table.concat(missing, ", ")))
end
ns.commands.events = Events
ns.commands.eventos = Events

SLASH_FARMGOD1 = "/farmgod"
SLASH_FARMGOD2 = "/farmeo"
-- The first word is the command; the rest goes to it as you typed it (item links keep their case)
SlashCmdList.FARMGOD = function(msg)
	msg = strtrim(msg or "")
	if msg == "" then
		if ns.ToggleOptions then ns.ToggleOptions() end
		return
	end
	local word, rest = msg:match("^(%S+)%s*(.-)$")
	local command = ns.commands[strlower(word)]
	if command then
		command(rest, word)
	else
		Help()
	end
end

-- Settings saved by an older version: what changed since
local SETTINGS_VERSION = 7
function ns.MigrateSettings(db)
	local version = db.version or 1
	if version < 2 and db.categories.green == "auction" then
		-- 0.1.0 valued green gear at auction prices, which came out unrealistic: now at what a vendor pays
		db.categories.green = "vendor"
	end
	if version == 2 and db.categories.blue == "vendor" then
		-- version 2 moved the blues to vendor prices too, and they're better at auction prices
		db.categories.blue = "auction"
	end
	if version < 4 then
		-- 1.3.0 had the glow off by default, and saved that: from 1.3.1 it's on
		db.glow.enabled = true
	end
	if version < 5 then
		-- up to 1.3.1 the glow left out what isn't a vein, herb, chest or quest object, and saved
		-- that: from 1.4.0 anything you can use lights up too (2 Dec 2026, an object in the sand)
		db.glow.other = true
	end
	if version < 6 then
		-- 1.4.0 had the one bag in the menu bar off by default, and saved that: from 1.4.1 it's on
		-- (2 Dec 2026, "no me sale"). The first login says so in the chat (MenuBag.lua)
		db.bags.menu = true
		ns.menuBagNews = true
	end
	if version < 7 then
		-- 1.4.0 had the map of your nodes on, and saved that: from 1.4.2 no icon, minutes, tooltip or
		-- route shows unless you tick it (3 Dec 2026, "plantas minas y todo")
		db.nodeMap.world, db.nodeMap.minimap, db.nodeMap.route = false, false, false
	end
	db.version = SETTINGS_VERSION
end

-- Per character
function ns.MigrateChar(char)
	if (char.version or 1) < 2 then
		-- The first reputation version counted the game filling the factions in as gains: start again
		local function Clear(t)
			if type(t) == "table" then t.rep, t.repNames = nil, nil end
		end
		Clear(char.current)
		Clear(char.day)
		for _, s in ipairs(char.history or {}) do Clear(s) end
		for _, d in ipairs(char.days or {}) do Clear(d) end
	end
	char.version = 2
end

local frame = CreateFrame("Frame")
frame:RegisterEvent("ADDON_LOADED")
frame:SetScript("OnEvent", function(self, event, name)
	if name ~= addonName then return end
	FarmGodDB = Fill(FarmGodDB or {}, defaults)
	ns.MigrateSettings(FarmGodDB)
	FarmGodCharDB = Fill(FarmGodCharDB or {}, charDefaults)
	ns.MigrateChar(FarmGodCharDB)
	ns.db = FarmGodDB
	ns.char = FarmGodCharDB
	self:UnregisterEvent("ADDON_LOADED")
end)
