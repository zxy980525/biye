# 社团管理系统 - 快速启动脚本
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "   社团管理系统 - 快速启动向导" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# 检查 Python 是否安装
Write-Host "正在检查 Python 环境..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host " Python 环境：$pythonVersion" -ForegroundColor Green
} catch {
    Write-Host " 未检测到 Python 环境，请先安装 Python 3.8+" -ForegroundColor Red
    exit 1
}

# 检查 MySQL 是否运行
Write-Host "正在检查 MySQL 服务..." -ForegroundColor Yellow
try {
    $mysqlService = Get-Service -Name "MySQL*" -ErrorAction SilentlyContinue
    if ($mysqlService -and $mysqlService.Status -eq "Running") {
        Write-Host " MySQL 服务正在运行" -ForegroundColor Green
    } else {
        Write-Host " MySQL 服务未运行，请先启动 MySQL 服务" -ForegroundColor Yellow
        Write-Host "  按任意键继续（如果 MySQL 已通过其他方式启动）..." -ForegroundColor Gray
        $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    }
} catch {
    Write-Host " 未检测到 MySQL 服务，请确保 MySQL 已安装并启动" -ForegroundColor Yellow
}

# 安装依赖
Write-Host ""
Write-Host "正在安装 Python 依赖..." -ForegroundColor Yellow
try {
    pip install -r requirements.txt -q
    Write-Host " 依赖安装完成" -ForegroundColor Green
} catch {
    Write-Host " 依赖安装失败" -ForegroundColor Red
    exit 1
}

# 配置数据库
Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "   数据库配置" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "请确保 MySQL 已启动，并配置以下信息："
Write-Host ""

$mysqlHost = Read-Host "MySQL 主机地址 (默认：localhost)"
if ([string]::IsNullOrWhiteSpace($mysqlHost)) { $mysqlHost = "localhost" }

$mysqlPort = Read-Host "MySQL 端口 (默认：3306)"
if ([string]::IsNullOrWhiteSpace($mysqlPort)) { $mysqlPort = "3306" }

$mysqlUser = Read-Host "MySQL 用户名 (默认：root)"
if ([string]::IsNullOrWhiteSpace($mysqlUser)) { $mysqlUser = "root" }

$mysqlPassword = Read-Host "MySQL 密码" -AsSecureString
$mysqlPasswordPlain = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
    [Runtime.InteropServices.Marshal]::SecureStringToBSTR($mysqlPassword)
)

Write-Host ""
Write-Host "正在更新配置文件..." -ForegroundColor Yellow

# 更新 config.py
$configContent = Get-Content "config.py" -Raw
$configContent = $configContent -replace "MYSQL_HOST = '.*'", "MYSQL_HOST = '$mysqlHost'"
$configContent = $configContent -replace "MYSQL_PORT = int\(os.environ.get\('MYSQL_PORT'\) or \d+\)", "MYSQL_PORT = int(os.environ.get('MYSQL_PORT') or $mysqlPort)"
$configContent = $configContent -replace "MYSQL_USER = '.*'", "MYSQL_USER = '$mysqlUser'"
$configContent = $configContent -replace "MYSQL_PASSWORD = '.*'", "MYSQL_PASSWORD = '$mysqlPasswordPlain'"
$configContent | Out-File -FilePath "config.py" -Encoding UTF8

Write-Host " 配置文件已更新" -ForegroundColor Green

# 初始化数据库
Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "   数据库初始化" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

$initDb = Read-Host "是否初始化数据库？(y/n, 默认：n)"
if ($initDb -eq "y" -or $initDb -eq "Y") {
    Write-Host "正在初始化数据库..." -ForegroundColor Yellow
    try {
        python init_db.py
        Write-Host " 数据库初始化完成" -ForegroundColor Green
    } catch {
        Write-Host " 数据库初始化失败" -ForegroundColor Red
    }
}

# 启动应用
Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "   启动应用" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "正在启动社团管理系统..." -ForegroundColor Yellow
Write-Host "访问地址：http://localhost:5000" -ForegroundColor Green
Write-Host "默认管理员账户：admin / admin123" -ForegroundColor Green
Write-Host ""
Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Gray
Write-Host ""

python app.py
