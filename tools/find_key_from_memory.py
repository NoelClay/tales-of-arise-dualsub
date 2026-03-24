"""
Find AES key by comparing decrypted PAK index in game memory
with encrypted PAK index on disk.

Usage: Start game, load a save, then run as Administrator.
"""
import ctypes
import ctypes.wintypes as wt
import struct
import subprocess
import sys

try:
    from Crypto.Cipher import AES
except ImportError:
    sys.exit("Install pycryptodome: pip install pycryptodome")

PROCESS_VM_READ = 0x0010
PROCESS_QUERY_INFORMATION = 0x0400
MEM_COMMIT = 0x1000
READABLE = {0x02, 0x04, 0x20, 0x40, 0x80}
kernel32 = ctypes.windll.kernel32


class MBI(ctypes.Structure):
    _fields_ = [
        ("BaseAddress", ctypes.c_uint64),
        ("AllocationBase", ctypes.c_uint64),
        ("AllocationProtect", wt.DWORD),
        ("_p1", wt.DWORD),
        ("RegionSize", ctypes.c_uint64),
        ("State", wt.DWORD),
        ("Protect", wt.DWORD),
        ("Type", wt.DWORD),
        ("_p2", wt.DWORD),
    ]


def find_pid(name):
    out = subprocess.check_output(
        ["tasklist", "/FI", f"IMAGENAME eq {name}", "/FO", "CSV", "/NH"],
        text=True, stderr=subprocess.DEVNULL,
    )
    for line in out.strip().split("\n"):
        if name.lower() in line.lower():
            parts = line.strip('"').split('","')
            if len(parts) >= 2:
                return int(parts[1])
    return None


def read_mem(h, addr, size):
    buf = ctypes.create_string_buffer(size)
    n = ctypes.c_size_t()
    if kernel32.ReadProcessMemory(h, ctypes.c_uint64(addr), buf, size, ctypes.byref(n)):
        return buf.raw[:n.value]
    return None


def main():
    pak_path = r"D:\SteamLibrary\steamapps\common\Tales of Arise\Arise\Content\Paks\pakchunk0-WindowsNoEditor.pak"
    exe_path = r"D:\SteamLibrary\steamapps\common\Tales of Arise\Arise\Binaries\Win64\Tales of Arise.exe.unpacked.exe"

    pid = find_pid("Tales of Arise.exe")
    if not pid:
        sys.exit("Game not running. Start it first.")

    h = kernel32.OpenProcess(PROCESS_VM_READ | PROCESS_QUERY_INFORMATION, False, pid)
    if not h:
        sys.exit(f"Cannot open process (error {kernel32.GetLastError()}). Run as Admin.")

    # Read encrypted index from disk
    with open(pak_path, "rb") as f:
        f.seek(16492563257)
        enc_blocks = f.read(256)  # first 256 bytes of encrypted index

    print(f"PID {pid}, scanning for decrypted PAK index in memory...")

    # Find all "../../../" occurrences in memory
    MOUNT = b"../../../"
    mbi = MBI()
    addr = 0
    mount_locations = []
    scanned = 0

    while addr < 0x7FFFFFFFFFFF:
        r = kernel32.VirtualQueryEx(h, ctypes.c_uint64(addr), ctypes.byref(mbi), ctypes.sizeof(mbi))
        if r == 0:
            break
        base, size = mbi.BaseAddress, mbi.RegionSize
        if base == 0 and size == 0:
            break

        if mbi.State == MEM_COMMIT and mbi.Protect in READABLE and 0 < size < 200_000_000:
            for chunk_off in range(0, size, 50_000_000):
                rs = min(50_000_000, size - chunk_off)
                data = read_mem(h, base + chunk_off, rs)
                if not data:
                    continue
                scanned += len(data)
                pos = 0
                while True:
                    idx = data.find(MOUNT, pos)
                    if idx == -1:
                        break
                    mem_addr = base + chunk_off + idx
                    mount_locations.append(mem_addr)
                    pos = idx + 1

        addr = base + max(size, 0x1000)

    print(f"Scanned {scanned // (1024*1024)} MB, found {len(mount_locations)} mount point occurrences")

    if not mount_locations:
        kernel32.CloseHandle(h)
        sys.exit("No mount points found.")

    # For each mount point, try to read backwards to find the FString length prefix
    # FString format: int32 length (including null), followed by ASCII bytes + null
    # "../../../" = 10 chars + null = length 10, or 9+null = length 10
    # So 4 bytes before "../../../" should be 0x0A000000 (little-endian 10)

    print("\nChecking mount point candidates...")
    valid_decrypted = []

    for mem_addr in mount_locations:
        # Read 4 bytes before the mount string (FString length prefix)
        prefix = read_mem(h, mem_addr - 4, 260)
        if not prefix:
            continue

        length = struct.unpack_from('<i', prefix, 0)[0]
        # Mount point "../../../" with null = 10 bytes, so length should be 10
        if length == 10 and prefix[4:13] == b'../../../' and prefix[13] == 0:
            # This is a valid FString mount point!
            # The 16-byte aligned block starting from (mem_addr - 4) is the decrypted first block
            decrypted_block = prefix[0:16]
            print(f"  Valid mount at 0x{mem_addr:016X}, decrypted block: {decrypted_block.hex()}")
            valid_decrypted.append((mem_addr - 4, decrypted_block))

    if not valid_decrypted:
        # Try length 11 (some UE4 versions count differently)
        for mem_addr in mount_locations:
            prefix = read_mem(h, mem_addr - 4, 260)
            if not prefix:
                continue
            length = struct.unpack_from('<i', prefix, 0)[0]
            if 8 <= length <= 15:
                decrypted_block = prefix[0:16]
                txt = prefix[4:4+length].decode('ascii', errors='replace')
                if '../' in txt:
                    print(f"  Mount at 0x{mem_addr:016X}, len={length}, text={txt!r}, block: {decrypted_block.hex()}")
                    valid_decrypted.append((mem_addr - 4, decrypted_block))

    kernel32.CloseHandle(h)

    if not valid_decrypted:
        print("No valid decrypted PAK index found.")
        sys.exit(1)

    # Now we have decrypted first block(s) and encrypted first block
    # Try to find AES key: for each candidate key in the unpacked exe,
    # check if AES_decrypt(encrypted_block, key) == decrypted_block
    enc_first = enc_blocks[:16]

    print(f"\nEncrypted first block:  {enc_first.hex()}")
    print(f"Decrypted first block:  {valid_decrypted[0][1].hex()}")
    print(f"\nScanning unpacked exe for AES key...")

    try:
        with open(exe_path, "rb") as f:
            exe = f.read()
    except FileNotFoundError:
        print(f"Unpacked exe not found at {exe_path}")
        print("Run Steamless first to create the unpacked exe.")
        sys.exit(1)

    target = valid_decrypted[0][1]
    found = []

    for off in range(0, len(exe) - 32, 4):
        key = exe[off:off + 32]
        if key[:4] == b'\x00\x00\x00\x00':
            continue
        if len(set(key)) < 4:
            continue
        try:
            d = AES.new(key, AES.MODE_ECB).decrypt(enc_first)
            if d == target:
                hk = "0x" + key.hex().upper()
                found.append(hk)
                print(f"\n*** FOUND AES KEY: {hk} ***")
                print(f"    at exe offset 0x{off:08X}")
        except:
            continue

    if found:
        with open("aes_key.txt", "w") as f:
            for k in found:
                f.write(k + "\n")
        print(f"\nKey saved to aes_key.txt")
    else:
        print("\nKey not found in unpacked exe.")
        print("The key may be computed at runtime rather than stored statically.")
        # Still useful: print the decrypted block so user can use it
        print(f"\nDecrypted index block: {target.hex()}")
        print("This confirms the PAK index structure but the key is runtime-generated.")


if __name__ == "__main__":
    main()
