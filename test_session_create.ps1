# 测试会话创建接口

Write-Host "测试会话创建接口..." -ForegroundColor Yellow
Write-Host ""

# 1. 先登录获取 token
Write-Host "[1/2] 登录获取 token..." -ForegroundColor Cyan
$loginBody = @{
    username = "doctor1"
    password = "password123"
} | ConvertTo-Json

try {
    $loginResponse = Invoke-RestMethod -Uri "http://localhost:8080/api/v1/auth/login" `
        -Method POST `
        -ContentType "application/json" `
        -Body $loginBody
    
    $token = $loginResponse.access_token
    Write-Host "✅ 登录成功，token: $($token.Substring(0, 20))..." -ForegroundColor Green
    Write-Host ""
} catch {
    Write-Host "❌ 登录失败: $_" -ForegroundColor Red
    exit 1
}

# 2. 创建会话
Write-Host "[2/2] 创建会话..." -ForegroundColor Cyan
try {
    $headers = @{
        "Authorization" = "Bearer $token"
        "Content-Type" = "application/json"
    }
    
    $sessionResponse = Invoke-RestMethod -Uri "http://localhost:8080/api/v1/consultation/sessions" `
        -Method POST `
        -Headers $headers
    
    Write-Host "✅ 会话创建成功！" -ForegroundColor Green
    Write-Host "会话ID: $($sessionResponse.id)" -ForegroundColor Cyan
    Write-Host "状态: $($sessionResponse.status)" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "🎉 后端接口正常！现在可以刷新浏览器测试了。" -ForegroundColor Green
} catch {
    Write-Host "❌ 创建会话失败: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "错误详情:" -ForegroundColor Yellow
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}
