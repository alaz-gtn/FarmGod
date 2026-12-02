local _, ns = ...
local L = ns.L

-- One bag in the game's menu bar (asked for on 2 Dec 2026). Forever's bag bar can't be folded: the
-- game hides its arrow (BagsBar.hideExpandToggle), so it's always the backpack, four bags and the
-- key ring. With this on, the backpack goes to the end of the micro menu, inside its frame, and the
-- rest come out over it while the mouse is on it or you carry a bag. It's still the game's own
-- button: its click (and Bagnon's), its tooltip and its free slots. On by default since 1.4.1:
-- off, nobody found it.
-- Nothing of Blizzard's is called or written here: no AddButton, no layoutIndex, no Layout(). Their
-- Edit Mode runs secure code, and an addon's value read there spreads to the action bars. Frames
-- are only moved, and hooks only look
local BAG_SCALE = 0.8 -- the bags are 45 px; the menu's buttons, 32 x 40
local SLOT_W, SLOT_H = 36, 40 -- the bag's place at the end of the menu
local GAP = 1
local BORDER = 8 -- how far the menu's frame (MicroMenu.BorderArt) goes round its buttons
local PAD = 2 -- between two bags, as on the game's bar
local HIDE_AFTER = 0.4 -- seconds after the mouse leaves them
local NEAR = 12 -- the mouse this close to the other bags still counts as on them
-- Addons that lay the bars out themselves: the bags are theirs
local BAR_ADDONS = { "Bartender4", "Dominos", "ElvUI", "NDui", "DragonflightUI" }
-- The game's bag bar after the backpack, in its order
local OTHER_BAGS = { "CharacterBag0Slot", "CharacterBag1Slot", "CharacterBag2Slot", "CharacterBag3Slot",
	"CharacterReagentBag0Slot", "KeyRingButton" }

local holder, flyout, hidden
local active, waiting, soon = false, false, false
local saved -- where it all was: { bar, level, bag, scale, others = { [button] = parent }, border = { l, t, r, b } }
local Place, LayOut

local function Loaded(name)
	local loaded = C_AddOns and C_AddOns.IsAddOnLoaded or IsAddOnLoaded
	return loaded and loaded(name) and true or false
end

-- Another addon that already lays out the game's bars
function ns.MenuBagClash()
	for _, name in ipairs(BAR_ADDONS) do
		if Loaded(name) then return name end
	end
end

-- The game's menu and bag bar as FarmGod knows them (Forever's, Mainline's)
local function GameHasIt()
	return MicroMenu and MicroMenuContainer and BagsBar and MainMenuBarBackpackButton and true or false
end

local function OtherBags()
	local list = {}
	for _, name in ipairs(OTHER_BAGS) do
		if _G[name] then list[#list + 1] = _G[name] end
	end
	return list
end

local function Blocked()
	return InCombatLockdown() and (BagsBar:IsProtected() or MainMenuBarBackpackButton:IsProtected() or MicroMenu:IsProtected())
end

-- The menu's last button, where the bag goes after
local function LastButton()
	local last, lastIndex
	for _, child in ipairs({ MicroMenu:GetChildren() }) do
		local index = child ~= holder and child.layoutIndex
		if type(index) == "number" and child:IsShown() and (not lastIndex or index > lastIndex) then
			last, lastIndex = child, index
		end
	end
	return last
end

-- Which way the menu grows (Edit Mode: its orientation, and the order default or reversed)
local function Growth()
	if MicroMenu.isHorizontal == false then return MicroMenu.layoutFramesGoingUp and "up" or "down" end
	return MicroMenu.layoutFramesGoingRight == false and "left" or "right"
end

-- The corners of the menu's frame as the game set them
local function BorderCorners(art)
	local corners = { -BORDER, BORDER, BORDER, -BORDER }
	local n = art.GetNumPoints and art:GetNumPoints()
	if type(n) ~= "number" or ns.IsSecret(n) then return corners end
	for i = 1, n do
		local point, _, _, x, y = art:GetPoint(i)
		if type(x) == "number" and type(y) == "number" and not ns.IsSecret(x) and not ns.IsSecret(y) then
			if point == "TOPLEFT" then corners[1], corners[2] = x, y
			elseif point == "BOTTOMRIGHT" then corners[3], corners[4] = x, y end
		end
	end
	return corners
end

-- The menu's frame, wider on the side it grows by so the bag is inside it (no growth: as it was)
local function Border(growth, size)
	local art = MicroMenu.BorderArt
	if not art or not saved then return end
	local left, top, right, bottom = unpack(saved.border)
	if growth == "right" then right = right + size
	elseif growth == "left" then left = left - size
	elseif growth == "down" then bottom = bottom - size
	elseif growth == "up" then top = top + size end
	art:ClearAllPoints()
	art:SetPoint("TOPLEFT", MicroMenu, "TOPLEFT", left, top)
	art:SetPoint("BOTTOMRIGHT", MicroMenu, "BOTTOMRIGHT", right, bottom)
end

-- A bag (or a quiver) on the cursor: you'll want a bag slot
local function Carrying()
	local kind, itemID = GetCursorInfo()
	if kind ~= "item" or type(itemID) ~= "number" or ns.IsSecret(itemID) then return false end
	local info = C_Item and C_Item.GetItemInfoInstant or GetItemInfoInstant
	local equipLoc = info and select(4, info(itemID))
	return equipLoc == "INVTYPE_BAG" or equipLoc == "INVTYPE_QUIVER"
end

local function Wanted()
	if Carrying() then return true end
	return holder:IsMouseOver() and true or flyout:IsMouseOver(NEAR, -NEAR, -NEAR, NEAR) and true or false
end

-- The other bags in a row in their frame, the first by the backpack's side, as on the game's bar.
-- False if the game shows none
LayOut = function()
	local previous, width, height = nil, 0, 0
	for _, button in ipairs(OtherBags()) do
		if button:GetParent() == flyout and button:IsShown() then
			button:ClearAllPoints()
			if previous then
				button:SetPoint("RIGHT", previous, "LEFT", -PAD, 0)
				width = width + PAD
			else
				button:SetPoint("RIGHT", flyout, "RIGHT", 0, 0)
			end
			width = width + (button:GetWidth() or 0)
			height = max(height, button:GetHeight() or 0)
			previous = button
		end
	end
	if not previous then return false end
	flyout:SetSize(width, height)
	-- Over the bag in the bottom half of the screen, under it in the top half, and on the side with
	-- room; beside it if the menu stands upright
	local x, y = holder:GetCenter()
	local ux, uy = UIParent:GetCenter()
	local right, top = true, false
	if type(x) == "number" and type(ux) == "number" and not ns.IsSecret(x) and not ns.IsSecret(ux) then
		local scale, uiScale = holder:GetEffectiveScale(), UIParent:GetEffectiveScale()
		right, top = x * scale > ux * uiScale, y * scale > uy * uiScale
	end
	flyout:ClearAllPoints()
	if MicroMenu.isHorizontal == false then
		if right then flyout:SetPoint("RIGHT", holder, "LEFT", -6, 0) else flyout:SetPoint("LEFT", holder, "RIGHT", 6, 0) end
	else
		local side = right and "RIGHT" or "LEFT"
		if top then
			flyout:SetPoint("TOP" .. side, holder, "BOTTOM" .. side, 0, -10)
		else
			flyout:SetPoint("BOTTOM" .. side, holder, "TOP" .. side, 0, 10)
		end
	end
	return true
end

local function ShowFlyout()
	if not active or not holder:IsShown() then return end
	if InCombatLockdown() and flyout:IsProtected() then return end
	if LayOut() then
		flyout.away = 0
		flyout:Show()
	end
end

-- The bag at the end of the menu, after its last button, and the frame round both
Place = function()
	if not active then return end
	if InCombatLockdown() and MainMenuBarBackpackButton:IsProtected() then
		waiting = true
		return
	end
	local last = LastButton()
	if not last or MicroMenu:GetParent() ~= MicroMenuContainer then
		-- A vehicle or a pet battle takes the menu elsewhere: the bag waits for it to come back
		holder:Hide()
		flyout:Hide()
		Border()
		return
	end
	local growth = Growth()
	holder:ClearAllPoints()
	if growth == "left" then
		holder:SetPoint("RIGHT", last, "LEFT", -GAP, 0)
	elseif growth == "down" then
		holder:SetPoint("TOP", last, "BOTTOM", 0, -GAP)
	elseif growth == "up" then
		holder:SetPoint("BOTTOM", last, "TOP", 0, GAP)
	else
		holder:SetPoint("LEFT", last, "RIGHT", GAP, 0)
	end
	holder:Show()
	Border(growth, ((growth == "left" or growth == "right") and SLOT_W or SLOT_H) + GAP)
	local bag = MainMenuBarBackpackButton
	if bag:GetParent() ~= holder then bag:SetParent(holder) end
	bag:SetScale(BAG_SCALE)
	bag:ClearAllPoints()
	bag:SetPoint("CENTER", holder, "CENTER", 0, 0)
	if flyout:IsShown() then LayOut() end
end

-- The game lays its bag bar out again (the Edit Mode, an item on the cursor): the backpack comes
-- back here at once, and the other bags a moment later, once the game is done with all of them
local function Rescue(_, _, relativeTo)
	if not active or relativeTo == holder then return end
	Place()
	if not soon then
		soon = true
		C_Timer.After(0, function()
			soon = false
			if active and flyout:IsShown() then LayOut() end
		end)
	end
end

local function Build()
	if holder then return end
	hidden = CreateFrame("Frame")
	hidden:Hide()
	holder = CreateFrame("Frame", "FarmGodMenuBag", MicroMenu)
	holder:SetSize(SLOT_W, SLOT_H)
	holder:Hide()
	flyout = CreateFrame("Frame", "FarmGodMenuBagFlyout", holder)
	flyout:SetScale(BAG_SCALE)
	flyout:SetFrameStrata("HIGH")
	flyout:Hide()
	local border = flyout:CreateTexture(nil, "BACKGROUND", nil, -3)
	border:SetAtlas("UI-HUD-ActionBar-Frame") -- the frame round the game's own bag bar
	border:SetPoint("TOPLEFT", -6, 6)
	border:SetPoint("BOTTOMRIGHT", 5, -5)
	flyout.border = border
	flyout:SetScript("OnUpdate", function(self, elapsed)
		if Wanted() then
			self.away = 0
			return
		end
		self.away = (self.away or 0) + elapsed
		if self.away >= HIDE_AFTER then self:Hide() end
	end)
	hooksecurefunc(MicroMenu, "Layout", Place)
	hooksecurefunc(MainMenuBarBackpackButton, "SetPoint", Rescue)
	MainMenuBarBackpackButton:HookScript("OnEnter", ShowFlyout)
end

local function TakeOver()
	Build()
	local bag = MainMenuBarBackpackButton
	saved = { bar = BagsBar:GetParent(), level = BagsBar:GetFrameLevel(), bag = bag:GetParent(), scale = bag:GetScale(),
		others = {}, border = MicroMenu.BorderArt and BorderCorners(MicroMenu.BorderArt) or nil }
	for _, button in ipairs(OtherBags()) do
		saved.others[button] = button:GetParent()
		button:SetParent(flyout)
	end
	BagsBar:SetParent(hidden)
	active = true
	Place()
end

-- The bag bar as the game lays it out (BagsBar:Layout), without calling it: the backpack at its
-- end, and each bag after the one before
local function Rechain()
	local bar, bag = BagsBar, MainMenuBarBackpackButton
	local padding = type(bar.bagPadding) == "number" and bar.bagPadding or 0
	local directions = Enum and Enum.BagsDirection or {}
	local point, relativePoint, x, y
	if bar.isHorizontal ~= false then
		if directions.Left == nil or bar.direction == directions.Left then
			point, relativePoint, x, y = "RIGHT", "LEFT", -padding, 0
		else
			point, relativePoint, x, y = "LEFT", "RIGHT", padding, 0
		end
	elseif bar.direction == directions.Up then
		point, relativePoint, x, y = "BOTTOM", "TOP", 0, padding
	else
		point, relativePoint, x, y = "TOP", "BOTTOM", 0, -padding
	end
	bag:ClearAllPoints()
	bag:SetPoint(point, bar, point)
	local previous = bag
	local toggle = BagBarExpandToggle
	if bar.hideExpandToggle == false and toggle then
		toggle:ClearAllPoints()
		toggle:SetPoint(point, bag, relativePoint)
		previous = toggle
	end
	for _, button in ipairs(OtherBags()) do
		if button:IsShown() then
			button:ClearAllPoints()
			button:SetPoint(point, previous, relativePoint, x, y)
			previous = button
		end
	end
end

local function GiveBack()
	active = false
	flyout:Hide()
	holder:Hide()
	for button, parent in pairs(saved.others) do button:SetParent(parent) end
	local bag = MainMenuBarBackpackButton
	bag:SetParent(saved.bag)
	bag:SetScale(saved.scale or 1)
	BagsBar:SetParent(saved.bar)
	if saved.level then BagsBar:SetFrameLevel(saved.level) end
	Border()
	Rechain()
	saved = nil
end

-- Into the menu or back, as the option says. False while a fight keeps the game's frames still
local function Apply()
	if not GameHasIt() then return true end
	local want = ns.db.bags.menu and not ns.MenuBagClash() or false
	if want == active then
		waiting = false
		return true
	end
	if Blocked() then
		waiting = true
		return false
	end
	waiting = false
	if want then TakeOver() else GiveBack() end
	return true
end

function ns.MenuBagActive()
	return active
end

function ns.SetMenuBag(on, quiet)
	local db = ns.db.bags
	if on == nil then on = not db.menu end
	db.menu = on and true or false
	local done = Apply()
	if not quiet then
		local clash = ns.MenuBagClash()
		if clash then
			ns.Print(format(L.MENUBAG_CLASH, clash))
		elseif not GameHasIt() then
			ns.Print(L.MENUBAG_NONE)
		elseif not done then
			ns.Print(L.MENUBAG_WAIT)
		else
			ns.Print(db.menu and L.MENUBAG_ON or L.MENUBAG_OFF)
		end
	end
	if ns.RefreshOptionsPage then ns.RefreshOptionsPage("errands") end
end

-- A line for the options: what's going on
function ns.MenuBagStatus()
	local clash = ns.MenuBagClash()
	if clash then return format(L.MENUBAG_CLASH, clash) end
	if not GameHasIt() then return L.MENUBAG_STATE_NONE end
	if waiting then return L.MENUBAG_STATE_WAIT end
	return active and L.MENUBAG_STATE_ON or L.MENUBAG_STATE_OFF
end

local events = CreateFrame("Frame")
ns.Listen(events, "PLAYER_LOGIN", "PLAYER_REGEN_ENABLED", "CURSOR_CHANGED")
events:SetScript("OnEvent", function(_, event)
	if event == "CURSOR_CHANGED" then
		if active and Carrying() then ShowFlyout() end
	elseif event == "PLAYER_LOGIN" or waiting then
		Apply()
		Place()
		-- Turned on by an update (or a first install): say where the bags went, and how to have them back
		if event == "PLAYER_LOGIN" and ns.menuBagNews and active then
			ns.menuBagNews = nil
			ns.Print(L.MENUBAG_NEWS)
		end
		if ns.RefreshOptionsPage then ns.RefreshOptionsPage("errands") end
	end
end)

ns.commands.bag = function() ns.SetMenuBag() end
ns.commands.bags = ns.commands.bag
ns.commands.bolsa = ns.commands.bag
ns.commands.bolsas = ns.commands.bag
