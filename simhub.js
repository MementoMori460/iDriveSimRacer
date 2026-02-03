/* G:Gear|S:Speed|C:Current|L:Last|BS:Best|D:Delta|T:TC|F:Bias|M:Map|A:ABS|LP:Lap|R:RPM|MR:MaxRPM|P:Pit */
var g = $prop('GameRawData.Graphics.Gear');
var s = format($prop('GameRawData.Graphics.SpeedKmh'), "0");
var cur = format($prop('GameRawData.Graphics.currentTime'), "m:s.f");
var last = format($prop('GameRawData.Graphics.lastTime'), "m:s.f");
var best = format($prop('GameRawData.Graphics.bestTime'), "m:s.f");
var delta = format($prop('GameRawData.Graphics.iDeltaLapTime'), "0.00");
var tc = $prop('GameRawData.Graphics.TC');
var abs = $prop('GameRawData.Graphics.ABS');
var bias = format($prop('GameRawData.Graphics.BrakeBias'), "0.0");
var map = $prop('GameRawData.Graphics.EngineMap');
var lap = $prop('GameRawData.Graphics.completedLaps') + 1;
var rpm = $prop('GameRawData.Graphics.rpm');
var maxRpm = $prop('GameRawData.Graphics.maxRpm');
var pit = $prop('GameRawData.Graphics.isInPitLane');

if (g == 0) g = "N"; if (g == -1) g = "R";

return "G:" + g + "|S:" + s + "|C:" + cur + "|L:" + last + "|BS:" + best + "|D:" + delta + "|T:" + tc + "|F:" + bias + "|M:" + map + "|A:" + abs + "|LP:" + lap + "|R:" + rpm + "|MR:" + maxRpm + "|P:" + pit + "\n";
