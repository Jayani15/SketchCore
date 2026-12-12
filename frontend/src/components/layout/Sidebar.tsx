import React from 'react';
import { NavLink } from 'react-router-dom';
import { 
  LayoutDashboard, 
  Compass, 
  BookOpen, 
  Flame, 
  Award, 
  Bot, 
  CalendarCheck, 
  BarChart3, 
  Bookmark, 
  ShieldAlert, 
  LogOut 
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

interface SidebarProps {
  open?: boolean;
  onClose?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ open = true, onClose }) => {
  const { user, logout, isAdmin } = useAuth();
  const closeOnNavigate = () => onClose?.();

  const navClass = ({ isActive }: { isActive: boolean }) =>
    `flex items-center gap-3 px-3.5 py-2.5 rounded-xl font-medium text-sm transition-all duration-150 ${
      isActive
        ? 'bg-brand-600 text-white shadow-sm shadow-brand-500/20'
        : 'text-surface-600 hover:text-surface-900 hover:bg-surface-100'
    }`;

  return (
    <aside className={`w-64 bg-white border-r border-surface-200 flex flex-col h-screen fixed left-0 top-0 select-none z-40 transition-transform duration-200 ${open ? 'translate-x-0' : '-translate-x-full'} lg:translate-x-0`}>
      {/* Brand Header */}
      <div className="p-5 border-b border-surface-200 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-brand-700 to-brand-500 flex items-center justify-center text-white font-bold text-lg shadow-md shadow-brand-500/25">
            P
          </div>
          <div>
            <h1 className="font-bold text-surface-900 tracking-tight text-lg leading-none">PrepFaster</h1>
            <p className="text-[11px] text-surface-400 font-medium mt-0.5">UCEED Study Guide</p>
          </div>
        </div>
        <span className="text-[10px] font-semibold bg-brand-50 text-brand-700 border border-brand-200/60 px-2 py-0.5 rounded-full">
          v1.0
        </span>
      </div>

      {/* Navigation Sections */}
      <div className="flex-1 overflow-y-auto px-3.5 py-4 space-y-6">
        {/* OVERVIEW */}
        <div>
          <div className="px-3 mb-2 text-[11px] font-bold uppercase tracking-wider text-surface-400">
            Overview
          </div>
          <nav className="space-y-1">
            <NavLink to="/dashboard" onClick={closeOnNavigate} className={navClass}>
              <LayoutDashboard className="w-4 h-4" />
              <span>Dashboard</span>
            </NavLink>
          </nav>
        </div>

        {/* PREPARATION */}
        <div>
          <div className="px-3 mb-2 text-[11px] font-bold uppercase tracking-wider text-surface-400">
            Preparation
          </div>
          <nav className="space-y-1">
            <NavLink to="/uceed" onClick={closeOnNavigate} className={navClass}>
              <Compass className="w-4 h-4 text-amber-500" />
              <span>UCEED Prep</span>
            </NavLink>
            <NavLink to="/learning-hub" onClick={closeOnNavigate} className={navClass}>
              <BookOpen className="w-4 h-4 text-emerald-500" />
              <span>Learning Hub</span>
            </NavLink>
            <NavLink to="/practice" onClick={closeOnNavigate} className={navClass}>
              <Flame className="w-4 h-4 text-orange-500" />
              <span>Practice Arena</span>
            </NavLink>
            <NavLink to="/mock-tests" onClick={closeOnNavigate} className={navClass}>
              <Award className="w-4 h-4 text-purple-500" />
              <span>Mock Tests</span>
            </NavLink>
          </nav>
        </div>

        {/* MY LEARNING */}
        <div>
          <div className="px-3 mb-2 text-[11px] font-bold uppercase tracking-wider text-surface-400">
            My Learning
          </div>
          <nav className="space-y-1">
            <NavLink to="/ai-mentor" onClick={closeOnNavigate} className={navClass}>
              <Bot className="w-4 h-4 text-indigo-500" />
              <div className="flex items-center justify-between flex-1">
                <span>AI Mentor</span>
                <span className="text-[10px] bg-brand-100 text-brand-700 px-1.5 py-0.2 rounded font-semibold">RAG</span>
              </div>
            </NavLink>
            <NavLink to="/planner" onClick={closeOnNavigate} className={navClass}>
              <CalendarCheck className="w-4 h-4 text-blue-500" />
              <span>Study Planner</span>
            </NavLink>
            <NavLink to="/analytics" onClick={closeOnNavigate} className={navClass}>
              <BarChart3 className="w-4 h-4 text-cyan-500" />
              <span>Analytics</span>
            </NavLink>
            <NavLink to="/bookmarks" onClick={closeOnNavigate} className={navClass}>
              <Bookmark className="w-4 h-4 text-yellow-500" />
              <span>Bookmarks</span>
            </NavLink>
          </nav>
        </div>

        {/* ADMIN PORTAL */}
        {isAdmin && (
          <div>
            <div className="px-3 mb-2 text-[11px] font-bold uppercase tracking-wider text-surface-400">
              Administration
            </div>
            <nav className="space-y-1">
              <NavLink to="/admin" onClick={closeOnNavigate} className={navClass}>
                <ShieldAlert className="w-4 h-4 text-rose-500" />
                <span>Admin Portal</span>
              </NavLink>
            </nav>
          </div>
        )}
      </div>

      {/* User Footer Profile */}
      <div className="p-3.5 border-t border-surface-200 bg-surface-50">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5 min-w-0">
            <div className="w-8 h-8 rounded-full bg-brand-100 text-brand-700 font-bold flex items-center justify-center text-xs border border-brand-200">
              {user?.name ? user.name[0].toUpperCase() : 'U'}
            </div>
            <div className="truncate">
              <p className="text-xs font-semibold text-surface-900 truncate">{user?.name || 'Student'}</p>
              <p className="text-[11px] text-surface-500 truncate capitalize">{user?.role || 'Guest'}</p>
            </div>
          </div>
          <button
            onClick={logout}
            title="Log out"
            className="p-1.5 text-surface-400 hover:text-rose-600 rounded-lg hover:bg-rose-50 transition-colors"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </div>
    </aside>
  );
};
