# 社团管理系统

一个基于 Flask + MySQL 的社团管理系统，具有美观的界面和完整的功能。

## 功能特点

-  用户管理（增加、删除学生）
-  社团通知发布与管理
-  社团管理（创建、查看社团）
-  活动管理
-  多角色权限控制（系统管理员、社团负责人、普通成员、访客）
-  美观的现代化 UI 设计
-  响应式布局，支持移动端

## 技术栈

- **前端**: HTML5, CSS3, JavaScript
- **后端**: Python 3.8+, Flask
- **数据库**: MySQL 5.7+

## 安装步骤

### 1. 环境准备

确保已安装：
- Python 3.8 或更高版本
- MySQL 5.7 或更高版本

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置数据库

编辑 `config.py` 文件，修改数据库配置：

```python
MYSQL_HOST = 'localhost'
MYSQL_PORT = 3306
MYSQL_USER = 'root'
MYSQL_PASSWORD = '你的 MySQL 密码'
MYSQL_DATABASE = 'club_management'
```

### 4. 初始化数据库

**重要**: 在运行此命令前，请确保 MySQL 服务已启动

```bash
python init_db.py
```

此命令会：
- 创建数据库 `club_management`
- 创建所有必要的表
- 插入默认管理员账户（用户名：admin, 密码：admin123）
- 插入示例社团数据

### 5. 运行应用

```bash
python app.py
```

应用将在 http://localhost:5000 启动

## 默认账户

- **用户名**: admin
- **密码**: admin123
- **角色**: 系统管理员

## 系统角色说明

### 系统管理员 (admin)
- 管理所有用户（添加、删除学生）
- 管理所有社团
- 发布和删除所有通知
- 查看系统统计数据

### 社团负责人 (manager)
- 管理自己社团的成员
- 发布社团通知
- 组织社团活动

### 普通成员 (member)
- 查看社团信息
- 参加社团活动
- 接收通知

### 访客 (guest)
- 浏览公开信息
- 注册账户

## 主要功能

### 1. 学生管理
- 添加新学生账户
- 设置学生角色（普通成员/社团负责人）
- 删除学生账户（软删除）

### 2. 通知管理
- 发布社团通知
- 置顶重要通知
- 删除通知
- 按类型分类（公告、活动、社团、系统）

### 3. 社团管理
- 查看社团列表
- 查看社团详情
- 查看社团成员
- 查看社团活动

## 目录结构

```
club-management-system/
 app.py                 # Flask 主应用
 config.py             # 配置文件
 init_db.py           # 数据库初始化脚本
 requirements.txt     # Python 依赖
 static/
    css/
       style.css   # 样式文件
    js/
        main.js     # JavaScript 文件
 templates/          # HTML 模板
    base.html
    index.html
    login.html
    dashboard.html
    students.html
    notifications.html
    clubs.html
    club_detail.html
 scripts/           # 工具脚本
```

## 部署上线

### 使用 Gunicorn 部署（Linux/Mac）

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### 使用 Waitress 部署（Windows）

```bash
pip install waitress
waitress-serve --port=5000 app:app
```

### Nginx 反向代理配置示例

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 常见问题

### 1. 数据库连接失败
- 检查 MySQL 服务是否启动
- 确认数据库配置信息正确
- 检查防火墙设置

### 2. 模块导入错误
- 确保已安装所有依赖：`pip install -r requirements.txt`
- 检查 Python 版本是否符合要求

### 3. 端口被占用
- 修改 `app.py` 中的端口号
- 或关闭占用 5000 端口的程序

## 开发计划

- [ ] 完善活动报名功能
- [ ] 添加文件上传功能
- [ ] 实现消息通知系统
- [ ] 添加数据统计图表
- [ ] 支持更多自定义配置

## 许可证

本项目仅供学习和课程设计使用。

## 技术支持

如有问题，请检查：
1. 日志文件获取错误信息
2. 数据库连接状态
3. 浏览器控制台错误信息
