// 登录页面的JavaScript逻辑

// API基础URL，根据实际部署环境修改
const API_BASE_URL = 'http://backend1.yunznkj.com/api';

// 登录表单提交处理
document.getElementById('login-form').addEventListener('submit', async function (e) {
    e.preventDefault();

    // 获取表单数据
    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value.trim();

    // 清除之前的错误信息
    const errorElement = document.getElementById('login-error');
    errorElement.style.display = 'none';
    errorElement.textContent = '';

    // 获取登录按钮并显示加载状态
    const loginButton = document.querySelector('.login-button');
    const originalButtonText = loginButton.textContent;
    loginButton.textContent = '登录中...';
    loginButton.disabled = true;

    try {
        // 调用登录API
        const response = await fetch(`${API_BASE_URL}/token/get-token`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                name: username,
                password: password
            })
        });

        // 处理响应
        if (response.ok) {
            const data = await response.json();
            // 保存token到localStorage
            localStorage.setItem('token', data.access_token);
            localStorage.setItem('token_type', data.token_type);
            localStorage.setItem('username', username);
            localStorage.setItem('login_time', new Date().toISOString());

            // 显示成功消息
            showSuccess('登录成功，正在跳转...');

            // 延迟跳转，让用户看到成功消息
            setTimeout(() => {
                // 登录成功，跳转到主页
                window.location.href = 'index.html';
            }, 1000);
        } else {
            // 登录失败，显示错误信息
            const errorData = await response.json();
            showError(errorData.detail || '登录失败，请检查用户名和密码');

            // 恢复按钮状态
            loginButton.textContent = originalButtonText;
            loginButton.disabled = false;
        }
    } catch (error) {
        // 网络错误或其他异常
        showError('登录请求失败，请检查网络连接或稍后重试');
        console.error('登录错误:', error);

        // 恢复按钮状态
        loginButton.textContent = originalButtonText;
        loginButton.disabled = false;
    }
});

// 显示错误信息
function showError(message) {
    const errorElement = document.getElementById('login-error');
    errorElement.textContent = message;
    errorElement.style.display = 'block';
    errorElement.className = 'login-error error';
}

// 显示成功信息
function showSuccess(message) {
    const errorElement = document.getElementById('login-error');
    errorElement.textContent = message;
    errorElement.style.display = 'block';
    errorElement.className = 'login-error success';
}

// 页面加载时检查是否已登录
window.addEventListener('DOMContentLoaded', function () {
    // 如果已有token，直接跳转到主页
    const token = localStorage.getItem('token');
    if (token) {
        window.location.href = 'index.html';
    }
});
