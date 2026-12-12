import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { AppLayout } from './components/layout/AppLayout';

import { Login } from './pages/Login';
import { Dashboard } from './pages/Dashboard';
import { UceedPreparation } from './pages/UceedPreparation';
import { TopicDetail } from './pages/TopicDetail';
import { PracticeArena } from './pages/PracticeArena';
import { MockTests } from './pages/MockTests';
import { MockTestRunner } from './pages/MockTestRunner';
import { MockTestResult } from './pages/MockTestResult';
import { AiMentor } from './pages/AiMentor';
import { StudyPlanner } from './pages/StudyPlanner';
import { Analytics } from './pages/Analytics';
import { AdminPortal } from './pages/AdminPortal';

const ProtectedRoute: React.FC<{ children: React.ReactNode; adminOnly?: boolean }> = ({ 
  children, 
  adminOnly = false 
}) => {
  const { isAuthenticated, isAdmin, loading } = useAuth();

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-surface-50">
        <div className="w-8 h-8 border-4 border-brand-200 border-t-brand-600 rounded-full animate-spin"></div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (adminOnly && !isAdmin) {
    return <Navigate to="/dashboard" replace />;
  }

  return <>{children}</>;
};

export const App: React.FC = () => {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          {/* Public Auth Route */}
          <Route path="/login" element={<Login />} />

          {/* Distraction-Free Fullscreen Mock Test Runner */}
          <Route 
            path="/mock-tests/live/:attemptId" 
            element={
              <ProtectedRoute>
                <MockTestRunner />
              </ProtectedRoute>
            } 
          />

          {/* Standard Authenticated App Shell */}
          <Route 
            path="/" 
            element={
              <ProtectedRoute>
                <AppLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<Navigate to="/dashboard" replace />} />
            <Route path="dashboard" element={<Dashboard />} />
            <Route path="uceed" element={<UceedPreparation />} />
            <Route path="uceed/topics/:topicId" element={<TopicDetail />} />
            <Route path="learning-hub" element={<UceedPreparation />} />
            <Route path="practice" element={<PracticeArena />} />
            <Route path="mock-tests" element={<MockTests />} />
            <Route path="mock-tests/results/:attemptId" element={<MockTestResult />} />
            <Route path="ai-mentor" element={<AiMentor />} />
            <Route path="planner" element={<StudyPlanner />} />
            <Route path="analytics" element={<Analytics />} />
            <Route path="bookmarks" element={<PracticeArena />} />

            {/* Admin Protected Route */}
            <Route 
              path="admin" 
              element={
                <ProtectedRoute adminOnly>
                  <AdminPortal />
                </ProtectedRoute>
              } 
            />
          </Route>

          {/* Catch-all */}
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
};

export default App;
