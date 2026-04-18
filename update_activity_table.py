import sqlite3
import os

# 数据库文件路径
db_path = 'club_management.db'

# 检查数据库文件是否存在
if not os.path.exists(db_path):
    print(f"数据库文件 {db_path} 不存在")
    exit(1)

# 连接数据库
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 检查activities表是否存在
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='activities';")
if not cursor.fetchone():
    print("activities表不存在")
    conn.close()
    exit(1)

# 检查approval_status列是否存在
cursor.execute("PRAGMA table_info(activities);")
columns = [column[1] for column in cursor.fetchall()]

if 'approval_status' not in columns:
    print("添加approval_status列...")
    try:
        cursor.execute('ALTER TABLE activities ADD COLUMN approval_status TEXT DEFAULT "pending"')
        conn.commit()
        print("approval_status列添加成功")
    except Exception as e:
        print(f"添加列失败: {e}")
        conn.rollback()
else:
    print("approval_status列已存在")

# 关闭连接
conn.close()
print("操作完成")