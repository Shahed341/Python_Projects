import sqlite3
import pandas as pd

conn = sqlite3.connect("campus.db")

query = """
SELECT is_late,
        COUNT(*) AS enrollment,
        ROUND(100.0 * AVG(is_withdrawn), 1) AS
        withdrawal_pct
FROM fact_enrollment
GROUP BY is_late
"""

print(pd.read_sql(query, conn))

conn.close()