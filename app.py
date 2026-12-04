
import streamlit as st
import pandas as pd
import plotly.express as px

from database import (
    initialize_database,
    add_transaction,
    get_all_transactions,
    delete_transaction
)

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💵",
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_database()

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
    .stApp {
        background-color: #F7F8FC;
    }

    [data-testid="stSidebar"] {
        background-color: #17243A;
    }

    [data-testid="stSidebar"] * {
        color: white;
    }

    .main-title {
        font-size: 32px;
        font-weight: 750;
        color: #17243A;
        margin-bottom: 5px;
    }

    .sub-title {
        color: #778196;
        font-size: 14px;
        margin-bottom: 25px;
    }

    .metric-card {
        background: white;
        padding: 22px;
        border-radius: 14px;
        border: 1px solid #E8EBF2;
        box-shadow: 0 3px 12px rgba(0,0,0,0.03);
    }

    .metric-label {
        color: #778196;
        font-size: 14px;
        margin-bottom: 12px;
    }

    .metric-value {
        font-size: 27px;
        font-weight: 700;
        color: #17243A;
    }

    .metric-icon {
        font-size: 24px;
        margin-bottom: 12px;
    }

    .section-title {
        font-size: 21px;
        font-weight: 700;
        color: #17243A;
        margin-top: 15px;
    }

    div.stButton > button {
        border-radius: 9px;
        font-weight: 600;
    }

    div[data-testid="stForm"] {
        background: white;
        padding: 22px;
        border-radius: 14px;
        border: 1px solid #E8EBF2;
    }

    div[data-testid="stDataFrame"] {
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- DATA ----------------

records = get_all_transactions()

columns = [
    "ID", "Type", "Amount",
    "Category", "Description", "Date"
]

df = pd.DataFrame(records, columns=columns)

if not df.empty:
    df["Date"] = pd.to_datetime(df["Date"])

    total_income = df.loc[
        df["Type"] == "Income", "Amount"
    ].sum()

    total_expense = df.loc[
        df["Type"] == "Expense", "Amount"
    ].sum()

else:
    total_income = 0
    total_expense = 0

balance = total_income - total_expense


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("# 💵 Smart Finance")

    st.caption("PERSONAL FINANCE MANAGER")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "🏠 Overview",
            "➕ Add Transaction",
            "📋 Transactions"
        ],
        label_visibility="visible"
    )

    st.divider()

    st.markdown("### Financial Summary")

    st.metric("Total Income", f"৳ {total_income:,.2f}")
    st.metric("Total Expense", f"৳ {total_expense:,.2f}")
    st.metric("Balance", f"৳ {balance:,.2f}")

    st.divider()

    st.caption("Built with Python & Streamlit")


# ---------------- HEADER ----------------

st.markdown(
    '<div class="main-title">Smart Expense Tracker</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">Track your money. Understand your spending. Manage your future.</div>',
    unsafe_allow_html=True
)


# ---------------- METRIC CARDS ----------------

def metric_card(icon, label, value):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">{icon}</div>
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


def show_metrics():

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card(
            "💵",
            "TOTAL INCOME",
            f"৳ {total_income:,.2f}"
        )

    with c2:
        metric_card(
            "💳",
            "TOTAL EXPENSE",
            f"৳ {total_expense:,.2f}"
        )

    with c3:
        metric_card(
            "💰",
            "AVAILABLE BALANCE",
            f"৳ {balance:,.2f}"
        )


# ---------------- OVERVIEW PAGE ----------------

if page == "🏠 Overview":

    show_metrics()

    st.markdown(
        '<div class="section-title">Financial Analytics</div>',
        unsafe_allow_html=True
    )

    if not df.empty:

        col1, col2 = st.columns(2)

        with col1:

            expenses = df[df["Type"] == "Expense"]

            if not expenses.empty:

                category_data = (
                    expenses.groupby("Category")["Amount"]
                    .sum()
                    .reset_index()
                )

                fig = px.pie(
                    category_data,
                    names="Category",
                    values="Amount",
                    hole=0.55,
                    title="Expense Distribution"
                )

                fig.update_layout(
                    paper_bgcolor="white",
                    plot_bgcolor="white",
                    margin=dict(t=50, b=20, l=10, r=10)
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.info("No expense records available.")

        with col2:

            summary = pd.DataFrame({
                "Type": ["Income", "Expense"],
                "Amount": [total_income, total_expense]
            })

            fig = px.bar(
                summary,
                x="Type",
                y="Amount",
                color="Type",
                text_auto=".2s",
                title="Income vs Expense",
                color_discrete_map={
                    "Income": "#2563EB",
                    "Expense": "#F59E0B"
                }
            )

            fig.update_layout(
                paper_bgcolor="white",
                plot_bgcolor="white",
                showlegend=False,
                margin=dict(t=50, b=20, l=10, r=10)
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.markdown(
            '<div class="section-title">Recent Transactions</div>',
            unsafe_allow_html=True
        )

        recent = df.sort_values(
            "Date", ascending=False
        ).head(5).copy()

        recent["Date"] = recent["Date"].dt.strftime("%Y-%m-%d")

        st.dataframe(
            recent,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No transactions yet. Add your first transaction to see analytics."
        )


# ---------------- ADD TRANSACTION PAGE ----------------

elif page == "➕ Add Transaction":

    st.markdown(
        '<div class="section-title">Add New Transaction</div>',
        unsafe_allow_html=True
    )

    st.write("Enter your income or expense details below.")

    with st.form("transaction_form"):

        col1, col2 = st.columns(2)

        with col1:

            transaction_type = st.selectbox(
                "Transaction Type",
                ["Income", "Expense"]
            )

            amount = st.number_input(
                "Amount (BDT)",
                min_value=0.01,
                value=100.0,
                step=100.0
            )

            if transaction_type == "Income":
                categories = [
                    "Salary",
                    "Business",
                    "Freelancing",
                    "Investment",
                    "Other"
                ]
            else:
                categories = [
                    "Food",
                    "Shopping",
                    "Transport",
                    "Education",
                    "Bills",
                    "Health",
                    "Entertainment",
                    "Other"
                ]

            category = st.selectbox(
                "Category",
                categories
            )

        with col2:

            description = st.text_input(
                "Description",
                placeholder="What was this transaction for?"
            )

            transaction_date = st.date_input(
                "Transaction Date"
            )

        submitted = st.form_submit_button(
            "Save Transaction",
            use_container_width=True
        )

        if submitted:

            add_transaction(
                transaction_type,
                amount,
                category,
                description,
                transaction_date.isoformat()
            )

            st.success("Transaction saved successfully!")
            st.rerun()


# ---------------- TRANSACTION HISTORY PAGE ----------------

elif page == "📋 Transactions":

    st.markdown(
        '<div class="section-title">Transaction History</div>',
        unsafe_allow_html=True
    )

    if not df.empty:

        search = st.text_input(
            "Search by category or description"
        )

        filtered_df = df.copy()

        if search:
            filtered_df = filtered_df[
                filtered_df["Category"].str.contains(
                    search, case=False, na=False
                ) |
                filtered_df["Description"].str.contains(
                    search, case=False, na=False
                )
            ]

        type_filter = st.selectbox(
            "Filter by Type",
            ["All", "Income", "Expense"]
        )

        if type_filter != "All":
            filtered_df = filtered_df[
                filtered_df["Type"] == type_filter
            ]

        display_df = filtered_df.sort_values(
            "Date", ascending=False
        ).copy()

        display_df["Date"] = display_df["Date"].dt.strftime(
            "%Y-%m-%d"
        )

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

        csv = filtered_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "⬇️ Download CSV Report",
            data=csv,
            file_name="expense_report.csv",
            mime="text/csv"
        )

        st.divider()

        st.markdown("### Delete Transaction")

        transaction_ids = df["ID"].tolist()

        selected_id = st.selectbox(
            "Select Transaction ID",
            transaction_ids
        )

        if st.button(
            "🗑️ Delete Selected Transaction",
            type="secondary"
        ):

            delete_transaction(int(selected_id))

            st.success("Transaction deleted successfully!")
            st.rerun()

    else:
        st.info("No transactions available yet.")


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Smart Expense Tracker | Python • Streamlit • SQLite • Pandas"
)
