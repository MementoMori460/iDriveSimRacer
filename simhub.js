/* G:Gear|S:Speed|C:Current|L:Last|BS:Best|D:Delta|T:TC|F:Bias|M:Map|A:ABS|LP:Lap|R:RPM|MR:MaxRPM|P:Pit|GR:GameRunning */

function n(p, dec) {
    try {
        var v = $prop(p);
        if (v == null || v === "" || v === "N/A") return "0";
        var num = Number(v);
        if (isNaN(num)) return "0";
        return num.toFixed(dec);
    } catch (e) { return "0"; }
}

function t(p) {
    try {
        var v = $prop(p);
        if (v == null || v === "" || v === "N/A") return "0:00.000";
        if (typeof v === 'string') return v;
        return format(v, 'm\\:ss\\.fff');
    } catch (e) { return "0:00.000"; }
}

var gear = $prop('Gear');
if (gear == null || gear == '') gear = 'N';
if (gear == '0' || gear === 0) gear = 'N';
if (gear == '-1' || gear === -1) gear = 'R';

var spd = n('SpeedKmh', 0);
var curTime = t('CurrentLapTime');
var lastTime = t('LastLapTime');
var bestTime = t('BestLapTime');
var delta = n('DeltaToSessionBest', 2);
var tc = n('TCLevel', 0);
var abs = n('ABSLevel', 0);
var bias = n('BrakeBias', 1);
var map = n('EngineMap', 0);
var lap = $prop('CurrentLap') || "1";
var rpm = n('Rpms', 0);
var mRpm = n('MaxRpm', 0);
var pit = $prop('PitLimiterOn') ? "1" : "0";

var gameRunning = $prop('DataCorePlugin.GameRunning') ? "1" : "0";

var parts = [
    "G:" + gear, "S:" + spd, "C:" + curTime, "L:" + lastTime, "BS:" + bestTime, "D:" + delta,
    "T:" + tc, "F:" + bias, "M:" + map, "A:" + abs, "LP:" + lap, "R:" + rpm, "MR:" + mRpm, "P:" + pit,
    "GR:" + gameRunning
];
return "|" + parts.join("|") + "\n";
