/**
 * 公共组件：导航、页脚、加载态、空态、状态/优先级徽标、进度条、权限守卫。
 * 作者：贺欢 2024214353
 */
import { Link, NavLink, Navigate, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export function Navbar() {
  const { user, isManager, logout } = useAuth();
  const linkClass = ({ isActive }) => (isActive ? "nav-link active" : "nav-link");

  return (
    <header className="site-header">
      <div className="container header-inner">
        <Link className="brand" to="/">
          <span className="brand-mark">🗂</span>
          <span>项目管理系统</span>
        </Link>

        <nav className="main-nav">
          <NavLink to="/" end className={linkClass}>项目</NavLink>
          <NavLink to="/stats" className={linkClass}>统计概览</NavLink>
        </nav>

        <div className="nav-user">
          {user ? (
            <>
              <span className="user-chip">
                {user.display_name}
                <span className="role-tag">{isManager ? "项目经理" : "成员"}</span>
              </span>
              <button className="btn btn-ghost btn-sm" type="button" onClick={logout}>退出</button>
            </>
          ) : (
            <Link className="btn btn-primary btn-sm" to="/login">登录 / 注册</Link>
          )}
        </div>
      </div>
    </header>
  );
}

export function Footer() {
  return (
    <footer className="site-footer">
      <div className="container">
        <p>项目管理系统 · 软件工程实验（实验3&amp;4） · 贺欢 2024214353</p>
        <p className="muted">React 18 + Vite 前端 · Flask REST API 后端 · SQLite 持久化</p>
      </div>
    </footer>
  );
}

export function Layout() {
  return (
    <>
      <Navbar />
      <main className="container">
        <Outlet />
      </main>
      <Footer />
    </>
  );
}

export function Loading({ text = "加载中…" }) {
  return (
    <div className="loading">
      <span className="spinner" aria-hidden="true" />
      <span className="muted">{text}</span>
    </div>
  );
}

export function EmptyState({ children }) {
  return <p className="muted empty-state">{children}</p>;
}

const STATUS_TONES = { todo: "todo", doing: "doing", done: "done" };
const PRIORITY_TONES = { low: "low", medium: "medium", high: "high" };

export function StatusBadge({ status, label }) {
  return <span className={`badge badge-${STATUS_TONES[status] || "todo"}`}>{label}</span>;
}

export function PriorityBadge({ priority, label }) {
  return <span className={`badge prio-${PRIORITY_TONES[priority] || "medium"}`}>{label}</span>;
}

export function ProgressBar({ value = 0 }) {
  return (
    <div className="progress" title={`完成度 ${value}%`}>
      <div className="progress-bar" style={{ width: `${Math.min(100, Math.max(0, value))}%` }} />
    </div>
  );
}

/** 需要登录（可限定项目经理）的页面守卫 */
export function RequireAuth({ manager = false, children }) {
  const { user, loading, isManager } = useAuth();
  const location = useLocation();

  if (loading) return <Loading text="正在校验登录状态…" />;
  if (!user) return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  if (manager && !isManager) {
    return (
      <div className="card center-card">
        <h2>没有访问权限</h2>
        <p className="muted">该操作仅项目经理可执行。</p>
        <Link className="btn btn-primary" to="/">返回项目列表</Link>
      </div>
    );
  }
  return children;
}
