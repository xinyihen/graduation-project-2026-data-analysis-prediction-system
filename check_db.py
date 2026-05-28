import sqlite3
conn = sqlite3.connect(r'C:\Users\86183\project\project\server\db.sqlite3')
c = conn.cursor()
c.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = c.fetchall()
print("=== 数据库中的表 ===")
for t in tables:
    print(f"  {t[0]}")
    c.execute(f"SELECT COUNT(*) FROM [{t[0]}]")
    count = c.fetchone()[0]
    print(f"    行数: {count}")
    c.execute(f"PRAGMA table_info([{t[0]}])")
    cols = c.fetchall()
    for col in cols:
        print(f"    - {col[1]} ({col[2]})")
    print()
conn.close()
