from app import app, db, User, Club

with app.app_context():
    # 检查用户数据
    users = User.query.all()
    print('用户数量:', len(users))
    for user in users:
        print(f'ID: {user.id}, 用户名: {user.username}, 角色: {user.role}, 状态: {"活跃" if user.is_active else "禁用"}')
    
    # 检查社团数据
    clubs = Club.query.all()
    print('\n社团数量:', len(clubs))
    for club in clubs:
        print(f'ID: {club.id}, 名称: {club.name}, 状态: {club.status}, is_active: {club.is_active}, 成员数: {club.member_count}')