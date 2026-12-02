local _, ns = ...
local L = ns.L

-- Your bags: the free slots (in bags for anything, not the special ones), how long until they're
-- full at the pace you're filling them this session, and a warning when few are left
local base -- where the pace is counted from: { free, at (the session's time), session }
local warnedLow, warnedFull

local function NumFree(bag)
	if C_Container and C_Container.GetContainerNumFreeSlots then return C_Container.GetContainerNumFreeSlots(bag) end
	if GetContainerNumFreeSlots then return GetContainerNumFreeSlots(bag) end
end

function ns.FreeSlots()
	local free, any = 0, false
	for bag = 0, NUM_BAG_SLOTS or 4 do
		local ok, n, family = pcall(NumFree, bag)
		if ok and type(n) == "number" and not ns.IsSecret(n) and not ns.IsSecret(family) and (family == nil or family == 0) then
			free = free + n
			any = true
		end
	end
	if not any then return nil end
	return free
end

-- Seconds until the bags are full at this session's pace, once it's clear (two slots and two
-- minutes). Emptying them (selling, the bank) starts the count again
function ns.BagsFullIn(free)
	local s = ns.char.current
	if not free or not s or ns.SessionState() ~= "running" then
		base = nil
		return nil
	end
	local now = ns.Elapsed(s)
	if not base or base.session ~= s or free > base.free then
		base = { free = free, at = now, session = s }
		return nil
	end
	local used, took = base.free - free, now - base.at
	if used < 2 or took < 120 then return nil end
	return free * took / used
end

-- The line for the session window: free slots and, if it can tell, when they'll be full
function ns.BagsLine()
	local free = ns.FreeSlots()
	if not free then return nil end
	local fullIn = ns.BagsFullIn(free)
	local text
	if free == 0 then
		text = L.BAGS_NONE
	elseif fullIn then
		text = format(L.BAGS_FULL_IN, free, ns.Clock(fullIn))
	else
		text = format(L.BAGS_FREE, free)
	end
	local warn = ns.db.bags.warn
	local colour = free == 0 and { 1, 0.4, 0.35 } or (warn > 0 and free <= warn and { 1, 0.55, 0.15 } or nil)
	return text, colour
end

-- Few slots left, and full: said once each, until there's room again
function ns.CheckBags()
	local warn = ns.db.bags.warn
	local free = ns.FreeSlots()
	if not free or warn <= 0 then return end
	if free > warn then
		warnedLow, warnedFull = false, false
		return
	end
	if ns.SessionState() ~= "running" then return end
	local text
	if free == 0 and not warnedFull then
		warnedFull, warnedLow = true, true
		text = L.BAGS_FULL_WARN
	elseif free > 0 and not warnedLow then
		warnedLow = true
		text = format(L.BAGS_LOW_WARN, free)
	end
	if not text then return end
	ns.Print(text)
	if UIErrorsFrame then UIErrorsFrame:AddMessage(text, 1, 0.55, 0.15) end
	if SOUNDKIT and ns.db.bags.sound then PlaySound(SOUNDKIT.RAID_WARNING or 8959) end
end

local events = CreateFrame("Frame")
ns.Listen(events, "BAG_UPDATE_DELAYED")
events:SetScript("OnEvent", function()
	ns.CheckBags()
end)
