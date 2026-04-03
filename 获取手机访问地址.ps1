# 手机访问配置工具
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "   手机访问配置工具" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# 获取 IP 地址
$ip = (Get-NetIPAddress | Where-Object {$_.AddressFamily -eq 'IPv4' -and $_.InterfaceAlias -notlike '*Loopback*'}).IPAddress | Select-Object -First 1

Write-Host "[成功] 电脑局域网 IP: $ip" -ForegroundColor Green
Write-Host ""
Write-Host "======================================" -ForegroundColor Yellow
Write-Host "   请在手机浏览器访问：" -ForegroundColor Yellow
Write-Host "======================================" -ForegroundColor Yellow
Write-Host ""
Write-Host "   http://$ip`:5000" -ForegroundColor Cyan
Write-Host ""
Write-Host "======================================" -ForegroundColor Red
Write-Host "   注意事项：" -ForegroundColor Red
Write-Host "======================================" -ForegroundColor Red
Write-Host "   1. 手机和电脑必须在同一 WiFi 网络"
Write-Host "   2. 如果无法访问，请检查防火墙设置"
Write-Host "   3. 确保 Flask 服务正在运行"
Write-Host ""
Write-Host "====================================== " -ForegroundColor Green
Write-Host "   登录信息：" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host "   用户名：admin"
Write-Host "   密码：admin123"
Write-Host ""
Write-Host "按任意键关闭此窗口..." -ForegroundColor Gray

$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
