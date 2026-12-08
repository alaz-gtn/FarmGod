local _, ns = ...
local L = ns.L

-- A reminder when neither Find Herbs nor Find Minerals is on out in the world: a button with the
-- one you had on last (or the one you know), and a click out of combat casts it. Not in a fight,
-- dead, on a flight or in a dungeon; nor while it alternates the two (TrackSwap.lua puts them on
-- itself), nor with another tracking spell on, as you picked that one (a hunter's Track Beasts...).
-- The class addons (MageGod, HunterGod...) have the same reminder in their Gathering.lua: they ask
-- FarmGod_ShowsGather() and leave it to FarmGod while this one is on, so it never shows twice.
-- Like theirs, it goes by the spells you know, not by finding them in the minimap's tracking list
-- (1.5.0 needed them there and never showed for some), and the click casts the spell
local TICK = 1
local GATHER = {
	{ key = "herbs", spell = 2383 }, -- Find Herbs (Herbalism)
	{ key = "minerals", spell = 2580 }, -- Find Minerals (Mining)
}

local frame = CreateFrame("Button", "FarmGodGatherRemind", UIParent, "SecureActionButtonTemplate")
frame:SetSize(36, 36)
frame:SetFrameStrata("MEDIUM")
frame:RegisterForClicks("AnyUp", "AnyDown")
frame:Hide()
frame.icon = frame:CreateTexture(nil, "ARTWORK")
frame.icon:SetAllPoints()
frame.icon:SetTexCoord(0.08, 0.92, 0.08, 0.92)
frame.edge = frame:CreateTexture(nil, "BACKGROUND")
frame.edge:SetPoint("TOPLEFT", -2, 2)
frame.edge:SetPoint("BOTTOMRIGHT", 2, -2)
frame.edge:SetColorTexture(0.95, 0.76, 0.31, 0.9)
frame.text = frame:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
frame.text:SetPoint("TOP", frame, "BOTTOM", 0, -3)
frame:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square", "ADD")
ns.gatherRemind = frame

-- The ...God addon of your class, if it's on: it shows this reminder in its own row, where you
-- had it before 1.5.0, and FarmGod leaves it to it (8 Dec 2026: the button apart, up on the
-- screen, went unseen: "sigo sin el aviso de las hierbas")
local CLASS_ADDON = {
	DRUID = "DruidGod", HUNTER = "HunterGod", MAGE = "MageGod", PALADIN = "PaladinGod", PRIEST = "PriestGod",
	ROGUE = "RogueGod", SHAMAN = "ShamanGod", WARLOCK = "WarlockGod", WARRIOR = "WarriorGod",
}
local function ClassAddon()
	local _, class = UnitClass("player")
	local name = class and CLASS_ADDON[class]
	local loaded = C_AddOns and C_AddOns.IsAddOnLoaded or IsAddOnLoaded
	if name and loaded and loaded(name) then return name end
end
ns.GatherClassAddon = ClassAddon

-- The class addons' Gathering.lua asks this: true while FarmGod shows the reminder itself, which
-- it does only when no addon of your class does
FarmGod_ShowsGather = function()
	return ns.db ~= nil and ns.db.gather.remind == true and ClassAddon() == nil
end

local function Plain(value)
	if ns.IsSecret(value) then return nil end
	return value
end

local function SpellIcon(id)
	if C_Spell and C_Spell.GetSpellTexture then return C_Spell.GetSpellTexture(id) end
	return GetSpellTexture and GetSpellTexture(id)
end

-- Do you know it: by its ID, or by its name in your spellbook if Forever gave it another
local function Knows(id)
	local known
	if IsPlayerSpell then known = IsPlayerSpell(id) elseif IsSpellKnown then known = IsSpellKnown(id) end
	if Plain(known) then return true end
	local name = ns.SpellName(id)
	if name and C_Spell and C_Spell.GetSpellInfo then
		local info = C_Spell.GetSpellInfo(name)
		return type(info) == "table" and not ns.IsSecret(info)
	end
	return false
end

-- Another tracking spell on, not herbs or minerals: its name. Only spells count: the list also
-- holds the town entries (flight master, mailbox...), on by default
local function OtherOn(herb, ore)
	local count = C_Minimap and C_Minimap.GetNumTrackingTypes and Plain(C_Minimap.GetNumTrackingTypes())
	if type(count) ~= "number" then return end
	for i = 1, count do
		local info = C_Minimap.GetTrackingInfo(i)
		if type(info) == "table" and (herb == nil or i ~= herb.index) and (ore == nil or i ~= ore.index) then
			local spell, on = Plain(info.spellID), Plain(info.active)
			if type(spell) == "number" and spell > 0 and Plain(info.type) ~= "other" and on then
				return Plain(info.name) or tostring(spell)
			end
		end
	end
end

-- Not out in the world, free to change it: why not
local function Busy()
	if InCombatLockdown() then return "combat" end
	local dead = UnitIsDeadOrGhost("player")
	if dead and not ns.IsSecret(dead) then return "dead" end
	if UnitOnTaxi and Plain(UnitOnTaxi("player")) then return "taxi" end
	local inside = IsInInstance()
	if ns.IsSecret(inside) or inside then return "instance" end
end

-- What to remind you of now: { key, name, spell, texture }; or nil, why not and a name
function ns.GatherRemindPick()
	local db = ns.db and ns.db.gather
	if not (db and db.remind) then return nil, "off" end
	local class = ClassAddon()
	if class then return nil, "class", class end
	local herb, ore = ns.GatherTracks()
	local entries = { herbs = herb, minerals = ore }
	local have = {}
	for _, g in ipairs(GATHER) do
		local entry = entries[g.key]
		if entry or Knows(g.spell) then have[g.key] = true end
		if entry and entry.active then
			db.last = g.key
			return nil, "on", entry.name
		end
	end
	if not (have.herbs or have.minerals) then return nil, "unknown" end
	if db.swap then return nil, "swap" end
	local busy = Busy()
	if busy then return nil, busy end
	local other = OtherOn(herb, ore)
	if other then return nil, "other", other end
	local pick
	for _, g in ipairs(GATHER) do
		if have[g.key] and (not pick or g.key == db.last) then pick = g end
	end
	local entry = entries[pick.key]
	local name = ns.SpellName(pick.spell) or (entry and entry.name)
	return {
		key = pick.key,
		name = name,
		spell = name,
		texture = (entry and entry.texture) or SpellIcon(pick.spell),
	}
end

local function SetSpell(spell)
	if frame:GetAttribute("spell") == spell then return end
	frame:SetAttribute("type", spell and "spell" or nil)
	frame:SetAttribute("spell", spell)
end

function ns.UpdateGatherRemind()
	if not ns.db then return end
	-- A secure button: shown, hidden and changed only out of combat
	if InCombatLockdown() then return end
	local entry = ns.GatherRemindPick()
	if not entry and ns.unlocked then
		-- A sample to drag around, which casts nothing
		entry = { key = "herbs", name = ns.SpellName(GATHER[1].spell), texture = SpellIcon(GATHER[1].spell) }
	end
	frame.entry = entry
	if not entry then
		frame:Hide()
		return
	end
	SetSpell(not ns.unlocked and entry.spell or nil)
	frame.icon:SetTexture(entry.texture)
	frame.text:SetText(L.GATHER_REMIND_OFF)
	frame:Show()
end

-- After the cast the tracking list changes: look again
frame:SetScript("PostClick", function()
	C_Timer.After(0.3, ns.UpdateGatherRemind)
end)
frame:SetScript("OnEnter", function(self)
	if not self.entry then return end
	GameTooltip:SetOwner(self, "ANCHOR_BOTTOM")
	GameTooltip:AddLine(self.entry.name or "", 1, 1, 1)
	GameTooltip:AddLine(L.GATHER_REMIND_CLICK, 0.4, 0.8, 1)
	GameTooltip:Show()
end)
frame:SetScript("OnLeave", function() GameTooltip:Hide() end)

-- /farmgod tracking: why it shows or not, for when it doesn't
local function Why()
	local entry, why, name = ns.GatherRemindPick()
	if entry then
		ns.Print(L.GATHER_WHY_SHOWN:format(entry.name or "?"))
	else
		ns.Print(L["GATHER_WHY_" .. why:upper()]:format(name or "?"))
	end
end
ns.commands.tracking = Why
ns.commands.rastreo = Why

local events = CreateFrame("Frame")
ns.Listen(events, "PLAYER_LOGIN", "MINIMAP_UPDATE_TRACKING", "PLAYER_ENTERING_WORLD", "ZONE_CHANGED_NEW_AREA",
	"PLAYER_REGEN_DISABLED", "PLAYER_REGEN_ENABLED", "SPELLS_CHANGED")
events:SetScript("OnEvent", function(_, event)
	if event == "PLAYER_LOGIN" then
		ns.Movable(frame, "gatherRemind", { "TOP", "TOP", 0, -170 }, L.GATHER_REMIND_NAME)
		table.insert(ns.refreshers, ns.UpdateGatherRemind)
		C_Timer.NewTicker(TICK, ns.UpdateGatherRemind)
	elseif event == "PLAYER_REGEN_DISABLED" then
		-- Hidden before the lockdown starts, so it doesn't stay up through the fight
		frame:Hide()
		return
	end
	ns.UpdateGatherRemind()
end)
