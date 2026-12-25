"""iDrive SimRacer — Tuş, Kombinasyon & Thrustmaster/Gamepad Yöneticisi."""

import copy
import json
import queue
import sys
import threading
import time
import tkinter as tk
from dataclasses import asdict, dataclass
from tkinter import filedialog, messagebox, ttk
from typing import Dict, List, Optional, Tuple

import win_joystick
import win_serial

# ---------------------------------------------------------------------------
# CONSTANTS MATCHING idrive.ino & Arduino Keyboard.h
# ---------------------------------------------------------------------------
ACT_NONE = 0
ACT_KEY = 1
ACT_GAMEPAD = 2
ACT_INTERNAL = 3

MOD_CTRL = 0x01
MOD_SHIFT = 0x02
MOD_ALT = 0x04
MOD_GUI = 0x08

FLAG_HOLD = 0x01
FLAG_BOTH_EDGES = 0x02

ACTION_TYPE_NAMES = {
    ACT_KEY: "Klavye / Özel Kombinasyon",
    ACT_GAMEPAD: "Gamepad / Thrustmaster Butonu",
    ACT_INTERNAL: "Dahili iDrive Komutu",
    ACT_NONE: "Devre Dışı",
}
NAME_TO_ACTION_TYPE = {v: k for k, v in ACTION_TYPE_NAMES.items()}

INTERNAL_ACTIONS: List[Tuple[int, str]] = [
    (1, "Sonraki LCD Sayfası (Sürüş)"),
    (2, "Önceki LCD Sayfası (Sürüş)"),
    (3, "Sonraki Ayar Modu (Döngü)"),
    (4, "Ayar Seç: FFB Gain"),
    (5, "Ayar Seç: ABS Level"),
    (6, "Ayar Seç: TC Level"),
    (7, "Ayar Seç: Brake Bias"),
    (8, "Ayar Seç: Engine Map"),
    (9, "Mod Değiştir (Windows / Setup / Drive)"),
    (10, "Ayar Seç: Pit Flash Hızı"),
]
INTERNAL_CODE_TO_NAME = dict(INTERNAL_ACTIONS)
INTERNAL_NAME_TO_CODE = {v: k for k, v in INTERNAL_ACTIONS}

# Complete Arduino Keyboard.h key table: (label, arduino_code)
KEY_OPTIONS: List[Tuple[str, int]] = [
    ("Space (Boşluk)", 32),
    ("Enter (Return)", 0xB0),
    ("ESC", 0xB1),
    ("Tab", 0xB3),
    ("Backspace", 0xB2),
    ("Yukarı Ok", 0xDA),
    ("Aşağı Ok", 0xD9),
    ("Sol Ok", 0xD8),
    ("Sağ Ok", 0xD7),
    ("Insert", 0xD1),
    ("Delete", 0xD4),
    ("Home", 0xD2),
    ("End", 0xD5),
    ("Page Up", 0xD3),
    ("Page Down", 0xD6),
    ("Print Screen", 0xCE),
    ("Pause / Break", 0xD0),
    ("Caps Lock", 0xC1),
    ("Num Lock", 0xDB),
    ("Scroll Lock", 0xCF),
    ("Left Alt", 0x82),
    ("Right Alt (AltGr)", 0x86),
    ("Left Ctrl", 0x80),
    ("Right Ctrl", 0x84),
    ("Left Shift", 0x81),
    ("Right Shift", 0x85),
    ("Left Win (GUI)", 0x83),
    ("Right Win (GUI)", 0x87),
    ("Numpad +", 0xDF),
    ("Numpad -", 0xDE),
    ("Numpad *", 0xDD),
    ("Numpad /", 0xDC),
    ("Numpad Enter", 0xE0),
    ("Numpad .", 0xEB),
    ("Numpad 0", 0xEA),
    ("Numpad 1", 0xE1),
    ("Numpad 2", 0xE2),
    ("Numpad 3", 0xE3),
    ("Numpad 4", 0xE4),
    ("Numpad 5", 0xE5),
    ("Numpad 6", 0xE6),
    ("Numpad 7", 0xE7),
    ("Numpad 8", 0xE8),
    ("Numpad 9", 0xE9),
]
for _f in range(1, 13):
    KEY_OPTIONS.append((f"F{_f}", 0xC1 + _f))
for _f in range(13, 25):
    KEY_OPTIONS.append((f"F{_f}", 0xF0 + (_f - 13)))
for _ch in "abcdefghijklmnopqrstuvwxyz":
    KEY_OPTIONS.append((_ch.upper(), ord(_ch)))
for _d in "0123456789":
    KEY_OPTIONS.append((_d, ord(_d)))
for _sym, _lbl in [
    ("-", "- (Tire)"),
    ("=", "= (Eşittir)"),
    ("[", "[ (Sol Köşeli)"),
    ("]", "] (Sağ Köşeli)"),
    ("\\", "\\ (Ters Eğik)"),
    (";", "; (Noktalı Virgül)"),
    ("'", "' (Tek Tırnak)"),
    (",", ", (Virgül)"),
    (".", ". (Nokta)"),
    ("/", "/ (Eğik Çizgi)"),
    ("`", "` (Ters Tırnak)"),
]:
    KEY_OPTIONS.append((_lbl, ord(_sym)))

CODE_TO_KEY_LABEL: Dict[int, str] = {code: lbl for lbl, code in KEY_OPTIONS}
KEY_LABEL_TO_CODE: Dict[str, int] = {lbl: code for lbl, code in KEY_OPTIONS}

TK_KEYSYM_TO_ARDUINO: Dict[str, int] = {
    "space": 32,
    "Return": 0xB0,
    "Escape": 0xB1,
    "BackSpace": 0xB2,
    "Tab": 0xB3,
    "Up": 0xDA,
    "Down": 0xD9,
    "Left": 0xD8,
    "Right": 0xD7,
    "Insert": 0xD1,
    "Delete": 0xD4,
    "Home": 0xD2,
    "End": 0xD5,
    "Prior": 0xD3,
    "Next": 0xD6,
    "Print": 0xCE,
    "Pause": 0xD0,
    "Caps_Lock": 0xC1,
    "Num_Lock": 0xDB,
    "Scroll_Lock": 0xCF,
    "KP_Add": 0xDF,
    "KP_Subtract": 0xDE,
    "KP_Multiply": 0xDD,
    "KP_Divide": 0xDC,
    "KP_Enter": 0xE0,
    "KP_Decimal": 0xEB,
    "KP_0": 0xEA,
    "KP_1": 0xE1,
    "KP_2": 0xE2,
    "KP_3": 0xE3,
    "KP_4": 0xE4,
    "KP_5": 0xE5,
    "KP_6": 0xE6,
    "KP_7": 0xE7,
    "KP_8": 0xE8,
    "KP_9": 0xE9,
    "minus": ord("-"),
    "equal": ord("="),
    "bracketleft": ord("["),
    "bracketright": ord("]"),
    "backslash": ord("\\"),
    "semicolon": ord(";"),
    "apostrophe": ord("'"),
    "comma": ord(","),
    "period": ord("."),
    "slash": ord("/"),
    "grave": ord("`"),
    "Alt_L": 0x82,
    "Alt_R": 0x86,
    "Control_L": 0x80,
    "Control_R": 0x84,
    "Shift_L": 0x81,
    "Shift_R": 0x85,
    "Super_L": 0x83,
    "Super_R": 0x87,
}
for _f in range(1, 13):
    TK_KEYSYM_TO_ARDUINO[f"F{_f}"] = 0xC1 + _f
for _f in range(13, 25):
    TK_KEYSYM_TO_ARDUINO[f"F{_f}"] = 0xF0 + (_f - 13)
for _ch in "abcdefghijklmnopqrstuvwxyz":
    TK_KEYSYM_TO_ARDUINO[_ch] = ord(_ch)
    TK_KEYSYM_TO_ARDUINO[_ch.upper()] = ord(_ch)
for _d in "0123456789":
    TK_KEYSYM_TO_ARDUINO[_d] = ord(_d)

MODIFIER_KEYSYMS = {
    "Shift_L",
    "Shift_R",
    "Control_L",
    "Control_R",
    "Alt_L",
    "Alt_R",
    "Super_L",
    "Super_R",
}


@dataclass
class ActionBinding:
    type: int
    modifiers: int
    code: int
    flags: int
    label: str = ""

    def format_summary(self) -> str:
        if self.type == ACT_NONE:
            return "Devre Dışı"
        if self.type == ACT_INTERNAL:
            edge = " [Aç/Kapa Darbe]" if (self.flags & FLAG_BOTH_EDGES) else ""
            return INTERNAL_CODE_TO_NAME.get(self.code, f"Dahili #{self.code}") + edge
        if self.flags & FLAG_HOLD:
            mode_tag = " [Basılı Tut]"
        elif self.flags & FLAG_BOTH_EDGES:
            mode_tag = " [Aç/Kapa Darbe]"
        else:
            mode_tag = ""
        if self.type == ACT_GAMEPAD:
            return f"Gamepad Buton {self.code}{mode_tag}"
        # ACT_KEY
        parts = []
        if self.modifiers & MOD_CTRL:
            parts.append("Ctrl")
        if self.modifiers & MOD_SHIFT:
            parts.append("Shift")
        if self.modifiers & MOD_ALT:
            parts.append("Alt")
        if self.modifiers & MOD_GUI:
            parts.append("Win")
        key_name = CODE_TO_KEY_LABEL.get(self.code, f"Kod 0x{self.code:02X}")
        parts.append(key_name)
        return " + ".join(parts) + mode_tag

    def to_set_command(self, slot_idx: int) -> str:
        clean_label = sanitize_lcd_label(self.label)
        return (
            f"$SET:{slot_idx},{self.type},{self.modifiers},"
            f"{self.code},{self.flags},{clean_label}"
        )


def sanitize_lcd_label(text: str) -> str:
    cleaned = []
    for ch in text or "":
        if ch in ",\r\n":
            continue
        if 32 <= ord(ch) <= 126:
            cleaned.append(ch)
        if len(cleaned) >= 9:
            break
    return "".join(cleaned)


_TR_ASCII_MAP = str.maketrans("ğüşiöçĞÜŞİÖÇ", "gusiocGUSIOC")


def sanitize_lcd_text(text: str, max_len: int = 16) -> str:
    translated = (text or "").translate(_TR_ASCII_MAP)
    cleaned = []
    for ch in translated:
        if ch in "|\r\n":
            continue
        if 32 <= ord(ch) <= 126:
            cleaned.append(ch)
        if len(cleaned) >= max_len:
            break
    return "".join(cleaned)


# (id, title, default_line1, default_line2)
CUSTOM_MSG_META: List[Tuple[int, str, str, str]] = [
    (0, "Açılış (Arduino Güç)", "iDrive Pro V2", "OPTION: Mode"),
    (1, "SimHub Bağlandı ($HELLO)", "SIMHUB CONNECTED", "READY TO RACE"),
    (2, "SimHub Kapanış ($BYE)", "SIMHUB CLOSED", "SEE YOU SOON"),
    (3, "Ready To Race (GR=0)", " READY TO RACE  ", ""),
    (4, "SimHub Bekleniyor", " WAITING SIMHUB ", ""),
]


SLOT_META: List[Tuple[int, str, str]] = [
    (0, "Sürüş Modu", "Stick İLERİ (Vites +)"),
    (1, "Sürüş Modu", "Stick GERİ (Vites -)"),
    (2, "Sürüş Modu", "Stick SOL (El Freni)"),
    (3, "Sürüş Modu", "Stick SAĞ (Debriyaj)"),
    (4, "Sürüş Modu", "Stick ORTA (Kısa Basım)"),
    (5, "Sürüş Modu", "Tekerlek SAĞ (Sayfa +)"),
    (6, "Sürüş Modu", "Tekerlek SOL (Sayfa -)"),
    (7, "Ayar Modu", "Stick İLERİ (MFD Yukarı)"),
    (8, "Ayar Modu", "Stick GERİ (MFD Aşağı)"),
    (9, "Ayar Modu", "Stick SOL (MFD Sol)"),
    (10, "Ayar Modu", "Stick SAĞ (MFD Sağ)"),
    (11, "Ayar Modu", "Stick ORTA (Mod Döngüsü)"),
    (12, "Ayar Modu", "Tekerlek SAĞ (FFB +)"),
    (13, "Ayar Modu", "Tekerlek SOL (FFB -)"),
    (14, "Ayar Modu", "Tekerlek SAĞ (ABS +)"),
    (15, "Ayar Modu", "Tekerlek SOL (ABS -)"),
    (16, "Ayar Modu", "Tekerlek SAĞ (TC +)"),
    (17, "Ayar Modu", "Tekerlek SOL (TC -)"),
    (18, "Ayar Modu", "Tekerlek SAĞ (Brake Bias +)"),
    (19, "Ayar Modu", "Tekerlek SOL (Brake Bias -)"),
    (20, "Ayar Modu", "Tekerlek SAĞ (Engine Map +)"),
    (21, "Ayar Modu", "Tekerlek SOL (Engine Map -)"),
    (22, "Genel Tuşlar", "MENU Tuşu"),
    (23, "Genel Tuşlar", "MEDIA Tuşu"),
    (24, "Genel Tuşlar", "TEL Tuşu"),
    (25, "Genel Tuşlar", "RADIO Tuşu"),
    (26, "Genel Tuşlar", "NAV Tuşu (Kısa Basım)"),
    (27, "Genel Tuşlar", "NAV Tuşu (Uzun Basım 0.6s)"),
    (28, "Genel Tuşlar", "OPTION Tuşu"),
    (29, "Genel Tuşlar", "BACK Tuşu"),
    (30, "Harici Panel", "Switch 1 (D6)"),
    (31, "Harici Panel", "Switch 2 (D7)"),
    (32, "Harici Panel", "Switch 3 (D8 - USB Kapatma)"),
    (33, "Harici Panel", "Buton 1 (A0)"),
    (34, "Harici Panel", "Buton 2 (A1)"),
    (35, "Harici Panel", "Buton 3 (A2)"),
]

DEFAULT_BINDINGS: List[ActionBinding] = [
    ActionBinding(ACT_KEY, 0, ord(" "), 0, "GEAR +"),
    ActionBinding(ACT_KEY, 0, 0x82, 0, "GEAR -"),
    ActionBinding(ACT_KEY, 0, ord("h"), FLAG_HOLD, "HANDBRAKE"),
    ActionBinding(ACT_KEY, 0, ord("c"), FLAG_HOLD, "CLUTCH"),
    ActionBinding(ACT_KEY, 0, ord("k"), 0, "HORN"),
    ActionBinding(ACT_INTERNAL, 0, 1, 0, ""),
    ActionBinding(ACT_INTERNAL, 0, 2, 0, ""),
    ActionBinding(ACT_KEY, 0, 0xDA, 0, ""),
    ActionBinding(ACT_KEY, 0, 0xD9, 0, ""),
    ActionBinding(ACT_KEY, 0, 0xD8, 0, ""),
    ActionBinding(ACT_KEY, 0, 0xD7, 0, ""),
    ActionBinding(ACT_INTERNAL, 0, 3, 0, ""),
    ActionBinding(ACT_KEY, 0, 0xDF, 0, ""),
    ActionBinding(ACT_KEY, 0, 0xDE, 0, ""),
    ActionBinding(ACT_KEY, MOD_SHIFT, ord("a"), 0, ""),
    ActionBinding(ACT_KEY, MOD_CTRL, ord("a"), 0, ""),
    ActionBinding(ACT_KEY, MOD_SHIFT, ord("t"), 0, ""),
    ActionBinding(ACT_KEY, MOD_CTRL, ord("t"), 0, ""),
    ActionBinding(ACT_KEY, MOD_SHIFT, ord("b"), 0, ""),
    ActionBinding(ACT_KEY, MOD_CTRL, ord("b"), 0, ""),
    ActionBinding(ACT_KEY, MOD_SHIFT, ord("e"), 0, ""),
    ActionBinding(ACT_KEY, MOD_CTRL, ord("e"), 0, ""),
    ActionBinding(ACT_INTERNAL, 0, 4, 0, ""),
    ActionBinding(ACT_INTERNAL, 0, 5, 0, ""),
    ActionBinding(ACT_INTERNAL, 0, 6, 0, ""),
    ActionBinding(ACT_INTERNAL, 0, 7, 0, ""),
    ActionBinding(ACT_INTERNAL, 0, 8, 0, ""),
    ActionBinding(ACT_KEY, MOD_SHIFT, ord("i"), 0, "IGNITION"),
    ActionBinding(ACT_INTERNAL, 0, 9, 0, ""),
    ActionBinding(ACT_KEY, 0, 0xB1, FLAG_HOLD, "PAUSE"),
    ActionBinding(ACT_KEY, MOD_SHIFT, ord("i"), FLAG_BOTH_EDGES, "IGNITION"),
    ActionBinding(ACT_KEY, 0, ord("l"), FLAG_BOTH_EDGES, "LIGHTS"),
    ActionBinding(ACT_KEY, MOD_ALT, ord("w"), FLAG_BOTH_EDGES, "WIPERS"),
    ActionBinding(ACT_KEY, 0, ord("s"), FLAG_HOLD, "STARTER"),
    ActionBinding(ACT_KEY, MOD_ALT, ord("l"), 0, "PIT LIM"),
    ActionBinding(ACT_KEY, 0, ord("f"), 0, "FLASH"),
]


def build_gamepad_preset() -> List[ActionBinding]:
    """Preset mapping driving/setup/surround inputs to USB Gamepad buttons 1..25."""
    b = copy.deepcopy(DEFAULT_BINDINGS)
    b[0] = ActionBinding(ACT_GAMEPAD, 0, 1, 0, "GEAR +")
    b[1] = ActionBinding(ACT_GAMEPAD, 0, 2, 0, "GEAR -")
    b[2] = ActionBinding(ACT_GAMEPAD, 0, 3, FLAG_HOLD, "HANDBRAKE")
    b[3] = ActionBinding(ACT_GAMEPAD, 0, 4, FLAG_HOLD, "CLUTCH")
    b[4] = ActionBinding(ACT_GAMEPAD, 0, 5, 0, "HORN")
    # Setup MFD stick & encoders as Gamepad buttons 6..19
    for idx, btn_num in [
        (7, 6),
        (8, 7),
        (9, 8),
        (10, 9),
        (12, 10),
        (13, 11),
        (14, 12),
        (15, 13),
        (16, 14),
        (17, 15),
        (18, 16),
        (19, 17),
        (20, 18),
        (21, 19),
    ]:
        b[idx] = ActionBinding(ACT_GAMEPAD, 0, btn_num, 0, "")
    b[27] = ActionBinding(ACT_GAMEPAD, 0, 20, 0, "IGNITION")
    b[28] = ActionBinding(ACT_INTERNAL, 0, 9, 0, "")
    b[29] = ActionBinding(ACT_GAMEPAD, 0, 22, FLAG_HOLD, "PAUSE")
    b[30] = ActionBinding(ACT_GAMEPAD, 0, 23, FLAG_HOLD, "SW1 D6")
    b[31] = ActionBinding(ACT_GAMEPAD, 0, 24, FLAG_HOLD, "SW2 D7")
    b[32] = ActionBinding(ACT_GAMEPAD, 0, 25, FLAG_HOLD, "SW3 D8")
    b[33] = ActionBinding(ACT_GAMEPAD, 0, 26, FLAG_HOLD, "BTN1 A0")
    b[34] = ActionBinding(ACT_GAMEPAD, 0, 27, 0, "BTN2 A1")
    b[35] = ActionBinding(ACT_GAMEPAD, 0, 28, 0, "BTN3 A2")
    return b


def parse_cfg_line(line: str) -> Optional[Tuple[int, ActionBinding]]:
    """Parse 'CFG:<idx>,<type>,<mods>,<code>,<flags>,<label>' from Arduino."""
    if not line.startswith("CFG:") or line == "CFG:END":
        return None
    parts = line[4:].split(",", 5)
    if len(parts) < 5:
        return None
    idx = int(parts[0])
    label = parts[5] if len(parts) > 5 else ""
    return idx, ActionBinding(
        type=int(parts[1]),
        modifiers=int(parts[2]),
        code=int(parts[3]),
        flags=int(parts[4]),
        label=sanitize_lcd_label(label),
    )


def tk_event_to_binding(event) -> Optional[Tuple[int, int]]:
    """Convert a Tkinter KeyPress event into (modifiers_mask, arduino_keycode)."""
    keysym = event.keysym
    mods = 0
    state = int(getattr(event, "state", 0))
    if state & 0x0004:
        mods |= MOD_CTRL
    if state & 0x0001:
        mods |= MOD_SHIFT
    if (state & 0x20000) or (state & 0x0008):
        mods |= MOD_ALT

    if keysym in MODIFIER_KEYSYMS:
        code = TK_KEYSYM_TO_ARDUINO.get(keysym)
        return (0, code) if code else None

    code = TK_KEYSYM_TO_ARDUINO.get(keysym)
    if code is None and getattr(event, "char", ""):
        ch = event.char
        if len(ch) == 1 and 32 <= ord(ch) <= 126:
            if "A" <= ch <= "Z":
                mods |= MOD_SHIFT
                ch = ch.lower()
            code = ord(ch)
    if code is None:
        return None
    return mods, code


# ---------------------------------------------------------------------------
# TKINTER DESKTOP CONFIGURATOR UI
# ---------------------------------------------------------------------------
class IDriveConfiguratorApp:
    BG = "#14181F"
    CARD = "#1D232D"
    CARD_ALT = "#252C38"
    INPUT_BG = "#262E3B"
    BORDER = "#3A4556"
    BTN_HOVER = "#334155"
    ACCENT = "#2F80ED"
    ACCENT_HOVER = "#4792F5"
    SUCCESS = "#27AE60"
    WARN = "#F2994A"
    DANGER = "#EB5757"
    FG = "#E8EEF5"
    MUTED = "#94A3B8"

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("iDrive SimRacer — Tuş & Thrustmaster/Gamepad Yöneticisi")
        self.root.geometry("1160x740")
        self.root.minsize(1000, 660)
        self.root.configure(bg=self.BG)

        self.bindings: List[ActionBinding] = copy.deepcopy(DEFAULT_BINDINGS)
        self.serial_conn: Optional[win_serial.WinSerial] = None
        self.serial_lock = threading.Lock()
        self.rx_queue: "queue.Queue[str]" = queue.Queue()
        self.reader_stop = threading.Event()
        self.reader_thread: Optional[threading.Thread] = None

        self.selected_slot = 0
        self.capturing_keyboard = False
        self.capturing_thrustmaster = False
        self.tm_capture_deadline = 0.0
        self.tm_capture_joy_id: Optional[int] = None
        self.tm_capture_base_mask = 0

        self.auto_race_active = False
        self.auto_sim_rpm = 1200
        self.auto_sim_speed = 0
        self.auto_sim_gear = 1

        self.joy_devices: List[win_joystick.JoystickInfo] = []
        self.led_widgets: List[tk.Label] = []
        self.pit_flash_ms = 300
        self.pit_flash_var = tk.IntVar(value=300)
        self.pit_flash_desc_var = tk.StringVar(value="300 ms — Orta (Varsayılan)")
        self.idle_sleep = True
        self.idle_sleep_var = tk.BooleanVar(value=True)
        self.idle_media = True
        self.idle_media_var = tk.BooleanVar(value=True)
        self.usb_sleep = True
        self.usb_sleep_var = tk.BooleanVar(value=True)
        self.custom_msgs: List[Tuple[str, str]] = [(d1, d2) for _, _, d1, d2 in CUSTOM_MSG_META]
        self.msg_vars: List[Tuple[tk.StringVar, tk.StringVar]] = [
            (tk.StringVar(value=d1), tk.StringVar(value=d2)) for _, _, d1, d2 in CUSTOM_MSG_META
        ]

        self._setup_styles()
        self._build_ui()
        self.refresh_ports()
        self.refresh_joysticks()
        self._populate_tree()
        self._load_slot_into_editor(0)

        self.root.after(50, self._poll_rx_queue)
        self.root.after(45, self._poll_joysticks_ui)
        self.root.after(80, self._tick_auto_race)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _setup_styles(self):
        self.root.option_add("*TCombobox*Listbox*Background", self.INPUT_BG)
        self.root.option_add("*TCombobox*Listbox*Foreground", self.FG)
        self.root.option_add("*TCombobox*Listbox*selectBackground", self.ACCENT)
        self.root.option_add("*TCombobox*Listbox*selectForeground", "#FFFFFF")

        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(".", background=self.BG, foreground=self.FG, font=("Segoe UI", 10))
        style.configure("Card.TFrame", background=self.CARD)
        style.configure("TFrame", background=self.BG)
        style.configure("TLabel", background=self.BG, foreground=self.FG)
        style.configure("Card.TLabel", background=self.CARD, foreground=self.FG)
        style.configure("Muted.TLabel", background=self.CARD, foreground=self.MUTED, font=("Segoe UI", 9))
        style.configure("Header.TLabel", background=self.CARD, foreground=self.FG, font=("Segoe UI", 11, "bold"))

        style.configure(
            "TButton",
            background=self.CARD_ALT,
            foreground=self.FG,
            bordercolor=self.BORDER,
            lightcolor=self.CARD_ALT,
            darkcolor=self.CARD_ALT,
            focuscolor=self.ACCENT,
            padding=(10, 5),
        )
        style.map(
            "TButton",
            background=[("pressed", self.CARD), ("active", self.BTN_HOVER)],
            foreground=[("disabled", self.MUTED)],
        )

        style.configure(
            "Accent.TButton",
            background=self.ACCENT,
            foreground="#FFFFFF",
            bordercolor=self.ACCENT,
            lightcolor=self.ACCENT,
            darkcolor=self.ACCENT,
            focuscolor="#FFFFFF",
            padding=(10, 5),
        )
        style.map(
            "Accent.TButton",
            background=[("pressed", self.ACCENT), ("active", self.ACCENT_HOVER)],
            foreground=[("disabled", self.MUTED)],
        )

        style.configure(
            "TCombobox",
            fieldbackground=self.INPUT_BG,
            background=self.CARD_ALT,
            foreground=self.FG,
            arrowcolor=self.FG,
            bordercolor=self.BORDER,
            lightcolor=self.INPUT_BG,
            darkcolor=self.INPUT_BG,
            selectbackground=self.ACCENT,
            selectforeground="#FFFFFF",
            padding=4,
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", self.INPUT_BG), ("focus", self.INPUT_BG)],
            foreground=[("readonly", self.FG)],
            selectbackground=[("readonly", self.INPUT_BG)],
            selectforeground=[("readonly", self.FG)],
            background=[("active", self.BTN_HOVER), ("readonly", self.CARD_ALT)],
        )

        style.configure(
            "TEntry",
            fieldbackground=self.INPUT_BG,
            foreground=self.FG,
            insertcolor=self.FG,
            bordercolor=self.BORDER,
            lightcolor=self.INPUT_BG,
            darkcolor=self.INPUT_BG,
            selectbackground=self.ACCENT,
            selectforeground="#FFFFFF",
            padding=4,
        )
        style.map(
            "TEntry",
            fieldbackground=[("focus", self.INPUT_BG), ("readonly", self.CARD_ALT)],
            bordercolor=[("focus", self.ACCENT)],
        )

        style.configure(
            "TSpinbox",
            fieldbackground=self.INPUT_BG,
            background=self.CARD_ALT,
            foreground=self.FG,
            insertcolor=self.FG,
            arrowcolor=self.FG,
            bordercolor=self.BORDER,
            lightcolor=self.INPUT_BG,
            darkcolor=self.INPUT_BG,
            selectbackground=self.ACCENT,
            selectforeground="#FFFFFF",
            padding=4,
        )
        style.map(
            "TSpinbox",
            fieldbackground=[("focus", self.INPUT_BG), ("readonly", self.CARD_ALT)],
            background=[("active", self.BTN_HOVER)],
            bordercolor=[("focus", self.ACCENT)],
        )

        style.configure(
            "TCheckbutton",
            background=self.CARD,
            foreground=self.FG,
            indicatorbackground=self.INPUT_BG,
            indicatorcolor=self.INPUT_BG,
        )
        style.map(
            "TCheckbutton",
            background=[("active", self.CARD)],
            indicatorcolor=[("selected", self.ACCENT)],
        )

        style.configure(
            "TRadiobutton",
            background=self.CARD,
            foreground=self.FG,
            indicatorbackground=self.INPUT_BG,
            indicatorcolor=self.INPUT_BG,
        )
        style.map(
            "TRadiobutton",
            background=[("active", self.CARD)],
            indicatorcolor=[("selected", self.ACCENT)],
        )

        style.configure("TNotebook", background=self.BG, borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background=self.CARD_ALT,
            foreground=self.MUTED,
            bordercolor=self.BORDER,
            padding=(14, 7),
            font=("Segoe UI", 10, "bold"),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", self.ACCENT)],
            foreground=[("selected", "#FFFFFF")],
        )
        style.configure(
            "Treeview",
            background=self.CARD,
            fieldbackground=self.CARD,
            foreground=self.FG,
            rowheight=26,
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            background=self.CARD_ALT,
            foreground=self.FG,
            bordercolor=self.BORDER,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
        )
        style.map("Treeview.Heading", background=[("active", self.BTN_HOVER)])
        style.map("Treeview", background=[("selected", self.ACCENT)], foreground=[("selected", "#FFFFFF")])
        style.configure(
            "Vertical.TScrollbar",
            background=self.CARD_ALT,
            troughcolor=self.BG,
            arrowcolor=self.FG,
            bordercolor=self.BG,
        )

    def _build_ui(self):
        # Top Toolbar
        top = tk.Frame(self.root, bg=self.CARD, padx=12, pady=10)
        top.pack(fill=tk.X, padx=10, pady=(10, 6))

        tk.Label(top, text="Port:", bg=self.CARD, fg=self.FG, font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)
        self.port_var = tk.StringVar()
        self.port_combo = ttk.Combobox(top, textvariable=self.port_var, width=28, state="readonly")
        self.port_combo.pack(side=tk.LEFT, padx=(6, 4))

        ttk.Button(top, text="Yenile", command=self.refresh_ports).pack(side=tk.LEFT, padx=2)
        self.btn_connect = ttk.Button(top, text="Bağlan", style="Accent.TButton", command=self.toggle_connection)
        self.btn_connect.pack(side=tk.LEFT, padx=(6, 8))

        self.conn_badge = tk.Label(
            top, text="BAĞLI DEĞİL", bg="#3B2327", fg="#FCA5A5",
            font=("Segoe UI", 9, "bold"), padx=8, pady=3
        )
        self.conn_badge.pack(side=tk.LEFT, padx=(0, 12))

        ttk.Button(top, text="Arduino'dan Oku", command=self.read_from_arduino).pack(side=tk.LEFT, padx=2)
        ttk.Button(top, text="Arduino'ya Kaydet (EEPROM)", style="Accent.TButton", command=self.save_to_arduino).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Varsayılana Sıfırla", command=self.reset_defaults).pack(side=tk.LEFT, padx=2)

        # Second toolbar row: Presets & JSON
        top2 = tk.Frame(self.root, bg=self.CARD, padx=12, pady=6)
        top2.pack(fill=tk.X, padx=10, pady=(0, 6))

        tk.Label(top2, text="Hazır Profil:", bg=self.CARD, fg=self.MUTED).pack(side=tk.LEFT)
        self.preset_var = tk.StringVar(value="Varsayılan (ACC / AC Klavye)")
        self.preset_combo = ttk.Combobox(
            top2,
            textvariable=self.preset_var,
            state="readonly",
            width=36,
            values=[
                "Varsayılan (ACC / AC Klavye)",
                "Tam Gamepad / Direksiyon Modu (32 Buton)",
            ],
        )
        self.preset_combo.pack(side=tk.LEFT, padx=6)
        ttk.Button(top2, text="Profili Yükle", command=self.apply_preset).pack(side=tk.LEFT, padx=2)

        ttk.Button(top2, text="JSON İçe Aktar", command=self.import_json).pack(side=tk.RIGHT, padx=2)
        ttk.Button(top2, text="JSON Dışa Aktar", command=self.export_json).pack(side=tk.RIGHT, padx=2)

        # Notebook Tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 6))

        self.tab_assign = ttk.Frame(self.notebook)
        self.tab_joy = ttk.Frame(self.notebook)
        self.tab_lcd = ttk.Frame(self.notebook)
        self.tab_display = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_assign, text="  1. Tuş & Buton Atamaları  ")
        self.notebook.add(self.tab_joy, text="  2. Thrustmaster & Gamepad Testi  ")
        self.notebook.add(self.tab_lcd, text="  3. LCD & Telemetri Testi  ")
        self.notebook.add(self.tab_display, text="  4. Ekran & Pit Ayarları  ")

        self._build_assign_tab()
        self._build_joystick_tab()
        self._build_lcd_tab()
        self._build_display_tab()

        # Status bar
        self.status_var = tk.StringVar(value="Hazır. Arduino Leonardo'ya bağlanıp tuşları düzenleyebilirsiniz.")
        status_bar = tk.Label(
            self.root, textvariable=self.status_var, bg=self.CARD_ALT, fg=self.MUTED,
            anchor="w", padx=12, pady=5, font=("Segoe UI", 9)
        )
        status_bar.pack(fill=tk.X)

    def _build_assign_tab(self):
        paned = tk.Frame(self.tab_assign, bg=self.BG)
        paned.pack(fill=tk.BOTH, expand=True, pady=6)

        # Left: Slot Treeview
        left = tk.Frame(paned, bg=self.CARD, padx=8, pady=8)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        hdr_row = tk.Frame(left, bg=self.CARD)
        hdr_row.pack(fill=tk.X, pady=(0, 6))
        tk.Label(hdr_row, text="iDrive & Harici Girişler (36 Slot)", bg=self.CARD, fg=self.FG, font=("Segoe UI", 11, "bold")).pack(side=tk.LEFT)

        self.mon_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            hdr_row,
            text="Fiziksel iDrive Tuşlarını Canlı İzle ($MON)",
            variable=self.mon_var,
            command=self._toggle_monitor,
        ).pack(side=tk.RIGHT)

        cols = ("slot", "group", "input", "type", "binding", "label")
        self.tree = ttk.Treeview(left, columns=cols, show="headings", selectmode="browse")
        self.tree.heading("slot", text="#")
        self.tree.heading("group", text="Mod")
        self.tree.heading("input", text="iDrive Tuşu / Yönü")
        self.tree.heading("type", text="Tür")
        self.tree.heading("binding", text="Atanan Tuş / Kombinasyon / Buton")
        self.tree.heading("label", text="LCD")

        self.tree.column("slot", width=36, anchor="center", stretch=False)
        self.tree.column("group", width=92, anchor="w", stretch=False)
        self.tree.column("input", width=190, anchor="w")
        self.tree.column("type", width=95, anchor="w", stretch=False)
        self.tree.column("binding", width=220, anchor="w")
        self.tree.column("label", width=80, anchor="center", stretch=False)

        vsb = ttk.Scrollbar(left, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

        # Right: Editor Panel
        right = tk.Frame(paned, bg=self.CARD, padx=14, pady=12, width=380)
        right.pack(side=tk.RIGHT, fill=tk.Y)
        right.pack_propagate(False)

        self.editor_title_var = tk.StringVar(value="Slot 0")
        tk.Label(right, textvariable=self.editor_title_var, bg=self.CARD, fg=self.FG, font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.editor_sub_var = tk.StringVar(value="")
        tk.Label(right, textvariable=self.editor_sub_var, bg=self.CARD, fg=self.MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 10))

        # Action type
        tk.Label(right, text="Atama Türü:", bg=self.CARD, fg=self.FG, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.act_type_var = tk.StringVar()
        self.act_type_combo = ttk.Combobox(
            right,
            textvariable=self.act_type_var,
            state="readonly",
            values=list(ACTION_TYPE_NAMES.values()),
        )
        self.act_type_combo.pack(fill=tk.X, pady=(3, 10))
        self.act_type_combo.bind("<<ComboboxSelected>>", lambda _e: self._update_editor_visibility())

        # Keyboard / Combo Frame
        self.kb_frame = tk.LabelFrame(
            right, text=" Klavye & Özel Kombinasyon ", bg=self.CARD, fg=self.FG, padx=10, pady=8
        )
        mod_row = tk.Frame(self.kb_frame, bg=self.CARD)
        mod_row.pack(fill=tk.X, pady=(0, 6))
        self.mod_ctrl = tk.BooleanVar()
        self.mod_shift = tk.BooleanVar()
        self.mod_alt = tk.BooleanVar()
        self.mod_gui = tk.BooleanVar()
        ttk.Checkbutton(mod_row, text="Ctrl", variable=self.mod_ctrl).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Checkbutton(mod_row, text="Shift", variable=self.mod_shift).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Checkbutton(mod_row, text="Alt", variable=self.mod_alt).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Checkbutton(mod_row, text="Win", variable=self.mod_gui).pack(side=tk.LEFT)

        tk.Label(self.kb_frame, text="Ana Tuş / Özel Karakter:", bg=self.CARD, fg=self.MUTED).pack(anchor="w")
        self.key_var = tk.StringVar()
        self.key_combo = ttk.Combobox(
            self.kb_frame,
            textvariable=self.key_var,
            state="readonly",
            values=[lbl for lbl, _ in KEY_OPTIONS],
        )
        self.key_combo.pack(fill=tk.X, pady=(3, 8))

        self.btn_capture_kb = ttk.Button(
            self.kb_frame,
            text="Klavyeden Yakala (Tuşa / Kombinasyona Bas)",
            command=self._start_keyboard_capture,
        )
        self.btn_capture_kb.pack(fill=tk.X)

        # Gamepad / Thrustmaster Frame
        self.gp_frame = tk.LabelFrame(
            right, text=" Gamepad / Thrustmaster Butonu ", bg=self.CARD, fg=self.FG, padx=10, pady=8
        )
        gp_row = tk.Frame(self.gp_frame, bg=self.CARD)
        gp_row.pack(fill=tk.X, pady=(0, 8))
        tk.Label(gp_row, text="Buton Numarası (1-32):", bg=self.CARD, fg=self.FG).pack(side=tk.LEFT)
        self.gp_btn_var = tk.IntVar(value=1)
        self.gp_spin = ttk.Spinbox(gp_row, from_=1, to=32, textvariable=self.gp_btn_var, width=6)
        self.gp_spin.pack(side=tk.RIGHT)

        self.btn_capture_tm = ttk.Button(
            self.gp_frame,
            text="Thrustmaster'dan Oku (Direksiyon Tuşuna Bas)",
            command=self._start_thrustmaster_capture,
        )
        self.btn_capture_tm.pack(fill=tk.X, pady=(0, 6))
        tk.Label(
            self.gp_frame,
            text=(
                "Arduino Leonardo Windows'ta 32 butonlu bir USB Gamepad "
                "olarak çalışır. Thrustmaster'dan okuduğunuz veya seçtiğiniz "
                "buton numarasını simüle eder."
            ),
            bg=self.CARD,
            fg=self.MUTED,
            wraplength=325,
            justify="left",
            font=("Segoe UI", 8),
        ).pack(anchor="w")

        # Internal Command Frame
        self.int_frame = tk.LabelFrame(
            right, text=" Dahili iDrive Komutu ", bg=self.CARD, fg=self.FG, padx=10, pady=8
        )
        self.int_var = tk.StringVar()
        self.int_combo = ttk.Combobox(
            self.int_frame,
            textvariable=self.int_var,
            state="readonly",
            values=[name for _, name in INTERNAL_ACTIONS],
        )
        self.int_combo.pack(fill=tk.X)

        # Common Options (Hold vs Tap & LCD Label)
        self.opt_frame = tk.Frame(right, bg=self.CARD)
        self.opt_frame.pack(fill=tk.X, pady=(10, 8))

        tk.Label(self.opt_frame, text="Basma Davranışı:", bg=self.CARD, fg=self.FG, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        hold_row1 = tk.Frame(self.opt_frame, bg=self.CARD)
        hold_row1.pack(fill=tk.X, pady=(2, 2))
        hold_row2 = tk.Frame(self.opt_frame, bg=self.CARD)
        hold_row2.pack(fill=tk.X, pady=(0, 8))
        self.behavior_var = tk.IntVar(value=0)
        ttk.Radiobutton(hold_row1, text="Tek Basım (Tap)", variable=self.behavior_var, value=0).pack(side=tk.LEFT, padx=(0, 12))
        ttk.Radiobutton(hold_row1, text="Basılı Tut (Hold)", variable=self.behavior_var, value=FLAG_HOLD).pack(side=tk.LEFT)
        ttk.Radiobutton(hold_row2, text="Switch Aç/Kapa (Çift Darbe)", variable=self.behavior_var, value=FLAG_BOTH_EDGES).pack(side=tk.LEFT)

        tk.Label(self.opt_frame, text="LCD Uyarı Etiketi (max 9 ASCII, boş=sessiz):", bg=self.CARD, fg=self.FG, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.label_var = tk.StringVar()
        self.label_entry = ttk.Entry(self.opt_frame, textvariable=self.label_var)
        self.label_entry.pack(fill=tk.X, pady=(3, 0))

        # Action Buttons
        btn_box = tk.Frame(right, bg=self.CARD)
        btn_box.pack(fill=tk.X, side=tk.BOTTOM, pady=(8, 0))
        ttk.Button(btn_box, text="Seçili Tuşa Uygula", style="Accent.TButton", command=self.apply_editor_to_slot).pack(fill=tk.X, pady=(0, 6))
        ttk.Button(btn_box, text="Arduino'da Test Et (Tuş/Buton Gönder)", command=self.test_selected_slot).pack(fill=tk.X)

        self._update_editor_visibility()

    def _build_joystick_tab(self):
        top = tk.Frame(self.tab_joy, bg=self.CARD, padx=12, pady=10)
        top.pack(fill=tk.X, padx=4, pady=6)

        tk.Label(top, text="Kontrolcü Seç:", bg=self.CARD, fg=self.FG, font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)
        self.joy_var = tk.StringVar()
        self.joy_combo = ttk.Combobox(top, textvariable=self.joy_var, state="readonly", width=48)
        self.joy_combo.pack(side=tk.LEFT, padx=8)
        ttk.Button(top, text="Listeyi Yenile", command=self.refresh_joysticks).pack(side=tk.LEFT, padx=4)

        self.joy_info_var = tk.StringVar(value="Basılı Butonlar: -")
        tk.Label(top, textvariable=self.joy_info_var, bg=self.CARD, fg=self.ACCENT_HOVER, font=("Segoe UI", 10, "bold")).pack(side=tk.RIGHT)

        grid_card = tk.Frame(self.tab_joy, bg=self.CARD, padx=14, pady=14)
        grid_card.pack(fill=tk.BOTH, expand=True, padx=4, pady=(0, 6))

        tk.Label(
            grid_card,
            text="Canlı 32-Buton Göstergesi (Hem Thrustmaster direksiyonu hem Arduino iDrive Gamepad'i buradan görebilirsiniz)",
            bg=self.CARD,
            fg=self.MUTED,
        ).pack(anchor="w", pady=(0, 10))

        grid = tk.Frame(grid_card, bg=self.CARD)
        grid.pack(fill=tk.BOTH, expand=True)
        self.led_widgets.clear()
        for i in range(32):
            r, c = divmod(i, 8)
            lbl = tk.Label(
                grid,
                text=f"B{i + 1}",
                bg=self.CARD_ALT,
                fg=self.MUTED,
                font=("Segoe UI", 10, "bold"),
                width=8,
                height=2,
                relief="flat",
            )
            lbl.grid(row=r, column=c, padx=6, pady=6, sticky="nsew")
            self.led_widgets.append(lbl)
        for c in range(8):
            grid.columnconfigure(c, weight=1)
        for r in range(4):
            grid.rowconfigure(r, weight=1)

        test_bar = tk.Frame(grid_card, bg=self.CARD, pady=8)
        test_bar.pack(fill=tk.X)
        tk.Label(test_bar, text="Arduino'dan Gamepad Butonu Simüle Et:", bg=self.CARD, fg=self.FG).pack(side=tk.LEFT)
        self.sim_gp_var = tk.IntVar(value=1)
        ttk.Spinbox(test_bar, from_=1, to=32, textvariable=self.sim_gp_var, width=6).pack(side=tk.LEFT, padx=8)
        ttk.Button(test_bar, text="Buton Sinyali Gönder", style="Accent.TButton", command=self._pulse_raw_gamepad).pack(side=tk.LEFT)

    def _build_lcd_tab(self):
        card = tk.Frame(self.tab_lcd, bg=self.CARD, padx=16, pady=14)
        card.pack(fill=tk.BOTH, expand=True, padx=4, pady=6)

        tk.Label(
            card,
            text="LCD & Shift Light Test Paneli",
            bg=self.CARD,
            fg=self.FG,
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w")
        tk.Label(
            card,
            text=(
                "SimHub kapalıyken LCD 'WAITING SIMHUB' gösterir. Aşağıdan SimHub açık + Oyun kapalı (GR=0 -> 'READY TO RACE') "
                "veya Oyun açık (GR=1) paketleri göndererek ekranı test edebilirsiniz."
            ),
            bg=self.CARD,
            fg=self.MUTED,
            wraplength=920,
            justify="left",
        ).pack(anchor="w", pady=(4, 14))

        row1 = tk.Frame(card, bg=self.CARD)
        row1.pack(fill=tk.X, pady=6)
        self.tel_game_var = tk.BooleanVar(value=True)
        self.tel_pit_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(row1, text="Oyun Çalışıyor (GR=1, kapalıysa READY TO RACE)", variable=self.tel_game_var).pack(side=tk.LEFT, padx=(0, 20))
        ttk.Checkbutton(row1, text="Pit Limiter (P=1)", variable=self.tel_pit_var).pack(side=tk.LEFT)

        row2 = tk.Frame(card, bg=self.CARD)
        row2.pack(fill=tk.X, pady=8)
        tk.Label(row2, text="Vites:", bg=self.CARD, fg=self.FG).pack(side=tk.LEFT)
        self.tel_gear_var = tk.StringVar(value="3")
        ttk.Combobox(row2, textvariable=self.tel_gear_var, values=["R", "N", "1", "2", "3", "4", "5", "6"], width=5, state="readonly").pack(side=tk.LEFT, padx=(6, 18))

        tk.Label(row2, text="Hız (km/h):", bg=self.CARD, fg=self.FG).pack(side=tk.LEFT)
        self.tel_spd_var = tk.IntVar(value=145)
        ttk.Spinbox(row2, from_=0, to=400, textvariable=self.tel_spd_var, width=6).pack(side=tk.LEFT, padx=(6, 18))

        tk.Label(row2, text="RPM (Max 8000):", bg=self.CARD, fg=self.FG).pack(side=tk.LEFT)
        self.tel_rpm_var = tk.IntVar(value=6200)
        tk.Scale(
            row2, from_=800, to=8000, orient=tk.HORIZONTAL, variable=self.tel_rpm_var,
            bg=self.CARD, fg=self.FG, highlightthickness=0, length=260
        ).pack(side=tk.LEFT, padx=8)

        row3 = tk.Frame(card, bg=self.CARD)
        row3.pack(fill=tk.X, pady=12)
        ttk.Button(row3, text="Tek Paket Gönder", style="Accent.TButton", command=self.send_single_telemetry).pack(side=tk.LEFT, padx=(0, 8))
        self.btn_auto_race = ttk.Button(row3, text="Oto-Yarış Simülasyonu Başlat", command=self.toggle_auto_race)
        self.btn_auto_race.pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(row3, text="Durum Sorgula ($STATUS)", command=lambda: self._send_cmd("$STATUS")).pack(side=tk.LEFT)

        self.lcd_status_var = tk.StringVar(value="Durum: -")
        tk.Label(card, textvariable=self.lcd_status_var, bg=self.CARD, fg=self.ACCENT_HOVER, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(8, 0))

    def _build_display_tab(self):
        container = tk.Frame(self.tab_display, bg=self.BG)
        container.pack(fill=tk.BOTH, expand=True, padx=4, pady=6)

        # Left column: Pit Limiter speed + Sleep + SimHub connect/disconnect strings
        left_col = tk.Frame(container, bg=self.CARD, padx=14, pady=12)
        left_col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        tk.Label(
            left_col,
            text="Pit Limiter LCD Yanıp Sönme Hızı",
            bg=self.CARD,
            fg=self.FG,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w")
        tk.Label(
            left_col,
            text="0 ms = yanıp sönme kapalı (sabit ışık), 40–1000 ms arası ayarlanabilir.",
            bg=self.CARD,
            fg=self.MUTED,
        ).pack(anchor="w", pady=(2, 8))

        status_row = tk.Frame(left_col, bg=self.CARD)
        status_row.pack(fill=tk.X, pady=(0, 6))
        tk.Label(status_row, text="Seçili Hız:", bg=self.CARD, fg=self.FG, font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)
        tk.Label(
            status_row,
            textvariable=self.pit_flash_desc_var,
            bg=self.CARD,
            fg=self.ACCENT_HOVER,
            font=("Segoe UI", 10, "bold"),
        ).pack(side=tk.LEFT, padx=(8, 0))

        ctrl_row = tk.Frame(left_col, bg=self.CARD)
        ctrl_row.pack(fill=tk.X, pady=4)
        tk.Scale(
            ctrl_row,
            from_=0,
            to=1000,
            resolution=10,
            orient=tk.HORIZONTAL,
            variable=self.pit_flash_var,
            command=lambda _v: self._refresh_pit_flash_desc(),
            bg=self.CARD,
            fg=self.FG,
            troughcolor=self.INPUT_BG,
            activebackground=self.ACCENT,
            highlightthickness=0,
            length=280,
        ).pack(side=tk.LEFT, padx=(0, 12))

        ttk.Label(ctrl_row, text="ms:", style="Card.TLabel").pack(side=tk.LEFT)
        spin = ttk.Spinbox(
            ctrl_row,
            from_=0,
            to=1000,
            increment=20,
            textvariable=self.pit_flash_var,
            width=6,
            command=self._refresh_pit_flash_desc,
        )
        spin.pack(side=tk.LEFT, padx=(4, 0))
        spin.bind("<KeyRelease>", lambda _e: self._refresh_pit_flash_desc())

        preset_row1 = tk.Frame(left_col, bg=self.CARD)
        preset_row1.pack(fill=tk.X, pady=(8, 3))
        for title, ms in [("Kapalı (0)", 0), ("Çok Hızlı (60)", 60), ("Hızlı (120)", 120)]:
            ttk.Button(preset_row1, text=title, command=lambda v=ms: self._set_pit_flash_preset(v)).pack(side=tk.LEFT, padx=(0, 4))

        preset_row2 = tk.Frame(left_col, bg=self.CARD)
        preset_row2.pack(fill=tk.X, pady=(0, 8))
        for title, ms in [("Varsayılan (300)", 300), ("Yavaş (500)", 500), ("Çok Yavaş (750)", 750)]:
            ttk.Button(preset_row2, text=title, command=lambda v=ms: self._set_pit_flash_preset(v)).pack(side=tk.LEFT, padx=(0, 4))

        action_row = tk.Frame(left_col, bg=self.CARD)
        action_row.pack(fill=tk.X, pady=(4, 10))
        ttk.Button(action_row, text="Önizle & Uygula", style="Accent.TButton", command=self.apply_pit_flash).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(action_row, text="EEPROM'a Kaydet", command=self.save_pit_flash_eeprom).pack(side=tk.LEFT)

        # Idle Sleep & Media section
        sleep_box = tk.Frame(left_col, bg=self.CARD_ALT, padx=10, pady=8)
        sleep_box.pack(fill=tk.X, pady=(6, 0))
        tk.Label(sleep_box, text="Uyku & Medya Modu", bg=self.CARD_ALT, fg=self.FG, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        ttk.Checkbutton(
            sleep_box,
            text="SimHub kapalıyken arka ışığı kapat (dokununca 5 sn yanar)",
            variable=self.idle_sleep_var,
            command=self._toggle_idle_sleep,
        ).pack(anchor="w", pady=(4, 0))
        ttk.Checkbutton(
            sleep_box,
            text="SimHub kapalıyken Medya/Ses Modu (Tekerlek=Ses, Orta=Play, Sağ/Sol=Parça, Üst/Alt=Mute)",
            variable=self.idle_media_var,
            command=self._toggle_idle_media,
        ).pack(anchor="w", pady=(4, 0))
        ttk.Checkbutton(
            sleep_box,
            text="USB bağlı değilken / PC kapalıyken iDrive + LCD ışığını kapat",
            variable=self.usb_sleep_var,
            command=self._toggle_usb_sleep,
        ).pack(anchor="w", pady=(4, 0))

        # SimHub Connect / Disconnect Messages section
        sh_box = tk.Frame(left_col, bg=self.CARD_ALT, padx=10, pady=8)
        sh_box.pack(fill=tk.X, pady=(8, 0))
        tk.Label(
            sh_box,
            text="SimHub Açılış / Kapanış Mesajları",
            bg=self.CARD_ALT,
            fg=self.FG,
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w")
        tk.Label(
            sh_box,
            text="Custom Serial -> Javascript kutusuna yapıştırın:",
            bg=self.CARD_ALT,
            fg=self.MUTED,
        ).pack(anchor="w", pady=(2, 6))

        for title, expr, test_cmd in [
            ("Connect:", 'return "$HELLO\\n";', "$HELLO"),
            ("Disconnect:", 'return "$BYE\\n";', "$BYE"),
        ]:
            row = tk.Frame(sh_box, bg=self.CARD_ALT)
            row.pack(fill=tk.X, pady=2)
            tk.Label(row, text=title, bg=self.CARD_ALT, fg=self.FG, width=11, anchor="w").pack(side=tk.LEFT)
            ent = ttk.Entry(row, width=18)
            ent.insert(0, expr)
            ent.configure(state="readonly")
            ent.pack(side=tk.LEFT, padx=(0, 6))
            ttk.Button(row, text="Kopyala", command=lambda s=expr: self._copy_text(s)).pack(side=tk.LEFT, padx=(0, 4))
            ttk.Button(row, text=f"Test ({test_cmd})", command=lambda c=test_cmd: self._send_cmd(c)).pack(side=tk.LEFT)

        # Right column: Customizable 16x2 LCD Messages
        right_col = tk.Frame(container, bg=self.CARD, padx=14, pady=12, width=540)
        right_col.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        tk.Label(
            right_col,
            text="Özel LCD Ekran Yazıları (16×2 Karakter)",
            bg=self.CARD,
            fg=self.FG,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w")
        tk.Label(
            right_col,
            text=(
                "Her satır en fazla 16 ASCII karakter alır (Türkçe karakterler otomatik ASCII'ye çevrilir).\n"
                "Ready/Bekleme durumunda 2. satır boş bırakılırsa aktif mod (DRIVE / SETUP) gösterilir."
            ),
            bg=self.CARD,
            fg=self.MUTED,
            justify="left",
        ).pack(anchor="w", pady=(2, 10))

        for msg_id, title, _d1, _d2 in CUSTOM_MSG_META:
            box = tk.Frame(right_col, bg=self.CARD_ALT, padx=10, pady=7)
            box.pack(fill=tk.X, pady=4)

            hdr = tk.Frame(box, bg=self.CARD_ALT)
            hdr.pack(fill=tk.X)
            tk.Label(hdr, text=f"{msg_id + 1}. {title}", bg=self.CARD_ALT, fg=self.FG, font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
            ttk.Button(hdr, text="LCD'de Önizle", command=lambda mid=msg_id: self.preview_custom_msg(mid)).pack(side=tk.RIGHT)

            rows = tk.Frame(box, bg=self.CARD_ALT)
            rows.pack(fill=tk.X, pady=(4, 0))
            v1, v2 = self.msg_vars[msg_id]
            tk.Label(rows, text="1. Satır:", bg=self.CARD_ALT, fg=self.MUTED, width=8, anchor="w").pack(side=tk.LEFT)
            ttk.Entry(rows, textvariable=v1, width=21).pack(side=tk.LEFT, padx=(0, 10))
            tk.Label(rows, text="2. Satır:", bg=self.CARD_ALT, fg=self.MUTED, width=8, anchor="w").pack(side=tk.LEFT)
            ttk.Entry(rows, textvariable=v2, width=21).pack(side=tk.LEFT)

        msg_btns = tk.Frame(right_col, bg=self.CARD)
        msg_btns.pack(fill=tk.X, pady=(12, 0))
        ttk.Button(
            msg_btns,
            text="Yazıları Arduino'ya Kaydet (EEPROM)",
            style="Accent.TButton",
            command=self.save_custom_msgs_to_arduino,
        ).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(
            msg_btns,
            text="Varsayılan Yazılar",
            command=self.reset_default_custom_msgs,
        ).pack(side=tk.LEFT)

    # -----------------------------------------------------------------------
    # SERIAL CONNECTION & COMMANDS
    # -----------------------------------------------------------------------
    def refresh_ports(self):
        ports = win_serial.list_serial_ports()
        items = [f"{p} — {d}" if d != p else p for p, d in ports]
        self.port_combo["values"] = items
        if items:
            best = win_serial.find_arduino_port()
            for item in items:
                if item.startswith(best + " ") or item == best:
                    self.port_var.set(item)
                    break
            else:
                self.port_var.set(items[0])
        else:
            self.port_var.set("")

    def _selected_port_name(self) -> str:
        val = self.port_var.get().strip()
        return val.split(" — ", 1)[0].strip() if val else ""

    def toggle_connection(self):
        if self.serial_conn and self.serial_conn.is_open:
            self.disconnect()
        else:
            self.connect()

    def connect(self):
        port = self._selected_port_name()
        if not port:
            messagebox.showwarning("Port Yok", "Bağlanılacak bir COM port bulunamadı.")
            return
        try:
            conn = win_serial.WinSerial(port, baudrate=115200, timeout=0.15)
        except OSError as exc:
            messagebox.showerror("Bağlantı Hatası", f"{port} açılamadı:\n{exc}")
            return

        self.serial_conn = conn
        self.reader_stop.clear()
        self.reader_thread = threading.Thread(target=self._serial_reader_loop, daemon=True)
        self.reader_thread.start()

        self.conn_badge.configure(text=f"BAĞLI: {port}", bg="#1B3B2B", fg="#6EE7B7")
        self.btn_connect.configure(text="Bağlantıyı Kes")
        self.status_var.set(f"{port} bağlantısı kuruldu. Arduino yapılandırması okunuyor...")
        self.root.after(200, self.read_from_arduino)

    def disconnect(self):
        self.auto_race_active = False
        self.btn_auto_race.configure(text="Oto-Yarış Simülasyonu Başlat")
        self.mon_var.set(False)
        self.reader_stop.set()
        if self.serial_conn:
            try:
                with self.serial_lock:
                    self.serial_conn.close()
            except OSError:
                pass
            self.serial_conn = None
        self.conn_badge.configure(text="BAĞLI DEĞİL", bg="#3B2327", fg="#FCA5A5")
        self.btn_connect.configure(text="Bağlan")
        self.status_var.set("Bağlantı kesildi.")

    def _serial_reader_loop(self):
        while not self.reader_stop.is_set():
            conn = self.serial_conn
            if not conn or not conn.is_open:
                break
            try:
                line = conn.readline(timeout=0.1)
            except OSError:
                self.rx_queue.put("__DISCONNECTED__")
                break
            if line:
                text = line.decode("utf-8", errors="replace").strip()
                if text:
                    self.rx_queue.put(text)

    def _send_cmd(self, cmd: str, silent: bool = False) -> bool:
        if not self.serial_conn or not self.serial_conn.is_open:
            if not silent:
                messagebox.showinfo("Bağlı Değil", "Önce üstten Arduino portuna bağlanın.")
            return False
        try:
            with self.serial_lock:
                self.serial_conn.write_line(cmd)
            return True
        except OSError as exc:
            self.disconnect()
            if not silent:
                messagebox.showerror("Seri Port Hatası", str(exc))
            return False

    def _poll_rx_queue(self):
        try:
            while True:
                line = self.rx_queue.get_nowait()
                if line == "__DISCONNECTED__":
                    self.disconnect()
                    break
                self._handle_serial_line(line)
        except queue.Empty:
            pass
        self.root.after(40, self._poll_rx_queue)

    def _handle_serial_line(self, line: str):
        if line.startswith("CFG:"):
            if line == "CFG:END":
                self._populate_tree()
                self._load_slot_into_editor(self.selected_slot)
                self.status_var.set(f"Arduino üzerindeki {len(self.bindings)} tuş ayarı başarıyla okundu.")
            else:
                parsed = parse_cfg_line(line)
                if parsed:
                    idx, binding = parsed
                    if 0 <= idx < len(self.bindings):
                        self.bindings[idx] = binding
        elif line.startswith("EVT:"):
            try:
                slot = int(line[4:])
                if 0 <= slot < len(self.bindings):
                    self._select_tree_slot(slot)
                    self.status_var.set(f"iDrive sinyali algılandı -> Slot {slot}: {SLOT_META[slot][2]}")
            except ValueError:
                pass
        elif line.startswith("OPT:PITFLASH="):
            try:
                ms = int(line.split("=", 1)[1])
                self._update_pit_flash_state(ms)
            except ValueError:
                pass
        elif line.startswith("OPT:SLEEP="):
            try:
                val = int(line.split("=", 1)[1]) != 0
                self.idle_sleep = val
                self.idle_sleep_var.set(val)
            except ValueError:
                pass
        elif line.startswith("OPT:MEDIA="):
            try:
                val = int(line.split("=", 1)[1]) != 0
                self.idle_media = val
                self.idle_media_var.set(val)
            except ValueError:
                pass
        elif line.startswith("OPT:USBSLEEP="):
            try:
                val = int(line.split("=", 1)[1]) != 0
                self.usb_sleep = val
                self.usb_sleep_var.set(val)
            except ValueError:
                pass
        elif line.startswith("OK:SLEEP:"):
            try:
                val = int(line.split(":", 2)[2]) != 0
                self.idle_sleep = val
                self.idle_sleep_var.set(val)
                self.status_var.set("Uyku modu " + ("açıldı." if val else "kapatıldı."))
            except ValueError:
                pass
        elif line.startswith("OK:MEDIA:"):
            try:
                val = int(line.split(":", 2)[2]) != 0
                self.idle_media = val
                self.idle_media_var.set(val)
                self.status_var.set("Boşta Medya/Ses modu " + ("açıldı." if val else "kapatıldı."))
            except ValueError:
                pass
        elif line.startswith("OK:USBSLEEP:"):
            try:
                val = int(line.split(":", 2)[2]) != 0
                self.usb_sleep = val
                self.usb_sleep_var.set(val)
                self.status_var.set("USB yokken ışık kapatma " + ("açıldı." if val else "kapatıldı."))
            except ValueError:
                pass
        elif line == "OK:HELLO":
            self.status_var.set("Arduino: SimHub bağlandı ($HELLO -> SIMHUB CONNECTED).")
        elif line == "OK:BYE":
            self.status_var.set("Arduino: SimHub ayrıldı ($BYE -> WAITING SIMHUB).")
        elif line.startswith("MSG:"):
            parts = line[4:].split("|", 2)
            if len(parts) >= 2:
                try:
                    mid = int(parts[0])
                    if 0 <= mid < len(CUSTOM_MSG_META):
                        l1 = sanitize_lcd_text(parts[1])
                        l2 = sanitize_lcd_text(parts[2] if len(parts) > 2 else "")
                        self._set_custom_msg_ui(mid, l1, l2)
                except ValueError:
                    pass
        elif line.startswith("OK:MSG:"):
            self.status_var.set(f"Özel LCD yazısı EEPROM'a kaydedildi ({line}).")
        elif line.startswith("OK:TESTMSG:"):
            self.status_var.set(f"Özel LCD yazısı ekranda önizleniyor ({line}).")
        elif line.startswith("OK:PITFLASH:"):
            try:
                ms = int(line.split(":", 2)[2])
                self._update_pit_flash_state(ms)
                self.status_var.set(f"Pit Limiter flaş hızı {ms} ms olarak uygulandı (önizleme aktif).")
            except ValueError:
                pass
        elif line.startswith("STAT:"):
            self.lcd_status_var.set(f"Durum: {line[5:]}")
            self.status_var.set(f"Arduino durumu: {line}")
        elif line == "OK:SAVED":
            self.status_var.set("Tüm ayarlar Arduino EEPROM hafızasına kalıcı olarak kaydedildi!")
        elif line == "OK:RESET":
            self.read_from_arduino()
            self.status_var.set("Arduino varsayılan ayarlara sıfırlandı.")
        elif line.startswith("OK:"):
            self.status_var.set(f"Arduino: {line}")
        elif line.startswith("ERR:"):
            self.status_var.set(f"Arduino Hata: {line}")

    def read_from_arduino(self):
        if self._send_cmd("$PING"):
            self._send_cmd("$GETCFG")

    def save_to_arduino(self):
        if not self.serial_conn or not self.serial_conn.is_open:
            messagebox.showinfo("Bağlı Değil", "Kaydetmek için önce Arduino'ya bağlanın.")
            return
        self.apply_editor_to_slot(quiet=True)
        for idx, b in enumerate(self.bindings):
            if not self._send_cmd(b.to_set_command(idx), silent=True):
                return
            time.sleep(0.008)
        ms = self._sanitize_pit_flash_ms()
        self._send_cmd(f"$PITFLASH:{ms}", silent=True)
        sleep_flag = 1 if self.idle_sleep_var.get() else 0
        self._send_cmd(f"$SLEEP:{sleep_flag}", silent=True)
        media_flag = 1 if self.idle_media_var.get() else 0
        self._send_cmd(f"$MEDIA:{media_flag}", silent=True)
        usb_sleep_flag = 1 if self.usb_sleep_var.get() else 0
        self._send_cmd(f"$USBSLEEP:{usb_sleep_flag}", silent=True)
        self._sync_custom_msgs_from_vars()
        for mid, (l1, l2) in enumerate(self.custom_msgs):
            self._send_cmd(f"$MSG:{mid}|{l1}|{l2}", silent=True)
            time.sleep(0.01)
        time.sleep(0.01)
        self._send_cmd("$SAVE")

    def reset_defaults(self):
        self.bindings = copy.deepcopy(DEFAULT_BINDINGS)
        self._update_pit_flash_state(300)
        self.idle_sleep = True
        self.idle_sleep_var.set(True)
        self.idle_media = True
        self.idle_media_var.set(True)
        self.usb_sleep = True
        self.usb_sleep_var.set(True)
        for mid, _, d1, d2 in CUSTOM_MSG_META:
            self._set_custom_msg_ui(mid, d1, d2)
        self._populate_tree()
        self._load_slot_into_editor(self.selected_slot)
        if self.serial_conn and self.serial_conn.is_open:
            self._send_cmd("$RESET")
        else:
            self.status_var.set("Yerel ayarlar varsayılana döndürüldü.")

    def _set_custom_msg_ui(self, msg_id: int, l1: str, l2: str):
        self.custom_msgs[msg_id] = (l1, l2)
        v1, v2 = self.msg_vars[msg_id]
        v1.set(l1)
        v2.set(l2)

    def _sync_custom_msgs_from_vars(self):
        for mid in range(len(CUSTOM_MSG_META)):
            v1, v2 = self.msg_vars[mid]
            l1 = sanitize_lcd_text(v1.get())
            l2 = sanitize_lcd_text(v2.get())
            self._set_custom_msg_ui(mid, l1, l2)

    def preview_custom_msg(self, msg_id: int):
        v1, v2 = self.msg_vars[msg_id]
        l1 = sanitize_lcd_text(v1.get())
        l2 = sanitize_lcd_text(v2.get())
        self._set_custom_msg_ui(msg_id, l1, l2)
        if self._send_cmd(f"$MSG:{msg_id}|{l1}|{l2}"):
            time.sleep(0.015)
            self._send_cmd(f"$TESTMSG:{msg_id}")

    def save_custom_msgs_to_arduino(self):
        if not self.serial_conn or not self.serial_conn.is_open:
            messagebox.showinfo("Bağlı Değil", "Önce üstten Arduino portuna bağlanın.")
            return
        self._sync_custom_msgs_from_vars()
        for mid, (l1, l2) in enumerate(self.custom_msgs):
            if not self._send_cmd(f"$MSG:{mid}|{l1}|{l2}", silent=True):
                return
            time.sleep(0.015)
        self.status_var.set("Tüm özel LCD yazıları Arduino EEPROM'a kaydedildi!")

    def reset_default_custom_msgs(self):
        for mid, _, d1, d2 in CUSTOM_MSG_META:
            self._set_custom_msg_ui(mid, d1, d2)
        if self.serial_conn and self.serial_conn.is_open:
            self.save_custom_msgs_to_arduino()
        else:
            self.status_var.set("LCD yazıları varsayılana sıfırlandı.")

    def _copy_text(self, text: str):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.status_var.set(f"Panoya kopyalandı: {text}")

    def _toggle_idle_sleep(self):
        val = 1 if self.idle_sleep_var.get() else 0
        self.idle_sleep = bool(val)
        if self.serial_conn and self.serial_conn.is_open:
            self._send_cmd(f"$SLEEP:{val}", silent=True)

    def _toggle_idle_media(self):
        val = 1 if self.idle_media_var.get() else 0
        self.idle_media = bool(val)
        if self.serial_conn and self.serial_conn.is_open:
            self._send_cmd(f"$MEDIA:{val}", silent=True)

    def _toggle_usb_sleep(self):
        val = 1 if self.usb_sleep_var.get() else 0
        self.usb_sleep = bool(val)
        if self.serial_conn and self.serial_conn.is_open:
            self._send_cmd(f"$USBSLEEP:{val}", silent=True)

    def _sanitize_pit_flash_ms(self) -> int:
        try:
            val = int(self.pit_flash_var.get())
        except (TypeError, ValueError):
            val = 300
        if val <= 0:
            return 0
        return max(40, min(1000, val))

    def _update_pit_flash_state(self, ms: int):
        self.pit_flash_ms = ms
        self.pit_flash_var.set(ms)
        self._refresh_pit_flash_desc()

    def _refresh_pit_flash_desc(self):
        try:
            ms = int(self.pit_flash_var.get())
        except (TypeError, ValueError):
            ms = 300
        if ms <= 0:
            self.pit_flash_desc_var.set("Kapalı (0 ms — Sabit Işık)")
        elif ms <= 70:
            self.pit_flash_desc_var.set(f"{ms} ms — Çok Hızlı")
        elif ms <= 160:
            self.pit_flash_desc_var.set(f"{ms} ms — Hızlı")
        elif ms <= 350:
            self.pit_flash_desc_var.set(f"{ms} ms — Orta" + (" (Varsayılan)" if ms == 300 else ""))
        else:
            self.pit_flash_desc_var.set(f"{ms} ms — Yavaş")

    def _set_pit_flash_preset(self, ms: int):
        self._update_pit_flash_state(ms)
        if self.serial_conn and self.serial_conn.is_open:
            self.apply_pit_flash()

    def apply_pit_flash(self):
        ms = self._sanitize_pit_flash_ms()
        self._update_pit_flash_state(ms)
        self._send_cmd(f"$PITFLASH:{ms}")

    def save_pit_flash_eeprom(self):
        ms = self._sanitize_pit_flash_ms()
        self._update_pit_flash_state(ms)
        sleep_flag = 1 if self.idle_sleep_var.get() else 0
        media_flag = 1 if self.idle_media_var.get() else 0
        usb_sleep_flag = 1 if self.usb_sleep_var.get() else 0
        if self._send_cmd(f"$PITFLASH:{ms}"):
            self._send_cmd(f"$SLEEP:{sleep_flag}", silent=True)
            self._send_cmd(f"$MEDIA:{media_flag}", silent=True)
            self._send_cmd(f"$USBSLEEP:{usb_sleep_flag}", silent=True)
            time.sleep(0.01)
            self._send_cmd("$SAVE")

    def _toggle_monitor(self):
        cmd = "$MON:1" if self.mon_var.get() else "$MON:0"
        self._send_cmd(cmd, silent=True)

    # -----------------------------------------------------------------------
    # TREEVIEW & EDITOR LOGIC
    # -----------------------------------------------------------------------
    def _populate_tree(self):
        prev = self.selected_slot
        for iid in self.tree.get_children():
            self.tree.delete(iid)
        for idx, grp, name in SLOT_META:
            b = self.bindings[idx]
            t_short = {
                ACT_KEY: "Klavye",
                ACT_GAMEPAD: "Gamepad",
                ACT_INTERNAL: "Dahili",
                ACT_NONE: "Pasif",
            }.get(b.type, "?")
            self.tree.insert(
                "",
                tk.END,
                iid=str(idx),
                values=(idx, grp, name, t_short, b.format_summary(), b.label),
            )
        self._select_tree_slot(prev)

    def _select_tree_slot(self, slot: int):
        iid = str(slot)
        if self.tree.exists(iid):
            self.tree.selection_set(iid)
            self.tree.focus(iid)
            self.tree.see(iid)

    def _on_tree_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        slot = int(sel[0])
        self._load_slot_into_editor(slot)

    def _load_slot_into_editor(self, slot: int):
        self.selected_slot = slot
        _, grp, name = SLOT_META[slot]
        b = self.bindings[slot]
        self.editor_title_var.set(f"Slot {slot}: {name}")
        self.editor_sub_var.set(f"Mod: {grp}")

        self.act_type_var.set(ACTION_TYPE_NAMES.get(b.type, ACTION_TYPE_NAMES[ACT_NONE]))
        self.mod_ctrl.set(bool(b.modifiers & MOD_CTRL))
        self.mod_shift.set(bool(b.modifiers & MOD_SHIFT))
        self.mod_alt.set(bool(b.modifiers & MOD_ALT))
        self.mod_gui.set(bool(b.modifiers & MOD_GUI))

        if b.type == ACT_KEY:
            self.key_var.set(CODE_TO_KEY_LABEL.get(b.code, KEY_OPTIONS[0][0]))
        else:
            self.key_var.set(KEY_OPTIONS[0][0])

        self.gp_btn_var.set(b.code if (b.type == ACT_GAMEPAD and 1 <= b.code <= 32) else 1)

        if b.type == ACT_INTERNAL:
            self.int_var.set(INTERNAL_CODE_TO_NAME.get(b.code, INTERNAL_ACTIONS[0][1]))
        else:
            self.int_var.set(INTERNAL_ACTIONS[0][1])

        if b.flags & FLAG_HOLD:
            self.behavior_var.set(FLAG_HOLD)
        elif b.flags & FLAG_BOTH_EDGES:
            self.behavior_var.set(FLAG_BOTH_EDGES)
        else:
            self.behavior_var.set(0)
        self.label_var.set(b.label)
        self._update_editor_visibility()

    def _update_editor_visibility(self):
        act_type = NAME_TO_ACTION_TYPE.get(self.act_type_var.get(), ACT_NONE)
        self.kb_frame.pack_forget()
        self.gp_frame.pack_forget()
        self.int_frame.pack_forget()

        if act_type == ACT_KEY:
            self.kb_frame.pack(fill=tk.X, before=self.opt_frame)
        elif act_type == ACT_GAMEPAD:
            self.gp_frame.pack(fill=tk.X, before=self.opt_frame)
        elif act_type == ACT_INTERNAL:
            self.int_frame.pack(fill=tk.X, before=self.opt_frame)

    def _editor_to_binding(self) -> ActionBinding:
        act_type = NAME_TO_ACTION_TYPE.get(self.act_type_var.get(), ACT_NONE)
        mods = 0
        code = 0
        flags = int(self.behavior_var.get())

        if act_type == ACT_KEY:
            if self.mod_ctrl.get():
                mods |= MOD_CTRL
            if self.mod_shift.get():
                mods |= MOD_SHIFT
            if self.mod_alt.get():
                mods |= MOD_ALT
            if self.mod_gui.get():
                mods |= MOD_GUI
            code = KEY_LABEL_TO_CODE.get(self.key_var.get(), 32)
        elif act_type == ACT_GAMEPAD:
            try:
                code = max(1, min(32, int(self.gp_btn_var.get())))
            except (TypeError, ValueError):
                code = 1
        elif act_type == ACT_INTERNAL:
            code = INTERNAL_NAME_TO_CODE.get(self.int_var.get(), 1)
            flags = FLAG_BOTH_EDGES if (flags & FLAG_BOTH_EDGES) else 0

        label = sanitize_lcd_label(self.label_var.get())
        self.label_var.set(label)
        return ActionBinding(type=act_type, modifiers=mods, code=code, flags=flags, label=label)

    def apply_editor_to_slot(self, quiet: bool = False):
        slot = self.selected_slot
        binding = self._editor_to_binding()
        self.bindings[slot] = binding
        self._populate_tree()
        if self.serial_conn and self.serial_conn.is_open:
            self._send_cmd(binding.to_set_command(slot), silent=quiet)
        if not quiet:
            self.status_var.set(
                f"Slot {slot} güncellendi: {binding.format_summary()} "
                "(Kalıcı olması için 'Arduino'ya Kaydet' butonuna basın)"
            )

    def test_selected_slot(self):
        self.apply_editor_to_slot(quiet=True)
        self._send_cmd(f"$TEST:{self.selected_slot}")

    # -----------------------------------------------------------------------
    # LIVE KEYBOARD & THRUSTMASTER CAPTURE
    # -----------------------------------------------------------------------
    def _start_keyboard_capture(self):
        self.capturing_keyboard = True
        self.btn_capture_kb.configure(text="ŞİMDİ TUŞA VEYA KOMBİNASYONA BASIN...")
        self.status_var.set("Klavye yakalama aktif: İstediğiniz tuşa (Ctrl/Shift/Alt + Tuş) basın...")
        self.root.bind("<KeyPress>", self._on_capture_keypress)

    def _on_capture_keypress(self, event):
        if not self.capturing_keyboard:
            return
        # Wait for non-modifier key if modifier pressed first
        if event.keysym in MODIFIER_KEYSYMS:
            return
        res = tk_event_to_binding(event)
        self.capturing_keyboard = False
        self.root.unbind("<KeyPress>")
        self.btn_capture_kb.configure(text="Klavyeden Yakala (Tuşa / Kombinasyona Bas)")
        if res is None:
            self.status_var.set(f"Tuş tanınamadı: {event.keysym}")
            return "break"
        mods, code = res
        self.mod_ctrl.set(bool(mods & MOD_CTRL))
        self.mod_shift.set(bool(mods & MOD_SHIFT))
        self.mod_alt.set(bool(mods & MOD_ALT))
        self.mod_gui.set(bool(mods & MOD_GUI))
        if code in CODE_TO_KEY_LABEL:
            self.key_var.set(CODE_TO_KEY_LABEL[code])
        self.status_var.set(f"Yakalandı: {CODE_TO_KEY_LABEL.get(code, code)}")
        return "break"

    def _start_thrustmaster_capture(self):
        tm_id = win_joystick.find_thrustmaster_id()
        if tm_id is None:
            joys = win_joystick.list_joysticks()
            if not joys:
                messagebox.showwarning("Direksiyon Bulunamadı", "Bağlı bir Thrustmaster veya Gamepad bulunamadı.")
                return
            tm_id = joys[0].joy_id
        self.tm_capture_joy_id = tm_id
        self.tm_capture_base_mask = win_joystick.read_buttons(tm_id)
        self.tm_capture_deadline = time.monotonic() + 8.0
        self.capturing_thrustmaster = True
        self.btn_capture_tm.configure(text="DİREKSİYON TUŞUNA BASIN (8 sn)...")
        self.status_var.set("Thrustmaster dinleniyor: Atamak istediğiniz direksiyon butonuna basın...")

    # -----------------------------------------------------------------------
    # JOYSTICK TAB & LIVE POLLING
    # -----------------------------------------------------------------------
    def refresh_joysticks(self):
        self.joy_devices = win_joystick.list_joysticks()
        names = [f"[{d.joy_id}] {d.name} ({d.num_buttons} buton)" for d in self.joy_devices]
        self.joy_combo["values"] = names
        if names:
            # Prefer Arduino Gamepad if present, else Thrustmaster
            for idx, d in enumerate(self.joy_devices):
                if d.is_arduino or d.is_thrustmaster:
                    self.joy_var.set(names[idx])
                    break
            else:
                self.joy_var.set(names[0])
        else:
            self.joy_var.set("")

    def _selected_joy_id(self) -> Optional[int]:
        idx = self.joy_combo.current()
        if 0 <= idx < len(self.joy_devices):
            return self.joy_devices[idx].joy_id
        return None

    def _poll_joysticks_ui(self):
        # 1. Thrustmaster capture check
        if self.capturing_thrustmaster:
            if time.monotonic() > self.tm_capture_deadline:
                self.capturing_thrustmaster = False
                self.btn_capture_tm.configure(text="Thrustmaster'dan Oku (Direksiyon Tuşuna Bas)")
                self.status_var.set("Thrustmaster okuma zaman aşımına uğradı.")
            elif self.tm_capture_joy_id is not None:
                mask = win_joystick.read_buttons(self.tm_capture_joy_id)
                newly_pressed = mask & (~self.tm_capture_base_mask)
                if newly_pressed:
                    nums = win_joystick.pressed_button_numbers(newly_pressed)
                    if nums:
                        self.gp_btn_var.set(nums[0])
                        self.capturing_thrustmaster = False
                        self.btn_capture_tm.configure(text="Thrustmaster'dan Oku (Direksiyon Tuşuna Bas)")
                        self.status_var.set(f"Thrustmaster Buton {nums[0]} yakalandı!")

        # 2. Joystick LEDs on Tab 2
        joy_id = self._selected_joy_id()
        if joy_id is not None and self.led_widgets:
            mask = win_joystick.read_buttons(joy_id)
            pressed = win_joystick.pressed_button_numbers(mask)
            self.joy_info_var.set(
                "Basılı Butonlar: " + (", ".join(f"B{n}" for n in pressed) if pressed else "-")
            )
            for i, lbl in enumerate(self.led_widgets):
                if mask & (1 << i):
                    lbl.configure(bg=self.SUCCESS, fg="#FFFFFF")
                else:
                    lbl.configure(bg=self.CARD_ALT, fg=self.MUTED)

        self.root.after(45, self._poll_joysticks_ui)

    def _pulse_raw_gamepad(self):
        btn = max(1, min(32, int(self.sim_gp_var.get())))
        self._send_cmd(f"$TESTRAW:{ACT_GAMEPAD},0,{btn}")

    # -----------------------------------------------------------------------
    # PRESETS, JSON, & TELEMETRY TEST
    # -----------------------------------------------------------------------
    def apply_preset(self):
        choice = self.preset_var.get()
        if "Gamepad" in choice:
            self.bindings = build_gamepad_preset()
        else:
            self.bindings = copy.deepcopy(DEFAULT_BINDINGS)
        self._populate_tree()
        self._load_slot_into_editor(self.selected_slot)
        self.status_var.set(f"'{choice}' yüklendi. Arduino'ya yazmak için 'Arduino'ya Kaydet' butonunu kullanın.")

    def export_json(self):
        path = filedialog.asksaveasfilename(
            title="Profili Kaydet",
            defaultextension=".json",
            filetypes=[("JSON Dosyası", "*.json")],
        )
        if not path:
            return
        self._sync_custom_msgs_from_vars()
        payload = {
            "version": 10,
            "pitFlashMs": self._sanitize_pit_flash_ms(),
            "idleSleep": bool(self.idle_sleep_var.get()),
            "idleMedia": bool(self.idle_media_var.get()),
            "usbSleep": bool(self.usb_sleep_var.get()),
            "customMsgs": [{"l1": l1, "l2": l2} for l1, l2 in self.custom_msgs],
            "bindings": [asdict(b) for b in self.bindings],
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
        self.status_var.set(f"Profil kaydedildi: {path}")

    def import_json(self):
        path = filedialog.askopenfilename(
            title="Profil Yükle",
            filetypes=[("JSON Dosyası", "*.json")],
        )
        if not path:
            return
        with open(path, "r", encoding="utf-8") as f:
            payload = json.load(f)
        raw_list = payload.get("bindings", [])
        if len(raw_list) not in (30, len(SLOT_META)):
            messagebox.showerror("Hatalı Dosya", f"Profil 30 veya {len(SLOT_META)} slot içermiyor.")
            return
        loaded_bindings = [
            ActionBinding(
                type=int(item["type"]),
                modifiers=int(item["modifiers"]),
                code=int(item["code"]),
                flags=int(item["flags"]),
                label=sanitize_lcd_label(item.get("label", "")),
            )
            for item in raw_list
        ]
        if len(loaded_bindings) < len(SLOT_META):
            loaded_bindings.extend(copy.deepcopy(DEFAULT_BINDINGS[len(loaded_bindings) :]))
        self.bindings = loaded_bindings
        if "pitFlashMs" in payload:
            self._update_pit_flash_state(int(payload["pitFlashMs"]))
        if "idleSleep" in payload:
            val = bool(payload["idleSleep"])
            self.idle_sleep = val
            self.idle_sleep_var.set(val)
        if "idleMedia" in payload:
            val = bool(payload["idleMedia"])
            self.idle_media = val
            self.idle_media_var.set(val)
        if "usbSleep" in payload:
            val = bool(payload["usbSleep"])
            self.usb_sleep = val
            self.usb_sleep_var.set(val)
        if isinstance(payload.get("customMsgs"), list):
            for mid, item in enumerate(payload["customMsgs"][: len(CUSTOM_MSG_META)]):
                if isinstance(item, dict):
                    self._set_custom_msg_ui(
                        mid,
                        sanitize_lcd_text(item.get("l1", "")),
                        sanitize_lcd_text(item.get("l2", "")),
                    )
        self._populate_tree()
        self._load_slot_into_editor(self.selected_slot)
        self.status_var.set(f"Profil yüklendi: {path}")

    def send_single_telemetry(self):
        gr = 1 if self.tel_game_var.get() else 0
        pit = 1 if self.tel_pit_var.get() else 0
        pkt = (
            f"|G:{self.tel_gear_var.get()}|S:{self.tel_spd_var.get()}"
            f"|C:1:24.50|L:1:25.00|BS:1:23.10|D:-0.45"
            f"|T:2|F:54.5|M:1|A:3|LP:3"
            f"|R:{self.tel_rpm_var.get()}|MR:8000|P:{pit}|GR:{gr}"
        )
        self._send_cmd(pkt)

    def toggle_auto_race(self):
        if self.auto_race_active:
            self.auto_race_active = False
            self.btn_auto_race.configure(text="Oto-Yarış Simülasyonu Başlat")
            return
        if not self.serial_conn or not self.serial_conn.is_open:
            messagebox.showinfo("Bağlı Değil", "Önce Arduino portuna bağlanın.")
            return
        self.auto_race_active = True
        self.btn_auto_race.configure(text="Oto-Yarış Simülasyonunu Durdur")

    def _tick_auto_race(self):
        if self.auto_race_active and self.serial_conn and self.serial_conn.is_open:
            self.auto_sim_rpm += 220
            self.auto_sim_speed += 3
            if self.auto_sim_rpm > 7900:
                self.auto_sim_rpm = 5200
                self.auto_sim_gear = 1 if self.auto_sim_gear >= 6 else self.auto_sim_gear + 1
            if self.auto_sim_speed > 270:
                self.auto_sim_speed = 60
                self.auto_sim_gear = 2
                self.auto_sim_rpm = 4200
            pkt = (
                f"|G:{self.auto_sim_gear}|S:{self.auto_sim_speed}"
                f"|C:1:24.50|L:1:25.00|BS:1:23.10|D:-0.45"
                f"|T:2|F:54.5|M:1|A:3|LP:3"
                f"|R:{self.auto_sim_rpm}|MR:8000|P:0|GR:1"
            )
            self._send_cmd(pkt, silent=True)
        self.root.after(80, self._tick_auto_race)

    def _on_close(self):
        self.disconnect()
        self.root.destroy()


# ---------------------------------------------------------------------------
# AUTOMATED SELF-TEST & ENTRYPOINT
# ---------------------------------------------------------------------------
def run_selftest() -> int:
    assert len(SLOT_META) == 36
    assert len(DEFAULT_BINDINGS) == 36
    preset = build_gamepad_preset()
    assert len(preset) == 36
    assert preset[0].type == ACT_GAMEPAD and preset[0].code == 1
    assert "Aç/Kapa Darbe" in DEFAULT_BINDINGS[30].format_summary()

    # Round-trip CFG line parsing & $SET command formatting
    for idx, binding in enumerate(DEFAULT_BINDINGS):
        cmd = binding.to_set_command(idx)
        assert cmd.startswith(f"$SET:{idx},")
        cfg_line = "CFG:" + cmd[5:]
        parsed = parse_cfg_line(cfg_line)
        assert parsed is not None
        p_idx, p_b = parsed
        assert p_idx == idx
        assert p_b == binding

    # Keycode & Tkinter mapping sanity
    class DummyEvt:
        def __init__(self, keysym, state=0, char=""):
            self.keysym = keysym
            self.state = state
            self.char = char

    assert tk_event_to_binding(DummyEvt("a", state=0x0004)) == (MOD_CTRL, ord("a"))
    assert tk_event_to_binding(DummyEvt("F5", state=0x0001)) == (MOD_SHIFT, 0xC6)
    assert tk_event_to_binding(DummyEvt("space")) == (0, 32)
    assert sanitize_lcd_text("HOŞ GELDİNİZ ŞAMPİYON") == "HOS GELDINIZ SAM"

    # Pure-stdlib Windows hardware helpers
    ports = win_serial.list_serial_ports()
    joys = win_joystick.list_joysticks()

    # Tkinter UI initialization test
    root = tk.Tk()
    root.withdraw()
    app = IDriveConfiguratorApp(root)
    root.update_idletasks()
    assert len(app.tree.get_children()) == 36
    assert len(app.notebook.tabs()) == 4
    app._handle_serial_line("OPT:PITFLASH=250")
    assert app.pit_flash_ms == 250
    app._handle_serial_line("OPT:SLEEP=0")
    assert app.idle_sleep is False
    app._handle_serial_line("OPT:SLEEP=1")
    assert app.idle_sleep is True
    app._handle_serial_line("OPT:MEDIA=0")
    assert app.idle_media is False
    app._handle_serial_line("OPT:MEDIA=1")
    assert app.idle_media is True
    app._handle_serial_line("OPT:USBSLEEP=0")
    assert app.usb_sleep is False
    app._handle_serial_line("OPT:USBSLEEP=1")
    assert app.usb_sleep is True
    app._handle_serial_line("MSG:3|YARISA HAZIR|BOMBA GIBI")
    assert app.custom_msgs[3] == ("YARISA HAZIR", "BOMBA GIBI")
    app._on_close()

    print(f"SELFTEST OK (ports={len(ports)}, joysticks={len(joys)})")
    return 0


def main():
    if "--selftest" in sys.argv:
        raise SystemExit(run_selftest())
    root = tk.Tk()
    IDriveConfiguratorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
