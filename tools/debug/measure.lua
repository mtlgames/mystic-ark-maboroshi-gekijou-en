-- Marker-only overlays. Use real message pointers and the original screen buffer and sprite renderer.
-- Scenes are cold boots via warp.lua. Do not use alongside the string viewer.
local bit = require('bit')
local ffi = require('ffi')
local function ptr(t, a)
  return ffi.cast(t, PCSX.getMemPtr() + bit.band(a, 0x1fffff))
end
local function addr(a) return ptr("uint32_t*", a)[0] end
local function words(a) return ptr("uint16_t*", a) end
local function shot(name)
  L.log("MEASURE " .. name)
  L.shot(name .. ".png")
end

if TEST == "events" then
  -- Replace the event stream after the first message. Run real page waits, portrait and choice commands.
  local start
  L.on_exec(0x36ed4, function()
    if start or L.frame < 7000 then return end
    local p = ptr("uint32_t*", PCSX.getRegisters().GPR.n.a0)
    if p[0] ~= 0x37000001 then return end
    start = L.frame
    ffi.copy(words(0xc5a08), words(0xb2664), 14) -- exercise [name] with the EXE field
    for i, cmd in ipairs({0x39000000, 0x3c000000, 0x37000002, 0x39000000,
        0x3c000000, 0x37000003, 0x39000000, 0x3c000000, 0x37000005, 0x39000000,
        0x3c000000, 0x45000000, 0x37000004, 0x39000000, 0x3c000000,
        0x37000009, 0x38003020}) do p[i] = cmd end
  end)
  local seen, waiting, pages = {}, nil, 0
  L.on_exec(0x36f84, function()
    if not start then return end
    local g = PCSX.getRegisters().GPR.n
    local pos = PCSX.getMemPtr()[0xbc3d6]
    local c = words(g.a2)[pos]
    local id = bit.band(g.s1, 4095)
    if c == 14 and not seen[pos] then
      seen[pos] = true
      pages = pages + 1
      waiting = {L.frame, 'page' .. pages}
    elseif c == 0 and not seen[500 + id] then
      seen[500 + id] = true
      waiting = {L.frame, 'slot' .. id}
    end
  end)
  L.on_frame(function(n)
    if waiting and n >= waiting[1] + 24 then
      shot(waiting[2])
      if waiting[2] == 'slot9' then L.stop() else L.press("circle", 4) end
      waiting = nil
    end
  end)
elseif TEST == "entry" then
  -- Show the other keyboard prompt (Back) after the normal Start confirmation.
  L.on_exec(0x7f088, function()
    if L.frame > 7380 then ptr("uint32_t*", PCSX.getRegisters().GPR.n.s3)[0] = 2 end
  end)
elseif TEST == "fields" or TEST == "cards" then
  -- Same coordinates as the menu, card and description call sites (docs/re/marker.md).
  local layouts = {
    fields = {
      {"list", {544,18,1}, {387,18,2}, {80,18,3}, {7,19,4}, {563,3,10}},
      {"ark", {64,18,1}, {720,7,10}},
      {"combine", {80,3,10}, {115,11,10}, {9,3,11}, {10,3,12}},
    },
  }
  local layoutsHere = layouts[TEST]
  local current = 1
  local drawn
  L.on_frame(function(n)
    if n == 7600 then
      local flags = ptr("uint32_t*", 0xc4908)
      flags[0x400],flags[0x81] = 0x11101,1
      for k=0,3 do flags[0x3d0+k] = 3+k end
    end
    if n == 8300 then
      local steps = TEST == "cards" and 2 or 3
      for i=1,steps do L.press("down",4) L.press("",40) end
      L.press("circle",4)
    end
    if n == 9000 and TEST == "cards" then L.press("circle",4) end
  end)
  L.on_exec(0x2c6a0, function()
    if L.frame < 9400 or not layoutsHere or not layoutsHere[current] then return end
    local grid = words(PCSX.getRegisters().GPR.n.s2 + 4)
    local sys = words(addr(0xbc3cc))
    ffi.fill(grid, 780)
    for j, field in ipairs(layoutsHere[current]) do
      if j > 1 then
        local id,x,y = unpack(field)
        local pos = 2 + sys[2+id]/2
        local col = x
        while sys[pos] ~= 0 do
          if sys[pos] == 13 then
            col,y = x,y+1
          else
            assert(col < 26 and y < 15)
            grid[y*26+col] = sys[pos]
            col = col+1
          end
          pos = pos+1
        end
      end
    end
    if current == 3 then
      grid[10*26+10] = 0x37
      grid[11*26+7] = 0x35
    end
    drawn = drawn or L.frame
  end)
  L.on_frame(function(n)
    if drawn and n > drawn + 6 then
      shot(layoutsHere[current][1])
      current, drawn = current+1, nil
      if not layoutsHere[current] then L.stop() end
    end
  end)
end
