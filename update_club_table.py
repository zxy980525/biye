import sqlite3
conn = sqlite3.connect('club_management.db')
cursor = conn.cursor()

# 检查 clubs 表结构
cursor.execute("PRAGMA table_info(clubs)")
columns = cursor.fetchall()
print("clubs 表结构:")
for col in columns:
    print(f"  {col[1]} ({col[2]})")

# 检查是否有新字段
has_pending_name = any(col[1] == 'pending_name' for col in columns)
has_pending_description = any(col[1] == 'pending_description' for col in columns)
has_pending_category = any(col[1] == 'pending_category' for col in columns)
has_has_pending_update = any(col[1] == 'has_pending_update' for col in columns)

if not has_pending_name:
    print("\n添加 pending_name 列...")
    cursor.execute('ALTER TABLE clubs ADD COLUMN pending_name VARCHAR(100)')
    conn.commit()
    print("pending_name 列已添加")

if not has_pending_description:
    print("\n添加 pending_description 列...")
    cursor.execute('ALTER TABLE clubs ADD COLUMN pending_description TEXT')
    conn.commit()
    print("pending_description 列已添加")

if not has_pending_category:
    print("\n添加 pending_category 列...")
    cursor.execute('ALTER TABLE clubs ADD COLUMN pending_category VARCHAR(50)')
    conn.commit()
    print("pending_category 列已添加")

if not has_has_pending_update:
    print("\n添加 has_pending_update 列...")
    cursor.execute('ALTER TABLE clubs ADD COLUMN has_pending_update BOOLEAN DEFAULT 0')
    conn.commit()
    print("has_pending_update 列已添加")

print("\n数据库更新完成!")
conn.close()