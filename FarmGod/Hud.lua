local _, ns = ...
local L = ns.L

-- The gathering HUD: the minimap big in the middle of the screen, see-through, so the nodes it
-- tracks (and GatherMate2's, which place themselves by the minimap's size) lie around you where
-- they are. The minimap is taken out of its corner while the HUD is on and put back as it was:
-- parent, points, size, scale, alpha, layer, mouse and mask. Its buttons are hidden meanwhile
local MEDIA = "Interface\\AddOns\\FarmGod\\media\\"
-- The map under the nodes: none, faint or all of it (the mask decides how much of it shows)
local MASKS = { hidden = MEDIA .. "hud_hidden", faint = MEDIA .. "hud_faint", map = MEDIA .. "hud_round" }
-- The minimap's own mask when the game can't say which it had
local DEFAULT_MASK = "Interface\\Masks\\CircleMaskScalable"
-- Children of the minimap hidden while the HUD is on: buttons of the game and of addons (by name).
-- GatherMate2's pins and the like are left alone: they are what the HUD is for
local BUTTONS = { "^LibDBIcon10_", "^FarmGodMinimapButton", "^MiniMap", "^Minimap", "^GameTimeFrame", "^TimeManagerClockButton",
	"^QueueStatus", "^ExpansionLandingPage", "^GarrisonLandingPage" }
local COMPASS = { N = 0, E = 90, S = 180, W = 270 }

BINDING_HEADER_FARMGOD = "FarmGod"
BINDING_NAME_FARMGOD_HUD = L.BIND_HUD
BINDING_NAME_FARMGOD_SWAP = L.BIND_SWAP

local hud = CreateFrame("Frame", "FarmGodHud", UIParent)
hud:SetAllPoints(UIParent)
hud:SetFrameStrata("BACKGROUND")
hud:EnableMouse(false)
hud:Hide()

local saved -- the minimap as it was
local hidden = {} -- what the HUD hid, to show again
local letters = {}
for letter in pairs(COMPASS) do
	local fs = hud:CreateFontString(nil, "OVERLAY")
	ns.ThinFont(fs, 18)
	fs:SetShadowOffset(1, -1)
	fs:SetShadowColor(0, 0, 0, 1)
	fs:SetText(L.COMPASS[letter])
	fs:SetTextColor(letter == "N" and 1 or 0.85, letter == "N" and 0.82 or 0.85, letter == "N" and 0.2 or 0.85)
	letters[letter] = fs
end

function ns.HudShown()
	return hud:IsShown()
end

local function Matches(name)
	if type(name) ~= "string" then return false end
	for _, pattern in ipairs(BUTTONS) do
		if name:match(pattern) then return true end
	end
	return false
end

-- The letters around the edge; turning with you when the minimap rotates
local facing = 0
local function PlaceCompass()
	local db = ns.db.hud
	local radius = (Minimap:GetWidth() or 0) / 2 * 0.92
	local rotate = GetCVar and GetCVar("rotateMinimap") == "1"
	if rotate and GetPlayerFacing then
		local f = GetPlayerFacing()
		if type(f) == "number" and not ns.IsSecret(f) then facing = f end
	end
	for letter, fs in pairs(letters) do
		fs:SetShown(db.compass)
		-- The facing turns anticlockwise (west is a quarter turn): facing west, north is on your right
		local angle = math.rad(COMPASS[letter]) + (rotate and facing or 0)
		fs:ClearAllPoints()
		fs:SetPoint("CENTER", Minimap, "CENTER", math.sin(angle) * radius, math.cos(angle) * radius)
	end
end

hud:SetScript("OnUpdate", function()
	if ns.db.hud.compass and GetCVar and GetCVar("rotateMinimap") == "1" then PlaceCompass() end
end)

local function ApplyLook()
	local db = ns.db.hud
	local size = (UIParent:GetHeight() or 768) * db.size / 100
	Minimap:SetSize(size, size)
	Minimap:SetAlpha(db.alpha / 100)
	Minimap:SetMaskTexture(MASKS[db.background] or MASKS.hidden)
	PlaceCompass()
end

-- Refresh the HUD after an option changes
function ns.UpdateHud()
	if hud:IsShown() then ApplyLook() end
end

local function Open()
	local points = {}
	for i = 1, Minimap:GetNumPoints() do points[i] = { Minimap:GetPoint(i) } end
	saved = {
		parent = Minimap:GetParent(), points = points, width = Minimap:GetWidth(), height = Minimap:GetHeight(),
		scale = Minimap:GetScale(), alpha = Minimap:GetAlpha(), strata = Minimap:GetFrameStrata(),
		mouse = Minimap:IsMouseEnabled(), wheel = Minimap.IsMouseWheelEnabled and Minimap:IsMouseWheelEnabled(),
		mask = Minimap.GetMaskTexture and Minimap:GetMaskTexture() or nil,
		cluster = MinimapCluster and MinimapCluster:IsShown(),
	}
	wipe(hidden)
	if ns.db.hud.hideButtons then
		for _, child in ipairs({ Minimap:GetChildren() }) do
			if child:IsShown() and Matches(child:GetName()) then
				child:Hide()
				hidden[#hidden + 1] = child
			end
		end
	end
	hud:Show()
	Minimap:SetParent(hud)
	Minimap:ClearAllPoints()
	Minimap:SetPoint("CENTER", hud, "CENTER", 0, 0)
	Minimap:SetScale(1)
	Minimap:SetFrameStrata("BACKGROUND")
	Minimap:EnableMouse(false)
	if Minimap.EnableMouseWheel then Minimap:EnableMouseWheel(false) end
	-- The corner the minimap leaves: its border and zone text go too (some clients guard it)
	if MinimapCluster then pcall(MinimapCluster.Hide, MinimapCluster) end
	ApplyLook()
end

local function Close()
	if not saved then return end
	Minimap:SetParent(saved.parent)
	Minimap:ClearAllPoints()
	for _, p in ipairs(saved.points) do Minimap:SetPoint(unpack(p)) end
	Minimap:SetSize(saved.width, saved.height)
	Minimap:SetScale(saved.scale)
	Minimap:SetAlpha(saved.alpha)
	Minimap:SetFrameStrata(saved.strata)
	Minimap:EnableMouse(saved.mouse)
	if Minimap.EnableMouseWheel and saved.wheel ~= nil then Minimap:EnableMouseWheel(saved.wheel) end
	Minimap:SetMaskTexture(saved.mask or DEFAULT_MASK)
	if MinimapCluster and saved.cluster then pcall(MinimapCluster.Show, MinimapCluster) end
	for _, child in ipairs(hidden) do child:Show() end
	wipe(hidden)
	saved = nil
	hud:Hide()
end

function ns.ToggleHud(on)
	if on == nil then on = not hud:IsShown() end
	if on == hud:IsShown() then return end
	if on then Open() else Close() end
	if ns.RefreshOptionsPage then ns.RefreshOptionsPage("gather") end
end
FarmGod_ToggleHud = function() ns.ToggleHud() end -- for its key binding

local events = CreateFrame("Frame")
ns.Listen(events, "PLAYER_REGEN_DISABLED", "PLAYER_LOGOUT")
events:SetScript("OnEvent", function(_, event)
	if event == "PLAYER_REGEN_DISABLED" then
		if ns.db.hud.combatClose then ns.ToggleHud(false) end
	else
		ns.ToggleHud(false) -- the minimap goes back before the game saves where it is
	end
end)

ns.commands.hud = function() ns.ToggleHud() end
