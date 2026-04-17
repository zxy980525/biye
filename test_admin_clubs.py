from app import app, db, Club, User
from flask import session

with app.app_context():
    # 模拟管理员会话
    test_session = {
        'user_id': 1,  # 管理员ID
        'username': 'admin',
        'user_role': 'admin',
        'real_name': '管理员'
    }
    
    # 测试管理员社团查询
    if test_session['user_role'] == 'admin':
        print('测试管理员社团查询...')
        clubs = Club.query.filter_by(is_active=True).all()
        print(f'查询到的社团数量: {len(clubs)}')
        for club in clubs:
            print(f'社团: {club.name}, 状态: {club.status}, is_active: {club.is_active}')
    
    # 测试普通成员社团查询
    test_session_member = {
        'user_id': 2,
        'username': '123',
        'user_role': 'member',
        'real_name': '测试用户'
    }
    
    if test_session_member['user_role'] == 'member':
        print('\n测试普通成员社团查询...')
        clubs = Club.query.filter_by(is_active=True, status='approved').all()
        print(f'查询到的社团数量: {len(clubs)}')
        for club in clubs:
            print(f'社团: {club.name}, 状态: {club.status}, is_active: {club.is_active}')