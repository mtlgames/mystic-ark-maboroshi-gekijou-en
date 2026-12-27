-- Log each room message the game shows by itself: "TEXT <hex DATA.BIN entry * 65536 + id>", for textcover.py and
-- qa_gate.py scope. Load after warp.lua, with --debugger. IDLE=N ends the run N frames after the last message (or
-- after the start): a room whose events are over only repeats itself.
local bit = require("bit")
local ffi = require("ffi")

local last, seen = nil, 600
L.on_frame(function(n)
  if IDLE and n > seen + IDLE then L.stop() end
end)
local function u32(a)
  local p = bit.band(a, 0x1fff0000) == 0x1f800000 and PCSX.getScratchPtr() + bit.band(a, 0x3ff)
    or PCSX.getMemPtr() + bit.band(a, 0x1fffff)
  return ffi.cast("uint32_t*", p)[0]
end

-- 0x36F84: the message interpreter; s1 = message id. The room comes from the world struct (warp.lua).
L.on_exec(0x36F84, function()
  local mem = PCSX.getMemPtr()
  local world = u32(u32(0xBC39C) + 0x88)
  local slot = bit.band(world + mem[bit.band(world + 0xC4, 0x1fffff)] * 0x41F6C + 0x47108, 0x1fffff)
  local id = bit.band(PCSX.getRegisters().GPR.n.s1, 0xfff)
  local key = (33 + 2 * (32 * mem[slot] + mem[slot + 2])) * 65536 + id
  if key ~= last then
    last, seen = key, L.frame
    L.log(string.format("TEXT %x", key))
  end
end)
