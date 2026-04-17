from app import app, db, User

with app.app_context():
    user = User.query.filter_by(username='123').first()
    if user:
        print('用户信息：')
        print(f'ID: {user.id}')
        print(f'用户名: {user.username}')
        print(f'真实姓名: {user.real_name}')
        print(f'学号: {user.student_id}')
        print(f'邮箱: {user.email}')
        print(f'手机号: {user.phone}')
        print(f'角色: {user.role}')
        print(f'创建时间: {user.created_at}')
        print(f'状态: "活跃" if user.is_active else "禁用"')
    else:
        print('用户123不存在')
