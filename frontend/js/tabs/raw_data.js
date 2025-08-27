import {API_BASE_URL} from "../config.js";
import {getAuthHeader, checkLoginStatus} from "../main.js";


// 筛选余料库的函数
async function filterRawData() {
    if (!checkLoginStatus()) return;
    try {
        let params = new URLSearchParams();
        const type = document.getElementById("raw-data-type").value;
        const isUsed = document.getElementById("raw-data-is-used").value;
        const ownerName = document.getElementById("raw-data-owner-name").value;
        const rawData = document.getElementById("raw-data-data").value;
        if (rawData) params.append("data", rawData);
        if (type) params.append("dtype", type);
        if (isUsed) params.append("is_used", isUsed);
        if (ownerName) params.append("owner_name", ownerName);
        let request = `${API_BASE_URL}/raw-data/search?${params.toString()}`;
        if (request.endsWith('?')) request = request.slice(0, -1);
        const response = await fetch(
            request,
            {headers: getAuthHeader()});
        const data = await response.json();
        const ul = document.getElementById('raw-data-list');
        ul.innerHTML = "";
        data.forEach(
            rawData => {
                const li = document.createElement("li");
                li.textContent = `${rawData.data} ${rawData.type} ${rawData.owner_id} ${rawData.is_used}`;
                ul.appendChild(li);
            }
        )

    } catch (err) {
        console.log("获取余料库列表时发生错误：", err);
    }
}

// 将筛选余料库的函数挂到按钮上
document.getElementById("filter-raw-data").addEventListener("click", filterRawData)
