local _, ns = ...
local L = ns.L

-- The session in the chat of your group or guild: its time, what it's worth and an hour, nodes and
-- kills, and its best loot as links while they fit in one line
local MAX_LINE = 255
local CHANNELS = { party = "PARTY", raid = "RAID", guild = "GUILD", say = "SAY" }
local WORDS = { party = "party", group = "party", grupo = "party", raid = "raid", banda = "raid", guild = "guild",
	hermandad = "guild", say = "say", decir = "say" }

-- Money for the chat: no coin pictures or colours, the game would take them out
function ns.PlainMoney(copper)
	copper = floor((copper or 0) + 0.5)
	local g, s = floor(copper / 10000), floor(copper / 100) % 100
	if g >= 100 or (g > 0 and s == 0) then return format(L.SHARE_GOLD, g) end
	if g > 0 then return format(L.SHARE_GOLD_SILVER, g, s) end
	return format(L.SHARE_SILVER, s, copper % 100)
end

-- The line to say, for the session going on (or the last one)
function ns.ShareText(s)
	s = s or ns.char.current or ns.char.history[1]
	if not s then return nil end
	local worth = ns.Appraise(s)
	local seconds = ns.Elapsed(s)
	local hour = ns.PerHour(worth.total, seconds)
	local text = format(L.SHARE, ns.Clock(seconds), ns.PlainMoney(worth.total), hour and ns.PlainMoney(hour) or "-")
	local nodes = 0
	for kind, n in pairs(s.gathers) do
		if kind ~= "fish" then nodes = nodes + n end
	end
	if nodes > 0 then text = text .. format(L.SHARE_NODES, nodes) end
	local kills = ns.Kills(s)
	if kills > 0 then text = text .. format(L.SHARE_KILLS, kills) end
	-- The best of the loot, as long as it fits
	local items = {}
	for _, family in ipairs(worth.families) do
		if not family.skip then
			for _, item in ipairs(family.items) do
				if item.value > 0 then items[#items + 1] = item end
			end
		end
	end
	table.sort(items, function(a, b)
		if a.value ~= b.value then return a.value > b.value end
		return a.id < b.id
	end)
	local best = {}
	for i = 1, min(#items, 3) do
		local item = items[i]
		local piece = format("%dx %s", item.count, item.link or ns.ItemName(item.id))
		local candidate = text .. L.SHARE_BEST .. table.concat(best, ", ") .. (#best > 0 and ", " or "") .. piece
		if #candidate > MAX_LINE then break end
		best[#best + 1] = piece
	end
	if #best > 0 then text = text .. L.SHARE_BEST .. table.concat(best, ", ") end
	return text
end

-- Where it goes: the channel you ask for, or your raid, group or guild
local function Channel(where)
	local key = WORDS[strlower(strtrim(where or ""))]
	if key then return CHANNELS[key] end
	if IsInRaid and IsInRaid() then return "RAID" end
	if IsInGroup and IsInGroup() then return "PARTY" end
	if IsInGuild and IsInGuild() then return "GUILD" end
end

function ns.Share(where)
	local text = ns.ShareText()
	if not text then
		ns.Print(L.NO_SESSION)
		return
	end
	local channel = Channel(where or ns.db.share.channel)
	if not channel then
		ns.Print(L.SHARE_NOWHERE)
		return
	end
	SendChatMessage(text, channel)
end

ns.commands.share = function(rest) ns.Share(rest ~= "" and rest or nil) end
ns.commands.compartir = ns.commands.share
