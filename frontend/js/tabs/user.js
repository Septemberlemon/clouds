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
    listEl.innerHTML = "";
    if (!Array.isArray(users) || users.length < 1) {
        const li = document.createElement("li");
        li.textContent = "没有匹配的用户";
        listEl.appendChild(li);
        return;
    }

    users.forEach((user) => {
        const li = document.createElement("li");
        const statusText = user.status ? "正常" : "封禁中";
        const created = user.created_at;
        li.innerHTML = `
         <div class="row">
            <strong>${user.name}</strong>
            <span style="font-size:12px;padding:2px 8px;border-radius:999px;border:1px solid ${
            user.status ? "#10b981" : "#ef4444"
        };color:${user.status ? "#065f46" : "#7f1d1d"};background:${
            user.status ? "rgba(16,185,129,.08)" : "rgba(239,68,68,.08)"
        }">${statusText}</span>
        </div>
        <div class="row" style="font-size:13px;color:#4b5563">
            <span>创建于：${created || "-"}</span>
            <span>账号数：${user.num_accounts ?? 0}</span>
        </div>
        `
        listEl.appendChild(li);
    })
}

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
