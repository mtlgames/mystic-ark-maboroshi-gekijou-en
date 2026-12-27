-- String viewer: feed the game's own message window any message of any block, one after another, shot and logged.
-- Load after warp.lua in a room that opens a text box by itself (r01_00 does), with --debugger.
--   emu.py CUE --out work/qa/view --debugger --script tools/debug/warp.lua --script tools/debug/viewer.lua
--     --var "SCENE='r01_00'" --var VIEW_ENTRY=3 --var VIEW_FIRST=0 --var VIEW_COUNT=20 --frames 12000
-- VIEW_ENTRY: DATA.BIN entry (3 = system text, else a room entry, its part 5). The block is read from VIEW_DATA
-- (default: the unpacked original), so pass the build's DATA.BIN when viewing an English build.
-- Log: "VIEW <entry> <id>"; shots view_<entry>_<id>.png.
local bit = require("bit")
local ffi = require("ffi")

-- the first message the game shows: its RAM is overwritten with each viewed message (the EXE's zero runs are in
-- use at run time: writing there froze the game). shortcut: up to 504 bytes may spill over the room's next messages
local BUF
local OFFSET = 0xBBC44 + 0x792     -- u8: index of the next code in the message
local ENTRY = VIEW_ENTRY or 3
local id, last = VIEW_FIRST or 0, (VIEW_FIRST or 0) + (VIEW_COUNT or 1) - 1
local loaded, shot, done

local function u16(s, o) local a, b = s:byte(o + 1, o + 2); return a + b * 256 end
local function u32(s, o) return u16(s, o) + u16(s, o + 2) * 65536 end

local block
do
  local f = assert(io.open(VIEW_DATA or (ROOT .. "work/disc/tree/DATA.BIN"), "rb"))
  local function read(at, n) f:seek("set", at); return f:read(n) end
  local count = u32(read(0, 4), 0)
  local off, size = u32(read(0x10 + 4 * ENTRY, 4), 0), u32(read(0x10 + 4 * count + 4 * ENTRY, 4), 0)
  block = read(off, size)
  if ENTRY ~= 3 then  -- room sub-archive: u32 count, 12 zero bytes, u32 offsets
    local a, b = u32(block, 16 + 4 * 5), u32(block, 16 + 4 * 6)
    block = block:sub(a + 1, u32(block, 0) > 6 and b or #block)
  end
  f:close()
end

local function ptr(a, ct) return ffi.cast(ct, PCSX.getMemPtr() + bit.band(a, 0x1fffff)) end

-- copy message `n` to BUF with a wait-and-clear (0x0E) before its terminator; false for an empty slot
local function load(n)
  if n >= u16(block, 4) / 2 then return false end
  local p, k = 4 + bit.band(u16(block, 4 + 2 * n), 0x7fff), 0
  while p + 2 <= #block and u16(block, p) ~= 0 and k < 250 do  -- the game's offset is a byte
    ptr(BUF + 2 * k, "uint16_t*")[0] = u16(block, p)
    p, k = p + 2, k + 1
  end
  if k == 0 then return false end
  ptr(BUF + 2 * k, "uint16_t*")[0] = 0x0E
  ptr(BUF + 2 * k + 2, "uint16_t*")[0] = 0
  return true
end

local function next_message()
  while id <= last do
    if load(id) then
      L.log("VIEW " .. ENTRY .. " " .. id)
      loaded, shot = true, false
      ptr(OFFSET, "uint8_t*")[0] = 0
      return true
    end
    L.log("VIEW_EMPTY " .. id)
    id = id + 1
  end
  L.log("VIEW_DONE")
  done = true
  L.stop()
  return false
end

-- 0x36F84: a2 = the message's first code; the game adds 2 * offset right after (0x36F98)
L.on_exec(0x36F84, function()
  if done then return end
  local reg = PCSX.getRegisters().GPR.n
  BUF = BUF or bit.band(reg.a2, 0x1fffff)
  if not loaded and not next_message() then return end
  local off = ptr(OFFSET, "uint8_t*")[0]
  if ptr(BUF + 2 * off, "uint16_t*")[0] == 0 then
    id = id + 1
    if not next_message() then return end
    off = 0
  end
  if not shot and ptr(BUF + 2 * off, "uint16_t*")[0] == 0x0E then
    shot = true
    L.shot(string.format("view_%d_%04d.png", ENTRY, id))
  end
  reg.a2 = BUF
end)

-- keep the boxes moving
L.on_frame(function(n)
  if n > 7000 and n % 40 == 0 and L.route_done() then L.press("circle", 4) end
end)
