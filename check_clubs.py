from app import app, db, Club

with app.app_context():
    clubs = Club.query.all()
    print('社团数量:', len(clubs))
    for club in clubs:
        print(f'ID: {club.id}, 名称: {club.name}, 状态: {club.status}, is_active: {club.is_active}')