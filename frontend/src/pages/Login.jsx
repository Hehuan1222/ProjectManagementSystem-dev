/**
 * 登录 / 注册页（同一个卡片内切换）。
 * 作者：贺欢 2024214353
 */
import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";
import { useToast } from "../context/ToastContext.jsx";

export default function Login() {
  const { login, register } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();
  const location = useLocation();

  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ username: "", password: "", display_name: "", role: "member" });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  function update(key) {
    return (event) => setForm((prev) => ({ ...prev, [key]: event.target.value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const result =
        mode === "login"
          ? await login(form.username.trim(), form.password)
          : await register(form);
      toast.success(result.message);
      navigate(location.state?.from || "/");
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="auth-wrap">
      <div className="card auth-card">
        <h1 className="card-title">{mode === "login" ? "登录" : "注册新账号"}</h1>
        <p className="muted">项目管理系统 · 贺欢 2024214353</p>

        <div className="tabs">
          <button
            className={`tab ${mode === "login" ? "active" : ""}`}
            type="button"
            onClick={() => { setMode("login"); setError(""); }}
          >登录</button>
          <button
            className={`tab ${mode === "register" ? "active" : ""}`}
            type="button"
            onClick={() => { setMode("register"); setError(""); }}
          >注册</button>
        </div>

        <form className="form" onSubmit={handleSubmit}>
          {error && <div className="form-error">{error}</div>}

          <label className="field">
            <span>用户名</span>
            <input type="text" value={form.username} onChange={update("username")} required autoFocus />
          </label>

          {mode === "register" && (
            <label className="field">
              <span>显示名称</span>
              <input type="text" value={form.display_name} onChange={update("display_name")} placeholder="例如 张三" />
            </label>
          )}

          <label className="field">
            <span>密码</span>
            <input type="password" value={form.password} onChange={update("password")} required />
          </label>

          {mode === "register" && (
            <label className="field">
              <span>角色</span>
              <select value={form.role} onChange={update("role")}>
                <option value="member">成员</option>
                <option value="manager">项目经理</option>
              </select>
            </label>
          )}

          <button className="btn btn-primary btn-block" type="submit" disabled={submitting}>
            {submitting ? "请稍候…" : mode === "login" ? "登录" : "注册并登录"}
          </button>
        </form>

        <p className="hint" style={{ marginTop: 16 }}>
          演示账号：项目经理 <b>hehuan / hehuan123</b>，成员 <b>lisi / 123456</b>
        </p>
      </div>
    </div>
  );
}
