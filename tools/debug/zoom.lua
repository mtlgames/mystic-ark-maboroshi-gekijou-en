-- Camera zoom: the game draws the room ZOOM times larger, panned so that screen point (PX, PY) of the normal view
-- lands in the middle. Load after warp.lua. Shows small signs at a readable size (docs/re/graphics.md).
--   --script tools/debug/zoom.lua --var ZOOM=4 --var "SPOTS={{100,60},{200,80}}" --var ZOOM_AT=1500
-- Each spot is held 30 frames and shot as zoom_<n>.png. How: control registers of the geometry unit, OFX/OFY (24, 25,
-- 16.16 fixed point) and H, the projection distance (26), changed as the game loads them (ctc2 at the addresses below).
local ffi = require("ffi")
local regs = PCSX.getRegisters()
local base  -- the game's own OFX, OFY, H

local function control(i) return ffi.cast("int32_t*", regs.CP2C.r) + i end

L.on_frame(function(n)
  if n < ZOOM_AT then return end
  if not base then
    base = {control(24)[0], control(25)[0], control(26)[0]}
    L.log(string.format("GTE ofx %d ofy %d h %d", base[1] / 65536, base[2] / 65536, base[3]))
  end
  local k = math.floor((n - ZOOM_AT) / 30) + 1
  local spot = SPOTS[k]
  if not spot then return L.stop() end
  local cx, cy = base[1] / 65536, base[2] / 65536
  control(24)[0] = (cx - (spot[1] - cx) * ZOOM) * 65536
  control(25)[0] = (cy - (spot[2] - cy) * ZOOM) * 65536
  control(26)[0] = math.min(base[3] * ZOOM, 32767)
  if (n - ZOOM_AT) % 30 == 28 then L.shot("zoom_" .. k .. ".png") end
end)
