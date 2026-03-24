"""
Dump locres data directly from Tales of Arise's process memory.
Bypasses PAK encryption by reading already-decrypted data from RAM.

Usage:
  1. Start Tales of Arise, wait past title screen (load a save if possible)
  2. Run as Administrator: py tools/dump_locres_from_memory.py
"""
import ctypes
import ctypes.wintypes as wt
import struct
import subprocess
import sys
import os

PROCESS_VM_READ = 0x0010
PROCESS_QUERY_INFORMATION = 0x0400
MEM_COMMIT = 0x1000
READABLE = {0x02, 0x04, 0x20, 0x40, 0x80}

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
    if kernel32.ReadProcessMemory(handle, ctypes.c_uint64(addr), buf, size, ctypes.byref(n)):
        return buf.raw[: n.value]
    return None


def main():
    pid = find_process("Tales of Arise.exe")
    if not pid:
        print("Tales of Arise is not running.")
        print("Start the game and load a save, then run this script.")
        sys.exit(1)

    print(f"Found game process (PID {pid})")

    handle = kernel32.OpenProcess(PROCESS_VM_READ | PROCESS_QUERY_INFORMATION, False, pid)
    if not handle:
        print(f"Cannot open process (error {kernel32.GetLastError()}). Run as Administrator.")
        sys.exit(1)

    # Strategy: Search game memory for the locres magic number
    # UE4 locres magic: 0E 14 74 75 67 4A 03 FC 4A 15 90 9D C3 37 7F 1B
    LOCRES_MAGIC = bytes([0x0E, 0x14, 0x74, 0x75, 0x67, 0x4A, 0x03, 0xFC,
                          0x4A, 0x15, 0x90, 0x9D, 0xC3, 0x37, 0x7F, 0x1B])

    # Also search for PAK file index patterns (decrypted file paths)
    PAK_PATTERN = b"../../../"
    LOCRES_EXT = b".locres"

    print("Scanning game memory for locres data and PAK index...")
    print("(This may take a few minutes)")

    mbi = MEMORY_BASIC_INFORMATION()
    addr = 0
    scanned = 0
    locres_found = []
    pak_index_found = []
    file_paths_found = set()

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
                and 0 < size < 200_000_000):

            # Read in chunks for large regions
            chunk_size = min(size, 50_000_000)
            for chunk_start in range(0, size, chunk_size):
                read_size = min(chunk_size, size - chunk_start)
                data = read_mem(handle, base + chunk_start, read_size)
                if not data:
                    continue

                scanned += len(data)

                # Search for locres magic
                pos = 0
                while True:
                    idx = data.find(LOCRES_MAGIC, pos)
                    if idx == -1:
                        break
                    mem_addr = base + chunk_start + idx
                    locres_found.append(mem_addr)
                    print(f"  Found locres magic at 0x{mem_addr:016X}")
                    pos = idx + 16

                # Search for PAK mount point (indicates decrypted PAK index)
                pos = 0
                while True:
                    idx = data.find(PAK_PATTERN, pos)
                    if idx == -1:
                        break
                    mem_addr = base + chunk_start + idx
                    if len(pak_index_found) < 5:
                        pak_index_found.append(mem_addr)
                        # Read surrounding context
                        context = data[max(0, idx-32):idx+128]
                        printable = context.decode('ascii', errors='replace')
                        print(f"  Found PAK mount point at 0x{mem_addr:016X}: ...{printable[:80]}...")
                    pos = idx + 8

                # Search for .locres file paths
                pos = 0
                while True:
                    idx = data.find(LOCRES_EXT, pos)
                    if idx == -1:
                        break
                    # Try to read the full path (go back to find start)
                    start = max(0, idx - 200)
                    snippet = data[start:idx + 7]
                    # Look for path-like characters
                    path_bytes = bytearray()
                    for i in range(len(snippet) - 1, -1, -1):
                        b = snippet[i]
                        if b in range(32, 127):
                            path_bytes.insert(0, b)
                        elif b == 0 and len(path_bytes) > 10:
                            break
                        else:
                            path_bytes.insert(0, ord('.'))
                    path_str = bytes(path_bytes).decode('ascii', errors='replace').strip('.\x00 ')
                    if '/' in path_str and len(path_str) > 15:
                        # Clean up path
                        slash_idx = path_str.find('/')
                        if slash_idx > 0:
                            # Find the start of the path
                            for ci in range(slash_idx - 1, -1, -1):
                                if not (path_str[ci].isalnum() or path_str[ci] in '/_-.'):
                                    path_str = path_str[ci+1:]
                                    break
                        if path_str not in file_paths_found and '.locres' in path_str:
                            file_paths_found.add(path_str)
                            print(f"  Found locres path: {path_str}")
                    pos = idx + 7

        addr = base + max(size, 0x1000)
        if scanned % (500 * 1024 * 1024) < 50_000_000:
            print(f"  ... scanned {scanned / 1024 / 1024:.0f} MB ...")

    kernel32.CloseHandle(handle)
    print(f"\nTotal scanned: {scanned / 1024 / 1024:.0f} MB")
    print(f"Locres magic found: {len(locres_found)} locations")
    print(f"PAK mount points found: {len(pak_index_found)} locations")
    print(f"Locres file paths found: {len(file_paths_found)}")

    if locres_found:
        print("\n=== LOCRES LOCATIONS ===")
        for addr in locres_found:
            print(f"  0x{addr:016X}")

        # Try to dump locres data from memory
        os.makedirs("extracted_from_memory", exist_ok=True)
        handle = kernel32.OpenProcess(PROCESS_VM_READ | PROCESS_QUERY_INFORMATION, False, pid)
        for i, loc_addr in enumerate(locres_found):
            # Read a large chunk starting from the locres magic
            # Locres files are typically 1-10 MB
            data = read_mem(handle, loc_addr, 20 * 1024 * 1024)
            if data:
                outfile = f"extracted_from_memory/locres_{i}_0x{loc_addr:016X}.locres"
                with open(outfile, 'wb') as f:
                    f.write(data)
                print(f"  Dumped {len(data)} bytes to {outfile}")
        kernel32.CloseHandle(handle)

    if file_paths_found:
        print("\n=== LOCRES FILE PATHS ===")
        for p in sorted(file_paths_found):
            print(f"  {p}")


if __name__ == "__main__":
    main()
