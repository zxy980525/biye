from app import app, db, User, Club, ClubMember

with app.app_context():
    print('Users:', User.query.count())
    print('Clubs:', Club.query.count())
    print('ClubMembers:', ClubMember.query.count())
    print('Active users:', User.query.filter_by(is_active=True).count())
    
    # 查看管理员账户
    admin = User.query.filter_by(role='admin').first()
    if admin:
        print('Admin user:', admin.username)
    
    # 查看社团列表
    clubs = Club.query.all()
    for club in clubs:
        print(f'Club: {club.name}, Status: {club.status}, Founder: {club.founder.real_name if club.founder else "N/A"}')
