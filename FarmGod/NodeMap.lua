local _, ns = ...
local L = ns.L

-- Where you've gathered: each vein and herb you take is noted where you stood, for every
-- character of the account. They show on the world map, with a route through them, and on the
-- minimap (and so on the HUD); the ones you emptied lately in grey, with how long ago, if it was
-- on the layer you're on. Off by default from 1.4.2: they're noted all the same
local MERGE = 0.004 -- map units: closer than this to a known node of the same kind, it's that one
local MAX_PER_MAP = 600
local MAX_ROUTE = 150 -- nodes; past this the route takes the ones gathered most
local WORLD_PIN, MINI_PIN = 14, 12
local MINI_EMPTY = 20 -- the hollow ring of one emptied lately, round the game's own dot
local FULL_YARDS = 25 -- a full one in front of you: the one emptied this close to you is back
local MEDIA = "Interface\\AddOns\\FarmGod\\media\\"
-- How many yards the minimap shows across, by zoom (0 the furthest)
local MINIMAP_YARDS = {
	outdoor = { [0] = 466 + 2 / 3, 400, 333 + 1 / 3, 266 + 2 / 3, 200, 133 + 1 / 3 },
	indoor = { [0] = 300, 240, 180, 120, 80, 50 },
}
local KIND_OF = { mining = "ore", herb = "herb" } -- the gathering cast → the kind of node
local ROUTE_COLOUR = { 0.95, 0.76, 0.31 }

local function Changed()
	if ns.RefreshNodeMap then ns.RefreshNodeMap() end
end

-- A call that can fail or answer with a secret: its answer, or nil
local function Ask(f, ...)
	if not f then return nil end
	local ok, a, b = pcall(f, ...)
	if not ok or ns.IsSecret(a) or ns.IsSecret(b) then return nil end
	return a, b
end

local function XY(pos)
	if type(pos) ~= "table" and type(pos) ~= "userdata" then return end
	local x, y
	if pos.GetXY then x, y = Ask(pos.GetXY, pos) else x, y = pos.x, pos.y end
	if type(x) ~= "number" or type(y) ~= "number" or ns.IsSecret(x) or ns.IsSecret(y) then return end
	return x, y
end

-- Where you stand: the map and the spot on it (0..1), or nothing (inside a dungeon)
function ns.PlayerSpot()
	if not (C_Map and C_Map.GetBestMapForUnit and C_Map.GetPlayerMapPosition) then return end
	local mapID = Ask(C_Map.GetBestMapForUnit, "player")
	if type(mapID) ~= "number" then return end
	local x, y = XY(Ask(C_Map.GetPlayerMapPosition, mapID, "player"))
	if not x or (x == 0 and y == 0) then return end
	return mapID, x, y
end

-- How many yards a map is across and down, from where its corners lie in the world
local sizes = {}
local function Vector(x, y)
	if CreateVector2D then return CreateVector2D(x, y) end
	return { x = x, y = y }
end
function ns.MapYards(mapID)
	if sizes[mapID] ~= nil then return sizes[mapID] or nil end
	sizes[mapID] = false
	if not (C_Map and C_Map.GetWorldPosFromMapPos) then return end
	local _, a = Ask(C_Map.GetWorldPosFromMapPos, mapID, Vector(0, 0))
	local _, b = Ask(C_Map.GetWorldPosFromMapPos, mapID, Vector(1, 1))
	local ax, ay = XY(a)
	local bx, by = XY(b)
	if not (ax and bx) then return end
	-- The world's x runs north and its y west: across the map is y, down it is x
	local size = { abs(ay - by), abs(ax - bx) }
	if size[1] <= 0 or size[2] <= 0 then return end
	sizes[mapID] = size
	return size
end

local function Nodes(mapID)
	return mapID and ns.db.nodes[mapID]
end

-- A vein or herb you've just gathered, noted where you stand. kind: ore | herb
function ns.NoteNode(kind, id, name)
	local mapID, x, y = ns.PlayerSpot()
	if not mapID then return end
	local list = ns.db.nodes[mapID]
	if not list then
		list = {}
		ns.db.nodes[mapID] = list
	end
	local now = time()
	for _, node in ipairs(list) do
		if node.kind == kind and abs(node.x - x) < MERGE and abs(node.y - y) < MERGE then
			node.n = (node.n or 1) + 1
			node.last = now
			node.id = id or node.id
			node.name = name or node.name
			Changed()
			return node
		end
	end
	local node = { x = floor(x * 10000 + 0.5) / 10000, y = floor(y * 10000 + 0.5) / 10000, kind = kind, id = id, name = name, n = 1,
		first = now, last = now }
	table.insert(list, node)
	-- Too many: the one gathered longest ago goes
	if #list > MAX_PER_MAP then
		local oldest = 1
		for i, other in ipairs(list) do
			if (other.last or 0) < (list[oldest].last or 0) then oldest = i end
		end
		table.remove(list, oldest)
	end
	Changed()
	return node
end

-- After a gathering cast: the node from the loot's source if there is one, or the cast alone
function ns.GatheredNode(gatherKind, guid)
	local kind = KIND_OF[gatherKind]
	if not kind then return end
	local node, id = ns.NodeOf(guid)
	if node and node.kind ~= kind then node, id = nil, nil end
	local name
	if guid and UnitGUID then
		local soft = Ask(UnitGUID, "softinteract")
		if soft == guid then
			name = Ask(UnitName, "softinteract")
			if type(name) ~= "string" then name = nil end
		end
	end
	return ns.NoteNode(kind, id, name)
end

function ns.NodeCount()
	local n, maps = 0, 0
	for _, list in pairs(ns.db.nodes) do
		if #list > 0 then maps = maps + 1 end
		n = n + #list
	end
	return n, maps
end

function ns.ClearNodes()
	wipe(ns.db.nodes)
	Changed()
end

-- Another layer: a vein or herb emptied on the last one is there again on this one. Forever says
-- when it moves you (SHARD_TRANSFER, in Notes.lua), and a login can put you on any layer; a
-- /reload keeps you on yours. Which layer it is can't be told (from game build 71037, 20 Nov 2026,
-- each creature's GUID carries a number of its own, LayerSwap measured), only since when
function ns.NewLayer()
	ns.db.layerSince = time()
	Changed()
end

-- How long ago you emptied it, if it was lately, on this layer and you haven't seen it full since:
-- minutes
local function RecentMinutes(node)
	local recent = ns.db.nodeMap.recent
	if recent <= 0 or not node.last or node.last < (ns.db.layerSince or 0) then return nil end
	if node.full and node.full >= node.last then return nil end
	local ago = time() - node.last
	if ago < recent * 60 then return floor(ago / 60) end
end

-- A vein or herb in front of you (the game's interact target) is full: the one of its kind you
-- emptied lately nearest to you, if it's close, has grown back (on 2 Dec 2026 one did in 4
-- minutes). Not in the first seconds after gathering it: a vein can be mined more than once, and
-- the game can still point at one that is going
function ns.NodeFull(kind)
	local mapID, px, py = ns.PlayerSpot()
	local list = Nodes(mapID)
	local yards = list and ns.MapYards(mapID)
	if not yards then return end
	local now, best, bestD = time(), nil, FULL_YARDS * FULL_YARDS
	for _, node in ipairs(list) do
		if node.kind == kind and RecentMinutes(node) and now - node.last >= 10 then
			local dx, dy = (node.x - px) * yards[1], (node.y - py) * yards[2]
			local d = dx * dx + dy * dy
			if d <= bestD then best, bestD = node, d end
		end
	end
	if not best then return end
	best.full = now
	Changed()
	return best
end

local function GatherMateLoaded()
	local loaded = C_AddOns and C_AddOns.IsAddOnLoaded or IsAddOnLoaded
	return loaded and loaded("GatherMate2") and true or false
end
ns.GatherMateLoaded = GatherMateLoaded

-- Veins and herbs as you want them lit (the Gathering tab)
local function KindOn(node)
	return ns.db.glow[node.kind] ~= false
end

-- A pin for it: the known ones (unless GatherMate2 draws those itself) and the ones emptied lately
local function Shows(node)
	if not KindOn(node) then return false end
	if RecentMinutes(node) then return true end
	return not GatherMateLoaded()
end

local function NodeIcon(node)
	local data = node.id and ns.NODES[node.id]
	if data and data[3] then
		local icon = ns.ItemIcon(data[3])
		if icon then return icon end
	end
	return ns.CategoryIcon(node.kind)
end

local function NodeName(node)
	if node.name then return node.name end
	local data = node.id and ns.NODES[node.id]
	if data and data[3] then return ns.ItemName(data[3]) end
	return L.GLOW_KIND[node.kind]
end

local function NodeTip(owner, node)
	GameTooltip:SetOwner(owner, "ANCHOR_RIGHT")
	GameTooltip:AddLine(NodeName(node))
	GameTooltip:AddLine(format(L.NODE_TIMES, node.n or 1), 1, 1, 1)
	if node.last then
		local ago = time() - node.last
		GameTooltip:AddLine(ago < 60 and L.NODE_LAST_NOW or format(L.NODE_LAST, ns.Ago(ago)), 0.6, 0.6, 0.6)
	end
	local data = node.id and ns.NODES[node.id]
	if data then
		local rank = ns.GatherRank(data[1])
		local colour = rank and ns.SkillUpColour(data[2], rank)
		GameTooltip:AddLine(format(L.NODE_SKILL, data[2]) .. (colour and "  ·  " .. L.GLOW_SKILL[colour] or ""), 0.6, 0.6, 0.6)
	end
	GameTooltip:Show()
end

-- A pin: a small square with the node's icon, greyed with its minutes when emptied lately. On the
-- minimap an emptied one is a hollow ring instead: the game marks a vein or herb that's there with
-- a dot, and the ring mustn't hide it (on 2 Dec 2026 the grey icon covered one that had grown back)
local function NewPin(parent, size, hollow)
	local pin = CreateFrame("Button", nil, parent)
	pin:SetSize(size, size)
	pin.size = size
	pin.icon = pin:CreateTexture(nil, "ARTWORK")
	pin.icon:SetAllPoints()
	pin.icon:SetTexCoord(0.08, 0.92, 0.08, 0.92)
	if hollow then
		pin.ring = pin:CreateTexture(nil, "ARTWORK")
		pin.ring:SetTexture(MEDIA .. "node_empty")
		pin.ring:SetAllPoints()
		pin.ring:SetVertexColor(0.8, 0.8, 0.8)
		pin.ring:Hide()
	end
	pin.ago = pin:CreateFontString(nil, "OVERLAY")
	ns.ThinFont(pin.ago, 10)
	pin.ago:SetPoint("TOP", pin, "BOTTOM", 0, -1)
	pin.ago:SetShadowOffset(1, -1)
	pin:SetScript("OnEnter", function(self) if self.node then NodeTip(self, self.node) end end)
	pin:SetScript("OnLeave", GameTooltip_Hide)
	return pin
end

local function PaintPin(pin, node)
	pin.node = node
	local minutes = RecentMinutes(node)
	pin.hollow = minutes ~= nil and pin.ring ~= nil
	pin.icon:SetShown(not pin.hollow)
	if pin.ring then pin.ring:SetShown(pin.hollow) end
	if pin.ring and pin.size then
		local size = pin.hollow and MINI_EMPTY or pin.size
		pin:SetSize(size, size)
	end
	pin.icon:SetTexture(NodeIcon(node))
	if pin.icon.SetDesaturated then pin.icon:SetDesaturated(minutes ~= nil) end
	pin:SetAlpha((minutes and not pin.hollow) and 0.6 or 1)
	pin.ago:SetText(minutes and format(L.NODE_AGO, minutes) or "")
	pin.ago:SetShown(minutes ~= nil)
	pin:Show()
end

-- The route: a loop through the map's nodes, the nearest next and then untangled (2-opt)
local routes = {} -- by map: { version, order }
local version = 0
function ns.NodeRoute(mapID)
	local list = Nodes(mapID)
	if not list then return {} end
	local cached = routes[mapID]
	if cached and cached.version == version then return cached.order end
	local points = {}
	for _, node in ipairs(list) do
		if KindOn(node) then points[#points + 1] = node end
	end
	if #points > MAX_ROUTE then
		table.sort(points, function(a, b) return (a.n or 1) > (b.n or 1) end)
		for i = #points, MAX_ROUTE + 1, -1 do points[i] = nil end
	end
	local yards = ns.MapYards(mapID) or { 1, 1 }
	local function D(a, b)
		local dx, dy = (a.x - b.x) * yards[1], (a.y - b.y) * yards[2]
		return math.sqrt(dx * dx + dy * dy)
	end
	local order = {}
	if #points > 0 then
		local left = {}
		for i = 2, #points do left[i - 1] = points[i] end
		order[1] = points[1]
		while #left > 0 do
			local at, best, bestD = order[#order], 1, math.huge
			for i, p in ipairs(left) do
				local d = D(at, p)
				if d < bestD then best, bestD = i, d end
			end
			order[#order + 1] = table.remove(left, best)
		end
		-- 2-opt: turn round any stretch that makes the loop shorter
		local n = #order
		for _ = 1, 8 do
			local better = false
			for i = 1, n - 2 do
				for j = i + 2, n do
					local a, b, c, d = order[i], order[i + 1], order[j], order[j % n + 1]
					if a ~= d and D(a, c) + D(b, d) < D(a, b) + D(c, d) - 0.01 then
						local lo, hi = i + 1, j
						while lo < hi do
							order[lo], order[hi] = order[hi], order[lo]
							lo, hi = lo + 1, hi - 1
						end
						better = true
					end
				end
			end
			if not better then break end
		end
	end
	routes[mapID] = { version = version, order = order }
	return order
end

-- The world map: pins and the route on its canvas
local world, worldPins, worldLines = nil, {}, {}
local function Canvas()
	if not WorldMapFrame then return end
	if WorldMapFrame.GetCanvas then
		local canvas = Ask(WorldMapFrame.GetCanvas, WorldMapFrame)
		if canvas then return canvas end
	end
	return WorldMapFrame.ScrollContainer and WorldMapFrame.ScrollContainer.Child
end

local function DrawWorld()
	if not world then return end
	for _, pin in ipairs(worldPins) do pin:Hide() end
	for _, line in ipairs(worldLines) do line:Hide() end
	local db = ns.db.nodeMap
	if not (WorldMapFrame and WorldMapFrame:IsShown()) then return end
	local mapID = WorldMapFrame.GetMapID and Ask(WorldMapFrame.GetMapID, WorldMapFrame)
	local list = Nodes(mapID)
	if not list then return end
	local canvas = world:GetParent()
	local w, h = canvas:GetWidth() or 0, canvas:GetHeight() or 0
	if ns.IsSecret(w) or ns.IsSecret(h) or w <= 0 or h <= 0 then return end
	local scale = canvas.GetScale and canvas:GetScale() or 1
	if ns.IsSecret(scale) or not scale or scale <= 0 then scale = 1 end
	world.drawnScale = scale
	if db.route and world.CreateLine then
		local order = ns.NodeRoute(mapID)
		if #order > 2 then
			for i, a in ipairs(order) do
				local b = order[i % #order + 1]
				local line = worldLines[i]
				if not line then
					line = world:CreateLine(nil, "ARTWORK")
					worldLines[i] = line
				end
				line:SetColorTexture(ROUTE_COLOUR[1], ROUTE_COLOUR[2], ROUTE_COLOUR[3], 0.45)
				line:SetThickness(2 / scale)
				line:SetStartPoint("TOPLEFT", canvas, a.x * w, -a.y * h)
				line:SetEndPoint("TOPLEFT", canvas, b.x * w, -b.y * h)
				line:Show()
			end
		end
	end
	if not db.world then return end
	local used = 0
	for _, node in ipairs(list) do
		if Shows(node) then
			used = used + 1
			local pin = worldPins[used]
			if not pin then
				pin = NewPin(world, WORLD_PIN)
				worldPins[used] = pin
			end
			pin:SetSize(WORLD_PIN / scale, WORLD_PIN / scale)
			pin:ClearAllPoints()
			pin:SetPoint("CENTER", canvas, "TOPLEFT", node.x * w, -node.y * h)
			PaintPin(pin, node)
		end
	end
end
ns.DrawWorldNodes = DrawWorld

local function HookWorldMap()
	if world or not WorldMapFrame then return end
	local canvas = Canvas()
	if not canvas then return end
	world = CreateFrame("Frame", nil, canvas)
	world:SetAllPoints(canvas)
	if world.SetFrameLevel and canvas.GetFrameLevel then world:SetFrameLevel((canvas:GetFrameLevel() or 1) + 50) end
	WorldMapFrame:HookScript("OnShow", DrawWorld)
	if hooksecurefunc and WorldMapFrame.OnMapChanged then hooksecurefunc(WorldMapFrame, "OnMapChanged", DrawWorld) end
	-- Zooming changes the canvas' scale: the pins keep their size on screen
	world:SetScript("OnUpdate", function(self)
		local scale = canvas.GetScale and canvas:GetScale() or 1
		if not ns.IsSecret(scale) and scale ~= self.drawnScale then DrawWorld() end
	end)
end

-- The minimap (and the HUD, which is the minimap): the nodes around you
local mini = CreateFrame("Frame", nil, Minimap)
mini:SetAllPoints(Minimap)
if mini.SetFrameLevel and Minimap.GetFrameLevel then mini:SetFrameLevel((Minimap:GetFrameLevel() or 1) + 5) end
local miniPins = {}

local function MinimapYards()
	local zoom = Minimap.GetZoom and Ask(Minimap.GetZoom, Minimap) or 0
	local indoors = IsIndoors and Ask(IsIndoors) or false
	local across = MINIMAP_YARDS[indoors and "indoor" or "outdoor"]
	return across[zoom] or across[0]
end

local function DrawMinimap()
	local db = ns.db.nodeMap
	local used = 0
	local mapID, px, py = ns.PlayerSpot()
	local list = db.minimap and Nodes(mapID)
	local yards = list and ns.MapYards(mapID)
	if list and yards then
		local width = Minimap:GetWidth() or 0
		if ns.IsSecret(width) then width = 0 end
		local radius = width / 2
		local scale = width / MinimapYards()
		local facing = 0
		if GetCVar and GetCVar("rotateMinimap") == "1" and GetPlayerFacing then
			local f = Ask(GetPlayerFacing)
			if type(f) == "number" then facing = f end
		end
		local cos, sin = math.cos(facing), math.sin(facing)
		for _, node in ipairs(list) do
			if Shows(node) then
				-- Yards east and north of you, turned with you when the minimap rotates
				local east, north = (node.x - px) * yards[1], -(node.y - py) * yards[2]
				local x, y = east * cos + north * sin, -east * sin + north * cos
				x, y = x * scale, y * scale
				if x * x + y * y <= (radius - MINI_PIN / 2) ^ 2 then
					used = used + 1
					local pin = miniPins[used]
					if not pin then
						pin = NewPin(mini, MINI_PIN, true)
						miniPins[used] = pin
					end
					pin:ClearAllPoints()
					pin:SetPoint("CENTER", Minimap, "CENTER", x, y)
					PaintPin(pin, node)
					-- On the HUD, in the middle of the screen, the mouse goes through them; and through a
					-- ring, to the game's dot and its tooltip
					pin:EnableMouse(not (ns.HudShown and ns.HudShown()) and not pin.hollow)
				end
			end
		end
	end
	for i = used + 1, #miniPins do
		miniPins[i]:Hide()
		miniPins[i].node = nil
	end
	return used
end
ns.DrawMinimapNodes = DrawMinimap

local since = 0
mini:SetScript("OnUpdate", function(_, elapsed)
	since = since + (elapsed or 0)
	if since < 0.1 then return end
	since = 0
	DrawMinimap()
end)

function ns.RefreshNodeMap()
	version = version + 1
	DrawMinimap()
	DrawWorld()
end

local events = CreateFrame("Frame")
ns.Listen(events, "PLAYER_LOGIN", "ADDON_LOADED", "PLAYER_ENTERING_WORLD", "PLAYER_SOFT_INTERACT_CHANGED")
events:SetScript("OnEvent", function(_, event, isLogin, isReload)
	if event == "PLAYER_ENTERING_WORLD" then
		if isLogin == true and isReload ~= true then ns.NewLayer() end
		return
	elseif event == "PLAYER_SOFT_INTERACT_CHANGED" then
		local node = ns.NodeOf(Ask(UnitGUID, "softinteract"))
		if node then ns.NodeFull(node.kind) end
		return
	end
	-- The world map can be loaded later than FarmGod
	HookWorldMap()
end)

local function Command(rest)
	rest = strlower(strtrim(rest or ""))
	if rest == "clear" or rest == "borrar" then
		ns.ClearNodes()
		ns.Print(L.NODES_CLEARED)
		return
	end
	local n, maps = ns.NodeCount()
	ns.Print(format(L.NODES_COUNT, n, maps))
end
ns.commands.nodes = Command
ns.commands.nodos = Command
