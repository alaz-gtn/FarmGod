local _, ns = ...
local L = ns.L

-- Grey items to a merchant: with a button next to the merchant's window, or by themselves when you
-- open it (if you want). One at a time, a moment apart, so the game takes them all
local STEP = 0.15
local queue, sold, earned, ticker
local merchantOpen = false
local button

local function ItemInfo(bag, slot)
	if C_Container and C_Container.GetContainerItemInfo then return C_Container.GetContainerItemInfo(bag, slot) end
end

local function NumSlots(bag)
	local n = C_Container and C_Container.GetContainerNumSlots and C_Container.GetContainerNumSlots(bag)
	if type(n) ~= "number" or ns.IsSecret(n) then return 0 end
	return n
end

ns.BagInfo, ns.BagSlots = ItemInfo, NumSlots

-- The last of the bags you carry: the backpack is 0, then the four bags and then the reagent bag,
-- which only takes materials (herbs, cloth, ore...). Forever has it: bag 5, where on 4 Dec 2026
-- the herbs and the cloth the mailbox button left behind were
function ns.LastBag()
	return NUM_TOTAL_EQUIPPED_BAG_SLOTS or ((NUM_BAG_SLOTS or 4) + (NUM_REAGENTBAG_SLOTS or 0))
end

-- The greys in your bags a merchant pays for: { bag, slot, id, count, value }, and their total
function ns.Greys()
	local list, total = {}, 0
	for bag = 0, ns.LastBag() do
		for slot = 1, NumSlots(bag) do
			local info = ItemInfo(bag, slot)
			if info and info.itemID and not info.isLocked and not info.hasNoValue then
				local quality = info.quality or ns.ItemQuality(info.itemID, info.hyperlink)
				local price = ns.VendorPrice(info.itemID)
				if quality == 0 and price and price > 0 then
					local count = info.stackCount or 1
					list[#list + 1] = { bag = bag, slot = slot, id = info.itemID, count = count, value = price * count }
					total = total + price * count
				end
			end
		end
	end
	return list, total
end

local function Use(bag, slot)
	if C_Container and C_Container.UseContainerItem then
		C_Container.UseContainerItem(bag, slot)
	elseif UseContainerItem then
		UseContainerItem(bag, slot)
	end
end

local function Stop()
	if ticker then ticker:Cancel() end
	ticker = nil
	if sold and sold > 0 then ns.Print(format(L.SOLD, sold, ns.Money(earned))) end
	queue, sold, earned = nil, nil, nil
	if ns.UpdateVendorButton then ns.UpdateVendorButton() end
end

function ns.SellGreys(quiet)
	if not merchantOpen or queue then return end
	local list = ns.Greys()
	if #list == 0 then
		if not quiet then ns.Print(L.NO_GREYS) end
		return
	end
	queue, sold, earned = list, 0, 0
	ticker = C_Timer.NewTicker(STEP, function()
		if not queue then return end
		if not merchantOpen then return Stop() end
		local one = table.remove(queue, 1)
		if one then
			-- Still the same item in that slot
			local info = ItemInfo(one.bag, one.slot)
			if info and info.itemID == one.id and not info.isLocked then
				Use(one.bag, one.slot)
				sold = sold + 1
				earned = earned + one.value
			end
		end
		if #queue == 0 then Stop() end
	end)
end

-- The button next to the merchant's window, with what the greys are worth
function ns.UpdateVendorButton()
	if not button then return end
	local list, total = ns.Greys()
	button:SetShown(merchantOpen and ns.db.vendor.button and #list > 0)
	button:SetText(format(L.SELL_BUTTON, ns.Money(total, true)))
	button.count, button.total = #list, total
end

local function Button()
	if button or not MerchantFrame then return end
	button = CreateFrame("Button", "FarmGodSellButton", MerchantFrame, "UIPanelButtonTemplate")
	button:SetSize(170, 24)
	button:SetPoint("TOPLEFT", MerchantFrame, "TOPRIGHT", 4, -32)
	button:SetScript("OnClick", function() ns.SellGreys() end)
	button:SetScript("OnEnter", function(self)
		GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
		GameTooltip:AddLine("FarmGod")
		GameTooltip:AddLine(format(L.SELL_TIP, self.count or 0, ns.Money(self.total or 0)), 1, 1, 1, true)
		GameTooltip:Show()
	end)
	button:SetScript("OnLeave", GameTooltip_Hide)
end

local events = CreateFrame("Frame")
ns.Listen(events, "MERCHANT_SHOW", "MERCHANT_CLOSED", "BAG_UPDATE_DELAYED")
events:SetScript("OnEvent", function(_, event)
	if event == "MERCHANT_SHOW" then
		merchantOpen = true
		Button()
		if ns.db.vendor.autoSell then ns.SellGreys(true) end
	elseif event == "MERCHANT_CLOSED" then
		merchantOpen = false
	end
	ns.UpdateVendorButton()
end)

ns.commands.sell = function() ns.SellGreys() end
ns.commands.vender = ns.commands.sell
