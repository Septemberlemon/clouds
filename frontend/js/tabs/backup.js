import {API_BASE_URL} from "../config.js"
import {checkLoginStatus, getAuthHeader} from "../main.js";

// 备份包管理：筛选
async function filterBackups() {
    // 检查登录状态
    if (!checkLoginStatus()) return;
    try {
        let params = new URLSearchParams();
        // 获取输入框的数据
        const country = document.getElementById('account-country').value;
        const beginDate = document.getElementById('account-begin-date').value;
        const endDate = document.getElementById('account-end-date').value;
        const username = document.getElementById('account-search-name').value;
        const phone = document.getElementById('account-phone').value;
        if (country) params.append("country", country);
        if (beginDate) params.append("date-begin", beginDate);
        if (endDate) params.append("date-end", endDate);
        if (username) params.append("search-name", username);
        if (phone) params.append("phone", phone);
        let request = `${API_BASE_URL}/account/search?${params.toString()}`;
        if (request.endsWith('?')) request = request.slice(0, -1);
        const response = await fetch(
            request,
            {headers: getAuthHeader()});
        const data = await response.json();
        const ul = document.getElementById('backup-list');
        ul.innerHTML = "";
        data.forEach(
            account => {
                const li = document.createElement("li");
                li.classList.add("account-item");
                li.textContent = `${account.country} ${account.phone} ${account.password} ${account.date} ${account.creator_name}`
                li.addEventListener("click", () => {
                    li.classList.toggle("selected");
                });
                ul.appendChild(li);
            }
        )
    } catch (error) {
        console.error('获取备份包列表错误:', error);
    }
}

document.getElementById("filter-backup").addEventListener("click", filterBackups);

// 全选按钮的功能
const selectAllButton = document.getElementById("select-all-backup");
selectAllButton.addEventListener("click", selectAllBackups);

async function selectAllBackups() {
    let text = selectAllButton.textContent;
    let selectAll = text === "全选";
    const allBackups = document.querySelectorAll("li.account-item");
    allBackups.forEach(backup => {
        selectAll ? backup.classList.add("selected") : backup.classList.remove("selected");
    })
    selectAllButton.textContent = selectAll ? "全不选" : "全选";
}
