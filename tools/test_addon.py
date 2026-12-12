"""Loads the addon against a mocked WoW API (LuaJIT = Lua 5.1) and checks its behaviour.

Usage: python -I test_addon.py <FarmGod folder> [enUS|esES]
Needs: pip install lupa
"""
import math
import re
import sys
from pathlib import Path

from lupa.luajit21 import LuaRuntime

ADDON = Path(sys.argv[1])
LOCALE = sys.argv[2] if len(sys.argv) > 2 else "enUS"
lua = LuaRuntime(unpack_returned_tuples=True)

printed = []
lua.globals().py_print = lambda *a: printed.append(" ".join(str(x) for x in a))
lua.globals().LOCALE = LOCALE

MOCK = r'''
print = function(...) local t = {} for i = 1, select("#", ...) do t[#t+1] = tostring((select(i, ...))) end py_print(table.concat(t, " ")) end
format = string.format; strlower = string.lower; max = math.max; min = math.min; abs = math.abs; floor = math.floor; ceil = math.ceil
strtrim = function(s) return (s:gsub("^%s+", ""):gsub("%s+$", "")) end
wipe = function(t) for k in pairs(t) do t[k] = nil end return t end
date = os.date
GetLocale = function() return LOCALE end
-- A value the game hides from addons
SECRET = {}
issecretvalue = function(v) return v == SECRET end
YES, NO = "Yes", "No"

-- The game's own sentences, as each client has them
if LOCALE == "esES" then
  LOOT_ITEM_SELF = "Recibes botín: %s."
  LOOT_ITEM_SELF_MULTIPLE = "Recibes botín: %sx%d."
  LOOT_ITEM = "%s recibe botín: %s."
  LOOT_ITEM_PUSHED_SELF = "Recibes objeto: %s."
  YOU_LOOT_MONEY = "Despojas %s"
  LOOT_MONEY_SPLIT = "Tu parte del botín es %s."
  GOLD_AMOUNT = "%d de oro"; SILVER_AMOUNT = "%d de plata"; COPPER_AMOUNT = "%d de cobre"
  SKILL_RANK_UP = "Tu habilidad en %s ha aumentado a %d."
  SELFKILLOTHER = "¡Has matado a %s!"
  UNITDIESOTHER = "%s muere."
  COMBATLOG_XPGAIN_FIRSTPERSON = "%s muere, ganas %d puntos de experiencia."
  COMBATLOG_XPGAIN_FIRSTPERSON_UNNAMED = "Ganas %d puntos de experiencia."
else
  LOOT_ITEM_SELF = "You receive loot: %s."
  LOOT_ITEM_SELF_MULTIPLE = "You receive loot: %sx%d."
  LOOT_ITEM = "%s receives loot: %s."
  LOOT_ITEM_PUSHED_SELF = "You receive item: %s."
  YOU_LOOT_MONEY = "You loot %s"
  LOOT_MONEY_SPLIT = "Your share of the loot is %s."
  GOLD_AMOUNT = "%d Gold"; SILVER_AMOUNT = "%d Silver"; COPPER_AMOUNT = "%d Copper"
  SKILL_RANK_UP = "Your skill in %s has increased to %d."
  SELFKILLOTHER = "You have slain %s!"
  UNITDIESOTHER = "%s dies."
  COMBATLOG_XPGAIN_FIRSTPERSON = "%s dies, you gain %d experience."
  COMBATLOG_XPGAIN_FIRSTPERSON_UNNAMED = "You gain %d experience."
end

-- Spells by id: Forever has more than one id for each gathering cast
SPELLS = { [2383] = "Find Herbs", [2580] = "Find Minerals", [2575] = "Mining", [1240951] = "Mining", [2366] = "Herbalism", [1240949] = "Herbalism",
  [8613] = "Skinning", [7620] = "Fishing", [921] = "Pick Pocket", [133] = "Fireball",
  [13262] = "Disenchant", [1240952] = "Disenchant" }

-- Items: name, quality, vendor price, class, subclass, bind (1 = when picked up)
ITEMS = {
  [2770] = { "Copper Ore", 1, 5, 7, 7 }, [2771] = { "Tin Ore", 1, 25, 7, 7 },
  [818] = { "Tigerseye", 2, 100, 7, 0 }, -- vanilla's gems: on the list, whatever their class
  [2447] = { "Peacebloom", 1, 10, 7, 9 }, [2318] = { "Light Leather", 1, 15, 7, 6 },
  [2589] = { "Linen Cloth", 1, 13, 7, 5 }, [7068] = { "Elemental Fire", 1, 400, 7, 10 },
  [769] = { "Chunk of Boar Meat", 1, 4, 7, 8 }, [10940] = { "Strange Dust", 1, 25, 7, 12 },
  [4359] = { "Handful of Copper Bolts", 1, 12, 7, 1 }, [7073] = { "Broken Fang", 0, 6, 15, 0 },
  [15000] = { "Green Sword", 2, 2000, 2, 7 }, [15001] = { "Blue Ring", 3, 5000, 4, 0, 1 },
  [2881] = { "Recipe: Something", 1, 50, 9, 0 }, [3000] = { "Linen Bandage", 1, 10, 0, 7 },
  [50000] = { "Forever Ore", 1, 30, 7, 7 }, [50001] = { "Forever Thing", 1, 8, 7, 0 },
  [10620] = { "Thorium Ore", 1, 100, 7, 7 }, [12363] = { "Arcane Crystal", 2, 1000, 7, 7 },
  [4304] = { "Thick Leather", 1, 50, 7, 6 },
  -- Materials and what they make, for the crafting cost
  [2840] = { "Copper Bar", 1, 10, 7, 7 }, [3576] = { "Tin Bar", 1, 10, 7, 7 }, [2841] = { "Bronze Bar", 1, 50, 7, 7 },
  [2320] = { "Coarse Thread", 1, 2, 7, 5 }, [2302] = { "Handstitched Leather Boots", 1, 30, 4, 2 },
  [3819] = { "Wintersbite", 1, 50, 7, 9 }, [8846] = { "Gromsblood", 1, 100, 7, 9 }, [3372] = { "Leaded Vial", 1, 10, 7, 0 },
  [246948] = { "Distilled Firewater", 1, 200, 0, 1 }, [2319] = { "Medium Leather", 1, 15, 7, 6 },
  [4234] = { "Heavy Leather", 1, 60, 7, 6 }, [118] = { "Minor Healing Potion", 1, 5, 0, 1 },
  [765] = { "Silverleaf", 1, 5, 7, 9 }, [3371] = { "Empty Vial", 1, 1, 7, 0 }, [2678] = { "Mild Spices", 1, 1, 7, 8 }, [15002] = { "Blue Boots", 3, 3000, 4, 0, 2 },
  [13468] = { "Black Lotus", 1, 1000, 7, 9 }, [2772] = { "Iron Ore", 1, 50, 7, 7 }, [3858] = { "Mithril Ore", 1, 100, 7, 7 },
}
QUALITY_COLOURS = { [0] = "ff9d9d9d", [1] = "ffffffff", [2] = "ff1eff00", [3] = "ff0070dd" }
-- An item link, with the old colour code or Midnight's |cnIQ tag
function Link(id, newStyle)
  local it = ITEMS[id]
  local head = newStyle and ("|cnIQ" .. it[2] .. ":") or ("|c" .. QUALITY_COLOURS[it[2]])
  return head .. "|Hitem:" .. id .. "::::::::20:::::::|h[" .. it[1] .. "]|h|r"
end

-- Game state the tests change
G = { money = 1000000, now = 100, epoch = 1000000, timers = {}, tickers = 0, uncached = {}, requested = {}, combat = false,
      xp = 100, xpMax = 1000, level = 20, zone = "Elwynn Forest", fishing = false, lootGUID = nil, shift = false }
GetTime = function() return G.now end
time = function() return G.epoch end
GetRealZoneText = function() return G.zone end
UnitXP = function() return G.xp end
UnitXPMax = function() return G.xpMax end
UnitLevel = function() return G.level end
IsFishingLoot = function() return G.fishing end
GetLootSourceInfo = function() return G.lootGUID end
InCombatLockdown = function() return G.combat end
IsShiftKeyDown = function() return G.shift end
PixelUtil = { GetPixelToUIUnitFactor = function() return 0.5 end }
C_Spell = {
  GetSpellName = function(id) return SPELLS[id] end,
  GetSpellTexture = function(id) return id end,
}
C_Item = {
  GetItemInfo = function(id)
    local it = ITEMS[id]
    if not it or G.uncached[id] then return nil end
    return it[1], Link(id), it[2], 20, 1, "type", "subtype", 20, "", id * 10, it[3], it[4], it[5], it[6] or 0
  end,
  GetItemInfoInstant = function(id) local it = ITEMS[id] if it then return id, "type", "subtype", "", id * 10, it[4], it[5] end end,
  GetItemQualityByID = function(id) local it = ITEMS[id] if it and not G.uncached[id] then return it[2] end end,
  GetItemIconByID = function(id) return id * 10 end,
  RequestLoadItemDataByID = function(id) G.requested[id] = true end,
}
-- The price addons: Auctionator's last scan and TSM's sources
AH = { [2770] = 60, [2771] = 150, [818] = 2500, [2447] = 40, [7068] = 12000, [10940] = 300, [15000] = 15000, [13468] = 600000,
       [50000] = 80, [2589] = 5, [15001] = 90000, [15002] = 40000,
       [2840] = 50, [3576] = 120, [2841] = 100, [3819] = 30, [8846] = 150, [246948] = 1000 }
-- What the merchants Auctionator has seen charge
VENDOR = { [3372] = 40, [3371] = 4 }
Auctionator = { API = { v1 = { GetAuctionPriceByItemID = function(caller, id)
  assert(caller == "FarmGod", "the caller is the addon")
  return AH[id]
end, GetVendorPriceByItemID = function(caller, id) return VENDOR[id] end } } }
TSM = { DBMarket = { [2770] = 70, [2447] = 55, [2318] = 90 }, DBMinBuyout = { [2770] = 65 }, VendorBuy = { [2320] = 10, [2678] = 10 } }
TSM_API = { GetCustomPriceValue = function(source, itemString)
  local id = tonumber(itemString:match("^i:(%d+)$"))
  return TSM[source] and TSM[source][id]
end }
C_Timer = { After = function(t, f) table.insert(G.timers, f) end,
  NewTicker = function(t, f) G.tickers = G.tickers + 1 table.insert(TICKERS, f) return { Cancel = function() end } end }
TICKERS = {}
function RunTickers() for _, f in ipairs(TICKERS) do f() end end
function RunTimers() local t = G.timers G.timers = {} for _, f in ipairs(t) do f() end end
-- What's in the bags and the bank, by item; the bags slot by slot for names
G.bag, G.bank, G.bags = {}, {}, {}
C_Item.GetItemCount = function(id, bank) return (G.bag[id] or 0) + (bank and (G.bank[id] or 0) or 0) end
NUM_BAG_SLOTS, NUM_REAGENTBAG_SLOTS = 4, 1
NUM_TOTAL_EQUIPPED_BAG_SLOTS = NUM_BAG_SLOTS + NUM_REAGENTBAG_SLOTS
C_Container = {
  GetContainerNumSlots = function(bag) return G.bags[bag] and #G.bags[bag] or 0 end,
  GetContainerItemInfo = function(bag, slot)
    local id = G.bags[bag] and G.bags[bag][slot]
    if not id then return nil end
    local it, key = ITEMS[id], bag .. ":" .. slot
    return { itemID = id, hyperlink = Link(id), quality = it and it[2], stackCount = G.stacks and G.stacks[key] or 1,
      isBound = it and it[6] == 1 or false, isLocked = G.locked and G.locked[key] or false }
  end,
}
-- The game finds an item by name only once it has seen it
local byId = C_Item.GetItemInfo
C_Item.GetItemInfo = function(id)
  if type(id) == "string" then
    if G.noNames then return nil end
    for itemID, it in pairs(ITEMS) do if it[1] == id then return byId(itemID) end end
    return nil
  end
  return byId(id)
end
GetCursorInfo = function() if G.cursor then return G.cursor[1], G.cursor[2], G.cursor[3] end end
ClearCursor = function() G.cursor = nil end
CENTER = {}
UIErrorsFrame = { AddMessage = function(_, text, r, g, b) table.insert(CENTER, { text, r, g, b }) end }
SOUNDKIT_PLAYED = {}
ChatEdit_InsertLink = function(link) return false end
function hooksecurefunc(a, b, c)
  if type(a) == "string" then local orig = _G[a] _G[a] = function(...) local r = orig(...) b(...) return r end
  else local orig = a[b] a[b] = function(...) local r = orig(...) c(...) return r end end
end
-- Players around: by unit, { first name, surname, class }, .player, .secret (the game hides the name)
G.units = {}
UnitName = function(unit) local u = G.units[unit] if not u then return nil end if u.secret then return SECRET end return u[1], u[2] end
UnitIsPlayer = function(unit) local u = G.units[unit] return u and u.player or false end
UnitIsUnit = function(a, b) if a == b then return true end local u = G.units[a] return b == "player" and u and u.me or false end
UnitClass = function(unit) local u = G.units[unit] if u then return "Class", u[3] end end
RAID_CLASS_COLORS = { WARRIOR = { colorStr = "ffc69b6d" }, ROGUE = { colorStr = "fffff468" } }
Constants = { CharacterNameSeparatorConsts = { CHARACTERNAME_SURNAME_SEPARATOR = " " } }
G.plates = {}
C_NamePlate = { GetNamePlates = function() return G.plates end,
  GetNamePlateForUnit = function(unit)
    -- the game gives the interact target a nameplate only while SoftTargetNameplateInteract says so
    if unit == "softinteract" then return G.soft and (G.cvars == nil or G.cvars.SoftTargetNameplateInteract ~= "0") and G.softPlate or nil end
    return G.unitPlates and G.unitPlates[unit]
  end }
MENUS = {}
Menu = { ModifyMenu = function(tag, fn) MENUS[tag] = fn end }
function MenuRoot() local r = { buttons = {} } function r:CreateDivider() end
  function r:CreateButton(text, fn) table.insert(self.buttons, { text = text, fn = fn }) end return r end
Enum = { TooltipDataType = { Item = 0, Unit = 2 },
  PlayerInteractionType = { TradePartner = 1, Merchant = 5, TaxiNode = 6, Trainer = 7, MailInfo = 17, Auctioneer = 21 } }
-- Factions: how much you have with each and the edges of its standing
G.factions = {
  [529] = { name = "Argent Dawn", currentStanding = 3500, reaction = 5, currentReactionThreshold = 3000, nextReactionThreshold = 9000 },
  [576] = { name = "Timbermaw Hold", currentStanding = 0, reaction = 4, currentReactionThreshold = 0, nextReactionThreshold = 3000 },
  [270] = { name = "Zandalar Tribe", currentStanding = 0, reaction = 4, currentReactionThreshold = 0, nextReactionThreshold = 3000 },
  [1100] = { name = "Classic", isHeader = true },
}
C_Reputation = { GetFactionDataByID = function(id) return G.factions[id] end }
FACTION_STANDING_LABEL4, FACTION_STANDING_LABEL5, FACTION_STANDING_LABEL6 = "Neutral", "Friendly", "Honored"
FACTION_BAR_COLORS = { [4] = { r = 0.9, g = 0.7, b = 0 }, [5] = { r = 0, g = 0.6, b = 0.1 } }
-- Events this client doesn't have: registering one is an error, as in the game
MISSING = {}
-- Your gold
GetMoney = function() return G.money end
G.tracks, G.exclusive = {}, true
C_Minimap = {
  GetNumTrackingTypes = function() return #G.tracks end,
  GetTrackingInfo = function(i) local t = G.tracks[i] if t then return { name = t.name, active = t.active, spellID = t.spellID, type = t.type or (t.spellID and "spell" or "other") } end end,
  SetTracking = function(i, on)
    local t = G.tracks[i]
    t.active = on
    SWAPS = (SWAPS or 0) + 1
    if on and G.exclusive and t.gather then for j, o in ipairs(G.tracks) do if j ~= i and o.gather then o.active = false end end end
  end,
}
UnitIsDeadOrGhost = function() return G.dead or false end
UnitOnTaxi = function() return G.taxi or false end
IsInInstance = function() return G.instance or false, G.instance and "party" or "none" end
UnitCastingInfo = function() return G.casting end
UnitChannelInfo = function() return nil end
GetUnitSpeed = function() return G.speed or 0 end
IsMounted = function() return G.mounted or false end
GetCVar = function(name) return G.cvars and G.cvars[name] end
C_CVar = { GetCVar = GetCVar, SetCVar = function(name, v) G.cvars[name] = v CVAR_SETS = (CVAR_SETS or 0) + 1 end }
C_AddOns = { IsAddOnLoaded = function(name) return G.addons and G.addons[name] or false end }
-- The interact target: G.soft = { guid, object, cursor (a cursor's name), quest }, its nameplate G.softPlate
UnitExists = function(unit) if unit == "softinteract" then return G.soft ~= nil and not G.soft.object end return G.units[unit] ~= nil end
UnitIsGameObject = function(unit)
  if unit == "softinteract" then return G.soft ~= nil and G.soft.object or false end
  return G.objUnits ~= nil and G.objUnits[unit] or false
end
UnitGUID = function(unit) if unit == "softinteract" and G.soft then return G.soft.guid end return G.guids and G.guids[unit] end
CURSOR_IDS = {}
for i, name in ipairs({ "Mine", "UnableMine", "GatherHerbs", "UnableGatherHerbs", "PickLock", "LootAll", "Quest", "Interact" }) do
  CURSOR_IDS[name] = 1000 + i
end
GetFileIDFromPath = function(path) return CURSOR_IDS[path:match("Cursor\\(%w+)$") or ""] end
SetUnitCursorTexture = function(tex, unit)
  if unit ~= "softinteract" or not G.soft then return false end
  tex.atlas = G.soft.atlas
  if G.soft.atlas then return true end
  if G.soft.path then tex:SetTexture(G.soft.path) return true end
  if G.soft.cursor then tex:SetTexture(CURSOR_IDS[G.soft.cursor]) return true end
  return false
end
C_QuestLog = { UnitIsRelatedToActiveQuest = function(unit) return unit == "softinteract" and G.soft ~= nil and G.soft.quest or false end }
GetPlayerFacing = function() return G.facing or 0 end
TooltipDataProcessor = { AddTooltipPostCall = function(kind, fn) if kind == 2 then TIP_POST = fn elseif kind == 0 then ITEM_TIP_POST = fn end end }
ACCEPT, CANCEL = "Accept", "Cancel"
StaticPopupDialogs = {}
StaticPopup_Show = function(name, a, b, data) POPUP = name POPUP_DATA = data end
StaticPopup_Hide = function(name) if POPUP == name then POPUP = nil end end
GetCursorPosition = function() return 0, 100 end

-- Frames and textures: the methods the tests look at keep their state, the rest do nothing
local function Texture() local t = { shown = true } TEXTS = TEXTS or {} table.insert(TEXTS, t) setmetatable(t, { __index = function(_, k) return function(self, ...)
  if k == "SetShown" then self.shown = (...) and true or false
  elseif k == "Hide" then self.shown = false elseif k == "Show" then self.shown = true
  elseif k == "IsShown" then return self.shown
  elseif k == "SetTexture" then self.tex = ...
  elseif k == "SetBlendMode" then self.blend = ...
  elseif k == "GetTexture" then return self.tex
  elseif k == "SetAlpha" then self.alpha = ...
  elseif k == "GetAtlas" then return self.atlas
  elseif k == "SetColorTexture" or k == "SetTextColor" or k == "SetVertexColor" then self.color = { ... }
  elseif k == "SetText" then self.text = ... elseif k == "GetStringWidth" then return #tostring(self.text or "") * 6
  elseif k == "SetFont" then self.font = { ... }
  elseif k == "SetFontObject" then local o = ... self.fontObject = o self.font = o and o.font self.color = nil
  elseif k == "GetTextColor" then if rawget(self, "color") then return unpack(self.color) end
  elseif k == "SetWidth" then self.width = ...
  elseif k == "SetPoint" then self.points = rawget(self, "points") or {} table.insert(self.points, { ... })
  elseif k == "ClearAllPoints" then self.points = {}
  elseif k == "GetText" then return self.text
  elseif k == "CreateAnimationGroup" then return CreateFrame("Frame") end
end end }) return t end
NAMED = {}
function CreateFrame(kind, name, parent, template)
  local f = { scripts = {}, events = {}, kind = kind, parent = parent, template = template, shown = true, width = 100, frameName = name }
  setmetatable(f, { __index = function(_, k)
    if k:match("^Create") then return function() return CreateFrame("Frame") end end
    if k:match("^%u") then return function() end end
  end })
  function f:SetScript(n, fn) self.scripts[n] = fn end
  function f:GetScript(n) return self.scripts[n] end
  function f:RegisterEvent(e) if MISSING[e] then error('Attempt to register unknown event "' .. e .. '"') end self.events[e] = true end
  function f:RegisterUnitEvent(e) self.events[e] = true end
  function f:UnregisterEvent(e) self.events[e] = nil end
  function f:CreateTexture() return Texture() end
  function f:CreateFontString() return Texture() end
  function f:SetShown(v) self.shown = v and true or false end
  function f:Hide() self.shown = false end function f:Show() self.shown = true end
  function f:IsShown() return self.shown end
  function f:IsVisible() return self.shown end
  function f:SetChecked(v) self.checked = v and true or false end
  function f:GetChecked() return self.checked end
  function f:GetFrameLevel() return 1 end
  f.attrs = {}
  function f:SetAttribute(k, v) self.attrs[k] = v end
  function f:GetAttribute(k) return self.attrs[k] end
  function f:GetParent() return self.parent end
  function f:SetPoint(...) self.point = { ... } end
  function f:GetPoint() local p = self.point return p[1], p[2], p[3], p[4], p[5] end
  function f:SetSize(w, h) self.width, self.height = w, h end
  function f:SetWidth(w) self.width = w end
  function f:SetHeight(h) self.height = h end
  function f:GetWidth() return self.width end
  function f:GetHeight() return self.height end
  function f:GetCenter() return 0, 0 end
  function f:GetEffectiveScale() return 1 end
  function f:SetScale(s) self.scale = s end
  function f:SetText(t) self.text = t end
  function f:GetText() return self.text end
  function f:SetValue(v) self.value = v end
  function f:HookScript(n, fn) local old = self.scripts[n] if old then self.scripts[n] = function(...) old(...) fn(...) end else self.scripts[n] = fn end end
  function f:SetFocus() self.focus = true end
  function f:ClearFocus() self.focus = false end
  function f:HasFocus() return self.focus or false end
  function f:GetName() return self.frameName end
  function f:SetParent(p) self.parent = p end
  function f:GetNumPoints() return self.point and 1 or 0 end
  function f:GetScale() return self.scale or 1 end
  function f:SetAlpha(a) self.alpha = a end
  function f:GetAlpha() return self.alpha or 1 end
  function f:SetFrameStrata(s) self.strata = s end
  function f:GetFrameStrata() return self.strata or "MEDIUM" end
  function f:EnableMouse(v) self.mouse = v and true or false end
  function f:IsMouseEnabled() return self.mouse or false end
  function f:EnableMouseWheel(v) self.wheel = v and true or false end
  function f:IsMouseWheelEnabled() return self.wheel or false end
  function f:SetMaskTexture(t) self.mask = t end
  function f:GetChildren() local t = {} for _, c in ipairs(FRAMES) do if c.parent == self then t[#t + 1] = c end end return unpack(t) end
  FRAMES = FRAMES or {} table.insert(FRAMES, f)
  if name then NAMED[name] = f end
  return f
end
-- Font objects: one per name, the last font set on it counts
FONT_OBJECTS = {}
function CreateFont(name)
  local f = { name = name }
  function f:SetFont(...) self.font = { ... } end
  function f:GetFont() return unpack(self.font) end
  FONT_OBJECTS[name] = f
  return f
end
UIParent = CreateFrame("Frame")
UIParent.height = 1000
MinimapCluster = CreateFrame("Frame", "MinimapCluster", UIParent)
Minimap = CreateFrame("Frame", "Minimap", MinimapCluster)
Minimap.width = 140
-- 1.4.0: skills, maps, merchants, the mailbox and the chat
G.skills = {}
GetNumSkillLines = function() return #G.skills end
GetSkillLineInfo = function(i) local k = G.skills[i] if k then return k[1], k.header or false, true, k[2], 0, k[3] or 0, k[4] or 300 end end
G.mapID, G.px, G.py = 1429, 0.5, 0.5
CreateVector2D = function(x, y) return { x = x, y = y } end
C_Map = {
  GetBestMapForUnit = function() return G.mapID end,
  GetPlayerMapPosition = function(mapID) if G.mapID then return { GetXY = function() return G.px, G.py end } end end,
  -- Every map is 3000 yards across and 2000 down (the world's x runs north, its y west)
  GetWorldPosFromMapPos = function(mapID, v) return 0, { GetXY = function() return 1000 - v.y * 2000, 1500 - v.x * 3000 end } end,
}
function Minimap:GetZoom() return G.zoom or 0 end
IsIndoors = function() return G.indoors or false end
WorldMapFrame = CreateFrame("Frame", "WorldMapFrame", UIParent)
WORLD_CANVAS = CreateFrame("Frame", nil, WorldMapFrame)
WORLD_CANVAS.width, WORLD_CANVAS.height = 1000, 600
function WorldMapFrame:GetCanvas() return WORLD_CANVAS end
function WorldMapFrame:GetMapID() return G.worldMap or 1429 end
function WorldMapFrame:OnMapChanged() end
WorldMapFrame.shown = false
MerchantFrame = CreateFrame("Frame", "MerchantFrame", UIParent)
MailFrame = CreateFrame("Frame", "MailFrame", UIParent)
USED, MAIL, CHAT = {}, {}, {}
C_Container.GetContainerNumFreeSlots = function(bag) if G.free and G.free[bag] then return G.free[bag], G.family and G.family[bag] or 0 end return 0, 0 end
C_Container.UseContainerItem = function(bag, slot) table.insert(USED, bag .. ":" .. slot) end
C_Container.PickupContainerItem = function(bag, slot) G.cursorItem = bag .. ":" .. slot end
ClickSendMailItemButton = function(i) table.insert(MAIL, "attach " .. i .. " " .. tostring(G.cursorItem)) G.cursorItem = nil end
ClearSendMail = function() table.insert(MAIL, "clear") end
SendMail = function(to, subject, body) table.insert(MAIL, "send " .. to .. " " .. subject) end
SendChatMessage = function(text, channel) table.insert(CHAT, { text, channel }) end
IsInRaid = function() return G.raid or false end
IsInGroup = function() return G.group or false end
IsInGuild = function() return G.guild or false end
GameFontNormal = { GetFont = function() return "font" end }
UISpecialFrames = {}
SOUNDKIT = { IG_MAINMENU_OPTION_CHECKBOX_ON = 1, IG_QUEST_LIST_COMPLETE = 878, RAID_WARNING = 8959 }
PlaySound = function(id) table.insert(SOUNDKIT_PLAYED, id) end
TOOLTIP = {}
GameTooltip = { SetOwner = function() TOOLTIP = {} end, AddLine = function(_, s) table.insert(TOOLTIP, s) end,
  AddDoubleLine = function(_, a, b) table.insert(TOOLTIP, a .. " | " .. b) end, Show = function() end,
  GetUnit = function() return "someone", G.tipUnit end, GetItem = function() return "item", G.tipLink end,
  IsShown = function() return true end, RefreshData = function() REFRESHED = (REFRESHED or 0) + 1 end }
-- A clicked link's tooltip writes where the usual one does; another addon's tooltip isn't FarmGod's
ItemRefTooltip = setmetatable({}, { __index = GameTooltip })
OtherTooltip = setmetatable({}, { __index = GameTooltip })
GameTooltip_Hide = function() end
SlashCmdList = {}

function Same(a, b) return rawequal(a, b) end
function Fire(event, ...) for _, f in ipairs(FRAMES) do if f.events[event] and f.scripts.OnEvent then f.scripts.OnEvent(f, event, ...) end end end
'''
lua.execute(MOCK)

load = lua.eval('function(src, name) return assert(loadstring(src, "@" .. name)) end')
ns = lua.table()
toc = Path(ADDON, "FarmGod.toc").read_text(encoding="utf-8")
for fname in re.findall(r"^(\w+\.lua)$", toc, re.M):
    load(Path(ADDON, fname).read_text(encoding="utf-8"), fname)("FarmGod", ns)

G = lua.globals()
S = G.G  # the game state
L = ns.L
es = LOCALE in ("esES", "esMX")
fails = []


def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def slash(arg):
    printed.clear()
    G.SlashCmdList.FARMGOD(arg)
    return list(printed)


def word(en, sp):
    return sp if es else en


def loot(item, count=1, new_style=False):
    link = G.Link(item, new_style)
    if count > 1:
        G.Fire("CHAT_MSG_LOOT", G.string.format(G.LOOT_ITEM_SELF_MULTIPLE, link, count))
    else:
        G.Fire("CHAT_MSG_LOOT", G.string.format(G.LOOT_ITEM_SELF, link))
    return link


def coins(g=0, s=0, c=0):
    parts = []
    if g:
        parts.append(G.string.format(G.GOLD_AMOUNT, g))
    if s:
        parts.append(G.string.format(G.SILVER_AMOUNT, s))
    if c:
        parts.append(G.string.format(G.COPPER_AMOUNT, c))
    return ", ".join(parts)


def money_loot(g=0, s=0, c=0):
    G.Fire("CHAT_MSG_MONEY", G.string.format(G.YOU_LOOT_MONEY, coins(g, s, c)))


def cur():
    return G.FarmGodCharDB.current


def value(item, key):
    v, source = ns.ItemValue(item, key)
    return (v, source)


tracker = G.NAMED["FarmGodTracker"]


def everything():
    return list(G.FRAMES.values()) + list(G.TEXTS.values())


def tracker_texts():
    """The window's lines as shown: (name, value) of each row"""
    out = []
    for f in G.FRAMES.values():
        if f.parent is not None and G.Same(f.parent, tracker) and f.kind == "Button" and f.shown and f["name"]:
            out.append((f["name"].text, f.value.text if f.value else None, f))
    return out


def rows():
    # Each row's frame keeps its font strings as name and value
    return [(r[0], r[1]) for r in tracker_texts()]


M = ns.Money
GOLD, SILVER, COPPER = "|cffffd100g|r", "|cffc7c7cfs|r", "|cffeda55fc|r"

# ---------------------------------------------------------------- Login
# Settings saved by 0.1.0, when gear went at auction prices
G.FarmGodDB = lua.eval('{ categories = { green = "auction", blue = "auction" } }')
G.Fire("ADDON_LOADED", "FarmGod")
G.Fire("PLAYER_LOGIN")
db = G.FarmGodDB
char = G.FarmGodCharDB
check(db.prices.source == "auto" and db.session.autoStart and db.tracker.shown, "settings filled in from the defaults")
check(db.categories.junk == "vendor" and db.categories.ore == "auction" and db.categories.other == "vendor",
      "each family with its default valuation")
check(db.glow.enabled and db.glow.other, "lighting things up comes on by default, anything you can use too")
check(db.categories.green == "vendor" and db.categories.blue == "auction" and db.version == 8,
      "0.1.0's settings: green gear moved to vendor prices, blues left at auction prices")
db.version, db.categories.blue = 2, "vendor"
ns.MigrateSettings(db)
check(db.categories.blue == "auction" and db.version == 8, "version 2 had the blues at vendor prices: back to auction prices")
db.version, db.glow.enabled = 3, False
ns.MigrateSettings(db)
check(db.glow.enabled and db.version == 8, "1.3.0 saved the glow off, its default then: on now")
db.glow.enabled = False
ns.MigrateSettings(db)
check(not db.glow.enabled, "turned off by you, it stays off")
db.glow.enabled = True
db.version, db.glow.other = 4, False
ns.MigrateSettings(db)
check(db.glow.other and db.version == 8, "1.3.1 saved 'anything else' off, its default then: on now (an object in the sand)")
db.glow.other = False
ns.MigrateSettings(db)
check(not db.glow.other, "turned off by you, it stays off")
db.glow.other = True
check(db.bags.menu is True, "one bag in the menu bar comes on by default")
db.version, db.bags.menu = 5, False
ns.MigrateSettings(db)
check(db.bags.menu is True and db.version == 8 and ns.menuBagNews, "1.4.0 saved the one bag off, its default then: on now, and it'll say so")
db.bags.menu = False
ns.MigrateSettings(db)
check(db.bags.menu is False, "turned off by you, it stays off")
db.bags.menu = True
check(db.nodes is None and db.nodeMap is None and db.layerSince is None, "no map of your nodes: nothing of it in the settings")
db.version, db.nodeMap, db.layerSince = 7, lua.table_from({"world": False}), 12345
db.nodes = lua.table_from({1429: lua.table()})
ns.MigrateSettings(db)
check(db.nodes is None and db.nodeMap is None and db.layerSince is None and db.version == 8,
      "1.4.0 to 1.4.2 saved the nodes you gathered: forgotten now (3 Dec 2026)")
db.glow.other = True
db.categories.green = "auction"
ns.MigrateSettings(db)
check(db.categories.green == "auction", "once moved, your own choice stays")
db.categories.green = "vendor"
check(char.history is not None and char.current is None, "per character: no session, an empty history")
check(S.tickers >= 1, "the idle check runs on a ticker")
check(tracker.shown, "the session window shows")
hint = [f for f in everything() if f.text == L.IDLE_HINT_AUTO]
check(len(hint) == 1 and hint[0].shown, "no session: a hint that it starts by itself")
out = slash("")
check(G.NAMED["FarmGodOptions"] is not None and G.NAMED["FarmGodOptions"].shown, "/farmgod opens the options")
slash("")
check(not G.NAMED["FarmGodOptions"].shown, "and closes them")

# ---------------------------------------------------------------- Money and time as the game writes them
check(M(123456) == f"12{GOLD} 34{SILVER} 56{COPPER}", f"12g 34s 56c: {M(123456)}")
check(M(123456, True) == f"12{GOLD} 34{SILVER}", "short: no copper next to gold")
check(M(5) == f"5{COPPER}" and M(0) == f"0{COPPER}" and M(200) == f"2{SILVER}", "small amounts")
check(M(1234567890) == f"123,456{GOLD}", f"thousands of gold: {M(1234567890)}")
check(M(1500000, True) == f"150{GOLD}", "short over 100 gold: just gold")
check(ns.Clock(3725) == "1:02:05" and ns.Clock(65) == "1:05", "the clock")

# ---------------------------------------------------------------- Loot starts a session
printed.clear()
link_ore = loot(2770, 5)
check(cur() is not None and ns.SessionState() == "running", "looting with no session starts one")
check(L.PREFIX + L.STARTED in printed, "and says so")
check(cur()["items"][2770] == 5 and cur().links[2770] == link_ore, "5 Copper Ore counted, with its link")
check(cur().zone == "Elwynn Forest" and cur().started == 1000000, "where and when it started")
loot(818, 1, new_style=True)
check(cur()["items"][818] == 1 and cur().quality[818] == 2, "Tigerseye from a |cnIQ link: counted, green")
G.Fire("CHAT_MSG_LOOT", G.string.format(G.LOOT_ITEM, "Yamcha", G.Link(2771)))
G.Fire("CHAT_MSG_LOOT", G.string.format(G.LOOT_ITEM_PUSHED_SELF, G.Link(2771)))
check(cur()["items"][2771] is None, "someone else's loot and items handed to you don't count")
G.Fire("CHAT_MSG_LOOT", G.SECRET)
check(True, "a hidden chat line is left alone")
loot(7073, 3)
check(cur()["items"][7073] == 3 and cur().quality[7073] == 0, "3 grey Broken Fangs")

# ---------------------------------------------------------------- Looted gold
money_loot(1, 2, 3)
check(cur().money == 10203, f"1g 2s 3c looted: {cur().money}")
G.Fire("CHAT_MSG_MONEY", G.string.format(G.LOOT_MONEY_SPLIT, coins(c=5)) + " (" + coins(c=1) + " deposited to guild bank)")
check(cur().money == 10208, "a share of the loot, without the guild's part")
G.Fire("CHAT_MSG_MONEY", G.string.format(G.YOU_LOOT_MONEY, "3|TInterface\\MoneyFrame\\UI-SilverIcon:0:0:2:0|t"))
check(cur().money == 10508, f"written with coin pictures: {cur().money}")
G.Fire("CHAT_MSG_MONEY", G.SECRET)
check(cur().money == 10508, "a hidden one: nothing")

# ---------------------------------------------------------------- What it's worth
check(value(2770, "ore") == (60, "auctionator"), f"Copper Ore at Auctionator's price: {value(2770, 'ore')}")
check(value(7073, "junk") == (6, "vendor"), "grey items at what a vendor pays")
worth = ns.Appraise()
fam = {f.key: f for f in worth.families.values()}
check(fam["ore"].value == 300 + 2500 and fam["ore"].count == 6, f"ores and gems: 5 ores and a gem, {fam['ore'].value}")
check(fam["junk"].value == 18, "the greys: 18c")
check(worth.total == 2818 + 10508 and worth.money == 10508, f"total with the gold: {worth.total}")
check([f.key for f in worth.families.values()] == ["ore", "junk"], "the most valuable family first")
check([i.id for i in fam["ore"]["items"].values()] == [818, 2770], "and in it, the most valuable item first")

ns.UpdateTracker()
total_fs = [f for f in everything() if f.text == M(worth.total)]
check(len(total_fs) >= 1, "the window shows the total")
r = rows()
check(r[0] == (L.LOOTED_GOLD, M(10508, True)), f"first the looted gold: {r[0]}")
check(r[1][0].startswith(L.CATEGORY.ore) and r[1][1] == M(2800, True), f"then the ores: {r[1]}")
check(r[2][0].startswith(L.CATEGORY.junk), f"then the greys: {r[2]}")
per_hour = [f for f in everything() if f.text and isinstance(f.text, str) and f.text.endswith("/h") and f.shown]
check(len(per_hour) == 0, "under a minute: no gold per hour yet")
S.now = S.now + 1800
ns.UpdateTracker()
check(ns.Elapsed() == 1800, "half an hour")
want = G.string.format(L.PER_HOUR, M(worth.total * 2, True))
check(any(f.text == want and f.shown for f in everything()), f"gold per hour: {want}")
clock = [f for f in everything() if f.text == "30:00"]
check(len(clock) == 1, "the clock in the title bar")

# The tooltip of a family lists its items
ore_row = tracker_texts()[1][2]
ore_row.scripts.OnEnter(ore_row)
tip = list(G.TOOLTIP.values())
check(tip[0] == L.CATEGORY.ore and tip[1].startswith("1 × " + G.Link(818, True)) and tip[1].endswith(M(2500)),
      f"hovering the ores: each item, its count and worth: {tip[:3]}")
check(tip[2].startswith("5 × ") and "Auctionator" in tip[-1], "and where the prices come from")

# ---------------------------------------------------------------- Gathering, mobs and fishing
S.now = S.now + 10
G.Fire("UNIT_SPELLCAST_SUCCEEDED", "player", "cast", 1240951)  # Forever's other Mining id
check(cur().gathers.mining == 1, "a Mining cast by Forever's own id: one node")
G.Fire("LOOT_OPENED", False, False)
check(cur().mobs == 0, "its loot is not a mob")
G.Fire("UNIT_SPELLCAST_SUCCEEDED", "player", "cast", 2366)
G.Fire("UNIT_SPELLCAST_SUCCEEDED", "player", "cast", 8613)
G.Fire("UNIT_SPELLCAST_SUCCEEDED", "player", "cast", 133)
G.Fire("UNIT_SPELLCAST_SUCCEEDED", "player", "cast", G.SECRET)
check(cur().gathers.herb == 1 and cur().gathers.skin == 1 and cur().gathers.fish is None, "a herb, a skinning; not a Fireball or a hidden cast")
S.now = S.now + 5
S.lootGUID = "Creature-0-1-2-3-299-0000A1"
G.Fire("LOOT_OPENED", False, False)
G.Fire("LOOT_OPENED", False, False)
check(cur().mobs == 1, "a mob looted, opened twice: one")
S.lootGUID = "Creature-0-1-2-3-299-0000A2"
G.Fire("LOOT_OPENED", True, False)
S.lootGUID = "GameObject-0-1-2-3-299-0000A3"
G.Fire("LOOT_OPENED", False, False)
S.lootGUID = "Creature-0-1-2-3-299-0000A4"
G.Fire("LOOT_OPENED", False, True)
check(cur().mobs == 2, "another mob counts; a chest or a bag you open doesn't")
S.lootGUID = None
G.Fire("LOOT_OPENED", False, False)
check(cur().mobs == 3, "without a source the game won't say: counted as a mob")
S.fishing = True
G.Fire("LOOT_OPENED", False, False)
S.fishing = False
check(cur().gathers.fish == 1 and cur().mobs == 3, "a fish caught")
ns.UpdateTracker()
counts = [f for f in everything() if isinstance(f.text, str) and "|T2575:" in f.text]
check(len(counts) == 1 and "|T2366:" in counts[0].text and "|T7620:" in counts[0].text and "Skull" not in counts[0].text,
      f"the foot counts nodes by profession and fish (the kills go up top): {counts[0].text if counts else None}")

# ---------------------------------------------------------------- Kills, small in the title bar
kill_box = [f for f in G.FRAMES.values() if f.seconds is not None][0]


def kill_text():
    t = [f for f in G.TEXTS.values() if isinstance(f.text, str) and "UI-TargetingFrame-Skull:12:12|t" in f.text]
    return t[0].text if t else None


check(kill_box.shown and kill_text().endswith(" 3"), f"3 mobs looted, the game said no kill: 3 in the title bar: {kill_text()}")
fmt = G.string.format
S.now = S.now + 10
G.Fire("PARTY_KILL", "Player-1-0001", "Creature-0-1-2-3-299-0000B1")
G.Fire("CHAT_MSG_COMBAT_HOSTILE_DEATH", fmt(G.SELFKILLOTHER, "Kobold Vermin"))
G.Fire("CHAT_MSG_COMBAT_XP_GAIN", fmt(G.COMBATLOG_XPGAIN_FIRSTPERSON, "Kobold Vermin", 45))
check(cur().kills == 1, f"a kill told three ways at once: one kill ({cur().kills})")
S.now = S.now + 0.5
G.Fire("PARTY_KILL", G.SECRET, G.SECRET)
G.Fire("PARTY_KILL", G.SECRET, G.SECRET)
G.Fire("CHAT_MSG_COMBAT_HOSTILE_DEATH", fmt(G.SELFKILLOTHER, "Kobold Worker"))
G.Fire("CHAT_MSG_COMBAT_HOSTILE_DEATH", fmt(G.SELFKILLOTHER, "Kobold Laborer"))
G.Fire("CHAT_MSG_COMBAT_XP_GAIN", fmt(G.COMBATLOG_XPGAIN_FIRSTPERSON, "Kobold Worker", 45) + " (+22 exp Rested bonus)")
check(cur().kills == 3, f"two at once (who died hidden, as in dungeons): two more ({cur().kills})")
S.now = S.now + 5
G.Fire("CHAT_MSG_COMBAT_HOSTILE_DEATH", fmt(G.SELFKILLOTHER, "Wolf"))
check(cur().kills == 4, "without PARTY_KILL the chat line is enough")
S.now = S.now + 5
G.Fire("CHAT_MSG_COMBAT_XP_GAIN", fmt(G.COMBATLOG_XPGAIN_FIRSTPERSON, "Wolf", 30) + " (+15 exp Rested bonus)")
check(cur().kills == 5, "or the XP one, with its rested bonus")
G.Fire("CHAT_MSG_COMBAT_XP_GAIN", fmt(G.COMBATLOG_XPGAIN_FIRSTPERSON_UNNAMED, 500))
G.Fire("CHAT_MSG_COMBAT_HOSTILE_DEATH", fmt(G.UNITDIESOTHER, "Someone's Boar"))
G.Fire("CHAT_MSG_COMBAT_HOSTILE_DEATH", G.SECRET)
G.Fire("CHAT_MSG_COMBAT_XP_GAIN", G.SECRET)
check(cur().kills == 5, "a quest's XP, a mob someone else killed or a hidden line: no kill")
ns.UpdateTracker()
check(kill_text().endswith(" 5"), f"5 in the title bar: {kill_text()}")
kill_box.scripts.OnEnter(kill_box)
tip = list(G.TOOLTIP.values())
check(f"{L.TIP_KILLS} | 5" in tip and f"{L.TIP_LOOTED} | 3" in tip and any(t.startswith(L.TIP_PER_KILL + " | ") for t in tip),
      f"hover: kills, looted and what a kill is worth: {tip}")
db.tracker.collapsed = True
ns.UpdateTracker()
check(kill_box.shown, "there in the folded window too")
db.tracker.collapsed = False
db.tracker.kills = False
ns.UpdateTracker()
check(not kill_box.shown, "it can be turned off")
db.tracker.kills = True
slash(word("pause", "pausa"))
G.Fire("PARTY_KILL", G.SECRET, G.SECRET)
check(cur().kills == 5, "paused: kills don't count")
slash(word("start", "empezar"))
out = slash(word("report", "informe"))
check(out[0].endswith(fmt(L.REPORT, ns.Clock(ns.Elapsed()), M(ns.Appraise().total), M(ns.PerHour(ns.Appraise().total, ns.Elapsed()), True), 5)),
      f"the report says them: {out}")


# ---------------------------------------------------------------- XP and skill-ups
S.xp = 350
G.Fire("PLAYER_XP_UPDATE", "player")
check(cur().xp == 250, f"XP gained: {cur().xp}")
S.level, S.xp, S.xpMax = 21, 50, 1200
G.Fire("PLAYER_XP_UPDATE", "player")
check(cur().xp == 250 + 650 + 50, f"across a level up: {cur().xp}")
G.Fire("CHAT_MSG_SKILL", G.string.format(G.SKILL_RANK_UP, "Mining", 76))
G.Fire("CHAT_MSG_SKILL", G.string.format(G.SKILL_RANK_UP, "Mining", 77))
check(cur().skills.Mining["from"] == 75 and cur().skills.Mining.to == 77, "Mining from 75 to 77")
ns.UpdateTracker()
check(any(isinstance(f.text, str) and "Mining 77 (+2)" in f.text and f.shown for f in everything()), "shown at the foot")
check(any(isinstance(f.text, str) and L.XP_HOUR.split("%s")[0] in f.text and "/h" in f.text and f.shown
          for f in everything()), "and the XP an hour")

# ---------------------------------------------------------------- A big loot is said
db.session.bigLoot = 1
printed.clear()
loot(7068)
check(any(G.string.format(L.BIG_LOOT, G.Link(7068), 1, M(12000)) in p for p in printed), f"Elemental Fire, 1g 20s: said: {printed}")
printed.clear()
loot(2770)
check(not printed, "a Copper Ore: not")
db.session.bigLoot = 5

# ---------------------------------------------------------------- Families
cl = ns.Classify
check(cl(50000, 1) == "ore" and cl(50001, 1) == "mats", "Forever's own materials by their kind")
check(cl(15000, 2) == "green" and cl(15001, 3) == "blue" and cl(2881, 1) == "recipe" and cl(3000, 1) == "other",
      "green and blue gear, recipes, the rest")
check((cl(2447, 1), cl(2318, 1), cl(2589, 1), cl(7068, 1), cl(769, 1), cl(10940, 1), cl(7073, 0)) ==
      ("herb", "leather", "cloth", "elemental", "meat", "enchanting", "junk"), "herbs, leather, cloth, elementals, meat, dust, greys")
check(ns.ItemQuality(99999, "|cnIQ3:|Hitem:99999|h[x]|h|r") == 3 and ns.ItemQuality(99998, "|cff1eff00|Hitem:99998|h[x]|h|r") == 2,
      "the quality of an item the game hasn't loaded, from its link")

# ---------------------------------------------------------------- Price sources and how loot is valued
prices = db.prices
prices.source = "tsm"
check(value(2770, "ore") == (70, "tsm"), "TSM: its market value")
prices.tsm = "DBMinBuyout"
check(value(2770, "ore") == (65, "tsm"), "or the source you pick")
prices.tsm = "DBMarket"
prices.source = "auctionator"
check(value(2770, "ore") == (60, "auctionator") and value(2318, "leather") == (15, "vendor"),
      "Auctionator only: no price for leather, a vendor's")
prices.source = "auto"
check(value(2318, "leather") == (90, "tsm"), "both: Auctionator first, then TSM")
saved = G.Auctionator
G.Auctionator = None
check(value(2770, "ore") == (70, "tsm") and not ns.HasAuctionator(), "without Auctionator: TSM")
G.Auctionator = saved
prices.source = "vendor"
check(value(2770, "ore") == (5, "vendor"), "vendor prices only")
prices.source = "auto"
check(value(2589, "cloth") == (13, "vendor"), "Linen Cloth sells for less than a vendor pays: the vendor's")
prices.best = False
check(value(2589, "cloth") == (5, "auctionator"), "unless you want the auction price anyway")
prices.best = True
prices.cut = True
check(value(2770, "ore") == (57, "auctionator"), "the auction house's 5% off")
prices.cut = False
check(value(4359, "mats") == (12, "vendor"), "no auction price: what a vendor pays")
prices.vendorFallback = False
check(value(4359, "mats") == (0, "none"), "or nothing")
prices.vendorFallback = True
check(value(15001, "blue") == (5000, "vendor"), "bound when picked up: only a vendor's price")
check(value(15002, "blue") == (40000, "auctionator"), "blue boots that can be sold: at auction prices")
check(value(15000, "green") == (2000, "vendor"), "a green sword at what a vendor pays, though the auction house lists it at 1g 50s")
db.categories.green = "auction"
check(value(15000, "green") == (15000, "auctionator"), "or at auction prices, if you choose so")
db.categories.green = "vendor"
db.categories.ore = "vendor"
check(value(2770, "ore") == (5, "vendor"), "a family valued at vendor prices")
db.categories.ore = "auction"
db.categories.junk = "skip"
check(value(7073, "junk") == (0, "skip"), "a family you don't count")
ns.UpdateTracker()
check(not any(n.startswith(L.CATEGORY.junk) for n, _ in rows()), "not listed in the window")
db.categories.junk = "vendor"
S.uncached[2771] = True
check(value(2771, "ore") == (150, "auctionator") and S.requested[2771], "an item not loaded: its auction price, and the game asked for it")
check(ns.VendorPrice(2771) is None, "no vendor price until it comes")
S.uncached[2771] = None
printed.clear()
G.Fire("GET_ITEM_INFO_RECEIVED", 2771)
check(ns.VendorPrice(2771) == 25, "loaded: its vendor price")

# ---------------------------------------------------------------- Pausing
before = ns.Elapsed()
out = slash(word("pause", "pausa"))
check(ns.SessionState() == "paused" and out == [L.PREFIX + L.PAUSED], "paused")
loot(2770, 10)
check(cur()["items"][2770] == 6, "loot while paused doesn't count")
S.now = S.now + 600
check(ns.Elapsed() == before, "nor does the time")
ns.UpdateTracker()
check(any(f.text == L.STATE_PAUSED and f.shown for f in everything()), "the window says paused")
out = slash(word("start", "empezar"))
check(ns.SessionState() == "running" and out == [L.PREFIX + L.RESUMED], "resumed")

# Nothing looted for a while: off unless you want it, the clock keeps the real time
check(not db.session.idlePause, "the pause for looting nothing is off to begin with")
loot(2770)
S.now = S.now + 1200
G.RunTickers()
check(ns.SessionState() == "running", "20 minutes with nothing looted: still going, those minutes count")
# Turned on: an idle pause that takes those minutes off
db.session.idlePause = True
loot(2770)
at = ns.Elapsed()
S.now = S.now + 300
ns.CheckIdle()
check(ns.SessionState() == "running", "5 minutes with nothing: still going")
S.now = S.now + 400
printed.clear()
G.RunTickers()
check(ns.SessionState() == "paused" and cur().pause == "idle", "over 10: paused by itself")
check(ns.Elapsed() == at, f"and the idle minutes don't count: {ns.Elapsed()} == {at}")
check(printed == [L.PREFIX + G.string.format(L.IDLE_PAUSED, 10)], "it says so")
ns.UpdateTracker()
check(any(f.text == L.STATE_IDLE and f.shown for f in everything()), "the window says why")
loot(2770)
check(ns.SessionState() == "running" and cur()["items"][2770] == 9, "the next loot carries on, and counts")
db.session.idlePause = False
S.now = S.now + 3600
ns.CheckIdle()
check(ns.SessionState() == "running", "turned off again: it never pauses")

# ---------------------------------------------------------------- A /reload or a logout keeps it, without the time logged out
at = ns.Elapsed()
G.Fire("PLAYER_LOGOUT")
S.now = S.now + 5000
G.Fire("PLAYER_LOGIN")
check(ns.SessionState() == "running" and ns.Elapsed() == at, "logged in again: the same session, the time away not counted")
S.now = S.now + 60
check(ns.Elapsed() == at + 60, "and it goes on")

out = slash(word("report", "informe"))
check(len(out) == 1 and M(ns.Appraise().total) in out[0], f"report: {out}")

# ---------------------------------------------------------------- The auction house: new prices
S.now = S.now + 10
G.Fire("AUCTION_HOUSE_SHOW")
was = ns.Appraise().total
G.AH[2770] = 80
G.Fire("AUCTION_HOUSE_CLOSED")
printed.clear()
G.RunTimers()
now = ns.Appraise().total
check(now == was + cur()["items"][2770] * 20, f"Copper Ore went up 20c: the session is worth more ({was} -> {now})")
check(printed == [L.PREFIX + G.string.format(L.PRICES_UPDATED, M(now), M(was))], f"and it says so: {printed}")
G.Fire("AUCTION_HOUSE_SHOW")
G.Fire("AUCTION_HOUSE_CLOSED")
printed.clear()
G.RunTimers()
check(printed == [], "no change: nothing said")

# ---------------------------------------------------------------- Ending and the history
session = cur()
printed.clear()
slash(word("stop", "terminar"))
check(cur() is None and ns.SessionState() == "idle", "ended: no session")
check(len(char.history) == 1 and G.Same(char.history[1], session) and session.ended == 1000000, "it's in the history")
check(any(M(ns.Appraise(session).total) in p for p in printed), "and it says what it was worth")
out = slash(word("history", "historial"))
check(out[0] == L.PREFIX + L.HISTORY_TITLE and len(out) == 2 and "Elwynn Forest" in out[1], f"/farmgod history: {out}")
G.AH[2770] = 100
check(ns.Appraise(session).total > now, "the history goes by today's prices too")
G.AH[2770] = 60

# Reset: back to zero after asking
loot(2770, 2)
check(ns.SessionState() == "running" and cur()["items"][2770] == 2, "a new session with the next loot")
reset_button = [f for f in G.FRAMES.values() if f.kind == "Button" and f.tip == L.BTN_RESET]
check(len(reset_button) == 1, "the window has a reset button")
G.POPUP = None
reset_button[0].scripts.OnClick(reset_button[0])
check(G.POPUP == "FARMGOD_RESET" and cur()["items"][2770] == 2, "it asks first")
G.StaticPopupDialogs.FARMGOD_RESET.OnAccept()
check(cur() is not None and next(iter(cur()["items"].keys()), None) is None and ns.SessionState() == "running", "then back to zero, running")
printed.clear()
slash(word("stop", "terminar"))
check(printed == [L.PREFIX + L.ENDED_EMPTY] and len(char.history) == 1, "an empty session isn't kept")

# The play button
play = [f for f in G.FRAMES.values() if f.kind == "Button" and f.tip in (L.BTN_START, L.BTN_PAUSE, L.BTN_RESUME)][0]
ns.UpdateTracker()
check(play.tip == L.BTN_START and play.glyph.tex.endswith("play"), "no session: play to start")
play.scripts.OnClick(play)
ns.UpdateTracker()
check(ns.SessionState() == "running" and play.tip == L.BTN_PAUSE and play.glyph.tex.endswith("pause"), "started: pause")
play.scripts.OnClick(play)
ns.UpdateTracker()
check(ns.SessionState() == "paused" and play.tip == L.BTN_RESUME, "paused: resume")
slash(word("stop", "terminar"))

# Not starting by itself
db.session.autoStart = False
loot(2770)
check(cur() is None, "auto-start off: loot doesn't start a session")
ns.UpdateTracker()
check(any(f.text == L.IDLE_HINT and f.shown for f in everything()), "and the hint says to press play")
db.session.autoStart = True

# The window
db.tracker.onlyActive = True
ns.UpdateTracker()
check(not tracker.shown, "only while there's a session: hidden now")
db.tracker.onlyActive = False
ns.UpdateTracker()
check(tracker.shown, "shown again")
loot(2770, 3)
loot(2447, 2)
db.tracker.collapsed = True
ns.UpdateTracker()
check(rows() == [], "folded: just the time and the total")
fold = [f for f in G.FRAMES.values() if f.kind == "Button" and f.tip == L.BTN_FOLD][0]
fold.scripts.OnClick(fold)
check(not db.tracker.collapsed and len(rows()) == 2, "unfolded with its button")
db.tracker.rows = 1
ns.UpdateTracker()
check(len(rows()) == 1, "as many families as you want listed")
db.tracker.rows = 8
out = slash(word("show", "mostrar"))
check(not tracker.shown and not db.tracker.shown, "/farmgod show hides it")
slash(word("show", "mostrar"))
check(tracker.shown, "and shows it")
slash(word("stop", "terminar"))

# Moving it
ns.SetUnlocked(True)
check(tracker.shown and tracker.mover.shown, "unlocked: the window with its handle")
check(any(f.text == "45:32" and f.shown for f in everything()), "no session: a sample to place")
ns.SetUnlocked(False)
check(not tracker.mover.shown and not any(f.text == "45:32" and f.shown for f in everything()), "locked: back to what's real")
db.positions.tracker = lua.table("CENTER", "CENTER", 10, 20)
ns.PlaceFrame(tracker)
check(tracker.point[1] == "CENTER" and tracker.point[4] == 10, "where you put it")
S.combat = True
out = slash(word("unlock", "desbloquear"))
check(not ns.unlocked and out[0] == L.PREFIX + L.NOT_IN_COMBAT, "not in combat")
S.combat = False

# ---------------------------------------------------------------- Options
slash("")
win, pages = ns.OptionsWindow()
page = {p.key: p for p in pages.values()}
labels = [f for f in G.TEXTS.values() if f.fontObject is not None and f.text in (L.TAB_SESSION, L.TAB_GOALS, L.TAB_NOTES, L.TAB_DAY,
          L.TAB_PRICES, L.TAB_FAMILIES, L.TAB_HISTORY)]
check(len(labels) == 7 and all(G.Same(f.fontObject, labels[0].fontObject) for f in labels)
      and labels[0].fontObject.font[1].endswith("FredokaOne-Regular.ttf") and labels[0].fontObject.font[2] == 15,
      "the seven tab names share one font object, round font at 15 (each loading the file itself left three undrawn in the game)")
check(len(list(G.FONT_OBJECTS.keys())) <= 8, f"one font object per size, not one per text: {list(G.FONT_OBJECTS.keys())}")
check(set(page.keys()) == {"session", "gather", "goals", "notes", "day", "stats", "errands", "prices", "families", "history"}, f"pages: {list(page.keys())}")
controls = {c.setting: c for c in page["session"].controls.values()}
toggle = controls[L.OPT_TOGGLE]
check(toggle.word.text == L.BTN_START, "the session page: start")
toggle.scripts.OnClick(toggle)
check(ns.SessionState() == "running" and toggle.word.text == L.BTN_PAUSE, "started from the options, now it says pause")
toggle.scripts.OnClick(toggle)
check(ns.SessionState() == "paused" and toggle.word.text == L.BTN_RESUME, "paused")
end = controls[L.OPT_END]
end.scripts.OnClick(end)
check(ns.SessionState() == "idle" and toggle.word.text == L.BTN_START, "ended")
width = controls[L.OPT_WIDTH]
width.scripts.OnValueChanged(width, 300)
check(db.tracker.width == 300 and tracker.width == 300, "the window's width")
idle_on = controls[L.OPT_IDLE_ON]
idle_on.checked = True
idle_on.scripts.OnClick(idle_on)
check(db.session.idlePause, "the idle pause can be turned on")
idle_on.checked = False
idle_on.scripts.OnClick(idle_on)
idle = controls[L.OPT_IDLE]
idle.scripts.OnValueChanged(idle, 15)
check(db.session.idleMinutes == 15 and not db.session.idlePause, "and its minutes set")
auto = controls[L.OPT_AUTO_START]
auto.checked = False
auto.scripts.OnClick(auto)
check(not db.session.autoStart, "auto-start can be turned off")
auto.checked = True
auto.scripts.OnClick(auto)

ns.ShowOptionsPage("prices")
pcontrols = {c.setting: c for c in page["prices"].controls.values()}
source = pcontrols[L.OPT_SOURCE]
check(source.text == L.SOURCE.auto, f"price source: {source.text}")
source.scripts.OnClick(source)
check(db.prices.source == "auctionator" and source.text == "Auctionator", "next: Auctionator")
for _ in range(3):
    source.scripts.OnClick(source)
check(db.prices.source == "auto", "and round again")
tsm = pcontrols[L.OPT_TSM]
tsm.scripts.OnClick(tsm)
check(db.prices.tsm == "DBMinBuyout", "the TSM price")
db.prices.tsm = "DBMarket"
status = pcontrols["status"]
status.Refresh()
check("Auctionator" in status.text.text and "TSM" in status.text.text, f"it says which price addons it found: {status.text.text}")
cut = pcontrols[L.OPT_CUT]
cut.checked = True
cut.scripts.OnClick(cut)
check(db.prices.cut, "the auction cut switch")
cut.checked = False
cut.scripts.OnClick(cut)

ns.ShowOptionsPage("families")
fcontrols = {c.setting: c for c in page["families"].controls.values()}
check(all(L.CATEGORY[k] in fcontrols for k in ns.CATEGORY_ORDER.values()), "one row per family")
ore = fcontrols[L.CATEGORY.ore]
check(ore.text == L.MODE.auction, "ores at auction prices")
ore.scripts.OnClick(ore)
check(db.categories.ore == "vendor" and ore.text == L.MODE.vendor, "or a vendor's")
ore.scripts.OnClick(ore)
check(db.categories.ore == "skip", "or not counted")
ore.scripts.OnClick(ore)
check(db.categories.ore == "auction", "and round again")

ns.ShowOptionsPage("history")
hist = [c for c in page["history"].controls.values() if c.setting == "history"][0]
shown_lines = [line for line in hist.lines.values() if line.shown]
check(len(char.history) == 2 and len(shown_lines) == 2 and shown_lines[0].total.text == M(ns.Appraise(char.history[1]).total),
      "the history page lists the two sessions kept, the last first, with their worth")
shown_lines[0].scripts.OnEnter(shown_lines[0])
check(any(L.CATEGORY.ore in t for t in G.TOOLTIP.values()), "hover: its families")
clear = [c for c in page["history"].controls.values() if c.setting == L.OPT_CLEAR][0]
G.POPUP = None
clear.scripts.OnClick(clear)
check(G.POPUP == "FARMGOD_CLEAR_HISTORY" and len(char.history) == 2, "clearing it asks first")
G.StaticPopupDialogs.FARMGOD_CLEAR_HISTORY.OnAccept()
check(len(char.history) == 0 and not any(line.shown for line in hist.lines.values()), "then it's empty")
win.Hide(win)

# ---------------------------------------------------------------- Goals, as a quest's objectives
gw = word("goal", "objetivo")
out = slash(gw)
check(out == [L.PREFIX + L.GOALS_NONE], "no goals: it says how to set one")
thorium = G.Link(10620)
out = slash(f"{gw} 40 {thorium}")
goals = G.FarmGodCharDB.goals
check(len(goals) == 1 and goals[1].id == 10620 and goals[1].need == 40, "/farmgod goal 40 [Thorium Ore]")
check(out == [L.PREFIX + G.string.format(L.GOAL_SET, 40, thorium)], f"it says so: {out}")
out = slash(f"{gw} Arcane Crystal 2")
check(len(goals) == 2 and goals[2].id == 12363 and goals[2].need == 2, "by name, the amount after it")
S.noNames = True
S.bags[0] = lua.table(4304)
out = slash(f"{gw} 60 thick leather")
check(len(goals) == 3 and goals[3].id == 4304 and goals[3].need == 60, "a name the game won't look up: found in the bags")
S.bags[0] = None
out = slash(f"{gw} 5 Nothing Like It")
check(out == [L.PREFIX + G.string.format(L.GOAL_UNKNOWN, "Nothing Like It")], "an item it can't find: says how")
S.noNames = False
out = slash(f"{gw} Thorium Ore")
check(out == [L.PREFIX + L.GOAL_USAGE], "no amount: how to write it")
out = slash(f"{gw} 3 12363")
check(len(goals) == 3 and goals[2].need == 3, "by id, and again for one you have: its new amount")
out = slash(gw)
check(out[0] == L.PREFIX + L.GOALS_TITLE and len(out) == 4 and "0/40" in out[1], f"listed: {out}")

ns.UpdateTracker()


def goal_rows():
    return [f for f in G.FRAMES.values() if f.goal is not None and f.shown]


gr = goal_rows()
check([(r["name"].text, r.count.text) for r in gr] == [("Thorium Ore", "0/40"), ("Arcane Crystal", "0/3"), ("Thick Leather", "0/60")],
      f"the window lists them like a quest's objectives: {[(r['name'].text, r.count.text) for r in gr]}")
check(not gr[0].fill.shown, "nothing yet: no bar")

G.CENTER = lua.table()
S.bag[10620] = 12
G.Fire("BAG_UPDATE_DELAYED")
center = [tuple(m.values()) for m in G.CENTER.values()]
check(center == [("Thorium Ore: 12/40", 1, 0.82, 0)], f"12 ore in the bags: in the middle of the screen, in yellow: {center}")
gr = goal_rows()
check(gr[0].count.text == "12/40" and gr[0].fill.shown and abs(gr[0].fill.width - (db.tracker.width - 36) * 0.3) < 1e-6,
      f"its bar 30% full: {gr[0].fill.width}")
S.bag[10620] = 10
G.CENTER = lua.table()
G.Fire("BAG_UPDATE_DELAYED")
check(len(list(G.CENTER.values())) == 0, "fewer (sold some): nothing said")
printed.clear()
S.bag[10620] = 41
G.SOUNDKIT_PLAYED = lua.table()
G.Fire("BAG_UPDATE_DELAYED")
center = [tuple(m.values()) for m in G.CENTER.values()]
check(center == [("Thorium Ore: 40/40", 0.35, 0.85, 0.4)], f"met: in green, never past 40: {center}")
check(878 in list(G.SOUNDKIT_PLAYED.values()) and printed == [L.PREFIX + G.string.format(L.GOAL_DONE, thorium, 40)],
      "with the quest sound, and in the chat")
gr = goal_rows()
check(gr[0].count.text == "40/40" and gr[0]["name"].color[1] == 0.35, "done: green in the window")
printed.clear()
S.bag[12363], S.bag[4304] = 3, 60
G.Fire("BAG_UPDATE_DELAYED")
check(L.PREFIX + L.GOALS_ALL_DONE in printed, "all met: it says so")
S.bag[10620], S.bag[12363], S.bag[4304] = 10, 0, 0
G.Fire("BAG_UPDATE_DELAYED")
db.goals.bank = True
S.bank[10620] = 5
check(ns.GoalCount(10620) == 15, "counting the bank too")
db.goals.bank = False
db.goals.announce = False
G.CENTER = lua.table()
S.bag[10620] = 11
G.Fire("BAG_UPDATE_DELAYED")
check(len(list(G.CENTER.values())) == 0, "announcing off: silent")
db.goals.announce = True

# Its pace in this session
S.now = S.now + 10
loot(10620, 6)
S.now = S.now + 1800
ns.UpdateTracker()
gr = goal_rows()
gr[0].scripts.OnEnter(gr[0])
tip = list(G.TOOLTIP.values())
check(any(t.startswith(L.GOAL_SESSION) and "+6" in t for t in tip), f"hover: what you looted of it this session: {tip}")
check(any(t == G.string.format(L.GOAL_ETA, 29, ns.Clock(29 / 12 * 3600)) for t in tip), "and how long the rest would take")
slash(word("stop", "terminar"))

# Shown with no session if there are goals, even when only shown with one
db.tracker.onlyActive = True
ns.UpdateTracker()
check(tracker.shown, "goals keep the window up with no session")
db.tracker.onlyActive = False

# In the options
ns.ToggleOptions("goals")
gcontrols = {c.setting: c for c in page["goals"].controls.values()}
ed = gcontrols["goal editor"]
glist = gcontrols["goals"]
check(len([ln for ln in glist.lines.values() if ln.shown]) == 3, "the goals page lists them")
ed.item.SetText(ed.item, "Peacebloom")
ed.item.scripts.OnTextChanged(ed.item, True)
ed.amount.SetText(ed.amount, "20")
check(not ed.item.placeholder.shown, "typing hides the grey hint in the box")
ed.add.scripts.OnClick(ed.add)
check(len(goals) == 4 and goals[4].id == 2447 and goals[4].need == 20 and ed.item.text == "", "typed and added")
check(len([ln for ln in glist.lines.values() if ln.shown]) == 4, "and listed")
ed.item.SetText(ed.item, "Linen Cloth")
ed.amount.SetText(ed.amount, "")
printed.clear()
ed.add.scripts.OnClick(ed.add)
check(printed == [L.PREFIX + L.GOAL_AMOUNT] and len(goals) == 4, "no amount: it asks how many")
S.cursor = lua.table("item", 2589, G.Link(2589))
ed.slot.scripts.OnReceiveDrag(ed.slot)
check(S.cursor is None and ed.item.text == "Linen Cloth" and ed.picture.tex == 25890 and ed.amount.focus,
      "an item dragged onto the square: chosen, the amount next")
ed.amount.SetText(ed.amount, "100")
ed.amount.scripts.OnEnterPressed(ed.amount)
check(len(goals) == 5 and goals[5].id == 2589 and goals[5].need == 100, "Enter adds it")
ed.item.SetFocus(ed.item)
G.ChatEdit_InsertLink(G.Link(7068))
check(ed.item.text == "Elemental Fire" and ed.amount.focus, "shift-click while typing: that item")
ed.amount.SetText(ed.amount, "4")
ed.add.scripts.OnClick(ed.add)
check(goals[6].id == 7068 and goals[6].need == 4, "added")
first = [ln for ln in glist.lines.values() if ln.shown][0]
first.scripts.OnClick(first)
check(ed.item.text == "Thorium Ore" and ed.amount.text == "40", "click one: it's in the box to change its amount")
first.remove.scripts.OnClick(first.remove)
check(len(goals) == 5 and goals[1].id == 12363, "× takes it off")
clear_goals = gcontrols[L.OPT_GOALS_CLEAR]
G.POPUP = None
clear_goals.scripts.OnClick(clear_goals)
check(G.POPUP == "FARMGOD_CLEAR_GOALS" and len(goals) == 5, "taking them all off asks first")
out = slash(f"{gw} 0 {G.Link(12363)}")
check(len(goals) == 4 and out == [L.PREFIX + G.string.format(L.GOAL_REMOVED, G.Link(12363))], "0 takes one off")
out = slash(f"{gw} " + word("clear", "borrar"))
check(len(goals) == 0 and out == [L.PREFIX + L.GOALS_CLEARED], "and clear, all of them")
ns.UpdateTracker()
check(goal_rows() == [], "none left in the window")
win.Hide(win)

# ---------------------------------------------------------------- Notes on players: who farms your layer
nw = word("note", "nota")


def player(token, first, surname, cls="WARRIOR", is_player=True, secret=False, me=False):
    u = lua.table(first, surname, cls)
    u.player, u.secret, u.me = is_player, secret, me
    S.units[token] = u


def near_text():
    prefix = L.NEAR.split("%s")[0]
    hits = [f for f in G.TEXTS.values() if isinstance(f.text, str) and f.text.startswith(prefix) and f.shown]
    return hits[0].text if hits else None


notes = db.notes
out = slash(nw)
check(out == [L.PREFIX + L.NOTES_NONE], "no notes, no target: how to set one")
out = slash(f"{nw} Farmer")
check(out == [L.PREFIX + L.NOTE_NO_TARGET], "a note with nobody targeted: target someone first")
player("target", "Yamcha", "Farmson", "ROGUE")
out = slash(f"{nw} Farmer")
yamcha = notes["yamcha farmson"]
check(yamcha is not None and yamcha.note == "Farmer" and yamcha.name == "Yamcha Farmson", "/farmgod note Farmer on your target: First Surname")
check(yamcha["class"] == "ROGUE" and yamcha.zone == "Elwynn Forest" and yamcha.seen == 1000000, "with their class, where and when")
check(out == [L.PREFIX + G.string.format(L.NOTE_SET, "Yamcha Farmson", "Farmer")], f"said once, no alert for who you're looking at: {out}")
ns.UpdateTracker()
check(near_text() == G.string.format(L.NEAR, "|cfffff468Yamcha Farmson|r (Farmer) " + L.AGO_NOW),
      f"the window: on your layer, in their class colour: {near_text()}")

# Seen by their nameplate: on your layer
ns.SetNote("Vegeta Botson", "Bot")
player("nameplate1", "Vegeta", "Botson")
printed.clear()
G.CENTER = lua.table()
G.SOUNDKIT_PLAYED = lua.table()
G.Fire("NAME_PLATE_UNIT_ADDED", "nameplate1")
check(printed == [L.PREFIX + G.string.format(L.NOTE_SEEN, "|cffc69b6dVegeta Botson|r", "Bot", "Elwynn Forest")],
      f"a noted player's nameplate: said in the chat: {printed}")
center = [tuple(m.values()) for m in G.CENTER.values()]
check(center == [(G.string.format(L.NOTE_SEEN_CENTER, "Vegeta Botson", "Bot"), 1, 0.55, 0.15)] and 8959 in list(G.SOUNDKIT_PLAYED.values()),
      "in the middle of the screen, with the raid warning sound")
S.now = S.now + 60
printed.clear()
G.Fire("NAME_PLATE_UNIT_ADDED", "nameplate1")
check(printed == [], "seen again a minute later: not said again")
S.now = S.now + 300
G.Fire("NAME_PLATE_UNIT_ADDED", "nameplate1")
check(len(printed) == 1, "after 5 minutes: said again")
db.noteAlerts.center = False
db.noteAlerts.sound = False
S.now = S.now + 400
G.CENTER = lua.table()
G.SOUNDKIT_PLAYED = lua.table()
G.Fire("NAME_PLATE_UNIT_ADDED", "nameplate1")
check(len(list(G.CENTER.values())) == 0 and len(list(G.SOUNDKIT_PLAYED.values())) == 0, "chat only, if you want")
db.noteAlerts.center = True
db.noteAlerts.sound = True

printed.clear()
player("nameplate2", "Kobold", None, is_player=False)
G.Fire("NAME_PLATE_UNIT_ADDED", "nameplate2")
player("nameplate3", "Hidden", "Name", secret=True)
G.Fire("NAME_PLATE_UNIT_ADDED", "nameplate3")
player("nameplate4", "Someone", "Else")
G.Fire("NAME_PLATE_UNIT_ADDED", "nameplate4")
check(printed == [], "a mob, a hidden name or a player without a note: nothing")
ns.SetNote("Me Myself", "Farmer")
player("mouseover", "Me", "Myself", me=True)
G.Fire("UPDATE_MOUSEOVER_UNIT")
check(printed == [], "nor you")
ns.SetNote("Me Myself", "")
check(notes["me myself"] is None, "an empty note takes it off")
ns.SetNote("Krillin Bald", "Farmer")
S.now = S.now + 5
player("mouseover", "Krillin", "Bald")
G.Fire("UPDATE_MOUSEOVER_UNIT")
check(len(printed) == 1 and "Krillin Bald" in printed[0], "the mouse over one: seen")

# Who's on your layer, in the window, until it's old news or you change layer
ns.UpdateTracker()
text = near_text()
check(text is not None and text.index("Krillin") < text.index("Vegeta") and "Yamcha" not in text,
      f"the last seen first; Yamcha, not seen for over 10 minutes, gone: {text}")
S.now = S.now + 11 * 60
ns.UpdateTracker()
check(near_text() is None, "after 10 minutes not seen: off the list")
S.plates = lua.table(lua.table(), lua.table())
S.plates[1].namePlateUnitToken = "nameplate1"
S.plates[2].namePlateUnitToken = "nameplate2"
printed.clear()
ns.ScanPlates()
ns.UpdateTracker()
check(near_text() == G.string.format(L.NEAR, "|cffc69b6dVegeta Botson|r (Bot) " + L.AGO_NOW) and len(printed) == 1,
      "nameplates still in view keep them on the list (and say it again after so long)")
G.Fire("SHARD_TRANSFER")
ns.UpdateTracker()
check(near_text() is None, "Forever moves you to another layer: the list empties")
printed.clear()
S.epoch = S.epoch + 100
G.Fire("NAME_PLATE_UNIT_ADDED", "nameplate1")
check(len(printed) == 1, "and seeing them on the new one says so at once")
out = slash(word("layer", "capa"))
check(out == [L.PREFIX + L.LAYER_CLEARED] and ns.NearbyNoted()[1] is None, "/farmgod layer does it by hand")
S.plates = lua.table()
db.noteAlerts.near = False
G.Fire("NAME_PLATE_UNIT_ADDED", "nameplate1")
ns.UpdateTracker()
check(near_text() is None, "the list in the window can be turned off")
db.noteAlerts.near = True

# The note in their tooltip
G.TOOLTIP = lua.table()
S.tipUnit = "nameplate1"
G.TIP_POST(G.GameTooltip, lua.table())
check(list(G.TOOLTIP.values()) == [G.string.format(L.NOTE_TIP, "Bot")], "in the tooltip of a noted player")
G.TOOLTIP = lua.table()
S.tipUnit = "nameplate4"
G.TIP_POST(G.GameTooltip, lua.table())
check(list(G.TOOLTIP.values()) == [], "nothing for one without a note")

# Their right-click menu
root = G.MenuRoot()
G.MENUS["MENU_UNIT_TARGET"](None, root, lua.table(unit="target"))
check(len(list(root.buttons.values())) == 1 and root.buttons[1].text == L.NOTE_MENU_EDIT, "your target's menu: change the note")
root = G.MenuRoot()
G.MENUS["MENU_UNIT_FRIEND"](None, root, lua.table(name="Bulma Brief"))
check(root.buttons[1].text == L.NOTE_MENU_ADD, "a name in the chat: add one")
G.POPUP = None
root.buttons[1].fn()
check(G.POPUP == "FARMGOD_NOTE" and G.POPUP_DATA == "Bulma Brief", "a box to write it")
dialog = G.StaticPopupDialogs.FARMGOD_NOTE
popup = G.CreateFrame("Frame")
box = G.CreateFrame("EditBox", None, popup)
popup.GetEditBox = lambda self: box
dialog.OnShow(popup, "Bulma Brief")
check(box.text == L.NOTE_DEFAULT, "it starts as Farmer")
box.SetText(box, "Farmer pesada")
dialog.OnAccept(popup, "Bulma Brief")
check(notes["bulma brief"].note == "Farmer pesada", "accepted: noted")
G.POPUP = "FARMGOD_NOTE"
box.SetText(box, "")
dialog.EditBoxOnEnterPressed(box, "Bulma Brief")
check(notes["bulma brief"] is None and G.POPUP is None, "emptied with Enter: taken off, and the box closes")
ns.SetNote("Bulma Brief", "Farmer")
popup.data = "Bulma Brief"
box.SetText(box, "")
dialog.EditBoxOnEnterPressed(box)
check(notes["bulma brief"] is None, "an older client, with the player only on the box's parent: the same")
root = G.MenuRoot()
player("party1", "Me", "Myself", me=True)
G.MENUS["MENU_UNIT_PARTY"](None, root, lua.table(unit="party1"))
check(len(list(root.buttons.values())) == 0, "not in your own menu")

# Slash: the box, taking it off, the list
G.POPUP = None
slash(nw)
check(G.POPUP == "FARMGOD_NOTE" and G.POPUP_DATA == "Yamcha Farmson", "/farmgod note alone with a target: the box")
out = slash(f"{nw} " + word("remove", "quitar"))
check(notes["yamcha farmson"] is None and out == [L.PREFIX + G.string.format(L.NOTE_REMOVED, "Yamcha Farmson")], "and taking it off")
S.units.target = None
out = slash(nw)
check(out[0] == L.PREFIX + L.NOTES_TITLE and len(out) == 3, f"alone with nobody targeted: the list: {out}")

# In the options
ns.ToggleOptions("notes")
ncontrols = {c.setting: c for c in page["notes"].controls.values()}
ned = ncontrols["note editor"]
nlist = ncontrols["notes"]
lines = [ln for ln in nlist.lines.values() if ln.shown]
check([ln.who.text for ln in lines] == ["|cffc69b6dVegeta Botson|r", "|cffc69b6dKrillin Bald|r"], f"the notes page, the last seen first: {[ln.who.text for ln in lines]}")
check(lines[0].seen.text == G.string.format(L.SEEN_AGO, L.AGO_NOW, "Elwynn Forest"), f"when and where: {lines[0].seen.text}")
ned.name.SetText(ned.name, "Piccolo Green")
ned.note.SetText(ned.note, "")
printed.clear()
ned.add.scripts.OnClick(ned.add)
check(printed == [L.PREFIX + L.NOTE_NEED_TEXT] and notes["piccolo green"] is None, "no note written: it asks for one")
ned.note.SetText(ned.note, "Farmer")
ned.note.scripts.OnEnterPressed(ned.note)
check(notes["piccolo green"].note == "Farmer" and ned.name.text == "", "written by name: noted")
check(len([ln for ln in nlist.lines.values() if ln.shown]) == 3, "and listed")
player("target", "Goku", "Son", "WARRIOR")
use_target = ncontrols[L.OPT_NOTE_TARGET]
use_target.scripts.OnClick(use_target)
check(ned.name.text == "Goku Son" and ned.note.focus, "your target's name filled in")
first = [ln for ln in nlist.lines.values() if ln.shown][0]
first.scripts.OnClick(first)
check(ned.name.text == "Vegeta Botson" and ned.note.text == "Bot", "click one: in the boxes to change it")
first.remove.scripts.OnClick(first.remove)
check(notes["vegeta botson"] is None and len([ln for ln in nlist.lines.values() if ln.shown]) == 2, "× takes it off")
mins = ncontrols[L.OPT_NOTE_MINUTES]
mins.scripts.OnValueChanged(mins, 10)
check(db.noteAlerts.minutes == 10, "how long before the same player is said again")
S.units.target = None
win.Hide(win)

# ---------------------------------------------------------------- The playing day: all the gold of the time you play
check(ns.Day() is not None and G.FarmGodCharDB.day.moneyStart == 1000000, "a day started at the login, with the gold you had")
ns.NewDay()
check(len(G.FarmGodCharDB.days) >= 1, "a new day: the one before goes to the list")
day = ns.Day()
start_played = ns.DayPlayed()


def money(delta):
    S.money = S.money + delta
    G.Fire("PLAYER_MONEY")


def kinds():
    return {k: (day.money[k].inc, day.money[k].out) for k in ns.MONEY_KINDS.values() if day.money[k].inc or day.money[k].out}


G.Fire("LOOT_OPENED", False, False)
money(10203)
G.Fire("LOOT_CLOSED")
G.Fire("MERCHANT_SHOW")
money(5000)  # greys sold
money(-2500)  # repairs
G.Fire("MERCHANT_CLOSED")
S.now = S.now + 10
G.Fire("QUEST_TURNED_IN", 123, 450, 3000)
money(3000)
S.now = S.now + 10
G.Fire("PLAYER_INTERACTION_MANAGER_FRAME_SHOW", 17)  # the mailbox, as Midnight says it
money(20000)
G.Fire("PLAYER_INTERACTION_MANAGER_FRAME_HIDE", 17)
S.now = S.now + 10
G.Fire("TAXIMAP_OPENED")
G.Fire("TAXIMAP_CLOSED")
S.now = S.now + 1
money(-200)  # the flight is paid just after the map closes
S.now = S.now + 10
money(7)
check(kinds() == {"loot": (10203, 0), "vendor": (5000, 2500), "quest": (3000, 0), "mail": (20000, 0), "taxi": (0, 200), "other": (7, 0)},
      f"each change of gold by the window it moved in: {kinds()}")
check(ns.DayNet() == 10203 + 5000 - 2500 + 3000 + 20000 - 200 + 7 and day.quests == 1, "gold made: what you have against the start")
if ns.SessionState() != "idle":
    slash(word("stop", "terminar"))
db.session.autoStart = False
loot(2770, 4)
G.Fire("PARTY_KILL", G.SECRET, G.SECRET)
check(cur() is None and day["items"][2770] == 4 and day.kills == 1, "loot and kills count for the day, with no session")
db.session.autoStart = True
S.xp, S.xpMax, S.level = S.xp + 100, S.xpMax, S.level
G.Fire("PLAYER_XP_UPDATE", "player")
check(day.xp == 100, "and XP")
S.now = S.now + 3600
check(abs(ns.DayPlayed() - start_played - 3641) < 1e-6, f"time played: {ns.DayPlayed() - start_played}")

# In the chat and in its tab
out = slash(word("day", "jornada"))
net = ns.DayNet()
check(len(out) == 1 and ("+" + M(net)) in out[0] and M(ns.DayLootWorth().total) in out[0], f"/farmgod day: {out}")
ns.ToggleOptions("day")
dcontrols = {c.setting: c for c in page["day"].controls.values()}
report = dcontrols["day report"]
rows_shown = [r.spec for r in report.rows.values() if r.shown]
lefts = {r.left: r.right for r in rows_shown}
check(lefts.get(L.DAY_NET) == "+" + M(net), f"the tab: gold made, {lefts.get(L.DAY_NET)}")
check(lefts.get(L.MONEY_IN.mail) == "+" + M(20000) and lefts.get(G.string.format(L.MONEY_QUESTS, 1)) == "+" + M(3000),
      "where it came from: mail, quests (with how many)")
check(lefts.get(L.MONEY_OUT.vendor) == "-" + M(2500) and lefts.get(L.MONEY_OUT.taxi) == "-" + M(200), "where it went: repairs, flights")
check(lefts.get(L.DAY_LOOT) == M(ns.DayLootWorth().total), "the loot at today's prices, apart")
check(any(r.left == L.SEC_DAYS for r in rows_shown) and any(r.tip is not None and r.kind == "line" and "·" in r.left for r in rows_shown),
      "and the days before, below")
past = [r for r in report.rows.values() if r.shown and r.spec.tip is not None and r.spec.left.count("·") == 1 and r.spec.kind == "line"]
past[0].scripts.OnEnter(past[0])
check(any(t.startswith(L.DAY_NET) for t in G.TOOLTIP.values()), "hover a past day: its gold")

# A new day by hand
new_day = dcontrols[L.OPT_NEW_DAY]
G.POPUP = None
new_day.scripts.OnClick(new_day)
check(G.POPUP == "FARMGOD_NEW_DAY", "starting another asks first")
G.StaticPopupDialogs.FARMGOD_NEW_DAY.OnAccept()
check(G.Same(G.FarmGodCharDB.days[1], day) and ns.DayNet(day) == net and ns.DayNet() == 0, "the day kept with its gold; the new one from zero")
win.Hide(win)

# Away a while: the same day, without the time away; away for hours: another
day = ns.Day()
G.Fire("PLAYER_LOGOUT")
played = ns.DayPlayed()
S.epoch, S.now = S.epoch + 3600, S.now + 3600
S.money = S.money + 50  # moved while the addon wasn't looking
G.Fire("PLAYER_LOGIN")
check(G.Same(ns.Day(), day) and ns.DayPlayed() == played and day.money.other.inc == 50,
      "back after an hour: the same day, the hour away not played")
G.Fire("PLAYER_LOGOUT")
S.epoch, S.now = S.epoch + 4 * 3600, S.now + 4 * 3600
G.Fire("PLAYER_LOGIN")
check(not G.Same(ns.Day(), day) and G.Same(G.FarmGodCharDB.days[1], day), "back after 4 hours: a new day")
db.day.gapHours = 6
check(db.day.gapHours == 6, "how many hours away end a day is yours to set")
db.day.gapHours = 3
button_tip = G.NAMED["FarmGodMinimapButton"]
button_tip.scripts.OnEnter(button_tip)
check(any(t.startswith(L.TIP_DAY) for t in G.TOOLTIP.values()), "the minimap button says the day too")

# ---------------------------------------------------------------- Reputation
slash(word("start", "empezar"))
s = cur()
# A loading screen: the game fills the factions in over a few moments; none of it is a gain
G.Fire("PLAYER_ENTERING_WORLD")
S.factions[47] = lua.table_from({"name": "Ironforge", "currentStanding": 0, "reaction": 5,
                                  "currentReactionThreshold": 3000, "nextReactionThreshold": 9000})
G.Fire("UPDATE_FACTION")
S.factions[47].currentStanding = 3100
G.Fire("UPDATE_FACTION")
check(s.rep is None and ns.Day().rep is None, "while the game loads the factions: nothing counts")
G.RunTimers()  # 5 seconds later: where each faction stands
G.Fire("UPDATE_FACTION")
check(s.rep is None, "settled: Ironforge's 3,100 is where it stands, not a gain")
S.factions[529].currentStanding = 3750  # Argent Dawn, +250
G.Fire("UPDATE_FACTION")
check(s.rep[529] == 250 and s.repNames[529] == "Argent Dawn", "250 with the Argent Dawn: in the session")
check(ns.Day().rep[529] == 250, "and in the day")
S.factions[576].currentStanding = 25  # Timbermaw from nothing: a kill's worth
S.factions[270].currentStanding = 6000  # Zandalar from nothing to 6,000: the game filling it in
G.Fire("UPDATE_FACTION")
check(s.rep[576] == 25 and (s.rep[270] is None), "a small gain from nothing counts; a jump from nothing doesn't")
S.factions[529].currentStanding = 3700
G.Fire("UPDATE_FACTION")
check(s.rep[529] == 200, "a loss comes off")
S.factions[529].currentStanding = 3750
G.Fire("UPDATE_FACTION")
slash(word("pause", "pausa"))
S.factions[529].currentStanding = 3800
G.Fire("UPDATE_FACTION")
check(s.rep[529] == 250 and ns.Day().rep[529] == 300, "paused: the day counts it, the session doesn't")
slash(word("start", "empezar"))
S.now = S.now + 1800
ns.UpdateTracker()
rep_rows = [f for f in G.FRAMES.values() if f.rep is not None and f.shown]
check([(r["name"].text, r.value.text) for r in rep_rows] == [
    ("Argent Dawn", "+250  ·  " + ns.Short(250 * 3600 / ns.Elapsed()) + "/h"), ("Timbermaw Hold", "+25  ·  " + ns.Short(25 * 3600 / ns.Elapsed()) + "/h")],
      f"the window: each faction, the gain and an hour, the most first: {[(r['name'].text, r.value.text) for r in rep_rows]}")
check(tuple(rep_rows[0]["name"].color.values()) == (0, 0.6, 0.1), "in the colour of its standing")
check(abs(rep_rows[0].fill.width - (db.tracker.width - 16) * 800 / 6000) < 1e-6, "its bar: how far into Friendly")
rep_rows[0].scripts.OnEnter(rep_rows[0])
tip = list(G.TOOLTIP.values())
check(f"Friendly | 800 / 6,000" in tip and any(t.startswith(G.string.format(L.REP_ETA, "5,200", "Honored", "")[:10]) for t in tip),
      f"hover: where you are in Friendly and how long to Honored: {tip}")
db.tracker.collapsed = True
ns.UpdateTracker()
check(not any(f.rep is not None and f.shown for f in G.FRAMES.values()), "folded: not there")
db.tracker.collapsed = False
db.tracker.rep = False
ns.UpdateTracker()
check(not any(f.rep is not None and f.shown for f in G.FRAMES.values()), "and it can be turned off")
db.tracker.rep = True
ns.ToggleOptions("day")
report = {c.setting: c for c in page["day"].controls.values()}["day report"]
specs = [r.spec for r in report.rows.values() if r.shown]
check(any(r.left == L.DAY_REP for r in specs) and any(r.left == "Argent Dawn" and r.right.startswith("+300") for r in specs),
      "the day lists it too")
win.Hide(win)
ended = cur()
slash(word("stop", "terminar"))
ns.ToggleOptions("history")
hist = [c for c in page["history"].controls.values() if c.setting == "history"][0]
line = [ln for ln in hist.lines.values() if ln.shown and G.Same(ln.session, ended)][0]
line.scripts.OnEnter(line)
check("Argent Dawn | +250" in list(G.TOOLTIP.values()), "and a past session's tooltip")
win.Hide(win)


# ---------------------------------------------------------------- Crafting cost in item tooltips
check(len(list(ns.RECIPES.keys())) > 1900, f"the recipes come with FarmGod: {len(list(ns.RECIPES.keys()))} items")
bad = []
for item, recipes in ns.RECIPES.items():
    for r in recipes.values():
        v = list(r.values())
        if len(v) < 5 or (len(v) - 3) % 2 or L.PROFESSION[v[0]] is None or any(x <= 0 for x in v[2:]):
            bad.append(item)
check(bad == [], f"each one: a profession, its skill, how many it makes, materials with their counts: {bad[:5]}")
check(list(ns.RECIPES[2841][1].values()) == [7, 65, 2, 2840, 1, 3576, 1], "Smelt Bronze: a Copper Bar and a Tin Bar make 2 Bronze Bars (Wowhead Forever says the same)")
check(list(ns.RECIPES[246948][1].values()) == [4, 250, 1, 3819, 4, 8846, 2, 3372, 1], "Distilled Firewater, a Forever recipe: 4 Wintersbite, 2 Gromsblood, a Leaded Vial")
check(list(ns.RECIPES[8170][1].values()) == [3, 250, 1, 4304, 6], "Rugged Leather: 6 Thick Leather in Forever")
# Black Dragonscale Helm (Yelmo de escamas de dragón negro), new in Forever: the user's example. Wowhead
# Forever, spell 1254968: 20 Rugged Leather, 40 Black Dragonscale, 12 Enchanted Leather, 4 Cured Rugged
# Hide, 10 Pristine Scale, 2 Rune Thread, 20 Fel Leather
check(list(ns.RECIPES[252605][1].values()) == [3, 300, 1, 8170, 20, 15416, 40, 12810, 12, 15407, 4, 249429, 10, 14341, 2, 248825, 20],
      "Black Dragonscale Helm: Leatherworking 300, its seven materials as Wowhead Forever lists them")
fmt = G.string.format
NO_PRICE = L.TAG_NO_PRICE


def tip(item=None, tooltip=None, shift=False, link=None):
    G.TOOLTIP = lua.table()
    S.shift, S.tipLink = shift, link
    data = lua.table_from({"id": item}) if item else lua.table()
    G.ITEM_TIP_POST(tooltip or G.GameTooltip, data)
    S.shift = False
    return list(G.TOOLTIP.values())


t = tip(2841)
check(t[1:] == [f"{L.CRAFT_COST} | {M(85)}", fmt(L.CRAFT_VS_AH, M(100)) + " | " + fmt(L.CRAFT_CHEAPER, M(15)),
                f"{L.CRAFT_RECIPE} | {L.PROFESSION[7]} 65  ·  " + fmt(L.CRAFT_MAKES, 2), L.CRAFT_SHIFT],
      f"Bronze Bar: 50c + 1s 20c for 2, 85c each, 15c cheaper than its 1s at auction; Mining 65: {t}")
t = tip(2841, shift=True)
check(t[4:] == ["  Copper Bar | 1 × " + M(50), "  Tin Bar | 1 × " + M(120), fmt(L.CRAFT_PER_UNIT, 2)],
      f"with Shift: each material, how many × its price, and that the cost is for one: {t[4:]}")
G.AH[2841] = 60
t = tip(2841)
check(t[2] == fmt(L.CRAFT_VS_AH, M(60)) + " | " + fmt(L.CRAFT_DEARER, M(25)), f"sold for 60c: 25c dearer to craft: {t[2]}")
G.AH[2841] = 100
t = tip(246948, shift=True)
check(t[1] == f"{L.CRAFT_COST} | {M(460)}" and t[2] == fmt(L.CRAFT_VS_AH, M(1000)) + " | " + fmt(L.CRAFT_CHEAPER, M(540))
      and t[3] == f"{L.CRAFT_RECIPE} | {L.PROFESSION[4]} 250",
      f"Distilled Firewater: 4 × 30c + 2 × 1s 50c + a 40c vial from a vendor = 4s 60c: {t[:4]}")
check("  Leaded Vial | 1 × " + M(40) in t, "the vial at what the merchant Auctionator saw charges")
t = tip(2302)
check(t[1] == f"{L.CRAFT_COST} | {M(190)}" and t[2] == f"{L.CRAFT_RECIPE} | {L.PROFESSION[3]} 1",
      f"Handstitched Leather Boots: 2 Light Leather at TSM's 90c, thread at TSM's vendor price 10c; nothing at auction to compare: {t[:3]}")
t = tip(4234, shift=True)
check(t[1] == f"{L.CRAFT_COST} | {NO_PRICE}" and "  Medium Leather | 5 × " + NO_PRICE in t
      and not any(x.startswith(L.CRAFT_VS_AH.split("%s")[0]) for x in t),
      f"Heavy Leather, with Medium Leather unpriced: no price, rather than a wrong total: {t}")
t = tip(118, shift=True)
check(t[1] == f"{L.CRAFT_COST} | {M(54)}" and t[2] == f"{L.CRAFT_RECIPE} | {L.PROFESSION[1]} 1"
      and fmt(L.CRAFT_CHEAPEST, 2) in t, f"two recipes, one without a price for Silverleaf: the one with every price: {t}")
G.AH[765] = 5
t = tip(118)
check(t[1] == f"{L.CRAFT_COST} | {M(49)}" and t[2] == f"{L.CRAFT_RECIPE} | {L.PROFESSION[4]} 1",
      f"Silverleaf at 5c: the alchemy recipe is cheaper now: {t[:3]}")
G.AH[765] = None
for item, price in ((8170, 300), (15416, 200), (12810, 500), (15407, 1000), (249429, 150), (14341, 50), (248825, 400)):
    G.AH[item] = price
t = tip(252605)
helm = 20 * 300 + 40 * 200 + 12 * 500 + 4 * 1000 + 10 * 150 + 2 * 50 + 20 * 400
check(t[1] == f"{L.CRAFT_COST} | {M(helm)}" and t[2] == f"{L.CRAFT_RECIPE} | {L.PROFESSION[3]} 300",
      f"Black Dragonscale Helm's tooltip: its crafting cost, Leatherworking 300: {t[:3]}")
for item in (8170, 15416, 12810, 15407, 249429, 14341, 248825):
    G.AH[item] = None
check(tip(2770) == [], "Copper Ore isn't crafted: nothing added")
check(len(tip(2841, G.ItemRefTooltip)) == 5 and tip(2841, G.OtherTooltip) == [], "a clicked link's tooltip too; not another addon's")
check(tip(link=G.Link(2841))[1] == f"{L.CRAFT_COST} | {M(85)}", "the item read from the tooltip when the game doesn't hand it over")
G.REFRESHED = 0
G.Fire("MODIFIER_STATE_CHANGED", "LSHIFT", 1)
G.Fire("MODIFIER_STATE_CHANGED", "LCTRL", 1)
check(G.REFRESHED == 2, "Shift pressed: the tooltips redraw, with the materials")
win, pages = ns.OptionsWindow()
page = {p.key: p for p in pages.values()}
ns.ShowOptionsPage("prices")
craft = {c.setting: c for c in page["prices"].controls.values()}[L.OPT_CRAFT]
check(craft.checked and db.craft.enabled, "on to begin with, in the Prices tab")
craft.checked = False
craft.scripts.OnClick(craft)
check(not db.craft.enabled and tip(2841) == [], "turned off: no crafting cost")
craft.checked = True
craft.scripts.OnClick(craft)
win.Hide(win)


# ---------------------------------------------------------------- Gathering: Find Herbs and Find Minerals by turns
S.tracks = lua.eval("""{ { name = "Find Herbs", spellID = 2383, active = false, gather = true },
  { name = "Track Beasts", spellID = 1494, active = false }, { name = "Find Minerals", spellID = 2580, active = false, gather = true } }""")
herbs, ore = S.tracks[1], S.tracks[3]
S.speed = 7
G.SWAPS = 0
check(not db.gather.swap, "alternating the trackings is off to begin with")
ns.TrackSwapTick()
check(G.SWAPS == 0, "off: it changes nothing")
out = slash(word("swap", "alternar"))
check(db.gather.swap and out == [L.PREFIX + L.SWAP_ON], "/farmgod swap turns it on")
S.now = S.now + 10
ns.TrackSwapTick()
check(herbs.active and not ore.active, "both off: Find Herbs first")
S.now = S.now + 1
ns.TrackSwapTick()
check(G.SWAPS == 1, "a second later: nothing (each change costs a global cooldown)")
S.now = S.now + 2
ns.TrackSwapTick()
check(ore.active and not herbs.active, "3 seconds on: Find Minerals, and Forever put herbs off")
S.now = S.now + 3
ns.TrackSwapTick()
check(herbs.active and not ore.active and G.SWAPS == 3, "and back to herbs")


def still(what, setup, undo):
    setup()
    S.now = S.now + 10
    before = G.SWAPS
    ns.TrackSwapTick()
    check(G.SWAPS == before, f"{what}: no change")
    undo()


still("standing still", lambda: setattr(S, "speed", 0), lambda: setattr(S, "speed", 7))
still("in a fight", lambda: setattr(S, "combat", True), lambda: setattr(S, "combat", False))
still("casting (gathering a node)", lambda: setattr(S, "casting", "Mining"), lambda: setattr(S, "casting", None))
still("in a dungeon", lambda: setattr(S, "instance", True), lambda: setattr(S, "instance", False))
still("on a flight", lambda: setattr(S, "taxi", True), lambda: setattr(S, "taxi", False))
still("dead", lambda: setattr(S, "dead", True), lambda: setattr(S, "dead", False))
still("looting", lambda: G.Fire("LOOT_OPENED", False, False), lambda: G.Fire("LOOT_CLOSED"))
if ns.SessionState() != "idle":
    slash(word("stop", "terminar"))  # the loot window started a session
db.gather.mounted = True
still("on foot with 'only mounted'", lambda: None, lambda: setattr(S, "mounted", True))
S.now = S.now + 10
ns.TrackSwapTick()
check(ore.active, "mounted: it goes on")
db.gather.mounted, S.mounted = False, False
db.gather.moving, S.speed = False, 0
S.now = S.now + 10
ns.TrackSwapTick()
check(herbs.active, "'only moving' off: standing still too")
db.gather.moving, S.speed = True, 7
# Forever might let both stay on
S.exclusive = False
S.now = S.now + 10
ns.TrackSwapTick()
check(herbs.active and ore.active, "if Forever lets both stay on: both on")
S.now = S.now + 10
before = G.SWAPS
ns.TrackSwapTick()
check(G.SWAPS == before and ns.trackSwap.together, "and it stops alternating")
S.exclusive = True
S.tracks = lua.eval("""{ { name = "Find Herbs", spellID = 2383, active = false, gather = true } }""")
S.now = S.now + 10
before = G.SWAPS
ns.TrackSwapTick()
check(G.SWAPS == before, "herbalism alone: nothing to alternate")
S.tracks = lua.eval("""{ { name = "Find Herbs", spellID = 2383, active = true, gather = true },
  { name = "Find Minerals", spellID = 2580, active = false, gather = true } }""")
ns.trackSwap.together = None
out = slash(word("swap", "alternar"))
check(not db.gather.swap and out == [L.PREFIX + L.SWAP_OFF], "and /farmgod swap again turns it off")

# ---------------------------------------------------------------- Gathering: the reminder when neither is on
remind = G.NAMED["FarmGodGatherRemind"]


def click_remind():
    if remind.attrs["type"] == "spell":
        for i, t in S.tracks.items():
            if t.name == remind.attrs["spell"]:
                lua.globals().C_Minimap.SetTracking(i, True)
    post = remind.scripts["PostClick"]
    if post:
        post(remind)
    lua.execute("RunTimers()")


S.tracks = lua.eval("""{ { name = "Find Herbs", spellID = 2383, active = false, gather = true },
  { name = "Track Beasts", spellID = 1494, active = false }, { name = "Find Minerals", spellID = 2580, active = false, gather = true } }""")
herbs, beasts, ore = S.tracks[1], S.tracks[2], S.tracks[3]
check(db.gather.remind and G.FarmGod_ShowsGather(), "the reminder is on to begin with, and tells the class addons so")
# A mage with MageGod on: MageGod shows it in its row, FarmGod leaves it to it
S.units["player"] = lua.eval('{ "Me", nil, "MAGE" }')
S.addons = lua.eval('{ HunterGod = true }')
check(G.FarmGod_ShowsGather(), "another class's addon loaded (HunterGod on a mage): FarmGod still shows it")
S.addons = lua.eval('{ MageGod = true }')
ns.UpdateGatherRemind()
check(not G.FarmGod_ShowsGather() and not remind.shown, "MageGod on a mage: FarmGod leaves the reminder to MageGod's row")
G.SlashCmdList.FARMGOD("tracking")
S.addons = None
S.units["player"] = None
db.gather.last = None
ns.UpdateGatherRemind()
check(remind.shown and remind.entry.key == "herbs", "neither on, out in the world: the button, with Find Herbs")
check(remind.attrs["type"] == "spell" and remind.attrs["spell"] == "Find Herbs", "the button casts Find Herbs")
click_remind()
check(herbs.active and not remind.shown, "a click puts it on, and the button goes")
G.Fire("MINIMAP_UPDATE_TRACKING")
S.tracks[3].active = True
S.tracks[1].active = False
G.Fire("MINIMAP_UPDATE_TRACKING")
check(db.gather.last == "minerals" and not remind.shown, "Find Minerals on: no button, and it's noted")
ore.active = False
ns.UpdateGatherRemind()
check(remind.shown and remind.entry.key == "minerals", "off again: the button brings back the one you had last")


def quiet(what, setup, undo):
    setup()
    ns.UpdateGatherRemind()
    check(not remind.shown, f"{what}: no button")
    undo()
    ns.UpdateGatherRemind()


quiet("in a fight", lambda: (setattr(S, "combat", True), G.Fire("PLAYER_REGEN_DISABLED")), lambda: setattr(S, "combat", False))
quiet("in a dungeon", lambda: setattr(S, "instance", True), lambda: setattr(S, "instance", False))
quiet("on a flight", lambda: setattr(S, "taxi", True), lambda: setattr(S, "taxi", False))
quiet("dead", lambda: setattr(S, "dead", True), lambda: setattr(S, "dead", False))
quiet("alternating them", lambda: setattr(db.gather, "swap", True), lambda: setattr(db.gather, "swap", False))
quiet("another tracking on (Track Beasts)", lambda: setattr(beasts, "active", True), lambda: setattr(beasts, "active", False))
# The town entries of the list (flight master, mailbox...) come on by default: they don't count
S.tracks[4] = lua.eval("{ name = \"Flight Master\", active = true }")
S.tracks[5] = lua.eval("{ name = \"Mailbox\", active = true, spellID = 0, type = \"other\" }")
ns.UpdateGatherRemind()
check(remind.shown, "a town entry on (flight master, mailbox): the button all the same")
S.tracks[5] = None
S.tracks[4] = None
ns.UpdateGatherRemind()
check(remind.shown, "and back once none of that holds")
db.gather.remind = False
ns.UpdateGatherRemind()
check(not remind.shown and not G.FarmGod_ShowsGather(), "turned off: no button, and the class addons show theirs")
db.gather.remind = True
S.tracks = lua.eval("{ { name = \"Track Beasts\", spellID = 1494, active = false } }")
ns.UpdateGatherRemind()
check(not remind.shown, "no herbalism or mining: nothing to remind")
# Known but missing from the minimap's list (1.5.0 never showed then): by the spell, as the class addons
lua.execute("IsPlayerSpell = function(id) return id == 2383 end")
ns.UpdateGatherRemind()
check(remind.shown and remind.attrs["spell"] == "Find Herbs", "Find Herbs known but not in the list: the button all the same, casting it")
lua.execute("IsPlayerSpell = nil")
G.SlashCmdList.FARMGOD("tracking")
ns.UpdateGatherRemind()
# As the tests after this one expect: herbs on, minerals off
S.tracks = lua.eval("""{ { name = "Find Herbs", spellID = 2383, active = true, gather = true },
  { name = "Find Minerals", spellID = 2580, active = false, gather = true } }""")
ns.UpdateGatherRemind()

# ---------------------------------------------------------------- The gathering HUD
hudf = G.NAMED["FarmGodHud"]
mm, cluster = G.Minimap, G.MinimapCluster
mm.SetPoint(mm, "TOPRIGHT", cluster, "TOPRIGHT", -10, -20)
mm.width, mm.height, mm.scale, mm.alpha, mm.strata, mm.mouse, mm.wheel = 140, 140, 1.1, 1, "LOW", True, True
libicon = G.CreateFrame("Button", "LibDBIcon10_SomeAddon", mm)
pin = G.CreateFrame("Button", "GatherMatePin1", mm)
check(G.BINDING_NAME_FARMGOD_HUD == L.BIND_HUD and G.BINDING_NAME_FARMGOD_SWAP == L.BIND_SWAP and G.FarmGod_ToggleHud is not None,
      "its key bindings, named in the game's Key Bindings window")
slash("hud")
check(hudf.shown and G.Same(mm.parent, hudf) and mm.point[1] == "CENTER" and mm.width == 800 and mm.height == 800,
      f"/farmgod hud: the minimap in the middle, 80% of the screen's height: {mm.width}")
check(mm.mask.endswith("hud_hidden") and abs(mm.alpha - 0.9) < 1e-9 and mm.scale == 1 and mm.strata == "BACKGROUND"
      and not mm.mouse and not mm.wheel, "the map under the nodes hidden, the nodes at 90%, no mouse on it")
check(not libicon.shown and pin.shown and not cluster.shown, "the addons' minimap buttons and the corner hidden; GatherMate2's nodes not")
compass = [t for t in G.TEXTS.values() if t.text in (L.COMPASS.N, L.COMPASS.E, L.COMPASS.S, L.COMPASS.W) and t.shown]
check(len(compass) == 4, "N, E, S, W around it")
ns.ShowOptionsPage("gather") if ns.OptionsWindow()[0] is not None else None
win, pages = ns.OptionsWindow()
page = {pp.key: pp for pp in pages.values()}
ns.ShowOptionsPage("gather")
gcontrols = {c.setting: c for c in page["gather"].controls.values()}
size = gcontrols[L.OPT_HUD_SIZE]
size.scripts.OnValueChanged(size, 60)
check(mm.width == 600, "a smaller size, there and then")
bg = gcontrols[L.OPT_HUD_BACKGROUND]
bg.scripts.OnClick(bg)
check(db.hud.background == "faint" and mm.mask.endswith("hud_faint"), "the map faint")
bg.scripts.OnClick(bg)
check(mm.mask.endswith("hud_round"), "or whole")
toggle = gcontrols[L.OPT_HUD]
check(toggle.word.text == L.HIDE, "the options say it's open")
toggle.scripts.OnClick(toggle)
check(not hudf.shown and G.Same(mm.parent, cluster) and mm.point[1] == "TOPRIGHT" and G.Same(mm.point[2], cluster)
      and mm.point[3] == "TOPRIGHT" and mm.point[4] == -10 and mm.point[5] == -20,
      "closed: the minimap back in its corner")
check(mm.width == 140 and mm.scale == 1.1 and mm.alpha == 1 and mm.strata == "LOW" and mm.mouse and mm.wheel
      and mm.mask == "Interface\\Masks\\CircleMaskScalable", "as it was: size, scale, alpha, layer, mouse and its round mask")
check(libicon.shown and cluster.shown and toggle.word.text == L.SHOW, "its buttons and corner back")
status = [c for c in page["gather"].controls.values() if c.setting == "status"][0]
status.Refresh()
check("Find Herbs" in status.text.text and L.ON in status.text.text, f"the trackings as they are: {status.text.text}")
db.hud.background, db.hud.size = "hidden", 80
db.hud.combatClose = True
ns.ToggleHud(True)
G.Fire("PLAYER_REGEN_DISABLED")
check(not hudf.shown, "with 'close it in a fight': a fight closes it")
db.hud.combatClose = False
ns.ToggleHud(True)
G.Fire("PLAYER_LOGOUT")
check(not hudf.shown and G.Same(mm.parent, cluster), "logging out puts the minimap back before the game saves it")
button = G.NAMED["FarmGodMinimapButton"]
button.scripts.OnClick(button, "MiddleButton")
check(hudf.shown, "a middle click on the minimap button opens it")
G.FarmGod_ToggleHud()
check(not hudf.shown, "and its key closes it")
win.Hide(win)


# ---------------------------------------------------------------- Gathering: what you near lights up
CV = ["SoftTargetInteract", "SoftTargetInteractRange", "SoftTargetInteractArc", "SoftTargetInteractOnlyInRange",
      "SoftTargetInteractRangeIsHard", "SoftTargetNameplateInteract", "SoftTargetIconGameObject", "nameplateGameObjectMaxDistance"]
MINE = dict(zip(CV, ["1", "10", "0", "1", "1", "0", "0", "30"]))
S.cvars = lua.table_from({**MINE, "rotateMinimap": "0"})
glowf = G.NAMED["FarmGodGlow"]
gdb = db.glow


def cvars():
    return {k: S.cvars[k] for k in CV}


def soft(name, cursor=None, guid="GameObject-0-1-2-3-1731-1", object=True, quest=False, **more):
    S.units["softinteract"] = lua.table_from([name]) if name else None
    S.soft = lua.table_from({"guid": guid, "object": object, "quest": quest, **({"cursor": cursor} if cursor else {}), **more})
    G.Fire("PLAYER_SOFT_INTERACT_CHANGED", None, guid)


def glowf_texs(name):
    return [t for t in G.TEXTS.values() if isinstance(t.tex, str) and t.tex.endswith(name)]


def glowf_tex(name):
    return glowf_texs(name)[0]


def glow_alpha(name):
    # each light is drawn twice, added and laid as a tint: what it gives is the two together
    return sum(G.rawget(t, "alpha") or 0 for t in glowf_texs(name))


def colour():
    return tuple(round(x, 2) for x in glowf_tex("glow_halo").color.values())


S.softPlate = G.CreateFrame("Frame", "NamePlate7")
check(gdb.enabled, "on from the start")
out = slash(word("glow", "brillo"))
check(not gdb.enabled and out == [L.PREFIX + L.GLOW_OFF] and cvars() == MINE and db.glowSaved is None and not glowf.shown,
      "/farmgod glow turns it off: the game's settings untouched")
out = slash(word("glow", "brillo"))
check(gdb.enabled and out == [L.PREFIX + L.GLOW_ON], "/farmgod glow turns it on")
check(dict(db.glowSaved.items()) == MINE, "your settings kept")
check(cvars() == dict(zip(CV, ["3", "15", "2", "0", "0", "1", "1", "30"])),
      f"the game looks for something to use all around, up to 15 m, and gives objects a nameplate: {cvars()}")
check(not glowf.shown and ns.GlowStatus() == L.GLOW_WAITING, "nothing near: nothing lit")
S.cvars.SoftTargetIconGameObject = "0"
ns.GlowEvaluate()
check(S.cvars.SoftTargetIconGameObject == "1", "the game put objects' icons off after a loading screen: on again")
soft("Copper Vein", "Mine")
check(glowf.shown and G.Same(glowf.point[2], S.softPlate) and glowf.point[1] == "CENTER" and glowf.point[5] == 0,
      "a copper vein near: the light on its nameplate")
check(colour() == (1, 0.55, 0.15) and ns.glowNow.kind == "ore", "orange, for a vein")
check(ns.GlowStatus() == G.string.format(L.GLOW_NOW, "Copper Vein", L.GLOW_KIND.ore), ns.GlowStatus())
gdb.sound = True
G.SOUNDKIT_PLAYED = lua.table()
soft("Peacebloom", "GatherHerbs", guid="GameObject-0-1-2-3-1617-2")
check(colour() == (0.3, 1, 0.35) and list(G.SOUNDKIT_PLAYED.values()) == [3175], "a herb: green, and a ping when it's new")
ns.GlowEvaluate()
check(list(G.SOUNDKIT_PLAYED.values()) == [3175], "no second ping for the same herb")
soft("Mithril Deposit", "UnableMine", guid="GameObject-0-1-2-3-2040-3")
check(glowf.shown and colour() == (0.55, 0.55, 0.55) and ns.glowNow.unable and list(G.SOUNDKIT_PLAYED.values()) == [3175],
      "a vein above your skill: grey, no ping")
check(ns.GlowStatus() == G.string.format(L.GLOW_NOW, "Mithril Deposit", G.string.format(L.GLOW_NEEDS, L.GLOW_KIND.ore, 175)), ns.GlowStatus())
gdb.unable = False
ns.GlowEvaluate()
check(not glowf.shown, "or not at all, if you'd rather")
gdb.unable, gdb.sound = True, False
for name in ("Battered Chest", "Cofre maltrecho", "Solid Chest"):
    soft(name, "Interact", guid="GameObject-0-1-2-3-2843-" + name)
    check(glowf.shown and ns.glowNow.kind == "chest" and colour() == (1, 0.82, 0.2), f"a chest by its name: {name}")
soft("Waterlogged Envelope", "Interact", guid="GameObject-0-1-2-3-9-4", quest=True)
check(glowf.shown and ns.glowNow.kind == "quest" and colour() == (0.35, 0.8, 1), "what a quest of yours wants: blue")
soft("Mailbox", "Interact", guid="GameObject-0-1-2-3-9-5")
check(glowf.shown and ns.glowNow.kind == "other" and colour() == (0.75, 0.45, 1),
      "anything else you can use (a mailbox, the object in the sand): lit by default, in violet")
gdb.other = False
ns.GlowEvaluate()
check(not glowf.shown, "unless you'd only have veins, herbs, chests and quest objects")
soft("Peacebloom", "GatherHerbs", guid="GameObject-0-1-2-3-1617-6")
gdb.herb = False
ns.GlowEvaluate()
check(not glowf.shown, "herbs off: herbs not lit")
gdb.herb = True
soft("Copper Vein", None, guid="Creature-0-1-2-3-99-7", object=False)
check(not glowf.shown, "a creature or a body: not lit")
check(S.cvars.SoftTargetNameplateInteract == "0", "nor given a nameplate: no health bar over the vendor or the body you'd loot")
S.soft = None
S.units["softinteract"] = None
G.Fire("PLAYER_SOFT_INTERACT_CHANGED")
check(S.cvars.SoftTargetNameplateInteract == "0" and ns.GlowStatus() == L.GLOW_WAITING, "it goes: the nameplate stays off")
soft("Copper Vein", "Mine")
check(S.cvars.SoftTargetNameplateInteract == "1" and glowf.shown and ns.glowNow.kind == "ore", "a vein: on again, and lit")
G.Fire("PLAYER_REGEN_DISABLED")  # the fight's lockdown starts after it
S.combat = True
check(S.cvars.SoftTargetNameplateInteract == "0", "a fight starts: off, as the bodies about you are loot soon")
soft("Peacebloom", "GatherHerbs", guid="GameObject-0-1-2-3-1617-10")
check(S.cvars.SoftTargetNameplateInteract == "0" and not glowf.shown and ns.GlowStatus() == L.GLOW_FIGHT,
      "it can't change in the fight: nothing lit, and the tab says why")
S.combat = False
G.Fire("PLAYER_REGEN_ENABLED")
check(S.cvars.SoftTargetNameplateInteract == "1" and glowf.shown and ns.glowNow.kind == "herb", "the fight over: the herb lit")
soft("Copper Vein", "Mine")
plate = S.softPlate
S.softPlate = None
ns.GlowEvaluate()
check(not glowf.shown, "no nameplate yet: nothing")
check(ns.GlowStatus() == G.string.format(L.GLOW_NO_PLATE, "Copper Vein"), "and the tab says the game gives it none")
plate4 = G.CreateFrame("Frame", "NamePlate4")
S.unitPlates = lua.table_from({"nameplate4": plate4})
S.objUnits = lua.table_from({"nameplate4": True})
before4 = S.units["nameplate4"]
S.units["nameplate4"] = lua.table_from(["Copper Vein"])
G.Fire("NAME_PLATE_UNIT_ADDED", "nameplate4")
check(glowf.shown and G.Same(glowf.point[2], plate4) and ns.glowNow.kind == "ore" and ns.glowNow.name == "Copper Vein",
      "its nameplate found among the ones on screen")
G.Fire("NAME_PLATE_UNIT_REMOVED", "nameplate4")
S.unitPlates, S.objUnits = None, None
S.units["nameplate4"] = before4
check(not glowf.shown, "and gone with it")
S.softPlate = plate
soft("Silverleaf", None, guid="GameObject-0-1-2-3-1618-8", atlas="Cursor_GatherHerbs_32")
check(glowf.shown and ns.glowNow.kind == "herb" and not ns.glowNow.unable, "the cursor as an atlas: a herb")
soft("Mithril Deposit", None, guid="GameObject-0-1-2-3-2040-9", path="Interface\\Cursor\\UnableMine.blp")
check(glowf.shown and ns.glowNow.kind == "ore" and ns.glowNow.unable, "the cursor as a path: a vein you can't mine yet")
S.softPlate = None
S.softPlate = plate
S.soft = None
G.Fire("PLAYER_SOFT_INTERACT_CHANGED")
check(not glowf.shown and ns.glowNow is None, "it leaves: the light goes")
soft("Copper Vein", "Mine")
win, pages = ns.OptionsWindow()
page = {pp.key: pp for pp in pages.values()}
ns.ShowOptionsPage("gather")
gcontrols = {c.setting: c for c in page["gather"].controls.values()}
S.combat = True
rng = gcontrols[L.OPT_GLOW_RANGE]
rng.scripts.OnValueChanged(rng, 8)
check(gdb.range == 8 and S.cvars.SoftTargetInteractRange == "15" and ns.GlowStatus() == L.GLOW_COMBAT,
      "in a fight the game's settings wait")
S.combat = False
G.Fire("PLAYER_REGEN_ENABLED")
check(S.cvars.SoftTargetInteractRange == "8", "and change when it ends")
arc = gcontrols[L.OPT_GLOW_ARC]
arc.scripts.OnClick(arc)
check(gdb.arc == 1 and S.cvars.SoftTargetInteractArc == "1", "only what's ahead of you")
height = gcontrols[L.OPT_GLOW_HEIGHT]
height.scripts.OnValueChanged(height, -40)
check(glowf.point[5] == -40, "lower down")
style = gcontrols[L.OPT_GLOW_STYLE]
for want in ("ring", "beam", "halo"):
    style.scripts.OnClick(style)
    glowf.scripts.OnUpdate(glowf, 0.1)
    check(gdb.style == want and glowf_tex("glow_ring").shown == (want == "ring") and glowf_tex("glow_beam").shown == (want == "beam")
          and glowf_tex("glow_halo").shown, f"the light: {want}")
    check(all(len(glowf_texs(n)) == 2 and [t.blend for t in glowf_texs(n)] == ["ADD", "BLEND"]
              and glowf_texs(n)[0].shown == glowf_texs(n)[1].shown
              and G.rawget(glowf_texs(n)[0], "alpha") == G.rawget(glowf_texs(n)[1], "alpha")
              and tuple(glowf_texs(n)[0].color.values()) == tuple(glowf_texs(n)[1].color.values())
              for n in ("glow_halo", "glow_ring", "glow_beam")),
          f"{want}: half the light added (dark ground), half laid as a tint (sand, snow)")
check(gdb.alpha == 30 and 0 < glow_alpha("glow_halo") <= 0.3, f"light by default: {glow_alpha('glow_halo')}")
opacity = gcontrols[L.OPT_GLOW_ALPHA]
opacity.scripts.OnValueChanged(opacity, 100)
glowf.scripts.OnUpdate(glowf, 0.1)
check(gdb.alpha == 100 and glow_alpha("glow_halo") > 0.6, "brighter, if you want it")
opacity.scripts.OnValueChanged(opacity, 30)
status = [c for c in page["gather"].controls.values() if c.setting == "status"][1]
status.Refresh()
check(status.text.text == ns.GlowStatus(), "the tab says what's lit")
win.Hide(win)
G.Fire("PLAYER_LOGOUT")
check(cvars() == MINE and db.glowSaved is None, "logging out gives the game its settings back before it saves them")
S.cvars.SoftTargetInteractRange = "12"  # changed by you, with FarmGod off
G.Fire("PLAYER_LOGIN")
check(db.glowSaved.SoftTargetInteractRange == "12" and S.cvars.SoftTargetInteractRange == "8", "and back in: yours read again, ours on")
G.Fire("PLAYER_ENTERING_WORLD")
check(db.glowSaved.SoftTargetInteractRange == "12", "a game that closed without logging out: yours not lost")
out = slash(word("glow", "brillo"))
check(not gdb.enabled and out == [L.PREFIX + L.GLOW_OFF] and S.cvars.SoftTargetInteractRange == "12" and S.cvars.SoftTargetInteract == "1"
      and db.glowSaved is None and not glowf.shown, "off: your settings back, nothing lit")
S.cvars.SoftTargetNameplateInteract = "1"  # yours
soft("Innkeeper Farley", None, guid="Creature-0-1-2-3-295-12", object=False)
G.Fire("PLAYER_REGEN_DISABLED")
check(S.cvars.SoftTargetNameplateInteract == "1", "off, it leaves your nameplates alone")
S.cvars.SoftTargetNameplateInteract = "0"
S.addons = lua.table_from({"Lueur": True})
before = cvars()
out = slash(word("glow", "brillo"))
check(gdb.enabled and out == [L.PREFIX + L.GLOW_LUEUR] and cvars() == before and not glowf.shown and ns.GlowStatus() == L.GLOW_LUEUR,
      "with Lueur on, FarmGod leaves it to Lueur and touches nothing")
gdb.enabled = False
S.addons = None
S.soft = None
S.units["softinteract"] = None

# ---------------------------------------------------------------- The minimap button
button = G.NAMED["FarmGodMinimapButton"]
button.scripts.OnClick(button, "LeftButton")
check(not db.tracker.shown and not tracker.shown, "left click hides the window")
button.scripts.OnClick(button, "LeftButton")
check(tracker.shown, "and shows it")
S.shift = True
button.scripts.OnClick(button, "LeftButton")
S.shift = False
check(ns.SessionState() == "running", "shift-click starts a session")
button.scripts.OnEnter(button)
check(any(t.startswith(L.TIP_TOTAL) for t in G.TOOLTIP.values()), "its tooltip says what it's worth")
button.scripts.OnClick(button, "RightButton")
check(win.shown, "right click: the options")
win.Hide(win)
slash(word("stop", "terminar"))

out = slash("help")
check(len(out) == len(list(L.HELP.values())), "help lists the commands")
out = slash(word("button", "boton"))
check(db.minimapButton.hide and not button.shown, "the minimap button can be hidden")
slash("button")
check(button.shown, "and shown")

# ---------------------------------------------------------------- 1.4.0: skill-ups and valuable things in the glow
gdb.enabled = True
ns.UpdateGlow()
S.softPlate = plate
MINING, HERBALISM = word("Mining", "Minería"), word("Herbalism", "Herboristería")
S.skills = lua.table_from([lua.table_from([MINING, 140, 0, 150])])
ns.ForgetRanks()
check(gdb.colours == "skill" and gdb.rich == 3 and gdb.richSound, "veins and herbs coloured by skill-ups, valuable from 3 gold, by default")
soft("Copper Vein", "Mine", guid="GameObject-0-1-2-3-1731-31")
check(glowf.shown and ns.glowNow.skill == "grey" and colour() == (0.5, 0.5, 0.5), "Mining 140 and a copper vein: grey, no more skill-ups")
check(ns.GlowStatus() == G.string.format(L.GLOW_NOW, "Copper Vein", L.GLOW_KIND.ore + ", " + L.GLOW_SKILL.grey), ns.GlowStatus())
soft("Iron Deposit", "Mine", guid="GameObject-0-1-2-3-1735-32")
check(ns.glowNow.skill == "orange" and colour() == (1, 0.5, 0.25), "an iron deposit (125): orange, a sure skill-up")
soft("Mithril Deposit", "Mine", guid="GameObject-0-1-2-3-2040-33")
check(ns.glowNow.unable and ns.glowNow.skill == "red" and colour() == (1, 0.25, 0.2),
      "mithril (175) at 140: red, even when the cursor doesn't say so")
S.skills[1][2], S.skills[1][3] = 170, 5
ns.ForgetRanks()
ns.GlowEvaluate()
check(not ns.glowNow.unable and ns.glowNow.skill == "orange", "170 and 5 more from your gear: you can, a sure skill-up")
G.Fire("CHAT_MSG_SKILL", G.string.format(G.SKILL_RANK_UP, MINING, 230))
ns.GlowEvaluate()
check(ns.glowNow.skill == "green", "a skill-up said in the chat moves the colour: 230 (and 5) on mithril, green")
gdb.colours = "kind"
ns.GlowEvaluate()
check(ns.glowNow.skill is None and colour() == (1, 0.55, 0.15), "coloured by what they are: orange for a vein")
gdb.colours = "skill"
S.skills[1][2] = 300
ns.ForgetRanks()
ns.GlowEvaluate()
check(ns.glowNow.skill is None and colour() == (1, 0.55, 0.15), "at 300 there's nothing left to learn: by what it is")
soft("Peacebloom", "GatherHerbs", guid="GameObject-0-1-2-3-1618-34")
check(ns.glowNow.skill is None and colour() == (0.3, 1, 0.35), "no Herbalism: a herb by what it is")
S.skills = lua.table_from([lua.table_from([HERBALISM, 300, 0, 300])])
ns.ForgetRanks()
G.SOUNDKIT_PLAYED = lua.table()
soft("Black Lotus", "GatherHerbs", guid="GameObject-0-1-2-3-176589-35")
check(ns.glowNow.rich == 600000 and glowf_tex("glow_ring").shown, "a Black Lotus worth 60 gold: more light, with rings")
check(list(G.SOUNDKIT_PLAYED.values()) == [8959], "and a sound of its own")
glowf.scripts.OnUpdate(glowf, 0.1)
check(glow_alpha("glow_halo") > 0.3, f"brighter than the usual 30%: {glow_alpha('glow_halo')}")
check(ns.GlowStatus().endswith(G.string.format(L.GLOW_WORTH, M(600000, True)) + ")"), ns.GlowStatus())
gdb.rich = 0
ns.GlowEvaluate()
check(ns.glowNow.rich is None and not glowf_tex("glow_ring").shown, "valuable from 0 gold: never")
gdb.rich = 3
db.watch[2447] = True
soft("Peacebloom", "GatherHerbs", guid="GameObject-0-1-2-3-1618-36")
check(ns.glowNow.rich is not None, "a herb that gives an item you're told of: valuable too")
db.watch[2447] = None
gdb.enabled = False
ns.UpdateGlow()
S.soft = None
S.units["softinteract"] = None
S.skills = lua.table()
ns.ForgetRanks()

# ---------------------------------------------------------------- 1.4.3: no map of your nodes
S.now = S.now + 10
G.Fire("UNIT_SPELLCAST_SUCCEEDED", "player", None, 2575)
S.lootGUID = "GameObject-0-1-2-3-1731-40"
G.Fire("LOOT_OPENED")
G.Fire("LOOT_CLOSED")
G.RunTimers()
check(db.nodes is None and ns.NoteNode is None and ns.DrawMinimapNodes is None and ns.DrawWorldNodes is None,
      "a vein mined: nothing noted, and no map of your nodes (3 Dec 2026, que el addon no tenga eso)")
check(not [f for f in G.FRAMES.values() if f["node"] is not None], "no pin of a node anywhere")
S.lootGUID = None


# ---------------------------------------------------------------- 1.4.0: where the gold comes from
slash(word("stop", "terminar"))
ns.ClearHistory()
S.now = S.now + 10
S.zone = "Elwynn Forest"
before_target = S.units["target"]
S.units["target"] = lua.table_from(["Diseased Wolf"])
S.guids = lua.table_from({"target": "Creature-0-1-2-3-299-77"})
S.lootGUID = "Creature-0-1-2-3-299-77"
G.Fire("LOOT_OPENED")
loot(7073, 2)
money_loot(0, 5, 0)
G.Fire("LOOT_CLOSED")
s = cur()
wolf = s.npcs[299]
check(wolf is not None and wolf.n == 1 and wolf.name == "Diseased Wolf" and wolf["items"][7073] == 2 and wolf.money == 500,
      "a wolf looted: its loot and gold go to it, by name")
check(s.sources.mob["items"][7073] == 2 and s.zones["Elwynn Forest"].money == 500, "and to mobs, and to Elwynn Forest")
G.Fire("LOOT_OPENED")
check(s.npcs[299].n == 1, "opening the same body again isn't another wolf")
G.Fire("LOOT_CLOSED")
# In a fight Forever can hide your target's GUID: it can't even be compared (2 Dec 2026, an error)
S.guids = lua.table_from({"target": G.SECRET})
S.lootGUID = "Creature-0-1-2-3-300-78"
G.Fire("LOOT_OPENED")
G.Fire("LOOT_CLOSED")
check(s.npcs[300] is not None and s.npcs[300].n == 1 and s.npcs[300].name is None, "a hidden target: the mob counts, without its name")
S.guids = lua.table_from({"target": "Creature-0-1-2-3-299-77"})
S.now = S.now + 10
G.Fire("UNIT_SPELLCAST_SUCCEEDED", "player", None, 2575)
S.lootGUID = "GameObject-0-1-2-3-1731-41"
G.Fire("LOOT_OPENED")
loot(2770, 4)
G.Fire("LOOT_CLOSED")
check(s.sources.mining["items"][2770] == 4 and s.zones["Elwynn Forest"]["items"][2770] == 4, "ore from a vein: mining")
S.now = S.now + 10
loot(2589, 3)
check(s.sources.other["items"][2589] == 3, "loot with no window open: other")
S.now = S.now + 1800
ns.StatsFlush()
elwynn = s.zones["Elwynn Forest"].secs
check(abs(elwynn - ns.Elapsed(s)) < 1e-6, f"the time so far, in Elwynn Forest: {elwynn}")
S.zone = "Westfall"
G.Fire("ZONE_CHANGED_NEW_AREA")
S.now = S.now + 600
loot(2770, 6)
ns.StatsFlush()
check(abs(s.zones["Westfall"].secs - 600) < 1e-6 and s.zones["Elwynn Forest"].secs == elwynn, "10 minutes in Westfall: its own time")
summary = ns.StatsSummary()
ore_each, fang_each = value(2770, "ore")[0], value(7073, "junk")[0]
zones = {z.name: z for z in summary.zones.values()}
check(zones["Westfall"].value == 6 * ore_each and ns.PerHour(zones["Westfall"].value, zones["Westfall"].secs) == 36 * ore_each,
      "Westfall: 6 Copper Ore in 10 minutes, and so an hour")
sources = {x.kind: x for x in summary.sources.values()}
check(sources["mining"].value == 4 * ore_each and sources["mining"].count == 1 and sources["mob"].value == 500 + 2 * fang_each
      and sources["mob"].count == 2, "by source: mining for one vein, mobs for two mobs")
mobs = list(summary.mobs.values())
check(len(mobs) == 2 and mobs[0].name == "Diseased Wolf" and mobs[0].value == 500 + 2 * fang_each and mobs[0].n == 1
      and mobs[1].npc == 300 and mobs[1].value == 0, "by mob: the wolf first, the one with nothing after")
ns.ToggleOptions("stats")
block = [c for c in page["stats"].controls.values() if c.setting == "stats report"][0]
lefts = [r.left.text for r in block.rows.values() if r.shown]
check(any(t and t.startswith("Westfall") for t in lefts) and any(t and t.startswith("Diseased Wolf") for t in lefts)
      and L.SEC_STATS_SOURCES in lefts, f"the Earnings tab lists them: {lefts[:6]}")
win.Hide(win)
s.mark = None
ns.StatsFlush()
check(s.mark == ns.Elapsed(s) and s.zones["Westfall"].secs == 600, "a session from before 1.4.0: its time so far isn't given to any zone")
S.units["target"] = before_target
S.guids = None

# ---------------------------------------------------------------- 1.4.0: bags
S.free = lua.table_from({0: 10, 1: 6, 2: 4})
S.family = lua.table_from({2: 8})
check(ns.FreeSlots() == 16, "free slots in bags for anything: a herb bag doesn't count")
text, _ = ns.BagsLine()
check(text == G.string.format(L.BAGS_FREE, 16), text)
S.now = S.now + 300
S.free[0] = 6
text, _ = ns.BagsLine()
check(text == G.string.format(L.BAGS_FULL_IN, 12, "15:00"), f"4 slots in 5 minutes: full in 15 ({text})")
ns.UpdateTracker()
check(any(t.text == text and t.shown for t in G.TEXTS.values()), "at the foot of the session window")
S.free, S.family = lua.table_from({0: 4}), None
printed.clear()
G.Fire("BAG_UPDATE_DELAYED")
low = L.PREFIX + G.string.format(L.BAGS_LOW_WARN, 4)
check(printed.count(low) == 1, "4 slots left: said")
S.free[0] = 3
G.Fire("BAG_UPDATE_DELAYED")
check(printed.count(low) == 1 and len([p for p in printed if p.startswith(L.PREFIX)]) == 1, "3 left: not again")
S.free[0] = 0
G.Fire("BAG_UPDATE_DELAYED")
check(L.PREFIX + L.BAGS_FULL_WARN in printed, "full: said")
text, colour_ = ns.BagsLine()
check(text == L.BAGS_NONE and tuple(colour_.values()) == (1, 0.4, 0.35), "and in red at the foot")
S.free[0] = 10
G.Fire("BAG_UPDATE_DELAYED")
S.free[0] = 2
printed.clear()
G.Fire("BAG_UPDATE_DELAYED")
check(printed.count(L.PREFIX + G.string.format(L.BAGS_LOW_WARN, 2)) == 1, "emptied and filling again: said again")
S.free = lua.table_from({0: 20})

# ---------------------------------------------------------------- 1.4.0: selling the greys
S.bags[0] = lua.table(7073, 2770, 7073)
S.stacks = lua.table_from({"0:1": 3})
G.Fire("MERCHANT_SHOW")
sell = G.NAMED["FarmGodSellButton"]
check(sell is not None and sell.shown and sell.text == G.string.format(L.SELL_BUTTON, M(24, True)), f"a button by the merchant: {sell.text if sell else None}")
G.USED = lua.table()
printed.clear()
sell.scripts.OnClick(sell)
for _ in range(4):
    G.RunTickers()
check(list(G.USED.values()) == ["0:1", "0:3"], f"the two stacks of grey fangs sold, one at a time: {list(G.USED.values())}")
check(L.PREFIX + G.string.format(L.SOLD, 2, M(24)) in printed, "and it says for how much")
G.USED = lua.table()
sell.scripts.OnClick(sell)
G.Fire("MERCHANT_CLOSED")
for _ in range(3):
    G.RunTickers()
check(len(G.USED) == 0 and not sell.shown, "the merchant closed: it stops, the button goes")
db.vendor.autoSell = True
G.Fire("MERCHANT_SHOW")
for _ in range(4):
    G.RunTickers()
check(list(G.USED.values()) == ["0:1", "0:3"], "sold by themselves when you open a merchant, if you want")
G.Fire("MERCHANT_CLOSED")
db.vendor.autoSell = False
S.bags[0], S.stacks = None, None

# ---------------------------------------------------------------- 1.4.0: to the bank character
S.bags[0] = lua.table(2770, 2447, 15001, 7073)
G.Fire("MAIL_SHOW")
mailb = G.NAMED["FarmGodMailButton"]
check(mailb is not None and mailb.shown and mailb.text == L.MAIL_BUTTON_NONE, "a button by the mailbox, asking for your bank character")
printed.clear()
mailb.scripts.OnClick(mailb)
check(printed == [L.PREFIX + L.MAIL_NO_TO] and win.shown and win.page == "errands", "no bank character yet: it says so and opens the tab")
win.Hide(win)
db.mail.to = "Banker"
ns.UpdateMailButton()
check(mailb.text == G.string.format(L.MAIL_BUTTON, "Banker", 2), f"the ore and the herb; not the bound ring, not the grey: {mailb.text}")
G.MAIL = lua.table()
mailb.scripts.OnClick(mailb)
check(list(G.MAIL.values()) == ["clear", "attach 1 0:1", "attach 2 0:2", "send Banker FarmGod"], f"one letter: {list(G.MAIL.values())}")
printed.clear()
G.Fire("MAIL_SEND_SUCCESS")
check(printed == [L.PREFIX + G.string.format(L.MAIL_SENT, 2, "Banker")], f"sent: {printed}")
S.bags[0] = lua.table(*([2770] * 14))
G.MAIL = lua.table()
mailb.scripts.OnClick(mailb)
printed.clear()
G.Fire("MAIL_SEND_SUCCESS")
check(len([m for m in G.MAIL.values() if m.startswith("attach")]) == 12 and printed == [L.PREFIX + G.string.format(L.MAIL_SENT_MORE, 12, "Banker", 2)],
      "14 stacks: 12 in a letter, 2 for the next click")
# Forever's reagent bag (bag 5): its herbs and cloth were left behind (4 Dec 2026)
S.bags[0], S.bags[5] = lua.table(2770), lua.table(2447, 2447)
ns.UpdateMailButton()
check(mailb.text == G.string.format(L.MAIL_BUTTON, "Banker", 3), f"the reagent bag too: {mailb.text}")
G.MAIL = lua.table()
mailb.scripts.OnClick(mailb)
check(list(G.MAIL.values()) == ["clear", "attach 1 0:1", "attach 2 5:1", "attach 3 5:2", "send Banker FarmGod"],
      f"the herbs in the reagent bag go in the letter: {list(G.MAIL.values())}")
G.Fire("MAIL_SEND_SUCCESS")
S.bags[5] = None
G.NUM_TOTAL_EQUIPPED_BAG_SLOTS = None
check(ns.LastBag() == 5, "without the total, the four bags and the reagent bag")
G.NUM_TOTAL_EQUIPPED_BAG_SLOTS = 5
before_player = S.units["player"]
S.units["player"] = lua.table_from(["Banker"])
printed.clear()
mailb.scripts.OnClick(mailb)
check(printed == [L.PREFIX + L.MAIL_SELF], "the bank character is you: no")
S.units["player"] = before_player
G.Fire("MAIL_CLOSED")
check(not mailb.shown, "the mailbox closed: the button goes")
ns.ToggleOptions("errands")
econtrols = {c.setting: c for c in page["errands"].controls.values()}
to = econtrols[L.OPT_MAIL_TO]
to.SetText(to, "Alt")
to.scripts.OnEnterPressed(to)
check(db.mail.to == "Alt", "the bank character written in the tab")
db.mail.to = ""
S.bags[0] = None

# ---------------------------------------------------------------- 1.4.0: sharing the session
check(ns.PlainMoney(123456) == G.string.format(L.SHARE_GOLD_SILVER, 12, 34) and ns.PlainMoney(1500000) == G.string.format(L.SHARE_GOLD, 150)
      and ns.PlainMoney(345) == G.string.format(L.SHARE_SILVER, 3, 45), "money for the chat, without pictures")
G.CHAT = lua.table()
S.guild = True
slash(word("share", "compartir"))
said = G.CHAT[1]
check(said is not None and said[2] == "GUILD" and said[1] == ns.ShareText() and len(said[1]) <= 255, f"in the guild: {said[1] if said else None}")
check("[Copper Ore]" in said[1] and L.SHARE_BEST in said[1] and G.string.format(L.SHARE_KILLS, 2) in said[1], "its best loot as links, and the kills")
slash(word("share say", "compartir decir"))
check(G.CHAT[2][2] == "SAY", "or aloud")
S.guild = False
out = slash(word("share", "compartir"))
check(out == [L.PREFIX + L.SHARE_NOWHERE] and len(G.CHAT) == 2, "no group or guild: nowhere to say it")
S.group = True
ns.ToggleOptions("session")
scontrols = {c.setting: c for c in page["session"].controls.values()}
share_row = scontrols[L.OPT_SHARE]
share_row.scripts.OnClick(share_row)
check(G.CHAT[3][2] == "PARTY", "from the Session tab, to your group")
S.group = False
win.Hide(win)

# ---------------------------------------------------------------- 1.4.0: items you're told of
crystal = G.Link(12363)
out = slash(word("alert ", "aviso ") + crystal)
check(out == [L.PREFIX + G.string.format(L.WATCH_ON, crystal)] and ns.Watched(12363), "/farmgod alert [Arcane Crystal]")
G.SOUNDKIT_PLAYED = lua.table()
G.CENTER = lua.table()
printed.clear()
loot(12363)
check(L.PREFIX + G.string.format(L.WATCH_LOOTED, crystal, 1) in printed and list(G.SOUNDKIT_PLAYED.values()) == [8959],
      "it drops: said, with a sound")
centre = G.CENTER[len(G.CENTER)]
check(centre[1] == G.string.format(L.WATCH_CENTER, "Arcane Crystal", 1) and centre[2] == 0.75, "and in the middle of the screen, in purple")
out = slash(word("alert", "aviso"))
check(out == [L.PREFIX + L.WATCH_TITLE, "  " + crystal], f"the list: {out}")
ns.ToggleOptions("errands")
econtrols = {c.setting: c for c in page["errands"].controls.values()}
wed = econtrols["watch editor"]
wed.item.SetText(wed.item, "Black Lotus")
wed.add.scripts.OnClick(wed.add)
wlist = econtrols["watch list"]
shown_lines = [ln for ln in wlist.lines.values() if ln.shown]
check(ns.Watched(13468) and len(shown_lines) == 2, "one more from the tab, by its name: two in the list")
line = [ln for ln in shown_lines if ln.one.id == 13468][0]
line.remove.scripts.OnClick(line.remove)
check(not ns.Watched(13468) and len([ln for ln in wlist.lines.values() if ln.shown]) == 1, "× takes it off")
win.Hide(win)
out = slash(word("alert ", "aviso ") + crystal)
check(out == [L.PREFIX + G.string.format(L.WATCH_OFF, crystal)] and not ns.Watched(12363), "the same command again: no more")

# ---------------------------------------------------------------- 1.4.0: the HUD's compass turns the right way
S.cvars.rotateMinimap = "1"
S.facing = math.pi / 2
ns.ToggleHud(True)
hudf.scripts.OnUpdate(hudf)
north = [t for t in G.TEXTS.values() if t.text == L.COMPASS.N and G.rawget(t, "points") and len(G.rawget(t, "points")) > 0
         and G.Same(G.rawget(t, "points")[1][2], G.Minimap)][0]
check(north.points[1][4] > 1 and abs(north.points[1][5]) < 1e-6, "facing west, north is on your right")
ns.ToggleHud(False)
S.cvars.rotateMinimap, S.facing = "0", 0
slash(word("stop", "terminar"))
S.zone = "Elwynn Forest"

# ---------------------------------------------------------------- 1.4.0: one bag in the game's menu bar
# Forever's micro menu and bag bar (Blizzard_MicroMenu and Blizzard_MainMenuBarBagButtons, "camelot"): the
# bag bar has no arrow to fold it (hideExpandToggle)
lua.execute('''
MicroMenuContainer = CreateFrame("Frame", "MicroMenuContainer", UIParent)
MicroMenu = CreateFrame("Frame", "MicroMenu", MicroMenuContainer)
MicroMenu.isHorizontal, MicroMenu.layoutFramesGoingRight, MicroMenu.layoutFramesGoingUp = true, true, false
MicroMenu.BorderArt = MicroMenu:CreateTexture()
MicroMenu.BorderArt:SetPoint("TOPLEFT", -8, 8)
MicroMenu.BorderArt:SetPoint("BOTTOMRIGHT", 8, -8)
function MicroMenu:Layout() MENU_LAYOUTS = (MENU_LAYOUTS or 0) + 1 end
for i, name in ipairs({ "CharacterMicroButton", "QuestLogMicroButton", "MainMenuMicroButton", "StoreMicroButton" }) do
  _G[name] = CreateFrame("Button", name, MicroMenu)
  _G[name].layoutIndex = i
end
StoreMicroButton:Hide() -- one the game leaves out
OverrideActionBar = CreateFrame("Frame", "OverrideActionBar", UIParent)
Enum.BagsDirection = { Left = 0, Right = 1, Up = 0, Down = 1 }
BagsBar = CreateFrame("Frame", "BagsBar", UIParent)
BagsBar.isHorizontal, BagsBar.direction, BagsBar.bagPadding, BagsBar.hideExpandToggle = true, 0, 2, true
MainMenuBarBackpackButton = CreateFrame("ItemButton", "MainMenuBarBackpackButton", BagsBar)
BagSlotCluster = CreateFrame("Frame", "BagSlotCluster", BagsBar)
for _, name in ipairs({ "CharacterBag0Slot", "CharacterBag1Slot", "CharacterBag2Slot", "CharacterBag3Slot", "CharacterReagentBag0Slot" }) do
  _G[name] = CreateFrame("ItemButton", name, BagSlotCluster)
end
CharacterReagentBag0Slot:Hide() -- no reagent bag in the classic game
KeyRingButton = CreateFrame("ItemButton", "KeyRingButton", BagsBar)
for _, b in ipairs({ MainMenuBarBackpackButton, CharacterBag0Slot, CharacterBag1Slot, CharacterBag2Slot, CharacterBag3Slot,
  CharacterReagentBag0Slot, KeyRingButton }) do b.width, b.height = 45, 45 end
KeyRingButton.width = 33
local instant = C_Item.GetItemInfoInstant
C_Item.GetItemInfoInstant = function(id)
  if id == 4500 then return 4500, "Container", "Bag", "INVTYPE_BAG" end
  if id == 2662 then return 2662, "Quiver", "Quiver", "INVTYPE_QUIVER" end
  return instant(id)
end
''')
bag, bags_bar, menu = G.MainMenuBarBackpackButton, G.BagsBar, G.MicroMenu
slots = [G.CharacterBag0Slot, G.CharacterBag1Slot, G.CharacterBag2Slot, G.CharacterBag3Slot]
key_ring, cluster, art = G.KeyRingButton, G.BagSlotCluster, G.MicroMenu.BorderArt


def at(frame, point, rel, rel_point, x=0, y=0):
    p = frame.point
    return (p is not None and p[1] == point and G.Same(p[2], rel) and p[3] == rel_point
            and abs((p[4] or 0) - x) < 1e-6 and abs((p[5] or 0) - y) < 1e-6)


def corners():
    pts = {p[1]: (p[4], p[5]) for p in art.points.values()}
    return pts.get("TOPLEFT"), pts.get("BOTTOMRIGHT")


check(ns.defaults.bags.menu is True and not ns.MenuBagActive(), "one bag in the menu: on by default (off, nobody found it)")
check(any(word("/farmgod bag ", "/farmgod bolsa ") in line for line in L.HELP.values()), "/farmgod help tells of it")
layouts = G.MENU_LAYOUTS
printed.clear()
G.Fire("PLAYER_LOGIN")
holder = G.NAMED.FarmGodMenuBag
flyout = G.NAMED.FarmGodMenuBagFlyout
check(ns.MenuBagActive() and G.Same(bag.parent, holder) and L.PREFIX + L.MENUBAG_NEWS in printed,
      "logging in: the bag goes to the menu, and the chat says where the bags went and how to have them back")
printed.clear()
G.Fire("PLAYER_LOGIN")
check(ns.MenuBagActive() and L.PREFIX + L.MENUBAG_NEWS not in printed, "the next login says nothing")
out = slash(word("bag", "bolsa"))
check(out == [L.PREFIX + L.MENUBAG_OFF] and ns.db.bags.menu is False and not ns.MenuBagActive() and G.Same(bag.parent, bags_bar)
      and ns.MenuBagStatus() == L.MENUBAG_STATE_OFF, "/farmgod bag: the game's bag bar as it is, and it says so")
out = slash(word("bags", "bolsas"))
check(out == [L.PREFIX + L.MENUBAG_ON] and ns.db.bags.menu is True and ns.MenuBagActive(), "/farmgod bags (plural too): on again, and it says so")
check(G.Same(holder.parent, menu) and at(holder, "LEFT", G.MainMenuMicroButton, "RIGHT", 1, 0) and holder.shown,
      "its place is in the menu, after its last shown button")
check(G.Same(bag.parent, holder) and at(bag, "CENTER", holder, "CENTER") and abs(bag.scale - 0.8) < 1e-6,
      "the game's own backpack goes there, the size of the menu's buttons")
check(not G.Same(bags_bar.parent, G.UIParent) and not bags_bar.parent.shown, "the bag bar goes away")
check(all(G.Same(s.parent, flyout) for s in slots) and G.Same(key_ring.parent, flyout) and not flyout.shown,
      "the other bags and the key ring go to a frame of their own, hidden")
check(corners() == ((-8, 8), (8 + 37, -8)), f"the menu's frame reaches round the bag too {corners()}")
check(G.MENU_LAYOUTS == layouts and holder.layoutIndex is None and menu.numButtons is None,
      "nothing of Blizzard's called or written: no Layout(), no AddButton, no layoutIndex")
check(ns.MenuBagStatus() == L.MENUBAG_STATE_ON, "the options say it's on")

# The mouse on the bag: the other bags come out over it
lua.execute('''
function NAMED.FarmGodMenuBag:IsMouseOver() return G.overBag or false end
function NAMED.FarmGodMenuBagFlyout:IsMouseOver() return G.overFlyout or false end
''')
S.overBag = True
bag.scripts.OnEnter(bag)
check(flyout.shown and at(slots[0], "RIGHT", flyout, "RIGHT") and at(slots[1], "RIGHT", slots[0], "LEFT", -2, 0)
      and at(key_ring, "RIGHT", slots[3], "LEFT", -2, 0), "mouse on the bag: the other bags come out, in the bar's order, the hidden one left out")
check(flyout.width == 4 * 45 + 33 + 4 * 2 and flyout.height == 45 and at(flyout, "BOTTOMLEFT", holder, "TOPLEFT", 0, 10),
      f"over the bag, as wide as they are ({flyout.width})")
flyout.scripts.OnUpdate(flyout, 1)
check(flyout.shown, "they stay while the mouse is on the bag")
S.overBag, S.overFlyout = False, True
flyout.scripts.OnUpdate(flyout, 1)
check(flyout.shown, "or on them")
S.overFlyout = False
flyout.scripts.OnUpdate(flyout, 0.3)
check(flyout.shown, "the mouse gone: still there a moment")
flyout.scripts.OnUpdate(flyout, 0.2)
check(not flyout.shown, "and then they go")
S.cursor = lua.table_from(["item", 2770])
G.Fire("CURSOR_CHANGED")
check(not flyout.shown, "ore on the cursor: nothing")
S.cursor = lua.table_from(["item", 4500])
G.Fire("CURSOR_CHANGED")
flyout.scripts.OnUpdate(flyout, 1)
check(flyout.shown, "a bag on the cursor: the bag slots come out to put it on, and stay")
S.cursor = None
G.Fire("CURSOR_CHANGED")
flyout.scripts.OnUpdate(flyout, 0.5)
check(not flyout.shown, "put on: they go")
S.cursor = lua.table_from(["item", 2662])
G.Fire("CURSOR_CHANGED")
check(flyout.shown, "a quiver too")
S.cursor = None

# The game lays its bag bar out again (BagsBar:Layout, from the Edit Mode or an item on the cursor)
bag.SetPoint(bag, "RIGHT", bags_bar, "RIGHT")
slots[0].SetPoint(slots[0], "RIGHT", bag, "LEFT", -2, 0)
check(at(bag, "CENTER", holder, "CENTER"), "the game puts the backpack back on its bar: it comes back to the menu at once")
G.RunTimers()
check(at(slots[0], "RIGHT", flyout, "RIGHT"), "and the other bags a moment later")
flyout.scripts.OnUpdate(flyout, 1)

# The Edit Mode turns the menu or reverses it; a vehicle takes it away
menu.isHorizontal = False
menu.Layout(menu)
check(at(holder, "TOP", G.MainMenuMicroButton, "BOTTOM", 0, -1) and corners() == ((-8, 8), (8, -8 - 41)),
      "the menu upright: the bag under its last button")
menu.isHorizontal, menu.layoutFramesGoingRight, menu.layoutFramesGoingUp = True, False, True
menu.Layout(menu)
check(at(holder, "RIGHT", G.MainMenuMicroButton, "LEFT", -1, 0) and corners() == ((-8 - 37, 8), (8, -8)),
      "the order reversed: on its left")
menu.layoutFramesGoingRight, menu.layoutFramesGoingUp = True, False
menu.parent = G.OverrideActionBar
menu.Layout(menu)
check(not holder.shown and corners() == ((-8, 8), (8, -8)), "in a vehicle the menu goes elsewhere: the bag waits, the frame as it was")
menu.parent = G.MicroMenuContainer
menu.Layout(menu)
check(holder.shown and at(holder, "LEFT", G.MainMenuMicroButton, "RIGHT", 1, 0), "back: so is the bag")

# Off in combat, with the game's frames protected: when the fight is over
lua.execute('function BagsBar:IsProtected() return true end')
S.combat = True
out = slash(word("bag", "bolsa"))
check(out == [L.PREFIX + L.MENUBAG_WAIT] and ns.MenuBagActive() and ns.MenuBagStatus() == L.MENUBAG_STATE_WAIT,
      "off in combat: it waits for the fight to end")
S.combat = False
G.Fire("PLAYER_REGEN_ENABLED")
check(not ns.MenuBagActive() and G.Same(bags_bar.parent, G.UIParent) and G.Same(bag.parent, bags_bar) and bag.scale == 1,
      "the fight over: the bag bar is back, the backpack in it")
check(all(G.Same(s.parent, cluster) for s in slots) and G.Same(key_ring.parent, bags_bar) and not holder.shown,
      "and the other bags where they were")
check(at(bag, "RIGHT", bags_bar, "RIGHT") and at(slots[0], "RIGHT", bag, "LEFT", -2, 0) and at(key_ring, "RIGHT", slots[3], "LEFT", -2, 0)
      and corners() == ((-8, 8), (8, -8)), "laid out as the game does, and the menu's frame as it was")
lua.execute('BagsBar.IsProtected = nil')

# Another addon that lays the bars out
S.addons = lua.table_from({"Bartender4": True})
out = slash(word("bag", "bolsa"))
check(out == [L.PREFIX + G.string.format(L.MENUBAG_CLASH, "Bartender4")] and not ns.MenuBagActive()
      and G.Same(bag.parent, bags_bar), "with Bartender4 the bags are its: FarmGod says so and leaves them")
S.addons = None
G.Fire("PLAYER_LOGIN")
check(ns.MenuBagActive() and G.Same(bag.parent, holder), "it was left on: logging in without Bartender4, the bag goes to the menu")
ns.SetMenuBag(False, True)
check(not ns.MenuBagActive() and G.Same(bag.parent, bags_bar), "and off from the options, without a word")

# ---------------------------------------------------------------- 1.6.0: your characters' gold on your bags' gold
check(db.bags.goldTip and dict(db.gold.items()) == {}, "on by default; nobody's gold noted while the game doesn't say who you are")
G.GetRealmName = lua.eval('function() return "Forever" end')
db.gold["Goten Blue-Forever"] = lua.table_from({"name": "Goten Blue", "realm": "Forever", "class": "WARRIOR", "money": 50000, "seen": 1})
db.gold["Goten Old-Elsewhere"] = lua.table_from({"name": "Goten Old", "realm": "Elsewhere", "money": 100, "seen": 1})
before_player, before_money = S.units["player"], S.money
S.units["player"] = lua.eval('{ "Goten Forever", nil, "MAGE" }')
S.money = 1234567
G.Fire("PLAYER_MONEY")
me = db.gold["Goten Forever-Forever"]
check(me.money == 1234567 and me.name == "Goten Forever" and me["class"] == "MAGE" and me.realm == "Forever",
      "this character's gold noted when it changes, with its class and realm")
bagmoney = G.CreateFrame("Frame", "ContainerFrame1MoneyFrame")
for key in ("GoldButton", "SilverButton", "CopperButton"):
    bagmoney[key] = G.CreateFrame("Button", None, bagmoney)
combined = G.CreateFrame("Frame", "ContainerFrameCombinedBags")
combined.MoneyFrame = G.CreateFrame("Frame", None, combined)
combined.MoneyFrame.GoldButton = G.CreateFrame("Button", None, combined.MoneyFrame)
G.ContainerFrame1MoneyFrame, G.ContainerFrameCombinedBags = bagmoney, combined
ns.HookBagGold()
ns.HookBagGold()  # twice: hooked once
want = [L.GOLD_TITLE, "Goten Forever | " + M(1234567), "|cffc69b6dGoten Blue|r | " + M(50000),
        "Goten Old |cff808080(Elsewhere)|r | " + M(100), " ", L.GOLD_TOTAL + " | " + M(1284667)]
for key in ("GoldButton", "SilverButton", "CopperButton"):
    coin = bagmoney[key]
    coin.scripts.OnEnter(coin)
    check(list(G.TOOLTIP.values()) == want, f"the mouse on the backpack's {key}: each character, the most first, and the total: {list(G.TOOLTIP.values())}")
    coin.scripts.OnLeave(coin)
coin = combined.MoneyFrame.GoldButton
coin.scripts.OnEnter(coin)
check(list(G.TOOLTIP.values()) == want, "and on the combined bags' gold")
S.money = 2000000
coin.scripts.OnEnter(coin)
check(list(G.TOOLTIP.values())[1] == "Goten Forever | " + M(2000000) and list(G.TOOLTIP.values())[-1] == L.GOLD_TOTAL + " | " + M(2050100),
      "yours as it is now")
G.TOOLTIP = lua.table_from(["untouched"])
ns.ToggleOptions("errands")
econtrols = {c.setting: c for c in page["errands"].controls.values()}
gtip = econtrols[L.OPT_GOLD_TIP]
gtip.checked = False
gtip.scripts.OnClick(gtip)
coin.scripts.OnEnter(coin)
check(not db.bags.goldTip and list(G.TOOLTIP.values()) == ["untouched"], "turned off in the Bags tab: no tooltip")
gtip.checked = True
gtip.scripts.OnClick(gtip)
win.Hide(win)
out = slash(word("gold", "oro"))
check(out == [L.PREFIX + L.GOLD_TITLE, "  Goten Forever: " + M(2000000), "  |cffc69b6dGoten Blue|r: " + M(50000),
              "  Goten Old |cff808080(Elsewhere)|r: " + M(100), "  " + L.GOLD_TOTAL + ": " + M(2050100)], f"/farmgod gold: {out}")
out = slash(word("gold forget goten old", "oro olvidar goten old"))
check(out == [L.PREFIX + G.string.format(L.GOLD_FORGOTTEN, "Goten Old")] and db.gold["Goten Old-Elsewhere"] is None,
      "one you deleted can be forgotten")
out = slash(word("gold forget Goten Forever", "oro olvidar Goten Forever"))
check(out == [L.PREFIX + L.GOLD_SELF] and db.gold["Goten Forever-Forever"] is not None, "but not yourself")
out = slash(word("gold forget Nobody", "oro olvidar Nobody"))
check(out == [L.PREFIX + G.string.format(L.GOLD_NOT_FOUND, "Nobody")], "nor one it doesn't know")
S.units["player"] = None
S.money = 5
G.Fire("PLAYER_MONEY")
check(db.gold["Goten Forever-Forever"].money == 2000000, "the game doesn't say who you are: nothing noted")
check(any(word("/farmgod gold ", "/farmgod oro ") in line for line in L.HELP.values()), "/farmgod help tells of it")
S.units["player"], S.money = before_player, before_money
G.GetRealmName = None

# ---------------------------------------------------------------- 1.6.1: a disenchant swaps the item for its dust
# (12 Dec 2026: "cuando loteas un objeto y lo desencantas, te suma el valor del item y el del disenchant")
slash(word("stop", "terminar"))
slash(word("start", "empezar"))
ns.NewDay()
day = ns.Day()
s = cur()
S.now = S.now + 10
S.zone = "Elwynn Forest"
S.lootGUID = "Creature-0-1-2-3-299-90"
G.Fire("LOOT_OPENED", False, False)
loot(15000)
G.Fire("LOOT_CLOSED")
check(s["items"][15000] == 1 and day["items"][15000] == 1 and s.npcs[299]["items"][15000] == 1,
      "a green sword from a wolf: in the session, the day and the wolf")


def disenchant(spell=13262, lock_event=True, locked=True):
    S.now = S.now + 5
    S.bags[0] = lua.table(2589, 15000)
    G.Fire("UNIT_SPELLCAST_SENT", "player", "", "cast", spell)
    if locked:
        S.locked = lua.table_from({"0:2": True})
    if lock_event:
        G.Fire("ITEM_LOCK_CHANGED", 0, 2)
    G.Fire("UNIT_SPELLCAST_START", "player", "cast", spell)
    S.now = S.now + 3
    G.Fire("UNIT_SPELLCAST_SUCCEEDED", "player", "cast", spell)


def dust(n):
    S.lootGUID = "Item-0-1-2-3"
    G.Fire("LOOT_OPENED", True, True)
    loot(10940, n)
    G.Fire("LOOT_CLOSED")
    S.locked, S.bags[0], S.lootGUID = None, None, None


disenchant()
check(s["items"][15000] is None and day["items"][15000] is None and s.npcs[299]["items"][15000] is None
      and s.sources.mob["items"][15000] is None and s.zones["Elwynn Forest"]["items"][15000] is None,
      "disenchanted: the sword leaves all of them")
dust(3)
check(s["items"][10940] == 3 and day["items"][10940] == 3, "and its dust goes in instead: one, not both")
check(s.npcs[299]["items"][10940] == 3 and s.sources.mob["items"][10940] == 3 and s.zones["Elwynn Forest"]["items"][10940] == 3
      and (s.sources.other is None or s.sources.other["items"][10940] is None), "where the sword was: the wolf's")
check(s.mobs == 1, "the window of the dust is no mob")
disenchant(spell=1240952, lock_event=False)
dust(2)
check(s["items"][10940] == 3 and day["items"][10940] == 3,
      "Disenchant by another id, on a sword they didn't count (bought, or another day's): its dust adds nothing")
S.now = S.now + 10
loot(15000)
disenchant(locked=False)
dust(2)
check(s["items"][15000] == 1 and s["items"][10940] == 3, "which item it was can't be seen: the sword stays, the dust isn't added")
G.Fire("UNIT_SPELLCAST_SENT", "player", "", "cast", G.SECRET)
G.Fire("UNIT_SPELLCAST_SUCCEEDED", "player", "cast", G.SECRET)
G.Fire("ITEM_LOCK_CHANGED", 0, None)
S.now = S.now + 10
loot(10940)
check(s["items"][10940] == 4 and day["items"][10940] == 4, "a hidden cast: nothing; dust looted later counts again")
slash(word("stop", "terminar"))

# ---------------------------------------------------------------- Saved by the first reputation version
old_char = lua.eval('''{ current = { rep = { [47] = 3100 }, repNames = { [47] = "Ironforge" }, items = { [2770] = 3 } },
  day = { rep = { [69] = 4000 } }, history = { { rep = { [87] = -6500 } } }, days = {} }''')
ns.MigrateChar(old_char)
check(old_char.current.rep is None and old_char.day.rep is None and old_char.history[1].rep is None
      and old_char.current["items"][2770] == 3 and old_char.version == 2,
      "its reputation (the game loading the factions, counted as gains) is cleared; the loot stays")
old_char.current.rep = lua.table_from({47: 50})
ns.MigrateChar(old_char)
check(old_char.current.rep[47] == 50, "only once")

# ---------------------------------------------------------------- A client without some events: nothing stops
# (20 Nov 2026: one combat chat event Forever didn't have stopped Session.lua half loaded. After the next
# login the session read no loot and its clock stood still)
direct = [f for f in re.findall(r"^(\w+\.lua)$", toc, re.M) if f != "Init.lua"
          and re.search(r":Register(Unit)?Event\(", Path(ADDON, f).read_text(encoding="utf-8"))]
check(direct == [], f"every event goes through ns.Listen, which skips one the client doesn't have: {direct}")
lua2 = LuaRuntime(unpack_returned_tuples=True)
lua2.globals().py_print = lambda *a: printed.append(" ".join(str(x) for x in a))
lua2.globals().LOCALE = LOCALE
lua2.execute(MOCK)
G2 = lua2.globals()
for event in ("CHAT_MSG_COMBAT_HOSTILE_DEATH", "CHAT_MSG_COMBAT_XP_GAIN", "PARTY_KILL", "SHARD_TRANSFER", "TAXIMAP_OPENED"):
    G2.MISSING[event] = True
G2.FarmGodCharDB = lua2.eval('''{ current = { started = 1, zone = "", elapsed = 600, state = "running", money = 0, items = {},
  links = {}, quality = {}, gathers = {}, mobs = 0, kills = 0, xp = 0, skills = {} }, history = {} }''')
ns2 = lua2.table()
load2 = lua2.eval('function(src, name) return assert(loadstring(src, "@" .. name)) end')
for fname in re.findall(r"^(\w+\.lua)$", toc, re.M):
    load2(Path(ADDON, fname).read_text(encoding="utf-8"), fname)("FarmGod", ns2)
G2.Fire("ADDON_LOADED", "FarmGod")
G2.Fire("PLAYER_LOGIN")
G2.G.now = G2.G.now + 60
check(ns2.SessionState() == "running" and ns2.Elapsed() == 660, f"logged in with a session running: its clock goes on ({ns2.Elapsed()})")
G2.Fire("CHAT_MSG_LOOT", G2.string.format(G2.LOOT_ITEM_SELF, G2.Link(2770)))
check(G2.FarmGodCharDB.current["items"][2770] == 1, "and loot counts")
check(ns2.missingEvents.CHAT_MSG_COMBAT_HOSTILE_DEATH and ns2.missingEvents.TAXIMAP_OPENED, "the events it hasn't got are noted")
printed.clear()
G2.SlashCmdList.FARMGOD(word("events", "eventos"))
check(len(printed) == 1 and "CHAT_MSG_COMBAT_HOSTILE_DEATH" in printed[0], "/farmgod events lists them")

print()
print("FAILURES:" if fails else f"All good ({LOCALE}).", fails if fails else "")
sys.exit(1 if fails else 0)
