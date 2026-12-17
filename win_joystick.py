"""Pure-stdlib Windows winmm.dll joystick/gamepad enumeration and button reader."""

import ctypes
import ctypes.wintypes as wt
from dataclasses import dataclass
from typing import List, Optional

JOY_RETURNBUTTONS = 0x00000080
JOY_RETURNALL = 0x000000FF
JOYERR_NOERROR = 0


class JOYCAPSW(ctypes.Structure):
    _fields_ = [
        ("wMid", wt.WORD),
        ("wPid", wt.WORD),
        ("szPname", wt.WCHAR * 32),
        ("wXmin", wt.UINT),
        ("wXmax", wt.UINT),
        ("wYmin", wt.UINT),
        ("wYmax", wt.UINT),
        ("wZmin", wt.UINT),
        ("wZmax", wt.UINT),
        ("wNumButtons", wt.UINT),
        ("wPeriodMin", wt.UINT),
        ("wPeriodMax", wt.UINT),
        ("wRmin", wt.UINT),
        ("wRmax", wt.UINT),
        ("wUmin", wt.UINT),
        ("wUmax", wt.UINT),
        ("wVmin", wt.UINT),
        ("wVmax", wt.UINT),
        ("wCaps", wt.UINT),
        ("wMaxAxes", wt.UINT),
        ("wNumAxes", wt.UINT),
        ("wMaxButtons", wt.UINT),
        ("szRegKey", wt.WCHAR * 32),
        ("szOEMVxD", wt.WCHAR * 260),
    ]


class JOYINFOEX(ctypes.Structure):
    _fields_ = [
        ("dwSize", wt.DWORD),
        ("dwFlags", wt.DWORD),
        ("dwXpos", wt.DWORD),
        ("dwYpos", wt.DWORD),
        ("dwZpos", wt.DWORD),
        ("dwRpos", wt.DWORD),
        ("dwUpos", wt.DWORD),
        ("dwVpos", wt.DWORD),
        ("dwButtons", wt.DWORD),
        ("dwButtonNumber", wt.DWORD),
        ("dwPOV", wt.DWORD),
        ("dwReserved1", wt.DWORD),
        ("dwReserved2", wt.DWORD),
    ]


_winmm = ctypes.WinDLL("winmm", use_last_error=False)
_winmm.joyGetNumDevs.argtypes = []
_winmm.joyGetNumDevs.restype = wt.UINT
_winmm.joyGetDevCapsW.argtypes = [wt.UINT, ctypes.POINTER(JOYCAPSW), wt.UINT]
_winmm.joyGetDevCapsW.restype = wt.UINT
_winmm.joyGetPosEx.argtypes = [wt.UINT, ctypes.POINTER(JOYINFOEX)]
_winmm.joyGetPosEx.restype = wt.UINT


@dataclass
class JoystickInfo:
    joy_id: int
    vid: int
    pid: int
    name: str
    raw_name: str
    num_buttons: int
    num_axes: int

    @property
    def is_thrustmaster(self) -> bool:
        return self.vid == 0x044F

    @property
    def is_arduino(self) -> bool:
        return self.vid == 0x2341


def _friendly_controller_name(vid: int, pid: int, raw_name: str) -> str:
    if vid == 0x044F:
        return f"Thrustmaster Direksiyon ({vid:04X}:{pid:04X})"
    if vid == 0x2341:
        return f"Arduino Leonardo iDrive Gamepad ({vid:04X}:{pid:04X})"
    return f"{raw_name} ({vid:04X}:{pid:04X})"


def list_joysticks() -> List[JoystickInfo]:
    """Return currently connected Windows gamepads/wheels via winmm."""
    devices: List[JoystickInfo] = []
    num_devs = _winmm.joyGetNumDevs()
    for joy_id in range(num_devs):
        caps = JOYCAPSW()
        if _winmm.joyGetDevCapsW(joy_id, ctypes.byref(caps), ctypes.sizeof(caps)) == JOYERR_NOERROR:
            # Verify device is actually responding right now
            info = JOYINFOEX()
            info.dwSize = ctypes.sizeof(JOYINFOEX)
            info.dwFlags = JOY_RETURNBUTTONS
            if _winmm.joyGetPosEx(joy_id, ctypes.byref(info)) == JOYERR_NOERROR:
                devices.append(
                    JoystickInfo(
                        joy_id=joy_id,
                        vid=int(caps.wMid),
                        pid=int(caps.wPid),
                        name=_friendly_controller_name(caps.wMid, caps.wPid, caps.szPname),
                        raw_name=caps.szPname,
                        num_buttons=int(caps.wNumButtons),
                        num_axes=int(caps.wNumAxes),
                    )
                )
    return devices


def find_thrustmaster_id() -> Optional[int]:
    for dev in list_joysticks():
        if dev.is_thrustmaster:
            return dev.joy_id
    return None


def find_arduino_gamepad_id() -> Optional[int]:
    for dev in list_joysticks():
        if dev.is_arduino:
            return dev.joy_id
    return None


def read_buttons(joy_id: int) -> int:
    """Return 32-bit button bitmask for joy_id, or 0 if unavailable."""
    info = JOYINFOEX()
    info.dwSize = ctypes.sizeof(JOYINFOEX)
    info.dwFlags = JOY_RETURNBUTTONS
    if _winmm.joyGetPosEx(joy_id, ctypes.byref(info)) == JOYERR_NOERROR:
        return int(info.dwButtons)
    return 0


def pressed_button_numbers(mask: int) -> List[int]:
    """Convert 32-bit button bitmask into 1-based button numbers [1..32]."""
    return [i + 1 for i in range(32) if (mask & (1 << i))]
