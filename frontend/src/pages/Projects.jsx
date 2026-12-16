/**
 * 项目列表页：卡片展示 + 状态筛选 + 新建项目（需登录）。
 * 作者：贺欢 2024214353
 */
import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client.js";
import { EmptyState, Loading, ProgressBar } from "../components/common.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { useToast } from "../context/ToastContext.jsx";

const FILTERS = [
  { key: "", label: "全部" },
  { key: "active", label: "进行中" },
  { key: "archived", label: "已归档" },
];

export default function Projects() {
  const { user } = useAuth();
  const toast = useToast();
  const [filter, setFilter] = useState("");
  const [data, setData] = useState({ items: [], total: 0 });
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ name: "", description: "" });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const load = useCallback(async (status = "") => {
    setLoading(true);
    try {
      setData(await api.projects({ status }));
    } catch (err) {
      toast.error(err.message);
    } finally {
      setLoading(false);
    }
  }, [toast]);

  useEffect(() => {
    load(filter);
  }, [filter, load]);

  async function handleCreate(event) {
    event.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const result = await api.createProject(form);
      toast.success(result.message);
      setForm({ name: "", description: "" });
      setShowForm(false);
      load(filter);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <>
      <div className="card">
        <div className="section-head">
          <div>
            <h1 className="card-title" style={{ marginBottom: 2 }}>项目列表</h1>
            <span className="muted">共 {data.total} 个项目 · 点击卡片查看任务</span>
          </div>
          {user ? (
            <button className="btn btn-primary btn-sm" type="button" onClick={() => setShowForm((v) => !v)}>
              {showForm ? "收起" : "+ 新建项目"}
            </button>
          ) : (
            <Link className="btn btn-primary btn-sm" to="/login">登录后新建</Link>
          )}
        </div>

        <div className="tabs">
          {FILTERS.map((item) => (
            <button
              key={item.key}
              type="button"
              className={`tab ${filter === item.key ? "active" : ""}`}
              onClick={() => setFilter(item.key)}
            >{item.label}</button>
          ))}
        </div>

        {showForm && (
          <form className="form" onSubmit={handleCreate} style={{ marginTop: 14 }}>
            {error && <div className="form-error">{error}</div>}
            <div className="field-row">
              <label className="field">
                <span>项目名称 *</span>
                <input
                  type="text"
                  value={form.name}
                  onChange={(e) => setForm((p) => ({ ...p, name: e.target.value }))}
                  placeholder="例如 校园二手交易平台"
                  required
                />
              </label>
              <label className="field">
                <span>项目描述</span>
                <input
                  type="text"
                  value={form.description}
                  onChange={(e) => setForm((p) => ({ ...p, description: e.target.value }))}
                  placeholder="一句话说明项目目标"
                />
              </label>
            </div>
            <div className="actions">
              <button className="btn btn-primary" type="submit" disabled={submitting}>
                {submitting ? "创建中…" : "创建项目"}
              </button>
              <button className="btn btn-ghost" type="button" onClick={() => setShowForm(false)}>取消</button>
            </div>
          </form>
        )}
      </div>

      {loading ? (
        <Loading />
      ) : data.items.length ? (
        <div className="project-grid">
          {data.items.map((project) => (
            <Link key={project.id} className="project-card" to={`/projects/${project.id}`}>
              <div className="project-head">
                <span className="project-name">{project.name}</span>
                <span className={`badge ${project.status === "active" ? "badge-doing" : "badge-todo"}`}>
                  {project.status_label}
                </span>
              </div>
              <p className="project-desc">{project.description || "暂无描述"}</p>
              <ProgressBar value={project.progress} />
              <div className="project-meta">
                <span>负责人：{project.owner?.display_name}</span>
                <span>任务 {project.done_tasks}/{project.total_tasks} · 完成 {project.progress}%</span>
              </div>
            </Link>
          ))}
        </div>
      ) : (
        <div className="card"><EmptyState>还没有项目，登录后点击「新建项目」开始。</EmptyState></div>
      )}
    </>
  );
}
