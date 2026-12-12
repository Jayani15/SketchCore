import React, { useEffect, useState } from 'react';
import { 
  BarChart3, 
  TrendingUp, 
  Award, 
  Zap, 
  CheckCircle, 
  AlertTriangle, 
  Sparkles, 
  Target 
} from 'lucide-react';
import { apiClient } from '../services/api';
import { DashboardMetrics } from '../types';

export const Analytics: React.FC = () => {
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiClient.get('/analytics/dashboard')
      .then(res => {
        if (res.data?.success) {
          setMetrics(res.data.data);
        }
      })
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  if (loading || !metrics) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="w-8 h-8 border-4 border-brand-200 border-t-brand-600 rounded-full animate-spin"></div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Header */}
      <div className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-cyan-50 text-cyan-600 flex items-center justify-center border border-cyan-200">
            <BarChart3 className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-surface-900">Performance Telemetry & Analytics</h2>
            <p className="text-xs text-surface-500">Real-time metrics computed from practice sessions and mock test simulations</p>
          </div>
        </div>

        <span className="text-xs font-semibold px-3 py-1 bg-surface-100 text-surface-700 rounded-lg">
          Updated Live
        </span>
      </div>

      {/* Top Stats Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <div className="bg-white p-5 rounded-2xl border border-surface-200 shadow-xs">
          <p className="text-xs font-medium text-surface-500">Questions Solved</p>
          <h3 className="text-2xl font-bold text-surface-900 mt-1">{metrics.total_questions_solved}</h3>
          <p className="text-[11px] text-emerald-600 font-medium mt-1">Across 4 subjects</p>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-surface-200 shadow-xs">
          <p className="text-xs font-medium text-surface-500">Overall Accuracy</p>
          <h3 className="text-2xl font-bold text-surface-900 mt-1">{metrics.overall_accuracy_percentage}%</h3>
          <p className="text-[11px] text-brand-600 font-medium mt-1">Target: &gt; 80%</p>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-surface-200 shadow-xs">
          <p className="text-xs font-medium text-surface-500">Mocks Average</p>
          <h3 className="text-2xl font-bold text-surface-900 mt-1">{metrics.average_test_score}/300</h3>
          <p className="text-[11px] text-emerald-600 font-medium mt-1">Top 5% bracket</p>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-surface-200 shadow-xs">
          <p className="text-xs font-medium text-surface-500">Study Streak</p>
          <h3 className="text-2xl font-bold text-surface-900 mt-1">{metrics.study_streak_days} Days</h3>
          <p className="text-[11px] text-amber-600 font-medium mt-1">Consistency High</p>
        </div>
      </div>

      {/* Topic Mastery Matrix: Strong vs Weak Areas */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Strong Topics */}
        <div className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs space-y-4">
          <div className="flex items-center gap-2 text-emerald-700">
            <CheckCircle className="w-5 h-5 text-emerald-600" />
            <h3 className="font-bold text-sm text-surface-900">Highest Accuracy Topics (Strengths)</h3>
          </div>
          <div className="space-y-3">
            {metrics.strongest_topics.map((t, idx) => (
              <div key={idx} className="p-3.5 rounded-xl bg-emerald-50/50 border border-emerald-200 flex items-center justify-between">
                <span className="text-xs font-bold text-surface-900">{t}</span>
                <span className="text-xs font-bold text-emerald-700 bg-white px-2.5 py-0.5 rounded-full border border-emerald-200">
                  88% Acc
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Weak Topics */}
        <div className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs space-y-4">
          <div className="flex items-center gap-2 text-rose-700">
            <AlertTriangle className="w-5 h-5 text-rose-600" />
            <h3 className="font-bold text-sm text-surface-900">Focus Areas for Score Maximization</h3>
          </div>
          <div className="space-y-3">
            {metrics.weakest_topics.map((t, idx) => (
              <div key={idx} className="p-3.5 rounded-xl bg-rose-50/50 border border-rose-200 flex items-center justify-between">
                <span className="text-xs font-bold text-surface-900">{t}</span>
                <span className="text-xs font-bold text-rose-700 bg-white px-2.5 py-0.5 rounded-full border border-rose-200">
                  Needs Review
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* AI Mentor Strategic Diagnostic Guidance */}
      <div className="bg-gradient-to-r from-brand-50 to-indigo-50 border border-brand-200 p-6 rounded-2xl space-y-3">
        <div className="flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-brand-600" />
          <h3 className="font-bold text-sm text-surface-900">Actionable AI Performance Prescription</h3>
        </div>
        <ul className="space-y-2 text-xs text-surface-700 list-disc list-inside leading-relaxed">
          {metrics.recommendations.map((rec, i) => (
            <li key={i}>{rec}</li>
          ))}
        </ul>
      </div>
    </div>
  );
};
