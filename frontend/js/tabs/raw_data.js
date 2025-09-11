import {API_BASE_URL} from "../config.js";
import {getAuthHeader, checkLoginStatus} from "../main.js";


// 清空筛选列表的函数
function clearRawDataList() {
    const label = document.querySelector("#filter-raw-data-num");
    if (label) label.remove()
    const ul = document.getElementById("raw-data-list");
    ul.innerHTML = '';
}

// 将清空筛选列表的函数挂到清空按钮上
document.getElementById("clear-raw-data-list").addEventListener("click", clearRawDataList)

// 筛选余料库的函数
async function filterRawData() {
    if (!checkLoginStatus()) return;
    try {
        let params = new URLSearchParams();
        const type = document.getElementById("raw-data-type").value;
        const status = document.getElementById("raw-data-status").value;
        const ownerName = document.getElementById("raw-data-owner-name").value;
        const rawData = document.getElementById("raw-data-data").value;
        if (rawData) params.append("data", rawData);
        if (type) params.append("dtype", type);
        if (status) params.append("status", status);
        if (ownerName) params.append("owner_name", ownerName);
        let request = `${API_BASE_URL}/raw-data/search?${params.toString()}`;
        if (request.endsWith('?')) request = request.slice(0, -1);
        const response = await fetch(
            request,
            {headers: getAuthHeader()});
        const data = await response.json();
        clearRawDataList();
        const ul = document.getElementById('raw-data-list');
        const dataLength = data.length;
        const numLabel = document.createElement("label");
        numLabel.textContent = `总数量：${dataLength}`;
        numLabel.setAttribute("id", "filter-raw-data-num");
        ul.parentElement.insertBefore(numLabel, ul);
        data.forEach(
            rawData => {
                const li = document.createElement("li");
                li.textContent = `${rawData.data} ${rawData.status} ${rawData.owner_id}`;
                ul.appendChild(li);
            }
        )

    } catch (err) {
        console.log("获取余料库列表时发生错误：", err);
    }
}

// 将筛选余料库的函数挂到按钮上
document.getElementById("filter-raw-data").addEventListener("click", filterRawData);


/** ========= 上传：fetch 版本 ========= */
const fileInput = document.getElementById("upload-file");
const uploadBtn = document.getElementById("upload-btn");
const barWrap = document.getElementById("upload-progress-wrap");
const bar = document.getElementById("upload-progress");

function setProgress(pct) {
    barWrap.style.display = "block";
    bar.style.width = `${pct}%`;
}

// 可选：选择文件后清空进度
fileInput.addEventListener("change", () => {
    bar.style.width = "0%";
    barWrap.style.display = "none";
});

async function uploadFile() {
    if (!checkLoginStatus()) return;

    const f = fileInput.files?.[0];
    if (!f) {
        alert("请先选择文件");
        return;
    }

    // 简单大小/类型校验（按需调整）
    const MAX = 20 * 1024 * 1024; // 20MB
    if (f.size > MAX) {
        alert("文件过大");
        return;
    }

    const fd = new FormData();
    // 字段名必须叫 "data" —— 对应后端 UploadFile 参数名
    fd.append("data", f, f.name);

    try {
        uploadBtn.disabled = true;
        uploadBtn.textContent = "上传中...";
        setProgress(20);

        const res = await fetch(`${API_BASE_URL}/raw-data/upload-data`, {
            method: "POST",
            headers: {...getAuthHeader()}, // 别手动设 Content-Type
            body: fd
        });

        setProgress(80);

        const json = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(json.detail || json.message || `HTTP ${res.status}`);

        setProgress(100);
        alert(json.message || "上传成功");

        // 上传成功后，刷新列表（复用你的筛选逻辑）
        await filterRawData();

    } catch (e) {
        alert(`上传失败：${e.message || e}`);
    } finally {
        uploadBtn.disabled = false;
        uploadBtn.textContent = "上传";
        setTimeout(() => {
            barWrap.style.display = "none";
            bar.style.width = "0%";
        }, 800);
    }
}

uploadBtn.addEventListener("click", uploadFile);

const downloadBtn = document.getElementById("download-raw-data")

async function downloadRawData() {
    const allRawData = document.querySelectorAll("#raw-data-list li")
    const textList = Array.from(allRawData).map(li => li.textContent.split(' ').slice(0, -2).join(' '));
    if (textList.length < 1) {
        alert("列表为空！");
        return;
    }
    const finalText = textList.join("\n");
    const blob = new Blob([finalText], {type: 'text/plain;charset=utf-8'});
    const fileName = document.getElementById("raw-data-status").value + new Date().toLocaleString().replaceAll(/[:/]/g, "-") + ".txt";
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = fileName;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(a.href);
}

downloadBtn.addEventListener("click", downloadRawData)

const resetRawDataStatusBtn = document.getElementById("reset-raw-data-status");

async function resetRawDataStatus() {
    // if (!confirm(`确定${oldStatus ? "封禁" : "解封"}用户 ${name} ?`)) return;
    if (!confirm(`确定重置当前界面所有余料为未使用？`)) return;
    const allRawData = document.querySelectorAll("#raw-data-list li");
    const textList = Array.from(allRawData)
        .map(li => {
            return {
                raw_data: li.textContent.split(' ').slice(0, -2).join(' '),
                new_status: "未取走"
            }
        });
    if (textList.length < 1) {
        alert("列表为空！");
        return;
    }
    const request = `${API_BASE_URL}/raw-data/reset-status-batch`;
    const response = await fetch(
        request,
        {
            method: "PATCH",
            headers: {
                ...getAuthHeader(),
                "Content-Type": "application/json",
            },
            body: JSON.stringify(textList),
        }
    );
    const data = await response.json();
    if (data.message === "余料备注刷新成功") alert("余料备注刷新成功");
    clearRawDataList();
}

resetRawDataStatusBtn.addEventListener("click", resetRawDataStatus);

// 删除接口
const deleteRawDataBtn = document.getElementById("delete-raw-date");

async function deleteRawData() {
    if (!checkLoginStatus()) return;
    if (!confirm("确认删除当前界面所有余料？删除后无法恢复")) return;
    const allRawData = document.querySelectorAll("#raw-data-list li");
    const body = Array.from(allRawData).map(li => {
        return {
            raw_data: li.textContent.split(' ').slice(0, -2).join(" "),
            status: li.textContent.split(' ').slice(-2, -1)[0],
            owner_id: li.textContent.split(" ").slice(-1)[0],
        }
    })
    const request = `${API_BASE_URL}/raw-data/delete-raw-data`;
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
}

deleteRawDataBtn.addEventListener("click", deleteRawData);
