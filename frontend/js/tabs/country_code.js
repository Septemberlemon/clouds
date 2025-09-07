import {API_BASE_URL, country_code_list} from "../config.js";
import {getAuthHeader, checkLoginStatus} from "../main.js";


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
