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
        const label = document.querySelector("#filter-backups-num");
        if (label) label.remove()
        const dataLength = data.length;
        const numLabel = document.createElement("label");
        numLabel.textContent = `总数量：${dataLength}`;
        numLabel.setAttribute("id", "filter-backups-num")
        const ul = document.getElementById('backup-list');
        ul.parentElement.insertBefore(numLabel, ul);
        ul.innerHTML = "";
        data.forEach(
            (account, i) => {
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

// 下载备份包的函数
const downloadBackupButton = document.getElementById("download-backup");
downloadBackupButton.addEventListener("click", downloadBackups);

async function downloadBackups() {
    const allSelectedBackups = document.querySelectorAll("li.account-item.selected");
    const selectedBackupsData = Array.from(allSelectedBackups).map(li => {
        const text = li.textContent;
        const params = text.split(" ");
        return {
            name: params[4],
            date: params[3],
            country: params[0],
            phone: params[1],
            password: params[2],
        }
    });
    const temp = JSON.stringify(selectedBackupsData);
    const response = await fetch(
        `${API_BASE_URL}/account/download-backups`,
        {
            method: "POST",
            headers: {
                ...getAuthHeader(),
                "Content-Type": "application/json",
            },
            body: JSON.stringify(selectedBackupsData),
        }
    );
    const data = await response.json();
    // data.link is the link to download
    const a = document.createElement("a");
    a.href = data.link;
    a.download = "";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
}
