"""Why do telecom customers leave? Analysis with pandas and SQL."""
import sqlite3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DATA = "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"


def clean(data):
    data = data.drop_duplicates(subset="customerID").copy()
    # New customers have a blank total because they were not billed yet
    data["TotalCharges"] = pd.to_numeric(data["TotalCharges"], errors="coerce").fillna(0)
    data["Churned"] = (data["Churn"] == "Yes").astype(int)
    data["TenureGroup"] = pd.cut(data["tenure"], [-1, 12, 24, 48, 100],
                                 labels=["0-12", "13-24", "25-48", "49+"]).astype(str)
    return data


def churn_by(db, column):
    if column not in ("Contract", "TenureGroup", "InternetService", "PaymentMethod"):
        raise ValueError("unknown column")
    query = f"""
        SELECT {column} AS grp, COUNT(*) AS customers,
               ROUND(100.0 * AVG(Churned), 1) AS churn_rate
        FROM customers GROUP BY {column} ORDER BY churn_rate DESC
    """
    return pd.read_sql(query, db)


def main():
    data = clean(pd.read_csv(DATA))
    db = sqlite3.connect(":memory:")
    data.to_sql("customers", db, index=False)
    print(f"Customers: {len(data)}  Churn rate: {data.Churned.mean():.1%}")
    for column in ("Contract", "TenureGroup", "InternetService", "PaymentMethod"):
        result = churn_by(db, column)
        print(f"\n{result.to_string(index=False)}")
        result.plot.barh(x="grp", y="churn_rate", legend=False, title=f"Churn % by {column}")
        plt.ylabel("")
        plt.tight_layout()
        plt.savefig(f"churn_by_{column}.png")
        plt.close()


if __name__ == "__main__":
    main()
