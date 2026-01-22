import streamlit as st
import sqlite3
import pandas as pd
import os
from datetime import datetime
import hashlib

from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

def generate_pdf(dataframe, file_path):
    doc = SimpleDocTemplate(file_path)
    styles = getSampleStyleSheet()
    content = []

    content.append(Paragraph("Green Sentinel – Risk Assessment Report", styles["Title"]))
    content.append(Paragraph(f"Generated on: {datetime.now()}", styles["Normal"]))

    for _, row in dataframe.iterrows():
        text = f"""
        <b>Location:</b> {row['location']}<br/>
        <b>Risk Score:</b> {row['risk_score']}<br/>
        <b>Risk Level:</b> {row['risk_level']}<br/>
        <b>Timestamp:</b> {row['timestamp']}<br/><br/>
        """
        content.append(Paragraph(text, styles["Normal"]))

    doc.build(content)

# ---------------- SIMPLE AUTH ----------------
USERS = {
    "admin": "admin",
    "viewer": "viewer"
}

if "role" not in st.session_state:
    st.session_state.role = None

st.sidebar.title("🔐 Login")

username = st.sidebar.selectbox("Select User", ["admin", "viewer"])
login_btn = st.sidebar.button("Login")

if login_btn:
    st.session_state.role = USERS[username]

if st.session_state.role is None:
    st.warning("Please login to continue")
    st.stop()

st.sidebar.success(f"Logged in as: {st.session_state.role.upper()}")

# ---------------- PATH SETUP ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(BASE_DIR, "database", "greensentinel.db")
CSV_PATH = os.path.join(BASE_DIR, "risk_output", "risk_results.csv")
SECURE_DIR = os.path.join(BASE_DIR, "secure_backup")
HASH_FILE = os.path.join(SECURE_DIR, "hash_store.txt")
LOG_FILE = os.path.join(SECURE_DIR, "integrity_log.txt")

os.makedirs(SECURE_DIR, exist_ok=True)

# ---------------- RISK LOGIC ----------------
def calculate_risk(rainfall, slope, vegetation, past):
    score = (rainfall * 0.4) + (slope * 0.3) - (vegetation * 0.2) + (past * 0.1)
    if score > 70:
        level = "High"
    elif score >= 40:
        level = "Medium"
    else:
        level = "Low"
    return round(score, 2), level

# ---------------- HASH FUNCTION ----------------
def calculate_hash(file_path):
    sha = hashlib.sha256()
    with open(file_path, "rb") as f:
        sha.update(f.read())
    return sha.hexdigest()

# ---------------- STREAMLIT UI ----------------
st.set_page_config(page_title="Green Sentinel Dashboard", layout="centered")

st.title("🌱 Green Sentinel – Risk Assessment Dashboard")
st.markdown("Enter environmental data to assess landslide risk.")

# ---------------- INPUT FORM ----------------
if st.session_state.role == "admin":
    st.subheader("📝 Enter Risk Data")

    latitude = st.number_input("Latitude", format="%.6f")
    longitude = st.number_input("Longitude", format="%.6f")

    with st.form("risk_form"):
        location = st.text_input("Location Name")
        rainfall = st.number_input("Rainfall (mm)", min_value=0.0)
        slope = st.number_input("Slope (degrees)", min_value=0.0)
        vegetation = st.number_input("Vegetation Index (0–100)", min_value=0.0, max_value=100.0)
        past = st.selectbox("Past Landslide?", [0, 1])

        submit = st.form_submit_button("Assess Risk")
else:
    submit = False

# ---------------- PROCESS DATA ----------------
if submit:
    score, level = calculate_risk(rainfall, slope, vegetation, past)

    st.success(f"Risk Score: {score}")
    st.warning(f"Risk Level: {level}")

    # ---------- STORE IN DATABASE ----------
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO risk_assessment (location, risk_score, risk_level, timestamp)
        VALUES (?, ?, ?, ?)
    """, (location, score, level, str(datetime.now())))

    conn.commit()
    conn.close()

    # ---------- EXPORT CSV ----------
    df = pd.read_sql("SELECT location AS Location, risk_score AS Risk_Score, risk_level AS Risk_Level FROM risk_assessment", 
                     sqlite3.connect(DB_PATH))
    df.to_csv(CSV_PATH, index=False)

    # ---------- INTEGRITY CHECK ----------
    current_hash = calculate_hash(CSV_PATH)
    old_hash = ""

    if os.path.exists(HASH_FILE):
        old_hash = open(HASH_FILE).read().strip()

    if old_hash == "":
        status = "INITIAL HASH STORED"
    elif old_hash == current_hash:
        status = "INTEGRITY VERIFIED"
    else:
        status = "TAMPERING DETECTED"

    open(HASH_FILE, "w").write(current_hash)

    with open(LOG_FILE, "a") as log:
        log.write(f"{datetime.now()} | {status} | {current_hash}\n")

    # Log into DB
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO integrity_logs (file_name, hash, status, timestamp)
        VALUES (?, ?, ?, ?)
    """, ("risk_results.csv", current_hash, status, str(datetime.now())))
    conn.commit()
    conn.close()

    st.info(f"🔐 Data Integrity Status: {status}")

# ---------------- VIEW DATABASE ----------------
st.divider()
st.subheader("📊 Stored Risk Records")

conn = sqlite3.connect(DB_PATH)
df_all = pd.read_sql("SELECT * FROM risk_assessment", conn)
conn.close()

risk_filter = st.selectbox(
    "Filter by Risk Level",
    ["All", "High", "Medium", "Low"]
)

if risk_filter != "All":
    df_all = df_all[df_all["risk_level"] == risk_filter]

st.dataframe(df_all)

if st.session_state.role == "admin":
    if st.button("📄 Export PDF Report"):
        pdf_path = os.path.join(BASE_DIR, "risk_report.pdf")
        generate_pdf(df_all, pdf_path)

        with open(pdf_path, "rb") as f:
            st.download_button(
                label="Download Report",
                data=f,
                file_name="GreenSentinel_Report.pdf",
                mime="application/pdf"
            )

# ---------------- MAP VIEW ----------------
st.divider()
st.subheader("🗺️ Risk Locations Map")

if not df_all.empty and "latitude" in df_all.columns and "longitude" in df_all.columns:
    map_df = df_all[["latitude", "longitude"]].dropna()
    if not map_df.empty:
        st.map(map_df)
    else:
        st.info("Latitude/Longitude data not available yet.")
else:
    st.info("No location data to display on map.")

st.divider()
st.subheader("📈 Risk Analytics")

# Bar Chart
st.markdown("### Risk Score by Location")
st.bar_chart(
    df_all.set_index("location")["risk_score"]
)

# Pie Chart
st.markdown("### Risk Level Distribution")
risk_counts = df_all["risk_level"].value_counts()
st.pyplot(risk_counts.plot.pie(autopct="%1.1f%%").figure)

st.divider()
st.subheader("🔐 Data Integrity Monitoring")

if os.path.exists(HASH_FILE):
    current_hash = open(HASH_FILE).read()
    st.code(current_hash, language="text")
else:
    st.info("No hash generated yet.")

st.markdown("### Integrity Log History")

if os.path.exists(LOG_FILE):
    with open(LOG_FILE) as f:
        logs = f.read()
    st.text_area("Logs", logs, height=200)
else:
    st.info("No integrity logs available.")

if st.session_state.role == "admin":
    st.divider()
    st.subheader("🛡️ Admin Audit Panel")

    conn = sqlite3.connect(DB_PATH)
    audit_df = pd.read_sql("SELECT * FROM integrity_logs ORDER BY timestamp DESC", conn)
    conn.close()

    st.markdown("### Integrity Log Records")
    st.dataframe(audit_df)

    if not audit_df.empty:
        last_status = audit_df.iloc[0]["status"]
        if last_status == "TAMPERING DETECTED":
            st.error("⚠️ Data tampering detected!")
        else:
            st.success("✅ Data integrity maintained")
