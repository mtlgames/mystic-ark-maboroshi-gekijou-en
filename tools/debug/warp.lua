-- Debug warp: cold boot, walk to the first field scene, then do what the game's leftover ROOM-SELECT menu does
-- (handler 0x323E4). SCENE = "rMM_NN" (major 0-5, minor 0-31). Notes: docs/re/debug.md.
--   emu.py CUE --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='r01_00'" --frames 16000 --sheet
local bit = require("bit")
local ffi = require("ffi")

local GAME_PTR = 0xBC39C          -- $gp (0xBBC44) + 0x758
-- theatre scene, player in control. WARP_AT=60 when the run starts from a state saved there (tools/tour.py)
local WARP_FRAME = WARP_AT or 6000

local function ptr32(a)
  if bit.band(a, 0x1fff0000) == 0x1f800000 then  -- the game struct pointer is in the scratchpad
    return ffi.cast("uint32_t*", PCSX.getScratchPtr() + bit.band(a, 0x3ff))
  end
  return ffi.cast("uint32_t*", PCSX.getMemPtr() + bit.band(a, 0x1fffff))
end
local function r32(a) return ptr32(a)[0] end
local function r8(a) return PCSX.getMemPtr()[bit.band(a, 0x1fffff)] end

-- world struct (+0x88) holds the loaded room per slot, control struct (+0x90) takes the request
local function structs()
  local g = r32(GAME_PTR)
  if g == 0 then return end
  return r32(g + 0x88), r32(g + 0x90)
end

local function current_room()
  local world = structs()
  if not world or world == 0 then return end
  local slot = world + r8(world + 0xC4) * 0x41F6C + 0x40000
  return r8(slot + 0x7108), r8(slot + 0x710A)
end

local function warp(major, minor)
  local world, ctl = structs()
  ffi.cast("uint16_t*", ptr32(ctl + 0x40014))[0] = major
  ffi.cast("uint16_t*", ptr32(ctl + 0x40016))[0] = minor
  PCSX.getMemPtr()[bit.band(world + 0xC5, 0x1fffff)] = 1
  PCSX.getMemPtr()[bit.band(world + 0xC6, 0x1fffff)] = 1
  ptr32(ctl + 0x40000)[0] = 0
end

local function route(steps)  -- "frames button;..." ("-" = none), queued after what is already queued
  for frames, button in steps:gmatch("(%d+) ([%a%-]+)") do
    L.press(button == "-" and "" or button, tonumber(frames))
  end
end

local TITLE = "4000 -;6 start;200 -;6 start;200 -"
local THEATRE = TITLE .. ";6 left;40 -;6 circle"
local NAME = THEATRE .. ";1500 -;30 up;10 -;6 circle;200 -;6 circle;200 -;30 left;10 -;6 circle"
-- Screens with no room id: proven by the game creating the screen's task (screens.tsv, needs --debugger).
local SCREENS = {
  s_title = TITLE,
  s_continue = TITLE .. ";6 circle",
  s_theatre = THEATRE,
  s_name = NAME,
  s_intro = NAME .. ";800 -;6 start;200 -;6 circle;200 -;6 circle",
}

local major, minor, menu
if SCREENS[SCENE] then
  route(SCREENS[SCENE])
  local done = false
  L.on_exec(0x1415c, function()  -- create_task(.., a3 = task id)
    if not done and PCSX.getRegisters().GPR.n.a3 == SCENE_FLAG then
      done = true
      L.log("SCENE_OK " .. SCENE)
    end
  end)
elseif SCENE and SCENE ~= "" then
  -- rMM_NN loads a room; m_rMM_NN also opens the field menu in it; e_rMM_NN clicks through its events
  -- (e_r04_04: ending narration, epilogue, staff roll); c_rMM_NN starts the card game there (needs --debugger)
  -- k_rMM_NN shows the room's act card (needs --debugger)
  menu, major, minor = SCENE:match("^([meck]?_?)r(%d%d)_(%d%d)$")
  major, minor = tonumber(major), tonumber(minor)
  if not major then error("warp.lua: unknown scene " .. SCENE) end
  if NEWGAME then  -- pick a name, start, and click through the intro: an initialised game, warp much later
    route(NAME .. ";800 -;6 start;200 -;6 circle;200 -;6 circle")
    for _ = 1, 250 do route("60 -;4 circle") end
    WARP_FRAME = 27000
  elseif not WARP_AT then
    route(THEATRE)
  end
elseif SCENE_FLAG then
  -- no SCENE (scene_states.py --sav-cases): report the given RAM byte
  local seen = false
  L.on_frame(function(n)
    local now = PCSX.getMemPtr()[bit.band(SCENE_FLAG, 0x1fffff)] == SCENE_VAL
    if now ~= seen then
      L.log((now and "SCENE_OK " or "SCENE_FAIL ") .. "- frame " .. n)
      seen = now
    end
  end)
end

-- The card game is a task no room starts on a warp: call the save-screen command (0x3D060) by redirecting one
-- flag-getter return, then swap the screen it creates for the card game (0x673EC, id 0x6D, byte +0x24 = mode 1).
if menu == "c_" then
  local back, called, spawned, moded
  L.on_exec(0x38F8C, function()
    local g = PCSX.getRegisters().GPR.n
    if called or L.frame < WARP_FRAME + 1500 then return end
    if r32(0xC4908 + 4 * g.a0) ~= 0 then return end
    called, back = true, g.ra
    g.ra = 0x3D060
  end)
  L.on_exec(0x3D060, function()
    if back then PCSX.getRegisters().GPR.n.ra, back = back, nil end
  end)
  L.on_exec(0x1415c, function()
    local g = PCSX.getRegisters().GPR.n
    if called and not spawned and g.a2 == 0x7a070 then
      spawned = true
      g.a2, g.a3 = 0x673ec, 0x6d
    end
  end)
  L.on_exec(0x673ec, function()
    if not moded then
      moded = true
      PCSX.getMemPtr()[bit.band(PCSX.getRegisters().GPR.n.a0 + 0x24, 0x1fffff)] = 1
      L.log("SCENE_OK " .. SCENE)
    end
  end)
end

-- Act card: room command 0xBA (part 2, section 11: u32 count, 32-byte records, u16 op at +4), run by 0x37610(a0 -> u16
-- index), which creates task 0x3E. Called here by redirecting one flag-getter return, as for the card game. A room
-- whose data holds a card picture but no such command (r01_03, r03_03: never shown by the game) gets one in RAM.
if menu == "k_" then
  local index = ({r03_04 = 48})[SCENE:sub(3)] or 0
  local back, called
  L.on_exec(0x38F8C, function()
    if called or L.frame < WARP_FRAME + 900 then return end
    local g = PCSX.getRegisters().GPR.n
    called, back = true, g.ra
    g.ra = 0x37610
  end)
  L.on_exec(0x37610, function()
    if not back then return end
    local g = PCSX.getRegisters().GPR.n
    ffi.cast("uint16_t*", ptr32(g.sp - 0x400))[0] = index
    g.a0, g.ra, back = g.sp - 0x400, back, nil
  end)
  L.on_exec(0x3765C, function()
    local at = PCSX.getRegisters().GPR.n.v0
    local op = ffi.cast("uint16_t*", ptr32(at + 4 + 32 * index)) + 2
    if called and op[0] ~= 0xBA then
      ptr32(at)[0] = math.max(r32(at), 1)
      op[0], op[1] = 0xBA, 6
    end
  end)
  L.on_exec(0x1415c, function()
    if called and PCSX.getRegisters().GPR.n.a3 == 0x3e then L.log("SCENE_OK " .. SCENE) end
  end)
end

local warped, last = false, nil
L.on_frame(function(n)
  if not major then return end
  if menu == "m_" and n == WARP_FRAME + 1800 then route("6 triangle") end
  if menu == "e_" and n > WARP_FRAME + 500 and n % 60 == 0 and L.route_done() then L.press("circle", 4) end
  if not warped then
    local _, ctl = structs()
    -- VIA='rMM_NN' loads that room first, for a room that dies when entered straight from the theatre
    if VIA and n == WARP_FRAME then
      local a, b = VIA:match("^r(%d%d)_(%d%d)$")
      warp(tonumber(a), tonumber(b))
    end
    if n >= WARP_FRAME + (VIA and 1800 or 0) and ctl and ctl ~= 0 and r32(ctl + 0x40000) < 2 then
      warp(major, minor)
      warped = true
      L.log("WARP " .. SCENE .. " frame " .. n)
    end
    return
  end
  local a, b = current_room()
  -- reached once is enough: many rooms' events move on to another room by themselves
  if menu ~= "c_" and menu ~= "k_" and not last and a == major and b == minor then
    L.log("SCENE_OK " .. SCENE .. " frame " .. n)
    last = true
    -- the theatre skips the naming: without a name [name] draws nothing. 8 codes and a zero at 0xC5A08
    local name = ffi.cast("uint16_t*", PCSX.getMemPtr() + 0xC5A08)
    if name[0] == 0 then for i = 0, 5 do name[i] = ("Alice"):byte(i + 1) or 0 end end
  end
end)
