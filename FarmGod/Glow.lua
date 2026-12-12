local _, ns = ...
local L = ns.L

-- What you near lights up: ore veins, herbs, chests, quest objects and anything else you can use
-- (that one can be turned off). The game picks one object
-- around you for its interact key (its "soft target", the unit "softinteract") and gives it a
-- nameplate when a few of its settings say so. FarmGod sets them, keeps yours and gives them back
-- when it's turned off and when you log out, and puts a light on that nameplate. So one object
-- lights up at a time: the one the interact key would use. Forever drops it past 15 m.
-- Lueur does this already: when it's loaded, FarmGod leaves it to Lueur and touches nothing
local MEDIA = "Interface\\AddOns\\FarmGod\\media\\"
local UNIT = "softinteract"
local MAX_RANGE = 15 -- metres; Forever loses the target past this, whatever you ask for
local SIZE = 64 -- the light at 100 %
local COLORS = {
	ore = { 1, 0.55, 0.15 }, herb = { 0.3, 1, 0.35 }, chest = { 1, 0.82, 0.2 },
	quest = { 0.35, 0.8, 1 }, other = { 0.75, 0.45, 1 }, unable = { 0.55, 0.55, 0.55 },
	-- By the chance of a skill-up, as the game colours recipes
	orange = { 1, 0.5, 0.25 }, yellow = { 1, 1, 0 }, green = { 0.25, 0.75, 0.25 }, grey = { 0.5, 0.5, 0.5 }, red = { 1, 0.25, 0.2 },
}
local KINDS = { "ore", "herb", "chest", "quest", "other" }
-- The cursor the game would show over it says what it is (Interface\Cursor\<name>, and
-- Unable<name> when you can't yet: a vein above your skill)
local CURSORS = { Mine = "ore", GatherHerbs = "herb", PickLock = "chest", LootAll = "chest",
	Quest = "quest", QuestTurnIn = "quest", QuestInteract = "quest", QuestRepeatable = "quest" }
-- A chest has no cursor of its own: its name says it (lower case, both languages)
local CHEST_WORDS = { "chest", "coffer", "strongbox", "footlocker", "lockbox", "trunk", "cofre", "arcón", "baúl", "caja fuerte" }
-- The settings of the game FarmGod changes; yours are kept in FarmGodDB.glowSaved meanwhile
local CVARS = { "SoftTargetInteract", "SoftTargetInteractRange", "SoftTargetInteractArc", "SoftTargetInteractOnlyInRange",
	"SoftTargetInteractRangeIsHard", "SoftTargetNameplateInteract", "SoftTargetIconGameObject", "nameplateGameObjectMaxDistance" }
-- Kinds worth a sound when a new one lights up
local NODES = { ore = true, herb = true, chest = true }

local applied = false -- FarmGod's values are on the game's settings
local pending -- what waits for the end of the fight: "apply" or "restore"
local fight = false -- a fight began with FarmGod's values on: no nameplates till it ends
local lastGUID
ns.glowNow = nil -- what is lit: { name, kind, unable }

local function GetValue(name)
	local ok, v = pcall(C_CVar and C_CVar.GetCVar or GetCVar, name)
	if ok then return v end
end

local function SetValue(name, value)
	if GetValue(name) == nil then return end -- this client hasn't it
	pcall(C_CVar and C_CVar.SetCVar or SetCVar, name, tostring(value))
end

-- Only objects keep that nameplate. The game gives it to whatever the interact key would use, so
-- the vendor, the quest giver or the body you can loot or skin got one too, with its health bar
-- (12 Dec 2026: "activa las barras de vida de los npc cuando te acercas"). With a creature or a
-- body there it goes off, and stays off till an object is there again. The game doesn't let these
-- settings change in a fight, so it goes off as one starts: the bodies about you are loot soon
local function ObjectPlates(on)
	if not applied or InCombatLockdown() or (on and fight) then return end
	local v = on and "1" or "0"
	if GetValue("SoftTargetNameplateInteract") ~= v then SetValue("SoftTargetNameplateInteract", v) end
end

function ns.LueurLoaded()
	local loaded = C_AddOns and C_AddOns.IsAddOnLoaded or IsAddOnLoaded
	return loaded and loaded("Lueur") and true or false
end

local function Wanted()
	local db = ns.db.glow
	local range = math.min(db.range, MAX_RANGE)
	local theirs = tonumber(ns.db.glowSaved and ns.db.glowSaved.nameplateGameObjectMaxDistance) or 0
	return {
		SoftTargetInteract = 3, -- always look for something to use
		SoftTargetInteractRange = range,
		SoftTargetInteractArc = db.arc, -- 0 right ahead, 1 ahead, 2 all around
		SoftTargetInteractOnlyInRange = 0, -- not only what you could use from where you stand
		SoftTargetInteractRangeIsHard = 0,
		SoftTargetNameplateInteract = 1, -- its nameplate: the light goes on it
		SoftTargetIconGameObject = 1, -- without it, the game gives objects no nameplate
		nameplateGameObjectMaxDistance = math.max(theirs, range), -- as far as it looks
	}
end

-- The light: a halo, a ring or a beam, coloured by what it is, pulsing. Something valuable gets
-- a bigger, brighter light, and rings
local glow = CreateFrame("Frame", "FarmGodGlow", UIParent)
glow:SetFrameStrata("BACKGROUND")
glow:EnableMouse(false)
glow:SetSize(SIZE, SIZE)
glow:Hide()
-- Each light is drawn twice: one half added to the scene, which shows on dark ground, and the
-- other laid on it as a tint, which shows on bright ground (sand, snow), where added light hardly
-- changes anything. On dark ground the two halves look like the whole light added
local TINT = 0.5
local function Light(file, layer, ...)
	local t = glow:CreateTexture(nil, layer or "ARTWORK")
	t:SetTexture(MEDIA .. file)
	t:SetBlendMode("ADD")
	local tint = glow:CreateTexture(nil, "BORDER")
	tint:SetTexture(MEDIA .. file)
	tint:SetBlendMode("BLEND")
	t:SetPoint(...)
	tint:SetPoint(...)
	t.tint = tint
	return t
end
local halo, ring, beam = Light("glow_halo", nil, "CENTER"), Light("glow_ring", "OVERLAY", "CENTER"), Light("glow_beam", nil, "BOTTOM", glow, "CENTER")
local function Size(t, w, h)
	t:SetSize(w, h)
	t.tint:SetSize(w, h)
end
local function Alpha(t, a)
	t:SetAlpha(a * (1 - TINT))
	t.tint:SetAlpha(a * TINT)
end
local function Shown(t, on)
	t:SetShown(on)
	t.tint:SetShown(on)
end

local clock = 0
glow:SetScript("OnUpdate", function(_, elapsed)
	clock = clock + (elapsed or 0)
	local db = ns.db.glow
	local rich = glow.rich
	local size = SIZE * db.size / 100 * (rich and 1.35 or 1)
	local alpha = (db.alpha or 30) / 100 -- it adds light to the scene: a little is plenty
	if rich then alpha = math.min(1, alpha * 2.5) end
	local pulse = 0.5 + 0.5 * math.sin(clock * 4) -- 0..1, about twice a second
	if db.style == "ring" then
		Size(halo, size * 0.8, size * 0.8)
		Alpha(halo, alpha * 0.35)
	elseif db.style == "beam" then
		Size(beam, size * 0.6, size * 3)
		Alpha(beam, alpha * (0.6 + 0.4 * pulse))
		Size(halo, size, size)
		Alpha(halo, alpha * (0.5 + 0.3 * pulse))
	else
		Size(halo, size * (1 + 0.1 * pulse), size * (1 + 0.1 * pulse))
		Alpha(halo, alpha * (0.6 + 0.4 * pulse))
	end
	if db.style == "ring" or rich then
		local grow = (clock % 1.4) / 1.4 -- a ring every 1.4 s, growing and fading
		Size(ring, size * (0.5 + grow), size * (0.5 + grow))
		Alpha(ring, alpha * (1 - grow))
	end
end)

local function ShowStyle()
	local style = ns.db.glow.style
	Shown(ring, style == "ring" or glow.rich == true)
	Shown(beam, style == "beam")
	Shown(halo, true)
end

-- A call that can fail or answer with a secret: its answer, or nil
local function Ask(f, ...)
	if not f then return nil end
	local ok, v = pcall(f, ...)
	if not ok or ns.IsSecret(v) then return nil end
	return v
end

-- What the object is, from the cursor the game would show over it. It comes as a file number, or
-- as a name (a path, or an atlas): both are read
local probe = UIParent:CreateTexture(nil, "BACKGROUND")
probe:Hide()
local byFile
local function FileID(path)
	local id = Ask(GetFileIDFromPath, path) or Ask(GetFileIDFromPath, path .. ".blp")
	return type(id) == "number" and id or nil
end
-- The cursors' names in lower case, the longer first (QuestTurnIn before Quest)
local CURSOR_WORDS, BY_WORD = {}, {}
for cursor, kind in pairs(CURSORS) do
	table.insert(CURSOR_WORDS, cursor:lower())
	BY_WORD[cursor:lower()] = kind
end
table.sort(CURSOR_WORDS, function(a, b) return #a > #b end)
local function FromName(text)
	if type(text) ~= "string" or ns.IsSecret(text) then return end
	local lower = text:lower()
	for _, word in ipairs(CURSOR_WORDS) do
		if lower:find(word, 1, true) then return BY_WORD[word], lower:find("unable", 1, true) ~= nil end
	end
end
local function FromCursor(unit)
	if not SetUnitCursorTexture then return end
	probe:SetTexture(nil)
	-- true: the low-priority cursors too, the ones objects in the world have
	if not Ask(SetUnitCursorTexture, probe, unit, nil, true) then return end
	local file = Ask(probe.GetTexture, probe)
	if type(file) == "number" then
		if not byFile then
			byFile = {}
			for cursor, kind in pairs(CURSORS) do
				local id = FileID("Interface\\Cursor\\" .. cursor)
				if id then byFile[id] = { kind, false } end
				id = FileID("Interface\\Cursor\\Unable" .. cursor)
				if id then byFile[id] = { kind, true } end
			end
		end
		local known = byFile[file]
		if known then return known[1], known[2] end
	end
	local kind, unable = FromName(file)
	if kind then return kind, unable end
	return FromName(probe.GetAtlas and Ask(probe.GetAtlas, probe))
end

local function IsChest(name)
	local lower = name:lower()
	for _, w in ipairs(CHEST_WORDS) do
		if lower:find(w, 1, true) then return true end
	end
	return false
end

-- What it is: ore, herb, chest, quest or other; and whether you can't use it yet
function ns.GlowClassify(unit)
	local kind, unable = FromCursor(unit)
	if kind == "quest" then return kind end
	if C_QuestLog and C_QuestLog.UnitIsRelatedToActiveQuest then
		local ok, yes = pcall(C_QuestLog.UnitIsRelatedToActiveQuest, unit)
		if ok and not ns.IsSecret(yes) and yes == true then return "quest" end
	end
	if kind then return kind, unable end
	local name = UnitName(unit)
	if type(name) == "string" and not ns.IsSecret(name) and IsChest(name) then return "chest" end
	return "other"
end

local function Hide(seen)
	glow:Hide()
	ns.glowNow = nil
	ns.glowSeen = seen -- something there, without a nameplate to put the light on
end

-- The nameplates on screen, by unit (nameplate1…): the interact target's can be among them
local plateUnits = {}
local function PlateOf(unit)
	return C_NamePlate and Ask(C_NamePlate.GetNamePlateForUnit, unit)
end

-- The interact target: whether there's one, and the unit and nameplate to put the light on.
-- An object in the world doesn't "exist" for UnitExists: UnitIsGameObject is what says it's there
local function Target()
	local object = Ask(UnitIsGameObject, UNIT)
	if object == false then return false end -- nothing, or a creature or a body
	if object ~= true and Ask(UnitExists, UNIT) ~= true then return false end
	local plate = PlateOf(UNIT)
	if plate then return true, UNIT, plate end
	-- Some clients give its nameplate only under the nameplate's own unit
	for unit in pairs(plateUnits) do
		if Ask(UnitIsUnit, unit, UNIT) == true or Ask(UnitIsGameObject, unit) == true then
			plate = PlateOf(unit)
			if plate then return true, unit, plate end
		end
	end
	return true
end

-- Light up the interact target, or not
function ns.GlowEvaluate()
	local db = ns.db.glow
	if not (db.enabled and applied) then return Hide() end
	-- The game can put objects' icons back off after a loading screen, and with them their nameplates
	if not InCombatLockdown() and GetValue("SoftTargetIconGameObject") == "0" then SetValue("SoftTargetIconGameObject", 1) end
	local object = Ask(UnitIsGameObject, UNIT)
	if object == true then
		ObjectPlates(true)
	elseif object == false and Ask(UnitExists, UNIT) == true then
		ObjectPlates(false) -- a creature or a body: no nameplate, so no health bar
	end
	local there, unit, plate = Target()
	if not there then return Hide() end
	if not plate then
		local name = Ask(UnitName, UNIT)
		return Hide({ name = type(name) == "string" and name or nil })
	end
	local kind, unable = ns.GlowClassify(unit)
	if kind == "other" and unit ~= UNIT then kind, unable = ns.GlowClassify(UNIT) end
	local guid = Ask(UnitGUID, unit) or Ask(UnitGUID, UNIT)
	-- A vein or herb FarmGod knows: the skill it asks for against yours, and what it's worth
	local node = ns.NodeOf and ns.NodeOf(guid)
	local skill, rich
	if node then
		if kind == "other" then kind = node.kind end
		local rank, _, can = ns.GatherRank(node.kind)
		if can and can < node.skill then unable = true end
		if db.colours == "skill" and rank and rank < ns.SKILL_RED_TOP then skill = ns.SkillUpColour(node.skill, can) end
		local each = ns.NodeValue(node)
		if (db.rich > 0 and each and each >= db.rich * 10000) or (ns.Watched and ns.Watched(node.item)) then rich = each or 0 end
	end
	if not db[kind] or (unable and not db.unable) then return Hide() end
	local r, g, b = unpack(COLORS[skill or (unable and "unable" or kind)])
	for _, t in ipairs({ halo, ring, beam }) do
		t:SetVertexColor(r, g, b)
		t.tint:SetVertexColor(r, g, b)
	end
	glow:ClearAllPoints()
	if not pcall(glow.SetPoint, glow, "CENTER", plate, "CENTER", 0, db.height) then return Hide() end
	glow.rich = rich ~= nil
	ShowStyle()
	glow:Show()
	local name = Ask(UnitName, unit) or Ask(UnitName, UNIT)
	ns.glowNow = { name = type(name) == "string" and name or nil, kind = kind, unable = unable, skill = skill,
		required = node and node.skill, rich = rich }
	ns.glowSeen = nil
	if type(guid) == "string" and not ns.IsSecret(guid) and guid ~= lastGUID then
		lastGUID = guid
		if rich and db.richSound then
			PlaySound(SOUNDKIT.RAID_WARNING or 8959)
		elseif db.sound and NODES[kind] and not unable then
			PlaySound(SOUNDKIT.MAP_PING or 3175)
		end
	end
end

-- Put FarmGod's values on the game's settings, keeping yours the first time
local function Apply()
	if ns.LueurLoaded() then return end
	if InCombatLockdown() then pending = "apply" return end
	pending, fight = nil, false
	if not ns.db.glowSaved then
		local saved = {}
		for _, name in ipairs(CVARS) do saved[name] = GetValue(name) or false end
		ns.db.glowSaved = saved
	end
	for name, v in pairs(Wanted()) do SetValue(name, v) end
	applied = true
	ns.GlowEvaluate()
end

-- Give the game your values back
local function Restore()
	if InCombatLockdown() then pending = "restore" return end
	pending, fight = nil, false
	local saved = ns.db.glowSaved
	if saved then
		for name, v in pairs(saved) do
			if v ~= false then SetValue(name, v) end
		end
	end
	ns.db.glowSaved = nil
	applied = false
	ns.GlowEvaluate()
end

-- After an option changes: the range and arc on the game's settings, and the light
function ns.UpdateGlow()
	if ns.db.glow.enabled and not ns.LueurLoaded() then Apply() elseif applied or ns.db.glowSaved then Restore() end
	ns.GlowEvaluate()
end

function ns.SetGlow(on)
	local db = ns.db.glow
	if on == nil then on = not db.enabled end
	db.enabled = on
	if ns.LueurLoaded() then
		ns.Print(L.GLOW_LUEUR)
	else
		ns.Print(on and L.GLOW_ON or L.GLOW_OFF)
	end
	ns.UpdateGlow()
	if ns.RefreshOptionsPage then ns.RefreshOptionsPage("gather") end
end

-- A line for the options: what's going on
function ns.GlowStatus()
	local db = ns.db.glow
	if ns.LueurLoaded() then return L.GLOW_LUEUR end
	if not db.enabled then return L.GLOW_STATE_OFF end
	if pending then return L.GLOW_COMBAT end
	local now = ns.glowNow
	if now then
		local what = L.GLOW_KIND[now.kind]
		if now.unable then
			what = now.required and format(L.GLOW_NEEDS, what, now.required) or format(L.GLOW_UNABLE, what)
		elseif now.skill then
			what = what .. ", " .. L.GLOW_SKILL[now.skill]
		end
		if now.rich then what = what .. ", " .. format(L.GLOW_WORTH, ns.Money(now.rich, true)) end
		return format(L.GLOW_NOW, now.name or "?", what)
	end
	if fight and InCombatLockdown() then return L.GLOW_FIGHT end
	if ns.glowSeen then return format(L.GLOW_NO_PLATE, ns.glowSeen.name or "?") end
	return L.GLOW_WAITING
end

-- Look again every so often: the nameplate can come a moment after the target
local watch = CreateFrame("Frame")
local since = 0
watch:SetScript("OnUpdate", function(_, elapsed)
	since = since + (elapsed or 0)
	if since < 0.25 then return end
	since = 0
	if applied then ns.GlowEvaluate() end
end)

local events = CreateFrame("Frame")
ns.Listen(events, "PLAYER_LOGIN", "PLAYER_ENTERING_WORLD", "PLAYER_REGEN_DISABLED", "PLAYER_REGEN_ENABLED", "PLAYER_LOGOUT",
	"PLAYER_SOFT_INTERACT_CHANGED", "NAME_PLATE_UNIT_ADDED", "NAME_PLATE_UNIT_REMOVED")
events:SetScript("OnEvent", function(_, event, unit)
	local db = ns.db.glow
	if (event == "NAME_PLATE_UNIT_ADDED" or event == "NAME_PLATE_UNIT_REMOVED") and type(unit) == "string" and not ns.IsSecret(unit) then
		plateUnits[unit] = event == "NAME_PLATE_UNIT_ADDED" or nil
	end
	if event == "PLAYER_LOGIN" or event == "PLAYER_ENTERING_WORLD" then
		-- Again after each loading screen: the game can put an object's icon back off
		if db.enabled then Apply() elseif ns.db.glowSaved then Restore() end -- (a crash left ours on)
	elseif event == "PLAYER_REGEN_DISABLED" then
		-- The settings can still change now: the fight's lockdown starts after this event
		fight = applied
		ObjectPlates(false)
		ns.GlowEvaluate()
	elseif event == "PLAYER_REGEN_ENABLED" then
		fight = false
		if pending == "apply" then Apply() elseif pending == "restore" then Restore() end
		ns.GlowEvaluate()
	elseif event == "PLAYER_LOGOUT" then
		-- Yours go back before the game saves its settings: turning FarmGod off leaves nothing behind
		if applied and not InCombatLockdown() then Restore() end
	else
		ns.GlowEvaluate()
	end
end)

ns.commands.glow = function() ns.SetGlow() end
ns.commands.brillo = ns.commands.glow
