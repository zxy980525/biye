from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime
import os
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

db = SQLAlchemy(app)

# 数据模型
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    role = db.Column(db.Enum('admin', 'manager', 'member', 'guest'), default='guest')
    student_id = db.Column(db.String(50))
    real_name = db.Column(db.String(50))
    gender = db.Column(db.Enum('male', 'female', 'other'))
    avatar = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.now)
    is_active = db.Column(db.Boolean, default=True)

class Club(db.Model):
    __tablename__ = 'clubs'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50))
    founder_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.now)
    logo = db.Column(db.String(255))
    member_count = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)

class ClubMember(db.Model):
    __tablename__ = 'club_members'
    id = db.Column(db.Integer, primary_key=True)
    club_id = db.Column(db.Integer, db.ForeignKey('clubs.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    role = db.Column(db.Enum('president', 'vice_president', 'secretary', 'member'), default='member')
    joined_at = db.Column(db.DateTime, default=datetime.now)
    is_active = db.Column(db.Boolean, default=True)

class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True)
    club_id = db.Column(db.Integer, db.ForeignKey('clubs.id'))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    type = db.Column(db.Enum('system', 'club', 'activity', 'announcement'), default='announcement')
    is_pinned = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    view_count = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)

class Activity(db.Model):
    __tablename__ = 'activities'
    id = db.Column(db.Integer, primary_key=True)
    club_id = db.Column(db.Integer, db.ForeignKey('clubs.id'), nullable=False)
    organizer_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    location = db.Column(db.String(200))
    start_time = db.Column(db.DateTime)
    end_time = db.Column(db.DateTime)
    max_participants = db.Column(db.Integer)
    current_participants = db.Column(db.Integer, default=0)
    status = db.Column(db.Enum('planned', 'ongoing', 'completed', 'cancelled'), default='planned')
    created_at = db.Column(db.DateTime, default=datetime.now)
    is_active = db.Column(db.Boolean, default=True)

class ActivityParticipant(db.Model):
    __tablename__ = 'activity_participants'
    id = db.Column(db.Integer, primary_key=True)
    activity_id = db.Column(db.Integer, db.ForeignKey('activities.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    registered_at = db.Column(db.DateTime, default=datetime.now)
    status = db.Column(db.Enum('registered', 'attended', 'absent', 'cancelled'), default='registered')

# 登录验证装饰器
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'warning')
            return redirect(url_for('login'))
        if session.get('user_role') != 'admin':
            flash('权限不足', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# 路由
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            if not user.is_active:
                flash('账户已被禁用', 'error')
                return redirect(url_for('login'))
            
            session['user_id'] = user.id
            session['username'] = user.username
            session['user_role'] = user.role
            session['real_name'] = user.real_name
            
            flash('登录成功', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('用户名或密码错误', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('已退出登录', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_clubs = []
    notifications = []
    
    if session['user_role'] == 'admin':
        all_users = User.query.all()
        all_clubs = Club.query.all()
        return render_template('dashboard.html', 
                             user_count=len(all_users),
                             club_count=len(all_clubs),
                             role='admin')
    elif session['user_role'] == 'manager':
        user_id = session['user_id']
        memberships = ClubMember.query.filter_by(user_id=user_id, is_active=True).all()
        user_clubs = [Club.query.get(m.club_id) for m in memberships]
        notifications = Notification.query.filter_by(user_id=user_id, is_active=True).order_by(Notification.created_at.desc()).limit(5).all()
    else:
        user_id = session['user_id']
        memberships = ClubMember.query.filter_by(user_id=user_id, is_active=True).all()
        user_clubs = [Club.query.get(m.club_id) for m in memberships]
        notifications = Notification.query.filter_by(user_id=user_id, is_active=True).order_by(Notification.created_at.desc()).limit(5).all()
    
    return render_template('dashboard.html', 
                         user_clubs=user_clubs,
                         notifications=notifications,
                         role=session['user_role'])

@app.route('/students')
@admin_required
def student_list():
    page = request.args.get('page', 1, type=int)
    students = User.query.filter(User.role.in_(['member', 'manager'])).paginate(page=page, per_page=10)
    return render_template('students.html', students=students)

@app.route('/students/add', methods=['POST'])
@admin_required
def add_student():
    username = request.form.get('username')
    password = request.form.get('password')
    real_name = request.form.get('real_name')
    student_id = request.form.get('student_id')
    email = request.form.get('email')
    role = request.form.get('role', 'member')
    
    if User.query.filter_by(username=username).first():
        flash('用户名已存在', 'error')
        return redirect(url_for('student_list'))
    
    new_user = User(
        username=username,
        password=generate_password_hash(password),
        real_name=real_name,
        student_id=student_id,
        email=email,
        role=role
    )
    
    db.session.add(new_user)
    db.session.commit()
    
    flash('学生添加成功', 'success')
    return redirect(url_for('student_list'))

@app.route('/students/delete/<int:id>')
@admin_required
def delete_student(id):
    user = User.query.get_or_404(id)
    user.is_active = False
    db.session.commit()
    flash('学生已删除', 'success')
    return redirect(url_for('student_list'))

@app.route('/notifications')
@login_required
def notification_list():
    notifications = Notification.query.filter_by(is_active=True).order_by(Notification.is_pinned.desc(), Notification.created_at.desc()).all()
    return render_template('notifications.html', notifications=notifications)

@app.route('/notifications/add', methods=['POST'])
@login_required
def add_notification():
    title = request.form.get('title')
    content = request.form.get('content')
    notification_type = request.form.get('type', 'announcement')
    is_pinned = request.form.get('is_pinned') == 'on'
    
    notification = Notification(
        title=title,
        content=content,
        type=notification_type,
        is_pinned=is_pinned,
        user_id=session['user_id']
    )
    
    db.session.add(notification)
    db.session.commit()
    
    flash('通知发布成功', 'success')
    return redirect(url_for('notification_list'))

@app.route('/notifications/delete/<int:id>')
@admin_required
def delete_notification(id):
    notification = Notification.query.get_or_404(id)
    notification.is_active = False
    db.session.commit()
    flash('通知已删除', 'success')
    return redirect(url_for('notification_list'))

@app.route('/clubs')
@login_required
def club_list():
    clubs = Club.query.filter_by(is_active=True).all()
    return render_template('clubs.html', clubs=clubs)


@app.route('/clubs/add', methods=['GET', 'POST'])
@login_required
def add_club():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        category = request.form.get('category')
        
        if not name:
            flash('社团名称不能为空', 'error')
            return redirect(url_for('club_list'))
        
        new_club = Club(
            name=name,
            description=description,
            category=category,
            founder_id=session['user_id'],
            member_count=1
        )
        
        db.session.add(new_club)
        db.session.commit()
        
        # 自动将创建者添加为社长
        founder_member = ClubMember(
            club_id=new_club.id,
            user_id=session['user_id'],
            role='president'
        )
        db.session.add(founder_member)
        db.session.commit()
        
        flash('社团创建成功！', 'success')
        return redirect(url_for('club_list'))
    
    return render_template('add_club.html')

@app.route('/clubs/delete/<int:id>')
@admin_required
def delete_club(id):
    club = Club.query.get_or_404(id)
    club.is_active = False
    db.session.commit()
    flash('社团已删除', 'success')
    return redirect(url_for('club_list'))

@app.route('/clubs/<int:id>')
@login_required
def club_detail(id):
    club = Club.query.get_or_404(id)
    members = ClubMember.query.filter_by(club_id=id, is_active=True).all()
    activities = Activity.query.filter_by(club_id=id, is_active=True).order_by(Activity.start_time.desc()).all()
    return render_template('club_detail.html', club=club, members=members, activities=activities)

@app.route('/clubs/join/<int:id>')
@login_required
def join_club(id):
    '''学生加入社团'''
    club = Club.query.get_or_404(id)
    user_id = session['user_id']
    
    # 检查是否已经是成员
    existing_member = ClubMember.query.filter_by(club_id=id, user_id=user_id, is_active=True).first()
    if existing_member:
        flash('你已经是该社团成员了', 'warning')
        return redirect(url_for('club_detail', id=id))
    
    # 添加成员关系
    new_member = ClubMember(
        club_id=id,
        user_id=user_id,
        role='member'
    )
    db.session.add(new_member)
    
    # 更新社团成员数
    club.member_count += 1
    
    db.session.commit()
    flash(f'成功加入{club.name}！', 'success')
    return redirect(url_for('club_detail', id=id))

@app.route('/clubs/quit/<int:id>')
@login_required
def quit_club(id):
    '''退出社团'''
    club = Club.query.get_or_404(id)
    user_id = session['user_id']
    
    # 查找成员关系
    member = ClubMember.query.filter_by(club_id=id, user_id=user_id, is_active=True).first()
    if member:
        # 如果是社长，不允许退出（需要先转让）
        if member.role == 'president':
            flash('社长不能退出社团，请先转让社长职位', 'error')
            return redirect(url_for('club_detail', id=id))
        
        member.is_active = False
        club.member_count -= 1
        db.session.commit()
        flash(f'已退出{club.name}', 'info')
    
    return redirect(url_for('club_detail', id=id))

@app.route('/clubs/<int:id>/members')
@login_required
def club_members(id):
    '''查看社团成员列表'''
    club = Club.query.get_or_404(id)
    members = ClubMember.query.filter_by(club_id=id, is_active=True).all()
    return render_template('club_members.html', club=club, members=members)


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)


