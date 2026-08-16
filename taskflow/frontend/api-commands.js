/**
 * TaskFlow Unified Command API
 * 
 * Centralizes all backend API calls into organized command groups.
 * Provides consistent error handling and response formatting across frontend.
 * 
 * Usage:
 *   commands.tasks.list()
 *   commands.tasks.create({ title, priority, ... })
 *   commands.projects.stats(projectId)
 */

const API_BASE = "http://127.0.0.1:8000";

// ================== Helper Functions ==================

async function apiCall(endpoint, options = {}) {
  const { method = "GET", body = null, ...fetchOpts } = options;
  
  const config = {
    method,
    headers: {
      "Content-Type": "application/json",
      ...fetchOpts.headers,
    },
    ...fetchOpts,
  };

  if (body) {
    config.body = JSON.stringify(body);
  }

  try {
    const res = await fetch(`${API_BASE}${endpoint}`, config);
    
    if (!res.ok) {
      const error = await res.json().catch(() => ({ detail: `HTTP ${res.status}` }));
      throw new Error(error.detail || `Server error: ${res.status}`);
    }

    return await res.json();
  } catch (err) {
    console.error(`[API Error] ${method} ${endpoint}:`, err.message);
    throw err;
  }
}

// ================== Unified Command System ==================

const commands = {
  // -------- User Commands --------
  users: {
    async create(name, email) {
      return apiCall("/users", {
        method: "POST",
        body: { name, email },
      });
    },

    async list() {
      return apiCall("/users");
    },
  },

  // -------- Project Commands --------
  projects: {
    async create(name, owner_id) {
      return apiCall("/projects", {
        method: "POST",
        body: { name, owner_id },
      });
    },

    async list() {
      return apiCall("/projects");
    },

    async stats(projectId) {
      return apiCall(`/projects/${projectId}/stats`);
    },
  },

  // -------- Task Commands --------
  tasks: {
    async list(sort = null) {
      const endpoint = sort ? `/tasks?sort=${sort}` : "/tasks";
      return apiCall(endpoint);
    },

    async create(title, projectId, dueDate = null, priority = "medium") {
      return apiCall("/tasks", {
        method: "POST",
        body: {
          title,
          due_date: dueDate,
          priority,
          project_id: projectId,
          status: "pending",
        },
      });
    },

    async get(taskId) {
      return apiCall(`/tasks/${taskId}`);
    },

    async update(taskId, updates) {
      return apiCall(`/tasks/${taskId}`, {
        method: "PUT",
        body: updates,
      });
    },

    async delete(taskId) {
      return apiCall(`/tasks/${taskId}`, { method: "DELETE" });
    },

    async search(title, algo = "binary") {
      return apiCall(`/tasks/search?title=${encodeURIComponent(title)}&algo=${algo}`);
    },

    async quickAdd(description, projectId) {
      return apiCall("/tasks/quick-add", {
        method: "POST",
        body: {
          description,
          project_id: projectId,
        },
      });
    },

    // Convenience methods for sorting
    async listBySortPriority() {
      return this.list("priority");
    },

    async listByDueDate() {
      return this.list("due_date");
    },
  },
};

// Export for use in other modules
if (typeof module !== "undefined" && module.exports) {
  module.exports = { commands, apiCall };
}
