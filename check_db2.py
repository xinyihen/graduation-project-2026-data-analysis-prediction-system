import sqlite3
conn = sqlite3.connect(r'C:\Users\86183\project\project\server\db.sqlite3')
c = conn.cursor()

# 查看前5条数据
c.execute("SELECT * FROM dataset LIMIT 5")
rows = c.fetchall()

# 获取列名
c.execute("PRAGMA table_info(dataset)")
cols = [col[1] for col in c.fetchall()]

print("列数:", len(cols))
print("列名:", cols)
print()
print("=== 前5条数据 ===")
for row in rows:
    for i, val in enumerate(row):
        if val is not None:
            print(f"  {cols[i]}: {val}")
    print("---")

conn.close()
