# Tales of Arise 이중 자막 모드 생성기 / Tales of Arise Dual Subtitle Mod Generator

---

## 한국어

### 개요

Steam 버전 Tales of Arise에서 영어와 한국어 자막을 동시에 표시하는 모드를 생성하는 도구입니다. 언어 학습 및 접근성 향상을 목적으로 제작되었습니다.

### 동작 방식

두 단계로 구성된 워크플로우를 사용합니다.

1. **추출 단계**: FModel을 사용하여 게임의 `.locres` 파일을 추출합니다.
2. **생성 단계**: 이 도구를 실행하여 두 언어의 자막을 병합하고 모드 PAK 파일을 생성합니다.

### 사전 요구 사항

- Python 3.10 이상
- [FModel](https://fmodel.app/) — 게임 에셋에서 `.locres` 파일 추출용
- [repak](https://github.com/trumank/repak) — PAK 파일 패키징용

### 빠른 시작

**1. 의존성 설치**

```bash
pip install -r requirements.txt
```

**2. FModel로 locres 파일 추출**

FModel을 실행하고 Tales of Arise 게임 디렉토리를 지정한 후, `Game/Localization` 경로 아래의 `.locres` 파일들을 추출합니다. 추출된 파일들을 `./extracted` 폴더에 저장합니다.

**3. 미리보기**

```bash
python -m dualsub preview --locres-dir ./extracted --primary en --secondary ko
```

**4. 모드 생성 및 설치**

```bash
python -m dualsub generate --locres-dir ./extracted --game-dir "D:\SteamLibrary\steamapps\common\Tales of Arise"
```

**5. 게임 실행**

Steam에서 Tales of Arise를 실행합니다. 이중 자막이 적용된 상태로 시작됩니다.

### CLI 명령어

| 명령어 | 설명 |
|--------|------|
| `generate` | 이중 자막 모드 PAK 파일 생성 및 설치 |
| `discover` | 추출된 locres 파일과 사용 가능한 언어 탐색 |
| `preview` | 자막 병합 결과 미리보기 |
| `install` | 생성된 PAK 파일을 게임 디렉토리에 설치 |
| `uninstall` | 설치된 모드 제거 |

### 설정

YAML 설정 파일을 통해 자막 병합 규칙을 커스터마이징할 수 있습니다. 설정 파일은 `config/` 디렉토리에 위치합니다.

### 법적 고지

- 이 도구는 교육 목적으로 제작되었습니다.
- 게임 데이터를 배포하지 않습니다.
- 사용을 위해서는 Tales of Arise 정품 소유가 필요합니다.
- 게임 제작사(Bandai Namco)와 무관한 비공식 프로젝트입니다.

---

## English

### Overview

A tool that generates a mod for Tales of Arise (Steam) to display both English and Korean subtitles simultaneously. Designed for language learning and accessibility.

### How It Works

Two-stage workflow:

1. **Extract stage**: Use FModel to extract `.locres` files from the game.
2. **Generate stage**: Run this tool to merge subtitles from both languages and produce a mod PAK file.

### Prerequisites

- Python 3.10+
- [FModel](https://fmodel.app/) — for extracting `.locres` files from game assets
- [repak](https://github.com/trumank/repak) — for PAK file packaging

### Quick Start

**1. Install dependencies**

```bash
pip install -r requirements.txt
```

**2. Extract locres files with FModel**

Open FModel and point it at your Tales of Arise game directory. Extract the `.locres` files found under `Game/Localization`. Save the extracted files into `./extracted`.

**3. Preview the merged subtitles**

```bash
python -m dualsub preview --locres-dir ./extracted --primary en --secondary ko
```

**4. Generate and install the mod**

```bash
python -m dualsub generate --locres-dir ./extracted --game-dir "D:\SteamLibrary\steamapps\common\Tales of Arise"
```

**5. Launch the game**

Start Tales of Arise through Steam. Both subtitle tracks will be displayed simultaneously.

### CLI Commands

| Command | Description |
|---------|-------------|
| `generate` | Merge subtitles and generate/install the mod PAK |
| `discover` | Scan extracted locres files and list available languages |
| `preview` | Preview the merged subtitle output before generating |
| `install` | Install a previously generated PAK into the game directory |
| `uninstall` | Remove the installed mod from the game directory |

### Configuration

Subtitle merge rules can be customized via a YAML configuration file located in the `config/` directory.

### Legal Notice

- This project is for educational purposes only.
- No game data is distributed.
- Requires legitimate ownership of Tales of Arise.
- Unofficial project, not affiliated with Bandai Namco.

### License

MIT License — see [LICENSE](./LICENSE) for details.
