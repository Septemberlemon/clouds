import {API_BASE_URL, country_code_list} from "../config.js";
import {getAuthHeader, checkLoginStatus} from "../main.js";


document.addEventListener("DOMContentLoaded", () => {
    const tableBody = document.getElementById("country-code-table-body")
    country_code_list.forEach(data => {
        const row = document.createElement("tr");
        const cellCountryCode = document.createElement("td");
        const cellCountryName = document.createElement("td");
        cellCountryCode.textContent = data.code;
        cellCountryName.textContent = data.name;
        row.appendChild(cellCountryCode);
        row.appendChild(cellCountryName);
        tableBody.appendChild(row);
    })
})
