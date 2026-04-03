# 社团管理系统 - 启动脚本
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   社团管理系统 - 启动程序" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查 Python
Write-Host "[1/3] 检查 Python 环境..." -ForegroundColor Yellow
try {
    $pythonVersion = py --version 2>&1
    Write-Host "[成功] Python 已安装：$pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "[错误] 未检测到 Python" -ForegroundColor Red
    pause
    exit 1
}

# 检查数据库
Write-Host ""
Write-Host "[2/3] 检查数据库..." -ForegroundColor Yellow
if (-not (Test-Path "instance\club_management.db")) {
    Write-Host "[提示] 数据库不存在，正在初始化..." -ForegroundColor Yellow
    py init_db.py
}
Write-Host "[成功] 数据库已就绪" -ForegroundColor Green

# 启动应用
Write-Host ""
Write-Host "[3/3] 启动 Web 服务器..." -ForegroundColor Yellow
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   系统启动成功！" -ForegroundColor Green
Write-Host "   访问地址：http://localhost:5000" -ForegroundColor Green
Write-Host "   登录账户：admin / admin123" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "按 Ctrl+C 或关闭此窗口停止服务" -ForegroundColor Gray
Write-Host ""

py app.py
