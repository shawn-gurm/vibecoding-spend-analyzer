from typing import Dict

import pandas as pd
import requests
import streamlit as st

from src.logic import (
    categorize_transactions,
    detect_budget_overrun,
    normalize_transactions,
    summarize_by_category,
    summarize_by_month,
    top_n_discretionary,
)

st.set_page_config(page_title="Personal Spend Analyzer", layout="wide")

st.title("Personal Spend Analyzer")

# API 서버 URL
API_URL = "http://localhost:8000"

# 세션 상태 초기화
if "transactions" not in st.session_state:
    st.session_state.transactions = []

# 사이드바 - 예산 설정
budget_input: Dict[str, float] = {}

st.sidebar.header("Budgets")
budget_food = st.sidebar.number_input("Food", min_value=0.0, value=200.0, step=10.0)
budget_transport = st.sidebar.number_input(
    "Transport", min_value=0.0, value=100.0, step=10.0
)
budget_entertain = st.sidebar.number_input(
    "Entertainment", min_value=0.0, value=80.0, step=10.0
)
budget_input["Food"] = float(budget_food)
budget_input["Transport"] = float(budget_transport)
budget_input["Entertainment"] = float(budget_entertain)

st.sidebar.markdown("---")

# 탭 UI
tab1, tab2, tab3 = st.tabs(["📊 분석", "➕ 데이터 입력", "📂 데이터 관리"])

with tab2:
    st.subheader("거래 데이터 입력 방법")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 방법 1: 샘플 데이터 로드")
        st.markdown("제공되는 샘플 거래 데이터입니다.")
        
        # 샘플 CSV 파일 자동 로드
        try:
            sample_df = pd.read_csv("./data/sample_transactions.csv")
            st.info(f"📊 샘플 데이터: {len(sample_df)}개의 거래 기록")
            
            # 샘플 데이터 미리보기
            with st.expander("📋 샘플 데이터 미리보기"):
                st.dataframe(sample_df.head(10), use_container_width=True)
            
            # 샘플 데이터 로드 버튼
            if st.button("✅ 샘플 데이터 로드", type="primary", key="load_sample"):
                try:
                    transactions = sample_df.to_dict(orient="records")
                    response = requests.post(
                        f"{API_URL}/transactions/bulk",
                        json={"transactions": transactions}
                    )
                    
                    if response.status_code == 200:
                        st.success(f"✅ {len(transactions)}개의 샘플 거래가 저장되었습니다.")
                        st.session_state.transactions.extend(transactions)
                    else:
                        st.error("❌ 데이터 저장 중 오류가 발생했습니다.")
                except Exception as e:
                    st.error(f"❌ 데이터 로드 중 오류: {e}")
        except FileNotFoundError:
            st.error("❌ 샘플 데이터 파일을 찾을 수 없습니다.")
    
    with col2:
        st.markdown("### 방법 2: 수동 입력")
        st.markdown("거래 내역을 직접 입력하세요.")
        
        with st.form("transaction_form", clear_on_submit=True):
            col_date, col_desc = st.columns([1, 2])
            with col_date:
                trans_date = st.date_input("거래 날짜")
            with col_desc:
                trans_desc = st.text_input("거래 설명 (예: 커피숍, 택시)")
            
            trans_amount = st.number_input("금액", min_value=0.0, step=0.1)
            
            submitted = st.form_submit_button("거래 추가", type="primary")
            
            if submitted:
                if trans_desc.strip():
                    transaction = {
                        "date": trans_date.strftime("%Y-%m-%d"),
                        "description": trans_desc,
                        "amount": float(trans_amount)
                    }
                    
                    # API에 거래 추가
                    response = requests.post(
                        f"{API_URL}/transactions",
                        json=transaction
                    )
                    
                    if response.status_code == 200:
                        st.success(f"✅ 거래가 추가되었습니다: {trans_desc} - {trans_amount}")
                        st.session_state.transactions.append(transaction)
                    else:
                        st.error("❌ 거래 추가 중 오류가 발생했습니다.")
                else:
                    st.error("❌ 거래 설명을 입력해주세요.")

with tab3:
    st.subheader("저장된 거래 데이터")
    
    # API에서 거래 데이터 조회
    try:
        response = requests.get(f"{API_URL}/transactions")
        if response.status_code == 200:
            transactions = response.json()
            
            if transactions:
                st.dataframe(
                    pd.DataFrame(transactions),
                    use_container_width=True,
                    hide_index=True
                )
                
                st.markdown("---")
                st.subheader("데이터 관리")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if st.button("🗑️ 모든 데이터 삭제", type="secondary"):
                        response = requests.delete(f"{API_URL}/transactions")
                        if response.status_code == 200:
                            st.success("✅ 모든 거래 데이터가 삭제되었습니다.")
                            st.session_state.transactions = []
                            st.rerun()
                
                with col2:
                    if st.button("📥 CSV 다운로드", type="secondary"):
                        csv = pd.DataFrame(transactions).to_csv(index=False)
                        st.download_button(
                            label="CSV 파일 다운로드",
                            data=csv,
                            file_name="transactions.csv",
                            mime="text/csv"
                        )
            else:
                st.info("📭 저장된 거래 데이터가 없습니다.")
    except requests.exceptions.ConnectionError:
        st.error("❌ API 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요.")

with tab1:
    st.subheader("📊 지출 분석")
    
    # API에서 거래 데이터 조회
    try:
        response = requests.get(f"{API_URL}/transactions")
        if response.status_code == 200:
            transactions = response.json()
            
            if transactions:
                df = pd.DataFrame(transactions)
                
                # 데이터 분석
                normalized = normalize_transactions(df)
                categorized = categorize_transactions(normalized)
                
                by_month = summarize_by_month(categorized)
                by_category = summarize_by_category(categorized)
                overruns = detect_budget_overrun(by_category, budget_input)
                top_discretionary = top_n_discretionary(categorized, n=5)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("월별 지출")
                    st.bar_chart(by_month)
                
                with col2:
                    st.subheader("카테고리별 지출")
                    st.bar_chart(by_category)
                
                st.subheader("예산 초과 현황")
                if overruns:
                    st.warning("⚠️ 예산 초과: " + ", ".join([o["category"] for o in overruns]))
                    st.dataframe(pd.DataFrame(overruns), use_container_width=True, hide_index=True)
                else:
                    st.success("✅ 예산 초과 항목이 없습니다.")
                
                st.subheader("상위 선택적 지출")
                st.dataframe(top_discretionary, use_container_width=True, hide_index=True)
            else:
                st.info("📭 분석할 데이터가 없습니다. 먼저 거래 데이터를 추가해주세요.")
    except requests.exceptions.ConnectionError:
        st.error("❌ API 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요.")
