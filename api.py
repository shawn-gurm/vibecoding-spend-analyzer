from typing import Dict, List

import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from src.logic import (
    categorize_transactions,
    detect_budget_overrun,
    normalize_transactions,
    summarize_by_category,
    summarize_by_month,
    top_n_discretionary,
)

app = FastAPI(
    title="Personal Spend Analyzer API",
    description="개인 소비 분석 API - CSV 거래 내역을 기반으로 월별/카테고리별 지출을 집계하고 예산 초과를 감지합니다.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# 메모리에 거래 데이터 저장
transactions_db: List[Dict] = []


class Transaction(BaseModel):
    """거래 정보"""
    date: str
    description: str
    amount: float


class AnalyzeRequest(BaseModel):
    """분석 요청"""
    transactions: List[Transaction]
    budgets: Dict[str, float] = {}


class BulkTransactionRequest(BaseModel):
    """대량 거래 추가 요청"""
    transactions: List[Transaction]


class OverrunItem(BaseModel):
    """예산 초과 항목"""
    category: str
    spent: float
    budget: float


class DiscretionaryItem(BaseModel):
    """선택적 지출 항목"""
    date: str
    description: str
    amount: float
    category: str


class AnalyzeResponse(BaseModel):
    """분석 결과"""
    by_month: Dict[str, float]
    by_category: Dict[str, float]
    overruns: List[OverrunItem]
    top_discretionary: List[DiscretionaryItem]


class SummaryResponse(BaseModel):
    """월별 요약"""
    month: str
    total: float
    top_discretionary: List[DiscretionaryItem]


# 거래 데이터 관리 엔드포인트
@app.get("/transactions", tags=["Transaction Management"])
def get_transactions():
    """
    저장된 모든 거래 정보를 조회합니다.
    
    반환값:
    - 거래 정보 리스트
    """
    return transactions_db


@app.post("/transactions", tags=["Transaction Management"])
def add_transaction(transaction: Transaction):
    """
    단일 거래를 추가합니다.
    
    - **date**: 거래 일자 (YYYY-MM-DD)
    - **description**: 거래 설명
    - **amount**: 거래 금액
    
    반환값:
    - 추가된 거래 정보
    """
    trans_dict = transaction.model_dump()
    transactions_db.append(trans_dict)
    return {
        "message": "거래가 추가되었습니다.",
        "transaction": trans_dict,
        "total_count": len(transactions_db)
    }


@app.post("/transactions/bulk", tags=["Transaction Management"])
def add_bulk_transactions(request: BulkTransactionRequest):
    """
    여러 거래를 한 번에 추가합니다 (CSV 업로드용).
    
    - **transactions**: 거래 정보 리스트
    
    반환값:
    - 추가된 거래 개수
    """
    count = 0
    for transaction in request.transactions:
        trans_dict = transaction.model_dump() if isinstance(transaction, Transaction) else transaction
        transactions_db.append(trans_dict)
        count += 1
    
    return {
        "message": f"{count}개의 거래가 추가되었습니다.",
        "added_count": count,
        "total_count": len(transactions_db)
    }


@app.delete("/transactions", tags=["Transaction Management"])
def delete_all_transactions():
    """
    저장된 모든 거래 데이터를 삭제합니다.
    
    반환값:
    - 삭제된 거래 개수
    """
    global transactions_db
    deleted_count = len(transactions_db)
    transactions_db = []
    return {
        "message": "모든 거래 데이터가 삭제되었습니다.",
        "deleted_count": deleted_count
    }


# 분석 엔드포인트
@app.post("/analyze", response_model=AnalyzeResponse, tags=["Analysis"])
def analyze(request: AnalyzeRequest):
    """
    거래 내역을 분석하여 월별/카테고리별 지출을 집계하고 예산 초과를 감지합니다.
    
    - **transactions**: 거래 정보 리스트
    - **budgets**: 카테고리별 예산 정보 (선택 사항)
    
    반환값:
    - **by_month**: 월별 총 지출
    - **by_category**: 카테고리별 총 지출
    - **overruns**: 예산을 초과한 카테고리 리스트
    - **top_discretionary**: 상위 5개 선택적 지출 항목
    """
    df = pd.DataFrame([t.model_dump() for t in request.transactions])
    normalized = normalize_transactions(df)
    categorized = categorize_transactions(normalized)

    by_month = summarize_by_month(categorized)
    by_category = summarize_by_category(categorized)
    overruns = detect_budget_overrun(by_category, request.budgets)
    top_discretionary = top_n_discretionary(categorized, n=5)

    return {
        "by_month": by_month.to_dict(),
        "by_category": by_category.to_dict(),
        "overruns": overruns,
        "top_discretionary": top_discretionary.to_dict(orient="records"),
    }


@app.get("/summary", response_model=SummaryResponse, tags=["Analysis"])
def summary(month: str):
    """
    특정 월의 지출 요약을 조회합니다.
    
    - **month**: 조회할 월 (YYYY-MM 형식)
    
    반환값:
    - **month**: 조회한 월
    - **total**: 월별 총 지출
    - **top_discretionary**: 상위 선택적 지출 항목
    """
    return {
        "month": month,
        "total": 0.0,
        "top_discretionary": [],
    }
