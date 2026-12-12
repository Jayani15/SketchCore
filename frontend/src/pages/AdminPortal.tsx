import React, { useEffect, useState } from 'react';
import { 
  ShieldAlert, 
  Users, 
  Plus, 
  BookOpen, 
  HelpCircle, 
  CheckCircle2, 
  FileText 
} from 'lucide-react';
import { apiClient } from '../services/api';

export const AdminPortal: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'users' | 'questions' | 'ingestion'>('users');
  const [users, setUsers] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  // New Student Form
  const [newUserEmail, setNewUserEmail] = useState('');
  const [newUserName, setNewUserName] = useState('');
  const [newUserPass, setNewUserPass] = useState('');

  // Ingest Document Form
  const [docTitle, setDocTitle] = useState('');
  const [docExam, setDocExam] = useState('UCEED');
  const [docContent, setDocContent] = useState('');

  // Status feedback
  const [actionMessage, setActionMessage] = useState('');
  const [actionIsError, setActionIsError] = useState(false);

  const fetchUsers = () => {
    setLoading(true);
    apiClient.get('/admin/users')
      .then(res => {
        if (res.data?.success) {
          setUsers(res.data.data || []);
        }
      })
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchUsers();
  }, []);

  const handleCreateUser = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await apiClient.post('/admin/users', {
        email: newUserEmail,
        full_name: newUserName,
        password: newUserPass,
        role: 'student'
      });
      if (res.data?.success) {
        setActionIsError(false);
        setActionMessage('Student account created successfully!');
        setNewUserEmail('');
        setNewUserName('');
        setNewUserPass('');
        fetchUsers();
      }
    } catch (e: any) {
      setActionIsError(true);
      setActionMessage(e.response?.data?.detail || e.response?.data?.error || 'Failed to create student account');
    }
  };

  const handleIngestDocument = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!docTitle || !docContent) return;
    try {
      const res = await apiClient.post('/admin/ai/ingest', {
        title: docTitle,
        exam_code: docExam,
        content: docContent
      });
      if (res.data?.success) {
        setActionIsError(false);
        setActionMessage(`Document "${docTitle}" ingested successfully into ${res.data.data.chunks_created} vector chunks!`);
        setDocTitle('');
        setDocContent('');
      }
    } catch (e) {
      console.error(e);
      setActionIsError(true);
      setActionMessage('Failed to ingest document');
    }
  };

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Header */}
      <div className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-rose-50 text-rose-600 flex items-center justify-center border border-rose-200">
            <ShieldAlert className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-surface-900">Platform Administration Console</h2>
            <p className="text-xs text-surface-500">Manage user access, question banks, and AI knowledge base</p>
          </div>
        </div>

        <span className="text-xs font-bold text-rose-700 bg-rose-50 px-3 py-1 rounded-lg border border-rose-200">
          Super Admin Mode
        </span>
      </div>

      {actionMessage && (
        <div
          role={actionIsError ? 'alert' : 'status'}
          className={`p-4 border text-xs font-semibold rounded-xl flex items-center gap-2 ${
            actionIsError
              ? 'bg-rose-50 border-rose-200 text-rose-800'
              : 'bg-emerald-50 border-emerald-200 text-emerald-800'
          }`}
        >
          {actionIsError
            ? <ShieldAlert className="w-4 h-4 text-rose-600" />
            : <CheckCircle2 className="w-4 h-4 text-emerald-600" />}
          <span>{actionMessage}</span>
        </div>
      )}

      {/* Tabs */}
      <div className="flex items-center gap-2 border-b border-surface-200 pb-2">
        <button
          onClick={() => { setActiveTab('users'); setActionMessage(''); }}
          className={`px-4 py-2 rounded-xl text-xs font-bold transition-all ${
            activeTab === 'users' ? 'bg-brand-600 text-white' : 'text-surface-600 hover:bg-surface-100'
          }`}
        >
          User Management
        </button>
        <button
          onClick={() => { setActiveTab('ingestion'); setActionMessage(''); }}
          className={`px-4 py-2 rounded-xl text-xs font-bold transition-all ${
            activeTab === 'ingestion' ? 'bg-brand-600 text-white' : 'text-surface-600 hover:bg-surface-100'
          }`}
        >
          AI Knowledge Ingestion
        </button>
      </div>

      {/* Tab 1: Users */}
      {activeTab === 'users' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 bg-white p-6 rounded-2xl border border-surface-200 shadow-xs space-y-4">
            <h3 className="font-bold text-base text-surface-900">Authorized Platform Users</h3>
            <div className="divide-y divide-surface-100">
              {users.map(u => (
                <div key={u.id} className="py-3 flex items-center justify-between">
                  <div>
                    <h4 className="font-bold text-xs text-surface-900">{u.full_name}</h4>
                    <p className="text-[11px] text-surface-500">{u.email}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded-full uppercase bg-surface-100 text-surface-700">
                      {u.role}
                    </span>
                    <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs space-y-4">
            <h3 className="font-bold text-base text-surface-900">Provision Private Student</h3>
            <form onSubmit={handleCreateUser} className="space-y-3">
              <div>
                <label className="text-xs font-bold text-surface-600">Full Name</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Siddharth Verma"
                  value={newUserName}
                  onChange={(e) => setNewUserName(e.target.value)}
                  className="w-full px-3 py-2 text-xs rounded-xl border border-surface-200 outline-none focus:border-brand-500 mt-1"
                />
              </div>

              <div>
                <label className="text-xs font-bold text-surface-600">Email Address</label>
                <input
                  type="email"
                  required
                  placeholder="student@example.com"
                  value={newUserEmail}
                  onChange={(e) => setNewUserEmail(e.target.value)}
                  className="w-full px-3 py-2 text-xs rounded-xl border border-surface-200 outline-none focus:border-brand-500 mt-1"
                />
              </div>

              <div>
                <label className="text-xs font-bold text-surface-600">Initial Password</label>
                <input
                  type="password"
                  required
                  minLength={8}
                  maxLength={128}
                  autoComplete="new-password"
                  placeholder="••••••••"
                  value={newUserPass}
                  onChange={(e) => setNewUserPass(e.target.value)}
                  className="w-full px-3 py-2 text-xs rounded-xl border border-surface-200 outline-none focus:border-brand-500 mt-1"
                />
              </div>

              <button
                type="submit"
                className="w-full py-2.5 bg-brand-600 hover:bg-brand-700 text-white font-bold text-xs rounded-xl shadow-xs transition-colors"
              >
                Create Account
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Tab 2: Knowledge Ingestion */}
      {activeTab === 'ingestion' && (
        <div className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs max-w-2xl space-y-4">
          <div>
            <h3 className="font-bold text-base text-surface-900">Ingest Verified Design Knowledge</h3>
            <p className="text-xs text-surface-500">
              Chunk and vectorize official notes to expand AI Mentor's grounded knowledge retrieval.
            </p>
          </div>

          <form onSubmit={handleIngestDocument} className="space-y-4">
            <div>
              <label className="text-xs font-bold text-surface-600">Document Title</label>
              <input
                type="text"
                required
                placeholder="e.g. Architectural 3-Point Perspective Principles"
                value={docTitle}
                onChange={(e) => setDocTitle(e.target.value)}
                className="w-full px-3 py-2 text-xs rounded-xl border border-surface-200 outline-none focus:border-brand-500 mt-1"
              />
            </div>

            <div>
              <label className="text-xs font-bold text-surface-600">Examination Mapping</label>
              <select
                value={docExam}
                onChange={(e) => setDocExam(e.target.value)}
                className="w-full px-3 py-2 text-xs rounded-xl border border-surface-200 outline-none focus:border-brand-500 mt-1"
              >
                <option value="UCEED">UCEED</option>
              </select>
            </div>

            <div>
              <label className="text-xs font-bold text-surface-600">Document Content (Text / Notes)</label>
              <textarea
                rows={8}
                required
                placeholder="Paste the official theory paragraphs, rules, or formulas here..."
                value={docContent}
                onChange={(e) => setDocContent(e.target.value)}
                className="w-full p-3.5 text-xs rounded-xl border border-surface-200 outline-none focus:border-brand-500 mt-1"
              ></textarea>
            </div>

            <button
              type="submit"
              className="px-5 py-2.5 bg-brand-600 hover:bg-brand-700 text-white font-bold text-xs rounded-xl shadow-xs transition-colors"
            >
              Chunk & Vectorize Document
            </button>
          </form>
        </div>
      )}
    </div>
  );
};
