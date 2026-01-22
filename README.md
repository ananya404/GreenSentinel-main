# 🌱 Green Sentinel

Green Sentinel is an AI-powered landslide risk assessment and monitoring system that combines
environmental risk modeling, secure data storage, and real-time visualization through an
interactive Streamlit dashboard.

---

## 🚀 Features

- 📊 AI-based landslide risk score calculation
- 🗄️ SQLite database for persistent storage
- 🔐 SHA-256 based data integrity verification
- 📈 Interactive charts (bar & pie)
- 🗺️ Map-based visualization using latitude & longitude
- 👥 Role-based access (Admin / Viewer)
- 📄 One-click PDF report generation
- 🛡️ Admin audit panel with integrity logs

---

## 🧠 System Architecture

User Input (Dashboard)
↓
Risk Calculation Engine
↓
SQLite Database
↓
CSV Export
↓
Integrity Hashing
↓
Visualization & Reports


---

## 🧰 Tech Stack

- **Frontend:** Streamlit
- **Backend Logic:** Python
- **Database:** SQLite
- **Security:** SHA-256 Hashing
- **Visualization:** Streamlit Charts & Maps

---

## 📁 Project Structure

GreenSentinel/
├── app.py
├── data_input/
├── risk_output/
├── database/
│ └── greensentinel.db
├── secure_backup/
│ ├── hash_store.txt
│ └── integrity_log.txt
├── scripts/
│ ├── db_init.py
│ ├── ingest_risk.py
│ └── hash_generator.py
├── requirements.txt
└── README.md


---

## ▶️ How to Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py

