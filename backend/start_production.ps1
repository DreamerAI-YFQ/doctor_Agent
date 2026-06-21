# 生产环境启动脚本（Windows PowerShell）

# ==========================================
# 方案1：单机优化（1,000 用户）
# ==========================================
Write-Host "🚀 启动生产环境（单机优化）" -ForegroundColor Green

# 使用 4 个 Worker 进程（根据 CPU 核心数）
python -m uvicorn app.main:app `
    --host 0.0.0.0 `
    --port 8080 `
    --workers 4 `
    --limit-concurrency 1000 `
    --timeout-keep-alive 30 `
    --log-level info

# 说明：
# --workers 4              → 4个进程，充分利用多核CPU
# --limit-concurrency 1000 → 每个进程最多1000并发
# --timeout-keep-alive 30  → 保持连接30秒（减少握手开销）


# ==========================================
# 方案2：使用 Gunicorn（Linux推荐，Windows不支持）
# ==========================================
# Windows 不支持 Gunicorn，使用 uvicorn 即可


# ==========================================
# 性能监控（Windows）
# ==========================================
# 查看进程
# Get-Process | Where-Object {$_.ProcessName -like "*python*"}

# 查看端口连接数
# netstat -an | Select-String "8080" | Measure-Object -Line

# 查看 CPU 使用率
# Get-Counter '\Processor(_Total)\% Processor Time'
