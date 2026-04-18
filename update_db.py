import sqlite3
conn = sqlite3.connect('club_management.db')
cursor = conn.cursor()
cursor.execute('ALTER TABLE notifications ADD COLUMN status VARCHAR(20) DEFAULT "approved"')
conn.commit()
print('已添加 status 列')
conn.close()