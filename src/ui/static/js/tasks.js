// US15 (TV3): lấy danh sách Task từ API và vẽ vào bảng #task-table
// Đặt tại: src/ui/static/js/tasks.js
(function () {
  const USER_ID = 1; // Tạm cố định, TV5 sẽ nối với đăng nhập sau

  // Mức mục tiêu chung cho mỗi Task (phút).
  // Nếu nhóm thêm cột estimated_minutes vào bảng tasks thì thay bằng giá trị đó.
  const TASK_TARGET_MINUTES = 120;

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

  // Ô tiến độ: thanh phần trăm + chữ "đã học / mục tiêu"
  function makeProgressCell(minutes) {
    const td = document.createElement("td");
    const done = Number(minutes) || 0;
    const percent = Math.min(100, Math.round((done / TASK_TARGET_MINUTES) * 100));

    const track = document.createElement("div");
    track.className = "progress-track";
    track.setAttribute("role", "progressbar");
    track.setAttribute("aria-valuemin", "0");
    track.setAttribute("aria-valuemax", "100");
    track.setAttribute("aria-valuenow", String(percent));

    const fill = document.createElement("div");
    fill.className = "progress-fill";
    fill.style.width = percent + "%";
    track.appendChild(fill);

    const label = document.createElement("small");
    label.textContent = done + " / " + TASK_TARGET_MINUTES + " phút";

    td.appendChild(track);
    td.appendChild(label);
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
      row.appendChild(makeProgressCell(task.completed_minutes));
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
