# -*- coding: utf-8 -*-
"""
数据库初始化脚本 (SQLite 版本)
自动创建数据库表和初始数据
"""
from app import app, db, User, Club, ClubMember
from werkzeug.security import generate_password_hash

def init_database():
    """初始化 SQLite 数据库"""
    print('=' * 60)
    print('社团管理系统 - 数据库初始化 (SQLite)')
    print('=' * 60)
    print()
    
    with app.app_context():
        # 创建所有表
        print('正在创建数据库表...')
        db.create_all()
        print('[OK] 数据库表创建成功')
        
        # 检查是否已有管理员账户
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            # 创建默认管理员
            print('正在创建默认管理员账户...')
            admin_password = generate_password_hash('admin123')
            new_admin = User(
                username='admin',
                password=admin_password,
                email='admin@club.edu.cn',
                real_name='系统管理员',
                role='admin',
                student_id='ADMIN001'
            )
            db.session.add(new_admin)
            db.session.commit()
            print('[OK] 默认管理员账户创建成功 (用户名：admin, 密码：admin123)')
        else:
            print('[INFO] 管理员账户已存在，跳过创建')
        
        # 检查是否已有示例社团
        club = Club.query.filter_by(name='计算机协会').first()
        if not club:
            print('正在创建示例社团...')
            new_club = Club(
                name='计算机协会',
                description='专注于计算机技术学习与交流的社团',
                category='学术科技',
                founder_id=1,
                member_count=1,
                status='approved'  # 设置为已批准状态
            )
            db.session.add(new_club)
            db.session.commit()
            
            # 添加社团成员关系
            member = ClubMember(
                club_id=new_club.id,
                user_id=1,
                role='president',
                status='approved'  # 设置为已批准状态
            )
            db.session.add(member)
            db.session.commit()
            print('[OK] 示例社团创建成功')
        else:
            print('[INFO] 示例社团已存在，跳过创建')
        
        print()
        print('=' * 60)
        print('数据库初始化完成!')
        print('=' * 60)
        print()
        print('数据库文件位置：instance/club_management.db')
        print()
        print('现在可以运行：py app.py')
        print('访问地址：http://localhost:5000')
        print('默认账户：admin / admin123')
        print()

if __name__ == '__main__':
    init_database()
