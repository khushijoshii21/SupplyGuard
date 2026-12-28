import streamlit as st
import pandas as pd
from databricks import sql

# ============================================================
# SUPPLYGUARD — SUPPLY CHAIN DISRUPTION INTELLIGENCE
# ============================================================

st.set_page_config(
    page_title="SupplyGuard | Supply Chain Intelligence",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------- THEME ----------------------------

st.markdown(
    """
    <style>
    :root {
        --sg-bg: #0b1220;
        --sg-panel: #121d2e;
        --sg-panel-2: #172438;
        --sg-border: #26364d;
        --sg-text: #e8eef7;
        --sg-muted: #9aabc1;
        --sg-accent: #35c6b0;
        --sg-blue: #55a8ff;
    }

    .stApp {
        background:
            radial-gradient(ellipse at 15% 0%, rgba(30, 91, 111, .20), transparent 38%),
            var(--sg-bg);
        color: var(--sg-text);
    }

    [data-testid="stHeader"] {
        background: rgba(11, 18, 32, .88);
    }

    [data-testid="stSidebar"] {
        background: #0e1929;
        border-right: 1px solid var(--sg-border);
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: var(--sg-text);
    }

    h1, h2, h3 {
        color: var(--sg-text);
        letter-spacing: -0.02em;
    }

    p, label, [data-testid="stCaptionContainer"] {
        color: var(--sg-muted);
    }

    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #17263a, #111c2c);
        border: 1px solid var(--sg-border);
        border-radius: 14px;
        padding: 17px 18px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, .14);
    }

    [data-testid="stMetricLabel"] {
        color: #aebed2;
        font-size: .88rem;
    }

    [data-testid="stMetricValue"] {
        color: var(--sg-accent);
        font-weight: 700;
    }

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        border: 1px solid var(--sg-border);
        border-radius: 12px;
        overflow: hidden;
    }

    div[data-testid="stAlert"] {
        border-radius: 10px;
    }

    .sg-eyebrow {
        color: var(--sg-accent);
        text-transform: uppercase;
        letter-spacing: .14em;
        font-size: .72rem;
        font-weight: 700;
        margin-bottom: .25rem;
    }

    .sg-subtitle {
        color: var(--sg-muted);
        font-size: 1rem;
        margin-top: -.45rem;
    }

    .sg-footer {
        color: #8193aa;
        text-align: center;
        font-size: .82rem;
        padding: 1rem 0 .4rem 0;
    }

    div.stButton > button {
        border-radius: 9px;
        border: 1px solid var(--sg-border);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------- DATABRICKS ---------------------------

@st.cache_resource
def get_connection():
    config = st.secrets["databricks"]
    return sql.connect(
        server_hostname=config["server_hostname"],
        http_path=config["http_path"],
        access_token=config["access_token"],
    )


def run_query(query: str) -> pd.DataFrame:
    """Run a SQL query and return its result as a DataFrame."""
    connection = get_connection()
    with connection.cursor() as cursor:
        cursor.execute(query)
        if cursor.description is None:
            return pd.DataFrame()
        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()
    return pd.DataFrame(rows, columns=columns)


def show_table(data: pd.DataFrame, height: int = 420):
    """Display a consistent, readable table."""
    if data.empty:
        st.info("No records are available for this view.")
        return
    st.dataframe(
        data,
        use_container_width=True,
        hide_index=True,
        height=height,
    )


def format_inr(value) -> str:
    try:
        return f"₹{float(value or 0):,.0f}"
    except (TypeError, ValueError):
        return "₹0"


def section_heading(eyebrow: str, heading: str, description: str = ""):
    st.markdown(f'<div class="sg-eyebrow">{eyebrow}</div>', unsafe_allow_html=True)
    st.header(heading)
    if description:
        st.markdown(
            f'<div class="sg-subtitle">{description}</div>',
            unsafe_allow_html=True,
        )


# ------------------------- SIDEBAR --------------------------

st.sidebar.markdown("## 📦 SupplyGuard")
st.sidebar.caption("SUPPLY CHAIN DISRUPTION INTELLIGENCE")
st.sidebar.divider()

pages = [
    "Executive Overview",
    "Supplier Risk",
    "Product Risk",
    "Financial Impact",
    "Live Shipment Monitoring",
    "Disruption Alerts",
    "Alternative Suppliers",
]

page = st.sidebar.radio("NAVIGATION", pages, label_visibility="visible")

st.sidebar.divider()
st.sidebar.markdown("**Technology stack**")
st.sidebar.caption("Databricks · Apache Kafka · PySpark · Delta Lake · Streamlit")
st.sidebar.caption("SupplyGuard | BDA Capstone Project")

# -------------------------- HEADER --------------------------

st.markdown('<div class="sg-eyebrow">SUPPLY CHAIN INTELLIGENCE PLATFORM</div>', unsafe_allow_html=True)
st.title("📦 SupplyGuard")
st.markdown(
    '<div class="sg-subtitle">Early warning intelligence for supplier risk, '
    'shipment disruption, inventory exposure and financial impact.</div>',
    unsafe_allow_html=True,
)
st.write("")

# -------------------- CONNECTION STATUS ---------------------

try:
    run_query("SELECT 1 AS connection_status")
    st.success("Connected to Databricks successfully.")
except Exception as exc:
    st.error("Unable to connect to Databricks. Check the Streamlit app secrets and SQL Warehouse status.")
    with st.expander("Technical details"):
        st.exception(exc)
    st.stop()

# ============================================================
# PAGE 1 — EXECUTIVE OVERVIEW
# ============================================================

if page == "Executive Overview":
    section_heading(
        "COMMAND CENTER",
        "Executive Overview",
        "A consolidated view of purchase orders, delivery performance, supplier risk and financial exposure.",
    )

    try:
        kpi_data = run_query(
            """
            SELECT
                COUNT(*) AS total_orders,
                SUM(CASE WHEN shipment_status IN ('DELAYED', 'LATE')
                         THEN 1 ELSE 0 END) AS delayed_orders,
                SUM(order_value) AS total_order_value,
                SUM(delayed_order_value) AS delayed_order_value
            FROM workspace.supplyguard_gold.financial_impact
            """
        )

        supplier_data = run_query(
            """
            SELECT
                COUNT(*) AS total_suppliers,
                SUM(CASE WHEN supplier_risk_level = 'HIGH'
                         THEN 1 ELSE 0 END) AS high_risk_suppliers
            FROM workspace.supplyguard_gold.supplier_risk
            """
        )

        total_orders = int(kpi_data.iloc[0]["total_orders"] or 0)
        delayed_orders = int(kpi_data.iloc[0]["delayed_orders"] or 0)
        total_value = float(kpi_data.iloc[0]["total_order_value"] or 0)
        delayed_value = float(kpi_data.iloc[0]["delayed_order_value"] or 0)
        total_suppliers = int(supplier_data.iloc[0]["total_suppliers"] or 0)
        high_risk_suppliers = int(supplier_data.iloc[0]["high_risk_suppliers"] or 0)
        delay_rate = delayed_orders / total_orders * 100 if total_orders else 0

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Purchase Orders", f"{total_orders:,}")
        c2.metric("Delayed Orders", f"{delayed_orders:,}")
        c3.metric("Delay Rate", f"{delay_rate:.2f}%")
        c4.metric("Suppliers Monitored", f"{total_suppliers:,}")

        st.caption(
            "Delay rate = delayed orders ÷ total purchase orders. "
            "This is calculated from the financial_impact table."
        )

        st.divider()
        left, right = st.columns(2)

        with left:
            st.subheader("Shipment Status")
            status_data = run_query(
                """
                SELECT shipment_status, COUNT(*) AS order_count
                FROM workspace.supplyguard_gold.financial_impact
                GROUP BY shipment_status
                ORDER BY order_count DESC
                """
            )
            if not status_data.empty:
                st.bar_chart(status_data.set_index("shipment_status"))

        with right:
            st.subheader("Supplier Risk Distribution")
            risk_data = run_query(
                """
                SELECT supplier_risk_level, COUNT(*) AS supplier_count
                FROM workspace.supplyguard_gold.supplier_risk
                GROUP BY supplier_risk_level
                ORDER BY supplier_count DESC
                """
            )
            if not risk_data.empty:
                st.bar_chart(risk_data.set_index("supplier_risk_level"))

        st.divider()
        st.subheader("Financial Exposure")
        f1, f2, f3 = st.columns(3)
        f1.metric("Total Order Value", format_inr(total_value))
        f2.metric("Delayed Order Value", format_inr(delayed_value))
        f3.metric("High-Risk Suppliers", f"{high_risk_suppliers:,}")

        st.caption(
            "Delayed order value represents the value associated with delayed orders "
            "(exposure), not confirmed realized financial loss. Values are based on the project dataset."
        )

    except Exception as exc:
        st.error(f"Unable to load executive overview: {exc}")


# ============================================================
# PAGE 2 — SUPPLIER RISK
# ============================================================

elif page == "Supplier Risk":
    section_heading(
        "SUPPLIER INTELLIGENCE",
        "Supplier Risk Analysis",
        "Review supplier reliability, delivery performance and calculated risk levels.",
    )

    try:
        data = run_query(
            """
            SELECT *
            FROM workspace.supplyguard_gold.supplier_risk
            ORDER BY supplier_risk_score DESC
            """
        )

        if not data.empty:
            c1, c2 = st.columns(2)
            c1.metric("Suppliers Monitored", f"{len(data):,}")
            high_count = int((data["supplier_risk_level"] == "HIGH").sum())
            c2.metric("High-Risk Suppliers", f"{high_count:,}")

            st.divider()
            st.subheader("Supplier Risk Distribution")
            risk_counts = (
                data["supplier_risk_level"]
                .value_counts()
                .rename_axis("Risk Level")
                .reset_index(name="Supplier Count")
            )
            st.bar_chart(risk_counts.set_index("Risk Level"))

            st.subheader("Supplier Details")
            show_table(data)
        else:
            st.info("No supplier risk records are available.")

    except Exception as exc:
        st.error(f"Unable to load supplier data: {exc}")


# ============================================================
# PAGE 3 — PRODUCT RISK
# ============================================================

elif page == "Product Risk":
    section_heading(
        "INVENTORY INTELLIGENCE",
        "Product Risk Analysis",
        "Identify products that may be exposed to stock shortages or inventory risk.",
    )

    try:
        data = run_query(
            """
            SELECT *
            FROM workspace.supplyguard_gold.product_risk
            ORDER BY shortage_gap_days DESC
            """
        )

        if not data.empty:
            c1, c2 = st.columns(2)
            c1.metric("Products Monitored", f"{len(data):,}")
            high_critical = int(
                data["product_risk_level"].isin(["HIGH", "CRITICAL"]).sum()
            )
            c2.metric("High / Critical Risk Products", f"{high_critical:,}")

            st.divider()
            st.subheader("Product Risk Distribution")
            risk_counts = (
                data["product_risk_level"]
                .value_counts()
                .rename_axis("Risk Level")
                .reset_index(name="Product Count")
            )
            st.bar_chart(risk_counts.set_index("Risk Level"))

            st.subheader("Product Details")
            show_table(data)
        else:
            st.info("No product risk records are available.")

    except Exception as exc:
        st.error(f"Unable to load product data: {exc}")


# ============================================================
# PAGE 4 — FINANCIAL IMPACT
# ============================================================

elif page == "Financial Impact":
    section_heading(
        "FINANCIAL INTELLIGENCE",
        "Financial Impact Analysis",
        "Understand order value and the financial exposure associated with delayed shipments.",
    )

    try:
        data = run_query(
            """
            SELECT
                po_id, supplier_id, product_id, shipment_id,
                shipment_status, shipment_delay_days,
                order_value, delayed_order_value,
                overall_risk_level, alert_priority
            FROM workspace.supplyguard_gold.financial_impact
            """
        )

        if not data.empty:
            total_value = pd.to_numeric(data["order_value"], errors="coerce").fillna(0).sum()
            delayed_value = (
                pd.to_numeric(data["delayed_order_value"], errors="coerce")
                .fillna(0)
                .sum()
            )
            delayed_count = int(data["shipment_status"].isin(["DELAYED", "LATE"]).sum())

            c1, c2, c3 = st.columns(3)
            c1.metric("Total Order Value", format_inr(total_value))
            c2.metric("Delayed Order Value", format_inr(delayed_value))
            c3.metric("Delayed Orders", f"{delayed_count:,}")

            st.divider()
            st.subheader("Order Value by Shipment Status")
            chart_data = (
                data.groupby("shipment_status", dropna=False)
                .agg(
                    Total_Order_Value=("order_value", "sum"),
                    Delayed_Order_Value=("delayed_order_value", "sum"),
                )
                .fillna(0)
            )
            st.bar_chart(chart_data)

            st.caption(
                "The chart separates total order value from delayed order value. "
                "Delayed order value is exposure, not confirmed loss."
            )
            st.subheader("Financial Impact Details")
            show_table(data)

        else:
            st.info("No financial impact records are available.")

    except Exception as exc:
        st.error(f"Unable to load financial data: {exc}")


# ============================================================
# PAGE 5 — LIVE SHIPMENT MONITORING
# ============================================================

elif page == "Live Shipment Monitoring":
    section_heading(
        "KAFKA EVENT STREAM",
        "🚚 Live Shipment Monitoring",
        "Shipment events ingested through Apache Kafka and processed into the Silver layer.",
    )

    st.info(
        "This section refreshes automatically every 60 seconds while it is open. "
        "It reads the latest records available in the Silver table."
    )

    @st.fragment(run_every="60s")
    def live_shipment_panel():
        try:
            data = run_query(
                """
                SELECT
                    kafka_key, event_id, shipment_id, po_id,
                    status, location, delay_reason,
                    event_timestamp, silver_processed_at
                FROM workspace.supplyguard_silver.kafka_shipment_events_live
                ORDER BY event_timestamp DESC
                LIMIT 500
                """
            )

            if not data.empty:
                latest_event = pd.to_datetime(
                    data["event_timestamp"], errors="coerce"
                ).max()
                c1, c2, c3 = st.columns(3)
                c1.metric("Events Loaded", f"{len(data):,}", help="Maximum 500 latest records are displayed.")
                c2.metric("Unique Shipments in View", f"{data['shipment_id'].nunique():,}")
                c3.metric(
                    "Latest Event Time",
                    latest_event.strftime("%d %b %Y, %H:%M:%S") if pd.notna(latest_event) else "Unavailable",
                )

                st.caption(
                    "The event count is the number of rows fetched (maximum 500), "
                    "not the lifetime total of Kafka events."
                )
                st.subheader("Latest Shipment Events")
                show_table(data, height=390)

                st.subheader("Shipment Status Distribution")
                status_data = (
                    data["status"]
                    .fillna("UNKNOWN")
                    .value_counts()
                    .rename_axis("Status")
                    .reset_index(name="Event Count")
                )
                st.bar_chart(status_data.set_index("Status"))
            else:
                st.info("No shipment events are currently available in the Silver table.")

        except Exception as exc:
            st.error(f"Unable to load live shipment events: {exc}")

    live_shipment_panel()


# ============================================================
# PAGE 6 — DISRUPTION ALERTS
# ============================================================

elif page == "Disruption Alerts":
    section_heading(
        "EARLY WARNING SYSTEM",
        "⚠️ Disruption Alerts",
        "Prioritized purchase-order alerts based on supplier, product, inventory and shipment risk.",
    )

    try:
        data = run_query(
            """
            SELECT *
            FROM workspace.supplyguard_gold.disruption_alerts
            ORDER BY
                CASE disruption_severity
                    WHEN 'CRITICAL' THEN 1
                    WHEN 'HIGH' THEN 2
                    WHEN 'MEDIUM' THEN 3
                    WHEN 'LOW' THEN 4
                    ELSE 5
                END,
                expected_delivery_date
            """
        )

        if not data.empty:
            c1, c2, c3 = st.columns(3)
            c1.metric("Total Alert Records", f"{len(data):,}")
            c2.metric(
                "Critical Alerts",
                f"{int((data['disruption_severity'] == 'CRITICAL').sum()):,}",
            )
            c3.metric(
                "High / Critical Alerts",
                f"{int(data['disruption_severity'].isin(['HIGH', 'CRITICAL']).sum()):,}",
            )

            st.divider()
            st.subheader("Alert Severity Distribution")
            severity_data = (
                data["disruption_severity"]
                .fillna("UNKNOWN")
                .value_counts()
                .rename_axis("Severity")
                .reset_index(name="Alert Count")
            )
            st.bar_chart(severity_data.set_index("Severity"))

            st.subheader("Alert Details")
            show_table(data)
        else:
            st.info("No disruption alerts are currently available.")

    except Exception as exc:
        st.error(f"Unable to load disruption alerts: {exc}")


# ============================================================
# PAGE 7 — ALTERNATIVE SUPPLIERS
# ============================================================

elif page == "Alternative Suppliers":
    section_heading(
        "SUPPLY CONTINUITY",
        "🔄 Alternative Supplier Recommendations",
        "Explore historical supplier alternatives for purchase orders that may need a sourcing backup.",
    )

    try:
        data = run_query(
            """
            SELECT *
            FROM workspace.supplyguard_gold.alternative_supplier_recommendations
            ORDER BY recommendation_rank ASC, po_id
            """
        )

        if not data.empty:
            c1, c2, c3 = st.columns(3)
            c1.metric("Recommendation Records", f"{len(data):,}")
            c2.metric("Purchase Orders Covered", f"{data['po_id'].nunique():,}")
            c3.metric(
                "Alternative Suppliers Listed",
                f"{data['alternative_supplier_id'].nunique():,}",
            )

            st.caption(
                "Counts refer to recommendation records, distinct purchase orders "
                "and distinct alternative supplier IDs respectively."
            )
            st.divider()
            st.subheader("Recommendations")
            show_table(data)
        else:
            st.info("No alternative supplier recommendations are available.")

        st.caption(
            "Recommendations are based on historical project data. "
            "They do not confirm current supplier capacity or availability."
        )

    except Exception as exc:
        st.error(f"Unable to load alternative supplier data: {exc}")


# --------------------------- FOOTER -------------------------

st.divider()
st.markdown(
    """
    <div class="sg-footer">
        <strong>SupplyGuard</strong> · Supply Chain Disruption Early Warning System<br>
        Data powered by Databricks SQL Warehouse, Apache Kafka, PySpark and Delta Lake.
    </div>
    """,
    unsafe_allow_html=True,
)
