// US15 (TV3): lấy danh sách Task từ API và vẽ vào bảng #task-table
// Đặt tại: src/ui/static/js/tasks.js
(function () {
  const USER_ID = 1; // Tạm cố định, TV5 sẽ nối với đăng nhập sau

  // Tạo một ô <td> chứa chữ (dùng textContent để tránh chèn HTML từ dữ liệu)
  function makeCell(text) {
    const td = document.createElement("td");
    td.textContent = text;
    return td;
  }
 // Ô độ ưu tiên: huy hiệu màu theo High / Medium / Low
  function makePriorityCell(priority) {
    const td = document.createElement("td");
    const badge = document.createElement("span");
    const level = String(priority).toLowerCase();
    const known = ["high", "medium", "low"].includes(level);
    badge.className = "priority-badge priority-" + (known ? level : "unknown");
    badge.textContent = priority;
    td.appendChild(badge);
    return td;
  }

  function renderTasks(tasks) {
    const body = document.getElementById("task-body");
    body.innerHTML = "";

    tasks.forEach(function (task) {
      const row = document.createElement("tr");
      row.appendChild(makeCell(task.title));
      row.appendChild(makeCell(task.due_date || "—"));
      row.appendChild(makePriorityCell(task.priority));
      row.appendChild(makeCell(task.status));
      row.appendChild(makeCell(task.completed_minutes + " phút"));
      body.appendChild(row);
    });
  }

  async function loadTasks() {
    try {
      const response = await fetch("/api/tasks?user_id=" + USER_ID);
      if (!response.ok) {
        throw new Error("API trả về mã lỗi " + response.status);
      }
      const data = await response.json();
      renderTasks(data.tasks);
    } catch (error) {
      console.error("Không tải được danh sách Task:", error);
    }
  }

  document.addEventListener("DOMContentLoaded", loadTasks);
})();
