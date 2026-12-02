local _, ns = ...
local L = ns.L

-- Items you want to be told of when they drop (Arcane Crystal, Essence of Fire...), whatever they're
-- worth: a sound, its name in the middle of the screen and a line in the chat. For all your
-- characters. A vein or herb that gives one also lights up as something valuable
local PURPLE = { 0.75, 0.45, 1 }

local function Changed()
	if ns.Changed then ns.Changed() end
	if ns.RefreshOptionsPage then ns.RefreshOptionsPage("errands") end
end

function ns.Watched(id)
	return id ~= nil and ns.db.watch[id] ~= nil
end

-- On or off; the link is kept for its name and colour
function ns.SetWatch(id, on, link)
	if on then
		ns.db.watch[id] = type(link) == "string" and link or (ns.db.watch[id] or true)
	else
		ns.db.watch[id] = nil
	end
	Changed()
end

-- The list, by name: { id, link }
function ns.WatchList()
	local list = {}
	for id, link in pairs(ns.db.watch) do
		list[#list + 1] = { id = id, link = type(link) == "string" and link or nil }
	end
	table.sort(list, function(a, b)
		local na, nb = ns.ItemName(a.id, a.link), ns.ItemName(b.id, b.link)
		if na ~= nb then return na < nb end
		return a.id < b.id
	end)
	return list
end

function ns.WatchLooted(itemID, count, link)
	if not ns.Watched(itemID) then return end
	local alerts = ns.db.watchAlerts
	if not alerts.enabled then return end
	ns.Print(format(L.WATCH_LOOTED, link or ns.ItemName(itemID), count))
	if alerts.center and UIErrorsFrame then
		UIErrorsFrame:AddMessage(format(L.WATCH_CENTER, ns.ItemName(itemID, link), count), PURPLE[1], PURPLE[2], PURPLE[3])
	end
	if alerts.sound and SOUNDKIT then PlaySound(SOUNDKIT.RAID_WARNING or 8959) end
end

-- /farmgod alert [item]: on or off for it; alone, the list
local function Command(rest)
	rest = strtrim(rest or "")
	if rest == "" then
		local list = ns.WatchList()
		if #list == 0 then
			ns.Print(L.WATCH_NONE)
			return
		end
		ns.Print(L.WATCH_TITLE)
		for _, one in ipairs(list) do print("  " .. (one.link or ns.ItemName(one.id))) end
		return
	end
	local id, link = ns.ResolveItem(rest)
	if not id then
		ns.Print(format(L.GOAL_UNKNOWN, rest))
		return
	end
	local on = not ns.Watched(id)
	ns.SetWatch(id, on, link)
	local name = link or ns.ItemName(id)
	ns.Print(format(on and L.WATCH_ON or L.WATCH_OFF, name))
end
ns.commands.alert = Command
ns.commands.aviso = Command
ns.commands.avisos = Command
