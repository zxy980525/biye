import sqlite3
import os

# 查找所有可能的数据库文件
db_files = ['club.db', 'club_management.db', 'instance/club_management.db']
for f in db_files:
    if os.path.exists(f):
        print(f"找到数据库文件: {f}")
        conn = sqlite3.connect(f)
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(notifications)")
        columns = cursor.fetchall()
        print(f"  notifications 表结构:")
        for col in columns:
            print(f"    {col[1]} ({col[2]})")
        has_status = any(col[1] == 'status' for col in columns)
        print(f"  有 status 列: {has_status}")
        conn.close()
        print()