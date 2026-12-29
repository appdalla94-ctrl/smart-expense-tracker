import streamlit as st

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

# ==========================================
# واجهة تطبيق الويب (Streamlit Interface)
# ==========================================
st.set_page_config(page_title="متتبع المصاريف الذكي", page_icon="💰")
st.title("💰 متتبع المصاريف الذكي")
st.write("تطبيق عملي لمساعدة الأفراد والعائلات على تنظيم الميزانية الشهرية وتجنب الديون.")

# تهيئة الذاكرة المؤقتة لحفظ المصاريف أثناء الجلسة
if "expenses" not in st.session_state:
    st.session_state.expenses = []

# قسم تحديد الميزانية
st.subheader("1. تحديد الميزانية الشهرية")
monthly_budget = st.number_input("أدخل ميزانيتك الشهرية بالدينار الأردني (JOD):", min_value=0.0, step=10.0)

# قسم إضافة مصروف جديد
st.subheader("2. إضافة مصروف جديد")
col1, col2, col3 = st.columns(3)
with col1:
    item_input = st.text_input("اسم المصروف (مثال: خبز، فاتورة)")
with col2:
    category_input = st.selectbox("الفئة", ["طعام وشراب", "فواتير وسكن", "مواصلات", "تعليم", "صحة", "أخرى"])
with col3:
    amount_input = st.text_input("المبلغ (JOD)", value="0")

if st.button("➕ إضافة المصروف"):
    try:
        # استخدام try/except للتحقق من أن المبلغ المدخل رقم صحيح
        amount_val = float(amount_input)
        if not item_input.strip():
            st.error("❌ خطأ: لا يمكن ترك اسم المصروف فارغاً!")
        elif amount_val <= 0:
            st.error("❌ خطأ: يجب أن يكون المبلغ أكبر من صفر!")
        else:
            st.session_state.expenses = add_expense(st.session_state.expenses, item_input, category_input, amount_val)
            st.success(f"تمت إضافة '{item_input.strip().title()}' بنجاح!")
    except ValueError:
        st.error("❌ خطأ: الرجاء إدخال أرقام صحيحة في خانة المبلغ (مثال: 5.5).")

# قسم عرض النتائج والتقارير
st.divider()
st.subheader("3. التقرير المالي وسجل المصاريف")

if len(st.session_state.expenses) > 0:
    total, top_cat, top_amt = analyze_expenses(st.session_state.expenses)
    status_type, status_msg = check_budget_status(total, monthly_budget)

    # عرض رسالة حالة الميزانية
    if status_type == "error":
        st.error(status_msg)
    elif status_type == "warning":
        st.warning(status_msg)
    else:
        st.success(status_msg)

    # عرض الإحصائيات الرئيسية
    m1, m2 = st.columns(2)
    m1.metric("إجمالي المصاريف", f"{total:.2f} JOD")
    m2.metric("أعلى فئة إنفاقاً", f"{top_cat} ({top_amt:.2f} JOD)")

    # عرض جدول المصاريف
    st.table(st.session_state.expenses)
else:
    st.info("ℹ️ لم تقم بإضافة أي مصاريف بعد. ابدأ بإضافة مصروف من الأعلى.")
