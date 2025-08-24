// API基础URL，根据实际部署环境修改
const API_BASE_URL = 'http://43.134.124.245:8000';

// 检查登录状态
function checkLoginStatus() {
    const token = localStorage.getItem('token');
    if (!token) {
        // 未登录，跳转到登录页
        window.location.href = 'login.html';
        return false;
    }

    // 检查token是否过期（简单实现，假设token有效期为1小时）
    const loginTime = localStorage.getItem('login_time');
    if (loginTime) {
        const loginDate = new Date(loginTime);
        const currentDate = new Date();
        const hoursPassed = (currentDate - loginDate) / (1000 * 60 * 60);

        if (hoursPassed > 1) {
            // token已过期，清除登录信息并跳转到登录页
            showTokenExpiredMessage();
            return false;
        }
    }

    return true;
}

// 显示token过期消息并登出
function showTokenExpiredMessage() {
    alert('您的登录已过期，请重新登录');
    logout();
}

// 获取认证头
function getAuthHeader() {
    const token = localStorage.getItem('token');
    const tokenType = localStorage.getItem('token_type') || 'bearer';
    return {
        'Authorization': `${tokenType} ${token}`
    };
}

// 切换标签页
function showTab(tab) {
    document.querySelectorAll('.tab').forEach(s => s.style.display = 'none');
    document.getElementById('tab-' + tab).style.display = '';
}

// 用户管理：新建用户
document.getElementById('create-user-form').onsubmit = async function (e) {
    e.preventDefault();

    // 检查登录状态
    if (!checkLoginStatus()) return;

    const username = this.username.value.trim();
    const password = this.password.value.trim();

    try {
        // 调用后端接口创建用户
        const response = await fetch(`${API_BASE_URL}/token/create-creator`, {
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

// 备份包管理：筛选
async function filterBackups() {
    // 检查登录状态
    if (!checkLoginStatus()) return;
    try {
        // 这里应调用后端接口获取备份包列表并筛选
        // 由于后端API可能尚未实现，这里使用模拟数据
        // 实际项目中应替换为真实API调用，例如：
        // const response = await fetch(`${API_BASE_URL}/backups?filter=${encodeURIComponent(keyword)}`, {
        //     headers: getAuthHeader()
        // });
        // const data = await response.json();
        let request = API_BASE_URL + "/account/search"
        debugger;
        // 获取输入框的数据
        const country = document.getElementById('account-country').value;
        const beginDate = document.getElementById('account-begin-date').value;
        const endDate = document.getElementById('account-end-date').value;
        const username = document.getElementById('account-search-name').value;
        const phone = document.getElementById('account-phone').value;

        console.log('Country:', country);
        console.log('Begin Date:', beginDate);
        console.log('End Date:', endDate);
        console.log('Username:', username);
        console.log('Phone:', phone);

        // 模拟数据
        // const dummy = ['backup-20230801.zip', 'backup-20230802.zip', 'test.zip'];
        // const filtered = dummy.filter(name => name.includes(keyword));
        //
        // const ul = document.getElementById('backup-list');
        // ul.innerHTML = '';
        // filtered.forEach(name => {
        //     const li = document.createElement('li');
        //     li.textContent = name;
        //     ul.appendChild(li);
        // });
    } catch (error) {
        console.error('获取备份包列表错误:', error);
    }
}

// 余料库管理：批量导入
document.getElementById('import-material-form').onsubmit = async function (e) {
    e.preventDefault();

    // 检查登录状态
    if (!checkLoginStatus()) return;

    const lines = this.batch.value.trim().split('\n').map(l => l.trim()).filter(Boolean);

    try {
        // 这里应调用后端接口批量导入
        // 由于后端API可能尚未实现，这里使用模拟数据
        // 实际项目中应替换为真实API调用，例如：
        // const response = await fetch(`${API_BASE_URL}/materials/import`, {
        //     method: 'POST',
        //     headers: {
        //         'Content-Type': 'application/json',
        //         ...getAuthHeader()
        //     },
        //     body: JSON.stringify({ items: lines })
        // });
        // if (response.ok) {
        //     // 处理成功响应
        // }

        // 模拟成功导入
        const ul = document.getElementById('material-list');
        lines.forEach(item => {
            const li = document.createElement('li');
            li.textContent = item;
            ul.appendChild(li);
        });
        this.reset();
    } catch (error) {
        console.error('批量导入错误:', error);
    }
};

// 账号统计：模拟数据
async function loadStats() {
    // 检查登录状态
    if (!checkLoginStatus()) return;

    try {
        // 这里应调用后端接口获取统计数据
        // 由于后端API可能尚未实现，这里使用模拟数据
        // 实际项目中应替换为真实API调用，例如：
        // const response = await fetch(`${API_BASE_URL}/stats`, {
        //     headers: getAuthHeader()
        // });
        // const data = await response.json();

        // 模拟数据
        const dummy = [
            {date: '2024-08-01', count: 12},
            {date: '2024-08-02', count: 8},
            {date: '2024-08-03', count: 15},
        ];

        const tbody = document.getElementById('stats-table');
        tbody.innerHTML = '';
        dummy.forEach(row => {
            const tr = document.createElement('tr');
            tr.innerHTML = `<td>${row.date}</td><td>${row.count}</td>`;
            tbody.appendChild(tr);
        });
    } catch (error) {
        console.error('获取统计数据错误:', error);
    }
}

// 退出登录
function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('token_type');
    localStorage.removeItem('username');
    window.location.href = 'login.html';
}

// 检查是否为root用户
function isRootUser() {
    const username = localStorage.getItem('username');
    return username === 'root';
}

// 初始化
document.addEventListener('DOMContentLoaded', function () {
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
        if (isRootUser()) {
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

    // 初始化页面
    showTab('user');
    filterBackups();
    loadStats();
});

// 添加退出登录事件监听
document.getElementById('logout-button')?.addEventListener('click', logout);
