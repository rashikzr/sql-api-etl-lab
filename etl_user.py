import os
import requests
import pyodbc
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL")
SQL_DRIVER = os.getenv("SQL_DRIVER")
SQL_SERVER = os.getenv("SQL_SERVER")
SQL_DATABASE = os.getenv("SQL_DATABASE")
SQL_TRUSTED_CONNECTION = os.getenv("SQL_TRUSTED_CONNECTION", "yes")

response = requests.get(API_URL, timeout=15)
response.raise_for_status()
users = response.json()

# 2. TRANSFORM: Flatten nested JSON and clean fields
rows = []
for u in users:
    rows.append((
        u["id"],
        u["name"].strip(),
        u["email"].lower().strip(),
        u["address"]["city"].strip(),
        u["company"]["name"].strip()
    ))

 # 3. LOAD: Insert into local SQL Server
conn_str = (
    f"DRIVER={{{SQL_DRIVER}}};"
    f"SERVER={SQL_SERVER};"
    f"DATABASE={SQL_DATABASE};"
    f"Trusted_Connection={SQL_TRUSTED_CONNECTION};"
)

conn = pyodbc.connect(
   conn_str
)
cursor = conn.cursor()

for row in rows:
    cursor.execute("""
        IF NOT EXISTS (SELECT 1 FROM dbo.ApiUsers WHERE UserID = ?)
        INSERT INTO dbo.ApiUsers (UserID, FullName, Email, City, CompanyName)
        VALUES (?, ?, ?, ?, ?)
    """, (row[0], *row))

conn.commit()
print(f"Done! Processed {len(rows)} users into DE_Lab.dbo.ApiUsers.")

cursor.close()
conn.close()