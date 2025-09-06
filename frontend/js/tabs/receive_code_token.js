import {API_BASE_URL} from "../config.js";
import {getAuthHeader, checkLoginStatus} from "../main.js";


const searchReceiveCodeTokenBtn = document.getElementById("search-receive-code-token");
const addReceiveCodeTokenBtn = document.getElementById("upload-receive-code-token");

async function searchReceiveCodeToken() {
    if (!checkLoginStatus()) return;
    const username = document.getElementById("user-name").value;
    let request = `${API_BASE_URL}/receive-code-token/search-token`
    if (username)
        request += `?username=${username}`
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
    const ul = document.getElementById("receive-code-token-list")
    ul.innerHTML = "";
    clearReceiveCodeTokenList();
    const numLabel = document.createElement("label");
    numLabel.textContent = `总数量：${data.length ?? 0}`;
    numLabel.id = "receive-code-token-num"
    ul.parentElement.insertBefore(numLabel, ul);
    data.forEach((item) => {
        const li = document.createElement("li");
        li.textContent = item.token + "          " + item.owner_name;
        li.style.whiteSpace = "pre";
        li.addEventListener("click", () => {
            li.classList.toggle("selected")
        })
        ul.appendChild(li);
    })
}

searchReceiveCodeTokenBtn.addEventListener("click", searchReceiveCodeToken);


async function addReceiveCodeToken() {
    if (!checkLoginStatus()) return;
    const receiveCodeToken = document.getElementById("new-receive-code-token").value;
    if (!receiveCodeToken) {
        alert("请输入有效的接码token");
        return;
    }
    const username = document.getElementById("new-receive-code-token-owner").value;
    let request = `${API_BASE_URL}/receive-code-token/upload-token`
    let body = {"token": receiveCodeToken};
    if (username) body["username"] = username;
    const response = await fetch(
        request,
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                ...getAuthHeader(),
            },
            body: JSON.stringify(body),
        }
    );
    const data = await response.json();
    alert(data.message || "请填入正确的接码token，格式：平台---接码token");
}

addReceiveCodeTokenBtn.addEventListener("click", addReceiveCodeToken);


const clearBtn = document.getElementById("clear-receive-code-token-list");

function clearReceiveCodeTokenList() {
    const ul = document.getElementById("receive-code-token-list");
    ul.innerHTML = "";
    const numLabel = document.getElementById("receive-code-token-num");
    if (numLabel) numLabel.remove();
}

clearBtn.addEventListener("click", clearReceiveCodeTokenList);

const selectAllReceiveCodeTokenBtn = document.getElementById("select-all-receive-code-token");

function selectAllReceiveCodeToken() {
    let text = selectAllReceiveCodeTokenBtn.textContent;
    const selectAll = text === "全选";
    const allReceiveCodeTokens = document.querySelectorAll("#receive-code-token-list li");
    allReceiveCodeTokens.forEach((item) => {
        selectAll ? item.classList.add("selected") : item.classList.remove("selected");
    })
    selectAllReceiveCodeTokenBtn.textContent = selectAll ? "全不选" : "全选";
}

selectAllReceiveCodeTokenBtn.addEventListener("click", selectAllReceiveCodeToken);

const deleteReceiveCodeTokenBtn = document.getElementById("delete-receive-code-token");

async function deleteReceiveCodeToken() {
    const allSelectedReceiveCodeTokens = document.querySelectorAll("#receive-code-token-list li.selected");
    const body = Array.from(allSelectedReceiveCodeTokens).map(li => {
        return {
            "token": li.textContent.split("          ")[0],
            "owner_name": li.textContent.split("          ")[1],
        }
    });
    const request = `${API_BASE_URL}/receive-code-token/delete`
    const response = await fetch(request, {
        method: "DELETE",
        headers: {
            "Content-Type": "application/json",
            ...getAuthHeader(),
        },
        body: JSON.stringify(body),
    });
    const data = await response.json();
    alert(data.message);
    await searchReceiveCodeToken();
}

deleteReceiveCodeTokenBtn.addEventListener("click", deleteReceiveCodeToken);
