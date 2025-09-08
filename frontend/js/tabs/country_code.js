import {API_BASE_URL, country_code_list} from "../config.js";
import {getAuthHeader, checkLoginStatus} from "../main.js";


// 加载国家代码列表
document.addEventListener("DOMContentLoaded", () => {
    const tableBody = document.getElementById("country-code-table-body");
    for (let i = 0; i < country_code_list.length; i += 5) {
        const row = document.createElement("tr");
        for (let j = 0; j < 5; j++) {
            const data = country_code_list[i + j];
            if (data) {
                const cellCountryCode = document.createElement("td");
                const cellCountryName = document.createElement("td");
                cellCountryCode.textContent = data["code"];
                cellCountryName.textContent = data["name"];
                row.append(cellCountryCode);
                row.append(cellCountryName);
                tableBody.append(row);
            } else {
                const temp1 = document.createElement("td");
                const temp2 = document.createElement("td");
                row.append(temp1);
                row.append(temp2);
                tableBody.append(row);
            }
        }
    }
})


// 搜索国家代码
const searchBtn = document.getElementById("search-country-code-btn");

async function searchCountryCode() {
    if (!checkLoginStatus()) return;
    const username = document.getElementById("country-code-user-name").value;
    let request = `${API_BASE_URL}/country-code/search-country-code`;
    if (username)
        request += `?user_name=${username}`;
    const response = await fetch(
        request,
        {
            method: "GET",
            headers: {
                ...getAuthHeader(),
            }
        }
    );
    const data = await response.json();
    const ul = document.getElementById("user-country-code-list");
    ul.innerHTML = "";
    data.forEach(data => {
        const li = document.createElement("li");
        li.textContent = data["country_code"] + "      " + data["owner_name"];
        li.style.whiteSpace = "pre";
        li.addEventListener("click", () => {
            li.classList.toggle("selected");
        })
        ul.appendChild(li);
    })
}

searchBtn.addEventListener("click", searchCountryCode);


// 全选按钮
const selectAllBtn = document.getElementById("select-all-country-code");

async function selectAll() {
    if (!checkLoginStatus()) return;
    const selectAll = selectAllBtn.textContent === "全选";
    const allCountryCode = document.querySelectorAll("#user-country-code-list li");
    allCountryCode.forEach(el => {
        selectAll ? el.classList.add("selected") : el.classList.remove("selected");
    })
    selectAllBtn.textContent = selectAll ? "全不选" : "全选";
}

selectAllBtn.addEventListener("click", selectAll);

// 删除国家代码
const deleteCountryCodeBtn = document.getElementById("delete-country-code-btn");

async function deleteCountryCode() {
    if (!checkLoginStatus()) return;
    const allSelectedCountryCode = document.querySelectorAll("#user-country-code-list li.selected");
    const body = Array.from(allSelectedCountryCode).map(li => {
        return {
            country_code: li.textContent.split("      ")[0],
            user_name: li.textContent.split("      ")[1],
        }
    });
    const request = `${API_BASE_URL}/country-code/delete-country-code-batch`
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
    await searchCountryCode();
}

deleteCountryCodeBtn.addEventListener("click", deleteCountryCode);


// 上传国家代码
const uploadCountryCodeBtn = document.getElementById("add-country-code-btn");

async function uploadCountryCode() {
    if (!checkLoginStatus()) return;
    const countryCode = document.getElementById("new-country-code").value;
    const userName = document.getElementById("new-country-code-user-name").value;
    let body = {"country_code": countryCode};
    if (userName) body.user_name = userName;
    if (country_code_list.some(item => item.code === countryCode)) {
        const request = `${API_BASE_URL}/country-code/upload-country-code`;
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
    } else
        alert("非法国家代码！")
}

uploadCountryCodeBtn.addEventListener("click", uploadCountryCode);


// 清空列表
document.getElementById("clear-all-country-code").addEventListener("click", () => {
    document.getElementById("user-country-code-list").innerHTML = "";
})
