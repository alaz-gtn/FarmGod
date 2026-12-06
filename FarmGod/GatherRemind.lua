local _, ns = ...
local L = ns.L

-- A reminder when neither Find Herbs nor Find Minerals is on out in the world: a button with the
-- one you had on last (or the one you know), and a click out of combat puts it on. Not in a fight,
-- dead, on a flight or in a dungeon; nor while it alternates the two (TrackSwap.lua puts them on
-- itself), nor with another tracking on, as you picked that one (a hunter's Track Beasts...).
-- The class addons (MageGod, HunterGod...) have the same reminder in their Gathering.lua: they ask
-- FarmGod_ShowsGather() and leave it to FarmGod while this one is on, so it never shows twice
local TICK = 1

local frame = CreateFrame("Button", "FarmGodGatherRemind", UIParent)
frame:SetSize(36, 36)
frame:SetFrameStrata("MEDIUM")
frame:RegisterForClicks("LeftButtonUp")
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

-- The class addons' Gathering.lua asks this: true while FarmGod shows the reminder itself
FarmGod_ShowsGather = function()
	return ns.db ~= nil and ns.db.gather.remind == true
end

local function Plain(value)
	if ns.IsSecret(value) then return nil end
	return value
end

-- Another tracking spell on, not herbs or minerals: you picked it (a hunter's Track Beasts, a
-- dwarf's Find Treasure...). Only spells count: the list also holds the town entries (flight
-- master, mailbox...), on by default, and those would keep the reminder quiet for good
local function OtherOn(herb, ore)
	local count = C_Minimap and C_Minimap.GetNumTrackingTypes and Plain(C_Minimap.GetNumTrackingTypes())
	if type(count) ~= "number" then return false end
	for i = 1, count do
		local info = C_Minimap.GetTrackingInfo(i)
		if type(info) == "table" and (herb == nil or i ~= herb.index) and (ore == nil or i ~= ore.index) then
			local spell, on = Plain(info.spellID), Plain(info.active)
			if type(spell) == "number" and spell > 0 and Plain(info.type) ~= "other" and on then return true end
		end
	end
	return false
end

-- Out in the world, free to change it
local function Free()
	if InCombatLockdown() then return false end
	local dead = UnitIsDeadOrGhost("player")
	if dead and not ns.IsSecret(dead) then return false end
	if UnitOnTaxi and Plain(UnitOnTaxi("player")) then return false end
	local inside = IsInInstance()
	if ns.IsSecret(inside) or inside then return false end
	return true
end

-- What to remind you of now: the tracking list's entry, or nil
function ns.GatherRemindPick()
	local db = ns.db and ns.db.gather
	if not (db and db.remind) then return end
	local herb, ore = ns.GatherTracks()
	if not (herb or ore) then return end
	if (herb and herb.active) or (ore and ore.active) then
		db.last = herb and herb.active and "herbs" or "minerals"
		return
	end
	if db.swap or not Free() or OtherOn(herb, ore) then return end
	if db.last == "minerals" and ore then return ore, "minerals" end
	if herb then return herb, "herbs" end
	return ore, "minerals"
end

local ICONS = { herbs = 2383, minerals = 2580 }

function ns.UpdateGatherRemind()
	if not ns.db then return end
	if InCombatLockdown() then
		frame:Hide()
		return
	end
	local entry, key = ns.GatherRemindPick()
	if not entry and ns.unlocked then
		-- A sample to drag around
		entry, key = { name = ns.SpellName(ICONS.herbs) }, "herbs"
	end
	frame.entry = entry
	if not entry then
		frame:Hide()
		return
	end
	frame.icon:SetTexture(entry.texture or (C_Spell and C_Spell.GetSpellTexture and C_Spell.GetSpellTexture(ICONS[key])))
	frame.text:SetText(L.GATHER_REMIND_OFF)
	frame:Show()
end

frame:SetScript("OnClick", function(self)
	local entry = self.entry
	if not (entry and entry.index) or InCombatLockdown() or ns.unlocked then return end
	if C_Minimap and C_Minimap.SetTracking then
		C_Minimap.SetTracking(entry.index, true)
	elseif SetTracking then
		SetTracking(entry.index, true)
	end
	ns.UpdateGatherRemind()
end)
frame:SetScript("OnEnter", function(self)
	if not self.entry then return end
	GameTooltip:SetOwner(self, "ANCHOR_BOTTOM")
	GameTooltip:AddLine(self.entry.name or "", 1, 1, 1)
	GameTooltip:AddLine(L.GATHER_REMIND_CLICK, 0.4, 0.8, 1)
	GameTooltip:Show()
end)
frame:SetScript("OnLeave", function() GameTooltip:Hide() end)

local events = CreateFrame("Frame")
ns.Listen(events, "PLAYER_LOGIN", "MINIMAP_UPDATE_TRACKING", "PLAYER_ENTERING_WORLD", "ZONE_CHANGED_NEW_AREA",
	"PLAYER_REGEN_DISABLED", "PLAYER_REGEN_ENABLED")
events:SetScript("OnEvent", function(_, event)
	if event == "PLAYER_LOGIN" then
		ns.Movable(frame, "gatherRemind", { "TOP", "TOP", 0, -170 }, L.GATHER_REMIND_NAME)
		table.insert(ns.refreshers, ns.UpdateGatherRemind)
		C_Timer.NewTicker(TICK, ns.UpdateGatherRemind)
	elseif event == "PLAYER_REGEN_DISABLED" then
		frame:Hide()
		return
	end
	ns.UpdateGatherRemind()
end)
