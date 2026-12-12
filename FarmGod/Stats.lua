local _, ns = ...
local L = ns.L

-- Where the gold comes from: each session keeps its loot by zone (with the time spent in each),
-- by source (mining, herbs, skinning, fishing, pickpocketing, mobs) and by mob. Added up over the
-- history it says where and what pays best, at today's prices
ns.SOURCES = { "mining", "herb", "skin", "fish", "pick", "mob", "other" }

local function Zone()
	local zone = GetRealZoneText and GetRealZoneText()
	if type(zone) ~= "string" or zone == "" or ns.IsSecret(zone) then return "?" end
	return zone
end

local function Bucket(t, key)
	local b = t[key]
	if not b then
		b = { money = 0, items = {} }
		t[key] = b
	end
	return b
end

local function Put(b, itemID, count, copper)
	if itemID then b.items[itemID] = (b.items[itemID] or 0) + count end
	b.money = (b.money or 0) + (copper or 0)
end

-- The time run since the last time given goes to the zone you're in
function ns.StatsFlush(s)
	s = s or ns.char.current
	if not s then return end
	local elapsed = ns.Elapsed(s)
	if s.mark == nil then
		-- A session from before 1.4.0: its time so far went by with nothing noted
		s.mark = elapsed
		return
	end
	s.zones = s.zones or {}
	local gone = elapsed - s.mark
	s.mark = elapsed
	if gone > 0 then
		local z = Bucket(s.zones, Zone())
		z.secs = (z.secs or 0) + gone
	end
end

-- Loot (an item, or copper) into the zone, the source and the mob it came from
function ns.Attribute(s, itemID, count, copper)
	s.zones, s.sources, s.npcs = s.zones or {}, s.sources or {}, s.npcs or {}
	Put(Bucket(s.zones, Zone()), itemID, count, copper)
	local from = ns.LootSource and ns.LootSource()
	Put(Bucket(s.sources, from and from.kind or "other"), itemID, count, copper)
	if from and from.kind == "mob" and from.npc then
		local mob = Bucket(s.npcs, from.npc)
		mob.n = mob.n or 0
		if from.name then mob.name = from.name end
		Put(mob, itemID, count, copper)
	end
end

-- One of an item that's gone (disenchanted) off the zone, the source and the mob it came from:
-- where it was, for what takes its place. The zone you're in first, if it was looted here
local function TakeOne(buckets, itemID, first)
	if not buckets then return end
	local key = first
	if not (key and buckets[key] and (buckets[key].items[itemID] or 0) > 0) then
		key = nil
		for k, b in pairs(buckets) do
			if type(b) == "table" and b.items and (b.items[itemID] or 0) > 0 then
				key = k
				break
			end
		end
	end
	if key == nil then return end
	local items = buckets[key].items
	items[itemID] = items[itemID] > 1 and items[itemID] - 1 or nil
	return key
end

function ns.Unattribute(s, itemID)
	return { zone = TakeOne(s.zones, itemID, Zone()), source = TakeOne(s.sources, itemID), npc = TakeOne(s.npcs, itemID) }
end

-- What took an item's place, where the item was (or here, from "other", if it wasn't anywhere)
function ns.AttributeTo(s, where, itemID, count)
	s.zones, s.sources, s.npcs = s.zones or {}, s.sources or {}, s.npcs or {}
	where = where or {}
	Put(Bucket(s.zones, where.zone or Zone()), itemID, count, 0)
	Put(Bucket(s.sources, where.source or "other"), itemID, count, 0)
	if where.npc then Put(Bucket(s.npcs, where.npc), itemID, count, 0) end
end

-- A mob looted: one more of its kind
function ns.StatsMob(s, npc, name)
	s.npcs = s.npcs or {}
	local mob = Bucket(s.npcs, npc)
	mob.n = (mob.n or 0) + 1
	if name then mob.name = name end
end

-- What a bucket's items are worth now, plus its copper. values: a cache for one count
local function Worth(b, s, values)
	local total = b.money or 0
	for itemID, count in pairs(b.items) do
		local each = values[itemID]
		if not each then
			local quality = s.quality and s.quality[itemID] or ns.ItemQuality(itemID, s.links and s.links[itemID])
			each = ns.ItemValue(itemID, ns.Classify(itemID, quality))
			values[itemID] = each
		end
		total = total + each * count
	end
	return total
end

local function AddItems(into, items)
	for itemID, count in pairs(items) do into[itemID] = (into[itemID] or 0) + count end
end

-- Everything added up over the current session and the history: zones, sources and mobs, the
-- best first
function ns.StatsSummary()
	local sessions = {}
	if ns.char.current then
		ns.StatsFlush(ns.char.current)
		sessions[1] = ns.char.current
	end
	for _, s in ipairs(ns.char.history) do sessions[#sessions + 1] = s end
	local values = {}
	local zones, sources, mobs = {}, {}, {}
	local counted, gathers, looted = 0, {}, 0
	for _, s in ipairs(sessions) do
		if s.zones then
			counted = counted + 1
			for name, z in pairs(s.zones) do
				local into = zones[name] or { name = name, secs = 0, value = 0, items = {} }
				zones[name] = into
				into.secs = into.secs + (z.secs or 0)
				into.value = into.value + Worth(z, s, values)
				AddItems(into.items, z.items)
			end
			for kind, src in pairs(s.sources or {}) do
				local into = sources[kind] or { kind = kind, value = 0, items = {} }
				sources[kind] = into
				into.value = into.value + Worth(src, s, values)
				AddItems(into.items, src.items)
			end
			for npc, mob in pairs(s.npcs or {}) do
				local into = mobs[npc] or { npc = npc, n = 0, value = 0, items = {} }
				mobs[npc] = into
				into.n = into.n + (mob.n or 0)
				into.name = mob.name or into.name
				into.value = into.value + Worth(mob, s, values)
				AddItems(into.items, mob.items)
			end
			for kind, n in pairs(s.gathers) do gathers[kind] = (gathers[kind] or 0) + n end
			looted = looted + (s.mobs or 0)
		end
	end
	local function List(t, better)
		local list = {}
		for _, v in pairs(t) do list[#list + 1] = v end
		table.sort(list, better)
		return list
	end
	local zoneList = List(zones, function(a, b)
		local ha, hb = ns.PerHour(a.value, a.secs) or -1, ns.PerHour(b.value, b.secs) or -1
		if ha ~= hb then return ha > hb end
		return a.name < b.name
	end)
	local sourceList = List(sources, function(a, b)
		if a.value ~= b.value then return a.value > b.value end
		return a.kind < b.kind
	end)
	-- How many of each a source's value is spread over: nodes, herbs, skins, fish, pockets, mobs
	for _, src in ipairs(sourceList) do
		src.count = src.kind == "mob" and looted or gathers[src.kind]
	end
	local mobList = List(mobs, function(a, b)
		if a.value ~= b.value then return a.value > b.value end
		return a.npc < b.npc
	end)
	return { zones = zoneList, sources = sourceList, mobs = mobList, sessions = counted, values = values }
end

-- An item list's best ones, for a tooltip: { id, count, value }
function ns.StatsTopItems(items, values, most)
	local list = {}
	for itemID, count in pairs(items) do
		list[#list + 1] = { id = itemID, count = count, value = (values[itemID] or 0) * count }
	end
	table.sort(list, function(a, b)
		if a.value ~= b.value then return a.value > b.value end
		return a.id < b.id
	end)
	for i = #list, (most or 10) + 1, -1 do list[i] = nil end
	return list
end

-- Every few seconds, and when you change zone, the time run goes to the zone
local ticker = CreateFrame("Frame")
local since = 0
ticker:SetScript("OnUpdate", function(_, elapsed)
	since = since + (elapsed or 0)
	if since < 5 then return end
	since = 0
	if ns.SessionState() == "running" then ns.StatsFlush() end
end)

local events = CreateFrame("Frame")
ns.Listen(events, "ZONE_CHANGED_NEW_AREA")
events:SetScript("OnEvent", function()
	-- The game says it once you're in the new zone: the few seconds before go to it too
	if ns.SessionState() == "running" then ns.StatsFlush() end
end)
