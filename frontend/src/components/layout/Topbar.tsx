import React from 'react';
import { Sparkles, Menu } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

interface TopbarProps {
  title?: string;
  subtitle?: string;
  onMenu?: () => void;
}

export const Topbar: React.FC<TopbarProps> = ({ 
  title = "Dashboard", 
  subtitle = "Welcome back to your preparation journey",
  onMenu
}) => {
  const navigate = useNavigate();

  return (
    <header className="min-h-16 bg-white border-b border-surface-200 px-3 sm:px-6 py-2 flex items-center justify-between gap-2 sticky top-0 z-20">
      <div className="flex items-center gap-3 min-w-0">
        <button
          aria-label="Open navigation"
          onClick={onMenu}
          className="lg:hidden p-2 rounded-lg border border-surface-200 text-surface-600"
        >
          <Menu className="w-5 h-5" />
        </button>
        <div className="min-w-0">
        <h2 className="text-base font-bold text-surface-900 leading-tight truncate">{title}</h2>
        <p className="hidden sm:block text-xs text-surface-500 truncate">{subtitle}</p>
        </div>
      </div>

      <div className="flex items-center gap-2 shrink-0">
        <button
          onClick={() => navigate('/ai-mentor')}
          className="flex items-center gap-1.5 px-3 py-1.5 bg-brand-50 hover:bg-brand-100 text-brand-700 border border-brand-200 rounded-xl text-xs font-semibold transition-all shadow-xs"
        >
          <Sparkles className="w-3.5 h-3.5 text-brand-600" />
          <span className="hidden sm:inline">Ask AI Mentor</span>
        </button>
      </div>
    </header>
  );
};
