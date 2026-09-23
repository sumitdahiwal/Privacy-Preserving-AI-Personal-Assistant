import {useEffect,useState} from "react";
import {sendMessage,getChatHistory,deleteChat} from "../api/ai";
function ChatPage(){
 const [conversations,setConversations]=useState([]),[activeId,setActiveId]=useState(null),[message,setMessage]=useState(""),[loading,setLoading]=useState(false),[error,setError]=useState("");
 const load=async()=>{try{const r=await getChatHistory();setConversations(r.chats||[])}catch(e){setError(e.response?.data?.detail||"Could not load chat history.")}};
 useEffect(()=>{load()},[]);
 const active=conversations.find(c=>c.id===activeId);
 const send=async()=>{const text=message.trim();if(!text||loading)return;try{setLoading(true);setError("");const r=await sendMessage(text,activeId);setMessage("");await load();if(activeId==null&&r.conversation_id!=null)setActiveId(r.conversation_id)}catch(e){setError(e.response?.data?.detail||"AI could not reply. Please try again.")}finally{setLoading(false)}};
 const remove=async(id)=>{try{await deleteChat(id);setConversations(x=>x.filter(c=>c.id!==id));if(activeId===id)setActiveId(null)}catch(e){setError("Could not delete conversation.")}};
 return <div className="chat-layout">
  <aside className="chat-side"><div className="brand"><div className="brand-orb">✦</div><div><strong>AI Chat</strong><small>Private conversations</small></div></div><button className="btn btn-primary" onClick={()=>{setActiveId(null);setMessage("");setError("")}}>＋ New conversation</button><div className="eyebrow" style={{margin:"8px 4px"}}>History</div><div className="chat-list">{conversations.length?conversations.map(c=><div key={c.id} className={"chat-item "+(c.id===activeId?"active":"")} onClick={()=>setActiveId(c.id)}><div style={{display:"flex",justifyContent:"space-between",gap:8}}><span style={{overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap"}}>{c.title||c.messages?.[0]?.message||"Conversation"}</span><button onClick={e=>{e.stopPropagation();remove(c.id)}} style={{background:"none",border:0,color:"#ef8e8e",cursor:"pointer"}}>×</button></div></div>):<div className="empty" style={{padding:20}}>No conversations yet.</div>}</div></aside>
  <main className="chat-main"><header className="chat-header"><div><div className="eyebrow">Private AI</div><strong>Assistant</strong></div><div className="active-badge"><span className="pulse"/> Protected</div></header>
   {error&&<div className="alert alert-error" style={{margin:"14px 24px 0"}}>{error}</div>}
   <div className="messages">{!active?<div className="welcome"><div className="brand-orb" style={{margin:"0 auto 18px"}}>✦</div><div className="eyebrow">Your private assistant</div><h1 className="title" style={{fontSize:38}}>What can I help you with?</h1><p className="subtitle" style={{margin:"auto"}}>Start a conversation. Your messages stay organized in one chat until you create a new one.</p></div>:<div className="bubble-wrap">{(active.messages||[]).map(item=><div key={item.id}><div className="bubble user"><div className="bubble-label">You</div>{item.message}</div><div className="bubble ai"><div className="bubble-label">AI ✦</div>{item.response}</div></div>)}</div>}</div>
   <div className="chat-input"><div className="chat-input-inner"><textarea className="textarea" rows="2" value={message} onChange={e=>setMessage(e.target.value)} onKeyDown={e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();send()}}} placeholder="Message your private AI assistant..."/><button className="btn btn-primary" disabled={loading||!message.trim()} onClick={send}>{loading?"Thinking…":"Send →"}</button></div><p className="chat-hint">Enter to send · Shift + Enter for a new line</p></div>
  </main>
 </div>
}
export default ChatPage;
