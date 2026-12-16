/**
 * 404 页面。
 * 作者：贺欢 2024214353
 */
import { Link } from "react-router-dom";

export default function NotFound() {
  return (
    <div className="card center-card">
      <h1 className="error-code">404</h1>
      <p className="muted">页面不存在，可能已被移动或删除。</p>
      <Link className="btn btn-primary" to="/">返回项目列表</Link>
    </div>
  );
}
