// TaskFlow dashboard — talks to the real backend at API_BASE.
// Two-process local run: backend on :8000, this page served from :5500.

const API_BASE = "http://127.0.0.1:8000";
const STORAGE_KEY = "taskflow_tasks_cache";

const form = document.getElementById("add-task-form");
const titleInput = document.getElementById("title-input");
const titleError = document.getElementById("title-error");
const dueDateInput = document.getElementById("due-date-input");
const priorityInput = document.getElementById("priority-input");
const projectIdInput = document.getElementById("project-id-input");
const taskListEl = document.getElementById("task-list");

let tasks = [];

// ---------------- localStorage cache (Task 14) ----------------
function saveCache(list) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
}

function loadCache() {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) return [];
  try {
    return JSON.parse(raw);
  } catch (e) {
    return [];
  }
}

// ---------------- rendering (createElement/appendChild, textContent only) ----------------
function renderTasks(list) {
  taskListEl.textContent = "";
  list.forEach((task) => {
    const item = document.createElement("div");
    item.className = "task-item";

    const info = document.createElement("div");
    const titleEl = document.createElement("strong");
    titleEl.textContent = task.title;
    const meta = document.createElement("div");
    meta.textContent = `${task.priority} \u00b7 ${task.due_date || "no due date"} \u00b7 ${task.status}`;
    info.appendChild(titleEl);
    info.appendChild(meta);

    const actions = document.createElement("div");
    actions.className = "task-actions";

    const editBtn = document.createElement("button");
    editBtn.textContent = "Edit";
    editBtn.addEventListener("click", () => handleEdit(task));

    const deleteBtn = document.createElement("button");
    deleteBtn.textContent = "Delete";
    deleteBtn.addEventListener("click", () => handleDelete(task.id));

    actions.appendChild(editBtn);
    actions.appendChild(deleteBtn);

    item.appendChild(info);
    item.appendChild(actions);
    taskListEl.appendChild(item);
  });
}

// ---------------- validation ----------------
function showTitleError(message) {
  titleError.textContent = message;
  titleError.hidden = false;
}

function clearTitleError() {
  titleError.textContent = "";
  titleError.hidden = true;
}

// ---------------- backend wiring ----------------
async function fetchTasks() {
  try {
    const res = await fetch(`${API_BASE}/tasks`);
    const data = await res.json();
    tasks = data;
    saveCache(tasks);
    renderTasks(tasks);
  } catch (err) {
    console.error("Failed to load tasks from backend", err);
  }
}

async function handleAdd(event) {
  event.preventDefault();

  const title = titleInput.value.trim();
  if (!title) {
    showTitleError("Title is required.");
    return;
  }
  clearTitleError();

  const payload = {
    title,
    due_date: dueDateInput.value.trim() || null,
    priority: priorityInput.value,
    project_id: Number(projectIdInput.value),
    status: "pending",
  };

  try {
    const res = await fetch(`${API_BASE}/tasks`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error(`Server responded ${res.status}`);
    const created = await res.json();
    tasks.push(created);
    saveCache(tasks);
    renderTasks(tasks);
    form.reset();
  } catch (err) {
    console.error("Failed to add task", err);
  }
}

async function handleEdit(task) {
  const newTitle = window.prompt("New title:", task.title);
  if (newTitle === null) return;
  const trimmed = newTitle.trim();
  if (!trimmed) return;

  try {
    const res = await fetch(`${API_BASE}/tasks/${task.id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: trimmed }),
    });
    if (!res.ok) throw new Error(`Server responded ${res.status}`);
    const updated = await res.json();
    tasks = tasks.map((t) => (t.id === updated.id ? updated : t));
    saveCache(tasks);
    renderTasks(tasks);
  } catch (err) {
    console.error("Failed to edit task", err);
  }
}

async function handleDelete(taskId) {
  try {
    const res = await fetch(`${API_BASE}/tasks/${taskId}`, { method: "DELETE" });
    if (!res.ok) throw new Error(`Server responded ${res.status}`);
    tasks = tasks.filter((t) => t.id !== taskId);
    saveCache(tasks);
    renderTasks(tasks);
  } catch (err) {
    console.error("Failed to delete task", err);
  }
}

titleInput.addEventListener("input", () => {
  if (titleInput.value.trim()) clearTitleError();
});

form.addEventListener("submit", handleAdd);

// Render the cached list immediately so the page is never blank, then
// refresh from the live backend.
renderTasks(loadCache());
fetchTasks();
