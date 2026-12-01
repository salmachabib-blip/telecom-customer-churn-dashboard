
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Telecom Customer Churn",
    page_icon="📊",
    layout="wide"
)

# ==========================================
# 2. SOFT MODERN PURPLE THEME
# ==========================================

PURPLE = "#7651A8"
DARK_PURPLE = "#56347F"
LIGHT_PURPLE = "#B49ACF"
COLORS = ["#56347F", "#7651A8", "#9A7BC4", "#B49ACF", "#DCCFEB"]

st.markdown("""
<style>
.stApp {
    background-color: #F8F6FB;
    color: #342B40;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
}

section[data-testid="stSidebar"] {
    background-color: #EEE8F6;
    border-right: 1px solid #E4D9F0;
}

h1, h2, h3 {
    color: #56347F !important;
}

div[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #E9E1F1;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 4px 14px rgba(86,52,127,0.08);
}

div[data-testid="stMetricLabel"] {
    color: #82768F;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    color: #56347F;
    font-weight: 800;
}

div[data-testid="stPlotlyChart"] {
    background-color: white;
    border-radius: 15px;
    border: 1px solid #ECE5F3;
    padding: 10px;
}

hr {
    border-color: #E8E0F0;
}
/* Purple selected filters */
.stMultiSelect [data-baseweb="tag"] {
    background-color: #6B3F8C !important;
    color: white !important;
    border: 1px solid #6B3F8C !important;
}

/* Purple slider */
.stSlider [data-baseweb="slider"] div[role="slider"] {
    background-color: #6B3F8C !important;
    border-color: #6B3F8C !important;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. LOAD CLEANED DATASET
# ==========================================

@st.cache_data
def load_data():

    folder = Path(__file__).resolve().parent

    files = [
        folder / "cleaned_telecom_customers.csv",
        folder / "cleaned_telecom_customers-Copy1.csv"
    ]

    csv_file = next((f for f in files if f.exists()), None)

    if csv_file is None:
        raise FileNotFoundError(
            "Please place cleaned_telecom_customers.csv "
            "in the same folder as app.py."
        )

    df = pd.read_csv(csv_file)
    df.columns = df.columns.str.strip()

    # Standardize column names
    aliases = {
        c.lower().replace(" ", "").replace("_", ""): c
        for c in df.columns
    }

    expected = [
        "customerID", "gender", "SeniorCitizen",
        "Partner", "Dependents", "tenure",
        "PhoneService", "MultipleLines",
        "InternetService", "OnlineSecurity",
        "OnlineBackup", "DeviceProtection",
        "TechSupport", "StreamingTV",
        "StreamingMovies", "Contract",
        "PaperlessBilling", "PaymentMethod",
        "MonthlyCharges", "TotalCharges", "Churn"
    ]

    rename = {}

    for name in expected:
        key = name.lower().replace(" ", "").replace("_", "")
        if key in aliases:
            rename[aliases[key]] = name

    df = df.rename(columns=rename)

    required = [
        "Churn", "MonthlyCharges", "tenure",
        "Contract", "InternetService", "gender"
    ]

    missing = [c for c in required if c not in df.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df["Churn"] = df["Churn"].astype(str).str.strip()
    df["MonthlyCharges"] = pd.to_numeric(
        df["MonthlyCharges"], errors="coerce"
    )
    df["tenure"] = pd.to_numeric(
        df["tenure"], errors="coerce"
    )

    if "TotalCharges" in df.columns:
        df["TotalCharges"] = pd.to_numeric(
            df["TotalCharges"], errors="coerce"
        )

    df = df.dropna(
        subset=["Churn", "MonthlyCharges", "tenure"]
    )

    return df


try:
    data = load_data()
except Exception as error:
    st.error(f"Dataset loading error: {error}")
    st.stop()


# ==========================================
# 4. ANALYSIS FUNCTIONS
# ==========================================

def calculate_churn(df, column):

    result = df.groupby(column, dropna=False).agg(
        total_clients=("Churn", "size"),
        churned_clients=(
            "Churn",
            lambda x: x.eq("Yes").sum()
        )
    ).reset_index()

    result["churn_rate"] = (
        result["churned_clients"] /
        result["total_clients"] * 100
    ).round(2)

    return result


def style_chart(fig):

    fig.update_layout(
        template="plotly_white",
        colorway=COLORS,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(
            family="Arial",
            color="#342B40",
            size=12
        ),
        title_font=dict(
            color=DARK_PURPLE,
            size=17
        ),
        margin=dict(l=25, r=25, t=55, b=35),
        height=370
    )

    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#EEE9F4")

    return fig


def show_churn_bar(df, category, title):

    fig = px.bar(
        df,
        x=category,
        y="churn_rate",
        text="churn_rate",
        title=title,
        color="churn_rate",
        color_continuous_scale=[
            "#DCCFEB", "#9A7BC4", "#56347F"
        ]
    )

    fig.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside",
        cliponaxis=False
    )

    fig.update_layout(coloraxis_showscale=False)
    fig.update_yaxes(
        title="Churn Rate (%)",
        rangemode="tozero"
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )


# ==========================================
# 5. SIDEBAR FILTERS
# ==========================================

st.sidebar.title("Dashboard Filters")
st.sidebar.caption("Explore customer segments")

filtered = data.copy()

for column in ["Contract", "InternetService", "gender"]:

    options = sorted(
        filtered[column].dropna().unique().tolist()
    )

    selected = st.sidebar.multiselect(
        column,
        options,
        default=options
    )

    if selected:
        filtered = filtered[
            filtered[column].isin(selected)
        ]

tenure_range = st.sidebar.slider(
    "Customer Tenure (Months)",
    min_value=int(data["tenure"].min()),
    max_value=int(data["tenure"].max()),
    value=(
        int(data["tenure"].min()),
        int(data["tenure"].max())
    )
)

filtered = filtered[
    filtered["tenure"].between(
        tenure_range[0],
        tenure_range[1]
    )
]

if filtered.empty:
    st.warning("No customers found with these filters.")
    st.stop()


# ==========================================
# 6. DASHBOARD HEADER
# ==========================================

st.title("📊 Telecom Customer Churn Dashboard")

st.markdown(
    "Customer Retention & Churn Analysis"
)

st.caption(
    "Business Intelligence | Customer Analytics"
)

st.divider()


# ==========================================
# 7. KPI CARDS
# ==========================================

total_clients = len(filtered)

churned_clients = (
    filtered["Churn"].eq("Yes").sum()
)

churn_percentage = (
    churned_clients / total_clients * 100
)

average_charges = filtered["MonthlyCharges"].mean()

k1, k2, k3, k4 = st.columns(4)

k1.metric("Total Customers", f"{total_clients:,}")
k2.metric("Churned Customers", f"{churned_clients:,}")
k3.metric("Churn Rate", f"{churn_percentage:.2f}%")
k4.metric("Average Monthly Charges", f"${average_charges:.2f}")

st.divider()


# ==========================================
# 8. CHURN DISTRIBUTION
# ==========================================

st.subheader("Customer Churn Analysis")

col1, col2 = st.columns(2)

with col1:

    churn_distribution = (
        filtered["Churn"]
        .value_counts()
        .reset_index()
    )

    churn_distribution.columns = [
        "Churn", "Customers"
    ]

    fig = px.pie(
        churn_distribution,
        names="Churn",
        values="Customers",
        hole=0.58,
        title="Customer Churn Distribution",
        color="Churn",
        color_discrete_map={
            "No": LIGHT_PURPLE,
            "Yes": DARK_PURPLE
        }
    )

    fig.update_traces(textinfo="percent")

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

with col2:

    contract_result = calculate_churn(
        filtered, "Contract"
    )

    show_churn_bar(
        contract_result,
        "Contract",
        "Churn Rate by Contract"
    )


# ==========================================
# 9. TENURE ANALYSIS
# ==========================================

st.subheader("Customer Tenure Analysis")

tenure_data = filtered.copy()

tenure_data["Customer Group"] = pd.cut(
    tenure_data["tenure"],
    bins=[-1, 12, 48, float("inf")],
    labels=[
        "New customers",
        "Medium-term customers",
        "Long-term customers"
    ]
)

tenure_result = calculate_churn(
    tenure_data, "Customer Group"
)

show_churn_bar(
    tenure_result,
    "Customer Group",
    "Churn Rate by Customer Tenure"
)


# ==========================================
# 10. MONTHLY CHARGES ANALYSIS
# ==========================================

st.subheader("Monthly Charges Analysis")

charges_data = filtered.copy()

charges_data["Charges Group"] = pd.cut(
    charges_data["MonthlyCharges"],
    bins=[
        -float("inf"),
        35,
        70,
        float("inf")
    ],
    labels=[
        "Low charges",
        "Medium charges",
        "High charges"
    ],
    right=False
)

charges_result = calculate_churn(
    charges_data, "Charges Group"
)

show_churn_bar(
    charges_result,
    "Charges Group",
    "Churn Rate by Monthly Charges"
)


# ==========================================
# 11. CUSTOMER SERVICES ANALYSIS
# ==========================================

st.subheader("Customer Services Analysis")

service_columns = [
    "PhoneService",
    "MultipleLines",
    "InternetService",
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies"
]

available_services = [
    c for c in service_columns
    if c in filtered.columns
]

if available_services:

    selected_service = st.selectbox(
        "Select a service",
        available_services
    )

    service_result = calculate_churn(
        filtered, selected_service
    )

    show_churn_bar(
        service_result,
        selected_service,
        f"Churn Rate by {selected_service}"
    )


# ==========================================
# 12. PAYMENT METHOD ANALYSIS
# ==========================================

if "PaymentMethod" in filtered.columns:

    st.subheader("Payment Method Analysis")

    payment_result = calculate_churn(
        filtered, "PaymentMethod"
    )

    show_churn_bar(
        payment_result,
        "PaymentMethod",
        "Churn Rate by Payment Method"
    )


# ==========================================
# 13. FAMILY AND CUSTOMER ANALYSIS
# ==========================================

if (
    "Partner" in filtered.columns
    and "Dependents" in filtered.columns
):

    st.subheader("Partner and Dependents Analysis")

    family = filtered.groupby(
        ["Partner", "Dependents"],
        dropna=False
    ).agg(
        total_clients=("Churn", "size"),
        churned_clients=(
            "Churn",
            lambda x: x.eq("Yes").sum()
        )
    ).reset_index()

    family["churn_rate"] = (
        family["churned_clients"] /
        family["total_clients"] * 100
    ).round(2)

    family["Customer Segment"] = (
        "Partner: " + family["Partner"].astype(str)
        + " | Dependents: "
        + family["Dependents"].astype(str)
    )

    show_churn_bar(
        family,
        "Customer Segment",
        "Churn by Family Status"
    )


# ==========================================
# 14. ADDITIONAL SQL ANALYSIS
# ==========================================

st.subheader("Additional Customer Analysis")

analysis_columns = [
    "TechSupport",
    "OnlineSecurity",
    "PaperlessBilling",
    "Partner",
    "Dependents",
    "OnlineBackup",
    "DeviceProtection",
    "MultipleLines"
]

available_analysis = [
    c for c in analysis_columns
    if c in filtered.columns
]

if available_analysis:

    selected_analysis = st.selectbox(
        "Choose an attribute",
        available_analysis
    )

    analysis_result = calculate_churn(
        filtered, selected_analysis
    )

    analysis_result = analysis_result.rename(
        columns={
            selected_analysis: "Category",
            "total_clients": "Total Clients",
            "churned_clients": "Churned Clients",
            "churn_rate": "Churn Rate (%)"
        }
    )

    st.dataframe(
        analysis_result,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 15. CUSTOMER DATA TABLE
# ==========================================

st.subheader("Customer Data")

with st.expander("View Customer Data"):

    st.caption(
        f"{len(filtered):,} customers displayed"
    )

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 16. FOOTER
# ==========================================

st.divider()

st.caption(
    "Telecom Customer Churn Analysis | "
    "Python | SQL | Streamlit | Plotly"
)
