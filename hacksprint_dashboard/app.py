import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta

# ---------------------------------------------------------
# Application Configuration & Custom Theme
# ---------------------------------------------------------
st.set_page_config(
    page_title="MSME Enterprise Manager",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling for clean enterprise look
st.markdown("""
<style>
    .metric-card {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .status-badge {
        padding: 4px 8px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 12px;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 8px 16px;
        border-radius: 6px;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# Diagnostics Library (Pre-Built Solutions)
# ---------------------------------------------------------
ISSUE_DIAGNOSTICS = {
    "Motor Overheating / Burnout Risk": {
        "severity": "Needs Repair",
        "solution": "1. Shut down motor immediately to prevent coil melt.\n2. Inspect cooling fan vents for dust choke.\n3. Verify thermal overload relay settings and three-phase voltage balance."
    },
    "Abnormal Vibration / Loud Grinding Sound": {
        "severity": "Needs Repair",
        "solution": "1. Check bearing lubrication and inspect for mechanical wear.\n2. Verify gearbox alignment and tighten foundation anchor bolts.\n3. Inspect drive belts for slack or crack defects."
    },
    "High Electricity Consumption Spike": {
        "severity": "Needs Repair",
        "solution": "1. Check for mechanical friction or excessive mechanical load.\n2. Inspect capacitor bank power factor (aim > 0.95).\n3. Check motor winding resistance for internal short circuits."
    },
    "Material Jam / Feeder Blockage": {
        "severity": "Needs Repair",
        "solution": "1. Engage emergency stop (E-STOP) and lockout-tagout (LOTO).\n2. Manually clear hopper and feeding screws.\n3. Verify feed material size tolerance and moisture content."
    },
    "Hydraulic Pressure Loss": {
        "severity": "Critical Failure",
        "solution": "1. Check hydraulic fluid reservoir level and filter condition.\n2. Inspect pressure relief valve calibration and seals.\n3. Check pump seals and main cylinders for internal bypass leaks."
    },
    "Sensor Calibration / Readout Error": {
        "severity": "Needs Repair",
        "solution": "1. Clean optical/inductive sensor surfaces from metal dust/oil.\n2. Recalibrate sensor zero-point using standard calibration gauge.\n3. Inspect signal wiring for electrical noise or shield degradation."
    },
    "Excessive Oil / Coolant Leakage": {
        "severity": "Needs Repair",
        "solution": "1. Tighten pipe fittings and replace cracked O-rings/gaskets.\n2. Inspect oil seal rings on rotational shafts.\n3. Clean coolant sump filters to avoid overflow pressure."
    }
}

# ---------------------------------------------------------
# State Initialization (Mock Data & Persistence)
# ---------------------------------------------------------
def init_session_state():
    if "staff_df" not in st.session_state:
        st.session_state.staff_df = pd.DataFrame([
            {"ID": "EMP-001", "Name": "Aarav Sharma", "Role": "Production Supervisor", "Department": "Manufacturing", "Contact": "+91-9876543210", "Base_Pay": 45000, "Status": "Active"},
            {"ID": "EMP-002", "Name": "Priya Nair", "Role": "Quality Engineer", "Department": "Quality Assurance", "Contact": "+91-9876543211", "Base_Pay": 38000, "Status": "Active"},
            {"ID": "EMP-003", "Name": "Rohan Gupta", "Role": "Machine Operator", "Department": "Assembly", "Contact": "+91-9876543212", "Base_Pay": 24000, "Status": "Active"},
            {"ID": "EMP-004", "Name": "Kavita Rao", "Role": "Inventory Coordinator", "Department": "Logistics", "Contact": "+91-9876543213", "Base_Pay": 28000, "Status": "On Leave"}
        ])

    if "tasks_df" not in st.session_state:
        st.session_state.tasks_df = pd.DataFrame([
            {"Task_ID": "TSK-101", "Task_Name": "CNC Batch Calibration", "Assigned_To": "Rohan Gupta", "Department": "Assembly", "Priority": "High", "Deadline": date(2026, 9, 5), "Station": "CNC Milling 4-Axis", "Status": "In Progress"},
            {"Task_ID": "TSK-102", "Task_Name": "Batch Quality Clearance", "Assigned_To": "Priya Nair", "Department": "Quality Assurance", "Priority": "Urgent", "Deadline": date(2026, 9, 2), "Station": "Inspection Unit A", "Status": "Pending"},
            {"Task_ID": "TSK-103", "Task_Name": "Hydraulic Oil Replacement", "Assigned_To": "Aarav Sharma", "Department": "Manufacturing", "Priority": "Medium", "Deadline": date(2026, 9, 10), "Station": "Hydraulic Press 50T", "Status": "Completed"}
        ])

    if "payroll_adjustments" not in st.session_state:
        st.session_state.payroll_adjustments = {
            "EMP-001": {"Bonus": 3000, "Deductions": 1500},
            "EMP-002": {"Bonus": 2000, "Deductions": 1000},
            "EMP-003": {"Bonus": 1500, "Deductions": 500},
            "EMP-004": {"Bonus": 0, "Deductions": 0}
        }

    if "finances" not in st.session_state:
        st.session_state.finances = {
            "total_investment": 12500000.0,
            "gross_revenue": 3450000.0,
            "utility_costs": 180000.0,
            "raw_material_expenses": 1100000.0,
            "machinery_expenses": 320000.0,
            "other_overhead": 95000.0,
            "monthly_history": pd.DataFrame([
                {"Month": "Apr 2026", "Revenue": 2800000, "Expenses": 2100000, "Profit": 700000},
                {"Month": "May 2026", "Revenue": 3100000, "Expenses": 2250000, "Profit": 850000},
                {"Month": "Jun 2026", "Revenue": 2950000, "Expenses": 2400000, "Profit": 550000},
                {"Month": "Jul 2026", "Revenue": 3600000, "Expenses": 2500000, "Profit": 1100000},
                {"Month": "Aug 2026", "Revenue": 3450000, "Expenses": 2350000, "Profit": 1100000}
            ])
        }

    if "machines_df" not in st.session_state:
        st.session_state.machines_df = pd.DataFrame([
            {"Machine_ID": "MCH-01", "Name": "CNC Milling 4-Axis", "Category": "Machining", "Condition": "New", "Purchase_Date": date(2025, 4, 15), "Life_Expectancy_Yrs": 10, "Warranty_Expiry": date(2027, 4, 15), "Status": "Operational", "Next_Maintenance": date(2026, 11, 10), "Utilization_Pct": 88, "Recent_Issue": "None"},
            {"Machine_ID": "MCH-02", "Name": "Hydraulic Press 50T", "Category": "Forming", "Condition": "Old/Refurbished", "Purchase_Date": date(2020, 2, 10), "Life_Expectancy_Yrs": 12, "Warranty_Expiry": date(2023, 2, 10), "Status": "Needs Repair", "Next_Maintenance": date(2026, 9, 1), "Utilization_Pct": 42, "Recent_Issue": "Hydraulic Pressure Loss"},
            {"Machine_ID": "MCH-03", "Name": "Laser Cutter 2KW", "Category": "Cutting", "Condition": "New", "Purchase_Date": date(2024, 8, 20), "Life_Expectancy_Yrs": 8, "Warranty_Expiry": date(2026, 8, 20), "Status": "Critical Failure", "Next_Maintenance": date(2026, 8, 30), "Utilization_Pct": 15, "Recent_Issue": "Motor Overheating / Burnout Risk"},
            {"Machine_ID": "MCH-04", "Name": "Packaging Machine Auto", "Category": "Packaging", "Condition": "New", "Purchase_Date": date(2025, 1, 10), "Life_Expectancy_Yrs": 6, "Warranty_Expiry": date(2028, 1, 10), "Status": "Operational", "Next_Maintenance": date(2026, 12, 15), "Utilization_Pct": 76, "Recent_Issue": "None"}
        ])

    if "stock_df" not in st.session_state:
        st.session_state.stock_df = pd.DataFrame([
            {"Item_ID": "RAW-ST-01", "Item_Name": "Stainless Steel Rods 20mm", "Category": "Raw Material", "Quantity": 240, "Unit": "kg", "Min_Alert_Level": 300, "Unit_Cost": 450.0},
            {"Item_ID": "RAW-AL-02", "Item_Name": "Aluminum Sheet 2mm", "Category": "Raw Material", "Quantity": 650, "Unit": "sq.m", "Min_Alert_Level": 200, "Unit_Cost": 820.0},
            {"Item_ID": "WIP-GR-05", "Item_Name": "Pre-Machined Flanges", "Category": "In-Progress Goods", "Quantity": 110, "Unit": "pcs", "Min_Alert_Level": 150, "Unit_Cost": 1200.0},
            {"Item_ID": "FGD-VL-99", "Item_Name": "Precision Ball Valve 2in", "Category": "Finished Goods", "Quantity": 45, "Unit": "units", "Min_Alert_Level": 50, "Unit_Cost": 3500.0}
        ])

    if "transactions_df" not in st.session_state:
        st.session_state.transactions_df = pd.DataFrame([
            {"Timestamp": "2026-08-20 09:30", "Item_ID": "RAW-ST-01", "Type": "INWARD (Stock Received)", "Quantity": 100, "Notes": "Vendor Batch #771"},
            {"Timestamp": "2026-08-22 14:15", "Item_ID": "FGD-VL-99", "Type": "OUTWARD (Stock Dispatched)", "Quantity": 20, "Notes": "Order #PO-9844"}
        ])

init_session_state()

# ---------------------------------------------------------
# Sidebar Navigation
# ---------------------------------------------------------
st.sidebar.title("🏭 Apex MSME Hub")
st.sidebar.caption("Enterprise Management & Operations")

nav_choice = st.sidebar.radio(
    "Navigation Modules",
    [
        "👥 Staff & Task Allocation",
        "💰 Financials & Salary Roll-up",
        "⚙️ Machinery Health & Diagnostics",
        "📦 Stock & Inventory Tracker"
    ]
)

st.sidebar.divider()
st.sidebar.markdown(f"**Live Date:** `{date.today().strftime('%d %b %Y')}`")
st.sidebar.markdown(f"**Total Workers:** `{len(st.session_state.staff_df)}`")
st.sidebar.markdown(f"**Total Machines:** `{len(st.session_state.machines_df)}`")

# ---------------------------------------------------------
# MODULE 1: Staff & Task Allocation
# ---------------------------------------------------------
if nav_choice == "👥 Staff & Task Allocation":
    st.header("👥 Staff Management & Work Assignment")
    
    total_staff = len(st.session_state.staff_df)
    active_staff_count = len(st.session_state.staff_df[st.session_state.staff_df["Status"] == "Active"])
    leave_count = total_staff - active_staff_count
    total_base_commitment = st.session_state.staff_df["Base_Pay"].sum()
    
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Headcount", total_staff)
    c2.metric("Active Staff", active_staff_count)
    c3.metric("On Leave", leave_count)
    c4.metric("Total Monthly Base Pay", f"₹{total_base_commitment:,.0f}")
    
    st.divider()
    
    tab_roster, tab_add, tab_delete, tab_assign, tab_charts = st.tabs([
        "📋 Staff List", "➕ Add Staff", "🗑️ Remove Staff", "📌 Assign Tasks", "📊 Workload Overview"
    ])
    
    with tab_roster:
        st.subheader("Current Employee Directory")
        st.dataframe(st.session_state.staff_df, use_container_width=True, hide_index=True)
        
    with tab_add:
        st.subheader("Onboard New Employee")
        with st.form("add_staff_form", clear_on_submit=True):
            f1, f2 = st.columns(2)
            name = f1.text_input("Full Name *", placeholder="e.g. Rahul Verma")
            role = f2.text_input("Job Role / Designation", placeholder="e.g. CNC Operator")
            dept = f1.selectbox("Department", ["Manufacturing", "Assembly", "Quality Assurance", "Logistics", "Maintenance"])
            contact = f2.text_input("Phone Contact", value="+91-")
            pay = f1.number_input("Monthly Base Salary (₹)", min_value=8000, max_value=500000, value=25000, step=1000)
            status = f2.selectbox("Initial Status", ["Active", "On Leave"])
            
            if st.form_submit_button("✅ Register Employee", use_container_width=True):
                if not name.strip():
                    st.error("Employee Name cannot be blank.")
                else:
                    new_id = f"EMP-{len(st.session_state.staff_df)+101}"
                    new_row = {"ID": new_id, "Name": name.strip(), "Role": role, "Department": dept, "Contact": contact, "Base_Pay": pay, "Status": status}
                    st.session_state.staff_df = pd.concat([st.session_state.staff_df, pd.DataFrame([new_row])], ignore_index=True)
                    st.session_state.payroll_adjustments[new_id] = {"Bonus": 0, "Deductions": 0}
                    st.success(f"Successfully added '{name}' (ID: {new_id})!")
                    st.rerun()

    with tab_delete:
        st.subheader("Remove / Offboard Staff Member")
        if st.session_state.staff_df.empty:
            st.info("No staff records found to remove.")
        else:
            staff_options = {f"{r['Name']} ({r['ID']}) - {r['Role']}": r['ID'] for _, r in st.session_state.staff_df.iterrows()}
            selected_staff_label = st.selectbox("Select Employee to Remove", list(staff_options.keys()))
            selected_emp_id = staff_options[selected_staff_label]
            selected_name = st.session_state.staff_df[st.session_state.staff_df["ID"] == selected_emp_id]["Name"].values[0]
            
            # Check tasks assigned to this user
            assigned_tasks = st.session_state.tasks_df[st.session_state.tasks_df["Assigned_To"] == selected_name]
            if not assigned_tasks.empty:
                st.warning(f"⚠️ **Notice:** This employee currently has **{len(assigned_tasks)} task(s)** assigned. Deleting them will automatically reassign those tasks to 'Unassigned'.")
            
            confirm_delete = st.checkbox(f"I confirm that I want to remove '{selected_name}' ({selected_emp_id}) from company records.")
            
            if st.button("🗑️ Permanently Delete Employee", type="primary"):
                if confirm_delete:
                    # 1. Remove from staff_df
                    st.session_state.staff_df = st.session_state.staff_df[st.session_state.staff_df["ID"] != selected_emp_id].reset_index(drop=True)
                    # 2. Clean payroll override
                    st.session_state.payroll_adjustments.pop(selected_emp_id, None)
                    # 3. Safely update tasks
                    st.session_state.tasks_df.loc[st.session_state.tasks_df["Assigned_To"] == selected_name, "Assigned_To"] = "Unassigned"
                    st.success(f"Employee {selected_name} removed successfully.")
                    st.rerun()
                else:
                    st.error("Please click the confirmation checkbox above to authorize deletion.")

    with tab_assign:
        st.subheader("Assign Operational Tasks")
        with st.form("assign_task_form", clear_on_submit=True):
            t1, t2 = st.columns(2)
            t_name = t1.text_input("Task Title / Operation *", placeholder="e.g. Cylinder Boring Operation")
            
            active_staff_names = st.session_state.staff_df[st.session_state.staff_df["Status"] == "Active"]["Name"].tolist()
            t_staff = t2.selectbox("Assign To (Active Staff)", active_staff_names if active_staff_names else ["Unassigned"])
            
            t_dept = t1.selectbox("Department", ["Manufacturing", "Assembly", "Quality Assurance", "Logistics", "Maintenance"])
            t_prio = t2.selectbox("Priority", ["Low", "Medium", "High", "Urgent"])
            t_date = t1.date_input("Target Completion Date", min_value=date.today())
            
            mach_names = st.session_state.machines_df["Name"].tolist()
            t_machine = t2.selectbox("Allocated Machine / Station", mach_names if mach_names else ["None"])
            t_stat = t1.selectbox("Task Status", ["Pending", "In Progress", "Completed"])
            
            if st.form_submit_button("🚀 Dispatch Task", use_container_width=True):
                if not t_name.strip():
                    st.error("Task Title cannot be empty.")
                else:
                    new_task_id = f"TSK-{len(st.session_state.tasks_df)+101}"
                    new_t = {
                        "Task_ID": new_task_id, "Task_Name": t_name, "Assigned_To": t_staff,
                        "Department": t_dept, "Priority": t_prio, "Deadline": t_date,
                        "Station": t_machine, "Status": t_stat
                    }
                    st.session_state.tasks_df = pd.concat([st.session_state.tasks_df, pd.DataFrame([new_t])], ignore_index=True)
                    st.success(f"Task {new_task_id} assigned to {t_staff}!")
                    st.rerun()
                    
        st.divider()
        st.subheader("Active Tasks Ledger")
        st.dataframe(st.session_state.tasks_df, use_container_width=True, hide_index=True)

    with tab_charts:
        st.subheader("Workload & Operations Distribution")
        c_ch1, c_ch2 = st.columns(2)
        
        task_grp = st.session_state.tasks_df.groupby("Assigned_To").size().reset_index(name="Count")
        fig_w = px.bar(task_grp, x="Assigned_To", y="Count", title="Tasks Allocated Per Worker", color="Assigned_To", text="Count")
        c_ch1.plotly_chart(fig_w, use_container_width=True)
        
        prio_grp = st.session_state.tasks_df.groupby("Priority").size().reset_index(name="Count")
        fig_p = px.pie(prio_grp, names="Priority", values="Count", title="Task Distribution by Priority", hole=0.4)
        c_ch2.plotly_chart(fig_p, use_container_width=True)

# ---------------------------------------------------------
# MODULE 2: Financials & Salary Roll-up
# ---------------------------------------------------------
elif nav_choice == "💰 Financials & Salary Roll-up":
    st.header("💰 Company Finances & Monthly Salary Disbursal")
    
    # Calculate live salary roll-up from staff roster
    total_payroll = 0.0
    for _, row in st.session_state.staff_df.iterrows():
        emp_id = row["ID"]
        adj = st.session_state.payroll_adjustments.get(emp_id, {"Bonus": 0, "Deductions": 0})
        net_emp_pay = row["Base_Pay"] + adj.get("Bonus", 0) - adj.get("Deductions", 0)
        total_payroll += max(0, net_emp_pay)
        
    fin = st.session_state.finances
    monthly_running_expenses = fin["utility_costs"] + fin["raw_material_expenses"] + fin["machinery_expenses"] + fin["other_overhead"] + total_payroll
    net_profit = fin["gross_revenue"] - monthly_running_expenses
    profit_margin = (net_profit / fin["gross_revenue"] * 100) if fin["gross_revenue"] > 0 else 0
    
    # KPI Row
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total Investment", f"₹{fin['total_investment']:,.0f}", help="Total capital invested in this business")
    k2.metric("Gross Revenue", f"₹{fin['gross_revenue']:,.0f}", help="Total monthly sales before expenses")
    k3.metric("Running Expenses", f"₹{monthly_running_expenses:,.0f}", help="Total monthly operational costs including payroll")
    k4.metric("Net Profit / Loss", f"₹{net_profit:,.0f}", delta=f"{profit_margin:.1f}% Margin")
    k5.metric("Total Monthly Salary", f"₹{total_payroll:,.0f}", help="Calculated from employee roster")
    
    st.divider()
    
    tab_sal, tab_analytics, tab_adjust = st.tabs(["💳 Salary Roll-up Table", "📈 Profit & Loss Visuals", "💼 Update Budget Numbers"])
    
    with tab_sal:
        st.subheader("Employee Salary Breakdown")
        sal_records = []
        for _, row in st.session_state.staff_df.iterrows():
            adj = st.session_state.payroll_adjustments.get(row["ID"], {"Bonus": 0, "Deductions": 0})
            bonus = adj.get("Bonus", 0)
            ded = adj.get("Deductions", 0)
            take_home = max(0, row["Base_Pay"] + bonus - ded)
            sal_records.append({
                "Emp ID": row["ID"],
                "Staff Name": row["Name"],
                "Department": row["Department"],
                "Base Salary (₹)": row["Base_Pay"],
                "Bonus / Overtime (₹)": bonus,
                "Deductions (₹)": ded,
                "Final Take-Home Salary (₹)": take_home
            })
            
        sal_df = pd.DataFrame(sal_records)
        st.dataframe(sal_df, use_container_width=True, hide_index=True)
        
        with st.expander("⚙️ Adjust Employee Bonus or Deductions"):
            if not st.session_state.staff_df.empty:
                with st.form("salary_adj_form"):
                    a1, a2, a3 = st.columns(3)
                    sel_emp = a1.selectbox("Employee", st.session_state.staff_df["Name"].tolist())
                    emp_row = st.session_state.staff_df[st.session_state.staff_df["Name"] == sel_emp].iloc[0]
                    emp_id = emp_row["ID"]
                    
                    cur_b = st.session_state.payroll_adjustments.get(emp_id, {}).get("Bonus", 0)
                    cur_d = st.session_state.payroll_adjustments.get(emp_id, {}).get("Deductions", 0)
                    
                    new_b = a2.number_input("Bonus / Overtime Amount (₹)", value=cur_b, step=500)
                    new_d = a3.number_input("Deductions / Advance (₹)", value=cur_d, step=500)
                    
                    if st.form_submit_button("Update Salary Calculation"):
                        st.session_state.payroll_adjustments[emp_id] = {"Bonus": new_b, "Deductions": new_d}
                        st.success(f"Salary updated for {sel_emp}!")
                        st.rerun()

    with tab_analytics:
        f1, f2 = st.columns(2)
        
        # Trend chart
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Scatter(x=fin["monthly_history"]["Month"], y=fin["monthly_history"]["Revenue"], mode='lines+markers', name='Revenue', line=dict(color='#2563eb', width=2)))
        fig_trend.add_trace(go.Scatter(x=fin["monthly_history"]["Month"], y=fin["monthly_history"]["Expenses"], mode='lines+markers', name='Expenses', line=dict(color='#dc2626', width=2)))
        fig_trend.add_trace(go.Bar(x=fin["monthly_history"]["Month"], y=fin["monthly_history"]["Profit"], name='Net Profit', marker_color='#16a34a', opacity=0.4))
        fig_trend.update_layout(title="Monthly Financial History (Revenue vs Expenses vs Profit)", barmode='group')
        f1.plotly_chart(fig_trend, use_container_width=True)
        
        # Expenses breakdown
        exp_df = pd.DataFrame([
            {"Expense Category": "Staff Salaries", "Amount": total_payroll},
            {"Expense Category": "Raw Materials", "Amount": fin["raw_material_expenses"]},
            {"Expense Category": "Machinery Maintenance", "Amount": fin["machinery_expenses"]},
            {"Expense Category": "Electricity & Utilities", "Amount": fin["utility_costs"]},
            {"Expense Category": "General Overheads", "Amount": fin["other_overhead"]}
        ])
        fig_donut = px.pie(exp_df, names="Expense Category", values="Amount", title="Current Monthly Expenses Breakdown", hole=0.45)
        f2.plotly_chart(fig_donut, use_container_width=True)

    with tab_adjust:
        st.subheader("Edit Financial Parameters")
        with st.form("fin_form"):
            col_a, col_b = st.columns(2)
            new_rev = col_a.number_input("Gross Monthly Revenue (₹)", value=fin["gross_revenue"], step=50000.0)
            new_inv = col_b.number_input("Total Capital Investment (₹)", value=fin["total_investment"], step=100000.0)
            new_mat = col_a.number_input("Raw Material Expenses (₹)", value=fin["raw_material_expenses"], step=20000.0)
            new_mach = col_b.number_input("Machinery Maintenance Budget (₹)", value=fin["machinery_expenses"], step=10000.0)
            new_util = col_a.number_input("Electricity & Utility Costs (₹)", value=fin["utility_costs"], step=5000.0)
            new_over = col_b.number_input("Other Miscellaneous Overhead (₹)", value=fin["other_overhead"], step=5000.0)
            
            if st.form_submit_button("💾 Save Financial Figures"):
                st.session_state.finances.update({
                    "gross_revenue": new_rev, "total_investment": new_inv,
                    "raw_material_expenses": new_mat, "machinery_expenses": new_mach,
                    "utility_costs": new_util, "other_overhead": new_over
                })
                st.success("Financial figures updated successfully!")
                st.rerun()

# ---------------------------------------------------------
# MODULE 3: Machinery & Diagnostics
# ---------------------------------------------------------
elif nav_choice == "⚙️ Machinery Health & Diagnostics":
    st.header("⚙️ Machinery Fleet, Health & Diagnostics")
    
    m_df = st.session_state.machines_df
    total_m = len(m_df)
    oper_m = len(m_df[m_df["Status"] == "Operational"])
    faulty_m = len(m_df[m_df["Status"].isin(["Needs Repair", "Critical Failure"])])
    new_m = len(m_df[m_df["Condition"] == "New"])
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Machinery Units", total_m)
    m2.metric("Operational Units", oper_m)
    m3.metric("Faults / Repairs Needed", faulty_m, delta=f"{faulty_m} machines issue" if faulty_m > 0 else "All Good", delta_color="inverse")
    m4.metric("Brand New Units", f"{new_m} / {total_m}")
    
    st.divider()
    
    tab_list, tab_diag, tab_new_m = st.tabs(["🏭 Fleet Status", "🔧 Quick Diagnostic & Error Solutions", "➕ Register New Machine"])
    
    with tab_list:
        st.subheader("Machine Inventory & Warranty Overview")
        filter_type = st.radio("Show Condition:", ["All Equipment", "New Machines Only", "Old / Refurbished Only"], horizontal=True)
        
        view_df = m_df.copy()
        if filter_type == "New Machines Only":
            view_df = view_df[view_df["Condition"] == "New"]
        elif filter_type == "Old / Refurbished Only":
            view_df = view_df[view_df["Condition"] == "Old/Refurbished"]
            
        view_df["Warranty_Status"] = view_df["Warranty_Expiry"].apply(lambda d: "🟢 Active" if d >= date.today() else "🔴 Expired")
        st.dataframe(view_df, use_container_width=True, hide_index=True)

    with tab_diag:
        st.subheader("🔧 Machine Error Diagnostic Assistant")
        st.markdown("Select a machine and identify the common fault to immediately receive pre-built solutions and update its status.")
        
        with st.form("diagnostic_tool_form"):
            d1, d2 = st.columns(2)
            target_machine = d1.selectbox("Select Machine Experiencing Problem", m_df["Name"].tolist())
            selected_issue = d2.selectbox("Select Observed Problem / Symptom", list(ISSUE_DIAGNOSTICS.keys()))
            
            diag_data = ISSUE_DIAGNOSTICS[selected_issue]
            st.info(f"**Recommended Action & Pre-Built Solution:**\n\n{diag_data['solution']}")
            
            if st.form_submit_button("⚠️ Log Issue & Update Machine Status"):
                idx = m_df[m_df["Name"] == target_machine].index[0]
                st.session_state.machines_df.at[idx, "Status"] = diag_data["severity"]
                st.session_state.machines_df.at[idx, "Recent_Issue"] = selected_issue
                st.warning(f"Status for '{target_machine}' updated to **{diag_data['severity']}** with issue: {selected_issue}")
                st.rerun()
                
        st.divider()
        st.subheader("Machine Utilization Rates")
        fig_u = px.bar(m_df, x="Name", y="Utilization_Pct", color="Status", title="Machinery Utilization (%)", text="Utilization_Pct")
        st.plotly_chart(fig_u, use_container_width=True)

    with tab_new_m:
        st.subheader("Add Equipment to Registry")
        with st.form("add_mach_form", clear_on_submit=True):
            mc1, mc2 = st.columns(2)
            m_title = mc1.text_input("Machine Model / Name *", placeholder="e.g. Hydraulic Cutting Machine 30T")
            m_cat = mc2.selectbox("Category", ["Machining", "Forming", "Cutting", "Packaging", "Quality/Inspection", "Power/Generator"])
            m_cond = mc1.selectbox("Machine Condition", ["New", "Old/Refurbished"])
            m_pdate = mc2.date_input("Purchase / Commission Date", date.today())
            m_life = mc1.number_input("Expected Lifetime (Years)", min_value=1, max_value=30, value=10)
            m_warr = mc2.date_input("Warranty Expiry Date", date.today() + timedelta(days=730))
            m_status = mc1.selectbox("Current Operational Status", ["Operational", "Needs Repair", "Critical Failure"])
            m_serv = mc2.date_input("Next Scheduled Service Date", date.today() + timedelta(days=90))
            
            if st.form_submit_button("✅ Save Machine to Inventory", use_container_width=True):
                if not m_title.strip():
                    st.error("Machine Name is mandatory.")
                else:
                    new_mid = f"MCH-{len(m_df)+1:02d}"
                    new_m_obj = {
                        "Machine_ID": new_mid, "Name": m_title.strip(), "Category": m_cat,
                        "Condition": m_cond, "Purchase_Date": m_pdate, "Life_Expectancy_Yrs": m_life,
                        "Warranty_Expiry": m_warr, "Status": m_status, "Next_Maintenance": m_serv,
                        "Utilization_Pct": 75, "Recent_Issue": "None"
                    }
                    st.session_state.machines_df = pd.concat([st.session_state.machines_df, pd.DataFrame([new_m_obj])], ignore_index=True)
                    st.success(f"Added {m_title} ({new_mid}) to fleet!")
                    st.rerun()

# ---------------------------------------------------------
# MODULE 4: Stock & Inventory Tracker
# ---------------------------------------------------------
elif nav_choice == "📦 Stock & Inventory Tracker":
    st.header("📦 Stock & Warehouse Inventory Tracker")
    
    s_df = st.session_state.stock_df
    total_items = len(s_df)
    low_stock = s_df[s_df["Quantity"] <= s_df["Min_Alert_Level"]]
    stock_value = (s_df["Quantity"] * s_df["Unit_Cost"]).sum()
    
    s1, s2, s3 = st.columns(3)
    s1.metric("Tracked Items", total_items, help="Total distinct items in warehouse")
    s2.metric("Low Stock Alerts", len(low_stock), delta=f"-{len(low_stock)} Low Stock" if len(low_stock)>0 else "Healthy", delta_color="inverse")
    s3.metric("Total Warehouse Value", f"₹{stock_value:,.2f}", help="Quantity multiplied by unit cost")
    
    st.divider()
    
    # Proactive Low Stock Warning
    if not low_stock.empty:
        for _, it in low_stock.iterrows():
            st.error(f"⚠️ **LOW STOCK WARNING:** `{it['Item_Name']}` [Item ID: `{it['Item_ID']}`] has only `{it['Quantity']} {it['Unit']}` left (Minimum Alert Threshold: `{it['Min_Alert_Level']} {it['Unit']}`). Please reorder soon!")
            
    tab_inv, tab_movement, tab_new_item = st.tabs(["📊 Inventory Table", "🔄 Inward / Outward Movement", "➕ Register New Item"])
    
    with tab_inv:
        st.subheader("Current Stock Table")
        st.dataframe(s_df, use_container_width=True, hide_index=True)
        
        fig_st = px.bar(
            s_df, x="Item_Name", y=["Quantity", "Min_Alert_Level"],
            barmode="group", title="Current Stock vs Minimum Alert Level",
            labels={"value": "Quantity Count", "variable": "Metric"}
        )
        st.plotly_chart(fig_st, use_container_width=True)

    with tab_movement:
        st.subheader("Record Inward or Outward Stock Movement")
        with st.form("stock_action_form", clear_on_submit=True):
            st1, st2 = st.columns(2)
            item_choice = st1.selectbox("Select Target Item", s_df["Item_Name"].tolist())
            action_type = st2.selectbox("Movement Type", ["INWARD (Stock Received / Added)", "OUTWARD (Stock Dispatched / Used)"])
            qty_move = st1.number_input("Quantity to Move", min_value=1, value=10)
            notes = st2.text_input("Reason / Reference Note", placeholder="e.g. Vendor Delivery PO-102")
            
            if st.form_submit_button("Record Movement", use_container_width=True):
                item_row = s_df[s_df["Item_Name"] == item_choice].iloc[0]
                idx = s_df[s_df["Item_Name"] == item_choice].index[0]
                
                if "OUTWARD" in action_type and item_row["Quantity"] < qty_move:
                    st.error(f"Cannot dispatch {qty_move} units! Only {item_row['Quantity']} {item_row['Unit']} currently available.")
                else:
                    if "INWARD" in action_type:
                        st.session_state.stock_df.at[idx, "Quantity"] += qty_move
                    else:
                        st.session_state.stock_df.at[idx, "Quantity"] -= qty_move
                        
                    new_txn = {
                        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "Item_ID": item_row["Item_ID"],
                        "Type": action_type,
                        "Quantity": qty_move,
                        "Notes": notes
                    }
                    st.session_state.transactions_df = pd.concat([pd.DataFrame([new_txn]), st.session_state.transactions_df], ignore_index=True)
                    st.success(f"Successfully recorded movement for {item_choice}!")
                    st.rerun()
                    
        st.divider()
        st.subheader("Stock Movement History Log")
        st.dataframe(st.session_state.transactions_df, use_container_width=True, hide_index=True)

    with tab_new_item:
        st.subheader("Register New Inventory Item")
        with st.form("add_item_form", clear_on_submit=True):
            i1, i2 = st.columns(2)
            code = i1.text_input("Item ID / Code *", placeholder="e.g. RAW-COP-01", help="A unique ID for this inventory part")
            name = i2.text_input("Item Name *", placeholder="e.g. Copper Wire 1.5mm")
            cat = i1.selectbox("Category", ["Raw Material", "In-Progress Goods", "Finished Goods"])
            unit = i2.selectbox("Unit of Measure", ["kg", "sq.m", "pcs", "units", "meters", "liters", "boxes"])
            init_qty = i1.number_input("Current Stock Available", min_value=0, value=50)
            alert_lvl = i2.number_input("Minimum Stock Alert Level", min_value=1, value=20, help="Warning will trigger if stock falls below this number")
            cost = i1.number_input("Unit Purchase / Production Cost (₹)", min_value=0.1, value=250.0, step=10.0)
            
            if st.form_submit_button("✅ Add Item to Inventory", use_container_width=True):
                if not code.strip() or not name.strip():
                    st.error("Item ID and Item Name are mandatory fields.")
                else:
                    new_inv_obj = {
                        "Item_ID": code.strip(), "Item_Name": name.strip(), "Category": cat,
                        "Quantity": init_qty, "Unit": unit, "Min_Alert_Level": alert_lvl,
                        "Unit_Cost": cost
                    }
                    st.session_state.stock_df = pd.concat([st.session_state.stock_df, pd.DataFrame([new_inv_obj])], ignore_index=True)
                    st.success(f"Item '{name}' added to inventory!")
                    st.rerun()
                    
import json
from datetime import datetime

st.divider()
st.subheader("📡 RFID & ESP32 Scan Receiver (Wokwi Integration)")

if "scan_log" not in st.session_state:
    st.session_state.scan_log = []

raw_payload = st.text_input(
    "Paste the JSON line from Wokwi Serial Monitor:",
    placeholder='{"mode":"ATTENDANCE","uid":"EMP-001"}'
)

if st.button("🚀 Process Scan", type="primary"):
    try:
        data = json.loads(raw_payload.strip())
        mode = data.get("mode", "").upper()
        uid = data.get("uid", "").strip()
        time_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
        data = json.loads(raw_payload.strip())
        mode = data.get("mode", "").upper()
        uid = data.get("uid", "").strip()
        time_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if mode == "ATTENDANCE":
            if "staff_df" in st.session_state:
                df = st.session_state.staff_df
                df["ID"] = df["ID"].astype(str).str.strip()
                clean_uid = uid.strip()

                matches = df.index[df["ID"].str.upper() == clean_uid.upper()].tolist()

                if matches:
                    idx = matches[0]
                    df.at[idx, "Status"] = "Active"
                    st.session_state.staff_df = df
                    df.to_csv("staff.csv", index=False)
                    msg = f"Staff {clean_uid} marked as Active"
                else:
                    msg = f"ID '{clean_uid}' not found in staff_df"
            else:
                msg = f"Attendance scan logged for {uid} (staff_df not loaded)"
        elif mode == "STOCK":
            msg = f"Stock scan logged for {uid}"

        elif mode == "DISPATCH":
            msg = f"Order {uid} marked as Dispatched"

        else:
            msg = f"Unknown mode: {mode}"

        st.session_state.scan_log.insert(0, {
            "Time": time_now,
            "Mode": mode,
            "UID": uid,
            "Result": msg
        })
        st.success(f"✅ {msg}")

    except json.JSONDecodeError:
        st.error('Invalid JSON. Example: {"mode":"ATTENDANCE","uid":"EMP-001"}')

if st.session_state.scan_log:
    st.dataframe(st.session_state.scan_log, use_container_width=True, hide_index=True)
st.divider()
st.subheader("📦 Stock Scan Receiver (Wokwi)")

stock_payload = st.text_input(
    "Paste Stock JSON from Wokwi:",
    placeholder='{"mode":"STOCK","uid":"RAW-ST-01"}',
    key="stock_json_input"
)

if st.button("Update Stock", key="stock_scan_btn"):
    try:
        data = json.loads(stock_payload.strip())
        uid = data.get("uid", "").strip()
        time_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if not uid:
            st.warning("UID is empty.")
        else:
            # Logs the scan safely without crashing if stock_df/stock.csv doesn't match yet
            st.session_state.setdefault("scan_log", []).insert(0, {
                "Time": time_now,
                "Mode": "STOCK",
                "UID": uid,
                "Result": f"Stock scan recorded for {uid}"
            })
            st.success(f"✅ Stock scan recorded for {uid}")
    except Exception as e:
        st.error(f"Error: {e}")    
st.divider()
st.subheader("🚚 Order Dispatch Scan Receiver (Wokwi)")

dispatch_payload = st.text_input(
    "Paste Dispatch JSON from Wokwi:",
    placeholder='{"mode":"DISPATCH","uid":"ORD-501"}',
    key="dispatch_json_input"
)

if st.button("Process Dispatch", key="dispatch_scan_btn"):
    try:
        data = json.loads(dispatch_payload.strip())
        uid = data.get("uid", "").strip()
        time_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if not uid:
            st.warning("UID is empty.")
        else:
            st.session_state.setdefault("scan_log", []).insert(0, {
                "Time": time_now,
                "Mode": "DISPATCH",
                "UID": uid,
                "Result": f"Order {uid} marked as Dispatched"
            })
            st.success(f"✅ Order {uid} marked as Dispatched")
    except Exception as e:
        st.error(f"Error: {e}")        
