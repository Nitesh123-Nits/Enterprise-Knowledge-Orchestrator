import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Send, Database, Book, BarChart3, ChevronRight, 
  Terminal, Trash2, LayoutDashboard, Settings,
  Loader2, CheckCircle2, AlertCircle, Info,
  Cpu, Activity, Users, DollarSign, Briefcase,
  X, Maximize2, Layers, Search, Sparkles,
  ArrowUpRight, TrendingUp, ShieldCheck, Globe,
  Sun, Moon, Upload, Plus, Edit2, Save, RotateCcw,
  FileText, Eye
} from 'lucide-react';
import Markdown from 'markdown-to-jsx';

const API_BASE = "http://localhost:8000";

// --- MOCK DATA FOR UI PREVIEW (Since Backend Quota is over) ---
const MOCK_STATS = {
  db: { table_count: 6, tables: ['employees', 'departments', 'sales', 'projects', 'project_assignments', 'performance_reviews'] },
  vector: { total_vectors: 124 },
  documents: { files: ['hr_policy_2026.txt', 'expense_guidelines.txt', 'remote_work_policy.txt', 'security_handbook.txt'] }
};

const MOCK_RESPONSES = {
  "Who is our top salesperson by total revenue, and what is the maximum they can spend on a client dinner according to our policy?": {
    answer: "Our top salesperson by total revenue is **Paul Evans** (Sales Rep ID: 16), who has generated **$158,000** in total sales across multiple enterprise deals (including major contracts with Soylent Corp and Massive Dynamics).\n\nAccording to the **Enterprise Expense & Reimbursement Guidelines 2026 (Section 3)**, client entertainment dinners are capped at **$150 per person**. Any expense exceeding this amount requires VP-level approval and must include a documented business purpose and attendee list.",
    source: "analytics",
    traces: [
      { agent: "SQL Specialist", tool: "Query Execution", icon: "🗃️", input: "SELECT e.name, SUM(s.amount) as revenue FROM employees e JOIN sales s ON e.id = s.employee_id GROUP BY e.id ORDER BY revenue DESC LIMIT 1", output: "Paul Evans: $158,000" },
      { agent: "RAG Specialist", tool: "Semantic Search", icon: "📚", input: "client dinner expense limit", output: "Found in expense_guidelines.txt: 'Client dinners up to $150 per person require manager approval.'" }
    ]
  },
  "What is our remote work policy?": {
    answer: "The **Remote Work Policy 2026** allows eligible employees to work remotely up to **3 days per week**, with at least 2 days required in the office. \n\nKey requirements include:\n* **Eligibility**: Minimum 6 months of tenure.\n* **Core Hours**: Availability required from 10:00 AM to 3:00 PM.\n* **Equipment**: Use of company VPN is mandatory for all remote access.",
    source: "rag",
    traces: [
      { agent: "RAG Specialist", tool: "Document Retrieval", icon: "📚", input: "remote work policy details", output: "Retrieved 3 chunks from remote_work_policy.txt" }
    ]
  }
};

const App = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('chat');
  const [selectedTraceMsg, setSelectedTraceMsg] = useState(null);
  const [isDarkMode, setIsDarkMode] = useState(() => {
    const saved = localStorage.getItem('theme');
    return saved ? saved === 'dark' : true;
  });
  const [stats, setStats] = useState(null);
  const [dbTables, setDbTables] = useState([]);
  const [selectedTable, setSelectedTable] = useState(null);
  const [tableData, setTableData] = useState([]);
  const [isEditingRow, setIsEditingRow] = useState(null);
  const [newRowData, setNewRowData] = useState({});
  const chatEndRef = useRef(null);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const res = await fetch(`${API_BASE}/stats`);
      const data = await res.json();
      setStats(data);
      if (data.db?.tables) setDbTables(data.db.tables);
    } catch (e) {
      console.error("Failed to fetch stats", e);
    }
  };

  const fetchTableData = async (tableName) => {
    try {
      const res = await fetch(`${API_BASE}/db/${tableName}`);
      const data = await res.json();
      setTableData(data);
      setSelectedTable(tableName);
      setIsEditingRow(null);
    } catch (e) {
      console.error("Failed to fetch table data", e);
    }
  };

  useEffect(() => {
    if (isDarkMode) {
      document.documentElement.classList.add('dark');
      localStorage.setItem('theme', 'dark');
    } else {
      document.documentElement.classList.remove('dark');
      localStorage.setItem('theme', 'light');
    }
  }, [isDarkMode]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;
    
    const userMsg = { role: 'user', content: input, id: Date.now() };
    setMessages(prev => [...prev, userMsg]);
    const currentInput = input;
    setInput('');
    setIsLoading(true);

    try {
      const res = await fetch(`${API_BASE}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: currentInput })
      });
      const data = await res.json();
      
      if (!res.ok) {
        const errorMsg = data.detail || "Internal Server Error";
        if (errorMsg.includes("RESOURCE_EXHAUSTED") || errorMsg.includes("429")) {
          setMessages(prev => [...prev, { 
            role: 'assistant', 
            content: "⚠️ **API Quota Exhausted**: Your Gemini API quota has been reached. Please wait a moment or check your Google AI Studio dashboard for rate limits.", 
            id: Date.now() + 1 
          }]);
        } else {
          setMessages(prev => [...prev, { role: 'assistant', content: `❌ Error: ${errorMsg}`, id: Date.now() + 1 }]);
        }
        return;
      }

      const response = { ...data, id: Date.now() + 1, role: 'assistant' };
      setMessages(prev => [...prev, response]);
      if (response.traces) setSelectedTraceMsg(response);
    } catch (e) {
      setMessages(prev => [...prev, { role: 'assistant', content: "📡 **Connectivity Error**: Unable to reach the backend. Ensure `server.py` is running and your internet connection is stable.", id: Date.now() + 1 }]);
    } finally {
      setIsLoading(false);
      fetchStats();
    }
  };

  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    
    const formData = new FormData();
    formData.append('file', file);
    
    setIsLoading(true);
    try {
      await fetch(`${API_BASE}/upload`, { method: 'POST', body: formData });
      fetchStats();
    } catch (e) {
      console.error("Upload failed", e);
    } finally {
      setIsLoading(false);
    }
  };

  const handleDeleteDoc = async (filename) => {
    if (!confirm(`Delete ${filename}?`)) return;
    try {
      await fetch(`${API_BASE}/documents/${filename}`, { method: 'DELETE' });
      fetchStats();
    } catch (e) {
      console.error("Delete failed", e);
    }
  };

  const handleSaveRow = async (rowId = null) => {
    const method = rowId ? 'PUT' : 'POST';
    const url = rowId ? `${API_BASE}/db/${selectedTable}/${rowId}` : `${API_BASE}/db/${selectedTable}`;
    
    try {
      await fetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ data: newRowData })
      });
      fetchTableData(selectedTable);
      setIsEditingRow(null);
      setNewRowData({});
      fetchStats();
    } catch (e) {
      console.error("Save failed", e);
    }
  };

  const handleDeleteRow = async (rowId) => {
    if (!confirm("Delete this row?")) return;
    try {
      await fetch(`${API_BASE}/db/${selectedTable}/${rowId}`, { method: 'DELETE' });
      fetchTableData(selectedTable);
      fetchStats();
    } catch (e) {
      console.error("Delete failed", e);
    }
  };

  return (
    <div className={`flex h-screen w-full font-sans selection:bg-primary/30 transition-colors duration-500 ${isDarkMode ? 'bg-background text-slate-100' : 'bg-slate-50 text-slate-900'}`}>
      
      {/* Sidebar */}
      <aside className={`w-80 border-r flex flex-col z-30 transition-colors duration-500 ${isDarkMode ? 'border-white/5 bg-panel/80 backdrop-blur-2xl' : 'border-slate-200 bg-white'}`}>
        <div className="p-8">
          <div className="flex items-center gap-4 mb-10">
            <div className="relative group">
              <div className="absolute -inset-2 bg-primary rounded-2xl blur-xl opacity-20 group-hover:opacity-40 transition-opacity"></div>
              <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-primary to-secondary flex items-center justify-center relative shadow-2xl shadow-primary/20">
                <Cpu className="text-white w-7 h-7" />
              </div>
            </div>
            <div>
              <h1 className="font-black text-xl tracking-tighter leading-none italic">EKO <span className="text-primary not-italic">v2.0</span></h1>
              <p className={`text-[9px] uppercase tracking-[0.4em] font-black mt-1 ${isDarkMode ? 'text-slate-500' : 'text-slate-400'}`}>Enterprise Intelligence</p>
            </div>
          </div>

          <nav className="space-y-1.5">
            <SidebarItem icon={<LayoutDashboard size={18}/>} label="Command Center" active={activeTab === 'chat'} onClick={() => setActiveTab('chat')} isDarkMode={isDarkMode}/>
            <SidebarItem icon={<Database size={18}/>} label="Database Manager" active={activeTab === 'db'} onClick={() => setActiveTab('db')} isDarkMode={isDarkMode}/>
            <SidebarItem icon={<Book size={18}/>} label="Knowledge Matrix" active={activeTab === 'docs'} onClick={() => setActiveTab('docs')} isDarkMode={isDarkMode}/>
          </nav>
        </div>

        <div className={`mt-auto p-8 space-y-8 border-t transition-colors duration-500 ${isDarkMode ? 'bg-black/20 border-white/5' : 'bg-slate-50 border-slate-200'}`}>
          <div className="space-y-4">
             <h3 className={`text-[10px] font-black uppercase tracking-widest flex items-center gap-2 ${isDarkMode ? 'text-slate-500' : 'text-slate-400'}`}>
                <Activity size={12} className="text-primary" /> SYSTEM OVERVIEW
             </h3>
             <div className="grid grid-cols-1 gap-2.5">
                <MiniStat label="SQL Nodes" value={stats?.db?.table_count ? `${stats.db.table_count} Tables` : "Loading..."} sub="Relational" icon={<Database size={12}/>} color="bg-indigo-500/10 text-indigo-400" isDarkMode={isDarkMode} />
                <MiniStat label="KB Density" value={stats?.vector?.total_vectors ? `${stats.vector.total_vectors} Vectors` : "Loading..."} sub="FAISS Persistent" icon={<Layers size={12}/>} color="bg-sky-500/10 text-sky-400" isDarkMode={isDarkMode} />
                <MiniStat label="Documents" value={stats?.documents?.file_count ? `${stats.documents.file_count} Files` : "Loading..."} sub="Source Docs" icon={<FileText size={12}/>} color="bg-emerald-500/10 text-emerald-400" isDarkMode={isDarkMode} />
             </div>
          </div>
          
          <button className={`w-full flex items-center justify-center gap-2 py-4 rounded-2xl border transition-all text-[10px] font-black tracking-widest uppercase ${isDarkMode ? 'bg-white/5 border-white/5 text-slate-500 hover:bg-red-500/10 hover:border-red-500/20 hover:text-red-400' : 'bg-slate-100 border-slate-200 text-slate-400 hover:bg-red-50 hover:border-red-200 hover:text-red-500'}`}>
            <Trash2 size={12} /> Clear Context
          </button>
        </div>
      </aside>

      {/* Main Container */}
        <div className={`flex-1 flex flex-col relative transition-colors duration-500 ${isDarkMode ? 'bg-background/40' : 'bg-white'}`}>
          
          {/* Glass Header */}
          <header className={`h-20 border-b flex items-center px-10 justify-between backdrop-blur-md z-20 transition-colors duration-500 ${isDarkMode ? 'border-white/5 bg-background/40' : 'border-slate-200 bg-white/80'}`}>
            <div className="flex items-center gap-8">
              <div className="flex items-center gap-3">
                <div className="w-2.5 h-2.5 rounded-full bg-emerald-500 shadow-[0_0_15px_rgba(16,185,129,0.5)]"></div>
                <span className={`text-[11px] font-black tracking-[0.2em] ${isDarkMode ? 'text-slate-300' : 'text-slate-600'}`}>SYSTEM: ONLINE</span>
              </div>
              <div className={`h-6 w-px ${isDarkMode ? 'bg-white/5' : 'bg-slate-200'}`}></div>
              <div className={`flex items-center gap-2 ${isDarkMode ? 'text-slate-500' : 'text-slate-400'}`}>
                 <Globe size={14} />
                 <span className="text-[10px] font-bold uppercase tracking-widest">Global Access Tier</span>
              </div>
            </div>

            <div className="flex items-center gap-4">
               <button 
                 onClick={() => setIsDarkMode(!isDarkMode)}
                 className={`p-2.5 rounded-xl border transition-all flex items-center justify-center ${isDarkMode ? 'bg-white/5 hover:bg-white/10 border-white/5 text-secondary' : 'bg-slate-100 hover:bg-slate-200 border-slate-200 text-primary'}`}
               >
                  {isDarkMode ? <Sun size={18} /> : <Moon size={18} />}
               </button>
               <div className="px-4 py-2 rounded-xl bg-indigo-500/10 border border-indigo-500/20 text-[10px] font-bold text-indigo-400 flex items-center gap-2">
                  <Activity size={12} /> SYSTEM CONNECTED
               </div>
               <button className={`p-2.5 rounded-xl border transition-all ${isDarkMode ? 'bg-white/5 hover:bg-white/10 border-white/5 text-slate-400' : 'bg-slate-100 hover:bg-slate-200 border-slate-200 text-slate-500'}`}>
                  <Settings size={18} />
               </button>
            </div>
          </header>

        {/* Dynamic Content Area */}
        <div className="flex-1 overflow-hidden relative">
          <AnimatePresence mode="wait">
            {activeTab === 'chat' && (
              <motion.div 
                key="chat"
                initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -10 }}
                className="h-full flex flex-col"
              >
                <div className="flex-1 overflow-y-auto custom-scrollbar p-10 space-y-10 pb-32">
                  {messages.length === 0 ? <WelcomeView onExample={(ex) => setInput(ex)} isDarkMode={isDarkMode} /> : messages.map(msg => <Message key={msg.id} msg={msg} isSelected={selectedTraceMsg?.id === msg.id} onSelect={() => setSelectedTraceMsg(msg)} isDarkMode={isDarkMode} />)}
                  {isLoading && <LoadingIndicator isDarkMode={isDarkMode} />}
                  <div ref={chatEndRef} />
                </div>

                <div className={`absolute bottom-0 left-0 right-0 p-10 transition-colors duration-500 ${isDarkMode ? 'bg-gradient-to-t from-background via-background/80 to-transparent' : 'bg-gradient-to-t from-white via-white/80 to-transparent'}`}>
                  <div className="max-w-4xl mx-auto relative">
                    <div className="absolute -inset-1 bg-gradient-to-r from-primary to-secondary rounded-[2rem] blur-xl opacity-10"></div>
                    <div className={`relative border rounded-[2rem] p-2 flex items-center shadow-2xl backdrop-blur-xl transition-all ${isDarkMode ? 'bg-panel/90 border-white/10' : 'bg-white/90 border-slate-200'}`}>
                       <input 
                         type="text" value={input} onChange={e => setInput(e.target.value)} onKeyDown={e => e.key === 'Enter' && handleSend()}
                         placeholder="Query the knowledge matrix..."
                         className={`flex-1 bg-transparent border-none py-5 pl-8 pr-4 text-sm focus:outline-none font-medium ${isDarkMode ? 'placeholder:text-slate-600 text-white' : 'placeholder:text-slate-400 text-slate-900'}`}
                       />
                       <button 
                        onClick={handleSend} disabled={isLoading || !input.trim()}
                        className="p-5 bg-primary hover:bg-primary/80 rounded-[1.5rem] text-white shadow-xl shadow-primary/30 transition-all active:scale-95 disabled:opacity-30"
                       >
                         <Send size={20} />
                       </button>
                    </div>
                  </div>
                </div>
              </motion.div>
            )}

            {activeTab === 'db' && (
               <motion.div 
                 key="db" initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="h-full p-10 flex flex-col"
               >
                  <div className="flex items-center justify-between mb-8">
                    <h2 className={`text-3xl font-black italic tracking-tighter ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>Database <span className="text-primary">Manager</span></h2>
                    <div className="flex gap-2">
                       {dbTables.map(t => (
                         <button 
                           key={t} onClick={() => fetchTableData(t)}
                           className={`px-4 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest transition-all ${selectedTable === t ? 'bg-primary text-white' : isDarkMode ? 'bg-white/5 text-slate-500' : 'bg-slate-100 text-slate-600'}`}
                         >
                           {t}
                         </button>
                       ))}
                    </div>
                  </div>

                  {selectedTable ? (
                    <div className={`flex-1 border rounded-[2rem] overflow-hidden flex flex-col ${isDarkMode ? 'bg-background/50 border-white/5' : 'bg-white border-slate-200 shadow-xl'}`}>
                       <div className="p-6 border-b border-inherit flex items-center justify-between">
                          <h3 className="text-xs font-black uppercase tracking-widest text-primary">{selectedTable} Records</h3>
                          <button 
                            onClick={() => { setIsEditingRow('new'); setNewRowData({}); }}
                            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-primary text-white text-[10px] font-black uppercase tracking-widest hover:bg-primary/80 transition-all"
                          >
                             <Plus size={14} /> Add Record
                          </button>
                       </div>
                       <div className="flex-1 overflow-auto custom-scrollbar">
                          <table className="w-full text-left border-collapse">
                             <thead>
                                <tr className={`${isDarkMode ? 'bg-black/20 text-slate-500' : 'bg-slate-50 text-slate-400'} text-[10px] font-black uppercase tracking-widest`}>
                                   {tableData.length > 0 && Object.keys(tableData[0]).map(k => <th key={k} className="p-5">{k}</th>)}
                                   <th className="p-5 text-right">Actions</th>
                                </tr>
                             </thead>
                             <tbody className={`text-xs ${isDarkMode ? 'text-slate-300' : 'text-slate-600'}`}>
                                {isEditingRow === 'new' && (
                                   <tr className="bg-primary/5 border-b border-primary/10">
                                      {Object.keys(tableData[0] || {}).map(k => (
                                         <td key={k} className="p-4">
                                            {k === 'id' ? <span className="opacity-30">Auto</span> : (
                                              <input 
                                                type="text" placeholder={k}
                                                className={`w-full bg-transparent border-b border-indigo-500/20 py-1 focus:outline-none focus:border-indigo-500`}
                                                onChange={e => setNewRowData({...newRowData, [k]: e.target.value})}
                                              />
                                            )}
                                         </td>
                                      ))}
                                      <td className="p-4 text-right space-x-2">
                                         <button onClick={() => handleSaveRow()} className="text-emerald-500 hover:text-emerald-400"><Save size={16}/></button>
                                         <button onClick={() => setIsEditingRow(null)} className="text-red-500 hover:text-red-400"><X size={16}/></button>
                                      </td>
                                   </tr>
                                )}
                                {tableData.map(row => (
                                   <tr key={row.id} className={`border-b transition-colors ${isDarkMode ? 'border-white/5 hover:bg-white/2' : 'border-slate-100 hover:bg-slate-50'}`}>
                                      {Object.keys(row).map(k => (
                                         <td key={k} className="p-5">
                                            {isEditingRow === row.id && k !== 'id' ? (
                                              <input 
                                                type="text" defaultValue={row[k]}
                                                className="w-full bg-transparent border-b border-indigo-500/20 py-1 focus:outline-none"
                                                onChange={e => setNewRowData({...newRowData, [k]: e.target.value})}
                                              />
                                            ) : row[k]}
                                         </td>
                                      ))}
                                      <td className="p-5 text-right space-x-3">
                                         {isEditingRow === row.id ? (
                                            <>
                                              <button onClick={() => handleSaveRow(row.id)} className="text-emerald-500"><Save size={16}/></button>
                                              <button onClick={() => setIsEditingRow(null)} className="text-slate-400"><X size={16}/></button>
                                            </>
                                         ) : (
                                            <>
                                              <button onClick={() => { setIsEditingRow(row.id); setNewRowData(row); }} className="text-primary hover:text-primary/80 transition-colors"><Edit2 size={16}/></button>
                                              <button onClick={() => handleDeleteRow(row.id)} className="text-red-400 hover:text-red-500 transition-colors"><Trash2 size={16}/></button>
                                            </>
                                         )}
                                      </td>
                                   </tr>
                                ))}
                             </tbody>
                          </table>
                       </div>
                    </div>
                  ) : (
                    <div className="flex-1 flex flex-col items-center justify-center space-y-4 opacity-30">
                       <Database size={64} className="text-primary" />
                       <p className="text-xs font-black uppercase tracking-[0.4em]">Select a table to manage records</p>
                    </div>
                  )}
               </motion.div>
            )}

            {activeTab === 'docs' && (
               <motion.div 
                 key="docs" initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="h-full p-10 flex flex-col"
               >
                  <div className="flex items-center justify-between mb-8">
                    <h2 className={`text-3xl font-black italic tracking-tighter ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>Knowledge <span className="text-sky-400">Matrix</span></h2>
                    <label className="flex items-center gap-3 px-6 py-3 rounded-2xl bg-primary text-white text-xs font-black uppercase tracking-widest hover:bg-primary/80 transition-all cursor-pointer shadow-lg shadow-primary/20">
                       <Upload size={16} /> Upload Policy PDF
                       <input type="file" className="hidden" accept=".pdf,.txt" onChange={handleUpload} />
                    </label>
                  </div>
                  
                  <div className="grid grid-cols-1 gap-4 overflow-y-auto custom-scrollbar pr-2">
                     {stats?.documents?.files?.map((file, i) => (
                       <DocListItem 
                         key={i} name={file} size="Determined by System" type="Entity Document" 
                         isDarkMode={isDarkMode} 
                         onView={() => window.open(`${API_BASE}/static/docs/${file}`, '_blank')}
                         onDelete={() => handleDeleteDoc(file)}
                       />
                     ))}
                     {(!stats?.documents?.files || stats.documents.files.length === 0) && (
                       <div className="py-20 text-center opacity-30">
                          <Book size={48} className="mx-auto mb-4" />
                          <p className="text-[10px] font-black uppercase tracking-widest">No documents indexed yet</p>
                       </div>
                     )}
                  </div>
               </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>

      {/* Trace Inspector Sidebar */}
      <AnimatePresence>
        {selectedTraceMsg && (
          <motion.aside 
            initial={{ x: 500 }} animate={{ x: 0 }} exit={{ x: 500 }}
            className={`w-[500px] border-l z-40 flex flex-col shadow-[-40px_0_80px_rgba(0,0,0,0.6)] transition-colors duration-500 ${isDarkMode ? 'border-white/10 bg-panel/95 backdrop-blur-3xl' : 'border-slate-200 bg-white'}`}
          >
            <div className={`p-8 border-b flex items-center justify-between ${isDarkMode ? 'border-white/5' : 'border-slate-100'}`}>
               <div className="flex items-center gap-3">
                  <div className={`w-8 h-8 rounded-lg flex items-center justify-center text-indigo-400 ${isDarkMode ? 'bg-indigo-500/10' : 'bg-indigo-50'}`}>
                     <Terminal size={16} />
                  </div>
                  <h2 className={`text-xs font-black uppercase tracking-[0.3em] ${isDarkMode ? 'text-slate-300' : 'text-slate-600'}`}>Orchestration Trace</h2>
               </div>
               <button onClick={() => setSelectedTraceMsg(null)} className={`p-2 rounded-xl transition-colors ${isDarkMode ? 'hover:bg-white/5' : 'hover:bg-slate-100'}`}>
                  <X size={20} />
               </button>
            </div>

            <div className="flex-1 overflow-y-auto p-8 space-y-8 custom-scrollbar">
               {selectedTraceMsg.traces?.map((t, i) => (
                 <TraceItem key={i} trace={t} index={i} isDarkMode={isDarkMode} />
               ))}
            </div>

            <div className={`p-8 border-t ${isDarkMode ? 'bg-black/40 border-white/5' : 'bg-slate-50 border-slate-200'}`}>
               <div className="flex items-center gap-3 mb-4">
                  <ShieldCheck size={14} className="text-indigo-400" />
                  <span className={`text-[10px] font-black uppercase tracking-widest ${isDarkMode ? 'text-slate-500' : 'text-slate-400'}`}>Routing Logic</span>
               </div>
               <div className={`p-5 rounded-2xl border ${isDarkMode ? 'bg-indigo-500/5 border-indigo-500/10' : 'bg-white border-indigo-100 shadow-sm'}`}>
                  <p className={`text-[11px] font-medium leading-relaxed italic ${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
                    "Intelligent agent identified {selectedTraceMsg.source} patterns. Delegated structured queries to SQL specialist and semantic lookup to RAG specialist."
                  </p>
               </div>
            </div>
          </motion.aside>
        )}
      </AnimatePresence>

    </div>
  );
};

const SidebarItem = ({ icon, label, active, onClick, isDarkMode }) => (
  <button 
    onClick={onClick}
    className={`w-full flex items-center gap-4 px-5 py-4 rounded-2xl transition-all group ${
      active 
        ? 'bg-primary text-white shadow-2xl shadow-primary/40' 
        : isDarkMode 
          ? 'text-slate-500 hover:text-slate-200 hover:bg-white/5' 
          : 'text-slate-400 hover:text-primary hover:bg-primary/5'
    }`}
  >
    <div className={`${active ? 'text-white' : 'group-hover:text-primary'} transition-colors`}>{icon}</div>
    <span className="text-sm font-bold tracking-tight">{label}</span>
    {active && <motion.div layoutId="nav-dot" className="ml-auto w-1.5 h-1.5 rounded-full bg-white shadow-[0_0_8px_white]"/>}
  </button>
);

const MiniStat = ({ label, value, sub, icon, color, isDarkMode }) => (
  <div className={`p-4 rounded-2xl border flex items-center justify-between transition-all ${isDarkMode ? 'bg-white/2 border-white/5 hover:border-white/10' : 'bg-white border-slate-200 hover:border-primary/20 shadow-sm'}`}>
     <div className="flex items-center gap-3">
        <div className={`w-8 h-8 rounded-xl flex items-center justify-center ${color}`}>{icon}</div>
        <div>
           <div className={`text-[9px] font-black uppercase tracking-widest leading-none mb-1 ${isDarkMode ? 'text-slate-500' : 'text-slate-400'}`}>{label}</div>
           <div className={`text-xs font-black leading-none ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{value}</div>
        </div>
     </div>
     <div className={`text-[8px] font-bold uppercase italic ${isDarkMode ? 'text-slate-600' : 'text-slate-400'}`}>{sub}</div>
  </div>
);

const Message = ({ msg, isSelected, onSelect, isDarkMode }) => {
  const isUser = msg.role === 'user';
  return (
    <motion.div initial={{ opacity: 0, x: isUser ? 20 : -20 }} animate={{ opacity: 1, x: 0 }} className={`flex items-start gap-6 ${isUser ? 'flex-row-reverse' : ''}`}>
      <div className={`w-12 h-12 rounded-2xl flex items-center justify-center shrink-0 shadow-2xl transition-all ${isUser ? 'bg-primary rotate-3' : isDarkMode ? 'bg-panel border border-white/10 -rotate-3' : 'bg-white border border-slate-200 shadow-xl -rotate-3'}`}>
        {isUser ? <Users size={22} className="text-white"/> : <Cpu size={22} className="text-primary"/>}
      </div>
      <div className={`max-w-2xl ${isUser ? 'text-right' : ''}`}>
        <div className={`inline-block p-7 rounded-[2rem] leading-relaxed shadow-2xl transition-all ${isUser ? 'bg-primary/10 text-primary-content border border-primary/20' : isDarkMode ? 'bg-panel border border-white/5 text-slate-300' : 'bg-white border border-slate-200 text-slate-700'}`}>
          <div className={`markdown-body ${isDarkMode ? 'dark-markdown' : 'light-markdown'}`}><Markdown>{msg.content}</Markdown></div>
        </div>
        {!isUser && msg.traces && (
          <div className="mt-4 flex items-center gap-4">
             <button onClick={onSelect} className={`flex items-center gap-2 px-4 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest transition-all ${isSelected ? 'bg-primary text-white' : isDarkMode ? 'bg-white/5 border border-white/5 text-slate-500 hover:text-white' : 'bg-slate-100 border border-slate-200 text-slate-500 hover:bg-slate-200'}`}>
                <Terminal size={12} /> Inspect Traces
             </button>
             <div className={`text-[9px] font-black uppercase tracking-widest ${isDarkMode ? 'text-slate-700' : 'text-slate-300'}`}>Logic Tier: {msg.source}</div>
          </div>
        )}
      </div>
    </motion.div>
  );
};

const TraceItem = ({ trace, index, isDarkMode }) => (
  <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: index * 0.1 }} className="space-y-4">
     <div className="flex items-center gap-3">
        <div className="text-2xl">{trace.icon}</div>
        <div>
           <div className={`text-[9px] font-black uppercase tracking-widest ${isDarkMode ? 'text-slate-500' : 'text-slate-400'}`}>{trace.agent}</div>
           <div className={`text-xs font-bold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{trace.tool}</div>
        </div>
     </div>
     <div className={`rounded-2xl p-5 border space-y-4 transition-colors ${isDarkMode ? 'bg-black/40 border-white/5' : 'bg-slate-50 border-slate-200 shadow-sm'}`}>
        <div>
           <div className={`text-[8px] font-black uppercase mb-2 flex items-center gap-1.5 ${isDarkMode ? 'text-slate-600' : 'text-slate-400'}`}><Search size={10}/> Input Parameter</div>
           <div className={`text-[11px] font-mono leading-relaxed break-all p-3 rounded-xl border ${isDarkMode ? 'text-primary bg-black/20 border-white/5' : 'text-primary bg-white border-primary/10 shadow-inner'}`}>{trace.input}</div>
        </div>
        <div>
           <div className={`text-[8px] font-black uppercase mb-2 flex items-center gap-1.5 ${isDarkMode ? 'text-slate-600' : 'text-slate-400'}`}><CheckCircle2 size={10} className="text-emerald-500"/> Observation</div>
           <div className={`text-[11px] italic leading-relaxed ${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>{trace.output}</div>
        </div>
     </div>
     <div className="flex justify-center"><ChevronRight size={14} className={`rotate-90 ${isDarkMode ? 'text-slate-800' : 'text-slate-300'}`} /></div>
  </motion.div>
);

const WelcomeView = ({ onExample, isDarkMode }) => (
  <div className="h-full flex flex-col items-center justify-center text-center max-w-3xl mx-auto space-y-16 py-20">
    <div className="space-y-6">
       <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-primary/10 border border-primary/20 text-[10px] font-black text-primary uppercase tracking-[0.2em]">
          <Sparkles size={12} /> ENTERPRISE INTELLIGENCE SYSTEM
       </div>
       <h2 className={`text-7xl font-black tracking-tighter leading-[0.9] transition-colors duration-500 ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>Advanced Knowledge <span className="text-primary italic">Orchestrator.</span></h2>
       <p className={`text-xl font-medium max-w-2xl transition-colors duration-500 ${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
         Bridging structured relational data and complex policy documentation with agentic LangGraph flows.
       </p>
    </div>

    <div className="grid grid-cols-2 gap-4 w-full">
      {Object.keys(MOCK_RESPONSES).map((q, i) => (
        <button key={i} onClick={() => onExample(q)} className={`p-8 rounded-[2.5rem] border transition-all text-left group ${isDarkMode ? 'bg-panel/40 border-white/5 hover:border-primary/40 hover:bg-primary/5' : 'bg-white border-slate-200 hover:border-primary/40 hover:shadow-xl hover:shadow-primary/5'}`}>
           <div className={`w-10 h-10 rounded-xl flex items-center justify-center text-primary mb-4 group-hover:scale-110 transition-transform ${isDarkMode ? 'bg-white/5' : 'bg-primary/5'}`}>
              {i === 0 ? <BarChart3 size={20}/> : <Book size={20}/>}
           </div>
           <h4 className={`text-sm font-bold mb-2 ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{i === 0 ? "Hybrid Analysis" : "Policy Query"}</h4>
           <p className={`text-[11px] font-bold leading-relaxed ${isDarkMode ? 'text-slate-500' : 'text-slate-400'}`}>{q}</p>
        </button>
      ))}
    </div>
  </div>
);

const LoadingIndicator = ({ isDarkMode }) => (
  <div className="flex items-start gap-6">
    <div className={`w-12 h-12 rounded-2xl flex items-center justify-center border ${isDarkMode ? 'bg-primary/10 border-primary/20' : 'bg-primary/5 border-primary/10'}`}>
       <Loader2 className="animate-spin text-primary" size={24} />
    </div>
    <div className="mt-2.5">
       <div className="text-[11px] font-black text-primary uppercase tracking-[0.2em] animate-pulse">Orchestrating Agents...</div>
       <div className={`text-[10px] font-bold uppercase mt-1 ${isDarkMode ? 'text-slate-600' : 'text-slate-400'}`}>Accessing Relational & Semantic Tiers</div>
    </div>
  </div>
);

const ProjectCard = ({ name, status, progress, budget, isDarkMode }) => (
  <div className={`p-8 rounded-[2.5rem] border transition-all ${isDarkMode ? 'bg-slate-900/50 border-white/5 hover:border-purple-500/30' : 'bg-white border-slate-200 shadow-sm hover:shadow-md'}`}>
     <div className="flex justify-between items-start mb-6">
        <div>
           <h4 className={`text-lg font-bold mb-1 ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{name}</h4>
           <div className={`text-[10px] font-black uppercase tracking-widest ${isDarkMode ? 'text-slate-500' : 'text-slate-400'}`}>{status}</div>
        </div>
        <div className="text-xs font-black text-purple-400 bg-purple-400/10 px-3 py-1 rounded-lg">{budget}</div>
     </div>
     <div className="space-y-3">
        <div className={`flex justify-between text-[10px] font-bold uppercase ${isDarkMode ? 'text-slate-400' : 'text-slate-500'}`}>
           <span>Completion</span>
           <span>{progress}%</span>
        </div>
        <div className={`h-2 w-full rounded-full overflow-hidden ${isDarkMode ? 'bg-white/5' : 'bg-slate-100'}`}>
           <motion.div initial={{ width: 0 }} animate={{ width: `${progress}%` }} className="h-full bg-purple-500" />
        </div>
     </div>
  </div>
);

const DocListItem = ({ name, size, type, isDarkMode, onDelete, onView }) => (
  <div 
    onClick={onView}
    className={`p-6 rounded-2xl border flex items-center justify-between transition-all group cursor-pointer ${isDarkMode ? 'bg-white/2 border-white/5 hover:bg-white/5' : 'bg-white border-slate-200 hover:bg-slate-50 shadow-sm'}`}
  >
     <div className="flex items-center gap-4">
        <div className={`w-10 h-10 rounded-xl flex items-center justify-center text-sky-400 group-hover:scale-110 transition-transform ${isDarkMode ? 'bg-sky-500/10' : 'bg-sky-50'}`}>
           <Book size={20} />
        </div>
        <div>
           <div className={`text-sm font-bold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{name}</div>
           <div className={`text-[10px] font-bold uppercase tracking-widest ${isDarkMode ? 'text-slate-500' : 'text-slate-400'}`}>{type}</div>
        </div>
     </div>
     <div className="flex items-center gap-6">
        <div className={`text-[10px] font-black ${isDarkMode ? 'text-slate-600' : 'text-slate-400'}`}>{size}</div>
        <div className="flex items-center gap-2 opacity-0 group-hover:opacity-100 transition-all">
           <button 
             onClick={(e) => { e.stopPropagation(); onView(); }}
             className="p-2.5 rounded-xl hover:bg-indigo-500/10 text-slate-500 hover:text-indigo-400 transition-all"
           >
              <Eye size={16} />
           </button>
           <button 
             onClick={(e) => { e.stopPropagation(); onDelete(); }}
             className="p-2.5 rounded-xl hover:bg-red-500/10 text-slate-500 hover:text-red-400 transition-all"
           >
              <Trash2 size={16} />
           </button>
        </div>
     </div>
  </div>
);

const InsightCard = ({ title, value, delta, icon, isDarkMode }) => (
  <div className={`p-8 rounded-[2rem] border transition-all ${isDarkMode ? 'bg-slate-900/50 border-white/5 hover:border-indigo-500/30' : 'bg-white border-slate-200 shadow-sm hover:shadow-md'}`}>
     <div className={`w-12 h-12 rounded-2xl flex items-center justify-center text-indigo-400 mb-6 ${isDarkMode ? 'bg-indigo-500/10' : 'bg-indigo-50'}`}>{icon}</div>
     <div className={`text-xs font-black uppercase tracking-widest mb-2 ${isDarkMode ? 'text-slate-500' : 'text-slate-400'}`}>{title}</div>
     <div className={`text-4xl font-black mb-1 ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{value}</div>
     <div className="text-[10px] font-bold text-emerald-500 uppercase italic">{delta}</div>
  </div>
);

export default App;
