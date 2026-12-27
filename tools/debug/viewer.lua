-- String viewer: feed the game's own message window any message of any block, one after another, every page shot.
-- Load after warp.lua in a room that opens a text box by itself (r01_00 does), with --debugger.
--   emu.py CUE --out work/qa/view --debugger --script tools/debug/warp.lua --script tools/debug/viewer.lua
--     --var "SCENE='r01_00'" --var VIEW_ENTRY=3 --var VIEW_FIRST=0 --var VIEW_COUNT=20 --frames 12000
-- VIEW_ENTRY: DATA.BIN entry (3 = system text, else a room entry, its part 5). The block is read from VIEW_DATA
-- (default: the unpacked original), so pass the build's DATA.BIN when viewing an English build.
-- VIEW_LIST: a file of "<entry> <id>" lines instead of the three variables (tools/tour.py writes them).
-- Log: "VIEW <entry> <id>", "TEXT <hex entry * 65536 + id>" (textcover.py); shots view_<entry>_<id>_<page>.png.
local bit = require("bit")
local ffi = require("ffi")

-- the first message the game shows: its RAM is overwritten with each viewed message (the EXE's zero runs are in
-- use at run time: writing there froze the game). shortcut: up to 504 bytes may spill over the room's next messages
local BUF
local OFFSET = 0xBBC44 + 0x792     -- u8: index of the next code in the message
local SETTLE = 4                   -- frames from the page wait to the shot: the last letters are drawn by then
local queue, at = {}, 0
local loaded, shown, pending, done, page = false, {}, nil, false, 0

if VIEW_LIST then
  for line in io.lines(VIEW_LIST) do
    local e, i = line:match("^(%d+) (%d+)")
    queue[#queue + 1] = {tonumber(e), tonumber(i)}
  end
else
  for i = VIEW_FIRST or 0, (VIEW_FIRST or 0) + (VIEW_COUNT or 1) - 1 do queue[#queue + 1] = {VIEW_ENTRY or 3, i} end
end

local function u16(s, o) local a, b = s:byte(o + 1, o + 2); return a + b * 256 end
local function u32(s, o) return u16(s, o) + u16(s, o + 2) * 65536 end

local blocks = {}
local function read_block(entry)
  if blocks[entry] then return blocks[entry] end
  local f = assert(io.open(VIEW_DATA or (ROOT .. "work/disc/tree/DATA.BIN"), "rb"))
  local function read(pos, n) f:seek("set", pos); return f:read(n) end
  local count = u32(read(0, 4), 0)
  local off, size = u32(read(0x10 + 4 * entry, 4), 0), u32(read(0x10 + 4 * count + 4 * entry, 4), 0)
  local block = read(off, size)
  if entry ~= 3 then  -- room sub-archive: u32 count, 12 zero bytes, u32 offsets
    local a, b = u32(block, 16 + 4 * 5), u32(block, 16 + 4 * 6)
    block = block:sub(a + 1, u32(block, 0) > 6 and b or #block)
  end
  f:close()
  blocks[entry] = block
  return block
end

local function ptr(a, ct) return ffi.cast(ct, PCSX.getMemPtr() + bit.band(a, 0x1fffff)) end

-- copy a message to BUF with a wait-and-clear (0x0E) before its terminator; false for an empty slot
local function load(entry, n)
  local block = read_block(entry)
  if n >= u16(block, 4) / 2 then return false end
  local p, k = 4 + bit.band(u16(block, 4 + 2 * n), 0x7fff), 0
  while p + 2 <= #block and u16(block, p) ~= 0 and k < 250 do  -- the game's offset is a byte
    ptr(BUF + 2 * k, "uint16_t*")[0] = u16(block, p)
    p, k = p + 2, k + 1
  end
  if k == 0 then return false end
  if k > 1 and ptr(BUF + 2 * k - 2, "uint16_t*")[0] == 0x0E then k = k - 1 end  -- it ends with its own: no blank page
  local name = VIEW_NAME or "Alice"  -- the player's name: 8 codes and a zero
  for i = 0, 8 do ptr(0xC5A08 + 2 * i, "uint16_t*")[0] = name:byte(i + 1) or 0 end
  ptr(BUF + 2 * k, "uint16_t*")[0] = 0x0E
  ptr(BUF + 2 * k + 2, "uint16_t*")[0] = 0
  return true
end

local function next_message()
  while at < #queue do
    at = at + 1
    local entry, id = queue[at][1], queue[at][2]
    if load(entry, id) then
      L.log("VIEW " .. entry .. " " .. id)
      L.log(string.format("TEXT %x", entry * 65536 + id))
      loaded, shown, page = true, {}, 0
      ptr(OFFSET, "uint8_t*")[0] = 0
      return true
    end
    L.log("VIEW_EMPTY " .. entry .. " " .. id)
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
    if not next_message() then return end
    off = 0
  end
  if not shown[off] and ptr(BUF + 2 * off, "uint16_t*")[0] == 0x0E then
    shown[off] = true
    page = page + 1
    pending = {L.frame + SETTLE, string.format("view_%03d_%04d_%d.png", queue[at][1], queue[at][2], page)}
  end
  reg.a2 = BUF
end)

-- Shoot each page once it stands still, then turn it. No other press while a message runs: a button still held when a
-- page ends turns it before its shot. The fallback opens the first box, and moves on anything else that stands still.
local last, since = -1, 0
L.on_frame(function(n)
  local off = ptr(OFFSET, "uint8_t*")[0]
  if off ~= last then last, since = off, n end
  if pending then
    if n >= pending[1] then
      L.shot(pending[2])
      pending, since = nil, n
      L.press("circle", 2)
    end
  elseif n > (WARP_AT or 6000) + 1000 and n - since > 40 and n % 12 == 0 and L.route_done() then
    L.press("circle", 2)
  end
end)
