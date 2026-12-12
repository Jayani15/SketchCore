import React, { useState } from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { Topbar } from './Topbar';

export const AppLayout: React.FC = () => {
  const [menuOpen, setMenuOpen] = useState(false);
  const { pathname } = useLocation();
  const pageTitles: Record<string, [string, string]> = {
    '/dashboard': ['Dashboard', 'Your UCEED preparation at a glance'],
    '/uceed': ['UCEED Preparation', 'Official syllabus areas, topic lessons and resources'],
    '/learning-hub': ['Learning Hub', 'Explore UCEED learning topics'],
    '/practice': ['Practice Arena', 'Practise UCEED questions with feedback'],
    '/mock-tests': ['Mock Tests', 'Timed UCEED practice simulations'],
    '/ai-mentor': ['AI Mentor', 'Ask questions about UCEED topics'],
    '/planner': ['Study Planner', 'Organise your UCEED preparation'],
    '/analytics': ['Analytics', 'Review your recorded study progress'],
    '/bookmarks': ['Bookmarks', 'Review saved practice material'],
    '/admin': ['Administration', 'Manage the UCEED learning workspace'],
  };
  const page = pathname.startsWith('/uceed/topics/')
    ? ['Topic lesson', 'Study the concept, then practise it']
    : pathname.startsWith('/mock-tests/results/')
    ? ['Practice results', 'Review your answers and self-review prompts']
    : pageTitles[pathname] || ['UCEED Preparation', 'Your UCEED study workspace'];

  return (
    <div className="min-h-screen bg-surface-50 text-surface-900 flex">
      {menuOpen && (
        <button
          aria-label="Close navigation"
          className="fixed inset-0 z-30 bg-surface-900/40 lg:hidden"
          onClick={() => setMenuOpen(false)}
        />
      )}
      <Sidebar open={menuOpen} onClose={() => setMenuOpen(false)} />
      <div className="flex-1 lg:ml-64 flex flex-col min-w-0">
        <Topbar
          title={page[0]}
          subtitle={page[1]}
          onMenu={() => setMenuOpen(true)}
        />
        <main className="flex-1 p-3 sm:p-5 lg:p-6 overflow-y-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
