#  推送到 Gitee 仓库指南

##  已完成的步骤

- [x] 本地 Git 仓库已初始化
- [x] .gitignore 已创建（排除数据库、缓存等文件）
- [x] 所有文件已添加并提交

##  接下来的步骤

### 步骤 1：在 Gitee 创建仓库

1. 访问：https://gitee.com/new
2. 填写仓库信息：
   - **仓库名称**：club-management-system
   - **仓库介绍**：社团管理系统（基于 Flask + SQLite）
   - **编程语言**：Python
   - **README**： 勾选"使用 README 初始化仓库"
   - **.gitignore**：选择 Python
3. 点击"创建"按钮

### 步骤 2：复制仓库地址

创建完成后，复制仓库地址，格式如下：
```
https://gitee.com/你的用户名/club-management-system.git
```

或 SSH 地址：
```
git@gitee.com:你的用户名/club-management-system.git
```

### 步骤 3：推送代码到 Gitee

#### 方法 A：使用 HTTPS（推荐新手）

```bash
# 添加远程仓库（替换为你的仓库地址）
git remote add origin https://gitee.com/你的用户名/club-management-system.git

# 推送到 Gitee
git push -u origin master
```

输入 Gitee 的用户名和密码即可推送。

#### 方法 B：使用 SSH（更安全）

```bash
# 生成 SSH 密钥（如果已有可跳过）
ssh-keygen -t rsa -b 4096 -C "your_email@example.com"

# 查看公钥内容
type $env:USERPROFILE\.ssh\id_rsa.pub

# 复制公钥内容，添加到 Gitee：
# Gitee -> 设置 -> SSH 公钥 -> 添加公钥

# 添加远程仓库
git remote add origin git@gitee.com:你的用户名/club-management-system.git

# 推送
git push -u origin master
```

### 步骤 4：验证推送

在 Gitee 仓库页面查看代码是否已上传成功。

##  常用 Git 命令

```bash
# 查看状态
git status

# 查看提交历史
git log

# 添加文件
git add .

# 提交更改
git commit -m "提交信息"

# 推送到远程
git push

# 拉取最新代码
git pull
```

##  注意事项

1. **不要上传数据库文件**
   - 已在 .gitignore 中排除 instance/ 目录
   - 数据库文件包含用户数据，不应公开

2. **敏感信息保护**
   - 如果配置文件包含密码，建议使用环境变量
   - 或将敏感配置单独保存，不提交到仓库

3. **仓库可见性**
   - 课程设计建议设置为**私有仓库**
   - 避免代码被他人查看

##  完成！

推送成功后，你的代码就保存到 Gitee 了！

可以在任何地方克隆仓库：
```bash
git clone https://gitee.com/你的用户名/club-management-system.git
```
