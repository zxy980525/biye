#  快速启动指南（SQLite 版本 - 无需 MySQL）

## 方式一：一键启动（推荐）

```powershell
.\start.ps1
```

## 方式二：手动启动

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 初始化数据库
```bash
python init_db.py
```

这会自动创建 SQLite 数据库文件并初始化数据。

### 3. 启动应用
```bash
python app.py
```

访问：http://localhost:5000

## 默认账户
- 用户名：admin
- 密码：admin123

## 主要功能
 学生管理（增删学生）
 社团通知发布
 社团管理
 多角色权限控制

## 系统要求
- Python 3.8+
- **无需 MySQL，使用 SQLite 数据库**

## SQLite 优势
-  无需安装数据库服务
-  零配置，开箱即用
-  数据存储在单个文件中
-  适合学习和小型项目

## 数据库文件位置
`instance/club_management.db`

如需重置数据库，删除此文件后重新运行 `python init_db.py` 即可。
