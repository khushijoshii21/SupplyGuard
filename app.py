import os
from datetime import datetime, timezone

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from databricks import sql

# ---------------------------------------------------------------------
# SupplyGuard | Supply Chain Disruption Intelligence
# ---------------------------------------------------------------------
st.set_page_config(
    page_title="SupplyGuard | Supply Chain Intelligence",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Theme and layout
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

    :root {
      --navy: #101b2d;
      --navy-2: #17263b;
      --ink: #182536;
      --muted: #718096;
      --canvas: #f1f4f8;
      --panel: #ffffff;
      --line: #e3eaf2;
      --blue: #377dff;
      --teal: #16b8a6;
      --shadow: 0 7px 22px rgba(22, 40, 66, .055);
    }

    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp {
      background: radial-gradient(ellipse at 88% 0%, rgba(55,125,255,.055), transparent 34%),
                  linear-gradient(180deg, #f5f7fa 0%, var(--canvas) 100%);
      color: var(--ink);
    }
    [data-testid="stHeader"] { background: rgba(241,244,248,.92); }
    [data-testid="stSidebar"] {
      background: linear-gradient(180deg, #101b2d 0%, #17263b 100%);
      border-right: 1px solid rgba(255,255,255,.08);
    }
    [data-testid="stSidebar"] * { color: #e8eef7 !important; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #aebdd0 !important; }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: #9fb0c5 !important; }
    [data-testid="stSidebar"] div[role="radiogroup"] { gap: 3px; }
    [data-testid="stSidebar"] div[role="radiogroup"] label {
      padding: 8px 10px; border-radius: 9px; transition: background .15s ease;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] label:hover { background: rgba(255,255,255,.08); }
    [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
      background: rgba(55,125,255,.19); border-left: 3px solid #58a0ff;
    }
    .sg-brand { font-size: 23px; font-weight: 800; letter-spacing: -.6px; color: #fff; }
    .sg-tag { color: #9fb1c8; font-size: 10px; letter-spacing: 1.55px; text-transform: uppercase; margin-top: -3px; }
    .sg-page-head {
      display:flex; align-items:center; justify-content:space-between; gap:18px;
      background:linear-gradient(110deg, #ffffff 0%, #f8fbff 100%);
      border:1px solid var(--line); border-radius:16px; padding:18px 21px;
      margin:2px 0 19px 0; box-shadow:var(--shadow);
    }
    .sg-page-title { font-size:27px; line-height:1.15; font-weight:800; color:#17263b; margin:3px 0 4px 0; letter-spacing:-.65px; }
    .sg-subtitle { color:#718096; font-size:13px; margin:0; line-height:1.55; }
    .sg-eyebrow { color:#377dff; font-size:10px; font-weight:800; letter-spacing:1.55px; text-transform:uppercase; }
    .sg-head-meta {
      flex:0 0 auto; display:flex; align-items:center; gap:8px; color:#5c6d82;
      background:#eef4ff; border:1px solid #dce8fb; border-radius:30px;
      padding:8px 11px; font-size:9px; font-weight:800; letter-spacing:.8px;
    }
    .sg-head-dot { width:7px; height:7px; border-radius:50%; background:#16b8a6; display:inline-block; box-shadow:0 0 0 3px rgba(22,184,166,.12); }
    .sg-card {
      background:#fff; border:1px solid #e3eaf2; border-radius:14px;
      padding:17px 18px; box-shadow:var(--shadow); min-height:112px;
      transition:transform .15s ease, box-shadow .15s ease;
    }
    .sg-card:hover { transform:translateY(-1px); box-shadow:0 10px 25px rgba(22,40,66,.08); }
    .sg-kpi-label { color:#718096; font-size:11px; font-weight:700; letter-spacing:.45px; margin-bottom:9px; }
    .sg-kpi-value { color:#17263b; font-size:25px; font-weight:800; letter-spacing:-.7px; line-height:1.2; overflow-wrap:anywhere; }
    .sg-kpi-note { color:#8a98a9; font-size:10px; margin-top:6px; line-height:1.35; }
    .sg-section { color:#17263b; font-size:15px; font-weight:800; letter-spacing:-.15px; margin:5px 0 10px 0; }
    .sg-pill { display:inline-block; padding:5px 10px; border-radius:20px; font-size:10px; font-weight:700; background:#eaf2ff; color:#2866d8; border:1px solid #dce8fb; }
    div[data-testid="stMetric"] {
      background:#fff; border:1px solid #e3eaf2; border-radius:14px;
      padding:14px 16px; box-shadow:var(--shadow);
    }
    div[data-testid="stMetricLabel"] { color:#718096; font-weight:600; }
    div[data-testid="stMetricValue"] { color:#17263b; font-weight:800; }
    .block-container { padding-top:1.25rem; padding-bottom:2rem; max-width:1680px; }
    div[data-testid="stPlotlyChart"] {
      background:#fff; border:1px solid #e5ebf2; border-radius:14px;
      padding:5px 5px 1px 5px; box-shadow:0 4px 15px rgba(22,40,66,.035);
    }
    div[data-testid="stDataFrame"] { border:1px solid #e3eaf2; border-radius:12px; overflow:hidden; background:#fff; }
    div[data-testid="stVerticalBlockBorderWrapper"] { border-radius:14px; border-color:#e3eaf2; }
    [data-testid="stTextInput"] input, [data-testid="stSelectbox"] div[data-baseweb="select"],
    [data-testid="stMultiSelect"] div[data-baseweb="select"] { border-radius:9px; }
    .stButton button, .stDownloadButton button {
      border-radius:9px; border:1px solid #d9e3ef; font-weight:700;
      transition:all .15s ease;
    }
    .stButton button:hover, .stDownloadButton button:hover {
      border-color:#377dff; color:#2866d8; box-shadow:0 4px 12px rgba(55,125,255,.12);
    }
    [data-testid="stCaptionContainer"] { color:#7b899a; }
    @media (max-width: 760px) {
      .sg-page-head { align-items:flex-start; flex-direction:column; padding:15px; }
      .sg-page-title { font-size:23px; }
      .sg-card { min-height:100px; padding:14px; }
      .sg-kpi-value { font-size:22px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Databricks connection settings are configured in Streamlit Cloud > App settings > Secrets.
def get_connection():
    cfg = st.secrets.get("databricks", {})
    hostname = cfg.get("server_hostname") or os.getenv("DATABRICKS_SERVER_HOSTNAME")
    http_path = cfg.get("http_path") or os.getenv("DATABRICKS_HTTP_PATH")
    token = cfg.get("access_token") or os.getenv("DATABRICKS_TOKEN")
    if not all([hostname, http_path, token]):
        raise RuntimeError(
            "Databricks credentials are missing. Add server_hostname, http_path, "
            "and access_token under [databricks] in Streamlit secrets."
        )
    return sql.connect(
        server_hostname=hostname,
        http_path=http_path,
        access_token=token,
    )

@st.cache_data(ttl=45, show_spinner=False)
def run_query(query: str) -> pd.DataFrame:
    """Run a query using a fresh Databricks SQL session.

    Connections are deliberately not cached: cached SQL sessions can expire
    and cause Invalid SessionHandle errors in Streamlit Cloud.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall() if cur.description else []
            cols = [c[0] for c in cur.description] if cur.description else []
        return pd.DataFrame(rows, columns=cols)
    finally:
        conn.close()

def safe_query(query: str, label: str = "data") -> pd.DataFrame:
    try:
        return run_query(query)
    except Exception as exc:
        st.error(f"Could not load {label}.")
        with st.expander("Technical details"):
            st.code(str(exc))
        return pd.DataFrame()

def money(value):
    try:
        return f"₹{float(value):,.0f}"
    except (TypeError, ValueError):
        return "—"

def number(value):
    try:
        return f"{float(value):,.0f}"
    except (TypeError, ValueError):
        return "—"

def pct(value):
    try:
        return f"{float(value):.1f}%"
    except (TypeError, ValueError):
        return "—"

def page_heading(title, subtitle, eyebrow="SUPPLY CHAIN INTELLIGENCE"):
    """Render a consistent page header across all seven dashboard sections."""
    st.markdown(
        f'<div class="sg-page-head">'
        f'<div><div class="sg-eyebrow">{eyebrow}</div>'
        f'<div class="sg-page-title">{title}</div>'
        f'<div class="sg-subtitle">{subtitle}</div></div>'
        f'<div class="sg-head-meta"><span class="sg-head-dot"></span>SUPPLYGUARD ANALYTICS</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

def kpi(label, value, note="", accent="#377dff"):
    st.markdown(
        f"""
        <div class="sg-card">
          <div style="display:flex;align-items:center;gap:7px">
            <span style="width:7px;height:7px;border-radius:50%;background:{accent};display:inline-block"></span>
            <div class="sg-kpi-label">{label}</div>
          </div>
          <div class="sg-kpi-value">{value}</div>
          <div class="sg-kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

def section(title, right_note=None):
    if right_note:
        left, right = st.columns([4, 1])
        with left:
            st.markdown(f'<div class="sg-section">{title}</div>', unsafe_allow_html=True)
        with right:
            st.caption(right_note)
    else:
        st.markdown(f'<div class="sg-section">{title}</div>', unsafe_allow_html=True)

def chart_layout(fig, height=310):
    """Apply one readable visual system to every Plotly chart."""
    fig.update_layout(
        height=height,
        margin=dict(l=14, r=14, t=42, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", color="#526174", size=11),
        title=dict(font=dict(size=14, color="#17263b", family="DM Sans, sans-serif"), x=0.025, xanchor="left"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=10, color="#526174")),
        hoverlabel=dict(bgcolor="#17263b", bordercolor="#17263b", font=dict(color="#ffffff", family="DM Sans, sans-serif", size=11)),
        xaxis=dict(showgrid=False, zeroline=False, linecolor="#e7edf4", tickfont=dict(color="#64748b", size=10), title_font=dict(color="#64748b", size=10)),
        yaxis=dict(showgrid=True, gridcolor="#edf1f6", zeroline=False, tickfont=dict(color="#64748b", size=10), title_font=dict(color="#64748b", size=10)),
    )
    return fig

def empty_state(message):
    st.info(message)

# Sidebar
with st.sidebar:
    st.markdown('<div class="sg-brand">📦 SupplyGuard</div>', unsafe_allow_html=True)
    st.markdown('<div class="sg-tag">Disruption intelligence platform</div>', unsafe_allow_html=True)
    st.markdown("---")
    page = st.radio(
        "NAVIGATION",
        [
            "Executive Overview",
            "Supplier Risk",
            "Product Risk",
            "Financial Impact",
            "Live Shipment Monitoring",
            "Disruption Alerts",
            "Alternative Suppliers",
        ],
        label_visibility="visible",
    )
    st.markdown("---")
    st.markdown("**PLATFORM STATUS**")
    st.markdown('<span class="sg-pill">Databricks connected on demand</span>', unsafe_allow_html=True)
    st.caption("Powered by PySpark · Delta Lake · Apache Kafka · Streamlit")
    st.caption("SupplyGuard • BDA Capstone")

# ---------------------------------------------------------------------
# Executive Overview
# ---------------------------------------------------------------------
if page == "Executive Overview":
    page_heading("Executive Overview", "A decision-ready view of orders, delivery performance and supply-chain exposure.")
    base = safe_query("""
        SELECT
          COUNT(*) AS total_orders,
          SUM(CASE WHEN shipment_status IN ('DELAYED','LATE') OR shipment_delay_days > 0 THEN 1 ELSE 0 END) AS delayed_orders,
          SUM(order_value) AS total_order_value,
          SUM(CASE WHEN shipment_status IN ('DELAYED','LATE') OR shipment_delay_days > 0 THEN order_value ELSE 0 END) AS delayed_order_value
        FROM workspace.supplyguard_gold.financial_impact
    """, "executive metrics")
    suppliers = safe_query("""
        SELECT COUNT(*) AS supplier_count,
               SUM(CASE WHEN UPPER(supplier_risk_level) IN ('HIGH','CRITICAL') THEN 1 ELSE 0 END) AS high_risk_suppliers
        FROM workspace.supplyguard_gold.supplier_risk
    """, "supplier metrics")
    if not base.empty:
        r = base.iloc[0]
        total = r.get("total_orders", 0) or 0
        delayed = r.get("delayed_orders", 0) or 0
        delay_rate = (float(delayed) / float(total) * 100) if total else 0
        s = suppliers.iloc[0] if not suppliers.empty else {}
        cols = st.columns(5)
        items = [
            ("PURCHASE ORDERS", number(total), "Orders monitored", "#377dff"),
            ("DELAYED ORDERS", number(delayed), "Orders with delay exposure", "#e58a32"),
            ("DELAY RATE", pct(delay_rate), "Delayed orders / total orders", "#e0a12e"),
            ("SUPPLIERS", number(s.get("supplier_count", 0)), "Suppliers monitored", "#16b8a6"),
            ("HIGH-RISK SUPPLIERS", number(s.get("high_risk_suppliers", 0)), "High or critical risk", "#e15c69"),
        ]
        for col, item in zip(cols, items):
            with col:
                kpi(*item)
        st.write("")
        c1, c2 = st.columns([1.12, 1])
        with c1:
            section("Order delivery performance")
            status = safe_query("""
                SELECT COALESCE(shipment_status,'UNKNOWN') AS shipment_status, COUNT(*) AS orders
                FROM workspace.supplyguard_gold.financial_impact
                GROUP BY COALESCE(shipment_status,'UNKNOWN')
                ORDER BY orders DESC
            """, "delivery status")
            if not status.empty:
                fig = px.pie(status, names="shipment_status", values="orders", hole=.66,
                             color_discrete_sequence=["#377dff","#16b8a6","#f0ad4e","#e15c69","#8795a8"])
                fig.update_traces(textposition="outside", textinfo="percent+label")
                fig.update_layout(showlegend=False, title="Shipment status mix")
                st.plotly_chart(chart_layout(fig, 330), use_container_width=True)
            else:
                empty_state("No delivery-status data is available.")
        with c2:
            section("Supplier risk profile")
            risk = safe_query("""
                SELECT COALESCE(supplier_risk_level,'UNKNOWN') AS risk_level, COUNT(*) AS suppliers
                FROM workspace.supplyguard_gold.supplier_risk
                GROUP BY COALESCE(supplier_risk_level,'UNKNOWN')
            """, "supplier risk distribution")
            if not risk.empty:
                fig = px.bar(risk, x="risk_level", y="suppliers", color="risk_level",
                             text="suppliers",
                             color_discrete_map={"LOW":"#16b8a6","MEDIUM":"#377dff","HIGH":"#f0ad4e","CRITICAL":"#e15c69"})
                fig.update_traces(textposition="outside", marker_line_width=0)
                fig.update_layout(showlegend=False, title="Suppliers by risk level")
                st.plotly_chart(chart_layout(fig, 330), use_container_width=True)
            else:
                empty_state("No supplier-risk data is available.")
        c3, c4 = st.columns([1, 1])
        with c3:
            section("Financial exposure")
            st.metric("Total order value", money(r.get("total_order_value")))
            st.metric("Delayed order value", money(r.get("delayed_order_value")))
            st.caption("Delayed order value represents order value associated with delayed shipments; it is exposure, not confirmed financial loss.")
        with c4:
            section("Highest-priority disruption signals")
            alerts = safe_query("""
                SELECT disruption_severity, COUNT(*) AS alert_count
                FROM workspace.supplyguard_gold.disruption_alerts
                GROUP BY disruption_severity
                ORDER BY CASE UPPER(disruption_severity)
                  WHEN 'CRITICAL' THEN 1 WHEN 'HIGH' THEN 2 WHEN 'MEDIUM' THEN 3 ELSE 4 END
            """, "alert severity summary")
            if not alerts.empty:
                fig = px.bar(alerts, x="alert_count", y="disruption_severity", orientation="h",
                             color="disruption_severity", text="alert_count",
                             color_discrete_map={"CRITICAL":"#d94f61","HIGH":"#ee9650","MEDIUM":"#377dff","LOW":"#16b8a6"})
                fig.update_layout(showlegend=False, title="Disruption alerts by severity", yaxis_title="")
                st.plotly_chart(chart_layout(fig, 250), use_container_width=True)
    else:
        empty_state("Executive metrics are unavailable. Check the Databricks SQL connection.")

# ---------------------------------------------------------------------
# Supplier Risk
# ---------------------------------------------------------------------
elif page == "Supplier Risk":
    page_heading("Supplier Risk", "Identify suppliers with weaker delivery reliability and higher disruption exposure.")
    df = safe_query("""
        SELECT supplier_id, supplier_name, location, total_shipments, delivered_shipments,
               late_shipments, avg_delay_days, late_delivery_pct, reliability_pct,
               supplier_risk_score, supplier_risk_level
        FROM workspace.supplyguard_gold.supplier_risk
        ORDER BY supplier_risk_score DESC
    """, "supplier risk")
    if not df.empty:
        high = df[df["supplier_risk_level"].astype(str).str.upper().isin(["HIGH","CRITICAL"])]
        cols = st.columns(4)
        with cols[0]: kpi("SUPPLIERS", number(len(df)), "Supplier records", "#377dff")
        with cols[1]: kpi("HIGH / CRITICAL", number(len(high)), "Require attention", "#e15c69")
        with cols[2]: kpi("AVG. RELIABILITY", pct(pd.to_numeric(df["reliability_pct"], errors="coerce").mean()), "Across suppliers", "#16b8a6")
        with cols[3]: kpi("AVG. LATE DELIVERY", pct(pd.to_numeric(df["late_delivery_pct"], errors="coerce").mean()), "Across suppliers", "#e0a12e")
        c1, c2 = st.columns([1, 1])
        with c1:
            section("Supplier risk distribution")
            counts = df["supplier_risk_level"].fillna("UNKNOWN").value_counts().rename_axis("risk").reset_index(name="suppliers")
            fig = px.pie(counts, names="risk", values="suppliers", hole=.62,
                         color="risk", color_discrete_map={"LOW":"#16b8a6","MEDIUM":"#377dff","HIGH":"#f0ad4e","CRITICAL":"#e15c69"})
            fig.update_layout(title="Risk classification", showlegend=True)
            st.plotly_chart(chart_layout(fig, 300), use_container_width=True)
        with c2:
            section("Reliability vs late delivery")
            fig = px.scatter(df, x="reliability_pct", y="late_delivery_pct",
                             color="supplier_risk_level", hover_name="supplier_name",
                             hover_data=["supplier_id","location","supplier_risk_score"],
                             color_discrete_map={"LOW":"#16b8a6","MEDIUM":"#377dff","HIGH":"#f0ad4e","CRITICAL":"#e15c69"})
            fig.update_layout(title="Supplier performance comparison")
            st.plotly_chart(chart_layout(fig, 300), use_container_width=True)
        section("Supplier register")
        levels = ["All"] + sorted(df["supplier_risk_level"].dropna().astype(str).unique().tolist())
        selected = st.selectbox("Filter by risk level", levels, key="supplier_level")
        view = df if selected == "All" else df[df["supplier_risk_level"].astype(str) == selected]
        st.dataframe(view, use_container_width=True, hide_index=True)
        st.download_button("Download supplier risk CSV", view.to_csv(index=False).encode("utf-8"), "supplyguard_supplier_risk.csv", "text/csv")
    else:
        empty_state("Supplier risk records could not be loaded.")

# ---------------------------------------------------------------------
# Product Risk
# ---------------------------------------------------------------------
elif page == "Product Risk":
    page_heading("Product Risk", "Spot inventory pressure and products that may threaten production continuity.")
    df = safe_query("""
        SELECT product_id, product_name, category, criticality, unit_cost,
               total_available_stock, total_daily_demand, total_reorder_level,
               inventory_coverage_days, avg_lead_time_days, max_lead_time_days,
               shortage_gap_days, product_risk_level
        FROM workspace.supplyguard_gold.product_risk
        ORDER BY CASE UPPER(product_risk_level)
          WHEN 'CRITICAL' THEN 1 WHEN 'HIGH' THEN 2 WHEN 'MEDIUM' THEN 3 ELSE 4 END,
          inventory_coverage_days ASC
    """, "product risk")
    if not df.empty:
        risk_col = df["product_risk_level"].fillna("UNKNOWN").astype(str).str.upper()
        cols = st.columns(4)
        with cols[0]: kpi("PRODUCTS", number(len(df)), "Products assessed", "#377dff")
        with cols[1]: kpi("CRITICAL", number((risk_col == "CRITICAL").sum()), "Immediate attention", "#e15c69")
        with cols[2]: kpi("HIGH RISK", number((risk_col == "HIGH").sum()), "Elevated shortage risk", "#e58a32")
        with cols[3]: kpi("AVG. COVERAGE", f'{pd.to_numeric(df["inventory_coverage_days"], errors="coerce").mean():.1f} days', "Inventory coverage", "#16b8a6")
        c1, c2 = st.columns(2)
        with c1:
            section("Product risk distribution")
            counts = df["product_risk_level"].fillna("UNKNOWN").value_counts().rename_axis("risk").reset_index(name="products")
            fig = px.pie(counts, names="risk", values="products", hole=.62,
                         color="risk", color_discrete_map={"LOW":"#16b8a6","MEDIUM":"#377dff","HIGH":"#f0ad4e","CRITICAL":"#e15c69"})
            fig.update_layout(title="Products by risk level")
            st.plotly_chart(chart_layout(fig, 300), use_container_width=True)
        with c2:
            section("Inventory coverage")
            plot_df = df.copy()
            plot_df["inventory_coverage_days"] = pd.to_numeric(plot_df["inventory_coverage_days"], errors="coerce")
            plot_df = plot_df.nsmallest(15, "inventory_coverage_days")
            fig = px.bar(plot_df, x="inventory_coverage_days", y="product_name", orientation="h",
                         color="product_risk_level", hover_data=["product_id","total_available_stock","total_daily_demand"],
                         color_discrete_map={"LOW":"#16b8a6","MEDIUM":"#377dff","HIGH":"#f0ad4e","CRITICAL":"#e15c69"})
            fig.update_layout(title="15 products with lowest inventory coverage", yaxis_title="")
            st.plotly_chart(chart_layout(fig, 390), use_container_width=True)
        section("Product risk register")
        levels = ["All"] + sorted(df["product_risk_level"].dropna().astype(str).unique().tolist())
        selected = st.selectbox("Filter by product risk", levels, key="product_level")
        view = df if selected == "All" else df[df["product_risk_level"].astype(str) == selected]
        st.dataframe(view, use_container_width=True, hide_index=True)
        st.download_button("Download product risk CSV", view.to_csv(index=False).encode("utf-8"), "supplyguard_product_risk.csv", "text/csv")
    else:
        empty_state("Product risk records could not be loaded.")

# ---------------------------------------------------------------------
# Financial Impact
# ---------------------------------------------------------------------
elif page == "Financial Impact":
    page_heading("Financial Impact", "Quantify order value exposed to shipment delays and understand where exposure sits.")
    df = safe_query("""
        SELECT po_id, supplier_id, product_id, shipment_id, shipment_status,
               shipment_delay_days, order_value, delayed_order_value,
               overall_risk_level, alert_priority
        FROM workspace.supplyguard_gold.financial_impact
    """, "financial impact")
    if not df.empty:
        total = pd.to_numeric(df["order_value"], errors="coerce").fillna(0).sum()
        delayed = pd.to_numeric(df["delayed_order_value"], errors="coerce").fillna(0).sum()
        delayed_rows = df[df["shipment_status"].astype(str).str.upper().isin(["DELAYED","LATE"])]
        delay_rate = len(delayed_rows) / len(df) * 100 if len(df) else 0
        cols = st.columns(4)
        with cols[0]: kpi("TOTAL ORDER VALUE", money(total), "Value across purchase orders", "#377dff")
        with cols[1]: kpi("DELAYED ORDER VALUE", money(delayed), "Exposure linked to delayed orders", "#e58a32")
        with cols[2]: kpi("DELAY RATE", pct(delay_rate), "Based on shipment status", "#e0a12e")
        with cols[3]: kpi("ORDERS ANALYSED", number(len(df)), "Financial impact records", "#16b8a6")
        c1, c2 = st.columns(2)
        with c1:
            section("Order value by shipment status")
            status = df.groupby("shipment_status", dropna=False).agg(
                total_order_value=("order_value", "sum"),
                delayed_order_value=("delayed_order_value", "sum")
            ).reset_index()
            long = status.melt(id_vars="shipment_status", value_vars=["total_order_value","delayed_order_value"],
                               var_name="value_type", value_name="amount")
            long["value_type"] = long["value_type"].map({"total_order_value":"Total order value","delayed_order_value":"Delayed order value"})
            fig = px.bar(long, x="shipment_status", y="amount", color="value_type", barmode="group",
                         color_discrete_sequence=["#377dff","#e58a32"], title="Financial exposure by shipment status")
            fig.update_yaxes(tickformat="~s")
            st.plotly_chart(chart_layout(fig, 340), use_container_width=True)
        with c2:
            section("Exposure by risk level")
            risk = df.groupby("overall_risk_level", dropna=False)["delayed_order_value"].sum().reset_index()
            fig = px.bar(risk, x="overall_risk_level", y="delayed_order_value", color="overall_risk_level",
                         color_discrete_map={"LOW":"#16b8a6","MEDIUM":"#377dff","HIGH":"#f0ad4e","CRITICAL":"#e15c69"},
                         title="Delayed order value by overall risk")
            fig.update_yaxes(tickformat="~s")
            fig.update_layout(showlegend=False)
            st.plotly_chart(chart_layout(fig, 340), use_container_width=True)
        st.caption("Important: delayed order value is an exposure indicator, not a verified loss, penalty or cash-flow impact.")
        section("Financial records")
        risk_options = ["All"] + sorted(df["overall_risk_level"].dropna().astype(str).unique().tolist())
        risk_filter = st.selectbox("Filter by overall risk", risk_options, key="financial_risk")
        view = df if risk_filter == "All" else df[df["overall_risk_level"].astype(str) == risk_filter]
        st.dataframe(view, use_container_width=True, hide_index=True)
        st.download_button("Download financial impact CSV", view.to_csv(index=False).encode("utf-8"), "supplyguard_financial_impact.csv", "text/csv")
    else:
        empty_state("Financial impact records could not be loaded.")

# ---------------------------------------------------------------------
# Live Shipment Monitoring
# ---------------------------------------------------------------------
elif page == "Live Shipment Monitoring":
    page_heading("Live Shipment Monitoring", "Track the latest Kafka shipment events as they arrive in the Silver layer.")
    st.markdown('<span class="sg-pill">Auto-refreshes every 60 seconds while this page is open</span>', unsafe_allow_html=True)
    @st.fragment(run_every="60s")
    def live_shipments():
        df = safe_query("""
            SELECT kafka_key, event_id, shipment_id, po_id, status, location,
                   delay_reason, event_timestamp, silver_processed_at
            FROM workspace.supplyguard_silver.kafka_shipment_events_live
            ORDER BY event_timestamp DESC
            LIMIT 500
        """, "live shipment events")
        if df.empty:
            empty_state("No live shipment events are available yet. Start the Kafka producer and allow the ingestion pipeline to process events.")
            return
        df["event_timestamp"] = pd.to_datetime(df["event_timestamp"], errors="coerce")
        total = len(df)
        delayed = int(df["status"].astype(str).str.upper().eq("DELAYED").sum())
        latest = df["event_timestamp"].max()
        latest_text = latest.strftime("%d %b %Y, %H:%M:%S") if pd.notna(latest) else "Not available"
        cols = st.columns(4)
        with cols[0]: kpi("EVENTS LOADED", number(total), "Latest 500 Silver events", "#377dff")
        with cols[1]: kpi("UNIQUE SHIPMENTS", number(df["shipment_id"].nunique()), "Distinct shipment IDs", "#16b8a6")
        with cols[2]: kpi("DELAYED EVENTS", number(delayed), "Events marked DELAYED", "#e15c69")
        with cols[3]: kpi("LATEST EVENT", latest_text, "Event timestamp", "#e0a12e")
        c1, c2 = st.columns([1.1, 1])
        with c1:
            section("Shipment event activity")
            timeline = df.dropna(subset=["event_timestamp"]).copy()
            if not timeline.empty:
                timeline["event_minute"] = timeline["event_timestamp"].dt.floor("5min")
                trend = timeline.groupby(["event_minute","status"]).size().reset_index(name="events")
                fig = px.line(trend, x="event_minute", y="events", color="status", markers=True,
                              color_discrete_map={"DISPATCHED":"#377dff","IN_TRANSIT":"#16b8a6","DELAYED":"#e15c69","DELIVERED":"#8795a8"})
                fig.update_layout(title="Events over time", xaxis_title="", yaxis_title="Events")
                st.plotly_chart(chart_layout(fig, 300), use_container_width=True)
        with c2:
            section("Latest event status")
            counts = df["status"].fillna("UNKNOWN").value_counts().rename_axis("status").reset_index(name="events")
            fig = px.pie(counts, names="status", values="events", hole=.62,
                         color="status", color_discrete_map={"DISPATCHED":"#377dff","IN_TRANSIT":"#16b8a6","DELAYED":"#e15c69","DELIVERED":"#8795a8"})
            fig.update_layout(title="Status distribution")
            st.plotly_chart(chart_layout(fig, 300), use_container_width=True)
        # Coordinates are shown only for recognized city names; unknown locations are not guessed.
        city_coords = {
            "mumbai": (19.0760,72.8777), "pune": (18.5204,73.8567),
            "delhi": (28.6139,77.2090), "new delhi": (28.6139,77.2090),
            "hyderabad": (17.3850,78.4867), "bengaluru": (12.9716,77.5946),
            "bangalore": (12.9716,77.5946), "chennai": (13.0827,80.2707),
            "kolkata": (22.5726,88.3639), "ahmedabad": (23.0225,72.5714),
            "jaipur": (26.9124,75.7873), "lucknow": (26.8467,80.9462),
            "nagpur": (21.1458,79.0882), "indore": (22.7196,75.8577),
            "surat": (21.1702,72.8311), "bhopal": (23.2599,77.4126),
            "kochi": (9.9312,76.2673), "visakhapatnam": (17.6868,83.2185),
        }
        map_df = df.copy()
        map_df["city_key"] = map_df["location"].fillna("").astype(str).str.strip().str.lower()
        map_df["lat"] = map_df["city_key"].map(lambda x: city_coords.get(x, (None,None))[0])
        map_df["lon"] = map_df["city_key"].map(lambda x: city_coords.get(x, (None,None))[1])
        map_df = map_df.dropna(subset=["lat","lon"])
        section("Shipment location map")
        if not map_df.empty:
            map_latest = map_df.drop_duplicates(subset=["shipment_id"])
            fig = px.scatter_map(
                map_latest, lat="lat", lon="lon", color="status", hover_name="shipment_id",
                hover_data={"po_id":True,"location":True,"status":True,"delay_reason":True,"lat":False,"lon":False},
                zoom=3.4, height=390,
                color_discrete_map={"DISPATCHED":"#377dff","IN_TRANSIT":"#16b8a6","DELAYED":"#e15c69","DELIVERED":"#8795a8"},
            )
            fig.update_layout(map_style="carto-positron", margin=dict(l=0,r=0,t=8,b=0),
                              paper_bgcolor="rgba(0,0,0,0)", legend=dict(orientation="h",y=1.02,x=0))
            st.plotly_chart(fig, use_container_width=True)
            st.caption("Map pins are displayed only for recognized city names in event locations. Other location values remain available in the event table.")
        else:
            st.info("No event locations matched the supported city list, so the map is hidden rather than showing guessed coordinates.")
        section("Latest Kafka shipment events")
        status_options = ["All"] + sorted(df["status"].dropna().astype(str).unique().tolist())
        chosen = st.selectbox("Filter event status", status_options, key="live_status")
        view = df if chosen == "All" else df[df["status"].astype(str) == chosen]
        st.dataframe(view, use_container_width=True, hide_index=True)
    live_shipments()

# ---------------------------------------------------------------------
# Disruption Alerts
# ---------------------------------------------------------------------
elif page == "Disruption Alerts":
    page_heading("Disruption Alerts", "Prioritize purchase orders that show supplier, inventory or shipment disruption signals.")
    df = safe_query("""
        SELECT po_id, product_id, supplier_id, supplier_name, product_name,
               shipment_id, shipment_status, disruption_severity, alert_reason,
               order_value, expected_delivery_date, actual_arrival_date
        FROM workspace.supplyguard_gold.disruption_alerts
    """, "disruption alerts")
    if not df.empty:
        df["disruption_severity"] = df["disruption_severity"].fillna("UNKNOWN").astype(str).str.upper()
        counts = df["disruption_severity"].value_counts()
        cols = st.columns(4)
        for col, level, color in zip(cols, ["CRITICAL","HIGH","MEDIUM","LOW"], ["#e15c69","#e58a32","#377dff","#16b8a6"]):
            with col:
                kpi(level, number(counts.get(level, 0)), "Alert records", color)
        c1, c2 = st.columns([.85, 1.4])
        with c1:
            section("Alert severity mix")
            summary = counts.rename_axis("severity").reset_index(name="alerts")
            fig = px.pie(summary, names="severity", values="alerts", hole=.62,
                         color="severity", color_discrete_map={"CRITICAL":"#e15c69","HIGH":"#e58a32","MEDIUM":"#377dff","LOW":"#16b8a6"})
            st.plotly_chart(chart_layout(fig, 300), use_container_width=True)
        with c2:
            section("Alert investigation")
            levels = ["All","CRITICAL","HIGH","MEDIUM","LOW"]
            chosen = st.multiselect("Severity", levels[1:], default=["CRITICAL","HIGH"], key="alert_levels")
            if chosen:
                view = df[df["disruption_severity"].isin(chosen)]
            else:
                view = df
            search = st.text_input("Search PO, supplier or product", key="alert_search").strip().lower()
            if search:
                mask = (
                    view["po_id"].astype(str).str.lower().str.contains(search, na=False)
                    | view["supplier_name"].astype(str).str.lower().str.contains(search, na=False)
                    | view["product_name"].astype(str).str.lower().str.contains(search, na=False)
                )
                view = view[mask]
            st.caption(f"{len(view):,} matching alert records")
            st.dataframe(view.sort_values("order_value", ascending=False), use_container_width=True, hide_index=True, height=430)
            st.download_button("Download filtered alerts CSV", view.to_csv(index=False).encode("utf-8"), "supplyguard_disruption_alerts.csv", "text/csv")
    else:
        empty_state("Disruption alert records could not be loaded.")

# ---------------------------------------------------------------------
# Alternative Suppliers
# ---------------------------------------------------------------------
elif page == "Alternative Suppliers":
    page_heading("Alternative Suppliers", "Review ranked supplier alternatives for purchase orders with disruption exposure.")
    df = safe_query("""
        SELECT po_id, current_supplier_id, product_id, current_supplier_risk,
               overall_risk_level, alternative_supplier_id, alternative_supplier_name,
               reliability_pct, supplier_risk_score, avg_product_lead_time,
               historical_order_count, recommendation_rank
        FROM workspace.supplyguard_gold.alternative_supplier_recommendations
        ORDER BY po_id, recommendation_rank
    """, "alternative supplier recommendations")
    if not df.empty:
        cols = st.columns(4)
        with cols[0]: kpi("RECOMMENDATION ROWS", number(len(df)), "Ranked alternatives", "#377dff")
        with cols[1]: kpi("PURCHASE ORDERS", number(df["po_id"].nunique()), "With alternatives", "#16b8a6")
        with cols[2]: kpi("ALTERNATIVE SUPPLIERS", number(df["alternative_supplier_id"].nunique()), "Unique candidates", "#e0a12e")
        with cols[3]: kpi("AVG. RELIABILITY", pct(pd.to_numeric(df["reliability_pct"], errors="coerce").mean()), "Candidate suppliers", "#377dff")
        c1, c2 = st.columns(2)
        with c1:
            section("Recommendation rank distribution")
            ranks = df["recommendation_rank"].value_counts().sort_index().rename_axis("rank").reset_index(name="recommendations")
            fig = px.bar(ranks, x="rank", y="recommendations", text="recommendations",
                         color_discrete_sequence=["#377dff"], title="Candidates by recommendation rank")
            fig.update_traces(textposition="outside")
            st.plotly_chart(chart_layout(fig, 300), use_container_width=True)
        with c2:
            section("Candidate reliability")
            candidate = df.groupby("alternative_supplier_name", dropna=False).agg(
                reliability=("reliability_pct","mean"),
                recommendations=("po_id","nunique")
            ).reset_index().nlargest(12, "reliability")
            fig = px.bar(candidate, x="reliability", y="alternative_supplier_name", orientation="h",
                         color="reliability", color_continuous_scale=["#b8d8ff","#377dff"],
                         hover_data=["recommendations"], title="Top candidates by reliability")
            fig.update_layout(yaxis_title="", coloraxis_showscale=False)
            st.plotly_chart(chart_layout(fig, 350), use_container_width=True)
        section("Find alternatives for a purchase order")
        po_list = sorted(df["po_id"].dropna().astype(str).unique().tolist())
        selected_po = st.selectbox("Purchase order", po_list)
        selected_df = df[df["po_id"].astype(str) == selected_po].sort_values("recommendation_rank")
        st.dataframe(selected_df, use_container_width=True, hide_index=True)
        st.caption("Recommendations are based on historical supplier/product signals. Verify current capacity, pricing, compliance and lead time before making a sourcing decision.")
        st.download_button("Download alternative supplier CSV", df.to_csv(index=False).encode("utf-8"), "supplyguard_alternative_suppliers.csv", "text/csv")
    else:
        empty_state("Alternative supplier recommendations could not be loaded.")

# Footer
st.markdown("---")
st.caption("SupplyGuard | Supply Chain Disruption Early Warning System · Databricks · Apache Kafka · PySpark · Delta Lake · Streamlit")
