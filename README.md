# 🏦 Banking Data Analytics Dashboard

An interactive, production-quality banking analytics dashboard built with **Streamlit** and **Plotly**.

---

## 📁 Project Structure

```
banking-dashboard/
├── app.py                  # Main Streamlit application
├── generate_data.py        # One-time dataset generation script
├── requirements.txt        # Python dependencies
├── README.md
├── data/
│   └── bank_data.csv       # Generated dataset (1,200 rows)
└── utils/
    ├── __init__.py
    └── data_processing.py  # Data loading, cleaning & KPI helpers
```

---

## ⚡ Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Generate the dataset (one-time)

```bash
python generate_data.py
```

This creates `data/bank_data.csv` with **1,200 realistic customer records**.

### 3. Launch the dashboard

```bash
streamlit run app.py
```

Open your browser at **http://localhost:8501**

---

## 📊 Features

### KPIs (auto-update with filters)
| Metric | Description |
|---|---|
| Total Customers | Count of filtered customers |
| Total Deposits | Sum of Account Balances (₹ Crores) |
| Avg Credit Score | Mean credit score |
| Loan Approval Rate | % of approved loan applications |

### Interactive Sidebar Filters
- **Age Range** – slider (18–79)
- **Gender** – multi-select (Male / Female)
- **City** – dropdown (10 cities)
- **Account Type** – Savings / Current
- **Loan Status** – Approved / Rejected

### Charts (all Plotly, all interactive)
1. **Bar Chart** – Loan Approval by Age Group
2. **Pie / Donut Chart** – Account Type Distribution
3. **Histogram** – Credit Score Distribution with score-band markers
4. **Line Chart** – Transaction Volume Trends by Age Group
5. **Scatter Plot** – Income vs Account Balance (bubble = Credit Score)
6. **Horizontal Bar** – Avg Credit Score by City
7. **Bar Chart** – Loan Approval Rate by Balance Category

---

## 🗂 Dataset Schema

| Column | Type | Range / Values |
|---|---|---|
| Customer_ID | string | CUST00001 – CUST01200 |
| Age | int | 18 – 79 |
| Gender | string | Male / Female |
| Income | int | ₹150,000 – ₹2,500,000 |
| Account_Balance | int | ₹1,000 – ₹5,000,000 |
| Transaction_Amount | int | ₹500 – ₹500,000 |
| Transaction_Type | string | Credit / Debit |
| Loan_Status | string | Approved / Rejected |
| Credit_Score | int | 300 – 900 |
| Account_Type | string | Savings / Current |
| City | string | 10 major Indian cities |

### Derived Columns (added automatically)
- **Age_Group** – 18–25 / 26–40 / 41–60 / 61+
- **Balance_Category** – Low / Medium / High

---

## 🛠 Tech Stack

- **Streamlit** – UI framework
- **Plotly** – Interactive charts
- **Pandas** – Data manipulation
- **NumPy** – Dataset generation

---

## 🎨 Design

Dark financial-grade aesthetic:
- Background: `#0d1117` (GitHub-dark palette)
- Accent: `#58a6ff` (electric blue)
- Positive: `#3fb950` (green)
- Negative: `#f78166` (red)
- Font: DM Sans + DM Mono
