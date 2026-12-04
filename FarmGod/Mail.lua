local _, ns = ...
local L = ns.L

-- What you gather, to your bank character: a button next to the mailbox sends the families you
-- choose to the character you name, up to 12 items a letter, one letter a click. Nothing bound to
-- you, nothing locked. From every bag you carry, the reagent bag too
local mailOpen, sending
local button

local function MaxAttach()
	return ATTACHMENTS_MAX_SEND or 12
end

function ns.MailRecipient()
	local to = strtrim(ns.db.mail.to or "")
	if to == "" then return nil end
	return to
end

local function IsMe(to)
	local me = UnitName("player")
	if type(me) ~= "string" or ns.IsSecret(me) then return false end
	to = strlower(to)
	return to == strlower(me) or to:match("^([^%-]+)%-") == strlower(me)
end

-- What would go: { bag, slot, id, count }
function ns.MailItems()
	local list = {}
	local families = ns.db.mail.families
	for bag = 0, ns.LastBag() do
		for slot = 1, ns.BagSlots(bag) do
			local info = ns.BagInfo(bag, slot)
			if info and info.itemID and not info.isBound and not info.isLocked then
				local quality = info.quality or ns.ItemQuality(info.itemID, info.hyperlink)
				if families[ns.Classify(info.itemID, quality)] then
					list[#list + 1] = { bag = bag, slot = slot, id = info.itemID, count = info.stackCount or 1 }
				end
			end
		end
	end
	return list
end

local function Pickup(bag, slot)
	if C_Container and C_Container.PickupContainerItem then
		C_Container.PickupContainerItem(bag, slot)
	elseif PickupContainerItem then
		PickupContainerItem(bag, slot)
	end
end

-- One letter with up to 12 of them
function ns.SendToBank()
	local to = ns.MailRecipient()
	if not to then
		ns.Print(L.MAIL_NO_TO)
		if ns.ToggleOptions then ns.ToggleOptions("errands") end
		return
	end
	if not mailOpen then
		ns.Print(L.MAIL_NOT_OPEN)
		return
	end
	if sending then return end
	if IsMe(to) then
		ns.Print(L.MAIL_SELF)
		return
	end
	local list = ns.MailItems()
	if #list == 0 then
		ns.Print(L.MAIL_NOTHING)
		return
	end
	-- The letter page of the mailbox, empty
	if MailFrameTab2 and MailFrameTab_OnClick then pcall(MailFrameTab_OnClick, MailFrameTab2, 2) end
	if ClearSendMail then ClearSendMail() end
	local n = 0
	for _, item in ipairs(list) do
		if n >= MaxAttach() then break end
		ClearCursor()
		Pickup(item.bag, item.slot)
		n = n + 1
		ClickSendMailItemButton(n)
	end
	ClearCursor()
	sending = { n = n, left = #list - n, to = to }
	SendMail(to, L.MAIL_SUBJECT, "")
	ns.UpdateMailButton()
end

function ns.UpdateMailButton()
	if not button then return end
	button:SetShown(mailOpen and ns.db.mail.button)
	local to = ns.MailRecipient()
	local list = ns.MailItems()
	button:SetText(to and format(L.MAIL_BUTTON, to, #list) or L.MAIL_BUTTON_NONE)
	button.count = #list
	if button.SetEnabled then button:SetEnabled(sending == nil and (to == nil or #list > 0)) end
end

local function Button()
	if button or not MailFrame then return end
	button = CreateFrame("Button", "FarmGodMailButton", MailFrame, "UIPanelButtonTemplate")
	button:SetSize(190, 24)
	button:SetPoint("TOPLEFT", MailFrame, "TOPRIGHT", 4, -32)
	button:SetScript("OnClick", function() ns.SendToBank() end)
	button:SetScript("OnEnter", function(self)
		GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
		GameTooltip:AddLine("FarmGod")
		local families = {}
		for _, key in ipairs(ns.CATEGORY_ORDER) do
			if ns.db.mail.families[key] then families[#families + 1] = L.CATEGORY[key] end
		end
		GameTooltip:AddLine(format(L.MAIL_TIP, table.concat(families, ", "), MaxAttach()), 1, 1, 1, true)
		GameTooltip:Show()
	end)
	button:SetScript("OnLeave", GameTooltip_Hide)
end

local events = CreateFrame("Frame")
ns.Listen(events, "MAIL_SHOW", "MAIL_CLOSED", "MAIL_SEND_SUCCESS", "MAIL_FAILED", "BAG_UPDATE_DELAYED")
events:SetScript("OnEvent", function(_, event)
	if event == "MAIL_SHOW" then
		mailOpen = true
		Button()
	elseif event == "MAIL_CLOSED" then
		mailOpen, sending = false, nil
	elseif event == "MAIL_SEND_SUCCESS" and sending then
		ns.Print(sending.left > 0 and format(L.MAIL_SENT_MORE, sending.n, sending.to, sending.left) or format(L.MAIL_SENT, sending.n, sending.to))
		sending = nil
	elseif event == "MAIL_FAILED" and sending then
		ns.Print(L.MAIL_FAILED)
		sending = nil
	end
	ns.UpdateMailButton()
end)

ns.commands.bank = function() ns.SendToBank() end
ns.commands.banco = ns.commands.bank
