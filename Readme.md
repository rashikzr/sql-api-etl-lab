# SQL Server REST API ETL Pipeline

An automated, idempotent **Extract → Transform → Load (ETL)** pipeline built with **Python** and **Microsoft SQL Server 2022 Developer Edition**. It extracts nested JSON user data from a public REST API, cleans and flattens the payload in Python, and loads it safely into SQL Server without creating duplicate records.

---

## Architecture

```text
+--------------------------------------+
|  Public REST API                     |
|  [jsonplaceholder.typicode.com/users](https://jsonplaceholder.typicode.com/users)  |
+------------------+-------------------+
                   |  HTTP GET (JSON)
                   v
+--------------------------------------+
|  Python ETL Script (etl_users.py)    |
|  - Extract via requests              |
|  - Flatten nested JSON & standardize |
|  - Parameterized load via pyodbc     |
+------------------+-------------------+
                   |  ODBC Driver 17/18
                   v
+--------------------------------------+
|  SQL Server 2022 (DE_Lab)            |
|  Table: dbo.ApiUsers                 |
|  Idempotent load (IF NOT EXISTS)     |
+--------------------------------------+
```

---

## Tech Stack
* **Language:** Python 3.x (`requests`, `pyodbc`)
* **Database:** Microsoft SQL Server 2022 Developer Edition
* **Tools:** VS Code, SSMS, Git & GitHub

---

## Database Schema

Run the following script in SSMS before executing the pipeline:

```sql
CREATE DATABASE DE_Lab;
GO
USE DE_Lab;
GO

CREATE TABLE dbo.ApiUsers (
    UserID INT PRIMARY KEY,
    FullName NVARCHAR(100) NOT NULL,
    Email NVARCHAR(150) NOT NULL,
    City NVARCHAR(100),
    CompanyName NVARCHAR(150),
    LoadedAt DATETIME DEFAULT GETDATE()
);
```

---

## How to Run Locally

1. **Clone the repository**
   ```powershell
   git clone [https://github.com/rashikzr/sql-api-etl-lab.git](https://github.com/rashikzr/sql-api-etl-lab.git)
   cd sql-api-etl-lab
   ```

2. **Install dependencies**
   ```powershell
   py -m pip install -r requirements.txt
   ```

3. **Configure SQL Server connection**
   Ensure `DE_Lab` and `dbo.ApiUsers` exist on your local instance, and verify the `DRIVER` and `SERVER` values in `etl_users.py` match your environment (e.g., `ODBC Driver 17 for SQL Server` or `18`, `localhost` or `.\SQLEXPRESS`).

4. **Execute the pipeline**
   ```powershell
   py etl_users.py
   ```
   Expected output:
   ```text
   Done! Processed 10 users into DE_Lab.dbo.ApiUsers.
   ```

---

## Key Features
* **Idempotent Loads:** Re-running the pipeline never raises primary key errors or inserts duplicate rows.
* **Data Standardization:** Trims whitespace, normalizes email addresses to lowercase, and flattens nested JSON objects (`address.city`, `company.name`).
* **Parameterized Queries:** Uses `?` placeholders in `pyodbc` to prevent SQL injection and string-escaping issues.

---

## Planned Enhancements
* [ ] Upgrade `IF NOT EXISTS` insert to a SQL **`MERGE` (Upsert)** statement to capture updates to existing records.
* [ ] Add structured **`try / except`** error handling and execution logging (file / SQL audit table).
* [ ] Move database connection settings into environment variables (`.env`).