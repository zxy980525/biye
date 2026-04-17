from app import app, db, User
from werkzeug.security import check_password_hash

with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    print('管理员密码哈希:', admin.password)
    print('密码123456是否正确:', check_password_hash(admin.password, '123456'))
    print('密码123是否正确:', check_password_hash(admin.password, '123'))