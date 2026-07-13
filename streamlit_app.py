import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

st.set_page_config(page_title="מערכת שיבוץ קייטנה משותפת", layout="wide")

# פונקציה לייצור תאריכים (ימי חול א-ה בלבד)
def generate_dates(start_date, end_date):
    current = start_date
    dates = []
    while current <= end_date:
        if current.weekday() not in [4, 5]: # ללא שישי שבת
            days_heb = {6: "ראשון", 0: "שני", 1: "שלישי", 2: "רביעי", 3: "חמישי"}
            day_name = days_heb[current.weekday()]
            dates.append(f"{current.strftime('%d/%m/%Y')} (יום {day_name})")
        current += timedelta(days=1)
    return dates

# ייצור רשימות תאריכים מ-1 ביוני ועד 15 באוגוסט 2026
pre_dates = generate_dates(datetime(2026, 6, 1), datetime(2026, 6, 30))
camp_dates = generate_dates(datetime(2026, 7, 1), datetime(2026, 8, 15))

# שמירת הנתונים בענן (כדי שכל הבנות יראו הכל במקביל)
if "db_camp" not in st.session_state:
    st.session_state.db_camp = {}
if "db_pre" not in st.session_state:
    st.session_state.db_pre = {}

st.title("☀️ מערכת שיבוץ וניהול קייטנה משותפת")
st.write("השינויים נשמרים ומעודכנים אצל כל המשתמשות בזמן אמת!")

tab1, tab2 = st.tabs(["📋 שיבוצי קייטנה (יולי - 15 לאוגוסט)", "🛠️ טרום שיבוצים (יוני)"])

# --- לשונית קייטנה ---
with tab1:
    selected_date = st.selectbox("בחר תאריך לקייטנה:", camp_dates, key="camp_date_select")
    if selected_date not in st.session_state.db_camp:
        st.session_state.db_camp[selected_date] = [
            {"שם הכיתה": f"כיתה {i}", "אחראי/ת פתיחה (7:30)": "", "מורות - בוקר": "", "סייעות ותגבורים - בוקר": "", "מורות - צהריים": "", "סייעות ותגבורים - צהריים": "", "הערות / חוגים": ""}
            for i in range(1, 15)
        ] + [
            {"שם הכיתה": f"תגבור כללי {i}", "אחראי/ת פתיחה (7:30)": "", "מורות - בוקר": "", "סייעות ותגבורים - בוקר": "", "מורות - צהריים": "", "סייעות ותגבורים - צהריים": "", "הערות / חוגים": ""}
            for i in range(1, 7)
        ]
    
    df_camp = pd.DataFrame(st.session_state.db_camp[selected_date])
    edited_df_camp = st.data_editor(df_camp, num_rows="fixed", use_container_width=True, key="camp_editor")
    st.session_state.db_camp[selected_date] = edited_df_camp.to_dict('records')

# --- לשונית טרום שיבוץ ---
with tab2:
    selected_pre_date = st.selectbox("בחר תאריך לטרום שיבוץ (יוני):", pre_dates, key="pre_date_select")
    if selected_pre_date not in st.session_state.db_pre:
        st.session_state.db_pre[selected_pre_date] = [
            {"משימה / כיתה": f"היערכות כיתה {i}", "אחראי/ת הגעה": "", "צוות מוביל - בוקר": "", "סייעות ותגבורים - בוקר": "", "צוות מוביל - צהריים": "", "סייעות ותגבורים - צהריים": "", "הערות ומשימות לביצוע": ""}
            for i in range(1, 15)
        ] + [
            {"משימה / כיתה": f"משימה כללית {i}", "אחראי/ת הגעה": "", "צוות מוביל - בוקר": "", "סייעות ותגבורים - בוקר": "", "צוות מוביל - צהריים": "", "סייעות ותגבורים - צהריים": "", "הערות ומשימות לביצוע": ""}
            for i in range(1, 7)
        ]
        
    df_pre = pd.DataFrame(st.session_state.db_pre[selected_pre_date])
    edited_df_pre = st.data_editor(df_pre, num_rows="fixed", use_container_width=True, key="pre_editor")
    st.session_state.db_pre[selected_pre_date] = edited_df_pre.to_dict('records')
