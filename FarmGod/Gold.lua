local _, ns = ...
local L = ns.L

-- Your characters' gold. Each one's is noted when it logs in and whenever it changes, and the
-- mouse on the gold of your bags (the backpack's, or the combined bags') shows them all and the
-- total (12 Dec 2026: "al poner el mouse en el oro de la bolsa, quiero ver el oro total y el que
-- tengo con cada pj"). Kept in FarmGodDB.gold, for the whole account, by "Name-Realm".
-- The coins of a bag are buttons that take the mouse already, as a click picks gold up: FarmGod
-- only hooks their OnEnter and OnLeave, and touches nothing else of the game's
local COINS = { "GoldButton", "SilverButton", "CopperButton" }

local function Clean(value)
	if type(value) == "string" and not ns.IsSecret(value) and value ~= "" then return value end
end

local function Realm()
	return Clean(GetRealmName and GetRealmName()) or ""
end

local function MyKey()
	local name = Clean(UnitName("player"))
	if not name or name == UNKNOWNOBJECT then return end
	return name .. "-" .. Realm(), name
end

-- Note this character's gold
function ns.NoteGold()
	if not ns.db then return end
	local key, name = MyKey()
	local money = GetMoney and GetMoney()
	if not key or type(money) ~= "number" or ns.IsSecret(money) then return end
	local entry = ns.db.gold[key] or {}
	entry.name, entry.realm, entry.money, entry.seen = name, Realm(), money, time()
	local _, class = UnitClass("player")
	entry.class = Clean(class) or entry.class
	ns.db.gold[key] = entry
end

-- Your characters, the most gold first, and the total
function ns.GoldList()
	ns.NoteGold()
	local list, total = {}, 0
	for _, entry in pairs(ns.db.gold) do
		if type(entry) == "table" and type(entry.money) == "number" and entry.name then
			list[#list + 1] = entry
			total = total + entry.money
		end
	end
	table.sort(list, function(a, b)
		if a.money ~= b.money then return a.money > b.money end
		return a.name < b.name
	end)
	return list, total
end

-- Its name in its class colour, and its realm if it isn't this one
local function Label(entry)
	local text = ns.ClassColoured(entry)
	if entry.realm and entry.realm ~= "" and entry.realm ~= Realm() then
		text = text .. " |cff808080(" .. entry.realm .. ")|r"
	end
	return text
end

local owner -- the coin the tooltip is on
local function ShowTip(button)
	if not (ns.db and ns.db.bags.goldTip) then return end
	local list, total = ns.GoldList()
	if #list == 0 then return end
	owner = button
	GameTooltip:SetOwner(button, "ANCHOR_TOPRIGHT")
	GameTooltip:AddLine(L.GOLD_TITLE)
	for _, entry in ipairs(list) do
		GameTooltip:AddDoubleLine(Label(entry), ns.Money(entry.money), 1, 1, 1, 1, 1, 1)
	end
	GameTooltip:AddLine(" ")
	GameTooltip:AddDoubleLine(L.GOLD_TOTAL, ns.Money(total), 1, 0.82, 0, 1, 1, 1)
	GameTooltip:Show()
end

local function HideTip(button)
	if owner ~= button then return end
	owner = nil
	GameTooltip_Hide()
end

-- The gold of the backpack and of the combined bags
local hooked = {}
local function HookMoney(frame)
	if type(frame) ~= "table" or hooked[frame] then return end
	hooked[frame] = true
	for _, key in ipairs(COINS) do
		local button = frame[key]
		if type(button) == "table" and button.HookScript then
			button:HookScript("OnEnter", ShowTip)
			button:HookScript("OnLeave", HideTip)
		end
	end
end

function ns.HookBagGold()
	HookMoney(ContainerFrame1MoneyFrame or (ContainerFrame1 and ContainerFrame1.MoneyFrame))
	HookMoney(ContainerFrameCombinedBags and ContainerFrameCombinedBags.MoneyFrame)
end

-- /farmgod gold: the list in the chat; /farmgod gold forget Name takes one off (a deleted character)
local function Command(rest)
	rest = strtrim(rest or "")
	local word, who = rest:match("^(%S+)%s*(.-)$")
	word = word and strlower(word)
	if (word == "forget" or word == "olvidar") and who ~= "" then
		local me = MyKey()
		local found
		for key, entry in pairs(ns.db.gold) do
			if type(entry) == "table" and (strlower(entry.name or "") == strlower(who) or strlower(key) == strlower(who)) then
				if key == me then
					ns.Print(L.GOLD_SELF)
					return
				end
				ns.db.gold[key] = nil
				found = entry.name or key
			end
		end
		ns.Print(format(found and L.GOLD_FORGOTTEN or L.GOLD_NOT_FOUND, found or who))
		return
	end
	local list, total = ns.GoldList()
	ns.Print(L.GOLD_TITLE)
	for _, entry in ipairs(list) do print("  " .. Label(entry) .. ": " .. ns.Money(entry.money)) end
	print("  " .. L.GOLD_TOTAL .. ": " .. ns.Money(total))
end
ns.commands.gold = Command
ns.commands.oro = Command

local events = CreateFrame("Frame")
ns.Listen(events, "PLAYER_LOGIN", "PLAYER_ENTERING_WORLD", "PLAYER_MONEY", "PLAYER_LOGOUT")
events:SetScript("OnEvent", function(_, event)
	if event == "PLAYER_LOGIN" then ns.HookBagGold() end
	ns.NoteGold()
end)
