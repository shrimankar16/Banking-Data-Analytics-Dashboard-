"""
Standalone script to generate the banking dataset.
Run this once to create data/bank_data.csv
"""
import pandas as pd
import numpy as np
import os

def generate_banking_data(n=1200, seed=42):
    np.random.seed(seed)

    cities = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad",
              "Pune", "Kolkata", "Ahmedabad", "Jaipur", "Surat"]

    account_types = ["Savings", "Current"]
    genders = ["Male", "Female"]
    transaction_types = ["Credit", "Debit"]

    # Age: realistic working-age distribution
    ages = np.random.choice(
        np.concatenate([
            np.random.randint(18, 26, 150),
            np.random.randint(26, 41, 450),
            np.random.randint(41, 61, 400),
            np.random.randint(61, 80, 200),
        ])
    , n, replace=False)

    genders_col = np.random.choice(genders, n, p=[0.58, 0.42])

    # Income correlated with age (peak mid-career)
    base_income = 300000 + (ages - 18) * 15000 - ((ages - 40) ** 2) * 200
    income = np.clip(base_income + np.random.normal(0, 80000, n), 150000, 2500000).astype(int)

    # Account balance correlated with income
    account_balance = np.clip(
        income * np.random.uniform(0.1, 1.5, n) + np.random.normal(0, 20000, n),
        1000, 5000000
    ).astype(int)

    # Credit score: correlated with income and balance
    raw_score = 400 + (income / 2500000) * 300 + (account_balance / 5000000) * 150 + np.random.normal(0, 60, n)
    credit_score = np.clip(raw_score, 300, 900).astype(int)

    # Transaction amount: random realistic values
    transaction_amount = np.clip(
        np.random.exponential(scale=15000, size=n) + 500,
        500, 500000
    ).astype(int)

    transaction_type = np.random.choice(transaction_types, n, p=[0.48, 0.52])

    # Loan status: higher credit score → higher approval chance
    approval_prob = np.clip((credit_score - 300) / 600, 0.05, 0.95)
    loan_status = np.array([
        "Approved" if np.random.rand() < p else "Rejected"
        for p in approval_prob
    ])

    account_type = np.random.choice(account_types, n, p=[0.65, 0.35])
    city = np.random.choice(cities, n)

    df = pd.DataFrame({
        "Customer_ID": [f"CUST{str(i).zfill(5)}" for i in range(1, n + 1)],
        "Age": ages,
        "Gender": genders_col,
        "Income": income,
        "Account_Balance": account_balance,
        "Transaction_Amount": transaction_amount,
        "Transaction_Type": transaction_type,
        "Loan_Status": loan_status,
        "Credit_Score": credit_score,
        "Account_Type": account_type,
        "City": city,
    })

    return df


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    df = generate_banking_data()
    df.to_csv("data/bank_data.csv", index=False)
    print(f"✅ Dataset generated: {len(df)} rows → data/bank_data.csv")
    print(df.describe())
