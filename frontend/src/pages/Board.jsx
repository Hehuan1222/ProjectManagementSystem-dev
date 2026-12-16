/**
 * 看板视图：待办 / 进行中 / 已完成 三列，一键推进状态。
 * 作者：贺欢 2024214353
 */
import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api/client.js";
import { EmptyState, Loading, PriorityBadge } from "../components/common.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { useToast } from "../context/ToastContext.jsx";

export default function Board() {
  const { id } = useParams();
  const { user } = useAuth();
  const toast = useToast();
  const [board, setBoard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState(null);

  const load = useCallback(async () => {
    try {
      setBoard(await api.board(id));
    } catch (err) {
      toast.error(err.message);
    } finally {
      setLoading(false);
    }
  }, [id, toast]);

  useEffect(() => {
    load();
  }, [load]);

  async function run(taskId, action) {
    setBusyId(taskId);
    try {
      const result = await action(taskId);
      toast.success(result.message);
      load();
    } catch (err) {
      toast.error(err.message);
    } finally {
      setBusyId(null);
    }
  }

  if (loading) return <Loading />;
  if (!board) return null;

  return (
    <>
      <div className="breadcrumb">
        <Link to="/">项目列表</Link> / <Link to={`/projects/${id}`}>{board.project.name}</Link> / 看板
      </div>

      <div className="card">
        <div className="section-head">
          <h1 className="card-title" style={{ marginBottom: 0 }}>{board.project.name} · 看板</h1>
          <Link className="btn btn-ghost btn-sm" to={`/projects/${id}`}>返回列表视图</Link>
        </div>
        {!user && <p className="muted">登录后可推进任务状态。</p>}
      </div>

      <div className="kanban">
        {board.columns.map((column) => (
          <section key={column.status} className="kanban-col">
            <div className="kanban-col-head">
              <span>{column.label}</span>
              <span className="kanban-count">{column.count}</span>
            </div>

            <div className="kanban-tasks">
              {column.tasks.length === 0 && <EmptyState>暂无任务</EmptyState>}
              {column.tasks.map((task) => (
                <article key={task.id} className={`task-card ${task.status}`}>
                  <div className="task-card-title">{task.title}</div>
                  <div className="task-card-meta">
                    <PriorityBadge priority={task.priority} label={`优先级：${task.priority_label}`} />
                    {task.assignee && <span>@{task.assignee.display_name}</span>}
                    {task.due_date && <span>截止 {task.due_date}</span>}
                  </div>
                  {user && (
                    <div className="task-card-actions">
                      {task.status === "todo" && (
                        <button
                          className="btn btn-sm btn-primary"
                          type="button"
                          disabled={busyId === task.id}
                          onClick={() => run(task.id, api.advanceTask)}
                        >开始处理</button>
                      )}
                      {task.status === "doing" && (
                        <>
                          <button
                            className="btn btn-sm btn-primary"
                            type="button"
                            disabled={busyId === task.id}
                            onClick={() => run(task.id, api.advanceTask)}
                          >标记完成</button>
                          <button
                            className="btn btn-sm btn-ghost"
                            type="button"
                            disabled={busyId === task.id}
                            onClick={() => run(task.id, (tid) => api.setTaskStatus(tid, "todo"))}
                          >退回待办</button>
                        </>
                      )}
                      {task.status === "done" && (
                        <button
                          className="btn btn-sm btn-ghost"
                          type="button"
                          disabled={busyId === task.id}
                          onClick={() => run(task.id, (tid) => api.setTaskStatus(tid, "doing"))}
                        >重新打开</button>
                      )}
                    </div>
                  )}
                </article>
              ))}
            </div>
          </section>
        ))}
      </div>
    </>
  );
}
