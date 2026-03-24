"""
Capture AES encryption key from Tales of Arise's process memory.

Usage:
  1. Start Tales of Arise from Steam
  2. Wait until the title screen appears
  3. Run: py tools/capture_aes_key.py
  4. The key will be saved to aes_key.txt

Requires: pycryptodome (pip install pycryptodome)
Must be run as Administrator.
"""
import ctypes
import ctypes.wintypes as wt
import struct
import subprocess
import sys

try:
    from Crypto.Cipher import AES
except ImportError:
    print("pycryptodome not installed. Run: pip install pycryptodome")
    sys.exit(1)

PROCESS_VM_READ = 0x0010
PROCESS_QUERY_INFORMATION = 0x0400
MEM_COMMIT = 0x1000
READABLE = {0x02, 0x04, 0x20, 0x40}

kernel32 = ctypes.windll.kernel32


class MEMORY_BASIC_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("BaseAddress", ctypes.c_uint64),
        ("AllocationBase", ctypes.c_uint64),
        ("AllocationProtect", wt.DWORD),
        ("_pad1", wt.DWORD),
        ("RegionSize", ctypes.c_uint64),
        ("State", wt.DWORD),
        ("Protect", wt.DWORD),
        ("Type", wt.DWORD),
        ("_pad2", wt.DWORD),
    ]


def find_process(name):
    try:
        out = subprocess.check_output(
            ["tasklist", "/FI", f"IMAGENAME eq {name}", "/FO", "CSV", "/NH"],
            text=True, stderr=subprocess.DEVNULL,
        )
        for line in out.strip().split("\n"):
            if name.lower() in line.lower():
                parts = line.strip('"').split('","')
                if len(parts) >= 2:
                    return int(parts[1])
    except Exception:
        pass
    return None


def read_mem(handle, addr, size):
    buf = ctypes.create_string_buffer(size)
    n = ctypes.c_size_t()
    if kernel32.ReadProcessMemory(handle, ctypes.c_void_p(addr), buf, size, ctypes.byref(n)):
        return buf.raw[: n.value]
    return None


def main():
    pak_path = r"D:\SteamLibrary\steamapps\common\Tales of Arise\Arise\Content\Paks\pakchunk0-WindowsNoEditor.pak"

    pid = find_process("Tales of Arise.exe")
    if not pid:
        print("Tales of Arise is not running.")
        print("Start the game, wait for the title screen, then run this script.")
        sys.exit(1)

    print(f"Found game process (PID {pid})")

    handle = kernel32.OpenProcess(PROCESS_VM_READ | PROCESS_QUERY_INFORMATION, False, pid)
    if not handle:
        err = kernel32.GetLastError()
        print(f"Cannot open process (error {err}). Run as Administrator.")
        sys.exit(1)

    # Read encrypted first block of PAK index
    with open(pak_path, "rb") as f:
        f.seek(16492563257)
        enc = f.read(16)

    print("Scanning game memory for AES key... (this may take a minute)")

    mbi = MEMORY_BASIC_INFORMATION()
    addr = 0
    found = []
    scanned = 0

    while addr < 0x7FFFFFFFFFFF:
        r = kernel32.VirtualQueryEx(handle, ctypes.c_uint64(addr), ctypes.byref(mbi), ctypes.sizeof(mbi))
        if r == 0:
            break

        base = mbi.BaseAddress
        size = mbi.RegionSize
        if base == 0 and size == 0:
            break

        if (mbi.State == MEM_COMMIT
                and mbi.Protect in READABLE
                and 0 < size < 100_000_000):
            data = read_mem(handle, base, min(size, 10_000_000))
            if data:
                scanned += len(data)
                for off in range(0, len(data) - 32, 16):
                    key = data[off : off + 32]
                    if key[:8] == b"\x00" * 8:
                        continue
                    if len(set(key)) < 8:
                        continue
                    try:
                        d = AES.new(key, AES.MODE_ECB).decrypt(enc)
                        n = struct.unpack("<i", d[:4])[0]
                        # Check multiple mount point patterns:
                        # "../../../" (len=10), "/" (len=2), or any short ASCII path
                        if 1 <= n <= 50:
                            rest = d[4 : 4 + min(n, 12)]
                            # Must be printable ASCII or null
                            if all(b == 0 or 0x20 <= b < 0x7F for b in rest):
                                txt = rest.decode("ascii", errors="replace").rstrip("\x00")
                                if txt and (
                                    "/" in txt or "\\" in txt or "." in txt
                                    or txt == "" or n <= 2
                                ):
                                    hk = "0x" + key.hex().upper()
                                    if hk not in [k for k, _ in found]:
                                        found.append((hk, txt))
                                        print(f"\nFOUND: {hk}  (mount='{txt}', len={n})")
                    except Exception:
                        continue

        addr = base + max(size, 0x1000)

    kernel32.CloseHandle(handle)
    print(f"\nScanned {scanned / 1024 / 1024:.0f} MB of game memory")

    if found:
        print(f"\n{'=' * 60}")
        for key, mount in found:
            print(f"AES Key: {key}")
            print(f"Mount:   {mount}")
        with open("aes_key.txt", "w") as f:
            for key, _ in found:
                f.write(key + "\n")
        print("\nSaved to aes_key.txt")
        print("Paste this key into FModel's AES Manager.")
    else:
        print("\nNo keys found. Make sure the game is fully loaded.")


if __name__ == "__main__":
    main()
