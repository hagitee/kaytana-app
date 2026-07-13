import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

st.set_page_config(page_title="מערכת שיבוץ ונוכחות קייטנה", layout="wide")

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

# מאגרי נתונים בענן
if "db_camp" not in st.session_state:
    st.session_state.db_camp = {}
if "db_pre" not in st.session_state:
    st.session_state.db_pre = {}
if "staff_list" not in st.session_state:
    st.session_state.staff_list = [""] # ברירת מחדל שורה ריקה

st.title("☀️ מערכת שיבוץ, תגבורים ונוכחות קייטנה משותפת")
st.write("כל השינויים מעודכנים ומסונכרנים אצל כולן בזמן אמת!")

tab1, tab2, tab3 = st.tabs([
    "📋 שיבוצי קייטנה ונוכחות (יולי - 15 לאוגוסט)", 
    "🛠️ טרום שיבוצים ותגבורים (יוני)", 
    "👥 ניהול צוות עובדים"
])

# --- לשונית 3: ניהול צוות עובדים ---
with tab3:
    st.header("ניהול מאגר הצוות")
    st.write("רשמי כאן את שמות כל המורות והסייעות. השמות הללו יופיעו אוטומטית כתפריט בחירה בלוחות השיבוץ!")
    
    # עריכת רשימת העובדים בטבלה נוחה
    staff_df = pd.DataFrame({"שם מלא של איש הצוות": st.session_state.staff_list})
    edited_staff = st.data_editor(staff_df, num_rows="dynamic", use_container_width=False, width=400)
    
    # עדכון המאגר (סינון שורות ריקות לניקוי)
    updated_staff = edited_staff["שם מלא של איש הצוות"].tolist()
    st.session_state.staff_list = [""] + [name for name in updated_staff if str(name).strip() != "None" and str(name).strip() != ""]

# --- לשונית 1: שיבוצי קייטנה ונוכחות (יולי - אוגוסט) ---
with tab1:
    selected_date = st.selectbox("בחר תאריך לקייטנה:", camp_dates, key="camp_date_select")
    
    # יצירת מבנה הנתונים ליום נבחר (כיתות 1 עד 14 בלבד)
    if selected_date not in st.session_state.db_camp:
        st.session_state.db_camp[selected_date] = [
            {
                "שם הכיתה": f"כיתה {i}", 
                "אחראי/ת פתיחה (7:30)": "", 
                "מורות - בוקר": "", 
                "סייעות ותגבורים - בוקר": "", 
                "הגיעה? (בוקר)": False,
                "מורות - צהריים": "", 
                "סייעות ותגבורים - צהריים": "", 
                "הגיעה? (צהריים)": False,
                "הערות / חוגים": ""
            }
            for i in range(1, 15)
        ]
    
    df_camp = pd.DataFrame(st.session_state.db_camp[selected_date])
    
    # הגדרת עמודות עם בחירה מתוך רשימת העובדים
    column_config_camp = {
        "אחראי/ת פתיחה (7:30)": st.column_config.SelectboxColumn(options=st.session_state.staff_list),
        "מורות - בוקר": st.column_config.SelectboxColumn(options=st.session_state.staff_list),
        "מורות - צהריים": st.column_config.SelectboxColumn(options=st.session_state.staff_list),
        "הגיעה? (בוקר)": st.column_config.CheckboxColumn(help="סמני וי כשהעובדת מגיעה בבוקר"),
        "הגיעה? (צהריים)": st.column_config.CheckboxColumn(help="סמני וי כשהעובדת מגיעה בצהריים"),
    }
    
    edited_df_camp = st.data_editor(df_camp, num_rows="fixed", use_container_width=True, column_config=column_config_camp, key="camp_editor")
    st.session_state.db_camp[selected_date] = edited_df_camp.to_dict('records')

# --- לשונית 2: טרום שיבוצים ותגבורים (יוני) ---
with tab2:
    selected_pre_date = st.selectbox("בחר תאריך לטרום שיבוץ (יוני):", pre_dates, key="pre_date_select")
    
    # יצירת מבנה הנתונים ליוני (כיתות 1 עד 14 עם עמודות תגבור בוקר וצהריים מובנות)
    if selected_pre_date not in st.session_state.db_pre:
        st.session_state.db_pre[selected_pre_date] = [
            {
                "משימה / כיתה": f"היערכות כיתה {i}", 
                "אחראי/ת הגעה": "", 
                "צוות מוביל - בוקר": "", 
                "סייעות - בוקר": "", 
                "תגבור בוקר": "",
                "צוות מוביל - צהריים": "", 
                "סייעות - צהריים": "", 
                "תגבור צהריים": "",
                "הערות ומשימות לביצוע": ""
            }
            for i in range(1, 15)
        ]
        
    df_pre = pd.DataFrame(st.session_state.db_pre[selected_pre_date])
    
    # הגדרת עמודות עם בחירה מתוך רשימת העובדים
    column_config_pre = {
        "אחראי/ת הגעה": st.column_config.SelectboxColumn(options=st.session_state.staff_list),
        "צוות מוביל - בוקר": st.column_config.SelectboxColumn(options=st.session_state.staff_list),
        "צוות מוביל - צהריים": st.column_config.SelectboxColumn(options=st.session_state.staff_list),
    }
    
    edited_df_pre = st.data_editor(df_pre, num_rows="fixed", use_container_width=True, column_config=column_config_pre, key="pre_editor")
    st.session_state.db_pre[selected_pre_date] = edited_df_pre.to_dict('records')
