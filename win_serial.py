"""Pure-stdlib Windows serial port enumeration and Win32 COMM I/O."""

import ctypes
import ctypes.wintypes as wt
import re
import time
import winreg

GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
OPEN_EXISTING = 3
INVALID_HANDLE_VALUE = wt.HANDLE(-1).value
PURGE_RXCLEAR = 0x0008
PURGE_TXCLEAR = 0x0004
SETDTR = 5
CLRDTR = 6
SETRTS = 3
CLRRTS = 4


class DCB(ctypes.Structure):
    _fields_ = [
        ("DCBlength", wt.DWORD),
        ("BaudRate", wt.DWORD),
        ("fBitFields", wt.DWORD),
        ("wReserved", wt.WORD),
        ("XonLim", wt.WORD),
        ("XoffLim", wt.WORD),
        ("ByteSize", wt.BYTE),
        ("Parity", wt.BYTE),
        ("StopBits", wt.BYTE),
        ("XonChar", ctypes.c_char),
        ("XoffChar", ctypes.c_char),
        ("ErrorChar", ctypes.c_char),
        ("EofChar", ctypes.c_char),
        ("EvtChar", ctypes.c_char),
        ("wReserved1", wt.WORD),
    ]


class COMMTIMEOUTS(ctypes.Structure):
    _fields_ = [
        ("ReadIntervalTimeout", wt.DWORD),
        ("ReadTotalTimeoutMultiplier", wt.DWORD),
        ("ReadTotalTimeoutConstant", wt.DWORD),
        ("WriteTotalTimeoutMultiplier", wt.DWORD),
        ("WriteTotalTimeoutConstant", wt.DWORD),
    ]


_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

_kernel32.CreateFileW.argtypes = [
    wt.LPCWSTR,
    wt.DWORD,
    wt.DWORD,
    wt.LPVOID,
    wt.DWORD,
    wt.DWORD,
    wt.HANDLE,
]
_kernel32.CreateFileW.restype = wt.HANDLE

_kernel32.CloseHandle.argtypes = [wt.HANDLE]
_kernel32.CloseHandle.restype = wt.BOOL

_kernel32.GetCommState.argtypes = [wt.HANDLE, ctypes.POINTER(DCB)]
_kernel32.GetCommState.restype = wt.BOOL

_kernel32.SetCommState.argtypes = [wt.HANDLE, ctypes.POINTER(DCB)]
_kernel32.SetCommState.restype = wt.BOOL

_kernel32.SetCommTimeouts.argtypes = [wt.HANDLE, ctypes.POINTER(COMMTIMEOUTS)]
_kernel32.SetCommTimeouts.restype = wt.BOOL

_kernel32.PurgeComm.argtypes = [wt.HANDLE, wt.DWORD]
_kernel32.PurgeComm.restype = wt.BOOL

_kernel32.EscapeCommFunction.argtypes = [wt.HANDLE, wt.DWORD]
_kernel32.EscapeCommFunction.restype = wt.BOOL

_kernel32.ReadFile.argtypes = [
    wt.HANDLE,
    wt.LPVOID,
    wt.DWORD,
    ctypes.POINTER(wt.DWORD),
    wt.LPVOID,
]
_kernel32.ReadFile.restype = wt.BOOL

_kernel32.WriteFile.argtypes = [
    wt.HANDLE,
    wt.LPCVOID,
    wt.DWORD,
    ctypes.POINTER(wt.DWORD),
    wt.LPVOID,
]
_kernel32.WriteFile.restype = wt.BOOL


def _port_sort_key(port_name: str):
    m = re.search(r"(\d+)$", port_name or "")
    return (0, int(m.group(1))) if m else (1, port_name)


def _lookup_usb_friendly_names() -> dict:
    """Scan HKLM USB Enum registry keys to map COMx -> friendly device name."""
    names = {}
    base_path = r"SYSTEM\CurrentControlSet\Enum\USB"
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base_path) as usb_key:
            i = 0
            while True:
                try:
                    dev_id = winreg.EnumKey(usb_key, i)
                    i += 1
                except OSError:
                    break
                try:
                    with winreg.OpenKey(usb_key, dev_id) as dev_key:
                        j = 0
                        while True:
                            try:
                                inst_id = winreg.EnumKey(dev_key, j)
                                j += 1
                            except OSError:
                                break
                            try:
                                with winreg.OpenKey(dev_key, inst_id) as inst_key:
                                    try:
                                        with winreg.OpenKey(
                                            inst_key, "Device Parameters"
                                        ) as dp:
                                            port_name, _ = winreg.QueryValueEx(
                                                dp, "PortName"
                                            )
                                    except OSError:
                                        continue
                                    try:
                                        friendly, _ = winreg.QueryValueEx(
                                            inst_key, "FriendlyName"
                                        )
                                    except OSError:
                                        friendly = port_name
                                    if isinstance(port_name, str) and port_name.startswith(
                                        "COM"
                                    ):
                                        names[port_name] = str(friendly)
                            except OSError:
                                continue
                except OSError:
                    continue
    except OSError:
        pass
    return names


def list_serial_ports():
    """Return sorted list of (port_name, description) tuples for active serial ports."""
    ports = []
    friendly_map = _lookup_usb_friendly_names()
    try:
        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DEVICEMAP\SERIALCOMM"
        ) as key:
            idx = 0
            while True:
                try:
                    _, val, _ = winreg.EnumValue(key, idx)
                    idx += 1
                    port = str(val).strip()
                    if port:
                        desc = friendly_map.get(port, port)
                        ports.append((port, desc))
                except OSError:
                    break
    except OSError:
        pass

    ports.sort(key=lambda item: _port_sort_key(item[0]))
    return ports


def find_arduino_port(default: str = "COM7") -> str:
    """Return the best matching Arduino Leonardo COM port, or fallback default."""
    ports = list_serial_ports()
    for port, desc in ports:
        low = desc.lower()
        if "leonardo" in low or "arduino" in low:
            return port
    if ports:
        return ports[0][0]
    return default


class WinSerial:
    """Lightweight Win32 serial port wrapper compatible with Arduino Leonardo USB CDC."""

    def __init__(self, port: str, baudrate: int = 115200, timeout: float = 0.15):
        self.port = port
        self.baudrate = int(baudrate)
        self.timeout = float(timeout)
        self._handle = None
        self._rx_buf = bytearray()
        self.open()

    @property
    def is_open(self) -> bool:
        return self._handle is not None

    def open(self):
        if self._handle is not None:
            return
        dev_path = f"\\\\.\\{self.port}"
        handle = _kernel32.CreateFileW(
            dev_path,
            GENERIC_READ | GENERIC_WRITE,
            0,
            None,
            OPEN_EXISTING,
            0,
            None,
        )
        if not handle or handle == INVALID_HANDLE_VALUE:
            err = ctypes.get_last_error()
            raise OSError(err, f"Seri port acilamadi ({self.port}): WinError {err}")

        try:
            dcb = DCB()
            dcb.DCBlength = ctypes.sizeof(DCB)
            if not _kernel32.GetCommState(handle, ctypes.byref(dcb)):
                raise OSError(ctypes.get_last_error(), "GetCommState hatasi")

            dcb.BaudRate = self.baudrate
            dcb.ByteSize = 8
            dcb.Parity = 0
            dcb.StopBits = 0
            # fBinary=1 (bit 0), fDtrControl=ENABLE (bit 4), fRtsControl=ENABLE (bit 12)
            dcb.fBitFields = (1 << 0) | (1 << 4) | (1 << 12)
            if not _kernel32.SetCommState(handle, ctypes.byref(dcb)):
                raise OSError(ctypes.get_last_error(), "SetCommState hatasi")

            timeout_ms = max(10, int(self.timeout * 1000))
            timeouts = COMMTIMEOUTS(
                ReadIntervalTimeout=15,
                ReadTotalTimeoutMultiplier=0,
                ReadTotalTimeoutConstant=timeout_ms,
                WriteTotalTimeoutMultiplier=0,
                WriteTotalTimeoutConstant=500,
            )
            if not _kernel32.SetCommTimeouts(handle, ctypes.byref(timeouts)):
                raise OSError(ctypes.get_last_error(), "SetCommTimeouts hatasi")

            _kernel32.EscapeCommFunction(handle, SETDTR)
            _kernel32.EscapeCommFunction(handle, SETRTS)
            _kernel32.PurgeComm(handle, PURGE_RXCLEAR | PURGE_TXCLEAR)
        except Exception:
            _kernel32.CloseHandle(handle)
            raise

        self._handle = handle
        self._rx_buf.clear()

    def close(self):
        if self._handle is not None:
            try:
                _kernel32.CloseHandle(self._handle)
            finally:
                self._handle = None
                self._rx_buf.clear()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def flush_input(self):
        if self._handle is None:
            return
        self._rx_buf.clear()
        _kernel32.PurgeComm(self._handle, PURGE_RXCLEAR)

    def write(self, data: bytes) -> int:
        if self._handle is None:
            raise OSError("Port kapali")
        if not data:
            return 0
        written = wt.DWORD(0)
        buf = ctypes.create_string_buffer(data)
        ok = _kernel32.WriteFile(
            self._handle, buf, len(data), ctypes.byref(written), None
        )
        if not ok:
            err = ctypes.get_last_error()
            raise OSError(err, f"Seri yazma hatasi: WinError {err}")
        return written.value

    def write_line(self, text: str) -> int:
        if not text.endswith("\n"):
            text += "\n"
        return self.write(text.encode("utf-8"))

    def read(self, size: int = 256) -> bytes:
        if self._handle is None:
            return b""
        buf = ctypes.create_string_buffer(size)
        read_bytes = wt.DWORD(0)
        ok = _kernel32.ReadFile(
            self._handle, buf, size, ctypes.byref(read_bytes), None
        )
        if not ok:
            err = ctypes.get_last_error()
            raise OSError(err, f"Seri okuma hatasi: WinError {err}")
        return buf.raw[: read_bytes.value]

    def readline(self, timeout: float = None) -> bytes:
        if self._handle is None:
            return b""
        deadline = time.monotonic() + (self.timeout if timeout is None else timeout)
        while True:
            nl_idx = self._rx_buf.find(b"\n")
            if nl_idx != -1:
                line = bytes(self._rx_buf[: nl_idx + 1])
                del self._rx_buf[: nl_idx + 1]
                return line
            if time.monotonic() >= deadline:
                return b""
            chunk = self.read(256)
            if chunk:
                self._rx_buf.extend(chunk)
            else:
                if time.monotonic() >= deadline:
                    return b""
                time.sleep(0.005)
