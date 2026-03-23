# FModel을 사용한 Tales of Arise Locres 추출 가이드

이 가이드는 Tales of Arise의 영어/한국어 로컬라이제이션 파일(.locres)을 FModel로 추출하는 방법을 설명합니다.
**한 번만 수행하면 됩니다.**

---

## 1. FModel 설치

1. **.NET Desktop Runtime 8.0+** 설치: https://dotnet.microsoft.com/download/dotnet/8.0
   - "Run desktop apps" 버전을 다운로드
2. **FModel** 다운로드: https://github.com/4sval/FModel/releases
   - 최신 `FModel.zip`을 다운로드하고 압축 해제
3. `FModel.exe` 실행

## 2. 게임 설정

1. FModel 첫 실행 시 **Directory Selector** 창이 뜸
2. `Add Undetected Game` 클릭
3. 설정:
   - **Game Name**: `Tales of Arise`
   - **Game Directory**: `D:\SteamLibrary\steamapps\common\Tales of Arise\Arise\Content\Paks`
   - **UE Version**: `GAME_UE4_20` (또는 자동 감지)
4. OK 클릭

## 3. AES 키 입력

1. 메뉴에서 **Directory > AES** 클릭
2. FModel이 커뮤니티 키 데이터베이스에서 자동으로 키를 가져올 수 있음
3. 자동으로 안 되면, 모딩 커뮤니티(Discord/포럼)에서 키를 찾아 수동 입력
4. **Submit** 클릭 → PAK 파일 목록이 로드됨

## 4. Locres 파일 추출

### 영어 Locres
1. 왼쪽 패널에서 `pakchunk0-WindowsNoEditor.pak` 더블클릭
2. 파일 트리에서 다음 경로로 이동:
   - `Arise/Content/Localization/Game/en/` (또는 유사 경로)
3. `Game.locres` 파일을 찾아 우클릭
4. **Export Raw Data** 선택
5. 저장 위치 확인 (기본: `%APPDATA%/FModel/Output/Exports/`)

### 한국어 Locres
1. 같은 PAK에서 다음 경로로 이동:
   - `Arise/Content/Localization/Game/ko/` (또는 유사 경로)
2. `Game.locres` 우클릭 → **Export Raw Data**

### 폰트 에셋 (선택사항)
1. `Arise/Content/UI/Font/` 또는 유사 경로 탐색
2. 한국어 폰트 관련 `.uasset` 파일을 Export

## 5. 추출된 파일 정리

FModel이 내보낸 파일을 다음 구조로 정리합니다:

```
extracted/
├── en/
│   └── Game.locres
├── ko/
│   └── Game.locres
└── fonts/          (선택사항)
    └── [font files]
```

## 6. dualsub 도구 실행

```bash
# 네임스페이스 확인
python -m dualsub discover --locres-dir ./extracted --output discovery_report.json

# 미리보기
python -m dualsub preview --locres-dir ./extracted --primary en --secondary ko

# 모드 생성
python -m dualsub generate --locres-dir ./extracted --game-dir "D:\SteamLibrary\steamapps\common\Tales of Arise"
```

## 참고

- FModel은 Windows 전용입니다
- locres 경로는 게임 버전에 따라 다를 수 있습니다. FModel의 검색 기능(Ctrl+F)으로 `.locres`를 검색하면 쉽게 찾을 수 있습니다
- 게임 업데이트 후에는 locres를 다시 추출해야 합니다
