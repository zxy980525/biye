from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime
import os
from config import Config
from sqlalchemy.orm import joinedload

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
    status = db.Column(db.Enum('pending', 'approved', 'rejected'), default='pending')
    pending_name = db.Column(db.String(100))
    pending_description = db.Column(db.Text)
    pending_category = db.Column(db.String(50))
    has_pending_update = db.Column(db.Boolean, default=False)

    founder = db.relationship('User', backref='founded_clubs')

class ClubMember(db.Model):
    __tablename__ = 'club_members'
    id = db.Column(db.Integer, primary_key=True)
    club_id = db.Column(db.Integer, db.ForeignKey('clubs.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    role = db.Column(db.Enum('president', 'vice_president', 'secretary', 'member'), default='member')
    joined_at = db.Column(db.DateTime, default=datetime.now)
    is_active = db.Column(db.Boolean, default=True)
    status = db.Column(db.Enum('pending', 'approved', 'rejected'), default='pending')  # 申请状态
    
    # 关系定义
    user = db.relationship('User', backref='club_members')
    club = db.relationship('Club', backref='members')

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
    status = db.Column(db.Enum('pending', 'approved', 'rejected'), default='approved')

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
    approval_status = db.Column(db.Enum('pending', 'approved', 'rejected'), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.now)
    is_active = db.Column(db.Boolean, default=True)
    
    # 关系
    participants = db.relationship('ActivityParticipant', backref='activity', lazy=True)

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

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        real_name = request.form.get('real_name')
        student_id = request.form.get('student_id')
        email = request.form.get('email')
        phone = request.form.get('phone')
        
        if User.query.filter_by(username=username).first():
            flash('用户名已存在', 'error')
            return redirect(url_for('register'))
        
        if User.query.filter_by(student_id=student_id).first():
            flash('学号已被注册', 'error')
            return redirect(url_for('register'))
        
        new_user = User(
            username=username,
            password=generate_password_hash(password),
            real_name=real_name,
            student_id=student_id,
            email=email,
            phone=phone,
            role='member'
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('注册成功！请登录', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        phone = request.form.get('phone')
        
        user = User.query.filter_by(username=username, is_active=True).first()
        
        if not user:
            flash('用户不存在', 'error')
            return redirect(url_for('forgot_password'))
        
        if user.email != email:
            flash('邮箱不匹配', 'error')
            return redirect(url_for('forgot_password'))
        
        if user.phone != phone:
            flash('手机号不匹配', 'error')
            return redirect(url_for('forgot_password'))
        
        # 生成临时密码
        import random
        import string
        temp_password = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
        
        # 更新密码
        user.password = generate_password_hash(temp_password)
        db.session.commit()
        
        flash(f'密码已重置为：{temp_password}', 'info')
        return redirect(url_for('login'))
    
    return render_template('forgot_password.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('已退出登录', 'info')
    return redirect(url_for('index'))

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user_id = session.get('user_id')
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        # 可以修改的字段
        user.real_name = request.form.get('real_name')
        user.email = request.form.get('email')
        user.phone = request.form.get('phone')
        user.student_id = request.form.get('student_id')
        user.gender = request.form.get('gender')
        
        # 处理密码修改
        password = request.form.get('password')
        if password:
            user.password = generate_password_hash(password)
        
        db.session.commit()
        flash('个人信息已更新', 'success')
        return redirect(url_for('profile'))
    
    return render_template('profile.html', user=user)



@app.route('/dashboard')
@login_required
def dashboard():
    user_clubs = []
    notifications = []
    
    if session['user_role'] == 'admin':
        all_users = User.query.all()
        # 只计算已批准的社团
        approved_clubs = Club.query.filter_by(is_active=True, status='approved').all()
        return render_template('dashboard.html', 
                             user_count=len(all_users),
                             club_count=len(approved_clubs),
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
    user_id = session['user_id']

    # 检查当前用户是否是某个社团的社长
    is_president = ClubMember.query.filter_by(
        user_id=user_id,
        role='president',
        is_active=True
    ).join(Club).filter(Club.status == 'approved', Club.is_active == True).first() is not None

    if session['user_role'] == 'admin':
        notifications = Notification.query.filter_by(is_active=True).order_by(Notification.is_pinned.desc(), Notification.created_at.desc()).all()
    else:
        notifications = Notification.query.filter_by(is_active=True, status='approved').order_by(Notification.is_pinned.desc(), Notification.created_at.desc()).all()
    return render_template('notifications.html', notifications=notifications, is_club_president=is_president)

@app.route('/notifications/add', methods=['POST'])
@login_required
def add_notification():
    title = request.form.get('title')
    content = request.form.get('content')
    notification_type = request.form.get('type', 'announcement')
    is_pinned = request.form.get('is_pinned') == 'on'
    
    if session['user_role'] == 'admin':
        status = 'approved'
        flash_message = '通知发布成功'
    else:
        status = 'pending'
        flash_message = '通知已提交，等待管理员审批'
    
    notification = Notification(
        title=title,
        content=content,
        type=notification_type,
        is_pinned=is_pinned,
        user_id=session['user_id'],
        status=status
    )
    
    db.session.add(notification)
    db.session.commit()
    
    flash(flash_message, 'success')
    return redirect(url_for('notification_list'))

@app.route('/notifications/approve/<int:id>')
@admin_required
def approve_notification(id):
    notification = Notification.query.get_or_404(id)
    notification.status = 'approved'
    db.session.commit()
    flash('通知已批准', 'success')
    return redirect(url_for('notification_list'))

@app.route('/notifications/reject/<int:id>')
@admin_required
def reject_notification(id):
    notification = Notification.query.get_or_404(id)
    notification.status = 'rejected'
    notification.is_active = False
    db.session.commit()
    flash('通知已拒绝', 'success')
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
    '''根据用户角色显示不同的社团列表'''  
    print(f"用户角色: {session.get('user_role')}")
    print(f"用户ID: {session.get('user_id')}")
    
    # 管理员可以看到待审批和已批准的社团，普通用户只能看到已批准的社团，都不显示被拒绝的社团
    if session['user_role'] == 'admin':
        clubs = Club.query.filter_by(is_active=True).filter(Club.status.in_(['pending', 'approved'])).all()
        # 为每个社团计算待审批活动的数量
        for club in clubs:
            pending_activities_count = Activity.query.filter_by(
                club_id=club.id, 
                is_active=True, 
                approval_status='pending'
            ).count()
            club.pending_activities_count = pending_activities_count
    else:
        clubs = Club.query.filter_by(is_active=True, status='approved').all()
    
    print(f"查询到的社团数量: {len(clubs)}")
    for club in clubs:
        print(f"社团: {club.name}, 状态: {club.status}, is_active: {club.is_active}")
    
    return render_template('clubs.html', clubs=clubs)

@app.route('/test_clubs')
@login_required
def test_clubs():
    '''测试社团数据'''  
    clubs = Club.query.filter_by(is_active=True, status='approved').all()
    club_data = [{'id': club.id, 'name': club.name, 'status': club.status, 'is_active': club.is_active} for club in clubs]
    return jsonify({'clubs': club_data, 'count': len(clubs)})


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
        
        # 检查当前用户是否是社长
        is_president = ClubMember.query.filter_by(
            user_id=session['user_id'],
            role='president',
            is_active=True
        ).join(Club).filter(Club.status == 'approved', Club.is_active == True).first() is not None
        
        # 社长创建社团直接通过审批，普通用户创建需要审批
        status = 'approved' if is_president else 'pending'
        
        new_club = Club(
            name=name,
            description=description,
            category=category,
            founder_id=session['user_id'],
            member_count=1,
            status=status
        )
        
        db.session.add(new_club)
        db.session.commit()
        
        # 如果是社长创建的社团，直接将其添加为社长
        if status == 'approved':
            founder_member = ClubMember(
                club_id=new_club.id,
                user_id=session['user_id'],
                role='president',
                status='approved'
            )
            db.session.add(founder_member)
            db.session.commit()
            flash('社团创建成功！', 'success')
        else:
            flash('社团创建申请已提交，等待管理员审批！', 'info')
        
        return redirect(url_for('club_list'))
    
    return render_template('add_club.html')

@app.route('/clubs/approve/<int:id>')
@admin_required
def approve_club(id):
    '''管理员审批社团创建'''  
    club = Club.query.get_or_404(id)
    club.status = 'approved'
    db.session.commit()
    
    # 自动将创建者添加为社长
    founder_member = ClubMember(
        club_id=club.id,
        user_id=club.founder_id,
        role='president'
    )
    db.session.add(founder_member)
    db.session.commit()
    
    flash('社团审批通过！', 'success')
    return redirect(url_for('club_list'))

@app.route('/clubs/reject/<int:id>')
@admin_required
def reject_club(id):
    '''管理员拒绝社团创建'''  
    club = Club.query.get_or_404(id)
    club.status = 'rejected'
    db.session.commit()
    flash('社团审批已拒绝', 'info')
    return redirect(url_for('club_list'))

@app.route('/clubs/delete/<int:id>')
@admin_required
def delete_club(id):
    club = Club.query.get_or_404(id)
    club.is_active = False
    db.session.commit()
    flash('社团已解散', 'success')
    return redirect(url_for('club_list'))

@app.route('/members/remove/<int:id>')
@login_required
def remove_member(id):
    member = ClubMember.query.get_or_404(id)
    club = Club.query.get_or_404(member.club_id)
    
    # 检查权限：管理员或社长（但社长不能移除自己）
    if session['user_role'] != 'admin':
        # 检查是否是社长
        current_member = ClubMember.query.filter_by(club_id=club.id, user_id=session['user_id'], is_active=True).first()
        if not current_member or current_member.role != 'president' or member.role == 'president':
            flash('无权限执行此操作', 'error')
            return redirect(url_for('club_members', id=club.id))
    
    # 标记成员为非活跃
    member.is_active = False
    
    # 减少社团成员计数
    if club.member_count > 0:
        club.member_count -= 1
    
    db.session.commit()
    flash('成员已移除', 'success')
    return redirect(url_for('club_members', id=club.id))

@app.route('/clubs/transfer-president/<int:club_id>/<int:user_id>')
@login_required
def transfer_president(club_id, user_id):
    club = Club.query.get_or_404(club_id)
    
    # 检查当前用户是否是社长
    current_member = ClubMember.query.filter_by(club_id=club_id, user_id=session['user_id'], is_active=True).first()
    if not current_member or current_member.role != 'president':
        flash('只有社长可以转让职位', 'error')
        return redirect(url_for('club_members', id=club_id))
    
    # 检查目标用户是否是社团成员
    target_member = ClubMember.query.filter_by(club_id=club_id, user_id=user_id, is_active=True).first()
    if not target_member:
        flash('目标用户不是社团成员', 'error')
        return redirect(url_for('club_members', id=club_id))
    
    # 转让社长职位
    current_member.role = 'member'  # 当前社长变为成员
    target_member.role = 'president'  # 目标用户变为社长
    
    db.session.commit()
    flash('社长职位已成功转让', 'success')
    return redirect(url_for('club_members', id=club_id))

@app.route('/clubs/<int:id>')
@login_required
def club_detail(id):
    club = Club.query.options(joinedload(Club.founder)).get_or_404(id)
    members = ClubMember.query.filter_by(club_id=id, is_active=True).options(joinedload(ClubMember.user)).all()

    user_id = session['user_id']
    is_member = False
    member_role = None
    for m in members:
        if m.user_id == user_id and m.is_active:
            is_member = True
            member_role = m.role
            break

    # 管理员可以看到所有活动，普通用户只能看到已批准的活动
    if session['user_role'] == 'admin':
        activities = Activity.query.filter_by(club_id=id, is_active=True).options(joinedload(Activity.participants)).order_by(Activity.start_time.desc()).all()
    else:
        activities = Activity.query.filter_by(club_id=id, is_active=True, approval_status='approved').options(joinedload(Activity.participants)).order_by(Activity.start_time.desc()).all()
    
    # 检查活动时间，自动更新状态
    from datetime import datetime
    current_time = datetime.now()
    for activity in activities:
        if activity.start_time and activity.status == 'planned' and activity.start_time < current_time:
            activity.status = 'completed'
    
    # 提交更改
    db.session.commit()

    return render_template('club_detail.html', club=club, members=members, activities=activities, founder=club.founder, is_member=is_member, member_role=member_role)

@app.route('/clubs/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_club(id):
    club = Club.query.get_or_404(id)

    # 检查权限：管理员或社长
    user_id = session['user_id']
    is_admin = session['user_role'] == 'admin'
    is_president = ClubMember.query.filter_by(
        club_id=id, user_id=user_id, role='president', is_active=True
    ).first() is not None

    if not is_admin and not is_president:
        flash('无权限修改社团信息', 'error')
        return redirect(url_for('club_detail', id=id))

    if request.method == 'POST':
        new_name = request.form.get('name')
        new_description = request.form.get('description')
        new_category = request.form.get('category')

        if is_admin:
            club.name = new_name
            club.description = new_description
            club.category = new_category
            db.session.commit()
            flash('社团信息已更新', 'success')
        else:
            club.pending_name = new_name
            club.pending_description = new_description
            club.pending_category = new_category
            club.has_pending_update = True
            db.session.commit()
            flash('社团信息修改已提交，等待管理员审批', 'success')

        return redirect(url_for('club_detail', id=id))

    return render_template('edit_club.html', club=club)

@app.route('/clubs/approve-update/<int:id>')
@admin_required
def approve_club_update(id):
    club = Club.query.get_or_404(id)

    if not club.has_pending_update:
        flash('没有待审批的更新', 'error')
        return redirect(url_for('club_detail', id=id))

    club.name = club.pending_name or club.name
    club.description = club.pending_description or club.description
    club.category = club.pending_category or club.category
    club.pending_name = None
    club.pending_description = None
    club.pending_category = None
    club.has_pending_update = False
    db.session.commit()

    flash('社团信息更新已批准', 'success')
    return redirect(url_for('club_detail', id=id))

@app.route('/clubs/reject-update/<int:id>')
@admin_required
def reject_club_update(id):
    club = Club.query.get_or_404(id)

    club.pending_name = None
    club.pending_description = None
    club.pending_category = None
    club.has_pending_update = False
    db.session.commit()

    flash('社团信息更新已拒绝', 'success')
    return redirect(url_for('club_detail', id=id))

@app.route('/clubs/join/<int:id>')
@login_required
def join_club(id):
    '''学生申请加入社团'''  
    club = Club.query.get_or_404(id)
    user_id = session['user_id']
    
    # 检查是否已经是成员
    existing_member = ClubMember.query.filter_by(club_id=id, user_id=user_id, is_active=True).first()
    if existing_member:
        flash('你已经是该社团成员了', 'warning')
        return redirect(url_for('club_detail', id=id))
    
    # 添加成员关系（待审批）
    new_member = ClubMember(
        club_id=id,
        user_id=user_id,
        role='member',
        status='pending'  # 默认状态为待审批
    )
    db.session.add(new_member)
    db.session.commit()
    
    flash(f'加入{club.name}的申请已提交，等待审批！', 'info')
    return redirect(url_for('club_detail', id=id))

@app.route('/clubs/approve_member/<int:id>')
@login_required
def approve_member(id):
    '''审批加入社团申请'''  
    member = ClubMember.query.get_or_404(id)
    club = Club.query.get(member.club_id)
    
    # 检查权限（管理员或社团负责人）
    user_id = session['user_id']
    if session['user_role'] != 'admin':
        # 检查是否是社团负责人
        is_president = ClubMember.query.filter_by(
            club_id=member.club_id, 
            user_id=user_id, 
            role='president', 
            is_active=True
        ).first()
        if not is_president:
            flash('权限不足', 'error')
            return redirect(url_for('club_list'))
    
    member.status = 'approved'
    club.member_count += 1
    db.session.commit()
    flash('成员申请已批准', 'success')
    return redirect(url_for('club_members', id=member.club_id))

@app.route('/clubs/reject_member/<int:id>')
@login_required
def reject_member(id):
    '''拒绝加入社团申请'''  
    member = ClubMember.query.get_or_404(id)
    
    # 检查权限（管理员或社团负责人）
    user_id = session['user_id']
    if session['user_role'] != 'admin':
        # 检查是否是社团负责人
        is_president = ClubMember.query.filter_by(
            club_id=member.club_id, 
            user_id=user_id, 
            role='president', 
            is_active=True
        ).first()
        if not is_president:
            flash('权限不足', 'error')
            return redirect(url_for('club_list'))
    
    member.is_active = False
    db.session.commit()
    flash('成员申请已拒绝', 'info')
    return redirect(url_for('club_members', id=member.club_id))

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

@app.route('/clubs/my')
@login_required
def my_clubs():
    '''显示当前用户加入的社团'''
    user_id = session['user_id']
    
    # 查询用户加入的所有活跃社团
    memberships = ClubMember.query.filter_by(user_id=user_id, is_active=True, status='approved').all()
    club_ids = [m.club_id for m in memberships]
    clubs = Club.query.filter(Club.id.in_(club_ids), Club.is_active==True, Club.status=='approved').all()
    
    return render_template('clubs.html', clubs=clubs, active_tab='my_clubs')

@app.route('/clubs/<int:id>/members')
@login_required
def club_members(id):
    '''查看社团成员列表，包括待审批的申请'''  
    club = Club.query.get_or_404(id)
    
    # 检查权限（管理员或社团负责人）
    user_id = session['user_id']
    if session['user_role'] != 'admin':
        # 检查是否是社团负责人
        is_president = ClubMember.query.filter_by(
            club_id=id, 
            user_id=user_id, 
            role='president', 
            is_active=True
        ).first()
        if not is_president:
            flash('权限不足', 'error')
            return redirect(url_for('club_list'))
    
    # 显示所有活跃的成员（包括待审批的），预加载用户信息
    members = ClubMember.query.filter_by(club_id=id, is_active=True).options(joinedload(ClubMember.user)).all()
    return render_template('club_members.html', club=club, members=members)

@app.route('/clubs/<int:id>/activities/add', methods=['GET', 'POST'])
@login_required
def add_activity(id):
    '''发布社团活动'''  
    club = Club.query.get_or_404(id)
    
    # 检查权限（管理员或社长）
    user_id = session['user_id']
    is_admin = session['user_role'] == 'admin'
    is_president = ClubMember.query.filter_by(
        club_id=id, user_id=user_id, role='president', is_active=True
    ).first() is not None
    
    if not is_admin and not is_president:
        flash('无权限发布活动', 'error')
        return redirect(url_for('club_detail', id=id))
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        location = request.form.get('location')
        start_time = request.form.get('start_time')
        end_time = request.form.get('end_time')
        max_participants = request.form.get('max_participants', type=int)
        
        if not title:
            flash('活动标题不能为空', 'error')
            return redirect(url_for('add_activity', id=id))
        
        # 处理日期时间
        from datetime import datetime
        try:
            start_time_obj = datetime.strptime(start_time, '%Y-%m-%dT%H:%M') if start_time else None
            end_time_obj = datetime.strptime(end_time, '%Y-%m-%dT%H:%M') if end_time else None
        except ValueError:
            flash('日期时间格式错误', 'error')
            return redirect(url_for('add_activity', id=id))
        
        # 管理员发布的活动直接批准，社长发布的需要审批
        approval_status = 'approved' if is_admin else 'pending'
        
        new_activity = Activity(
            club_id=id,
            organizer_id=user_id,
            title=title,
            description=description,
            location=location,
            start_time=start_time_obj,
            end_time=end_time_obj,
            max_participants=max_participants,
            approval_status=approval_status
        )
        
        db.session.add(new_activity)
        db.session.commit()
        
        if is_admin:
            flash('活动发布成功', 'success')
        else:
            flash('活动发布申请已提交，等待管理员审批', 'info')
        
        return redirect(url_for('club_detail', id=id))
    
    return render_template('add_activity.html', club=club)

@app.route('/activities/approve/<int:id>')
@admin_required
def approve_activity(id):
    '''审批活动'''  
    activity = Activity.query.get_or_404(id)
    activity.approval_status = 'approved'
    # 保持活动状态为计划中，直到活动开始时间超过当前时间
    # 活动状态会在club_detail路由中自动更新
    db.session.commit()
    flash('活动已批准', 'success')
    return redirect(url_for('club_detail', id=activity.club_id))

@app.route('/activities/reject/<int:id>')
@admin_required
def reject_activity(id):
    '''拒绝活动'''  
    activity = Activity.query.get_or_404(id)
    activity.approval_status = 'rejected'
    activity.is_active = False
    db.session.commit()
    flash('活动已拒绝', 'info')
    return redirect(url_for('club_detail', id=activity.club_id))

@app.route('/activities/register/<int:id>')
@login_required
def register_activity(id):
    '''报名参加活动'''  
    activity = Activity.query.get_or_404(id)
    
    # 检查活动是否已批准
    if activity.approval_status != 'approved':
        flash('活动未批准，无法报名', 'error')
        return redirect(url_for('club_detail', id=activity.club_id))
    
    # 检查用户是否已经报名
    existing_participant = ActivityParticipant.query.filter_by(
        activity_id=id,
        user_id=session['user_id']
    ).first()
    
    if existing_participant:
        flash('您已经报名了该活动', 'info')
        return redirect(url_for('club_detail', id=activity.club_id))
    
    # 检查报名人数是否达到上限
    if activity.max_participants and activity.current_participants >= activity.max_participants:
        flash('活动报名人数已满', 'error')
        return redirect(url_for('club_detail', id=activity.club_id))
    
    # 创建报名记录
    new_participant = ActivityParticipant(
        activity_id=id,
        user_id=session['user_id']
    )
    
    # 更新活动当前报名人数
    activity.current_participants = activity.current_participants + 1
    
    db.session.add(new_participant)
    db.session.commit()
    
    flash('报名成功', 'success')
    return redirect(url_for('club_detail', id=activity.club_id))

@app.route('/activities/delete/<int:id>')
@login_required
def delete_activity(id):
    '''删除活动'''  
    activity = Activity.query.get_or_404(id)
    
    # 检查权限（管理员或社长）
    user_id = session['user_id']
    is_admin = session['user_role'] == 'admin'
    is_president = ClubMember.query.filter_by(
        club_id=activity.club_id, user_id=user_id, role='president', is_active=True
    ).first() is not None
    
    if not is_admin and not is_president:
        flash('无权限删除活动', 'error')
        return redirect(url_for('club_detail', id=activity.club_id))
    
    # 删除活动
    activity.is_active = False
    db.session.commit()
    
    flash('活动已删除', 'success')
    return redirect(url_for('club_detail', id=activity.club_id))


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)


