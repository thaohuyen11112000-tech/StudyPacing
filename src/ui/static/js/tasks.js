// US15 (TV3): lấy danh sách Task và tiến độ mục tiêu ngày từ API, vẽ lên trang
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

  // Một dòng thông báo chiếm hết 5 cột (dùng khi chưa có Task hoặc API lỗi)
  function showTaskMessage(message) {
    const body = document.getElementById("task-body");
    body.innerHTML = "";

    const row = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 5;
    td.className = "task-message";
    td.textContent = message;
    row.appendChild(td);
    body.appendChild(row);
  }

  function renderTasks(tasks) {
    const body = document.getElementById("task-body");
    if (tasks.length === 0) {
      showTaskMessage("Chưa có bài tập nào. Hãy thêm bài tập đầu tiên!");
      return;
    }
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
      showTaskMessage("Không tải được danh sách bài tập. Vui lòng thử lại sau.");
    }
  }

  // Vẽ thanh mục tiêu ngày từ dữ liệu của /api/daily-progress
  function renderDailyProgress(data) {
    const bar = document.getElementById("goal-bar");
    const track = document.getElementById("goal-progress");
    const text = document.getElementById("goal-text");
    if (!bar || !track || !text) {
      return;
    }

    bar.style.width = data.percent + "%";
    track.setAttribute("aria-valuenow", String(data.percent));
    text.textContent =
      data.studied_minutes + " / " + data.goal_minutes +
      " phút (" + data.percent + "%)";
  }

  async function loadDailyProgress() {
    try {
      const response = await fetch("/api/daily-progress?user_id=" + USER_ID);
      if (!response.ok) {
        throw new Error("API trả về mã lỗi " + response.status);
      }
      const data = await response.json();
      renderDailyProgress(data);
    } catch (error) {
      console.error("Không tải được tiến độ mục tiêu ngày:", error);
      const text = document.getElementById("goal-text");
      if (text) {
        text.textContent = "Không tải được mục tiêu ngày";
      }
    }
  }

  // Làm mới cả bảng Task và thanh mục tiêu ngày
  function refreshProgress() {
    loadTasks();
    loadDailyProgress();
  }

  // Cách 1: phần Pomodoro (TV2) gọi hàm này sau khi lưu xong phiên học
  window.refreshStudyProgress = refreshProgress;

  // Cách 2: phát sự kiện
  //   document.dispatchEvent(new CustomEvent("session-completed"));
  document.addEventListener("session-completed", refreshProgress);

  document.addEventListener("DOMContentLoaded", refreshProgress);
})();