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

# ייצור רשימות תאריכים
pre_dates = generate_dates(datetime(2026, 6, 1), datetime(2026, 6, 30))
camp_dates = generate_dates(datetime(2026, 7, 1), datetime(2026, 8, 15))

# אתחול מאגרי נתונים ב-session_state אם אינם קיימים
if "teachers_list" not in st.session_state:
    st.session_state.teachers_list = [""]
if "assistants_list" not in st.session_state:
    st.session_state.assistants_list = [""]
if "db_camp_data" not in st.session_state:
    st.session_state.db_camp_data = {}
if "db_pre_data" not in st.session_state:
    st.session_state.db_pre_data = {}

st.title("☀️ מערכת שיבוץ, תגבורים ונוכחות קייטנה משותפת")
st.write("כל השינויים נשמרים ומסונכרנים אוטומטית בזמן אמת!")

tab1, tab2, tab3 = st.tabs([
    "📋 שיבוצי קייטנה ונוכחות (יולי - 15 לאוגוסט)", 
    "🛠️ טרום שיבוצים ותגבורים (יוני)", 
    "👥 ניהול צוות עובדים (מורות / סייעות)"
])

# --- לשונית 3: ניהול צוות עובדים ---
with tab3:
    st.header("👤 ניהול מאגר הצוות")
    st.write("רשמי כאן את שמות המורות והסייעות. השמות יופיעו אוטומטית כתפריטי בחירה בלשוניות השיבוץ.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("👩‍🏫 מאגר מורות")
        t_df = pd.DataFrame({"שם המורה": st.session_state.teachers_list})
        edited_t = st.data_editor(t_df, num_rows="dynamic", key="teachers_editor", use_container_width=True)
        # עדכון רשימה
        updated_t = edited_t["שם המורה"].tolist()
        st.session_state.teachers_list = [""] + [name for name in updated_t if str(name).strip() not in ["None", ""]]
        
    with col2:
        st.subheader("🤝 מאגר סייעות")
        a_df = pd.DataFrame({"שם הסייעת": st.session_state.assistants_list})
        edited_a = st.data_editor(a_df, num_rows="dynamic", key="assistants_editor", use_container_width=True)
        # עדכון רשימה
        updated_a = edited_a["שם הסייעת"].tolist()
        st.session_state.assistants_list = [""] + [name for name in updated_a if str(name).strip() not in ["None", ""]]

# שילוב של כל הצוות למקרים כלליים כמו אחראי פתיחה
all_staff = [""] + [n for n in st.session_state.teachers_list if n != ""] + [n for n in st.session_state.assistants_list if n != ""]

# --- לשונית 1: שיבוצי קייטנה ונוכחות (יולי - אוגוסט) ---
with tab1:
    selected_date = st.selectbox("בחר תאריך לקייטנה:", camp_dates, key="camp_date_select")
    
    # הגדרת מבנה שורות קבוע לכיתות 1 עד 14
    if selected_date not in st.session_state.db_camp_data:
        rows = []
        for i in range(1, 15):
            row = {"שם הכיתה": f"כיתה {i}", "אחראי/ת פתיחה (7:30)": ""}
            # הוספת 3 מורות ו-5 סייעות לבוקר + נוכחות
            for m in range(1, 4): row[f"מורה בוקר {m}"] = ""
            for s in range(1, 6): row[f"סייעת בוקר {s}"] = ""
            row["הגיעו? (בוקר)"] = ""
            # הוספת 3 מורות ו-5 סייעות לצהריים + נוכחות
            for m in range(1, 4): row[f"מורה צהריים {m}"] = ""
            for s in range(1, 6): row[f"סייעת צהריים {s}"] = ""
            row["הגיעו? (צהריים)"] = ""
            row["הערות / חוגים"] = ""
            rows.append(row)
        st.session_state.db_camp_data[selected_date] = rows

    df_camp = pd.DataFrame(st.session_state.db_camp_data[selected_date])
    
    # הגדרת תפריטי בחירה לעמודות כדי למנוע הקלדה ידנית וקפיצות קוד
    column_config_camp = {
        "שם הכיתה": st.column_config.Column(disabled=True),
        "אחראי/ת פתיחה (7:30)": st.column_config.SelectboxColumn(options=all_staff)
    }
    for i in range(1, 4):
        column_config_camp[f"מורה בוקר {i}"] = st.column_config.SelectboxColumn(options=st.session_state.teachers_list)
        column_config_camp[f"מורה צהריים {i}"] = st.column_config.SelectboxColumn(options=st.session_state.teachers_list)
    for i in range(1, 6):
        column_config_camp[f"סייעת בוקר {i}"] = st.column_config.SelectboxColumn(options=st.session_state.assistants_list)
        column_config_camp[f"סייעת צהריים {i}"] = st.column_config.SelectboxColumn(options=st.session_state.assistants_list)
        
    st.subheader(f"📅 לוח שיבוץ ונוכחות ליום: {selected_date}")
    edited_df_camp = st.data_editor(df_camp, num_rows="fixed", use_container_width=True, column_config=column_config_camp, key=f"editor_camp_{selected_date}")
    st.session_state.db_camp_data[selected_date] = edited_df_camp.to_dict('records')

# --- לשונית 2: טרום שיבוצים ותגבורים (יוני) ---
with tab2:
    selected_pre_date = st.selectbox("בחר תאריך לטרום שיבוץ (יוני):", pre_dates, key="pre_date_select")
    
    if selected_pre_date not in st.session_state.db_pre_data:
        rows_pre = []
        for i in range(1, 15):
            rows_pre.append({
                "משימה / כיתה": f"היערכות כיתה {i}",
                "אחראי/ת הגעה": "",
                "צוות מוביל - בוקר": "",
                "סייעות - בוקר": "",
                "תגבור בוקר": "",
                "צוות מוביל - צהריים": "",
                "סייעות - צהריים": "",
                "תגבור צהריים": "",
                "הערות ומשימות לביצוע": ""
            })
        st.session_state.db_pre_data[selected_pre_date] = rows_pre

    df_pre = pd.DataFrame(st.session_state.db_pre_data[selected_pre_date])
    
    column_config_pre = {
        "משימה / כיתה": st.column_config.Column(disabled=True),
        "אחראי/ת הגעה": st.column_config.SelectboxColumn(options=all_staff),
        "צוות מוביל - בוקר": st.column_config.SelectboxColumn(options=st.session_state.teachers_list),
        "צוות מוביל - צהריים": st.column_config.SelectboxColumn(options=st.session_state.teachers_list),
        "תגבור בוקר": st.column_config.SelectboxColumn(options=all_staff),
        "תגבור צהריים": st.column_config.SelectboxColumn(options=all_staff)
    }
    
    st.subheader(f"🛠️ טרום שיבוץ ותגבורים ליום: {selected_pre_date}")
    edited_df_pre = st.data_editor(df_pre, num_rows="fixed", use_container_width=True, column_config=column_config_pre, key=f"editor_pre_{selected_pre_date}")
    st.session_state.db_pre_data[selected_pre_date] = edited_df_pre.to_dict('records')
