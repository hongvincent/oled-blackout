<div align="center">

# 🌑 OLED Blackout

**AMOLED / OLED 모니터 번인 방지를 위한 초경량 순수 블랙(`#000000`) 유틸리티**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Offline First](https://img.shields.io/badge/Network-100%25%20Offline-brightgreen.svg)]()
[![Platform](https://img.shields.io/badge/Tested%20on-Windows%2011-0078D6.svg)]()

더블 클릭 한 번으로 즉시 화면을 완전히 끄고, 마우스 클릭이나 단축키로 부드럽게 복귀하세요.

</div>

---

## 🔒 100% 로컬 · 오프라인 전용

- **네트워크를 일체 사용하지 않습니다.** (백그라운드 통신, 텔레메트리, 자동 업데이트 요청 없음)
- 모든 동작은 로컬 OS API만으로 수행됩니다.
- *(트레이 메뉴의 `업데이트 확인`을 직접 클릭할 때만 기본 브라우저로 GitHub Releases 페이지를 엽니다.)*

## ✨ 주요 기능

| 기능 | 설명 |
| :--- | :--- |
| **즉시 블랙아웃** | 프로그램 실행(더블 클릭)과 동시에 부드럽게 검은 화면 전환 (`--tray` 옵션으로 트레이 시작 가능) |
| **완벽한 순수 블랙** | `#000000` 전체 화면 + 마우스 커서 완전 숨김 + 작업표시줄/모든 창 위 덮기 |
| **글로벌 단축키** | `Ctrl + Alt + B` (macOS: `Cmd + Opt + B`)로 언제든 즉시 켜기/끄기 |
| **트레이 아이콘 제어** | 트레이 아이콘 클릭으로 토글, 우클릭으로 상세 설정 |
| **실수 방지 해제 모드** | `아무 키 / 클릭으로 해제` (마우스 이동 무시) 또는 `ESC / 더블클릭으로 해제` 선택 |
| **다중 모니터 지원** | 전체 모니터, 주 모니터만, 또는 특정 모니터만 선택 가능 |
| **자리 비움 자동 끄기** | 3분 / 5분 / 10분 / 30분 유휴 시 자동 블랙아웃 |
| **OS 시작 시 자동 실행** | 트레이 메뉴에서 간편하게 등록/해제 |

## 🖥️ 지원 운영체제 및 기여 안내

- ✅ **Windows 10 / 11**: 공식 테스트 및 단일 실행 파일(`.exe`) 검증 완료
- 🧪 **macOS / Linux**: 크로스 플랫폼 코드로 구현되어 있으나 아직 실기기 테스트가 필요합니다. **macOS / Linux 환경에서의 테스트 및 PR 기여를 환영합니다!**

## 🚀 다운로드 및 사용법

1. [GitHub Releases](../../releases)에서 운영체제에 맞는 파일을 다운로드합니다.
2. `OLEDBlackout.exe`를 **더블 클릭**하면 즉시 화면이 꺼집니다.
3. 화면을 다시 켜려면 **마우스 클릭**, **아무 키**, 또는 **`Ctrl + Alt + B`**를 누르세요.

## 🛠️ 소스에서 직접 빌드

```powershell
git clone https://github.com/hongvincent/oled-blackout.git
cd oled-blackout
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt pyinstaller
.\.venv\Scripts\python generate_icon.py
.\.venv\Scripts\pyinstaller --noconfirm --onefile --noconsole --icon=icon.ico --name "OLEDBlackout" oled_blackout.py
```

## 📄 라이선스

MIT License
