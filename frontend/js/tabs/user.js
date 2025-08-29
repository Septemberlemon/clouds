import {API_BASE_URL} from "../config.js";
import {getAuthHeader, checkLoginStatus} from "../main.js";


const createForm = document.getElementById("create-user-form");
const msgBox = document.getElementById("user-message");
const filterForm = document.getElementById("filter-user-form");
const listEl = document.getElementById("filtered-users");

// 字符串转bool类型
function asBoolOrNull(string) {
    if (string.toLowerCase() === "true") return true;
    if (string.toLowerCase() === "false") return false;
    return null
}

// 渲染用户列表
function renderUsers(users) {
    const ul = document.getElementById('filtered-users');
    ul.innerHTML = users.map(u => `
  <li class="user-item" data-name="${u.name}" data-status="${u.status}">
    <div class="row">
      <span class="name">${u.name}</span>
      <span class="meta">
        创建：${u.created_at} · 账户数：${u.num_accounts}
        <span class="status-badge" data-status="${u.status}"></span>
      </span>
      <button class="btn ban-btn ${u.status ? 'danger' : 'success'}"
              data-action="${u.status ? 'ban' : 'unban'}">
        ${u.status ? '封禁' : '解封'}
      </button>
    </div>
  </li>
`).join('');

}

// 事件委托：点击封禁/解封
document.getElementById('filtered-users').addEventListener('click', async (e) => {
    const btn = e.target.closest('.ban-btn');
    if (!btn) return;

    const li = btn.closest('.user-item');
    const name = li?.dataset.name;
    if (!name) return;

    const oldStatus = li.dataset.status === "true";    // true=正常, false=封禁
    if (!confirm(`确定${oldStatus ? "封禁" : "解封"}用户 ${name} ?`)) return;

    try {
        const res = await fetch(
            `${API_BASE_URL}/users/${oldStatus ? "ban-user" : "unban-user"}?name=${encodeURIComponent(name)}`,
            {method: 'POST', headers: getAuthHeader()} // 复用你的 getAuthHeader
        );
        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || `${oldStatus ? "封禁" : "解封"}失败 (${res.status})`);
        }

        // === UI 同步：切换状态 ===
        const newStatus = !oldStatus;
        li.dataset.status = String(newStatus);

        // 状态徽章只改 data-status，CSS 自动换文案与颜色
        const badge = li.querySelector('.status-badge');
        if (badge) badge.dataset.status = String(newStatus);

        // 按钮文案与颜色
        btn.textContent = newStatus ? "封禁" : "解封";
        btn.classList.toggle('danger', newStatus);  // 正常 -> 可执行“封禁”=> 红
        btn.classList.toggle('success', !newStatus); // 封禁 -> 可执行“解封”=> 绿

        alert(`${oldStatus ? "封禁" : "解封"} ${name} 成功！`);
    } catch (err) {
        alert(err.message || `${oldStatus ? "封禁" : "解封"}失败！`);
    }
});


// 筛选用户的函数
async function searchCreators() {
    if (!checkLoginStatus()) return;

    const name = document.getElementById("filter-user-name").value;
    const status_string = document.getElementById("filter-user-status").value;
    const dateBegin = document.getElementById("filter-user-date-begin").value;
    const dateEnd = document.getElementById("filter-user-date-end").value;

    const params = new URLSearchParams();

    if (name) params.append("name", name);
    const status = asBoolOrNull(status_string);
    if (status != null) params.append("status", status_string.toLowerCase());
    if (dateBegin) params.append("date_begin", dateBegin);
    if (dateEnd) params.append("date_end", dateEnd);

    const url = `${API_BASE_URL}/users/search?${params.toString()}`;

    try {
        const response = await fetch(
            url,
            {
                method: "POST",
                headers: {
                    ...getAuthHeader(),
                }
            }
        )
        const data = await response.json().catch(() => [])
        if (!response.ok) throw new Error(data.detail || `HTTP error: ${response.status}`);
        renderUsers(data);
    } catch (err) {
        console.log("搜索失败", err);
        renderUsers([]);
    }
}

// 将筛选用户的函数挂到筛选按钮上
filterForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    await searchCreators();
});

// 创建用户的状态栏函数
function setMsg(text, ok = true) {
    if (!msgBox) return;
    msgBox.textContent = text || "";
    msgBox.style.color = ok ? "#065f46" : "#b91c1c";
}

// 创建用户的函数
async function createCreator() {
    if (!checkLoginStatus()) return;
    const username = document.getElementById("cu-username").value;
    const password = document.getElementById("cu-password").value;
    try {
        setMsg("正在创建");
        const response = await fetch(
            `${API_BASE_URL}/users/create`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    ...getAuthHeader(),
                },
                body: JSON.stringify({
                    creator_name: username,
                    creator_password: password,
                })
            }
        )
        const data = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(data.detail || `HTTP : ${response.status}`);
        setMsg("创建成功！");
        createForm.reset();
        await searchCreators();
    } catch (err) {
        setMsg(err.message || "创建失败", false);
    }
}

// 将创建用户的函数挂到创建按钮上
createForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    await createCreator();
})
