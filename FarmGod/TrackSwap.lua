local _, ns = ...
local L = ns.L

-- Find Herbs and Find Minerals, both: every few seconds the one that's off goes on. If Forever lets
-- the two stay on together (ForeverTrack says it does; a hunter's track and Find Minerals don't),
-- both stay on and nothing alternates any more. Each change costs a global cooldown, so only out of
-- combat, not while casting or looting, alive, not on a flight, in the open world and, if you want,
-- only moving or mounted. C_Minimap.SetTracking works without a click in Forever (HunterGod's
-- TrackingKeep does the same)
local HERBS, MINERALS = 2383, 2580
local TICK = 0.5
local lastSwap = -100
local looting = false
ns.trackSwap = { together = nil } -- true once the two were seen on together

local function Now() return GetTime() end

local function Plain(value)
	if ns.IsSecret(value) then return nil end
	return value
end

local function SetTrackingAt(i, on)
	if C_Minimap and C_Minimap.SetTracking then
		C_Minimap.SetTracking(i, on)
	elseif SetTracking then
		SetTracking(i, on)
	end
end

-- The herbs and minerals entries of the minimap's tracking list: { index, active }; nil if missing
function ns.GatherTracks()
	if not (C_Minimap and C_Minimap.GetNumTrackingTypes and C_Minimap.GetTrackingInfo) then return end
	local count = Plain(C_Minimap.GetNumTrackingTypes())
	if type(count) ~= "number" then return end
	local herbName, oreName = ns.SpellName(HERBS), ns.SpellName(MINERALS)
	local herb, ore
	for i = 1, count do
		local info = C_Minimap.GetTrackingInfo(i)
		if type(info) == "table" and not ns.IsSecret(info.name) and not ns.IsSecret(info.active) then
			local id = Plain(info.spellID)
			local entry = { index = i, active = info.active and true or false, name = info.name, texture = info.texture }
			if id == HERBS or (herbName and info.name == herbName) then
				herb = entry
			elseif id == MINERALS or (oreName and info.name == oreName) then
				ore = entry
			end
		end
	end
	return herb, ore
end

local function Busy()
	if InCombatLockdown() or looting then return true end
	local dead = UnitIsDeadOrGhost("player")
	if dead and not ns.IsSecret(dead) then return true end
	if UnitOnTaxi and Plain(UnitOnTaxi("player")) then return true end
	local inside = Plain((IsInInstance()))
	if inside then return true end
	if UnitCastingInfo and UnitCastingInfo("player") then return true end
	if UnitChannelInfo and UnitChannelInfo("player") then return true end
	local db = ns.db.gather
	if db.moving then
		local speed = Plain(GetUnitSpeed("player"))
		if not speed or speed <= 0 then return true end
	end
	if db.mounted and not Plain(IsMounted and IsMounted()) then return true end
	return false
end

function ns.TrackSwapTick()
	if not (ns.db and ns.db.gather.swap) or Busy() then return end
	local herb, ore = ns.GatherTracks()
	if not (herb and ore) then return end -- it takes both professions' tracking
	if herb.active and ore.active then
		ns.trackSwap.together = true
		return
	end
	if Now() - lastSwap < ns.db.gather.interval then return end
	lastSwap = Now()
	-- The one that's off; with both off, herbs first
	SetTrackingAt((herb.active and ore or herb).index, true)
end

function ns.ToggleTrackSwap()
	local db = ns.db.gather
	db.swap = not db.swap
	ns.Print(db.swap and L.SWAP_ON or L.SWAP_OFF)
	if ns.RefreshOptionsPage then ns.RefreshOptionsPage("gather") end
end
FarmGod_ToggleTrackSwap = function() ns.ToggleTrackSwap() end -- for its key binding

local events = CreateFrame("Frame")
ns.Listen(events, "PLAYER_LOGIN", "LOOT_OPENED", "LOOT_CLOSED")
events:SetScript("OnEvent", function(_, event)
	if event == "LOOT_OPENED" then
		looting = true
	elseif event == "LOOT_CLOSED" then
		looting = false
	else
		C_Timer.NewTicker(TICK, ns.TrackSwapTick)
	end
end)

ns.commands.swap = function() ns.ToggleTrackSwap() end
ns.commands.alternar = ns.commands.swap
