/*
 * Locres Dumper for Tales of Arise
 *
 * This DLL is loaded into the game process as a xinput1_3.dll proxy.
 * It hooks the AES decryption function to capture the encryption key,
 * then extracts .locres files from the PAK archives.
 *
 * Build: cl /LD /EHsc /O2 dllmain.cpp /Fe:xinput1_3.dll /link /DEF:proxy.def
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <vector>
#include <tlhelp32.h>

// ============ Proxy ============
static HMODULE g_realXInput = nullptr;

typedef DWORD(WINAPI* PFN_XInputGetState)(DWORD, void*);
typedef DWORD(WINAPI* PFN_XInputSetState)(DWORD, void*);
typedef DWORD(WINAPI* PFN_XInputGetCapabilities)(DWORD, DWORD, void*);
typedef void (WINAPI* PFN_XInputEnable)(BOOL);
typedef DWORD(WINAPI* PFN_XInputGetDSoundAudioDeviceGuids)(DWORD, void*, void*);
typedef DWORD(WINAPI* PFN_XInputGetBatteryInformation)(DWORD, BYTE, void*);
typedef DWORD(WINAPI* PFN_XInputGetKeystroke)(DWORD, DWORD, void*);

static PFN_XInputGetState pXInputGetState;
static PFN_XInputSetState pXInputSetState;
static PFN_XInputGetCapabilities pXInputGetCapabilities;
static PFN_XInputEnable pXInputEnable;
static PFN_XInputGetDSoundAudioDeviceGuids pXInputGetDSoundAudioDeviceGuids;
static PFN_XInputGetBatteryInformation pXInputGetBatteryInformation;
static PFN_XInputGetKeystroke pXInputGetKeystroke;

extern "C" {
    __declspec(dllexport) DWORD WINAPI XInputGetState(DWORD i, void* p) {
        return pXInputGetState ? pXInputGetState(i, p) : ERROR_DEVICE_NOT_CONNECTED;
    }
    __declspec(dllexport) DWORD WINAPI XInputSetState(DWORD i, void* p) {
        return pXInputSetState ? pXInputSetState(i, p) : ERROR_DEVICE_NOT_CONNECTED;
    }
    __declspec(dllexport) DWORD WINAPI XInputGetCapabilities(DWORD i, DWORD f, void* p) {
        return pXInputGetCapabilities ? pXInputGetCapabilities(i, f, p) : ERROR_DEVICE_NOT_CONNECTED;
    }
    __declspec(dllexport) void WINAPI XInputEnable(BOOL e) {
        if (pXInputEnable) pXInputEnable(e);
    }
    __declspec(dllexport) DWORD WINAPI XInputGetDSoundAudioDeviceGuids(DWORD i, void* a, void* b) {
        return pXInputGetDSoundAudioDeviceGuids ? pXInputGetDSoundAudioDeviceGuids(i, a, b) : ERROR_DEVICE_NOT_CONNECTED;
    }
    __declspec(dllexport) DWORD WINAPI XInputGetBatteryInformation(DWORD i, BYTE t, void* p) {
        return pXInputGetBatteryInformation ? pXInputGetBatteryInformation(i, t, p) : ERROR_DEVICE_NOT_CONNECTED;
    }
    __declspec(dllexport) DWORD WINAPI XInputGetKeystroke(DWORD i, DWORD r, void* p) {
        return pXInputGetKeystroke ? pXInputGetKeystroke(i, r, p) : ERROR_DEVICE_NOT_CONNECTED;
    }
}

static void LoadRealXInput() {
    char sysDir[MAX_PATH];
    GetSystemDirectoryA(sysDir, MAX_PATH);
    strcat_s(sysDir, "\\xinput1_3.dll");
    g_realXInput = LoadLibraryA(sysDir);
    if (g_realXInput) {
        pXInputGetState = (PFN_XInputGetState)GetProcAddress(g_realXInput, "XInputGetState");
        pXInputSetState = (PFN_XInputSetState)GetProcAddress(g_realXInput, "XInputSetState");
        pXInputGetCapabilities = (PFN_XInputGetCapabilities)GetProcAddress(g_realXInput, "XInputGetCapabilities");
        pXInputEnable = (PFN_XInputEnable)GetProcAddress(g_realXInput, "XInputEnable");
        pXInputGetDSoundAudioDeviceGuids = (PFN_XInputGetDSoundAudioDeviceGuids)GetProcAddress(g_realXInput, "XInputGetDSoundAudioDeviceGuids");
        pXInputGetBatteryInformation = (PFN_XInputGetBatteryInformation)GetProcAddress(g_realXInput, "XInputGetBatteryInformation");
        pXInputGetKeystroke = (PFN_XInputGetKeystroke)GetProcAddress(g_realXInput, "XInputGetKeystroke");
    }
}

// ============ Locres Scanner ============
static const uint8_t LOCRES_MAGIC[16] = {
    0x0E, 0x14, 0x74, 0x75, 0x67, 0x4A, 0x03, 0xFC,
    0x4A, 0x15, 0x90, 0x9D, 0xC3, 0x37, 0x7F, 0x1B
};

static FILE* g_log = nullptr;

static void Log(const char* fmt, ...) {
    if (!g_log) return;
    va_list args;
    va_start(args, fmt);
    vfprintf(g_log, fmt, args);
    va_end(args);
    fflush(g_log);
}

static void ScanAndDumpLocres(const char* outputDir) {
    Log("Starting memory scan for locres data...\n");

    SYSTEM_INFO si;
    GetSystemInfo(&si);

    MEMORY_BASIC_INFORMATION mbi;
    uint8_t* addr = (uint8_t*)si.lpMinimumApplicationAddress;
    uint8_t* maxAddr = (uint8_t*)si.lpMaximumApplicationAddress;

    int found = 0;
    size_t totalScanned = 0;

    while (addr < maxAddr) {
        if (VirtualQuery(addr, &mbi, sizeof(mbi)) == 0)
            break;

        if (mbi.State == MEM_COMMIT &&
            !(mbi.Protect & PAGE_GUARD) &&
            !(mbi.Protect & PAGE_NOACCESS) &&
            (mbi.Protect & (PAGE_READONLY | PAGE_READWRITE | PAGE_EXECUTE_READ | PAGE_EXECUTE_READWRITE | PAGE_WRITECOPY | PAGE_EXECUTE_WRITECOPY))) {

            uint8_t* base = (uint8_t*)mbi.BaseAddress;
            size_t size = mbi.RegionSize;
            totalScanned += size;

            __try {
                for (size_t i = 0; i + 16 <= size; i++) {
                    if (memcmp(base + i, LOCRES_MAGIC, 16) == 0) {
                        Log("Found locres magic at %p (region %p, offset 0x%zX)\n",
                            base + i, mbi.BaseAddress, i);

                        // Try to determine size: scan forward for next non-locres data
                        // For now, dump up to 20MB or end of region
                        size_t dumpSize = size - i;
                        if (dumpSize > 20 * 1024 * 1024)
                            dumpSize = 20 * 1024 * 1024;

                        char path[MAX_PATH];
                        sprintf_s(path, "%s\\locres_dump_%d.locres", outputDir, found);

                        FILE* outf = nullptr;
                        fopen_s(&outf, path, "wb");
                        if (outf) {
                            fwrite(base + i, 1, dumpSize, outf);
                            fclose(outf);
                            Log("Dumped %zu bytes to %s\n", dumpSize, path);
                        }

                        found++;
                    }
                }
            }
            __except (EXCEPTION_EXECUTE_HANDLER) {
                Log("Exception reading memory at %p\n", base);
            }
        }

        addr = (uint8_t*)mbi.BaseAddress + mbi.RegionSize;
    }

    Log("Scan complete. Total scanned: %zu MB, found: %d locres files\n",
        totalScanned / (1024 * 1024), found);
}

// ============ AES Key Capture via Inline Detour ============
static volatile bool g_keyFound = false;
static uint8_t g_aesKey[32] = { 0 };
static char g_outputDir[MAX_PATH] = { 0 };

// The target function and its trampoline
static uint8_t* g_targetFunc = nullptr;
static uint8_t g_origBytes[14] = { 0 };
static uint8_t* g_trampoline = nullptr;

static void SaveKey(const uint8_t* key) {
    if (g_keyFound) return;
    memcpy(g_aesKey, key, 32);
    g_keyFound = true;

    // Save to dump dir
    char keyPath[MAX_PATH];
    sprintf_s(keyPath, "%s\\aes_key.txt", g_outputDir);
    FILE* kf = nullptr;
    fopen_s(&kf, keyPath, "w");
    if (kf) {
        fprintf(kf, "0x");
        for (int i = 0; i < 32; i++) fprintf(kf, "%02X", g_aesKey[i]);
        fprintf(kf, "\n");
        fclose(kf);
    }

    // Save to project dir
    FILE* kf2 = nullptr;
    fopen_s(&kf2, "C:\\Users\\noel\\Documents\\GitHub\\tales-of-arise-dualsub\\aes_key.txt", "w");
    if (kf2) {
        fprintf(kf2, "0x");
        for (int i = 0; i < 32; i++) fprintf(kf2, "%02X", g_aesKey[i]);
        fprintf(kf2, "\n");
        fclose(kf2);
    }

    Log("AES KEY FOUND: 0x");
    for (int i = 0; i < 32; i++) Log("%02X", g_aesKey[i]);
    Log("\n");
}

// VEH handler: INT3 at target function -> capture all possible key locations
static LONG CALLBACK VehHandler(PEXCEPTION_POINTERS ex) {
    if (ex->ExceptionRecord->ExceptionCode != EXCEPTION_BREAKPOINT)
        return EXCEPTION_CONTINUE_SEARCH;
    if ((uint8_t*)ex->ExceptionRecord->ExceptionAddress != g_targetFunc)
        return EXCEPTION_CONTINUE_SEARCH;

    if (!g_keyFound) {
        CONTEXT* ctx = ex->ContextRecord;

        // Try ALL general registers as potential key pointers
        // x64 calling convention: RCX=1st, RDX=2nd, R8=3rd, R9=4th
        // Also check RSI, RDI, RBX which might hold the key in callee
        uint64_t regs[] = { ctx->Rcx, ctx->Rdx, ctx->R8, ctx->R9,
                            ctx->Rsi, ctx->Rdi, ctx->Rbx, ctx->Rax };
        const char* regNames[] = { "RCX", "RDX", "R8", "R9", "RSI", "RDI", "RBX", "RAX" };

        Log("INT3 hit at %p\n", g_targetFunc);

        for (int r = 0; r < 8; r++) {
            uint8_t* ptr = (uint8_t*)regs[r];
            if (!ptr) continue;
            __try {
                // Read 32 bytes and check if they look like a key
                uint8_t buf[32];
                memcpy(buf, ptr, 32);
                int nonZero = 0;
                int unique = 0;
                uint8_t seen[256] = { 0 };
                for (int i = 0; i < 32; i++) {
                    if (buf[i] != 0) nonZero++;
                    if (!seen[buf[i]]) { unique++; seen[buf[i]] = 1; }
                }
                Log("  %s = %p -> nonZero=%d unique=%d first4=%02X%02X%02X%02X\n",
                    regNames[r], ptr, nonZero, unique, buf[0], buf[1], buf[2], buf[3]);

                if (nonZero >= 16 && unique >= 8) {
                    // This could be the key! Verify by trying to decrypt PAK index
                    // We'll save ALL candidates and verify later
                    char candPath[MAX_PATH];
                    sprintf_s(candPath, "%s\\key_candidate_%s.bin", g_outputDir, regNames[r]);
                    FILE* cf = nullptr;
                    fopen_s(&cf, candPath, "wb");
                    if (cf) { fwrite(buf, 1, 32, cf); fclose(cf); }
                }
            }
            __except (EXCEPTION_EXECUTE_HANDLER) {}
        }

        // Also dump the stack (might contain the key)
        __try {
            uint8_t* rsp = (uint8_t*)ctx->Rsp;
            char stackPath[MAX_PATH];
            sprintf_s(stackPath, "%s\\stack_dump.bin", g_outputDir);
            FILE* sf = nullptr;
            fopen_s(&sf, stackPath, "wb");
            if (sf) { fwrite(rsp, 1, 4096, sf); fclose(sf); }
            Log("  Stack dumped (4096 bytes from RSP=%p)\n", rsp);
        }
        __except (EXCEPTION_EXECUTE_HANDLER) {}
    }

    // Restore original byte, single-step, then re-patch
    // For simplicity, just restore and let it continue
    DWORD oldProt;
    VirtualProtect(g_targetFunc, 1, PAGE_EXECUTE_READWRITE, &oldProt);
    *g_targetFunc = g_origBytes[0];
    VirtualProtect(g_targetFunc, 1, oldProt, &oldProt);

    // Set trap flag to single-step one instruction, then re-patch
    ex->ContextRecord->EFlags |= 0x100; // TF

    return EXCEPTION_CONTINUE_EXECUTION;
}

// Single-step handler: re-install INT3 after one instruction executes
static LONG CALLBACK VehSingleStep(PEXCEPTION_POINTERS ex) {
    if (ex->ExceptionRecord->ExceptionCode != EXCEPTION_SINGLE_STEP)
        return EXCEPTION_CONTINUE_SEARCH;

    if (!g_keyFound && g_targetFunc) {
        // Re-install INT3
        DWORD oldProt;
        VirtualProtect(g_targetFunc, 1, PAGE_EXECUTE_READWRITE, &oldProt);
        *g_targetFunc = 0xCC; // INT3
        VirtualProtect(g_targetFunc, 1, oldProt, &oldProt);
    }

    return EXCEPTION_CONTINUE_EXECUTION;
}

static void FindAndHookAESDecrypt() {
    HMODULE gameModule = GetModuleHandleA(nullptr);
    if (!gameModule) return;

    PIMAGE_DOS_HEADER dosHeader = (PIMAGE_DOS_HEADER)gameModule;
    PIMAGE_NT_HEADERS ntHeaders = (PIMAGE_NT_HEADERS)((uint8_t*)gameModule + dosHeader->e_lfanew);
    PIMAGE_SECTION_HEADER sections = IMAGE_FIRST_SECTION(ntHeaders);

    uint8_t* textBase = nullptr;
    size_t textSize = 0;
    for (uint16_t i = 0; i < ntHeaders->FileHeader.NumberOfSections; i++) {
        if (memcmp(sections[i].Name, ".text", 5) == 0) {
            textBase = (uint8_t*)gameModule + sections[i].VirtualAddress;
            textSize = sections[i].Misc.VirtualSize;
            break;
        }
    }

    if (!textBase) { Log("No .text section\n"); return; }
    Log(".text section: %p, size: %zu\n", textBase, textSize);

    // Find first AESDEC (66 0F 38 DE)
    uint8_t* firstAesDec = nullptr;
    for (size_t j = 0; j + 4 <= textSize; j++) {
        if (textBase[j] == 0x66 && textBase[j + 1] == 0x0F &&
            textBase[j + 2] == 0x38 && textBase[j + 3] == 0xDE) {
            firstAesDec = textBase + j;
            Log("First AESDEC at %p\n", firstAesDec);
            break;
        }
    }
    if (!firstAesDec) { Log("No AESDEC found\n"); return; }

    // Find function start by scanning backwards for CC or C3
    uint8_t* funcStart = firstAesDec;
    for (int back = 1; back < 512; back++) {
        uint8_t b = *(firstAesDec - back);
        if (b == 0xCC || b == 0xC3) {
            funcStart = firstAesDec - back + 1;
            break;
        }
    }

    // ALSO find the CALLER of this function (likely FAES::DecryptData)
    // Search for CALL instructions that target funcStart
    // CALL rel32 = E8 xx xx xx xx
    uint8_t* callerFunc = nullptr;
    for (size_t j = 0; j + 5 <= textSize; j++) {
        if (textBase[j] == 0xE8) {
            int32_t rel = *(int32_t*)(textBase + j + 1);
            uint8_t* target = textBase + j + 5 + rel;
            if (target == funcStart) {
                Log("Found CALL to AES func at %p\n", textBase + j);
                // Find the start of the caller function
                for (int back = 1; back < 512; back++) {
                    uint8_t b = *(textBase + j - back);
                    if (b == 0xCC || b == 0xC3) {
                        callerFunc = textBase + j - back + 1;
                        Log("Caller function starts at %p\n", callerFunc);
                        break;
                    }
                }
                break;
            }
        }
    }

    // Hook the CALLER (higher-level function that has the raw key)
    // If no caller found, hook the AES function itself
    g_targetFunc = callerFunc ? callerFunc : funcStart;
    Log("Hooking function at %p\n", g_targetFunc);

    // Install VEH handlers
    AddVectoredExceptionHandler(1, VehHandler);
    AddVectoredExceptionHandler(1, VehSingleStep);

    // Patch first byte with INT3 (0xCC)
    g_origBytes[0] = *g_targetFunc;
    DWORD oldProt;
    VirtualProtect(g_targetFunc, 1, PAGE_EXECUTE_READWRITE, &oldProt);
    *g_targetFunc = 0xCC;
    VirtualProtect(g_targetFunc, 1, oldProt, &oldProt);

    Log("INT3 breakpoint installed at %p (original byte: %02X)\n",
        g_targetFunc, g_origBytes[0]);
}

// ============ Main Thread ============
static DWORD WINAPI MainThread(LPVOID param) {
    // Create output directory
    char outputDir[MAX_PATH];
    GetModuleFileNameA(nullptr, outputDir, MAX_PATH);
    char* lastSlash = strrchr(outputDir, '\\');
    if (lastSlash) *lastSlash = '\0';
    strcat_s(outputDir, "\\dualsub_dump");
    CreateDirectoryA(outputDir, nullptr);

    // Open log file
    char logPath[MAX_PATH];
    sprintf_s(logPath, "%s\\dumper.log", outputDir);
    fopen_s(&g_log, logPath, "w");
    Log("DualSub Locres Dumper started\n");
    Log("Output directory: %s\n", outputDir);

    strcpy_s(g_outputDir, outputDir);

    // Poll for SteamStub decryption completion by checking for AESDEC instruction
    Log("Polling for SteamStub decryption (checking for AESDEC every 50ms)...\n");

    HMODULE gameModule = GetModuleHandleA(nullptr);
    PIMAGE_DOS_HEADER dos = (PIMAGE_DOS_HEADER)gameModule;
    PIMAGE_NT_HEADERS nt = (PIMAGE_NT_HEADERS)((uint8_t*)gameModule + dos->e_lfanew);
    PIMAGE_SECTION_HEADER sec = IMAGE_FIRST_SECTION(nt);
    uint8_t* textBase = nullptr;
    size_t textSize = 0;
    for (uint16_t si = 0; si < nt->FileHeader.NumberOfSections; si++) {
        if (memcmp(sec[si].Name, ".text", 5) == 0) {
            textBase = (uint8_t*)gameModule + sec[si].VirtualAddress;
            textSize = sec[si].Misc.VirtualSize;
            break;
        }
    }

    bool aesFound = false;
    for (int attempt = 0; attempt < 600; attempt++) { // 30 seconds max
        __try {
            if (textBase && textSize > 0x100000) {
                // Check at the known offset where AESDEC was found previously (0xCE06A)
                size_t checkOff = 0xCE06A;
                if (checkOff + 4 <= textSize &&
                    textBase[checkOff] == 0x66 && textBase[checkOff+1] == 0x0F &&
                    textBase[checkOff+2] == 0x38 && textBase[checkOff+3] == 0xDE) {
                    aesFound = true;
                    Log("SteamStub decrypted! AESDEC found at attempt %d (%d ms)\n", attempt, attempt * 50);
                    break;
                }
            }
        } __except(EXCEPTION_EXECUTE_HANDLER) {}
        Sleep(50);
    }

    // Wait for game to fully load
    Log("Waiting 60 seconds for game to fully load...\n");
    Sleep(60000);

    // STRATEGY: Search memory for FPakFile objects
    // These contain the decrypted file index with all file paths
    // Search for ".uasset", ".uexp", ".locres" strings which appear in the index
    Log("Searching for game file paths in memory...\n");

    SYSTEM_INFO si;
    GetSystemInfo(&si);
    MEMORY_BASIC_INFORMATION mbi;
    uint8_t* addr = (uint8_t*)si.lpMinimumApplicationAddress;
    uint8_t* maxAddr = (uint8_t*)si.lpMaximumApplicationAddress;
    size_t totalScanned = 0;
    int pathsFound = 0;

    // Open output file for all found paths
    char pathsFile[MAX_PATH];
    sprintf_s(pathsFile, "%s\\file_paths.txt", outputDir);
    FILE* pf = nullptr;
    fopen_s(&pf, pathsFile, "w");

    // Search for ".locres" as UTF-16 (UE4 uses wide strings internally)
    const wchar_t* searchW = L".locres";
    size_t searchLen = wcslen(searchW) * 2;

    // Also search as ASCII
    const char* searchA = ".locres";
    size_t searchLenA = strlen(searchA);

    while (addr < maxAddr) {
        if (VirtualQuery(addr, &mbi, sizeof(mbi)) == 0) break;
        uint8_t* base = (uint8_t*)mbi.BaseAddress;
        size_t size = mbi.RegionSize;
        if (base == 0 && size == 0) break;

        if (mbi.State == MEM_COMMIT &&
            !(mbi.Protect & PAGE_GUARD) && !(mbi.Protect & PAGE_NOACCESS) &&
            (mbi.Protect & (PAGE_READONLY|PAGE_READWRITE|PAGE_EXECUTE_READ|PAGE_EXECUTE_READWRITE|PAGE_WRITECOPY|PAGE_EXECUTE_WRITECOPY))) {

            __try {
                totalScanned += size;

                // Search for wide string ".locres"
                for (size_t i = 0; i + searchLen <= size; i += 2) {
                    if (memcmp(base + i, searchW, searchLen) == 0) {
                        // Found! Extract the full path by scanning backwards
                        wchar_t fullPath[512] = { 0 };
                        int start = (int)i;
                        // Go back to find start of the wide string
                        while (start >= 2) {
                            wchar_t wc = *(wchar_t*)(base + start - 2);
                            if (wc < 32 || wc > 126) break;
                            start -= 2;
                        }
                        int pathLen = ((int)i + (int)searchLen - start) / 2;
                        if (pathLen > 5 && pathLen < 500) {
                            memcpy(fullPath, base + start, pathLen * 2);
                            fullPath[pathLen] = 0;
                            if (pf) {
                                fprintf(pf, "[W] %p: %ls\n", base + start, fullPath);
                                fflush(pf);
                            }
                            if (pathsFound < 20) {
                                Log("  [W] %ls\n", fullPath);
                            }
                            pathsFound++;
                        }
                    }
                }

                // Search for ASCII ".locres"
                for (size_t i = 0; i + searchLenA <= size; i++) {
                    if (memcmp(base + i, searchA, searchLenA) == 0) {
                        char fullPath[512] = { 0 };
                        int start = (int)i;
                        while (start > 0) {
                            char c = *(base + start - 1);
                            if (c < 32 || c > 126) break;
                            start--;
                        }
                        int pathLen = (int)i + (int)searchLenA - start;
                        if (pathLen > 10 && pathLen < 500) {
                            memcpy(fullPath, base + start, pathLen);
                            fullPath[pathLen] = 0;
                            if (wcsstr((wchar_t*)fullPath, L"") == nullptr) { // always true, just to suppress warning
                                if (pf) {
                                    fprintf(pf, "[A] %p: %s\n", base + start, fullPath);
                                    fflush(pf);
                                }
                                if (pathsFound < 20) {
                                    Log("  [A] %s\n", fullPath);
                                }
                                pathsFound++;
                            }
                        }
                    }
                }
            }
            __except (EXCEPTION_EXECUTE_HANDLER) {}
        }
        addr = base + (size > 0 ? size : 0x1000);
    }

    if (pf) fclose(pf);
    Log("Scan complete. %zu MB scanned, %d paths found.\n", totalScanned / (1024*1024), pathsFound);
    Log("Results saved to %s\n", pathsFile);

    if (g_log) fclose(g_log);
    return 0;
}

// ============ Entry Point ============
BOOL APIENTRY DllMain(HMODULE hModule, DWORD reason, LPVOID reserved) {
    if (reason == DLL_PROCESS_ATTACH) {
        DisableThreadLibraryCalls(hModule);
        LoadRealXInput();
        CreateThread(nullptr, 0, MainThread, nullptr, 0, nullptr);
    }
    else if (reason == DLL_PROCESS_DETACH) {
        if (g_realXInput) FreeLibrary(g_realXInput);
    }
    return TRUE;
}
