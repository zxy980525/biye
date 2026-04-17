from app import app
from flask import session

with app.test_client() as client:
    # 测试管理员登录
    response = client.post('/login', data={
        'username': 'admin',
        'password': '123456'
    }, follow_redirects=True)
    
    print('登录响应状态码:', response.status_code)
    print('登录响应数据:', response.data.decode('utf-8')[:500])
    
    # 测试访问社团列表
    response = client.get('/clubs')
    print('\n社团列表响应状态码:', response.status_code)
    print('社团列表响应数据:', response.data.decode('utf-8')[:1000])