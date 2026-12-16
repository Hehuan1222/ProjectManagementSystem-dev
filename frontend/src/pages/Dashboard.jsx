/**
 * 统计概览页：总数、状态分布、完成率、逾期任务、按人统计。
 * 作者：贺欢 2024214353
 */
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client.js";
import { EmptyState, Loading, ProgressBar } from "../components/common.jsx";
import { useToast } from "../context/ToastContext.jsx";

export default function Dashboard() {
  const toast = useToast();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .overview()
      .then(setData)
      .catch((err) => toast.error(err.message))
      .finally(() => setLoading(false));
  }, [toast]);

  if (loading) return <Loading />;
  if (!data) return null;

  return (
    <>
      <div className="card">
        <div className="section-head">
          <h1 className="card-title" style={{ marginBottom: 0 }}>统计概览</h1>
          <Link className="btn btn-ghost btn-sm" to="/">返回项目列表</Link>
        </div>
        <div className="stat-grid">
          <div className="stat-card"><span className="stat-value">{data.projects}</span><span className="stat-label">项目总数（进行中 {data.active_projects}）</span></div>
          <div className="stat-card"><span className="stat-value">{data.total_tasks}</span><span className="stat-label">任务总数</span></div>
          <div className="stat-card"><span className="stat-value">{data.completion_rate}%</span><span className="stat-label">总体完成率</span></div>
          <div className="stat-card"><span className="stat-value">{data.overdue_count}</span><span className="stat-label">逾期任务</span></div>
        </div>

        <div className="stat-grid stat-grid-sm">
          <div className="stat-card"><span className="stat-value">{data.todo}</span><span className="stat-label">待办</span></div>
          <div className="stat-card"><span className="stat-value">{data.doing}</span><span className="stat-label">进行中</span></div>
          <div className="stat-card"><span className="stat-value">{data.done}</span><span className="stat-label">已完成</span></div>
          <div className="stat-card">
            <span className="stat-label">完成率</span>
            <ProgressBar value={data.completion_rate} />
          </div>
        </div>
      </div>

      <div className="card">
        <h2 className="card-title">逾期任务（{data.overdue_count}）</h2>
        {data.overdue.length ? (
          <table className="table">
            <thead><tr><th>#</th><th>任务</th><th>负责人</th><th>截止日期</th><th>状态</th></tr></thead>
            <tbody>
              {data.overdue.map((task) => (
                <tr key={task.id}>
                  <td>{task.id}</td>
                  <td>{task.title}</td>
                  <td>{task.assignee?.display_name || "未指派"}</td>
                  <td className="overdue-text">{task.due_date}</td>
                  <td>{task.status_label}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <EmptyState>没有逾期任务。</EmptyState>
        )}
      </div>

      <div className="card">
        <h2 className="card-title">按负责人统计</h2>
        {data.by_assignee.length ? (
          <table className="table">
            <thead><tr><th>负责人</th><th>任务数</th><th>已完成</th><th>完成进度</th></tr></thead>
            <tbody>
              {data.by_assignee.map((row) => (
                <tr key={row.user_id}>
                  <td>{row.display_name}</td>
                  <td>{row.total}</td>
                  <td>{row.done}</td>
                  <td style={{ minWidth: 160 }}>
                    <ProgressBar value={row.total ? Math.round((row.done * 100) / row.total) : 0} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <EmptyState>还没有指派给任何人的任务。</EmptyState>
        )}
      </div>
    </>
  );
}
