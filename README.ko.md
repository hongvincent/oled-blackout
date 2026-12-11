<div align="center">

[English](README.md) | **한국어**

<img src="assets/icon.png" alt="OLED Blackout Icon" width="110" />

# OLED Blackout

**AMOLED / OLED 모니터 번인 방지를 위한 초경량 순수 블랙(`#000000`) 유틸리티**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Offline First](https://img.shields.io/badge/Network-100%25%20Offline-brightgreen.svg)]()
[![Platform](https://img.shields.io/badge/Tested%20on-Windows%2011-0078D6.svg)]()

더블 클릭 한 번으로 즉시 화면을 완전히 끄고, 마우스 클릭이나 단축키로 부드럽게 복귀하세요.

<br/>

<img src="assets/preview.gif" alt="OLED Blackout Transition Preview" width="480" />

</div>

---

## 🔒 100% 로컬 · 오프라인 전용

- **네트워크를 일체 사용하지 않습니다.** (백그라운드 통신, 텔레메트리, 자동 업데이트 요청 없음)
- 모든 동작은 로컬 OS API만으로 수행됩니다.
- *(트레이 메뉴의 `업데이트 확인`을 직접 클릭할 때만 기본 브라우저로 GitHub Releases 페이지를 엽니다.)*

---

## 🏗️ 동작 구조 (Architecture)

```mermaid
flowchart LR
    A["실행 (더블 클릭 / 단축키)"] --> B["모니터 해상도 · 주사율(Hz) 감지"]
    I["유휴 타이머 만료"] --> B
    B --> C["순수 블랙(#000000) 오버레이 + 커서 숨김"]
    C --> D["진입 OSD 가이드 표시 (1.9s)"]
    D --> E["완전 무출력 블랙 상태 유지"]
    E -->|"마우스 클릭 / 아무 키 / Ctrl+Alt+B"| F["페이드 아웃 복귀 (트레이 대기)"]
```

---

## ✨ 주요 기능 및 UX

| 카테고리 | 기능 | 상세 설명 |
| :--- | :--- | :--- |
| **즉시 전환** | 더블 클릭 즉시 실행 | 프로그램 실행과 동시에 화면이 꺼집니다 (`--tray`로 트레이만 시작 가능) |
| **비디오 아트 OSD** | 백남준 오마주 인트로 | 전환 시 화면 중앙에 스캔라인·RGB 글리치 조작 가이드가 표시된 후 CRT 전원처럼 사라짐 |
| **주사율 동기화** | 디스플레이 Hz 맞춤 | 모니터 주사율(60Hz, 120Hz, 144Hz 등)과 시간 기반 보간으로 끊김 없는 페이드 |
| **비율 자동 스케일** | 해상도 독립적 레이아웃 | FHD, QHD, 4K, 울트라와이드 등 어떤 해상도에서도 비율 깨짐 없는 OSD |
| **글로벌 단축키** | 언제든 즉시 토글 | `Ctrl + Alt + B` (macOS: `Cmd + Opt + B`) |
| **해제 모드** | 실수 방지 옵션 | `아무 키 / 클릭으로 해제` (마우스 이동 무시) 또는 `ESC / 더블클릭으로 해제` |
| **다중 모니터** | 개별/전체 제어 | 전체 모니터, 주 모니터만, 또는 특정 모니터만 선택 가능 |
| **자동화** | 유휴 타이머 & 시작프로그램 | 3/5/10/30분 유휴 시 자동 블랙아웃, OS 시작 시 자동 실행 등록/해제 |

---

## 🎮 조작 및 CLI 옵션

### 인터랙션 매트릭스

| 상황 | 동작 | 결과 |
| :--- | :--- | :--- |
| **검은 화면 꺼짐 상태** | 프로그램 더블 클릭 / 트레이 클릭 / `Ctrl+Alt+B` | 즉시 검은 화면 전환 |
| **검은 화면 켜짐 상태** | 마우스 클릭 또는 아무 키 (`기본 모드`) | 즉시 화면 복귀 |
| **검은 화면 켜짐 상태** | `ESC` 또는 더블 클릭 (`실수 방지 모드`) | 즉시 화면 복귀 (단일 클릭 무시) |
| **상세 설정 변경** | 시스템 트레이 아이콘 **우클릭** | 모니터, 해제 방식, 타이머, 시작프로그램, GitHub 정보 |

### CLI 실행 옵션

| 옵션 | 설명 |
| :--- | :--- |
| *(없음)* | 실행 즉시 검은 화면으로 전환 (기본값) |
| `--tray` | 검은 화면을 켜지 않고 시스템 트레이에만 상주 |

---

## 🖥️ 지원 운영체제 및 기여 안내

- ✅ **Windows 10 / 11**: 공식 테스트 및 단일 실행 파일(`.exe`) 검증 완료
- 🧪 **macOS / Linux**: 크로스 플랫폼 코드로 구현되어 있으나 아직 실기기 테스트가 필요합니다. **macOS / Linux 환경에서의 테스트 및 PR 기여를 환영합니다!**

---

## 📁 프로젝트 구조

| 파일 | 역할 |
| :--- | :--- |
| `oled_blackout.py` | 메인 트레이 앱, 페이드 인/아웃, 백남준 스타일 인트로 OSD |
| `platform_utils.py` | OS별 모니터 감지, 주사율(Hz) 조회, 유휴 시간, 글로벌 단축키, 시작프로그램 |
| `generate_icon.py` | 고해상도 다중 크기 `icon.ico` 및 트레이 아이콘 생성 |
| `version_info.txt` | Windows `.exe` 메타데이터 (백신 오탐 방지 및 버전 정보) |
| `test_qa.py` | 트레이 토글 및 마우스 클릭/더블클릭 해제 자동화 QA 테스트 |
| `build.bat` | Windows 단일 `.exe` 원클릭 빌드 스크립트 |

---

## 🚀 다운로드 및 소스 빌드

1. [GitHub Releases](../../releases)에서 운영체제에 맞는 파일을 다운로드해 **더블 클릭**하세요.
2. 직접 빌드하려면 아래 명령을 실행하세요:

```powershell
git clone https://github.com/hongvincent/oled-blackout.git
cd oled-blackout
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt pyinstaller
.\.venv\Scripts\python generate_icon.py
.\build.bat
```

## 📄 라이선스

MIT License
