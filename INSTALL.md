#  安装说明（SQLite 版本 - 无需 MySQL）

##  已完成的修改

系统已改为使用 **SQLite** 数据库，无需安装 MySQL！

##  需要手动完成的步骤

### 步骤 1：安装 Python（如果未安装）

1. 访问 https://www.python.org/downloads/
2. 下载 Python 3.8 或更高版本
3. **重要**：安装时勾选 "Add Python to PATH"
4. 完成安装

### 步骤 2：安装依赖

打开命令行（PowerShell 或 CMD），进入项目目录：
```bash
cd "E:\Trae CN\ai 作业 4\club-management-system"
```

然后运行：
```bash
pip install -r requirements.txt
```

### 步骤 3：初始化数据库

```bash
python init_db.py
```

这会创建 SQLite 数据库文件并初始化数据。

### 步骤 4：启动应用

```bash
python app.py
```

### 步骤 5：访问系统

打开浏览器访问：http://localhost:5000

登录：
- 用户名：admin
- 密码：admin123

##  快速验证

安装完成后，运行以下命令测试：

```bash
# 检查 Python 版本
python --version

# 检查依赖是否安装成功
pip list | findstr Flask

# 初始化数据库
python init_db.py

# 启动应用
python app.py
```

##  SQLite 的优势

-  **零配置**：无需安装数据库服务
-  **便携**：数据存储在 `instance/club_management.db` 文件中
-  **易用**：开箱即用，适合学习和开发
-  **可靠**：ACID 兼容，数据安全可靠

##  数据库管理

### 查看数据库文件
位置：`instance/club_management.db`

### 重置数据库
删除 `instance/club_management.db` 文件，然后重新运行：
```bash
python init_db.py
```

### 使用 SQLite 工具查看数据
推荐工具：
- DB Browser for SQLite: https://sqlitebrowser.org/
- SQLiteStudio: https://sqlitestudio.pl/

##  常见问题

### 1. "python" 命令不存在
**解决方法**：
- 重新安装 Python，确保勾选 "Add Python to PATH"
- 或使用完整路径：`C:\Python39\python.exe`

### 2. pip 安装依赖失败
**解决方法**：
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. 端口 5000 被占用
**解决方法**：
编辑 `app.py`，修改最后一行：
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # 改为 5001 端口
```

##  需要帮助？

如果遇到问题，请检查：
1. Python 版本 >= 3.8
2. 所有依赖已正确安装
3. 没有端口冲突
4. 查看命令行输出的错误信息

##  完成！

系统启动后，你将看到一个美观的社团管理系统界面，可以：
- 管理学生（增删改查）
- 发布社团通知
- 管理社团信息
- 查看社团活动
- 多角色权限控制

祝你使用愉快！
