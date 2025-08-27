// 切换标签页
import {API_BASE_URL} from "./config.js";

function showTab(tab) {
    document.querySelectorAll('.tab').forEach(s => s.style.display = 'none');
    document.getElementById('tab-' + tab).style.display = '';
}

// 点击导航按钮切换界面
document.addEventListener('DOMContentLoaded', () => {
    // 获取所有的导航按钮
    const navButtons = document.querySelectorAll('.nav-button');

    // 为每个按钮添加点击事件监听器
    navButtons.forEach(button => {
        button.addEventListener('click', () => {
            // 从 data-tab 属性中获取要显示的tab名称
            const tabName = button.dataset.tab;
            // 调用我们的私有函数
            showTab(tabName);
        });
    });
});

// 退出登陆
function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('token_type');
    localStorage.removeItem('username');
    window.location.href = './html/login.html';
}

// 将退出登陆挂到对应按钮上
document.getElementById('logout-button')?.addEventListener('click', logout);

// 检查登录状态
export function checkLoginStatus() {
    const token = localStorage.getItem('token');
    if (!token) {
        // 未登录，跳转到登录页
        window.location.href = './html/login.html';
        return false;
    }

    // 检查token是否过期（简单实现，假设token有效期为1小时）
    const loginTime = localStorage.getItem('login_time');
    if (loginTime) {
        const loginDate = new Date(loginTime);
        const currentDate = new Date();
        const hoursPassed = (currentDate - loginDate) / (1000 * 60 * 60);

        if (hoursPassed > 24 * 7) {
            // token已过期，清除登录信息并跳转到登录页
            alert('您的登录已过期，请重新登录');
            logout();
            return false;
        }
    }

    return true;
}

// 获取认证头
export function getAuthHeader() {
    const token = localStorage.getItem('token');
    const tokenType = localStorage.getItem('token_type') || 'bearer';
    return {
        'Authorization': `${tokenType} ${token}`
    };
}

// 检查是否为root用户
async function isRootUser() {
    const response = await fetch(
        `${API_BASE_URL}/users/is-root`,
        {headers: getAuthHeader()});
    return await response.json();
}

// 初始化
document.addEventListener('DOMContentLoaded', async function () {
    // 检查登录状态
    if (!checkLoginStatus()) return;

    // 显示用户名
    const username = localStorage.getItem('username');
    if (username) {
        const userInfoElement = document.getElementById('user-info');
        if (userInfoElement) {
            userInfoElement.textContent = `当前用户: ${username}`;
        }
    }

    // 根据用户角色控制用户管理功能的显示
    const createUserSection = document.getElementById('create-user-section');
    if (createUserSection) {
        if (await isRootUser()) {
            createUserSection.style.display = '';
        } else {
            createUserSection.style.display = 'none';
            // 为非root用户显示提示信息
            const userTabContent = document.getElementById('tab-user');
            if (userTabContent) {
                const noPermissionMsg = document.createElement('p');
                noPermissionMsg.textContent = '只有root用户才能创建新用户';
                noPermissionMsg.className = 'permission-notice';
                userTabContent.appendChild(noPermissionMsg);
            }
        }
    }
    //
    // // 初始化页面
    // showTab('user');
});
