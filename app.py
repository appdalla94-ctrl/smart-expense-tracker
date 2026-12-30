import streamlit as st
import pandas as pd
from io import BytesIO

# ==========================================
# إعدادات الصفحة وتنسيق الاتجاه الكامل من اليمين لليسار (Full RTL)
# ==========================================
st.set_page_config(page_title="متتبع المصاريف الذكي", page_icon="💰", layout="centered")

st.markdown("""
    <style>
    /* توجيه الصفحة بالكامل من اليمين إلى اليسار */
    html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"], .main, .block-container {
        direction: rtl !important;
        text-align: right !important;
    }

    /* توجيه العناوين والفقرات */
    h1, h2, h3, h4, h5, h6, p, label, span, div {
        direction: rtl !important;
        text-align: right !important;
    }

    /* ترويسة الصفحة في المنتصف */
    .centered-header {
        text-align: center !important;
        padding: 18px 15px;
        background-color: #f8f9fa;
        border-radius: 12px;
        border-bottom: 4px solid #941A1E;
        margin-bottom: 22px;
    }
    .centered-header h1, .centered-header p, .centered-header div {
        text-align: center !important;
    }
    .centered-header h1 {
        color: #941A1E;
        margin-bottom: 8px;
        font-size: 2.2rem;
    }
    .centered-header p {
        color: #333333;
        font-size: 1.1rem;
        margin-bottom: 10px;
    }
    .credits {
        color: #54565A;
        font-weight: bold;
        font-size: 0.95rem;
        background-color: #ebebee;
        display: inline-block;
        padding: 6px 18px;
        border-radius: 20px;
    }

    /* توجيه حقول الإدخال والأرقام والقوائم المنسدلة */
    input, textarea, select, [data-baseweb="input"], [data-baseweb="select"] {
        direction: rtl !important;
        text-align: right !important;
    }

    /* توجيه الجداول والرسائل التنبيهية */
    table, th, td, [data-testid="stTable"], [data-testid="stAlert"], [data-testid="stMetric"] {
        direction: rtl !important;
        text-align: right !important;
    }

    /* محاذاة الأزرار لليمين */
    .stButton, .stDownloadButton {
        text-align: right !important;
    }

    /* تذييل الصفحة في المنتصف */
    .footer-center, .footer-center b {
        text-align: center !important;
        color: #54565A;
        font-size: 0.95rem;
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# الدوال البرمجية الأساسية (Functions)
# ==========================================

# 1. دالة لإضافة مصروف جديد (القوائم والقواميس ودوال النصوص)
def add_expense(expenses_list, item_name, category, amount):
    expense_record = {
        "المصروف": item_name.strip().title(),
        "الفئة": category.strip().title(),
        "المبلغ (دينار)": amount
    }
    expenses_list.append(expense_record)
    return expenses_list

# 2. دالة لتحليل المصاريف وإيجاد أعلى فئة إنفاقاً (الحلقات والشروط)
def analyze_expenses(expenses_list):
    total_spent = 0.0
    category_totals = {}

    for exp in expenses_list:
        amt = exp["المبلغ (دينار)"]
        cat = exp["الفئة"]
        total_spent += amt

        if cat in category_totals:
            category_totals[cat] += amt
        else:
            category_totals[cat] = amt

    highest_category = "لا يوجد"
    highest_amount = 0.0
    for cat, amt in category_totals.items():
        if amt > highest_amount:
            highest_amount = amt
            highest_category = cat

    return total_spent, highest_category, highest_amount

# 3. دالة لتقييم حالة الميزانية وإعطاء تنبيهات (جمل الشرط)
def check_budget_status(total_spent, monthly_budget):
    if monthly_budget == 0:
        return "warning", "⚠️ الرجاء تحديد ميزانية شهرية أكبر من صفر."
    
    percentage = (total_spent / monthly_budget) * 100
    
    if total_spent > monthly_budget:
        diff = total_spent - monthly_budget
        return "error", f"🚨 تنبيه: لقد تجاوزت ميزانيتك بمقدار {diff:.2f} دينار!"
    elif percentage >= 80:
        return "warning", f"⚠️ تحذير: لقد استهلكت {percentage:.1f}% من ميزانيتك."
    else:
        remaining = monthly_budget - total_spent
        return "success", f"✅ وضعك المالي ممتاز! المتبقي من ميزانيتك: {remaining:.2f} دينار."

# 4. دالة لتحويل البيانات إلى ملف Excel جاهز للتحميل
def convert_to_excel(expenses_list, user_name, monthly_budget, total_spent):
    output = BytesIO()
    df_expenses = pd.DataFrame(expenses_list)
    
    summary_data = {
        "البند": ["اسم المستخدم", "الميزانية الشهرية (JOD)", "إجمالي المصاريف (JOD)", "المتبقي / العجز (JOD)"],
        "القيمة": [
            user_name if user_name.strip() else "غير محدد",
            f"{monthly_budget:.2f}",
            f"{total_spent:.2f}",
            f"{(monthly_budget - total_spent):.2f}"
        ]
    }
    df_summary = pd.DataFrame(summary_data)

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df_expenses.to_excel(writer, index=False, sheet_name="سجل المصاريف")
        df_summary.to_excel(writer, index=False, sheet_name="ملخص الميزانية")
    
    return output.getvalue()

# ==========================================
# واجهة التطبيق (Streamlit Interface)
# ==========================================

# الترويسة في منتصف الصفحة
st.markdown("""
    <div class="centered-header">
        <h1>💰 متتبع المصاريف الذكي</h1>
        <p>تطبيق عملي لمساعدة الأفراد والعائلات على تنظيم الميزانية الشهرية وضبط النفقات وتجنب الديون</p>
        <div class="credits">برمجة وتصميم: عبد الله خالد الشوابكة ومراد عقل</div>
    </div>
""", unsafe_allow_html=True)

# تهيئة الذاكرة المؤقتة لحفظ المصاريف
if "expenses" not in st.session_state:
    st.session_state.expenses = []

# القسم الأول: بيانات المستخدم والميزانية
st.subheader("1. البيانات الشخصية والميزانية الشهرية")
u_col1, u_col2 = st.columns(2)
with u_col1:
    user_name = st.text_input("اسم المستخدم (صاحب الميزانية):", placeholder="أدخل اسمك هنا...")
with u_col2:
    monthly_budget = st.number_input("الميزانية الشهرية بالدينار الأردني (JOD):", min_value=0.0, step=10.0)

# القسم الثاني: إضافة مصروف جديد
st.subheader("2. إضافة مصروف جديد")
col1, col2, col3 = st.columns(3)
with col1:
    item_input = st.text_input("اسم المصروف:", placeholder="مثال: خبز، فاتورة كهرباء")
with col2:
    category_input = st.selectbox("الفئة:", ["طعام وشراب", "فواتير وسكن", "مواصلات", "تعليم", "صحة", "أخرى"])
with col3:
    amount_input = st.text_input("المبلغ (JOD):", value="0")

if st.button("➕ إضافة المصروف"):
    try:
        amount_val = float(amount_input)
        if not item_input.strip():
            st.error("❌ خطأ: لا يمكن ترك اسم المصروف فارغاً!")
        elif amount_val <= 0:
            st.error("❌ خطأ: يجب أن يكون المبلغ أكبر من صفر!")
        else:
            st.session_state.expenses = add_expense(st.session_state.expenses, item_input, category_input, amount_val)
            st.success(f"✅ تمت إضافة '{item_input.strip().title()}' بنجاح!")
    except ValueError:
        st.error("❌ خطأ: الرجاء إدخال أرقام صحيحة في خانة المبلغ (مثال: 5.5).")

# القسم الثالث: التقرير المالي وحفظ ملف الإكسل
st.divider()
display_name = user_name.strip() if user_name.strip() else "المستخدم"
st.subheader(f"3. التقرير المالي الخاص بـ ({display_name})")

if len(st.session_state.expenses) > 0:
    total, top_cat, top_amt = analyze_expenses(st.session_state.expenses)
    status_type, status_msg = check_budget_status(total, monthly_budget)

    if status_type == "error":
        st.error(status_msg)
    elif status_type == "warning":
        st.warning(status_msg)
    else:
        st.success(status_msg)

    m1, m2 = st.columns(2)
    m1.metric("إجمالي المصاريف", f"{total:.2f} JOD")
    m2.metric("أعلى فئة إنفاقاً", f"{top_cat} ({top_amt:.2f} JOD)")

    st.table(st.session_state.expenses)

    # زر تحميل التقرير كملف Excel
    excel_data = convert_to_excel(st.session_state.expenses, display_name, monthly_budget, total)
    safe_file_name = f"تقرير_مصاريف_{display_name.replace(' ', '_')}.xlsx"
    
    st.download_button(
        label="📥 حفظ التقرير كملف إكسل (Excel)",
        data=excel_data,
        file_name=safe_file_name,
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
else:
    st.info("ℹ️ لم تقم بإضافة أي مصاريف بعد. ابدأ بإدخال بياناتك وإضافة مصروف من الأعلى.")

# تذييل الصفحة
st.markdown("---")
st.markdown(
    "<div class='footer-center'>"
    "جامعة الشرق الأوسط (MEU) | برمجة وتصميم: <b>عبد الله خالد الشوابكة ومراد عقل</b>"
    "</div>",
    unsafe_allow_html=True
)
