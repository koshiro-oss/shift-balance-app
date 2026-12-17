import streamlit as st
import json
from datetime import datetime, date
from datetime import datetime, timedelta
import pandas as pd
import calendar as py_calendar
from streamlit_calendar import calendar as st_calendar
import uuid
import os
from supabase import create_client



SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]
supabase = create_client(SUPABASE_URL,SUPABASE_KEY)

# =========================
# ログイン認証
# =========================

if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:

    st.title("ログイン")

    email = st.text_input("メールアドレス")
    password = st.text_input(
        "パスワード",
        type="password")

    if st.button("ログイン"):

        try:
            response = supabase.auth.sign_in_with_password({
                "email": email,
                "password": password
            })

            st.session_state.user = response.user
            st.session_state.access_token = (
                response.session.access_token
            )
            st.session_state.refresh_token = (
                response.session.refresh_token
            )

            st.rerun()

        except Exception:
            st.error("ログインに失敗しました。メールアドレスとパスワードを確認してください。")

    st.stop()

# =========================
# ユーザー別Supabase接続
# =========================

supabase = create_client(SUPABASE_URL,SUPABASE_KEY)

try:
    auth_response = supabase.auth.set_session(
        st.session_state.access_token,
        st.session_state.refresh_token)

    if auth_response.session is None:
        raise ValueError("認証セッションがありません")

    # 最新のトークンを保存
    st.session_state.access_token = (auth_response.session.access_token)

    st.session_state.refresh_token = (auth_response.session.refresh_token)

    # 認証済みユーザー情報を更新
    st.session_state.user = auth_response.user

    if st.session_state.user is None:
        raise ValueError("ユーザー情報を取得できません")

    current_user_id = st.session_state.user.id

except Exception:
    # 認証が失敗したらログイン画面へ戻す
    for key in [
        "user",
        "access_token",
        "refresh_token"
    ]:
        st.session_state.pop(key, None)

    st.warning("ログインの有効期限が切れました。再ログインしてください。")
    st.rerun()
# =========================
# ログアウト
# =========================

with st.sidebar:
    st.write("ログイン中")
    st.caption(st.session_state.user.email)

    if st.button("ログアウト", key="logout_button"):
        supabase.auth.sign_out()

        for key in [
            "user",
            "access_token",
            "refresh_token"
        ]:
            st.session_state.pop(key, None)

        st.rerun()


st.set_page_config(page_title="ShiftBalanceApp",page_icon="📅",layout="wide",initial_sidebar_state="collapsed")
st.markdown("""
<style>
/* スマホ向け */
@media (max-width: 768px) {

    /* メイン画面の余白 */
    .block-container {padding-top: 1rem;padding-left: 0.6rem;padding-right: 0.6rem;padding-bottom: 2rem;}

    /* ボタン */
    .stButton button {min-height: 44px;border-radius: 10px;}

    /* 入力欄 */
    .stTextInput input,.stNumberInput input {font-size: 16px;}

    /* カレンダー */
    .fc {font-size: 12px;}
    .fc .fc-daygrid-day-number {font-size: 13px;}}</style>""", unsafe_allow_html=True)

st.title("収支管理アプリ")

###=====================
####   Supabase
###=====================
###=====================
####     Shift CRUD
###=====================
def save_shift(shift):
    shift["user_id"] = current_user_id
    supabase.table("shifts").insert(shift).execute()


def load_shifts():
    result = (
        supabase.table("shifts")
        .select("*")
        .eq("user_id", current_user_id)
        .execute()
    )
    return result.data


def delete_shift(record_id):
    (
        supabase.table("shifts")
        .delete()
        .eq("id", record_id)
        .eq("user_id", current_user_id)
        .execute())


def update_shift(shift):
    (
        supabase.table("shifts")
        .update({
            "workplace": shift["workplace"],
            "work_date": shift["work_date"],
            "pay_date": shift["pay_date"],
            "start_time": shift["start_time"],
            "end_time": shift["end_time"],
            "break_minutes": shift["break_minutes"],
            "hourly_wage": shift["hourly_wage"],
            "salary": shift["salary"]
        })
        .eq("id", shift["id"])
        .eq("user_id", current_user_id)
        .execute())

###======================
####    Expensee CRUD
###======================
def save_expense(expense):
    expense["user_id"] = current_user_id
    supabase.table("expenses").insert(expense).execute()


def load_expenses():
    result = (
        supabase.table("expenses")
        .select("*")
        .eq("user_id", current_user_id)
        .execute()
    )
    return result.data


def delete_expense(record_id):
    (
        supabase.table("expenses")
        .delete()
        .eq("id", record_id)
        .eq("user_id", current_user_id)
        .execute()
    )


def update_expense(expense):
    (
        supabase.table("expenses")
        .update({
            "purpose": expense["purpose"],
            "memo": expense.get("memo", ""),
            "due_date": expense["due_date"],
            "amount": expense["amount"],
            "payment_method": expense["payment_method"],
            "payment_date": expense["payment_date"]
        })
        .eq("id", expense["id"])
        .eq("user_id", current_user_id)
        .execute()
    )

###======================
####    Card CRUD
###======================
def save_card(card):
    card["user_id"] = current_user_id
    supabase.table("credit_cards").insert(card).execute()


def load_card():
    result = (
        supabase.table("credit_cards")
        .select("*")
        .eq("user_id", current_user_id)
        .execute()
    )
    return result.data


def load_credit_cards():
    return load_card()


def delete_card(card_name):
    (
        supabase.table("credit_cards")
        .delete()
        .eq("card_name", card_name)
        .eq("user_id", current_user_id)
        .execute()
    )


def update_card(card):
    (
        supabase.table("credit_cards")
        .update({
            "closing_day": card["closing_day"],
            "payment_day": card["payment_day"],
            "color": card["color"]
        })
        .eq("card_name", card["card_name"])
        .eq("user_id", current_user_id)
        .execute()
    )

###======================
####    Balance CRUD
###======================
def save_balance(current_balance):
    (
        supabase.table("app_settings")
        .upsert(
            {
                "user_id": current_user_id,
                "current_balance": int(current_balance)
            },
            on_conflict="user_id"
        )
        .execute()
    )


def load_balance():
    result = (
        supabase.table("app_settings")
        .select("current_balance")
        .eq("user_id", current_user_id)
        .execute()
    )

    if result.data:
        return result.data[0]["current_balance"]

    return 0


###======================
####    Salary CRUD
###======================
def load_salary_adjustments():
    result = (
        supabase.table("salary_adjustments")
        .select("*")
        .eq("user_id", current_user_id)
        .execute()
    )
    return result.data


def save_salary_adjustment(
    workplace, pay_date, actual_salary, memo=""
):
    existing = (
        supabase.table("salary_adjustments")
        .select("*")
        .eq("user_id", current_user_id)
        .eq("workplace", workplace)
        .eq("pay_date", pay_date)
        .execute()
    )

    if existing.data:
        (
            supabase.table("salary_adjustments")
            .update({
                "actual_salary": actual_salary,
                "memo": memo
            })
            .eq("user_id", current_user_id)
            .eq("workplace", workplace)
            .eq("pay_date", pay_date)
            .execute()
        )
    else:
        (
            supabase.table("salary_adjustments")
            .insert({
                "id": str(uuid.uuid4()),
                "user_id": current_user_id,
                "workplace": workplace,
                "pay_date": pay_date,
                "actual_salary": actual_salary,
                "memo": memo
            })
            .execute()
        )


def update_salary_adjustment(
    workplace, pay_date, actual_salary, memo=""
):
    (
        supabase.table("salary_adjustments")
        .update({
            "actual_salary": actual_salary,
            "memo": memo
        })
        .eq("user_id", current_user_id)
        .eq("workplace", workplace)
        .eq("pay_date", pay_date)
        .execute()
    )

###===============================
####     workplaces
####     expense_categoryテーブル
###===============================

def load_workplaces():
    result = (
        supabase.table("workplaces")
        .select("*")
        .eq("user_id", current_user_id)
        .execute()
    )
    return result.data

workplaces_data = load_workplaces()

WORKPLACES = {
    row["name"]: {
        "hourly_wage": row["hourly_wage"],
        "closing_day": row["closing_day"],
        "pay_day": row["pay_day"],
        "color": row["color"]}for row in workplaces_data}

def update_workplace(name, workplace):
    (
        supabase.table("workplaces")
        .update({
            "hourly_wage": workplace["hourly_wage"],
            "closing_day": workplace["closing_day"],
            "pay_day": workplace["pay_day"],
            "color": workplace["color"]
        })
        .eq("name", name)
        .eq("user_id", current_user_id)
        .execute()
    )


def insert_workplace(name, workplace):
    (
        supabase.table("workplaces")
        .insert({
            "id": str(uuid.uuid4()),
            "user_id": current_user_id,
            "name": name,
            "hourly_wage": workplace["hourly_wage"],
            "closing_day": workplace["closing_day"],
            "pay_day": workplace["pay_day"],
            "color": workplace["color"]
        })
        .execute()
    )


def delete_workplace(name):
    (
        supabase.table("workplaces")
        .delete()
        .eq("name", name)
        .eq("user_id", current_user_id)
        .execute()
    )

def load_expense_categories():
    result = (
        supabase.table("expense_categories")
        .select("*")
        .eq("user_id", current_user_id)
        .execute()
    )
    return result.data


def update_expense_category(name, color):
    (
        supabase.table("expense_categories")
        .update({"color": color})
        .eq("name", name)
        .eq("user_id", current_user_id)
        .execute()
    )


def insert_expense_category(name, color, emoji):
    (
        supabase.table("expense_categories")
        .insert({
            "id": str(uuid.uuid4()),
            "user_id": current_user_id,
            "name": name,
            "color": color,
            "emoji": emoji
        })
        .execute()
    )


def delete_expense_category(name):
    (
        supabase.table("expense_categories")
        .delete()
        .eq("name", name)
        .eq("user_id", current_user_id)
        .execute()
    )
categories_data = load_expense_categories()
EXPENSES_COLORS = {
    row["name"]: row["color"]
    for row in categories_data}
EXPENSES_EMOJIS = {
    row["name"]: row.get("emoji") or "📌"
    for row in categories_data}

###===================
####     Utility
###===================
def float_to_time(value):
    hour = int(value)
    minute = round((value - hour) * 60)
    return datetime.strptime(f"{hour:02d}:{minute:02d}","%H:%M").time()

def calculate_pay_date(work_date, workplace):
        #work_date = datetime.strptime(work_date,"%Y-%m-%d")#文字列のwor_dateをカレンダ上の日付データに変更
        #%Y: 年、%m: 月、%d: 日付
        year = work_date.year
        month = work_date.month
        day = work_date.day#年、月、日付を数値データとして取り出し
        
        closing_day = int(WORKPLACES[workplace]["closing_day"])
        pay_day = int(WORKPLACES[workplace]["pay_day"])
        
        if day <= closing_day:
            month += 1
        else:
            month += 2

        while month > 12:
            month -= 12
            year += 1
        return f"{year}-{month:02d}-{pay_day:02d}"

###==================
####   Credit Card
###==================
def load_credit_cards():

    result = (supabase.table("credit_cards").select("*").eq("user_id", current_user_id).execute())

    return result.data

cards_data = load_credit_cards()

CREDIT_CARDS = {row["card_name"]: {"closing_day": row["closing_day"],"payment_day": row["payment_day"],"color": row["color"]}
    for row in cards_data}

# 支払日の決定関数
def calculate_card_payment_date(expense_date,card_name):

    year = expense_date.year
    month = expense_date.month
    day = expense_date.day

    closing_day = (CREDIT_CARDS[card_name]["closing_day"])

    payment_day = (CREDIT_CARDS[card_name]["payment_day"])

    if day <= closing_day:
        month += 1

    else:
        month += 2

    while month > 12:
        month -= 12
        year += 1

    return f"{year}-{month:02d}-{int(payment_day):02d}"

###==================
####   Calculation
###==================

# 共通データ
shifts = load_shifts()
expenses = load_expenses()
current_balance = load_balance()

months = []
months = sorted(list(set([shift["pay_date"][:7] for shift in shifts] + [expense["due_date"][:7] for expense in expenses])))

if not months:
    months = [date.today().strftime("%Y-%m")]
year = date.today().year
month = date.today().month
for i in range(12):
    current_month = month + i
    current_year = year
    while current_month > 12:
        current_month -= 12
        current_year += 1
    months.append(f"{current_year}-{current_month:02d}")
current_month = date.today().strftime("%Y-%m")
default_index = (months.index(current_month)
                 if current_month in months
                 else 0)

target_month = st.selectbox("対象月",months,index=default_index)
    
#当月の月収の計算
def calculate_monthly_income(shifts, target_month):
    monthly_income = 0  # 全体の総支給額
    # 勤務地ごとの金額を保存する箱を、WORKPLACESから自動で作る
    workplace_incomes = {workplace: 0 for workplace in WORKPLACES.keys()}
    #↓こう書いてる
    #workplace_incomes = {}
    #for workplace in WORKPLACES.keys():
    #workplace_incomes[workplace] = 0
    
    pay_events = {}
    for shift in shifts:
        # 指定された支払月（pay_dateの「YYYY-MM」部分）が一致するかチェック
        if target_month == shift["pay_date"][0:7]:
            key = (shift["workplace"],shift["pay_date"])

            if key not in pay_events:
                pay_events[key] = 0

            pay_events[key] += shift["salary"]

    adjustments = load_salary_adjustments()
    for (workplace, pay_date), calculated_salary in pay_events.items():
        adjustment = next((a for a in adjustments
                           if a["workplace"] == workplace
                           and a["pay_date"] == pay_date),None)
        if adjustment:
            salary = adjustment["actual_salary"]
        else:
            salary = calculated_salary
        monthly_income += salary
        if workplace in workplace_incomes:
            workplace_incomes[workplace] += salary       
    return monthly_income, workplace_incomes

#当月の支出
def calculate_monthly_expense(expenses,target_month):
    monthly_expense = 0
    for expense in expenses:
        if target_month == expense["payment_date"][0:7]:
            monthly_expense = monthly_expense + expense["amount"]
        else:
            monthly_expense = monthly_expense

    #st.metric("支出予定", f"{monthly_expense}円")
    return monthly_expense

#当月の不足額
def calculate_balance(monthly_income, monthly_expense, target_month):
    balance = monthly_income - monthly_expense
    return balance

def calculate_balance_history(shifts,expenses,target_month,starting_balance):
    # 対象月の日付
    year, month = map(int, target_month.split("-"))
    days = py_calendar.monthrange(year, month)[1]

    # 日付ごとの収支
    daily_changes = {
        date(year, month, day): 0
        for day in range(1, days + 1)
    }

    # 給与を勤務先・支払日ごとに集計
    pay_events = {}

    for shift in shifts:
        pay_date = shift.get("pay_date")
        workplace = shift.get("workplace")

        if not pay_date or not workplace:
            continue

        if pay_date[:7] != target_month:
            continue

        key = (workplace, pay_date)

        pay_events[key] = (
            pay_events.get(key, 0)
            + int(shift.get("salary") or 0)
        )

    # 実給与があれば優先
    adjustments = load_salary_adjustments()

    for (workplace, pay_date), salary in pay_events.items():

        adjustment = next(
            (
                a for a in adjustments
                if a["workplace"] == workplace
                and a["pay_date"] == pay_date
            ),
            None
        )

        if adjustment:
            salary = int(adjustment["actual_salary"])

        payment_day = date.fromisoformat(pay_date)

        daily_changes[payment_day] += salary

    # 支出を支払日に反映
    for expense in expenses:

        payment_date = expense.get("payment_date")

        if not payment_date:
            continue

        if payment_date[:7] != target_month:
            continue

        expense_day = date.fromisoformat(payment_date)

        daily_changes[expense_day] -= int(
            expense.get("amount") or 0
        )

    # 日別残高を計算
    balance = starting_balance
    history = []

    for day, change in daily_changes.items():

        balance += change

        history.append({
            "日付": day,
            "予想残高": balance
        })

    return pd.DataFrame(history)

monthly_income, workplace_incomes = calculate_monthly_income(shifts, target_month)
monthly_expense = calculate_monthly_expense(expenses,target_month)
balance = calculate_balance(monthly_income, monthly_expense, target_month)

future_balance = current_balance + balance
balance_color = ( "#dcfce7"
                 if future_balance >= 0
                 else "#fee2e2")

###==================
###   カレンダー   ###   
###==================
calendar_events = []

# シフト・給与イベント

for shift in shifts:
    if shift["workplace"] not in WORKPLACES:
        continue
    color = WORKPLACES[shift["workplace"]]["color"]
    shift_id = shift["id"]

    # シフトイベント
    calendar_events.append({"id": f"shift_{shift_id}","title": shift["workplace"],"start": shift["work_date"],"color": color})

    # 給与イベント
pay_events = {}
for shift in shifts:
    key = (shift["workplace"],shift["pay_date"])
    if key not in pay_events:
        pay_events[key] = 0
    pay_events[key] += shift["salary"]
for (workplace, pay_date), total_salary in pay_events.items():
    calendar_events.append({"id": f"salary_{workplace}_{pay_date}","title": f"{workplace}給与 {total_salary}円","start": pay_date,"color": "gold"})
# 支出イベント
for expense in expenses:
    if expense["purpose"] not in EXPENSES_COLORS:
        st.warning(f"カテゴリ未登録: {expense['purpose']}")
        continue
    color = EXPENSES_COLORS[expense["purpose"]]

    expense_id = expense["id"]

    calendar_events.append({"id": f"expense_{expense_id}","title": expense["purpose"],"start": expense["due_date"],"color": color})

    # クレカ支払いイベント
bill_events = {}
for expense in expenses:

    if expense.get("payment_method") != "クレジットカード":
        continue
    payment_date = expense["payment_date"]

    if payment_date not in bill_events:
        bill_events[payment_date] = 0

    bill_events[payment_date] += expense["amount"]
    
    for payment_date, total_bill in bill_events.items():
        calendar_events.append({"id": f"bill_{payment_date}","title": f"💳請求 {total_bill:,}円","start": payment_date,"color": "orange"})

calendar_events.sort(key=lambda calendar_event: calendar_event["start"])

 # -------------------
 # 削除処理
 # -------------------
# データ削除用の関数
def delete_data(event_type, record_id):

    if event_type == "shift":
        delete_shift(record_id)

    elif event_type == "expense":
        delete_expense(record_id)

# イベント詳細表示用のポップアップ
@st.dialog("イベント詳細")
def show_event_detail(event_type, record):

    if event_type == "bill":
        record_id = f"bill_{record['payment_date']}"
    else:
        record_id = record["id"]
    
    edit_key = f"editing_{event_type}_{record_id}"
    # 編集ボタン
    if event_type != "bill":
        if st.button("編集", key=f"edit_button_{event_type}_{record_id}"):
            st.session_state[edit_key] = True

    # 編集モード
    if (event_type != "bill"
        and st.session_state.get(edit_key, False)):
        st.subheader("編集フォーム")

        # -------------------
        # シフト編集
        # -------------------
        if event_type == "shift":

            with st.form("shift_edit_form"):

                workplace = st.selectbox("勤務先",list(WORKPLACES.keys()),index=list(WORKPLACES.keys()).index(record["workplace"]))
                work_date = st.date_input("勤務日",value=datetime.strptime(record["work_date"], "%Y-%m-%d").date())
                start_time = st.time_input("開始時間",value=float_to_time(record["start_time"]))
                end_time = st.time_input("終了時間",value=float_to_time(record["end_time"]))
                break_minutes = st.selectbox("休憩時間",[0, 15, 30, 45],index=[0, 15, 30, 45].index(record["break_minutes"]))
                submitted = st.form_submit_button("変更を保存")

                if submitted:

                    start_hour = start_time.hour + start_time.minute / 60
                    end_hour = end_time.hour + end_time.minute / 60
                    work_hours = end_hour - start_hour - break_minutes / 60

                    if work_hours <= 0:

                        st.error("勤務時間が不正です")

                    else:
                        hourly_wage = WORKPLACES[workplace]["hourly_wage"]
                        salary = int(work_hours * hourly_wage)
                        pay_date = calculate_pay_date(work_date, workplace)

                        # 元データを書き換える
                        record.update({"workplace": workplace,"work_date": str(work_date),"start_time": start_hour,"end_time": end_hour,"break_minutes": break_minutes,
                                       "hourly_wage": hourly_wage,"salary": salary,"pay_date": str(pay_date)})

                        update_shift(record)

                        st.session_state[edit_key] = False
                        st.success("変更を保存しました！")
                        st.rerun()
        # -------------------
        # 支出編集
        # -------------------
        elif event_type == "expense":

            with st.form(f"expense_edit_form_{record_id}"):

                category_names = list(EXPENSES_COLORS.keys())
                purpose = st.selectbox("項目",category_names,index=(category_names.index(record["purpose"])
                                                   if record["purpose"] in category_names
                                                   else 0),key="edit_expense_purpose")
                memo = st.text_input("メモ",value=record.get("memo", ""),key="edit_expense_memo")
                due_date = st.date_input("使用日",value=datetime.strptime(record["due_date"], "%Y-%m-%d").date(),key="edit_expense_date")
                amount = st.number_input("料金",min_value=0,value=int(record["amount"]),step=100,key="edit_expense_amount")
                payment_methods = ["現金", "クレジットカード", "電子マネー","paypay"]
                
                current_method = record.get("payment_method")
                payment_method = st.selectbox("支払い方法",payment_methods,index=(payment_methods.index(current_method)
                                              if current_method in payment_methods 
                                              else 0),key="edit_expense_payment_method")
                submitted = st.form_submit_button("変更を保存")

                # クレジットカード選択
                selected_card = None

                if payment_method == "クレジットカード":

                    if CREDIT_CARDS:
                        selected_card = st.selectbox(
                            "使用したカード",
                            list(CREDIT_CARDS.keys()),
                            key="edit_expense_card"
                        )
                    else:
                        st.warning(
                            "クレジットカードが登録されていません。"
                            "設定タブからカードを追加してください。")

                # 保存
                    submitted = st.form_submit_button("変更を保存",key=f"save_expense_{record_id}")


                if submitted:

                    if not category_names:
                        st.error("支出カテゴリーを登録してください。")

                    elif (
                        payment_method == "クレジットカード"
                        and selected_card is None):
                        st.error("クレジットカードを選択してください。")

                    else:

                        if payment_method == "クレジットカード":
                            payment_date = calculate_card_payment_date(
                                due_date,
                                selected_card
                            )
                        else:
                            payment_date = str(due_date)

                        updated_expense = {
                            **record,
                            "purpose": purpose,
                            "memo": memo,
                            "due_date": str(due_date),
                            "amount": int(amount),
                            "payment_method": payment_method,
                            "payment_date": str(payment_date)
                        }

                        update_expense(updated_expense)

                        st.session_state[edit_key] = False

                        st.success("変更を保存しました！")
                        st.rerun()
        

    # -------------------
    # 詳細表示モード
    # -------------------
    else:

        if event_type == "shift":

            st.subheader("シフト詳細")

            st.write("勤務先:", record["workplace"])
            st.write("勤務日:", record["work_date"])
            st.write("開始時間:", record["start_time"])
            st.write("終了時間:", record["end_time"])
            st.write("休憩時間:", record["break_minutes"])
            st.write("時給:", record["hourly_wage"])
            st.write("給与:", record["salary"])
            st.write("振込日:", record["pay_date"])

        elif event_type == "pay":

            st.subheader("給与振込詳細")

            st.write("勤務先:", record["workplace"])
            st.write("勤務日:", record["work_date"])
            st.write("振込予定額:", record["salary"])

        elif event_type == "expense":

            st.subheader("支出詳細")
            st.write("項目:", record["purpose"])
            st.write("メモ:", record.get("memo", ""))
            st.write("使用日:", record["due_date"])
            st.write("支払方法:",record.get("payment_method", "現金"))
            if record.get("payment_method") == "クレジットカード":
                st.info(f"💳 {record['payment_date']} に引落予定")
            st.write("金額:", record["amount"])

        elif event_type == "bill":
            st.subheader("クレカ明細")
            
            total_bill = 0
            
            for expense in record["expenses"]:
                
                st.write(f"{expense['purpose']} | "
                         f"{expense['memo']} | "
                         f"{expense['amount']:,}円")
                
                total_bill += expense["amount"]

            st.divider()
            st.write(f"請求額合計: {total_bill:,}円")

        # 削除機能
    # billは削除不可
    if event_type != "bill":
        st.write("---")
        
        record_id = record["id"]
        delete_key = (f"delete_confirm_{event_type}_{record_id}")   
        
        if not st.session_state.get(delete_key, False):

            if st.button("削除", key=f"delete_button_{event_type}_{record_id}"):

                st.session_state[delete_key] = True
                st.rerun()

        else:

            st.warning("本当に削除しますか？")

            col1, col2 = st.columns(2)

            with col1:
  
                if st.button("削除を確定", key=f"confirm_{event_type}_{record_id}"):

                    delete_data(event_type, record_id)

                    st.session_state[delete_key] = False
 
                    st.success("削除しました！")

                    st.rerun()

            with col2:

                if st.button("キャンセル", key=f"cancel_{event_type}_{record_id}"):

                    st.session_state[delete_key] = False

                    st.rerun()


calendar_state = st_calendar(events=calendar_events,options={"firstDay": 1,"initialDate": f"{target_month}-01"},callbacks=["eventClick","dateClick"],key=f"calendar_{target_month}")
#0：日曜,1：月曜
 #callbacks=["eventClick"]：イベントをクリックしたときの情報を取得する。
 #calendar_state：クリックされたイベントの情報を受け取る

###-----イベントの判定はカレンダー側、表示内容の決定は関数側-----###
# イベントクリック時の処理
if calendar_state and calendar_state.get("callback") == "eventClick":

    clicked_event = calendar_state["eventClick"]["event"]
    clicked_id = clicked_event["id"]
    
    #if st.session_state.get("last_clicked_id") == clicked_id:
    #    st.stop()
    #st.session_state["last_clicked_id"] = clicked_id

    # シフトがクリックされた場合
    if clicked_id.startswith("shift_"):

        shift_id = clicked_id[len("shift_"):]

        shift = next((s for s in shifts if s["id"] == shift_id),None)

        if shift is not None:
            show_event_detail("shift", shift)


    # 給与日がクリックされた場合
    elif clicked_id.startswith("salary_"):
        parts = clicked_id.split("_", 2)

        workplace = parts[1]
        pay_date = parts[2]

        total_salary = sum(shift["salary"]
                           for shift in shifts
                           if shift["workplace"] == workplace
                           and shift["pay_date"] == pay_date)

        @st.dialog("給与詳細")
        def show_salary():
            st.subheader(f"{workplace}給与")
            st.write("振込日:", pay_date)
            st.write("合計給与:", f"{total_salary}円")
            adjustments = load_salary_adjustments()
            adjustment = next((a for a in adjustments
                   if a["workplace"] == workplace
                   and a["pay_date"] == pay_date),
                   None
                   )
            if adjustment:
                st.write("実給与:",f"{adjustment['actual_salary']:,}円")
            else:
                st.write("実給与未登録")
            if st.button("実給与修正"):
                st.session_state["edit_salary"] = True
            if st.session_state.get("edit_salary", False):
                actual_salary = st.number_input("実給与",value=total_salary)
                memo = st.text_input("メモ")

                if st.button("保存"):
                    save_salary_adjustment(workplace,pay_date,actual_salary,memo)
                    
                    st.session_state["edit_salary"] = False
                    st.success("保存しました")
                    st.rerun()
        show_salary()



    # 支出がクリックされた場合
    elif clicked_id.startswith("expense_"):

        expense_id = clicked_id[len("expense_"):]

        expense = next((e for e in expenses if e["id"] == expense_id),None)

        if expense is not None:
            show_event_detail("expense", expense)

    # クレカ請求がクリックされた場合
    elif clicked_id.startswith("bill_"):
        payment_date = clicked_id[len("bill_"):]
        
        card_expenses = [e for e in expenses
                         if e.get("payment_method") == "クレジットカード"
                         and e["payment_date"] == payment_date]
        
        show_event_detail("bill",{"payment_date": payment_date,"expenses": card_expenses})

# 日付クリック時の処理
if (calendar_state and calendar_state.get("callback") == "dateClick"):
    date_str = calendar_state["dateClick"]["date"]
    clicked_date = (datetime.fromisoformat(date_str.replace("Z", "+00:00")) + timedelta(hours=9)).date()
    st.session_state["selected_date"] = (clicked_date.strftime("%Y-%m-%d"))
tab1, tab2, tab3, tab4 = st.tabs(["ホーム","シフト","支出","設定"])

#ホーム画面
with tab1:

    #収支計算
    st.subheader("収支計算")

    st.markdown(
    f"""
    <div style="
        background-color:{balance_color};
        padding:25px;
        border-radius:15px;
        text-align:center;
        margin-bottom:20px;">
        <h3>{int(target_month[5:])}月末の予想残高</h3>
        <h1>{future_balance:,}円</h1>
    </div>
    """,
    unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
        f"""
        <div style="
        background-color:#dbeafe;
        padding:15px;
        border-radius:10px;
        text-align:center;
        ">
        <h4>収入</h4>
        <h3>{monthly_income:,}円</h3>
        </div>
        """,
        unsafe_allow_html=True)

    with col2:
        st.markdown(
        f"""
        <div style="
        background-color:#fee2e2;
        padding:15px;
        border-radius:10px;
        text-align:center;
        ">
        <h4>支出</h4>
        <h3>{monthly_expense:,}円</h3>
        </div>
        """,
        unsafe_allow_html=True)

    with col3:
        st.markdown(
        f"""
        <div style="
        background-color:#dcfce7;
        padding:15px;
        border-radius:10px;
        text-align:center;
        ">
        <h4>収支</h4>
        <h3>{balance:,}円</h3>
        </div>""",unsafe_allow_html=True)

    # -------------------------
    # 残高推移グラフ
    # -------------------------
    with st.expander("残高チャート"):
        st.subheader("📈 残高推移")
        
        graph_mode = st.segmented_control("表示単位",["日別", "週別"],default="日別",key="balance_graph_mode")

        balance_df = calculate_balance_history(shifts,expenses,target_month,current_balance)

        if graph_mode == "週別":

            balance_df["日付"] = pd.to_datetime(balance_df["日付"])

            balance_df = (balance_df.set_index("日付").resample("W-SUN").last().reset_index())

        st.line_chart(balance_df,x="日付",y="予想残高",height=300)


    with st.expander("労働不足"):
        st.subheader("労働時間不足")
        if balance<0:
            for workplace in list(WORKPLACES.keys()):
                hourly_wage = WORKPLACES[workplace]["hourly_wage"]  
                if hourly_wage > 0:
                    required_hours = abs(balance) / hourly_wage
                    color = WORKPLACES[workplace]["color"]
                    st.markdown(f"<span style='color:{color}'>"f"勤務地:{workplace}"f"</span>",unsafe_allow_html=True)
                    st.write(f"必要なシフト: {required_hours:.1f}時間")
        else:
            st.write(f"必要なシフト: ないです")

    current_balance = st.number_input(f"{int(target_month[5:])}月1日の残高",value=current_balance)
    if st.button("残高更新"):
        save_balance(current_balance)
        st.success("保存しました")

#シフト入力専用画面
with tab2:
    st.subheader("登録済みシフト")
    st.metric("収入予定",f"{monthly_income}円")
    for wp in list(WORKPLACES.keys()):
        st.write(f"{wp}の収入:"f"{workplace_incomes[wp]}円")
    #シフト入力
    st.subheader("新規シフト登録")
    if not WORKPLACES:
        st.info("勤務先が登録されていません。設定タブから勤務先を追加してください。ニートは滅びろ！！")

    else:
        workplace = st.selectbox("勤務先",list(WORKPLACES.keys()))
        # カレンダータップも対応
        default_date = date.today()
        if "selected_date" in st.session_state:
            default_date = datetime.strptime(st.session_state["selected_date"],"%Y-%m-%d").date()
        
        work_date = st.date_input("勤務日",value=default_date)
    
        start_time_input = st.time_input("開始時間",value=datetime.strptime("09:00", "%H:%M").time())
        end_time_input = st.time_input("終了時間",value=datetime.strptime("17:00", "%H:%M").time())
        break_minutes = st.selectbox("休憩時間",[0,15,30,45,60])
        hourly_wage = WORKPLACES[workplace]["hourly_wage"]

    #給与計算/登録
        start_time = (start_time_input.hour+ start_time_input.minute / 60)
        end_time = (end_time_input.hour+ end_time_input.minute / 60)
        work_hours = (end_time - start_time)  - (break_minutes / 60)
        if work_hours <= 0:
            st.write("エラー")
            salary = 0
        salary = int(work_hours * hourly_wage)

        pay_date = calculate_pay_date(work_date,workplace)
   
        st.write('振り込み日',f"{pay_date}")
        st.write('給料',f"{salary}円")
    
    #登録ボタンの表示
        register1 = st.button("シフト登録")

    #ボタン押されたら実行
        if register1:
            new_shifts = {"id": str(uuid.uuid4()),"workplace": workplace, "work_date": str(work_date), "pay_date": str(pay_date), "start_time": start_time, "end_time": end_time, "break_minutes": break_minutes, "hourly_wage": hourly_wage, "salary":salary}

            shifts = load_shifts()
            save_shift(new_shifts)
        
            st.success("登録しました")
    
        sorted_shifts = sorted([s for s in shifts
                           if s["work_date"][:7] == target_month],
                           key=lambda x: x["work_date"],reverse=True)
        current_date = None
    
        for shift in sorted_shifts:
    # 日付が変わったら見出し表示
            if shift["work_date"] != current_date:
                current_date = shift["work_date"]
                st.divider()
                st.markdown(f"#### 📅 {current_date}")
        
            if shift["workplace"] not in WORKPLACES:
                continue
            color = WORKPLACES[shift["workplace"]]["color"]
            work_hours = (shift["end_time"] - shift["start_time"] - shift["break_minutes"] / 60)

            with st.container(border=True):
                st.markdown(f"<span style='color:{color}; font-size:20px;'>"f"{shift['workplace']}"f"</span>",unsafe_allow_html=True)
                st.write(f"⏰ {float_to_time(shift['start_time'])}"f" ～ "f"{float_to_time(shift['end_time'])}")
                st.write(f"🕒 {work_hours:.1f}時間勤務")
                st.write(f"💰 {shift['salary']}円")
                st.write(f"振込日：{shift['pay_date']}")
            
                shift_id = shift["id"]
            
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("編集",key=f"edit_shift_{shift_id}"):
                                show_event_detail("shift",shift)
                with col2:
                    if st.button("削除",key=f"delete_{shift_id}"):
                                    delete_shift(shift_id)
                                    st.rerun()  

#出費入力専用画面
with tab3:
    st.subheader("登録済み支出")
    st.metric("対象月の支出予定総額",f"{monthly_expense}円")

    with st.expander("カテゴリー別支出"):
        st.subheader("カテゴリー別支出")
        expense_totals = {}
        for expense in expenses:
            if expense["due_date"][:7] == target_month:
                purpose = expense["purpose"]
                
                if purpose not in expense_totals:
                    expense_totals[purpose] = 0

                expense_totals[purpose] += expense["amount"]
        for purpose, total in sorted(expense_totals.items(),key=lambda x: x[1],reverse=True):
            if total > 0:
                st.write(f"{purpose}：{total:,}円")
    
    sorted_expenses = sorted([e for e in expenses
                           if e["due_date"][:7] == target_month],
                           key=lambda x: x["due_date"],reverse=True)
    current_date = None
    
    #出費入力
    st.subheader("新規支出登録")
    # カレンダータップ対応
    default_date = date.today()
    if "selected_date" in st.session_state:
        default_date = datetime.strptime(st.session_state["selected_date"],"%Y-%m-%d").date()
    due_date = st.date_input("使用日",value=default_date,key="new_expense_due_date")
    
    memo = st.text_input("メモ")
    amount = st.number_input("料金",min_value=0,step=100)
    payment_method = st.selectbox("支払方法",["現金", "クレジットカード","paypay"])
    selected_card = None
    if payment_method == "クレジットカード":
        selected_card = st.selectbox("カード",list(CREDIT_CARDS.keys()))

    expense_options = {f"{EXPENSES_EMOJIS.get(name, '📌')} {name}": name
                       for name in EXPENSES_COLORS.keys()}

    selected_display = st.pills("カテゴリー",list(expense_options.keys()),selection_mode="single",key="expense_register_pills")
    if selected_display:
            purpose = expense_options[selected_display]

    register2 = st.button("支出登録",use_container_width=True)

    if register2:
        if not purpose:
            st.error("カテゴリーを選択してください")
        else:
            if payment_method == "クレジットカード":
                payment_date = calculate_card_payment_date(due_date,selected_card)
            
            else:
                payment_date = str(due_date)
            
            new_expenses = {"id": str(uuid.uuid4()),"purpose": purpose,"memo": memo,"payment_date": payment_date,"payment_method": payment_method,"due_date": str(due_date),"amount": int(amount)}
            expenses = load_expenses()
            save_expense(new_expenses)
            st.success("登録しました")

    st.subheader("登録済み支出")
    for expense in sorted_expenses:
        # 日付が変わったら見出し表示
        if expense["due_date"] != current_date:
            current_date = expense["due_date"]
            st.divider()
            st.markdown(f"#### 📅 {current_date}")

        if expense["purpose"] not in EXPENSES_COLORS:
            st.warning(f"カテゴリ未登録: {expense['purpose']}")
            continue
        color = EXPENSES_COLORS[expense["purpose"]]
        with st.container(border=True):
            st.markdown(f"<span style='color:{color}; font-size:20px;'>"f"{expense['purpose']}"f"</span>",unsafe_allow_html=True)
            
            if expense.get("memo"):
                st.write(f"📝 {expense['memo']}")
            st.write(f"💰 {expense['amount']}円")
            
            expense_id = expense["id"]
            col1, col2 = st.columns(2)
            with col1:
                if st.button("編集",key=f"edit_expense_{expense_id}"):
                    show_event_detail("expense",expense)
            with col2:
                if st.button("削除",key=f"expense_delete_{expense_id}"):
                    delete_expense(expense_id)
                    st.rerun()

with tab4:

    # ==================================
    # 勤務先管理
    # ==================================
    st.subheader("🏢 勤務先一覧")

    if WORKPLACES:

        # 削除
        selected_delete_workplace = st.selectbox(
            "削除する勤務先",
            list(WORKPLACES.keys()),
            key="delete_workplace_select"
        )

        if st.button("勤務先削除", key="delete_workplace_button"):
            delete_workplace(selected_delete_workplace)
            st.success("削除しました")
            st.rerun()

        # 編集
        st.markdown("#### 勤務先編集")

        selected_workplace = st.selectbox(
            "編集する勤務先",
            list(WORKPLACES.keys()),
            key="edit_workplace_select"
        )

        current_workplace = WORKPLACES[selected_workplace]

        edit_hourly_wage = st.number_input(
            "時給",
            min_value=0,
            value=int(current_workplace["hourly_wage"]),
            key="edit_workplace_wage"
        )

        edit_closing_day = st.number_input(
            "締日",
            min_value=1,
            max_value=31,
            value=int(current_workplace["closing_day"]),
            key="edit_workplace_closing"
        )

        edit_pay_day = st.number_input(
            "支払日",
            min_value=1,
            max_value=31,
            value=int(current_workplace["pay_day"]),
            key="edit_workplace_payday"
        )

        edit_workplace_color = st.color_picker(
            "色",
            value=current_workplace["color"],
            key="edit_workplace_color"
        )

        if st.button("勤務先更新", key="update_workplace_button"):

            workplace_data = {
                "hourly_wage": edit_hourly_wage,
                "closing_day": edit_closing_day,
                "pay_day": edit_pay_day,
                "color": edit_workplace_color
            }

            update_workplace(selected_workplace, workplace_data)

            st.success("更新しました")
            st.rerun()

    else:
        st.info("勤務先がありません。下から追加してください。え？ニート？")

    # 勤務先追加
    st.markdown("#### 勤務先追加")

    with st.form("add_workplace_form"):

        workplace_name = st.text_input("勤務先名")

        new_hourly_wage = st.number_input(
            "時給",
            min_value=0,
            value=1000
        )

        new_closing_day = st.number_input(
            "締日",
            min_value=1,
            max_value=31,
            value=20
        )

        new_pay_day = st.number_input(
            "支払日",
            min_value=1,
            max_value=31,
            value=5
        )

        workplace_color = st.color_picker(
            "色",
            value="#3B82F6"
        )

        register_workplace = st.form_submit_button("勤務先追加")

        if register_workplace:

            if not workplace_name.strip():
                st.error("勤務先名を入力してください")

            elif workplace_name.strip() in WORKPLACES:
                st.error("すでに登録されています")

            elif new_hourly_wage <= 0:
                st.error("時給を入力してください")

            else:
                new_workplace = {
                    "hourly_wage": new_hourly_wage,
                    "closing_day": new_closing_day,
                    "pay_day": new_pay_day,
                    "color": workplace_color
                }

                insert_workplace(
                    workplace_name.strip(),
                    new_workplace
                )

                st.success("追加しました")
                st.rerun()

    st.divider()

    # ==================================
    # 支出カテゴリー管理
    # ==================================
    st.subheader("🎨 支出項目一覧")

    if EXPENSES_COLORS:

        expense_options = {
            f"{EXPENSES_EMOJIS.get(name, '📌')} {name}": name
            for name in EXPENSES_COLORS.keys()
        }

        selected_display = st.pills(
            "カテゴリー",
            list(expense_options.keys()),
            selection_mode="single",
            key="expense_category_delete_pills"
        )

        if selected_display:

            purpose = expense_options[selected_display]

            if st.button(
                "カテゴリー削除",
                key="delete_expense_category_button"
            ):
                delete_expense_category(purpose)
                st.success("削除しました")
                st.rerun()

    else:
        st.info("支出カテゴリーがありません。下から追加してください。お金は使おう")

    # カテゴリー追加
    st.markdown("#### 支出カテゴリー追加")

    with st.form("add_expense_category_form"):

        new_purpose = st.text_input("カテゴリー名")

        new_emoji = st.text_input(
            "絵文字",
            value="📌",
            max_chars=8
        )

        expense_color = st.color_picker(
            "カテゴリーの色",
            value="#FF6B6B"
        )

        register_expense = st.form_submit_button("支出追加")

        if register_expense:

            if not new_purpose.strip():
                st.error("カテゴリー名を入力してください")

            elif new_purpose.strip() in EXPENSES_COLORS:
                st.error("すでに存在するカテゴリーです")

            else:
                insert_expense_category(
                    new_purpose.strip(),
                    expense_color,
                    new_emoji.strip() or "📌"
                )

                st.success("カテゴリーを追加しました")
                st.rerun()

    st.divider()

    # ==================================
    # クレジットカード管理
    # ==================================
    st.subheader("💳 クレジットカード")

    if CREDIT_CARDS:

        # 削除
        selected_delete_card = st.selectbox(
            "削除するカード",
            list(CREDIT_CARDS.keys()),
            key="delete_card_select"
        )

        if st.button("カード削除", key="delete_card_button"):
            delete_card(selected_delete_card)
            st.success("削除しました")
            st.rerun()

        # 編集
        st.markdown("#### カード編集")

        selected_card = st.selectbox(
            "編集するカード",
            list(CREDIT_CARDS.keys()),
            key="edit_card_select"
        )

        current_card = CREDIT_CARDS[selected_card]

        edit_card_closing = st.number_input(
            "締日",
            min_value=1,
            max_value=31,
            value=int(current_card["closing_day"]),
            key="edit_card_closing_day"
        )

        edit_card_payment = st.number_input(
            "請求日",
            min_value=1,
            max_value=31,
            value=int(current_card["payment_day"]),
            key="edit_card_payment_day"
        )

        edit_card_color = st.color_picker(
            "色",
            value=current_card["color"],
            key="edit_card_color"
        )

        if st.button("カード更新", key="update_card_button"):

            card_data = {
                "card_name": selected_card,
                "closing_day": edit_card_closing,
                "payment_day": edit_card_payment,
                "color": edit_card_color
            }

            update_card(card_data)

            st.success("更新しました")
            st.rerun()

    else:
        st.info("クレジットカードがありません。下から追加できます。クレカ便利だよ～")

    # カード追加
    st.markdown("#### クレジットカード追加")

    with st.form("add_credit_card_form"):

        card_name = st.text_input("カード名")

        card_closeday = st.number_input(
            "締日",
            min_value=1,
            max_value=31,
            value=10
        )

        card_paymentday = st.number_input(
            "請求日",
            min_value=1,
            max_value=31,
            value=4
        )

        card_color = st.color_picker(
            "色",
            value="#22C55E"
        )

        register_card = st.form_submit_button("カード追加")

        if register_card:

            if not card_name.strip():
                st.error("カード名を入力してください")

            elif card_name.strip() in CREDIT_CARDS:
                st.error("すでに登録されています")

            else:
                new_card = {
                    "id": str(uuid.uuid4()),
                    "card_name": card_name.strip(),
                    "closing_day": int(card_closeday),
                    "payment_day": int(card_paymentday),
                    "color": card_color
                }

                save_card(new_card)

                st.success("追加しました")
                st.rerun()

with st.expander("カラーパレット"):
    st.subheader("カラーパレット一覧")
    # 勤務先カラー
    for workplace, info in WORKPLACES.items():
        st.markdown(f"<span style='color:{info['color']}; "f"font-weight:bold; "f"font-size:18px;'>■</span> "f"{workplace}",unsafe_allow_html=True)
    # 支出カラー
    for purpose, color in EXPENSES_COLORS.items():
        st.markdown(f"<span style='color:{color}; "f"font-weight:bold; "f"font-size:18px;'>■</span> "f"{purpose}",unsafe_allow_html=True)
    # 給料日カラー
    st.markdown("<span style='color:gold; ""font-weight:bold; ""font-size:18px;'>■</span> ""給料日",unsafe_allow_html=True)

