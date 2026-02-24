# 개인 소비 분석기 (Personal Spend Analyzer)


## 프로젝트 설명

사용자의 거래 내역을 기반으로 월별/카테고리별 지출을 자동 집계하고, 예산 초과를 감지하는 데이터 중심 앱입니다.

## 📋 목차

- [주요 기능](#주요-기능)
- [실행 방법](#실행-방법)
- [폴더 구조](#폴더-구조)
- [사용 방법](#사용-방법)
- [API 문서](#api-문서)
- [핵심 로직](#핵심-로직)
- [테스트](#테스트)
- [기술 스택](#기술-스택)
- [실행화면](#실행화면)

---

## 🎯 주요 기능

- ✅ CSV 업로드 또는 수동 거래 입력
- ✅ 키워드 기반 자동 카테고리 분류 (Food, Transport, Entertainment)
- ✅ 월별/카테고리별 지출 집계 및 시각화
- ✅ 예산 초과 자동 감지 및 경고
- ✅ 선택적 지출(Food, Entertainment) 분석
- ✅ REST API를 통한 프로그래밍 접근
- ✅ Swagger UI 기반 인터랙티브 API 테스트

---

## 🚀 실행 방법

### 1단계: 가상 환경 생성

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2단계: 의존성 설치

```bash
pip install -r requirements.txt
```

### 3단계: 앱 실행

**터미널 1 - Streamlit UI (메인 앱):**
```bash
streamlit run app.py
```
👉 [http://localhost:8501](http://localhost:8501)

**터미널 2 - API 서버 (선택 사항):**
```bash
uvicorn api:app --reload
```
👉 API Base URL: [http://localhost:8000](http://localhost:8000)  
👉 Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)  
👉 ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 📁 폴더 구조

```
.
├─ app.py                      # Streamlit UI (메인 앱)
├─ api.py                      # FastAPI 서버 (REST API)
├─ requirements.txt            # 의존성 정의
├─ README.md                   # 프로젝트 문서 (현재 파일)
├─ PROJECT_VERIFICATION.md     # 프로젝트 검증 보고서
├─ data/
│  └─ sample_transactions.csv  # 샘플 데이터 (1,000개 거래)
├─ src/
│  └─ logic.py                 # 핵심 비즈니스 로직
└─ tests/
   └─ test_logic.py            # 단위 테스트 (4개 테스트)
```

---

## 💡 사용 방법

### Streamlit UI 개요

#### 📊 분석 탭
- 저장된 거래 데이터 기반 분석
- 월별/카테고리별 지출 차트
- 예산 초과 경고 표시
- 상위 선택적 지출 목록

#### ➕ 데이터 입력 탭
**방법 1: 샘플 데이터 로드**
- 기본 제공 1,000개 거래 한 번에 로드
- 기본 데이터로 즉시 분석 시작

**방법 2: 수동 입력**
- 거래 날짜, 설명, 금액 직접 입력
- 한 개씩 추가 가능

#### 📂 데이터 관리 탭
- 저장된 거래 목록 조회 및 확인
- CSV 파일 다운로드
- 모든 데이터 일괄 삭제

#### 💰 사이드바
- 3가지 카테고리 예산 설정 (Food, Transport, Entertainment)

### 데이터 형식

CSV 파일은 다음 3개 컬럼 필수:

| 컬럼 | 형식 | 예시 |
|------|------|------|
| `date` | YYYY-MM-DD | 2026-02-01 |
| `description` | 문자열 | Coffee shop |
| `amount` | 숫자 | 4.5 |

샘플 CSV 파일: [data/sample_transactions.csv](data/sample_transactions.csv)

---

## 🔌 API 문서

### 기본 정보

- **Base URL**: `http://localhost:8000`
- **Swagger UI**: `/docs` (인터랙티브 테스트)
- **ReDoc**: `/redoc` (문서 뷰어)
- **OpenAPI JSON**: `/openapi.json`

### 거래 관리 API

| 메서드 | 엔드포인트 | 설명 |
|--------|----------|------|
| GET | `/transactions` | 모든 거래 조회 |
| POST | `/transactions` | 단일 거래 추가 |
| POST | `/transactions/bulk` | 대량 거래 추가 |
| DELETE | `/transactions` | 모든 거래 삭제 |

### 분석 API

| 메서드 | 엔드포인트 | 설명 |
|--------|----------|------|
| POST | `/analyze` | 거래 분석 실행 |
| GET | `/summary?month=YYYY-MM` | 월별 요약 조회 |

### API 사용 예시

#### 1. 거래 추가
```bash
curl -X POST http://localhost:8000/transactions \
  -H "Content-Type: application/json" \
  -d '{"date": "2026-02-01", "description": "Coffee shop", "amount": 4.5}'
```

#### 2. 대량 거래 추가
```bash
curl -X POST http://localhost:8000/transactions/bulk \
  -H "Content-Type: application/json" \
  -d '{
    "transactions": [
      {"date": "2026-02-01", "description": "Coffee", "amount": 4.5},
      {"date": "2026-02-02", "description": "Lunch", "amount": 12.0}
    ]
  }'
```

#### 3. 분석 실행
```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "transactions": [
      {"date": "2026-02-01", "description": "Coffee", "amount": 4.5}
    ],
    "budgets": {"Food": 200, "Transport": 100}
  }'
```

자세한 API 사용법은 `http://localhost:8000/docs`에서 Swagger UI로 확인할 수 있습니다.

---

## 🔧 핵심 로직

### `normalize_transactions(df)`
- 날짜 형식 표준화 (YYYY-MM-DD)
- 금액을 숫자형으로 변환
- 누락/비정상 데이터 안전하게 처리

### `categorize_transactions(df)`
- 키워드 기반 카테고리 자동 분류
- 지원 카테고리: `Food`, `Transport`, `Entertainment`, `Other`
- 규칙은 [src/logic.py](src/logic.py)의 `CATEGORY_RULES` 참조

### `summarize_by_month(df)`
- 월 단위로 거래 집계
- 반환: `Series` (index: YYYY-MM, value: 합계 금액)

### `summarize_by_category(df)`
- 카테고리별로 거래 집계
- 반환: `Series` (index: 카테고리, value: 합계 금액)

### `detect_budget_overrun(by_category, budgets)`
- 예산 초과 여부 판단
- 반환: `List[Dict]` - 초과 항목 (category, spent, budget)

### `top_n_discretionary(df, n=5)`
- 선택적 지출(Food, Entertainment) 상위 N건 추출
- 금액 내림차순 정렬
- 반환: `DataFrame`

---

## ✅ 테스트

프로젝트는 `pytest`를 사용한 단위 테스트를 포함합니다.

### 테스트 실행

```bash
$env:PYTHONPATH = "."; pytest tests/ -v
```

### 테스트 항목 (4/4 통과 ✅)

| 테스트 | 상태 |
|--------|------|
| `test_categorize_transactions` | ✅ 카테고리 분류 기능 |
| `test_summarize_by_month` | ✅ 월별 지출 집계 |
| `test_budget_overrun` | ✅ 예산 초과 감지 |
| `test_top_n_discretionary` | ✅ 상위 선택적 지출 |

---

## 📦 기술 스택

| 영역 | 기술 | 버전 |
|------|------|------|
| 백엔드 API | FastAPI | 0.112.2 |
| 웹 서버 | Uvicorn | 0.30.6 |
| 프론트엔드 | Streamlit | 1.37.1 |
| 데이터 처리 | Pandas | ≥2.3.0 |
| 테스트 | Pytest | 8.3.2 |
| HTTP 클라이언트 | Requests | 2.31.0 |
| Python | | 3.13+ |

---

## 📄 참고 문서

- [프로젝트 검증 보고서](PROJECT_VERIFICATION.md) - 빌드/테스트/실행 검증 결과
- [requirements.txt](requirements.txt) - 의존성 목록

---

# 실행화면
![Streamlit UI](./img/image.png)

---

**최종 업데이트**: 2026-02-24  
**상태**: 프로덕션 준비 완료 ✅
