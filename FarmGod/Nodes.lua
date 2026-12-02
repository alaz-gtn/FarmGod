local _, ns = ...
local L = ns.L

-- Gathering nodes by the id of their object in the game: { kind, the skill they ask for, the item
-- they give }. Facts of the game: the objects and what they give from cmangos' Classic database
-- (GPL), the skill each asks for from Wowhead's Classic and Forever tooltips. No other addon's data
local NODES = {
	[1617] = { "herb", 1, 765 }, -- Silverleaf
	[1618] = { "herb", 1, 2447 }, -- Peacebloom
	[3724] = { "herb", 1, 2447 }, -- Peacebloom
	[3725] = { "herb", 1, 765 }, -- Silverleaf
	[1619] = { "herb", 15, 2449 }, -- Earthroot
	[3726] = { "herb", 15, 2449 }, -- Earthroot
	[1620] = { "herb", 50, 785 }, -- Mageroyal
	[3727] = { "herb", 50, 785 }, -- Mageroyal
	[1621] = { "herb", 70, 2450 }, -- Briarthorn
	[3729] = { "herb", 70, 2450 }, -- Briarthorn
	[2045] = { "herb", 85, 3820 }, -- Stranglekelp
	[1622] = { "herb", 100, 2453 }, -- Bruiseweed
	[3730] = { "herb", 100, 2453 }, -- Bruiseweed
	[1623] = { "herb", 115, 3355 }, -- Wild Steelbloom
	[1628] = { "herb", 120, 3369 }, -- Grave Moss
	[1624] = { "herb", 125, 3356 }, -- Kingsblood
	[2041] = { "herb", 150, 3357 }, -- Liferoot
	[2042] = { "herb", 160, 3818 }, -- Fadeleaf
	[2046] = { "herb", 170, 3821 }, -- Goldthorn
	[2043] = { "herb", 185, 3358 }, -- Khadgar's Whisker
	[2044] = { "herb", 195, 3819 }, -- Wintersbite
	[2866] = { "herb", 205, 4625 }, -- Firebloom
	[142140] = { "herb", 210, 8831 }, -- Purple Lotus
	[180165] = { "herb", 210, 8831 }, -- Purple Lotus
	[142141] = { "herb", 220, 8836 }, -- Arthas' Tears
	[176642] = { "herb", 220, 8836 }, -- Arthas' Tears
	[142142] = { "herb", 230, 8838 }, -- Sungrass
	[176636] = { "herb", 230, 8838 }, -- Sungrass
	[180164] = { "herb", 230, 8838 }, -- Sungrass
	[142143] = { "herb", 235, 8839 }, -- Blindweed
	[142144] = { "herb", 245, 8845 }, -- Ghost Mushroom
	[142145] = { "herb", 250, 8846 }, -- Gromsblood
	[176637] = { "herb", 250, 8846 }, -- Gromsblood
	[176583] = { "herb", 260, 13464 }, -- Golden Sansam
	[176638] = { "herb", 260, 13464 }, -- Golden Sansam
	[180167] = { "herb", 260, 13464 }, -- Golden Sansam
	[176584] = { "herb", 270, 13463 }, -- Dreamfoil
	[176639] = { "herb", 270, 13463 }, -- Dreamfoil
	[180168] = { "herb", 270, 13463 }, -- Dreamfoil
	[176586] = { "herb", 280, 13465 }, -- Mountain Silversage
	[176640] = { "herb", 280, 13465 }, -- Mountain Silversage
	[180166] = { "herb", 280, 13465 }, -- Mountain Silversage
	[176587] = { "herb", 285, 13466 }, -- Plaguebloom
	[176641] = { "herb", 285, 13466 }, -- Plaguebloom
	[176588] = { "herb", 290, 13467 }, -- Icecap
	[176589] = { "herb", 300, 13468 }, -- Black Lotus
	[1731] = { "ore", 1, 2770 }, -- Copper Vein
	[2055] = { "ore", 1, 2770 }, -- Copper Vein
	[3763] = { "ore", 1, 2770 }, -- Copper Vein
	[103709] = { "ore", 1, 2771 }, -- Tin Vein (not in cmangos; not on Wowhead Forever)
	[103713] = { "ore", 1, 2770 }, -- Copper Vein
	[103714] = { "ore", 1, 2770 }, -- Copper Vein (not in cmangos; not on Wowhead Forever)
	[1610] = { "ore", 65, 3340 }, -- Incendicite Mineral Vein
	[1667] = { "ore", 65, 3340 }, -- Incendicite Mineral Vein
	[1732] = { "ore", 65, 2771 }, -- Tin Vein
	[2054] = { "ore", 65, 2771 }, -- Tin Vein
	[3764] = { "ore", 65, 2771 }, -- Tin Vein
	[103711] = { "ore", 65, 2771 }, -- Tin Vein
	[1733] = { "ore", 75, 2775 }, -- Silver Vein
	[2653] = { "ore", 75, 4278 }, -- Lesser Bloodstone Deposit
	[73940] = { "ore", 75, 2775 }, -- Ooze Covered Silver Vein
	[105569] = { "ore", 75, 2775 }, -- Silver Vein
	[1735] = { "ore", 125, 2772 }, -- Iron Deposit
	[73939] = { "ore", 125, 2772 }, -- Ooze Covered Iron Deposit (not on Wowhead Forever)
	[103710] = { "ore", 125, 2772 }, -- Iron Deposit (not in cmangos; not on Wowhead Forever)
	[103712] = { "ore", 125, 2772 }, -- Iron Deposit (not in cmangos; not on Wowhead Forever)
	[19903] = { "ore", 150, 5833 }, -- Indurium Mineral Vein
	[1734] = { "ore", 155, 2776 }, -- Gold Vein
	[73941] = { "ore", 155, 2776 }, -- Ooze Covered Gold Vein
	[150080] = { "ore", 155, 2776 }, -- Gold Vein
	[181109] = { "ore", 155, 2776 }, -- Gold Vein
	[2040] = { "ore", 175, 3858 }, -- Mithril Deposit
	[123310] = { "ore", 175, 3858 }, -- Ooze Covered Mithril Deposit
	[150079] = { "ore", 175, 3858 }, -- Mithril Deposit
	[176645] = { "ore", 175, 3858 }, -- Mithril Deposit
	[2047] = { "ore", 230, 7911 }, -- Truesilver Deposit
	[123309] = { "ore", 230, 7911 }, -- Ooze Covered Truesilver Deposit
	[150081] = { "ore", 230, 7911 }, -- Truesilver Deposit
	[165658] = { "ore", 230, 11370 }, -- Dark Iron Deposit
	[181108] = { "ore", 230, 7911 }, -- Truesilver Deposit
	[324] = { "ore", 245, 10620 }, -- Small Thorium Vein
	[123848] = { "ore", 245, 10620 }, -- Ooze Covered Thorium Vein
	[150082] = { "ore", 245, 10620 }, -- Small Thorium Vein
	[176643] = { "ore", 245, 10620 }, -- Small Thorium Vein
	[175404] = { "ore", 275, 10620 }, -- Rich Thorium Vein
	[176644] = { "ore", 275, 10620 }, -- Rich Thorium Vein (not in cmangos; not on Wowhead Forever)
	[177388] = { "ore", 275, 10620 }, -- Ooze Covered Rich Thorium Vein
	[180215] = { "ore", 275, 10620 }, -- Hakkari Thorium Vein
	[181068] = { "ore", 305, 22202 }, -- Small Obsidian Chunk
	[181069] = { "ore", 305, 22203 }, -- Large Obsidian Chunk
}
ns.NODES = NODES

-- An object's id is the sixth piece of its GUID: GameObject-0-server-instance-zone-ID-spawn.
-- Returns what the node is (or nil) and the id
function ns.NodeOf(guid)
	if type(guid) ~= "string" or ns.IsSecret(guid) then return nil end
	local id = guid:match("^GameObject%-%d+%-%d+%-%d+%-%d+%-(%d+)%-")
	id = tonumber(id)
	if not id then return nil end
	local node = NODES[id]
	if not node then return nil, id end
	return { id = id, kind = node[1], skill = node[2], item = node[3] }, id
end

-- Your Mining and Herbalism, read from the skills the game lists (and from "your skill in Mining
-- has increased to 176" in between). By the English name and this client's
local ranks -- { ore = { rank, max }, herb = ... } (nil: read again)
local function SkillNames()
	return {
		ore = { mining = true, [strlower(L.SKILL_MINING)] = true },
		herb = { herbalism = true, [strlower(L.SKILL_HERBALISM)] = true },
	}
end

local function ReadRanks()
	ranks = {}
	if not (GetNumSkillLines and GetSkillLineInfo) then return end
	local names = SkillNames()
	local ok, lines = pcall(GetNumSkillLines)
	if not ok or type(lines) ~= "number" or ns.IsSecret(lines) then return end
	for i = 1, lines do
		local got, name, header, _, rank, _, bonus, maxRank = pcall(GetSkillLineInfo, i)
		if got and not header and type(name) == "string" and not ns.IsSecret(name) and type(rank) == "number" and not ns.IsSecret(rank) then
			local lower = strlower(name)
			bonus = type(bonus) == "number" and not ns.IsSecret(bonus) and bonus or 0
			for kind, known in pairs(names) do
				if known[lower] then ranks[kind] = { rank, type(maxRank) == "number" and not ns.IsSecret(maxRank) and maxRank or nil, bonus } end
			end
		end
	end
end

-- Your rank in what gathers this kind (ore or herb), or nil if you haven't it; then its top and
-- the rank with what your gear and race add (that's what lets you gather)
function ns.GatherRank(kind)
	if not ranks then ReadRanks() end
	local r = ranks[kind]
	if r then return r[1], r[2], r[1] + (r[3] or 0) end
end

function ns.ForgetRanks()
	ranks = nil
end

-- "Your skill in Mining has increased to 176"
function ns.RankFromChat(name, rank)
	if type(name) ~= "string" or type(rank) ~= "number" then return end
	if not ranks then ReadRanks() end
	local lower = strlower(name)
	for kind, known in pairs(SkillNames()) do
		if known[lower] then
			ranks[kind] = ranks[kind] or { rank }
			ranks[kind][1] = rank
		end
	end
end

-- How likely a skill-up is, coloured as the game colours recipes: orange sure, yellow likely,
-- green now and then, grey never; red if you can't gather it yet
ns.SKILL_RED_TOP = 300 -- past this there's nothing left to learn
function ns.SkillUpColour(required, rank)
	if type(required) ~= "number" or type(rank) ~= "number" then return nil end
	if rank < required then return "red" end
	if rank < required + 25 then return "orange" end
	if rank < required + 50 then return "yellow" end
	if rank < required + 100 then return "green" end
	return "grey"
end

-- What the main item of a node is worth now (one of it), as the session values it
function ns.NodeValue(node)
	if not (node and node.item) then return nil end
	local quality = ns.ItemQuality(node.item)
	local each = ns.ItemValue(node.item, ns.Classify(node.item, quality))
	return each
end

local events = CreateFrame("Frame")
ns.Listen(events, "SKILL_LINES_CHANGED", "PLAYER_LOGIN")
events:SetScript("OnEvent", function() ns.ForgetRanks() end)
