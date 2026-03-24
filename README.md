# Tales of Arise 이중 자막 모드 생성기 / Dual Subtitle Mod Generator

Steam 버전 Tales of Arise에서 영어와 한국어 자막을 동시에 표시하는 모드를 생성하는 CLI 도구입니다.

---

## 한국어

### 개요

게임 PAK 아카이브에서 영어(en-US)와 한국어(ko-KR) 텍스트를 추출하고, 두 언어를 병합하여 이중 자막 모드 PAK 파일을 생성합니다. 언어 학습 및 접근성 향상을 목적으로 제작되었습니다.

### 사전 요구 사항

- [.NET 8.0 SDK](https://dotnet.microsoft.com/download/dotnet/8.0)
- [repak](https://github.com/trumank/repak/releases) (PATH에 등록하거나 config에서 경로 지정)
- [UAssetAPI](https://github.com/atenfyr/UAssetAPI) (프로젝트 루트와 같은 레벨에 클론)
- Tales of Arise (Steam 정품)

### 빠른 시작

```bash
# 1. 저장소 및 의존성 클론
git clone https://github.com/NoelClay/tales-of-arise-dualsub.git
git clone https://github.com/atenfyr/UAssetAPI.git
cd tales-of-arise-dualsub

# 2. 빌드
dotnet build DualSub.sln

# 3. 모드 생성 및 설치 (한 줄로 완료)
dotnet run --project src/DualSub -- all --game-dir "D:\SteamLibrary\steamapps\common\Tales of Arise"

# 4. Steam에서 게임 언어를 English로 설정한 후 실행
```

### 모드 제거

```bash
dotnet run --project src/DualSub -- uninstall --game-dir "D:\SteamLibrary\steamapps\common\Tales of Arise"
```

### 설정

`config/default.yaml`에서 설정 변경 가능:

```yaml
default_rule: single_line           # 기본 병합: "English / 한국어"
rules:
  "*/String/MessageData/*": dual_line  # 대사: "English\n한국어"
  "*/String/LongChat/*": dual_line     # 스킷 대사
```

병합 규칙:
- `dual_line` — 두 줄로 표시 (대사/스킷용)
- `single_line` — 한 줄에 슬래시로 구분 (메뉴/UI용)
- `secondary_only` — 한국어만 표시

### 기술 정보

- **게임 엔진**: Unreal Engine 4.20
- **텍스트 형식**: Bandai Namco 커스텀 StringDictionary + MessageData (NormalExport)
- **PAK 암호화**: AES-256 (키는 config에 포함)
- **PAK 버전**: V5
- **파싱**: UAssetAPI로 .uasset/.uexp 읽기/쓰기
- **결과**: ~1,623개 파일, ~73,000개 텍스트 엔트리 병합

### 알려진 제한

- 게임이 런타임에 여러 텍스트를 합성하는 경우 (예: 지도 경로명) 이중 텍스트가 반복적으로 보일 수 있음
- 게임 언어를 English로 설정해야 모드가 적용됨
- 폰트 문제로 일부 한국어 글리프가 깨질 수 있음 (게임 내장 한국어 폰트 의존)

### 법적 고지

- 교육 목적 프로젝트
- 게임 데이터를 배포하지 않음 (도구만 배포)
- Tales of Arise 정품 소유 필요
- Bandai Namco와 무관한 비공식 프로젝트

---

## English

### Overview

Extracts English (en-US) and Korean (ko-KR) text from game PAK archives, merges them, and generates a dual subtitle mod PAK. For language learning and accessibility.

### Prerequisites

- [.NET 8.0 SDK](https://dotnet.microsoft.com/download/dotnet/8.0)
- [repak](https://github.com/trumank/repak/releases) (on PATH or set path in config)
- [UAssetAPI](https://github.com/atenfyr/UAssetAPI) (cloned alongside this repo)
- Tales of Arise (Steam, legitimate copy)

### Quick Start

```bash
git clone https://github.com/NoelClay/tales-of-arise-dualsub.git
git clone https://github.com/atenfyr/UAssetAPI.git
cd tales-of-arise-dualsub
dotnet build DualSub.sln
dotnet run --project src/DualSub -- all --game-dir "D:\SteamLibrary\steamapps\common\Tales of Arise"
# Set game language to English in Steam, then launch
```

### Uninstall

```bash
dotnet run --project src/DualSub -- uninstall --game-dir "D:\SteamLibrary\steamapps\common\Tales of Arise"
```

### Configuration

Edit `config/default.yaml` for merge rules. See Korean section above for details.

### Known Limitations

- Text concatenated at runtime by the game (e.g., map path names) may show repetitive dual text
- Game language must be set to English for the mod to apply
- Some Korean glyphs may not render if the game's built-in Korean font is incomplete

### License

MIT License — see [LICENSE](./LICENSE).
