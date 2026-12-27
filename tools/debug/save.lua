-- Save fixture: in a warped room, run the script command that opens the save screen (0x3D060), then answer the
-- screen with circle. The written card is <out>/memcard1.mcd; keep it as work/saves/<name>.mcd.
--   emu.py CUE --out work/qa/save --debugger --script tools/debug/warp.lua --script tools/debug/save.lua
--     --var "SCENE='r02_00'" --frames 12000
-- How: a breakpoint can't set pc, so one flag-getter call that reads 0 returns into the save command instead,
-- and that returns to the getter's real caller with 0.
local bit = require("bit")
local ffi = require("ffi")

local GET_FLAG, FLAGS, OPEN_SAVE = 0x38F8C, 0xC4908, 0x3D060  -- 0x3D11C is the load screen
local AT = 7500
local back, done

L.on_exec(GET_FLAG, function()
  local g = PCSX.getRegisters().GPR.n
  if done or L.frame < AT then return end
  if ffi.cast("int32_t*", PCSX.getMemPtr() + bit.band(FLAGS + 4 * g.a0, 0x1fffff))[0] ~= 0 then return end
  done, back = true, g.ra
  g.ra = OPEN_SAVE
  L.log("SAVE call frame " .. L.frame)
end)
L.on_exec(OPEN_SAVE, function()
  if back then
    PCSX.getRegisters().GPR.n.ra, back = back, nil
    L.log("SAVE screen frame " .. L.frame)
  end
end)

L.on_frame(function(n)
  if n > AT + 500 and n % 300 == 0 and L.route_done() then L.press("circle", 4) end
end)
