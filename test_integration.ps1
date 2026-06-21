# 前后端联调测试脚本
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "乡医智守 - 前后端联调测试" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 1. 测试后端健康检查
Write-Host "1. 测试后端健康检查..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8080/api/v1/health" -Method Get
    Write-Host "   ✅ 后端健康: $($health.status) (版本: $($health.version))" -ForegroundColor Green
} catch {
    Write-Host "   ❌ 后端健康检查失败: $_" -ForegroundColor Red
    exit 1
}

# 2. 测试登录接口
Write-Host "`n2. 测试登录接口..." -ForegroundColor Yellow
try {
    $loginBody = @{ username = "doctor1"; password = "password123" } | ConvertTo-Json
    $loginResponse = Invoke-RestMethod -Uri "http://localhost:8080/api/v1/auth/login" -Method Post -Body $loginBody -ContentType "application/json"
    $token = $loginResponse.access_token
    Write-Host "   ✅ 登录成功，Token: $($token.Substring(0,30))..." -ForegroundColor Green
} catch {
    Write-Host "   ❌ 登录失败: $_" -ForegroundColor Red
    exit 1
}

# 3. 测试创建会话
Write-Host "`n3. 测试创建会话..." -ForegroundColor Yellow
try {
    $headers = @{ Authorization = "Bearer $token" }
    $sessionResponse = Invoke-RestMethod -Uri "http://localhost:8080/api/v1/consultation/sessions" -Method Post -Headers $headers -ContentType "application/json"
    $sessionId = $sessionResponse.id
    Write-Host "   ✅ 创建会话成功: Session ID = $sessionId" -ForegroundColor Green
} catch {
    Write-Host "   ❌ 创建会话失败: $_" -ForegroundColor Red
    exit 1
}

# 4. 测试获取会话列表
Write-Host "`n4. 测试获取会话列表..." -ForegroundColor Yellow
try {
    $sessions = Invoke-RestMethod -Uri "http://localhost:8080/api/v1/consultation/sessions" -Method Get -Headers $headers
    Write-Host "   ✅ 获取会话列表成功，共 $($sessions.Count) 个会话" -ForegroundColor Green
} catch {
    Write-Host "   ❌ 获取会话列表失败: $_" -ForegroundColor Red
}

# 5. 测试前端页面
Write-Host "`n5. 测试前端页面..." -ForegroundColor Yellow
try {
    $frontendResponse = Invoke-WebRequest -Uri "http://localhost:3000" -UseBasicParsing
    Write-Host "   ✅ 前端页面访问正常 (状态码: $($frontendResponse.StatusCode))" -ForegroundColor Green
} catch {
    Write-Host "   ❌ 前端页面访问失败: $_" -ForegroundColor Red
}

# 6. 测试 CORS
Write-Host "`n6. 测试 CORS 配置..." -ForegroundColor Yellow
try {
    $corsHeaders = @{
        "Origin" = "http://localhost:3000"
        "Access-Control-Request-Method" = "POST"
    }
    $corsResponse = Invoke-WebRequest -Uri "http://localhost:8080/api/v1/health" -Method Options -Headers $corsHeaders -UseBasicParsing
    $allowOrigin = $corsResponse.Headers["Access-Control-Allow-Origin"]
    if ($allowOrigin -eq "http://localhost:3000") {
        Write-Host "   ✅ CORS 配置正确" -ForegroundColor Green
    } else {
        Write-Host "   ⚠️  CORS 可能需要调整: $allowOrigin" -ForegroundColor Yellow
    }
} catch {
    Write-Host "   ⚠️  CORS 测试失败（可能正常）: $_" -ForegroundColor Yellow
}

# 总结
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "✅ 前后端联调测试完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📝 测试账号信息:" -ForegroundColor Cyan
Write-Host "   用户名: doctor1" -ForegroundColor White
Write-Host "   密码: password123" -ForegroundColor White
Write-Host ""
Write-Host "🌐 访问地址:" -ForegroundColor Cyan
Write-Host "   前端: http://localhost:3000" -ForegroundColor White
Write-Host "   后端: http://localhost:8080" -ForegroundColor White
Write-Host "   API文档: http://localhost:8080/docs" -ForegroundColor White
Write-Host ""
Write-Host "🔌 WebSocket 测试:" -ForegroundColor Cyan
Write-Host "   URL: ws://localhost:8080/ws/consultation/$sessionId?token=$($token.Substring(0,20))..." -ForegroundColor White
Write-Host ""
