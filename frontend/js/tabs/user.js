import {checkLoginStatus, getAuthHeader} from "../main.js";
import {API_BASE_URL} from "../config.js";


// 用户管理：新建用户
document.getElementById('create-user-form').onsubmit = async function (e) {
    e.preventDefault();

    // 检查登录状态
    if (!checkLoginStatus()) return;

    const username = this.username.value.trim();
    const password = this.password.value.trim();

    try {
        // 调用后端接口创建用户
        const response = await fetch(`${API_BASE_URL}/users/create`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                ...getAuthHeader()
            },
            body: JSON.stringify({
                creator_name: username,
                creator_password: password
            })
        });

        if (response.ok) {
            document.getElementById('user-message').textContent = `已成功创建用户：${username}`;
            this.reset();
        } else {
            const errorData = await response.json();
            document.getElementById('user-message').textContent = `创建用户失败：${errorData.detail || '未知错误'}`;
        }
    } catch (error) {
        console.error('创建用户错误:', error);
        document.getElementById('user-message').textContent = '创建用户请求失败，请检查网络连接';
    }
};
