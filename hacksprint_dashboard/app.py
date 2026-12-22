import streamlit as st
import pandas as pd
import json
import os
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

st.markdown("""
<style>
    /* Clean page spacing */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2.5rem;
    }

    /* Modern elevated KPI Metric Cards */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #2563EB;
        border-radius: 10px;
        padding: 16px 20px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 14px rgba(15, 23, 42, 0.08);
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.85rem;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.75rem;
        font-weight: 700;
        color: #0F172A;
    }

    /* Pill-style Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #E2E8F0;
        padding: 5px;
        border-radius: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 8px 18px;
        border-radius: 7px;
        font-weight: 600;
        color: #475569;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FFFFFF !important;
        color: #2563EB !important;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }

    /* Rounded Buttons with subtle hover */
    .stButton > button, .stFormSubmitButton > button {
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 1.2rem;
        transition: all 0.2s ease;
    }
    .stButton > button:hover, .stFormSubmitButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 10px rgba(37, 99, 235, 0.2);
    }

    /* Crisp Table & Form Containers */
    div[data-testid="stForm"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
    }
    div[data-testid="stDataFrame"] {
        border-radius: 10px;
        overflow: hidden;
        border: 1px solid #E2E8F0;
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
# Persistent Data Helper Functions
# ---------------------------------------------------------
DATA_DIR = "app_data"
os.makedirs(DATA_DIR, exist_ok=True)

def save_all_data():
    st.session_state.staff_df.to_csv(os.path.join(DATA_DIR, "staff.csv"), index=False)
    st.session_state.tasks_df.to_csv(os.path.join(DATA_DIR, "tasks.csv"), index=False)
    st.session_state.machines_df.to_csv(os.path.join(DATA_DIR, "machines.csv"), index=False)
    st.session_state.stock_df.to_csv(os.path.join(DATA_DIR, "stock.csv"), index=False)
    st.session_state.transactions_df.to_csv(os.path.join(DATA_DIR, "transactions.csv"), index=False)
    
    with open(os.path.join(DATA_DIR, "payroll.json"), "w") as f:
        json.dump(st.session_state.payroll_adjustments, f)
        
    fin_to_save = dict(st.session_state.finances)
    fin_to_save["monthly_history"] = fin_to_save["monthly_history"].to_dict(orient="records")
    with open(os.path.join(DATA_DIR, "finances.json"), "w") as f:
        json.dump(fin_to_save, f)

def init_session_state():
    # Staff Roster
    staff_path = os.path.join(DATA_DIR, "staff.csv")
    if "staff_df" not in st.session_state:
        if os.path.exists(staff_path):
            st.session_state.staff_df = pd.read_csv(staff_path)
        else:
            st.session_state.staff_df = pd.DataFrame([
                {"ID": "EMP-001", "Name": "Arun Prakash", "Role": "Packaging Boxes Assembly", "Department": "Assembly", "Contact": "+91-9874563265", "Base_Pay": 25000.00, "Stock_Units": 120, "Status": "Active"},
                {"ID": "EMP-002", "Name": "Divya Bharathi", "Role": "Quality Check & Dispatch", "Department": "Quality Assurance", "Contact": "+91-4569871236", "Base_Pay": 32000.00, "Stock_Units": 45, "Status": "Active"},
                {"ID": "EMP-003", "Name": "Vigneshwaran", "Role": "Raw Material Procurement", "Department": "Logistics", "Contact": "+91-4563218976", "Base_Pay": 28000.00, "Stock_Units": 300, "Status": "Active"},
                {"ID": "EMP-004", "Name": "Rohith", "Role": "Inventory Stock Audit", "Department": "Logistics", "Contact": "+91-5698741235", "Base_Pay": 22000.00, "Stock_Units": 85, "Status": "Active"},
                {"ID": "EMP-005", "Name": "Karthik Raja", "Role": "Machine Maintenance", "Department": "Maintenance", "Contact": "+91-7896541596", "Base_Pay": 30000.00, "Stock_Units": 15, "Status": "Active"},
                {"ID": "EMP-006", "Name": "Anitha Devi", "Role": "Client Order Processing", "Department": "Operations", "Contact": "+914569823569-", "Base_Pay": 26000.00, "Stock_Units": 210, "Status": "Active"},
                {"ID": "EMP-007", "Name": "Senthil Nathan", "Role": "Warehouse Loading", "Department": "Logistics", "Contact": "+91-1598745638", "Base_Pay": 18500.00, "Stock_Units": 500, "Status": "Active"},
                {"ID": "EMP-008", "Name": "Pratibha", "Role": "GST Billing & Accounts", "Department": "Accounts", "Contact": "+91-2589631479", "Base_Pay": 35000.00, "Stock_Units": 0, "Status": "Active"},
                {"ID": "EMP-009", "Name": "Tejashwini", "Role": "Supplier Coordination", "Department": "Logistics", "Contact": "+91-9874563219", "Base_Pay": 27500.00, "Stock_Units": 150, "Status": "Active"},
                {"ID": "EMP-010", "Name": "Anushkumar", "Role": "Labeling & Barcoding", "Department": "Assembly", "Contact": "+91-5649871239", "Base_Pay": 19000.00, "Stock_Units": 420, "Status": "Active"},
                {"ID": "EMP-011", "Name": "Suresh Babu", "Role": "Local Delivery Logistics", "Department": "Logistics", "Contact": "+91-5656489245", "Base_Pay": 21000.00, "Stock_Units": 60, "Status": "Active"},
                {"ID": "EMP-012", "Name": "Kavitha Krishnan", "Role": "Vendor Payment Tracking", "Department": "Accounts", "Contact": "+91-9632862652", "Base_Pay": 31000.00, "Stock_Units": 0, "Status": "Active"},
                {"ID": "EMP-013", "Name": "Manoj Kumar", "Role": "Fabric Cutting & Stitching", "Department": "Manufacturing", "Contact": "+91-8552412655", "Base_Pay": 23500.00, "Stock_Units": 180, "Status": "Active"},
                {"ID": "EMP-014", "Name": "Deepa Sundaram", "Role": "Customer Support & Follow-up", "Department": "Operations", "Contact": "+91-6524624295", "Base_Pay": 24000.00, "Stock_Units": 95, "Status": "Active"},
                {"ID": "EMP-015", "Name": "Ponsaravanaguru", "Role": "Cold Storage Monitoring", "Department": "Maintenance", "Contact": "+91-8524856325", "Base_Pay": 26500.00, "Stock_Units": 40, "Status": "Active"},
                {"ID": "EMP-016", "Name": "Nandhini", "Role": "E-commerce Listing Update", "Department": "Operations", "Contact": "+91-9654126556", "Base_Pay": 25500.00, "Stock_Units": 110, "Status": "Active"},
                {"ID": "EMP-017", "Name": "Balaji", "Role": "Scrap & Waste Management", "Department": "Maintenance", "Contact": "+91-3651513215", "Base_Pay": 17500.00, "Stock_Units": 25, "Status": "Active"},
                {"ID": "EMP-018", "Name": "Ruban", "Role": "Sample Kit Preparation", "Department": "Assembly", "Contact": "+91-7851456225", "Base_Pay": 20500.00, "Stock_Units": 75, "Status": "Active"},
                {"ID": "EMP-019", "Name": "Gokulnath", "Role": "Bulk Order Dispatch", "Department": "Quality Assurance", "Contact": "+91-8654722156", "Base_Pay": 29000.00, "Stock_Units": 12, "Status": "Active"},
                {"ID": "EMP-020", "Name": "Swathi", "Role": "Safety & Compliance Check", "Department": "Quality Assurance", "Contact": "+91-6811255656", "Base_Pay": 33000.00, "Stock_Units": 5, "Status": "Active"},
            ])
    # Tasks
    tasks_path = os.path.join(DATA_DIR, "tasks.csv")
    if "tasks_df" not in st.session_state:
        if os.path.exists(tasks_path):
            st.session_state.tasks_df = pd.read_csv(tasks_path)
        else:
            st.session_state.tasks_df = pd.DataFrame([
                {"Task_ID": "TSK-101", "Task_Name": "CNC Batch Calibration", "Assigned_To": "Rohan Gupta", "Department": "Assembly", "Priority": "High", "Deadline": "2026-09-05", "Station": "CNC Milling 4-Axis", "Status": "In Progress"},
                {"Task_ID": "TSK-102", "Task_Name": "Batch Quality Clearance", "Assigned_To": "Priya Nair", "Department": "Quality Assurance", "Priority": "Urgent", "Deadline": "2026-09-02", "Station": "Inspection Unit A", "Status": "Pending"},
                {"Task_ID": "TSK-103", "Task_Name": "Hydraulic Oil Replacement", "Assigned_To": "Aarav Sharma", "Department": "Manufacturing", "Priority": "Medium", "Deadline": "2026-09-10", "Station": "Hydraulic Press 50T", "Status": "Completed"}
            ])

    # Payroll Adjustments
    payroll_path = os.path.join(DATA_DIR, "payroll.json")
    if "payroll_adjustments" not in st.session_state:
        if os.path.exists(payroll_path):
            with open(payroll_path, "r") as f:
                st.session_state.payroll_adjustments = json.load(f)
        else:
            st.session_state.payroll_adjustments = {
                "EMP-001": {"Bonus": 1500.00, "Deductions": 0.0},
                "EMP-002": {"Bonus": 2500.00, "Deductions": 0.0},
                "EMP-003": {"Bonus": 0.00, "Deductions": 0.0},
                "EMP-004": {"Bonus": 1000.00, "Deductions": 0.0},
                "EMP-005": {"Bonus": 2000.00, "Deductions": 0.0},
                "EMP-006": {"Bonus": 1800.00, "Deductions": 0.0},
                "EMP-007": {"Bonus": 500.00, "Deductions": 0.0},
                "EMP-008": {"Bonus": 3000.00, "Deductions": 0.0},
                "EMP-009": {"Bonus": 1200.00, "Deductions": 0.0},
                "EMP-010": {"Bonus": 800.00, "Deductions": 0.0},
                "EMP-011": {"Bonus": 1000.00, "Deductions": 0.0},
                "EMP-012": {"Bonus": 2200.00, "Deductions": 0.0},
                "EMP-013": {"Bonus": 1500.00, "Deductions": 0.0},
                "EMP-014": {"Bonus": 0.00, "Deductions": 0.0},
                "EMP-015": {"Bonus": 1750.00, "Deductions": 0.0},
                "EMP-016": {"Bonus": 1250.00, "Deductions": 0.0},
                "EMP-017": {"Bonus": 500.00, "Deductions": 0.0},
                "EMP-018": {"Bonus": 900.00, "Deductions": 0.0},
                "EMP-019": {"Bonus": 2100.00, "Deductions": 0.0},
                "EMP-020": {"Bonus": 2800.00, "Deductions": 0.0},
            }

    # Finances
    finances_path = os.path.join(DATA_DIR, "finances.json")
    if "finances" not in st.session_state:
        if os.path.exists(finances_path):
            with open(finances_path, "r") as f:
                loaded_fin = json.load(f)
                loaded_fin["monthly_history"] = pd.DataFrame(loaded_fin["monthly_history"])
                st.session_state.finances = loaded_fin
        else:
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

    # Machinery
    mach_path = os.path.join(DATA_DIR, "machines.csv")
    if "machines_df" not in st.session_state:
        if os.path.exists(mach_path):
            st.session_state.machines_df = pd.read_csv(mach_path)
        else:
            st.session_state.machines_df = pd.DataFrame([
                {"Machine_ID": "MCH-01", "Name": "CNC Milling 4-Axis", "Category": "Machining", "Condition": "New", "Purchase_Date": "2025-04-15", "Life_Expectancy_Yrs": 10, "Warranty_Expiry": "2027-04-15", "Status": "Operational", "Next_Maintenance": "2026-11-10", "Utilization_Pct": 88, "Recent_Issue": "None"},
                {"Machine_ID": "MCH-02", "Name": "Hydraulic Press 50T", "Category": "Forming", "Condition": "Old/Refurbished", "Purchase_Date": "2020-02-10", "Life_Expectancy_Yrs": 12, "Warranty_Expiry": "2023-02-10", "Status": "Needs Repair", "Next_Maintenance": "2026-09-01", "Utilization_Pct": 42, "Recent_Issue": "Hydraulic Pressure Loss"},
                {"Machine_ID": "MCH-03", "Name": "Laser Cutter 2KW", "Category": "Cutting", "Condition": "New", "Purchase_Date": "2024-08-20", "Life_Expectancy_Yrs": 8, "Warranty_Expiry": "2026-08-20", "Status": "Critical Failure", "Next_Maintenance": "2026-08-30", "Utilization_Pct": 15, "Recent_Issue": "Motor Overheating / Burnout Risk"},
                {"Machine_ID": "MCH-04", "Name": "Packaging Machine Auto", "Category": "Packaging", "Condition": "New", "Purchase_Date": "2025-01-10", "Life_Expectancy_Yrs": 6, "Warranty_Expiry": "2028-01-10", "Status": "Operational", "Next_Maintenance": "2026-12-15", "Utilization_Pct": 76, "Recent_Issue": "None"}
            ])

    # Stock
    stock_path = os.path.join(DATA_DIR, "stock.csv")
    if "stock_df" not in st.session_state:
        if os.path.exists(stock_path):
            st.session_state.stock_df = pd.read_csv(stock_path)
        else:
            st.session_state.stock_df = pd.DataFrame([
                {"Item_ID": "RAW-ST-01", "Item_Name": "Stainless Steel Rods 20mm", "Category": "Raw Material", "Quantity": 240, "Unit": "kg", "Min_Alert_Level": 300, "Unit_Cost": 450.0},
                {"Item_ID": "RAW-AL-02", "Item_Name": "Aluminum Sheet 2mm", "Category": "Raw Material", "Quantity": 650, "Unit": "sq.m", "Min_Alert_Level": 200, "Unit_Cost": 820.0},
                {"Item_ID": "WIP-GR-05", "Item_Name": "Pre-Machined Flanges", "Category": "In-Progress Goods", "Quantity": 110, "Unit": "pcs", "Min_Alert_Level": 150, "Unit_Cost": 1200.0},
                {"Item_ID": "FGD-VL-99", "Item_Name": "Precision Ball Valve 2in", "Category": "Finished Goods", "Quantity": 45, "Unit": "units", "Min_Alert_Level": 50, "Unit_Cost": 3500.0}
            ])

    # Transactions
    txn_path = os.path.join(DATA_DIR, "transactions.csv")
    if "transactions_df" not in st.session_state:
        if os.path.exists(txn_path):
            st.session_state.transactions_df = pd.read_csv(txn_path)
        else:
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
                    save_all_data()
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
            
            assigned_tasks = st.session_state.tasks_df[st.session_state.tasks_df["Assigned_To"] == selected_name]
            if not assigned_tasks.empty:
                st.warning(f"⚠️ **Notice:** This employee currently has **{len(assigned_tasks)} task(s)** assigned. Deleting them will automatically reassign those tasks to 'Unassigned'.")
            
            confirm_delete = st.checkbox(f"I confirm that I want to remove '{selected_name}' ({selected_emp_id}) from company records.")
            
            if st.button("🗑️ Permanently Delete Employee", type="primary"):
                if confirm_delete:
                    st.session_state.staff_df = st.session_state.staff_df[st.session_state.staff_df["ID"] != selected_emp_id].reset_index(drop=True)
                    st.session_state.payroll_adjustments.pop(selected_emp_id, None)
                    st.session_state.tasks_df.loc[st.session_state.tasks_df["Assigned_To"] == selected_name, "Assigned_To"] = "Unassigned"
                    save_all_data()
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
                        "Department": t_dept, "Priority": t_prio, "Deadline": str(t_date),
                        "Station": t_machine, "Status": t_stat
                    }
                    st.session_state.tasks_df = pd.concat([st.session_state.tasks_df, pd.DataFrame([new_t])], ignore_index=True)
                    save_all_data()
                    st.success(f"Task {new_task_id} assigned to {t_staff}!")
                    st.rerun()
                    
        st.divider()
        st.subheader("Active Tasks Ledger")
        st.dataframe(st.session_state.tasks_df, use_container_width=True, hide_index=True)

    with tab_charts:
        st.subheader("Workload & Operations Distribution")
        c_ch1, c_ch2 = st.columns(2)
        
        with c_ch1:
            st.markdown("**Tasks Allocated Per Worker**")
            task_grp = st.session_state.tasks_df.groupby("Assigned_To").size()
            st.bar_chart(task_grp)
            
        with c_ch2:
            st.markdown("**Task Distribution by Priority**")
            prio_grp = st.session_state.tasks_df.groupby("Priority").size()
            st.bar_chart(prio_grp)

# ---------------------------------------------------------
# MODULE 2: Financials & Salary Roll-up
# ---------------------------------------------------------
elif nav_choice == "💰 Financials & Salary Roll-up":
    st.header("💰 Company Finances & Monthly Salary Disbursal")
    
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
                    
                    new_b = a2.number_input("Bonus / Overtime Amount (₹)", value=float(cur_b), step=500.0)
                    new_d = a3.number_input("Deductions / Advance (₹)", value=float(cur_d), step=500.0)
                    
                    if st.form_submit_button("Update Salary Calculation"):
                        st.session_state.payroll_adjustments[emp_id] = {"Bonus": new_b, "Deductions": new_d}
                        save_all_data()
                        st.success(f"Salary updated for {sel_emp}!")
                        st.rerun()

    with tab_analytics:
        f1, f2 = st.columns(2)
        
        with f1:
            st.markdown("**Monthly Revenue vs Expenses vs Profit**")
            chart_hist = fin["monthly_history"].set_index("Month")[["Revenue", "Expenses", "Profit"]]
            st.line_chart(chart_hist)
        
        with f2:
            st.markdown("**Monthly Expenses Breakdown**")
            exp_df = pd.DataFrame({
                "Category": ["Staff Salaries", "Raw Materials", "Machinery Maintenance", "Electricity & Utilities", "General Overheads"],
                "Amount (₹)": [total_payroll, fin["raw_material_expenses"], fin["machinery_expenses"], fin["utility_costs"], fin["other_overhead"]]
            }).set_index("Category")
            st.bar_chart(exp_df)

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
                save_all_data()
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
            
        view_df["Warranty_Status"] = view_df["Warranty_Expiry"].apply(lambda d: "🟢 Active" if str(d) >= str(date.today()) else "🔴 Expired")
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
                save_all_data()
                st.warning(f"Status for '{target_machine}' updated to **{diag_data['severity']}** with issue: {selected_issue}")
                st.rerun()
                
        st.divider()
        st.subheader("Machine Utilization Rates (%)")
        util_chart_df = m_df.set_index("Name")[["Utilization_Pct"]]
        st.bar_chart(util_chart_df)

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
                        "Condition": m_cond, "Purchase_Date": str(m_pdate), "Life_Expectancy_Yrs": m_life,
                        "Warranty_Expiry": str(m_warr), "Status": m_status, "Next_Maintenance": str(m_serv),
                        "Utilization_Pct": 75, "Recent_Issue": "None"
                    }
                    st.session_state.machines_df = pd.concat([st.session_state.machines_df, pd.DataFrame([new_m_obj])], ignore_index=True)
                    save_all_data()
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
    
    if not low_stock.empty:
        for _, it in low_stock.iterrows():
            st.error(f"⚠️ **LOW STOCK WARNING:** `{it['Item_Name']}` [Item ID: `{it['Item_ID']}`] has only `{it['Quantity']} {it['Unit']}` left (Minimum Alert Threshold: `{it['Min_Alert_Level']} {it['Unit']}`). Please reorder soon!")
            
    tab_inv, tab_movement, tab_new_item = st.tabs(["📊 Inventory Table", "🔄 Inward / Outward Movement", "➕ Register New Item"])
    
    with tab_inv:
        st.subheader("Current Stock Table")
        st.dataframe(s_df, use_container_width=True, hide_index=True)
        
        st.markdown("**Stock vs. Minimum Alert Level**")
        stock_chart_df = s_df.set_index("Item_Name")[["Quantity", "Min_Alert_Level"]]
        st.bar_chart(stock_chart_df)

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
                    save_all_data()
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
                    save_all_data()
                    st.success(f"Item '{name}' added to inventory!")
                    st.rerun()
