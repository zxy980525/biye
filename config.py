import os

class Config:
    """应用配置类"""
    # 密钥密钥，用于 session 加密
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'club-management-secret-key-2026'
    
    # SQLite 数据库配置（不需要 MySQL）
    basedir = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'club_management.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    # 每页显示的数据条数
    POSTS_PER_PAGE = 10
    
    # 上传文件配置
    UPLOAD_FOLDER = os.path.join(basedir, 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
