// // 账号统计：模拟数据
// async function loadStats() {
//     // 检查登录状态
//     if (!checkLoginStatus()) return;
//
//     try {
//         // 这里应调用后端接口获取统计数据
//         // 由于后端API可能尚未实现，这里使用模拟数据
//         // 实际项目中应替换为真实API调用，例如：
//         // const response = await fetch(`${API_BASE_URL}/stats`, {
//         //     headers: getAuthHeader()
//         // });
//         // const data = await response.json();
//
//         // 模拟数据
//         const dummy = [
//             {date: '2024-08-01', count: 12},
//             {date: '2024-08-02', count: 8},
//             {date: '2024-08-03', count: 15},
//         ];
//
//         const tbody = document.getElementById('stats-table');
//         tbody.innerHTML = '';
//         dummy.forEach(row => {
//             const tr = document.createElement('tr');
//             tr.innerHTML = `<td>${row.date}</td><td>${row.count}</td>`;
//             tbody.appendChild(tr);
//         });
//     } catch (error) {
//         console.error('获取统计数据错误:', error);
//     }
// }
