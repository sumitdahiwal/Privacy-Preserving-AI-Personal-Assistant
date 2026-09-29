import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

function DashboardLayout({ children }) {
  const navigate = useNavigate();
  const { logout } = useAuth();
  const handleLogout = () => { logout?.(); localStorage.removeItem("token"); localStorage.removeItem("access_token"); navigate("/login",{replace:true}); };
  const links = [
    ["/dashboard", "⌂", "Dashboard"],
    ["/assistant", "✦", "AI Chat"],
    ["/memories", "◈", "Memories"],
    ["/documents", "▣", "Documents"],
    ["/reminders", "◷", "Reminders"],
    ["/privacy", "🛡", "Privacy & FL"],
    ["/profile", "◎", "Profile"],
  ];
  return <div className="app-shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-orb">✦</div><div><strong>Privacy AI</strong><small>Private personal assistant</small></div></div>
      <nav className="side-nav">{links.map(([to,icon,label])=><NavLink key={to} to={to} className="side-link"><span>{icon}</span>{label}</NavLink>)}</nav>
      <div className="side-bottom"><button className="logout" onClick={handleLogout}>↪ &nbsp; Sign out</button></div>
    </aside>
    <main className="app-main with-sidebar">{children}</main>
  </div>;
}
export default DashboardLayout;
