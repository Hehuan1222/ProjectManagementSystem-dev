/**
 * 项目详情页：任务列表、新建/编辑任务、状态流转入口、归档项目。
 * 作者：贺欢 2024214353
 */
import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api/client.js";
import {
  EmptyState,
  Loading,
  PriorityBadge,
  ProgressBar,
  StatusBadge,
} from "../components/common.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { useToast } from "../context/ToastContext.jsx";

const EMPTY_TASK = { title: "", description: "", priority: "medium", assignee_id: "", due_date: "" };

export default function ProjectDetail() {
  const { id } = useParams();
  const { user, isManager } = useAuth();
  const toast = useToast();

  const [project, setProject] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState(EMPTY_TASK);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [busyId, setBusyId] = useState(null);

  const load = useCallback(async () => {
    try {
      const [projectRes, taskRes] = await Promise.all([api.project(id), api.tasks(id)]);
      setProject(projectRes.project);
      setTasks(taskRes.items);
    } catch (err) {
      toast.error(err.message);
    } finally {
      setLoading(false);
    }
  }, [id, toast]);

  useEffect(() => {
    load();
  }, [load]);

  useEffect(() => {
    if (!user) return;
    api.users().then((res) => setUsers(res.items)).catch(() => {});
  }, [user]);

  function openCreate() {
    setEditingId(null);
    setForm(EMPTY_TASK);
    setError("");
    setShowForm(true);
  }

  function openEdit(task) {
    setEditingId(task.id);
    setForm({
      title: task.title,
      description: task.description || "",
      priority: task.priority,
      assignee_id: task.assignee?.id ?? "",
      due_date: task.due_date || "",
    });
    setError("");
    setShowForm(true);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const payload = { ...form, assignee_id: form.assignee_id || null, due_date: form.due_date || null };
      const result = editingId
        ? await api.updateTask(editingId, payload)
        : await api.createTask(id, payload);
      toast.success(result.message);
      setShowForm(false);
      setEditingId(null);
      setForm(EMPTY_TASK);
      load();
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  async function run(idToRun, action) {
    setBusyId(idToRun);
    try {
      const result = await action(idToRun);
      toast.success(result.message);
      load();
    } catch (err) {
      toast.error(err.message);
    } finally {
      setBusyId(null);
    }
  }

  async function handleArchive() {
    if (!window.confirm("确定归档该项目吗？归档后不能再新增任务。")) return;
    setBusyId("archive");
    try {
      const result = await api.archiveProject(id);
      toast.success(result.message);
      load();
    } catch (err) {
      toast.error(err.message);
    } finally {
      setBusyId(null);
    }
  }

  if (loading) return <Loading />;
  if (!project) return null;

  const archived = project.status === "archived";

  return (
    <>
      <div className="breadcrumb">
        <Link to="/">项目列表</Link> / {project.name}
      </div>

      <div className="card">
        <div className="section-head">
          <div>
            <h1 className="card-title" style={{ marginBottom: 4 }}>
              {project.name}{" "}
              <span className={`badge ${archived ? "badge-todo" : "badge-doing"}`}>{project.status_label}</span>
            </h1>
            <p className="muted" style={{ margin: 0 }}>{project.description || "暂无描述"}</p>
          </div>
          <div className="actions">
            <Link className="btn btn-ghost btn-sm" to={`/projects/${id}/board`}>看板视图</Link>
            {isManager && !archived && (
              <button className="btn btn-ghost btn-sm" type="button" disabled={busyId === "archive"} onClick={handleArchive}>
                归档项目
              </button>
            )}
            {user && !archived && (
              <button className="btn btn-primary btn-sm" type="button" onClick={openCreate}>+ 新建任务</button>
            )}
          </div>
        </div>

        <div className="stat-grid stat-grid-sm">
          <div className="stat-card"><span className="stat-value">{project.total_tasks}</span><span className="stat-label">任务总数</span></div>
          <div className="stat-card"><span className="stat-value">{project.done_tasks}</span><span className="stat-label">已完成</span></div>
          <div className="stat-card"><span className="stat-value">{project.progress}%</span><span className="stat-label">完成率</span></div>
          <div className="stat-card"><span className="stat-label">进度</span><ProgressBar value={project.progress} /></div>
        </div>

        {showForm && (
          <form className="form" onSubmit={handleSubmit}>
            {error && <div className="form-error">{error}</div>}
            <div className="field-row">
              <label className="field">
                <span>任务标题 *</span>
                <input
                  type="text"
                  value={form.title}
                  onChange={(e) => setForm((p) => ({ ...p, title: e.target.value }))}
                  required
                />
              </label>
              <label className="field">
                <span>任务描述</span>
                <input
                  type="text"
                  value={form.description}
                  onChange={(e) => setForm((p) => ({ ...p, description: e.target.value }))}
                />
              </label>
            </div>
            <div className="field-row-3">
              <label className="field">
                <span>优先级</span>
                <select value={form.priority} onChange={(e) => setForm((p) => ({ ...p, priority: e.target.value }))}>
                  <option value="low">低</option>
                  <option value="medium">中</option>
                  <option value="high">高</option>
                </select>
              </label>
              <label className="field">
                <span>负责人</span>
                <select value={form.assignee_id} onChange={(e) => setForm((p) => ({ ...p, assignee_id: e.target.value }))}>
                  <option value="">未指派</option>
                  {users.map((u) => (
                    <option key={u.id} value={u.id}>{u.display_name}</option>
                  ))}
                </select>
              </label>
              <label className="field">
                <span>截止日期</span>
                <input type="date" value={form.due_date} onChange={(e) => setForm((p) => ({ ...p, due_date: e.target.value }))} />
              </label>
            </div>
            <div className="actions">
              <button className="btn btn-primary" type="submit" disabled={submitting}>
                {submitting ? "保存中…" : editingId ? "保存修改" : "创建任务"}
              </button>
              <button className="btn btn-ghost" type="button" onClick={() => { setShowForm(false); setEditingId(null); }}>
                取消
              </button>
            </div>
          </form>
        )}
      </div>

      <div className="card">
        <div className="section-head">
          <h2>任务列表（{tasks.length}）</h2>
          <span className="muted">按优先级、截止日期排序</span>
        </div>

        {tasks.length ? (
          <table className="table">
            <thead>
              <tr>
                <th>#</th><th>标题</th><th>优先级</th><th>负责人</th><th>截止日期</th><th>状态</th><th>操作</th>
              </tr>
            </thead>
            <tbody>
              {tasks.map((task) => (
                <tr key={task.id}>
                  <td>{task.id}</td>
                  <td>
                    <div>{task.title}</div>
                    {task.description && <div className="muted">{task.description}</div>}
                  </td>
                  <td><PriorityBadge priority={task.priority} label={task.priority_label} /></td>
                  <td>{task.assignee?.display_name || "未指派"}</td>
                  <td>{task.due_date || "—"}</td>
                  <td><StatusBadge status={task.status} label={task.status_label} /></td>
                  <td className="actions">
                    {user && task.status !== "done" && (
                      <button
                        className="btn btn-sm btn-primary"
                        type="button"
                        disabled={busyId === task.id}
                        onClick={() => run(task.id, api.advanceTask)}
                      >{task.status === "todo" ? "开始" : "完成"}</button>
                    )}
                    {user && task.status === "done" && (
                      <button
                        className="btn btn-sm btn-ghost"
                        type="button"
                        disabled={busyId === task.id}
                        onClick={() => run(task.id, (tid) => api.setTaskStatus(tid, "doing"))}
                      >重新打开</button>
                    )}
                    {user && (
                      <button className="btn btn-sm btn-ghost" type="button" onClick={() => openEdit(task)}>编辑</button>
                    )}
                    {isManager && task.status === "done" && (
                      <button
                        className="btn btn-sm btn-danger"
                        type="button"
                        disabled={busyId === task.id}
                        onClick={() => {
                          if (window.confirm(`确定删除任务「${task.title}」吗？`)) run(task.id, api.deleteTask);
                        }}
                      >删除</button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <EmptyState>{user ? "还没有任务，点击右上角「新建任务」开始。" : "该项目还没有任务。"}</EmptyState>
        )}
      </div>
    </>
  );
}
