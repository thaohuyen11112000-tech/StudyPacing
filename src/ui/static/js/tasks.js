(() => {
  const taskBody = document.getElementById("task-body");
  const goalText = document.getElementById("goal-text");
  const goalBar = document.getElementById("goal-bar");
  const goalProgress = document.getElementById("goal-progress");
  const btnEditGoal = document.getElementById("btnEditGoal");
  const btnOpenAddTask = document.getElementById("btnOpenAddTask");
  const pomoTaskSelect = document.getElementById("pomoTaskSelect");
    const taskSearchInput = document.getElementById("task-search");
  const taskStatusFilter = document.getElementById("task-filter-status");
  const taskPriorityFilter = document.getElementById("task-filter-priority");

  const modalEl = document.getElementById("taskModal");
  const taskModal = modalEl ? new bootstrap.Modal(modalEl) : null;
  const taskForm = document.getElementById("taskForm");
  const taskModalTitle = document.getElementById("taskModalTitle");
  const taskIdInput = document.getElementById("taskIdInput");
  const taskTitleInput = document.getElementById("taskTitleInput");
  const taskDescInput = document.getElementById("taskDescInput");
  const taskPriorityInput = document.getElementById("taskPriorityInput");
  const taskDueInput = document.getElementById("taskDueInput");

  let cachedTasks = [];
  let currentGoalMinutes = 180;

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function priorityBadge(priority) {
    if (priority === "High") return '<span class="badge bg-danger-subtle text-danger border border-danger-subtle">High</span>';
    if (priority === "Low") return '<span class="badge bg-secondary-subtle text-secondary border border-secondary-subtle">Low</span>';
    return '<span class="badge bg-warning-subtle text-warning-emphasis border border-warning-subtle">Medium</span>';
  }

  function statusBadge(status) {
    if (status === "Done" || status === "Completed") return '<span class="badge bg-success">Hoàn thành</span>';
    if (status === "Doing" || status === "In Progress") return '<span class="badge bg-info text-dark">Đang làm</span>';
    return '<span class="badge bg-light text-dark border">Chưa làm</span>';
  }

  // ----- Cảnh báo quá hạn (US21) -----
  // Các trạng thái được coi là đã hoàn thành (Completed là giá trị trong CSDL)
  const FINISHED_STATUSES = ["Completed", "Done"];

  // Ngày hôm nay theo giờ máy người dùng, dạng YYYY-MM-DD.
  // Không dùng toISOString() vì nó trả về giờ UTC, dễ lệch ngày vào buổi tối ở Việt Nam.
  function todayLocalISO(now = new Date()) {
    const month = String(now.getMonth() + 1).padStart(2, "0");
    const day = String(now.getDate()).padStart(2, "0");
    return `${now.getFullYear()}-${month}-${day}`;
  }

  // Task quá hạn: chưa hoàn thành và có hạn chót TRƯỚC ngày hôm nay
  function isOverdue(task, today = todayLocalISO()) {
    if (!task || !task.due_date || FINISHED_STATUSES.includes(task.status)) {
      return false;
    }
    return String(task.due_date).slice(0, 10) < today;
  }

  // Mở ra ngoài để kiểm tra nhanh trong Console
  window.isTaskOverdue = isOverdue;
  function syncPomodoroTaskDropdown(tasks) {
    if (!pomoTaskSelect) return;
    const prevValue = pomoTaskSelect.value;
    pomoTaskSelect.innerHTML = '<option value="">-- Học tự do (không gắn task) --</option>';
    tasks
      .filter((t) => !FINISHED_STATUSES.includes(t.status))
      .forEach((t) => {
        const opt = document.createElement("option");
        opt.value = String(t.task_id);
        opt.textContent = `${t.title} (${t.completed_minutes || 0}p)`;
        pomoTaskSelect.appendChild(opt);
      });
    if (prevValue) pomoTaskSelect.value = prevValue;
  }

  function renderTasks(tasks) {
    cachedTasks = tasks;
  
    if (!taskBody) return;

    if (!tasks.length) {
      taskBody.innerHTML = '<tr><td colspan="7" class="text-center text-muted py-4">Chưa có bài tập nào. Bấm <strong>+ Thêm bài tập</strong> để bắt đầu!</td></tr>';
      return;
    }

    taskBody.innerHTML = tasks
      .map((t) => {
        const isDone = FINISHED_STATUSES.includes(t.status);
        const titleClass = isDone ? "text-decoration-line-through text-muted" : "fw-semibold";
        const descHtml = t.description ? `<div class="small text-muted">${escapeHtml(t.description)}</div>` : "";
                const overdue = isOverdue(t);
        return `
                    <tr class="${overdue ? "table-danger" : ""}">
            <td>
              <input type="checkbox" class="form-check-input task-check" data-id="${t.task_id}" ${isDone ? "checked" : ""} title="Đánh dấu hoàn thành" />
            </td>
            <td>
              <div class="${titleClass}">${escapeHtml(t.title)}</div>
              ${descHtml}
            </td>
                   <td class="small ${overdue ? "text-danger fw-semibold" : "text-muted"}">
              ${t.due_date ? escapeHtml(t.due_date) : "—"}
              ${overdue ? '<span class="badge bg-danger ms-1">Quá hạn</span>' : ""}
            </td>
            <td>${priorityBadge(t.priority)}</td>
            <td>${statusBadge(t.status)}</td>
            <td><span class="fw-semibold text-primary">${t.completed_minutes || 0}</span> phút</td>
            <td class="text-end text-nowrap">
              <button type="button" class="btn btn-outline-primary btn-sm me-1 btn-edit-task" data-id="${t.task_id}">Sửa</button>
              <button type="button" class="btn btn-outline-danger btn-sm btn-del-task" data-id="${t.task_id}">Xóa</button>
            </td>
          </tr>
        `;
      })
      .join("");
  }

   // Ghép tìm kiếm / bộ lọc từ thanh công cụ thành địa chỉ gọi API
  function buildTasksUrl() {
    const params = new URLSearchParams();
    const search = taskSearchInput ? taskSearchInput.value.trim() : "";
    const status = taskStatusFilter ? taskStatusFilter.value : "";
    const priority = taskPriorityFilter ? taskPriorityFilter.value : "";
    if (search) params.set("search", search);
    if (status) params.set("status", status);
    if (priority) params.set("priority", priority);
    const query = params.toString();
    return query ? `/api/tasks?${query}` : "/api/tasks";
  }

  let latestTasksRequest = 0;

  // Ô chọn bài tập của Pomodoro luôn lấy đủ Task chưa hoàn thành,
  // không bị thu hẹp theo bộ lọc của bảng
  async function loadPomodoroTasks() {
    try {
      const res = await fetch("/api/tasks");
      if (!res.ok) return;
      const data = await res.json();
      syncPomodoroTaskDropdown(data.tasks || []);
    } catch (err) {
      console.error("Lỗi tải danh sách bài tập cho Pomodoro:", err);
    }
  }

  async function loadTasks() {
    const requestId = ++latestTasksRequest;
    const url = buildTasksUrl();
    try {
      const res = await fetch(url);
      if (!res.ok) return;
      const data = await res.json();
      // Bỏ qua kết quả cũ nếu đã có yêu cầu mới hơn (khi gõ nhanh)
      if (requestId !== latestTasksRequest) return;
      const tasks = data.tasks || [];
      renderTasks(tasks);
      if (url === "/api/tasks") {
        syncPomodoroTaskDropdown(tasks); // không lọc: dùng luôn kết quả này
      } else {
        loadPomodoroTasks(); // đang lọc: tải riêng danh sách đầy đủ
      }
    } catch (err) {
      console.error("Lỗi tải danh sách bài tập:", err);
    }
  }

  async function refreshStudyProgress() {
    try {
      const res = await fetch("/api/daily-progress");
      if (!res.ok) return;
      const data = await res.json();
      currentGoalMinutes = data.goal_minutes || 180;
      const studied = data.studied_minutes || 0;
      const pct = data.percent || 0;

      if (goalText) goalText.textContent = `${studied} / ${currentGoalMinutes} phút (${pct}%)`;
      if (goalBar) goalBar.style.width = `${pct}%`;
      if (goalProgress) goalProgress.setAttribute("aria-valuenow", String(pct));
    } catch (err) {
      console.error("Lỗi tải tiến độ ngày:", err);
    }
  }

  window.refreshStudyProgress = refreshStudyProgress;
  document.addEventListener("session-completed", () => {
    refreshStudyProgress();
    loadTasks();
  });

  if (btnOpenAddTask && taskModal) {
    btnOpenAddTask.addEventListener("click", () => {
      taskModalTitle.textContent = "Thêm bài tập mới";
      taskIdInput.value = "";
      taskTitleInput.value = "";
      taskDescInput.value = "";
      taskPriorityInput.value = "Medium";
      taskDueInput.value = "";
      taskModal.show();
    });
  }

  if (taskForm && taskModal) {
    taskForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const id = taskIdInput.value.trim();
      const payload = {
        title: taskTitleInput.value.trim(),
        description: taskDescInput.value.trim(),
        priority: taskPriorityInput.value,
        due_date: taskDueInput.value || null,
      };
      if (!payload.title) return;

      const url = id ? `/api/tasks/${id}` : "/api/tasks";
      const method = id ? "PUT" : "POST";

      const res = await fetch(url, {
        method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (res.ok) {
        taskModal.hide();
        await loadTasks();
      } else {
        alert("Không thể lưu bài tập. Vui lòng thử lại!");
      }
    });
  }

  if (taskBody) {
    taskBody.addEventListener("change", async (e) => {
      const checkbox = e.target.closest(".task-check");
      if (!checkbox) return;
      const id = checkbox.dataset.id;
      const status = checkbox.checked ? "Done" : "Todo";
      await fetch(`/api/tasks/${id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status }),
      });
      await loadTasks();
    });

    taskBody.addEventListener("click", async (e) => {
      const editBtn = e.target.closest(".btn-edit-task");
      if (editBtn && taskModal) {
        const id = Number(editBtn.dataset.id);
        const task = cachedTasks.find((item) => item.task_id === id);
        if (!task) return;
        taskModalTitle.textContent = "Chỉnh sửa bài tập";
        taskIdInput.value = String(task.task_id);
        taskTitleInput.value = task.title || "";
        taskDescInput.value = task.description || "";
        taskPriorityInput.value = task.priority || "Medium";
        taskDueInput.value = task.due_date || "";
        taskModal.show();
        return;
      }

      const delBtn = e.target.closest(".btn-del-task");
      if (delBtn) {
        const id = delBtn.dataset.id;
        if (!confirm("Bạn có chắc muốn xóa bài tập này không?")) return;
        const res = await fetch(`/api/tasks/${id}`, { method: "DELETE" });
        if (res.ok) await loadTasks();
      }
    });
  }

  if (btnEditGoal) {
    btnEditGoal.addEventListener("click", async () => {
      const input = prompt("Nhập mục tiêu học hôm nay (phút, từ 1 đến 1440):", String(currentGoalMinutes));
      if (input === null) return;
      const mins = Number(input);
      if (!Number.isInteger(mins) || mins <= 0 || mins > 1440) {
        alert("Vui lòng nhập số nguyên từ 1 đến 1440 phút.");
        return;
      }
      const res = await fetch("/api/daily-goal", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ daily_goal_minutes: mins }),
      });
      if (res.ok) await refreshStudyProgress();
    });
  }

   // ----- Tìm kiếm & bộ lọc (US21) -----
  function debounce(fn, delayMs) {
    let timerId = null;
    return function (...args) {
      clearTimeout(timerId);
      timerId = setTimeout(() => fn.apply(this, args), delayMs);
    };
  }

  if (taskSearchInput) {
    // Gõ xong 300ms mới tìm, tránh gọi API sau mỗi phím
    taskSearchInput.addEventListener("input", debounce(loadTasks, 300));
    taskSearchInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        loadTasks();
      }
    });
  }

  [taskStatusFilter, taskPriorityFilter].forEach((el) => {
    if (el) el.addEventListener("change", loadTasks);
  });

  const btnResetFilters = document.getElementById("task-filter-reset");
  if (btnResetFilters) {
    btnResetFilters.addEventListener("click", () => {
      if (taskSearchInput) taskSearchInput.value = "";
      if (taskStatusFilter) taskStatusFilter.value = "";
      if (taskPriorityFilter) taskPriorityFilter.value = "";
      loadTasks();
    });
  }
  loadTasks();
  refreshStudyProgress();
})();