/**
 * 接口请求封装：统一 JSON 解析、错误抛出与凭据携带。
 * 作者：贺欢 2024214353
 */
export class ApiError extends Error {
  constructor(message, status, details = []) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.details = details;
  }
}

async function request(path, { method = "GET", body, signal } = {}) {
  const options = {
    method,
    credentials: "same-origin",
    signal,
    headers: {},
  };
  if (body !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }

  const response = await fetch(path, options);
  if (response.status === 204) return null;

  let data = {};
  try {
    data = await response.json();
  } catch {
    data = {};
  }

  if (!response.ok) {
    throw new ApiError(data.error || `请求失败（${response.status}）`, response.status, data.details || []);
  }
  return data;
}

function query(params) {
  const search = new URLSearchParams();
  Object.entries(params || {}).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      search.set(key, value);
    }
  });
  const text = search.toString();
  return text ? `?${text}` : "";
}

export const api = {
  // ---- 用户 ----
  login: (payload) => request("/api/auth/login", { method: "POST", body: payload }),
  register: (payload) => request("/api/auth/register", { method: "POST", body: payload }),
  logout: () => request("/api/auth/logout", { method: "POST" }),
  me: () => request("/api/auth/me"),
  users: () => request("/api/auth/users"),

  // ---- 项目 ----
  projects: (params) => request(`/api/projects${query(params)}`),
  project: (id) => request(`/api/projects/${id}`),
  createProject: (payload) => request("/api/projects", { method: "POST", body: payload }),
  updateProject: (id, payload) => request(`/api/projects/${id}`, { method: "PUT", body: payload }),
  archiveProject: (id) => request(`/api/projects/${id}/archive`, { method: "POST" }),

  // ---- 任务 ----
  tasks: (projectId, params) => request(`/api/projects/${projectId}/tasks${query(params)}`),
  createTask: (projectId, payload) =>
    request(`/api/projects/${projectId}/tasks`, { method: "POST", body: payload }),
  updateTask: (id, payload) => request(`/api/tasks/${id}`, { method: "PUT", body: payload }),
  deleteTask: (id) => request(`/api/tasks/${id}`, { method: "DELETE" }),
  advanceTask: (id) => request(`/api/tasks/${id}/advance`, { method: "POST" }),
  setTaskStatus: (id, status) =>
    request(`/api/tasks/${id}/status`, { method: "POST", body: { status } }),
  board: (projectId) => request(`/api/projects/${projectId}/board`),

  // ---- 统计 ----
  overview: () => request("/api/stats/overview"),
};
