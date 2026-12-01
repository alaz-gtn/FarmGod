local _, ns = ...
local L = ns.L

-- What you near lights up: ore veins, herbs, chests and quest objects. The game picks one object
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
	quest = { 0.35, 0.8, 1 }, other = { 0.85, 0.85, 1 }, unable = { 0.55, 0.55, 0.55 },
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

-- The light: a halo, a ring or a beam, coloured by what it is, pulsing
local glow = CreateFrame("Frame", "FarmGodGlow", UIParent)
glow:SetFrameStrata("BACKGROUND")
glow:EnableMouse(false)
glow:SetSize(SIZE, SIZE)
glow:Hide()
local function Light(file, layer)
	local t = glow:CreateTexture(nil, layer or "ARTWORK")
	t:SetTexture(MEDIA .. file)
	t:SetBlendMode("ADD")
	return t
end
local halo, ring, beam = Light("glow_halo"), Light("glow_ring", "OVERLAY"), Light("glow_beam")
halo:SetPoint("CENTER")
ring:SetPoint("CENTER")
beam:SetPoint("BOTTOM", glow, "CENTER")

local clock = 0
glow:SetScript("OnUpdate", function(_, elapsed)
	clock = clock + (elapsed or 0)
	local db = ns.db.glow
	local size = SIZE * db.size / 100
	local pulse = 0.5 + 0.5 * math.sin(clock * 4) -- 0..1, about twice a second
	if db.style == "ring" then
		local grow = (clock % 1.4) / 1.4 -- a ring every 1.4 s, growing and fading
		ring:SetSize(size * (0.5 + grow), size * (0.5 + grow))
		ring:SetAlpha(1 - grow)
		halo:SetSize(size * 0.8, size * 0.8)
		halo:SetAlpha(0.35)
	elseif db.style == "beam" then
		beam:SetSize(size * 0.6, size * 3)
		beam:SetAlpha(0.6 + 0.4 * pulse)
		halo:SetSize(size, size)
		halo:SetAlpha(0.5 + 0.3 * pulse)
	else
		halo:SetSize(size * (1 + 0.1 * pulse), size * (1 + 0.1 * pulse))
		halo:SetAlpha(0.55 + 0.45 * pulse)
	end
end)

local function ShowStyle()
	local style = ns.db.glow.style
	ring:SetShown(style == "ring")
	beam:SetShown(style == "beam")
	halo:Show()
end

-- What the object is, from the cursor the game would show over it
local probe = UIParent:CreateTexture(nil, "BACKGROUND")
probe:Hide()
local byFile
local function FromCursor(unit)
	if not SetUnitCursorTexture then return end
	probe:SetTexture(nil)
	local ok, has = pcall(SetUnitCursorTexture, probe, unit)
	if not ok or not has or ns.IsSecret(has) then return end
	local file = probe:GetTexture()
	local name
	if type(file) == "number" and GetFileIDFromPath then
		if not byFile then
			byFile = {}
			for cursor in pairs(CURSORS) do
				for _, prefix in ipairs({ "", "Unable" }) do
					local id = GetFileIDFromPath("Interface\\Cursor\\" .. prefix .. cursor)
					if id then byFile[id] = prefix .. cursor end
				end
			end
		end
		name = byFile[file]
	elseif type(file) == "string" and not ns.IsSecret(file) then
		name = file:match("[Cc][Uu][Rr][Ss][Oo][Rr][\\/](%w+)")
	end
	if not name then return end
	local base = name:match("^Unable(.+)")
	return CURSORS[base or name], base ~= nil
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

local function Hide()
	glow:Hide()
	ns.glowNow = nil
end

-- Light up the interact target, or not
function ns.GlowEvaluate()
	local db = ns.db.glow
	if not (db.enabled and applied) then return Hide() end
	-- The game can put objects' icons back off after a loading screen, and with them their nameplates
	if not InCombatLockdown() and GetValue("SoftTargetIconGameObject") == "0" then SetValue("SoftTargetIconGameObject", 1) end
	local ok, exists = pcall(UnitExists, UNIT)
	if not ok or ns.IsSecret(exists) or not exists then return Hide() end
	if UnitIsGameObject then
		local fine, object = pcall(UnitIsGameObject, UNIT)
		if fine and not ns.IsSecret(object) and object == false then return Hide() end -- a creature or a body
	end
	local plate = C_NamePlate and C_NamePlate.GetNamePlateForUnit and C_NamePlate.GetNamePlateForUnit(UNIT)
	if not plate then return Hide() end
	local kind, unable = ns.GlowClassify(UNIT)
	if not db[kind] or (unable and not db.unable) then return Hide() end
	local r, g, b = unpack(COLORS[unable and "unable" or kind])
	for _, t in ipairs({ halo, ring, beam }) do t:SetVertexColor(r, g, b) end
	glow:ClearAllPoints()
	if not pcall(glow.SetPoint, glow, "CENTER", plate, "CENTER", 0, db.height) then return Hide() end
	ShowStyle()
	glow:Show()
	local name = UnitName(UNIT)
	ns.glowNow = { name = type(name) == "string" and not ns.IsSecret(name) and name or nil, kind = kind, unable = unable }
	local guid = UnitGUID(UNIT)
	if type(guid) == "string" and not ns.IsSecret(guid) and guid ~= lastGUID then
		lastGUID = guid
		if db.sound and NODES[kind] and not unable then PlaySound(SOUNDKIT.MAP_PING or 3175) end
	end
end

-- Put FarmGod's values on the game's settings, keeping yours the first time
local function Apply()
	if ns.LueurLoaded() then return end
	if InCombatLockdown() then pending = "apply" return end
	pending = nil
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
	pending = nil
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
		local what = now.unable and format(L.GLOW_UNABLE, L.GLOW_KIND[now.kind]) or L.GLOW_KIND[now.kind]
		return format(L.GLOW_NOW, now.name or "?", what)
	end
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
ns.Listen(events, "PLAYER_LOGIN", "PLAYER_ENTERING_WORLD", "PLAYER_REGEN_ENABLED", "PLAYER_LOGOUT",
	"PLAYER_SOFT_INTERACT_CHANGED", "NAME_PLATE_UNIT_ADDED", "NAME_PLATE_UNIT_REMOVED")
events:SetScript("OnEvent", function(_, event)
	local db = ns.db.glow
	if event == "PLAYER_LOGIN" or event == "PLAYER_ENTERING_WORLD" then
		-- Again after each loading screen: the game can put an object's icon back off
		if db.enabled then Apply() elseif ns.db.glowSaved then Restore() end -- (a crash left ours on)
	elseif event == "PLAYER_REGEN_ENABLED" then
		if pending == "apply" then Apply() elseif pending == "restore" then Restore() end
	elseif event == "PLAYER_LOGOUT" then
		-- Yours go back before the game saves its settings: turning FarmGod off leaves nothing behind
		if applied and not InCombatLockdown() then Restore() end
	else
		ns.GlowEvaluate()
	end
end)

ns.commands.glow = function() ns.SetGlow() end
ns.commands.brillo = ns.commands.glow
