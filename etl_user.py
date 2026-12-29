import requests
import pyodbc

url = "https://jsonplaceholder.typicode.com/users"
response = requests.get(url, timeout=15)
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
conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=PC10-03;"
    "DATABASE=DE_Lab;"
    "Trusted_Connection=yes;"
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