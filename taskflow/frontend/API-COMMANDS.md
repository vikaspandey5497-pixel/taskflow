# TaskFlow Unified Command API

## Overview

The **Unified Command API** centralizes all backend API calls into a clean, organized JavaScript interface. This replaces scattered `fetch()` calls throughout the frontend with a consistent, maintainable command system.

## Structure

```
commands/
├── users/
│   ├── create(name, email)
│   └── list()
├── projects/
│   ├── create(name, owner_id)
│   ├── list()
│   └── stats(projectId)
└── tasks/
    ├── list(sort?)
    ├── create(title, projectId, dueDate?, priority?)
    ├── get(taskId)
    ├── update(taskId, updates)
    ├── delete(taskId)
    ├── search(title, algo?)
    ├── quickAdd(description, projectId)
    ├── listBySortPriority()
    └── listByDueDate()
```

## Usage Examples

### Before (Multiple fetch calls scattered in code)
```javascript
const res = await fetch(`${API_BASE}/tasks`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(payload),
});
if (!res.ok) throw new Error(`Server error`);
const data = await res.json();
```

### After (Unified command API)
```javascript
const created = await commands.tasks.create(title, projectId, dueDate, priority);
```

## Command Groups

### User Commands
```javascript
// Create a new user
const user = await commands.users.create("John Doe", "john@example.com");

// List all users
const users = await commands.users.list();
```

### Project Commands
```javascript
// Create a new project
const project = await commands.projects.create("My Project", 1);

// List all projects
const projects = await commands.projects.list();

// Get project statistics
const stats = await commands.projects.stats(projectId);
```

### Task Commands
```javascript
// List all tasks
const tasks = await commands.tasks.list();

// List sorted by priority
const sortedTasks = await commands.tasks.listBySortPriority();

// List sorted by due date
const byDueDate = await commands.tasks.listByDueDate();

// Create a new task
const task = await commands.tasks.create(
  "Write documentation",
  1,           // projectId
  "2024-12-31", // dueDate (optional)
  "high"       // priority (default: "medium")
);

// Get a specific task
const task = await commands.tasks.get(taskId);

// Update a task
const updated = await commands.tasks.update(taskId, {
  title: "New title",
  status: "completed",
  priority: "low"
});

// Delete a task
await commands.tasks.delete(taskId);

// Search for a task by title
const found = await commands.tasks.search("Write docs", "binary");

// Quick-add with AI parsing
const task = await commands.tasks.quickAdd(
  "Buy milk by tomorrow high priority",
  1 // projectId
);
```

## Error Handling

All commands throw errors with descriptive messages. Use try-catch blocks:

```javascript
try {
  const task = await commands.tasks.create(title, projectId);
  // Use task
} catch (err) {
  console.error("Failed to create task:", err.message);
  // Display error to user
}
```

## Migration Guide

### Before: Scattered fetch calls
Your `app.js` had individual fetch statements for each operation:
- `fetchTasks()` → used `fetch('/tasks')`
- `handleAdd()` → used `fetch('/tasks', { POST })`
- `handleEdit()` → used `fetch('/tasks/{id}', { PUT })`
- `handleDelete()` → used `fetch('/tasks/{id}', { DELETE })`

### After: Unified commands
All operations now use the `commands` object:
```javascript
async function fetchTasks() {
  tasks = await commands.tasks.list();
  saveCache(tasks);
  renderTasks(tasks);
}

async function handleAdd(event) {
  const created = await commands.tasks.create(title, projectId, dueDate, priority);
  tasks.push(created);
  // ...
}
```

## Benefits

✅ **Cleaner Code**: No more manual fetch setup and error checking  
✅ **Consistency**: All API calls use the same pattern  
✅ **Maintainability**: Central location for API changes  
✅ **Reusability**: Easy to use across multiple components  
✅ **Type Safety Ready**: Easy to add TypeScript types later  
✅ **Testability**: Easy to mock for unit tests  

## Architecture

The unified command API is defined in `api-commands.js` with:

- **Helper function** `apiCall()`: Handles HTTP requests, error responses, and JSON serialization
- **Command groups**: Organized by resource type (users, projects, tasks)
- **Convenience methods**: Built-in sorted lists for common operations

This centralized approach makes it easy to:
- Add retry logic
- Implement request/response logging
- Add authentication headers
- Handle rate limiting
- Test individual commands
