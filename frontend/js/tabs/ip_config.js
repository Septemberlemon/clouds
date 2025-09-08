import {API_BASE_URL} from "../config.js";
import {getAuthHeader, checkLoginStatus} from "../main.js";


// 搜索ip配置
const searchIpConfigBtn = document.getElementById("search-ip-config-btn");

async function searchIpConfig() {
    if (!checkLoginStatus()) return;
    let request = `${API_BASE_URL}/ip-config/search-ip-config`;
    const username = document.getElementById("ip-config-user-name").value;
    if (username)
        request += `?username=${username}`;
    const response = await fetch(
        request,
        {
            method: "GET",
            headers: {
                ...getAuthHeader(),
            },
        }
    );
    const data = await response.json();
    const ul = document.getElementById("ip-config-search-list");
    ul.innerHTML = "";
    data.forEach(item => {
        const li = document.createElement("li");
        li.style.whiteSpace = "pre";
        li.addEventListener("click", () => {
            li.classList.toggle("selected");
        })
        li.textContent = item["ip_config"] + "      " + item["owner_name"];
        ul.appendChild(li);
    })
}

searchIpConfigBtn.addEventListener("click", searchIpConfig);

// 全选
const selectAllBtn = document.getElementById("ip-config-select-all");

async function selectAll() {
    const selectAll = selectAllBtn.textContent === "全选";
    const allIpConfig = document.querySelectorAll("#ip-config-search-list li");
    allIpConfig.forEach(item => {
        selectAll ? item.classList.add("selected") : item.classList.remove("selected");
    });
    selectAllBtn.textContent = selectAll ? "全不选" : "全选";
}

selectAllBtn.addEventListener("click", selectAll);

// 删除ip配置
const deleteIpConfigBtn = document.getElementById("delete-ip-config-btn");

async function deleteIpConfig() {
    if (!checkLoginStatus()) return;
    const allSelectedIpConfigs = document.querySelectorAll("#ip-config-search-list li.selected");
    const body = Array.from(allSelectedIpConfigs).map(li => {
        return {
            "ip_config": li.textContent.split("      ")[0],
            "owner_name": li.textContent.split("      ")[1],
        }
    });
    const request = `${API_BASE_URL}/ip-config/delete-ip-config-batch`;
    const response = await fetch(
        request,
        {
            method: "DELETE",
            headers: {
                ...getAuthHeader(),
                "Content-Type": "application/json",
            },
            body: JSON.stringify(body),
        }
    );
    const data = await response.json();
    alert(data.message);
    await searchIpConfig();
}

deleteIpConfigBtn.addEventListener("click", deleteIpConfig);

// 上传ip配置
const uploadIpConfigBtn = document.getElementById("add-ip-config-btn");

async function uploadIpConfig() {
    if (!checkLoginStatus()) return;
    const newIpConfig = document.getElementById("new-ip-config").value;
    const username = document.getElementById("new-ip-config-user-name").value;
    let body = {"ip_config": newIpConfig};
    if (username) body["user_name"] = username;
    const request = `${API_BASE_URL}/ip-config/upload-ip-config`;
    const response = await fetch(
        request,
        {
            method: "POST",
            headers: {
                ...getAuthHeader(),
                "Content-Type": "application/json",
            },
            body: JSON.stringify(body)
        }
    );
    const data = await response.json();
    alert(data.message);
}

uploadIpConfigBtn.addEventListener("click", uploadIpConfig);


// 清空列表
document.getElementById("clear-all-ip-config").addEventListener("click", () => {
    document.getElementById("ip-config-search-list").innerHTML = "";
})
