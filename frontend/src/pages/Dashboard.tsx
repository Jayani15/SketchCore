import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  CheckCircle2, 
  Circle, 
  ArrowRight, 
  Flame, 
  Target, 
  Award, 
  Zap, 
  BookOpen, 
  Compass, 
  Sparkles 
} from 'lucide-react';
import { apiClient } from '../services/api';
import { DashboardMetrics } from '../types';

export const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiClient.get('/analytics/dashboard')
      .then(res => {
        if (res.data?.success) {
          setMetrics(res.data.data);
        }
      })
      .catch(err => console.error("Failed to load dashboard metrics", err))
      .finally(() => setLoading(false));
  }, []);

  const handleToggleGoal = async (goalId: string) => {
    try {
      await apiClient.post(`/planner/goals/${goalId}/toggle`);
      if (metrics) {
        setMetrics({
          ...metrics,
          daily_goals: metrics.daily_goals.map(g => 
            g.id === goalId ? { ...g, is_completed: !g.is_completed } : g
          )
        });
      }
    } catch (e) {
      console.error(e);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="w-8 h-8 border-4 border-brand-200 border-t-brand-600 rounded-full animate-spin"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Welcome Banner */}
      <div className="bg-gradient-to-r from-brand-700 via-brand-600 to-indigo-600 rounded-2xl p-6 text-white shadow-lg shadow-brand-500/10 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <span className="text-xs font-semibold uppercase tracking-wider bg-white/20 backdrop-blur-md px-3 py-1 rounded-full text-white inline-block mb-2">
            UCEED • Your study workspace
          </span>
          <h2 className="text-2xl font-bold tracking-tight">Make steady progress toward UCEED.</h2>
          <p className="text-sm text-brand-100 mt-1 max-w-xl">
            Study the syllabus, practise questions, and review your progress at your own pace.
          </p>
        </div>
        <div className="flex gap-2.5">
          <button 
            onClick={() => navigate('/mock-tests')}
            className="px-4 py-2.5 bg-white text-brand-700 font-semibold text-xs rounded-xl hover:bg-brand-50 transition-all shadow-sm"
          >
            Attempt Mock Exam
          </button>
          <button 
            onClick={() => navigate('/practice')}
            className="px-4 py-2.5 bg-brand-800/60 hover:bg-brand-800 text-white font-semibold text-xs rounded-xl backdrop-blur-sm transition-all"
          >
            Start Practice
          </button>
        </div>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white p-5 rounded-2xl border border-surface-200 shadow-xs flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-amber-50 text-amber-600 flex items-center justify-center border border-amber-200">
            <Flame className="w-6 h-6 fill-amber-500" />
          </div>
          <div>
            <p className="text-xs font-medium text-surface-500">Study Streak</p>
            <h3 className="text-xl font-bold text-surface-900">{metrics?.study_streak_days ?? 0} Days</h3>
            <p className="text-[11px] text-surface-400 font-medium">Based on recorded study activity</p>
          </div>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-surface-200 shadow-xs flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-purple-50 text-brand-600 flex items-center justify-center border border-brand-200">
            <Target className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs font-medium text-surface-500">Questions Solved</p>
            <h3 className="text-xl font-bold text-surface-900">{metrics?.total_questions_solved ?? 0}</h3>
            <p className="text-[11px] text-surface-400">Accuracy: {metrics?.overall_accuracy_percentage ?? 0}%</p>
          </div>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-surface-200 shadow-xs flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center border border-blue-200">
            <Award className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs font-medium text-surface-500">Mocks Completed</p>
            <h3 className="text-xl font-bold text-surface-900">{metrics?.total_mock_tests_completed ?? 0}</h3>
            <p className="text-[11px] text-surface-400">Part A average: {metrics?.average_test_score ?? 0}/200</p>
          </div>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-surface-200 shadow-xs flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center border border-emerald-200">
            <Zap className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs font-medium text-surface-500">Syllabus Coverage</p>
            <h3 className="text-xl font-bold text-surface-900">{metrics?.uceed_progress_percentage ?? 0}%</h3>
            <p className="text-[11px] text-surface-400 font-medium">Topics marked complete</p>
          </div>
        </div>
      </div>

      {/* Main Grid: Syllabus Progress & Daily Goals */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Exam Syllabus Trackers */}
        <div className="lg:col-span-2 space-y-4">
          <div className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs space-y-5">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-base font-bold text-surface-900">Syllabus Completion</h3>
                <p className="text-xs text-surface-500">Track coverage across official examination patterns</p>
              </div>
              <span className="text-xs font-semibold text-brand-600 bg-brand-50 px-2.5 py-1 rounded-lg border border-brand-100">
                Verified Syllabus
              </span>
            </div>

            {/* UCEED Tracker */}
            <div 
              onClick={() => navigate('/uceed')}
              className="p-4 rounded-xl border border-surface-200 hover:border-brand-300 hover:bg-brand-50/20 transition-all cursor-pointer group"
            >
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2.5">
                  <div className="p-2 bg-amber-50 rounded-lg text-amber-600 border border-amber-200">
                    <Compass className="w-5 h-5" />
                  </div>
                  <div>
                    <h4 className="font-bold text-sm text-surface-900 group-hover:text-brand-600 transition-colors">
                      UCEED 2027
                    </h4>
                    <p className="text-xs text-surface-500">Part A: seven syllabus areas • Part B: drawing and design aptitude</p>
                  </div>
                </div>
                <div className="text-right">
                  <span className="text-sm font-bold text-surface-900">{metrics?.uceed_progress_percentage ?? 0}%</span>
                  <p className="text-[11px] text-surface-400">Completed</p>
                </div>
              </div>
              <div className="w-full bg-surface-100 h-2 rounded-full overflow-hidden">
                <div 
                  className="bg-brand-600 h-full rounded-full transition-all duration-500" 
                  style={{ width: `${metrics?.uceed_progress_percentage ?? 0}%` }}
                ></div>
              </div>
            </div>

          </div>

          {/* Quick AI Diagnostic Insight */}
          <div className="bg-gradient-to-br from-indigo-50 to-brand-50 border border-brand-200 p-5 rounded-2xl flex items-start gap-4">
            <div className="p-2.5 bg-brand-600 rounded-xl text-white shadow-sm">
              <Sparkles className="w-5 h-5" />
            </div>
            <div className="space-y-1">
              <h4 className="text-sm font-bold text-surface-900">AI Mentor Strategic Insight</h4>
              <p className="text-xs text-surface-600 leading-relaxed">
                {metrics?.recommendations[0] || "Review Color Theory and 2-point perspective setups to maximize Part B sketching marks."}
              </p>
              <button 
                onClick={() => navigate('/ai-mentor')}
                className="text-xs font-semibold text-brand-700 hover:underline inline-flex items-center gap-1 pt-1"
              >
                Chat with AI Mentor <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>

        {/* Daily Study Goals Checklist */}
        <div className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-base font-bold text-surface-900">Study Targets</h3>
              <span className="text-xs font-bold text-brand-600">
              {metrics?.daily_goals.filter(g => g.is_completed).length ?? 0} / {metrics?.daily_goals.length ?? 0} Done
              </span>
            </div>

            <div className="space-y-3">
              {metrics?.daily_goals.map((goal) => (
                <div
                  key={goal.id}
                  onClick={() => handleToggleGoal(goal.id)}
                  className={`flex items-start gap-3 p-3 rounded-xl border transition-all cursor-pointer ${
                    goal.is_completed 
                      ? 'bg-surface-50 border-surface-200 text-surface-400' 
                      : 'bg-white border-surface-200 hover:border-brand-200 text-surface-900'
                  }`}
                >
                  <button className="mt-0.5">
                    {goal.is_completed ? (
                      <CheckCircle2 className="w-4 h-4 text-emerald-500 fill-emerald-100" />
                    ) : (
                      <Circle className="w-4 h-4 text-surface-300" />
                    )}
                  </button>
                  <div className="min-w-0 flex-1">
                    <p className={`text-xs font-medium leading-snug ${goal.is_completed ? 'line-through text-surface-400' : 'text-surface-800'}`}>
                      {goal.title}
                    </p>
                    <span className="text-[10px] uppercase font-bold text-surface-400 mt-0.5 inline-block">
                      {goal.category}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <button
            onClick={() => navigate('/planner')}
            className="w-full mt-5 py-2.5 bg-surface-100 hover:bg-surface-200 text-surface-700 font-semibold text-xs rounded-xl transition-colors text-center"
          >
            Manage Study Schedule
          </button>
        </div>
      </div>
    </div>
  );
};
