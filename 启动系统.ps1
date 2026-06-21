# 乡医智守 - 系统启动脚本

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  乡医智守 - 系统启动" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# 检查 Docker
Write-Host "[1/4] 检查 Docker 服务..." -ForegroundColor Yellow
$dockerRunning = docker ps 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "  ❌ Docker 未运行，请先启动 Docker Desktop" -ForegroundColor Red
    Write-Host ""
    Read-Host "按回车键退出"
    exit 1
}
Write-Host "  ✅ Docker 正在运行" -ForegroundColor Green
Write-Host ""

# 启动数据库
Write-Host "[2/4] 启动数据库（PostgreSQL + Redis）..." -ForegroundColor Yellow
docker-compose up -d
if ($LASTEXITCODE -ne 0) {
    Write-Host "  ❌ 数据库启动失败" -ForegroundColor Red
    Write-Host ""
    Read-Host "按回车键退出"
    exit 1
}
Write-Host "  ✅ 数据库已启动" -ForegroundColor Green
Write-Host ""

# 等待数据库就绪
Write-Host "  等待数据库就绪..." -ForegroundColor Cyan
Start-Sleep -Seconds 3
Write-Host ""

# 启动后端
Write-Host "[3/4] 启动后端（FastAPI）..." -ForegroundColor Yellow
Write-Host "  正在启动后端服务器..." -ForegroundColor Cyan

$backendPath = Join-Path $PSScriptRoot "backend"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$backendPath'; Write-Host '🚀 后端服务器启动中...' -ForegroundColor Green; python -m uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload"

Write-Host "  ✅ 后端启动命令已执行（新窗口）" -ForegroundColor Green
Write-Host "  等待后端就绪..." -ForegroundColor Cyan
Start-Sleep -Seconds 5

# 检查后端是否就绪
$maxRetries = 10
$retryCount = 0
$backendReady = $false

while ($retryCount -lt $maxRetries -and -not $backendReady) {
    $retryCount++
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8080/api/v1/health" -TimeoutSec 2 -UseBasicParsing -ErrorAction SilentlyContinue
        if ($response.StatusCode -eq 200) {
            $backendReady = $true
            Write-Host "  ✅ 后端已就绪" -ForegroundColor Green
        }
    }
    catch {
        # 忽略错误，继续重试
    }
    
    if (-not $backendReady) {
        Write-Host "  ⏳ 等待后端启动... ($retryCount/$maxRetries)" -ForegroundColor Cyan
        Start-Sleep -Seconds 2
    }
}

if (-not $backendReady) {
    Write-Host "  ⚠️  后端启动超时，但继续启动前端" -ForegroundColor Yellow
    Write-Host "  请检查后端窗口是否有错误" -ForegroundColor Yellow
}
Write-Host ""

# 启动前端
Write-Host "[4/4] 启动前端（Next.js）..." -ForegroundColor Yellow
Write-Host "  正在启动前端服务器..." -ForegroundColor Cyan

$frontendPath = Join-Path $PSScriptRoot "frontend"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$frontendPath'; Write-Host '🚀 前端服务器启动中...' -ForegroundColor Green; pnpm dev"

Write-Host "  ✅ 前端启动命令已执行（新窗口）" -ForegroundColor Green
Write-Host ""

# 完成
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  ✅ 系统启动完成！" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "📌 访问地址：" -ForegroundColor Yellow
Write-Host "  前端：http://localhost:3000" -ForegroundColor Cyan
Write-Host "  后端：http://localhost:8080" -ForegroundColor Cyan
Write-Host ""

Write-Host "📌 测试账号：" -ForegroundColor Yellow
Write-Host "  用户名：doctor1" -ForegroundColor Cyan
Write-Host "  密码：password123" -ForegroundColor Cyan
Write-Host ""

Write-Host "📌 注意事项：" -ForegroundColor Yellow
Write-Host "  1. 后端和前端在新窗口中运行" -ForegroundColor White
Write-Host "  2. 等待 10-20 秒让服务完全启动" -ForegroundColor White
Write-Host "  3. 如果登录失败，检查后端窗口是否有错误" -ForegroundColor White
Write-Host "  4. 关闭时请关闭所有窗口" -ForegroundColor White
Write-Host ""

Write-Host "🎉 现在可以打开浏览器访问 http://localhost:3000 了！" -ForegroundColor Green
Write-Host ""

Read-Host "按回车键关闭此窗口"
