# Tales of Arise 이중 자막 모드 생성기 / Tales of Arise Dual Subtitle Mod Generator

---

## 한국어

### 개요

Steam 버전 Tales of Arise에서 영어와 한국어 자막을 동시에 표시하는 모드를 생성하는 C# 도구입니다. 언어 학습 및 접근성 향상을 목적으로 제작되었습니다.

### 동작 방식

1. 게임 PAK 아카이브에서 `en-US` 및 `ko-KR` 텍스트 파일을 추출합니다.
2. 두 언어의 자막을 병합합니다.
3. repak을 사용하여 모드 PAK 파일을 생성하고 게임 디렉토리에 설치합니다.

내부적으로 AES 키를 사용하여 PAK 파일을 복호화하고, UAssetAPI로 StringDictionary 에셋을 파싱하며, repak으로 PAK 입출력을 처리합니다.

### 사전 요구 사항

- [.NET 8.0 SDK](https://dotnet.microsoft.com/download/dotnet/8.0)
- [repak](https://github.com/trumank/repak) — PAK 파일 패키징용 (PATH에 등록 필요)
- Tales of Arise (Steam 정품)

### 빠른 시작

**1. 저장소 클론**

```
git clone https://github.com/your-repo/tales-of-arise-dualsub.git
cd tales-of-arise-dualsub
```

**2. 빌드**

```
dotnet build DualSub.sln
```

**3. 모드 생성 및 설치**

```
dotnet run --project src/DualSub -- all --game-dir "D:\SteamLibrary\steamapps\common\Tales of Arise"
```

**4. 게임 실행**

Steam에서 Tales of Arise를 실행합니다. 이중 자막이 적용된 상태로 시작됩니다.

### CLI 명령어

| 명령어 | 설명 |
|--------|------|
| `all` | 추출, 병합, PAK 생성, 설치를 한 번에 실행 |
| `uninstall` | 설치된 모드 제거 |

### 설정

`config/default.yaml` 파일에서 AES 키, 언어 설정, 자막 병합 규칙을 변경할 수 있습니다.

### 법적 고지

- 이 도구는 교육 목적으로 제작되었습니다.
- 게임 데이터를 배포하지 않습니다.
- 사용을 위해서는 Tales of Arise 정품 소유가 필요합니다.
- 게임 제작사(Bandai Namco)와 무관한 비공식 프로젝트입니다.

---

## English

### Overview

A C# tool that generates a mod for Tales of Arise (Steam) to display both English and Korean subtitles simultaneously. Designed for language learning and accessibility.

### How It Works

1. Extracts `en-US` and `ko-KR` text files from the game's PAK archives.
2. Merges subtitles from both languages.
3. Builds a mod PAK file with repak and installs it into the game directory.

Internally it decrypts PAK files using an AES key, parses StringDictionary assets via UAssetAPI, and handles PAK I/O through repak.

### Prerequisites

- [.NET 8.0 SDK](https://dotnet.microsoft.com/download/dotnet/8.0)
- [repak](https://github.com/trumank/repak) — for PAK packaging (must be on PATH)
- Tales of Arise (Steam, legitimate copy)

### Quick Start

**1. Clone the repository**

```
git clone https://github.com/your-repo/tales-of-arise-dualsub.git
cd tales-of-arise-dualsub
```

**2. Build**

```
dotnet build DualSub.sln
```

**3. Generate and install the mod**

```
dotnet run --project src/DualSub -- all --game-dir "D:\SteamLibrary\steamapps\common\Tales of Arise"
```

**4. Launch the game**

Start Tales of Arise through Steam. Both subtitle tracks will be displayed simultaneously.

### CLI Commands

| Command | Description |
|---------|-------------|
| `all` | Run the full pipeline: extract, merge, pack, install |
| `uninstall` | Remove the installed mod from the game directory |

### Configuration

Edit `config/default.yaml` to change the AES key, source languages, and subtitle merge rules.

### Legal Notice

- This project is for educational purposes only.
- No game data is distributed.
- Requires legitimate ownership of Tales of Arise.
- Unofficial project, not affiliated with Bandai Namco.

### License

MIT License — see [LICENSE](./LICENSE) for details.
