import { useEffect,useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import api from "../api/api";
function Dashboard(){
 const navigate=useNavigate(); const {user}=useAuth(); const [stats,setStats]=useState({chats:0,memories:0,documents:0,reminders:0}); const [loading,setLoading]=useState(true);
 useEffect(()=>{if(!user)return;(async()=>{try{const [a,b,c,d]=await Promise.all([api.get("/ai/chats"),api.get("/memories"),api.get("/documents"),api.get("/reminders/")]);const arr=x=>Array.isArray(x)?x:(x?.chats||x?.memories||x?.documents||x?.reminders||[]);setStats({chats:arr(a.data).length,memories:arr(b.data).length,documents:arr(c.data).length,reminders:arr(d.data).length})}catch(e){console.error(e)}finally{setLoading(false)}})()},[user]);
 const name=user?.name||user?.email?.split("@")[0]||"there";
 const cards=[["✦","AI Chats",stats.chats,"Your private conversations.","/assistant"],["◈","Memories",stats.memories,"Things your assistant remembers.","/memories"],["▣","Documents",stats.documents,"Knowledge available to your AI.","/documents"],["◷","Reminders",stats.reminders,"Personal tasks and alerts.","/reminders"]];
 return <div className="page"><div className="container">
  <div className="topbar"><div><div className="eyebrow">Private workspace</div><h1 className="title">Good to see you, {name}.</h1><p className="subtitle">Your personal AI space — calm, private, and built around your data.</p></div><button className="btn btn-primary" onClick={()=>navigate("/assistant")}>✦ Start chatting</button></div>
  <div className="hero-grid">
   <section className="glass hero-card"><div className="eyebrow">Your assistant</div><h2 style={{fontFamily:"Space Grotesk",fontSize:28,margin:"8px 0"}}>A smarter space for your day.</h2><p className="subtitle">Ask questions, keep useful memories, bring your documents, and let your assistant help you stay organized.</p><div className="hero-actions"><button className="btn btn-primary" onClick={()=>navigate("/assistant")}>Open AI Chat →</button><button className="btn" onClick={()=>navigate("/memories")}>Manage memories</button></div></section>
   <section className="glass privacy-card" style={{cursor:"pointer"}} onClick={()=>navigate("/privacy")}><div><div className="eyebrow">Decentralized AI</div><h2 style={{margin:"7px 0"}}>Federated Learning</h2><p className="muted" style={{margin:0}}>FedAvg model active. Open Privacy Center →</p></div><div className="active-badge"><span className="pulse"/>🛡 Active</div></section>
  </div>
  <div className="stats-grid">{cards.map(([icon,title,count,desc,to])=><div className="glass stat" key={title}><div className="stat-icon">{icon}</div><div className="stat-label">{title}</div><div className="stat-value">{loading?"—":count}</div><div className="muted" style={{fontSize:13,marginBottom:15}}>{desc}</div><a href={to}>Open {title} →</a></div>)}</div>
  <section className="glass section"><div className="section-head"><div><div className="eyebrow">Quick access</div><h2>Keep your workspace moving</h2></div></div><div className="hero-actions"><button className="btn" onClick={()=>navigate("/documents")}>▣ Add a document</button><button className="btn" onClick={()=>navigate("/reminders")}>◷ Create reminder</button><button className="btn" onClick={()=>navigate("/profile")}>◎ View profile</button></div></section>
 </div></div>
}
export default Dashboard;
