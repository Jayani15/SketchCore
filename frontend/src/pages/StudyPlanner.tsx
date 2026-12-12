import React, { useEffect, useState } from 'react';
import { 
  CalendarCheck, 
  Clock, 
  Target, 
  CheckCircle2, 
  Circle, 
  Plus, 
  Sparkles, 
  ArrowRight 
} from 'lucide-react';
import { apiClient } from '../services/api';

export const StudyPlanner: React.FC = () => {
  const [plannerData, setPlannerData] = useState<any>(null);
  const [newGoalTitle, setNewGoalTitle] = useState('');
  const [newGoalCat, setNewGoalCat] = useState<'PRACTICE' | 'VIDEO' | 'REVISION' | 'MOCK'>('PRACTICE');
  const [loading, setLoading] = useState(true);

  const fetchPlanner = () => {
    apiClient.get('/planner')
      .then(res => {
        if (res.data?.success) {
          setPlannerData(res.data.data);
        }
      })
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchPlanner();
  }, []);

  const handleToggleGoal = async (goalId: string) => {
    try {
      await apiClient.post(`/planner/goals/${goalId}/toggle`);
      setPlannerData((prev: any) => ({
        ...prev,
        daily_goals: prev.daily_goals.map((g: any) => 
          g.id === goalId ? { ...g, is_completed: !g.is_completed } : g
        )
      }));
    } catch (e) {
      console.error(e);
    }
  };

  const handleAddGoal = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newGoalTitle.trim()) return;
    try {
      const res = await apiClient.post('/planner/goals', {
        title: newGoalTitle,
        category: newGoalCat
      });
      if (res.data?.success) {
        setPlannerData((prev: any) => ({
          ...prev,
          daily_goals: [...prev.daily_goals, res.data.data]
        }));
        setNewGoalTitle('');
      }
    } catch (e) {
      console.error(e);
    }
  };

  if (loading || !plannerData) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="w-8 h-8 border-4 border-brand-200 border-t-brand-600 rounded-full animate-spin"></div>
      </div>
    );
  }

  const { plan, daily_goals } = plannerData;

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Target Exam Countdown Hero */}
      <div className="bg-gradient-to-r from-blue-700 via-indigo-700 to-brand-800 p-8 rounded-2xl text-white shadow-lg flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div className="space-y-2">
          <span className="text-xs font-bold uppercase tracking-wider bg-white/20 backdrop-blur-md px-3 py-1 rounded-full">
            Target Goal: {plan.target_exam}
          </span>
          <h2 className="text-2xl font-bold">UCEED Study Roadmap</h2>
          <p className="text-xs text-indigo-100 max-w-md">
            Check the official UCEED website for current exam dates. Use this suggested roadmap to organise your preparation.
          </p>
        </div>

        <div className="flex items-center gap-4 bg-white/10 backdrop-blur-md p-4 rounded-2xl border border-white/10 text-center">
          <div>
            <span className="text-xl font-extrabold text-amber-300">{plan.days_remaining ?? '—'}</span>
            <p className="text-[11px] text-indigo-200 uppercase font-bold mt-0.5">{plan.days_remaining == null ? 'Check exam date' : 'Days Left'}</p>
          </div>
          <div className="w-px h-10 bg-white/20"></div>
          <div>
            <span className="text-3xl font-extrabold text-white">{plan.allocated_daily_hours}h</span>
            <p className="text-[11px] text-indigo-200 uppercase font-bold mt-0.5">Daily Goal</p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Weekly Roadmap Milestones */}
        <div className="md:col-span-2 bg-white p-6 rounded-2xl border border-surface-200 shadow-xs space-y-4">
          <div className="flex items-center justify-between border-b border-surface-100 pb-3">
            <h3 className="font-bold text-base text-surface-900">4-Week Preparation Roadmap</h3>
            <span className="text-xs font-bold text-brand-600 bg-brand-50 px-2.5 py-1 rounded-lg">
              Suggested sequence
            </span>
          </div>

          <div className="space-y-3">
            {plan.weekly_milestones?.map((m: any, idx: number) => (
              <div 
                key={idx}
                className={`p-4 rounded-xl border flex items-center justify-between ${
                  m.status === 'COMPLETED' 
                    ? 'bg-emerald-50/40 border-emerald-200 text-emerald-900' 
                    : m.status === 'IN_PROGRESS'
                    ? 'bg-brand-50/40 border-brand-200 text-brand-900'
                    : 'bg-surface-50 border-surface-200 text-surface-700'
                }`}
              >
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-bold font-mono px-2 py-0.5 rounded bg-white/70">
                      {m.week}
                    </span>
                    <h4 className="text-sm font-bold">{m.focus}</h4>
                  </div>
                </div>

                <span className={`text-[10px] font-bold px-2.5 py-1 rounded-full uppercase tracking-wider ${
                  m.status === 'COMPLETED' ? 'bg-emerald-100 text-emerald-800' :
                  m.status === 'IN_PROGRESS' ? 'bg-brand-100 text-brand-800' :
                  'bg-surface-200 text-surface-600'
                }`}>
                  {m.status}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Daily Goals Checklist & Add Form */}
        <div className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs flex flex-col justify-between space-y-5">
          <div className="space-y-4">
            <h3 className="font-bold text-base text-surface-900">Daily Task Checklist</h3>

            <div className="space-y-2.5">
              {daily_goals.map((goal: any) => (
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
                    <p className={`text-xs font-medium ${goal.is_completed ? 'line-through text-surface-400' : 'text-surface-800'}`}>
                      {goal.title}
                    </p>
                    <span className="text-[10px] font-bold text-surface-400 uppercase mt-0.5 inline-block">
                      {goal.category}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Add Goal Form */}
          <form onSubmit={handleAddGoal} className="pt-4 border-t border-surface-100 space-y-2">
            <input
              type="text"
              placeholder="Add new study goal..."
              value={newGoalTitle}
              onChange={(e) => setNewGoalTitle(e.target.value)}
              className="w-full px-3 py-2 text-xs rounded-xl border border-surface-200 focus:border-brand-500 outline-none"
            />
            <div className="flex gap-2">
              <select
                value={newGoalCat}
                onChange={(e: any) => setNewGoalCat(e.target.value)}
                className="text-xs px-2 py-1.5 rounded-lg border border-surface-200 bg-surface-50 text-surface-700 outline-none flex-1"
              >
                <option value="PRACTICE">Practice</option>
                <option value="VIDEO">Video</option>
                <option value="REVISION">Revision</option>
                <option value="MOCK">Mock Exam</option>
              </select>
              <button
                type="submit"
                className="px-3 py-1.5 bg-brand-600 hover:bg-brand-700 text-white text-xs font-bold rounded-lg transition-colors"
              >
                Add
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};
