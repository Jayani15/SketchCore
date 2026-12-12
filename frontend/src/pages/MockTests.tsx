import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Award, Clock, HelpCircle, CheckCircle, ArrowRight, ShieldCheck } from 'lucide-react';
import { apiClient } from '../services/api';
import { MockTest } from '../types';

export const MockTests: React.FC = () => {
  const navigate = useNavigate();
  const [tests, setTests] = useState<MockTest[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState('');
  const [selectedTest, setSelectedTest] = useState<MockTest | null>(null);
  const [startError, setStartError] = useState('');

  useEffect(() => {
    apiClient.get('/mock-tests')
      .then(res => {
        if (res.data?.success) {
          setTests(res.data.data || []);
        }
      })
      .catch(() => setLoadError('Could not load UCEED practice papers. Check that the backend is running and try again.'))
      .finally(() => setLoading(false));
  }, []);

  const handleStartExam = async (testId: string) => {
    try {
      const res = await apiClient.post(`/mock-tests/${testId}/start`);
      if (res.data?.success) {
        const attemptId = res.data.data.attempt_id;
        navigate(`/mock-tests/live/${attemptId}`, { state: { examData: res.data.data } });
      }
    } catch (error: any) {
      const detail = error.response?.data?.detail;
      setStartError(typeof detail === 'string' ? detail : detail?.error || 'Could not start this practice paper. Please try again.');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="w-8 h-8 border-4 border-brand-200 border-t-brand-600 rounded-full animate-spin"></div>
      </div>
    );
  }

  if (loadError) {
    return (
      <div role="alert" className="max-w-3xl mx-auto rounded-2xl border border-rose-200 bg-rose-50 p-5 text-sm text-rose-800">
        {loadError}
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      {/* Header Banner */}
      <div className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-purple-50 text-brand-600 flex items-center justify-center border border-brand-200">
            <Award className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-surface-900">UCEED Full-Length Practice</h2>
            <p className="text-xs text-surface-500">Two original 59-question papers • The next paper unlocks 3 days after completion</p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs font-semibold px-3 py-1 bg-emerald-50 text-emerald-700 border border-emerald-200 rounded-lg flex items-center gap-1.5">
            <ShieldCheck className="w-4 h-4 text-emerald-600" />
            UCEED 2027 pattern
          </span>
        </div>
      </div>

      {tests.length === 0 ? (
        <div className="rounded-2xl border border-surface-200 bg-white p-8 text-center text-sm text-surface-600">
          No UCEED practice paper is currently available.
        </div>
      ) : (
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {tests.map((test) => (
          <div 
            key={test.id} 
            className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs hover:border-brand-300 transition-all flex flex-col justify-between space-y-5"
          >
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold px-2.5 py-1 rounded-lg bg-brand-50 text-brand-700 border border-brand-100">
                  {test.exam_code} 2027 Practice Pattern
                </span>
                <span className="text-xs font-bold text-surface-500 flex items-center gap-1">
                  <Clock className="w-3.5 h-3.5 text-surface-400" /> {test.duration_minutes} Mins
                </span>
              </div>

              <h3 className="font-bold text-base text-surface-900 leading-snug">
                {test.title}
              </h3>
              <p className="text-xs text-surface-500 leading-relaxed">
                {test.description}
              </p>
            </div>

            <div className="pt-4 border-t border-surface-100 flex items-center justify-between">
              <div className="text-xs text-surface-500">
                <span className="font-bold text-surface-900">{test.total_marks} Marks</span> • {test.question_count} Questions
              </div>

              <button
                onClick={() => { setSelectedTest(test); setStartError(''); }}
                disabled={!test.available}
                className="flex items-center gap-1.5 px-4 py-2 bg-brand-600 hover:bg-brand-700 text-white font-semibold text-xs rounded-xl shadow-xs transition-colors disabled:cursor-not-allowed disabled:opacity-50"
              >
                {test.available ? 'Review & Start' : test.is_next_paper ? 'Unlocks every 3 days' : 'Not next in sequence'} <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
            {!test.available && test.next_available_at && (
              <p className="text-xs text-surface-500">
                Next paper unlocks {new Date(test.next_available_at).toLocaleString()}.
              </p>
            )}
          </div>
        ))}
      </div>
      )}

      {/* Test Instructions Modal */}
      {selectedTest && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-xs flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 space-y-5 shadow-2xl border border-surface-200">
            <div>
              <span className="text-xs font-bold text-brand-600 uppercase tracking-wider">Exam Simulator Readiness</span>
              <h3 className="text-lg font-bold text-surface-900 mt-1">{selectedTest.title}</h3>
            </div>

            <div className="p-4 bg-surface-50 rounded-xl border border-surface-200 space-y-2 text-xs text-surface-700 leading-relaxed whitespace-pre-line">
              <span className="font-bold text-surface-900">Practice paper instructions:</span>
              <br />
              {selectedTest.instructions}
            </div>
            {startError && (
              <p role="alert" className="p-3 rounded-xl border border-rose-200 bg-rose-50 text-xs font-semibold text-rose-700">
                {startError}
              </p>
            )}

            <div className="grid grid-cols-2 gap-3 text-xs">
              <div className="p-3 bg-surface-100 rounded-xl">
                <p className="text-surface-500">Duration</p>
                <p className="font-bold text-surface-900 mt-0.5">{selectedTest.duration_minutes} Minutes</p>
              </div>
              <div className="p-3 bg-surface-100 rounded-xl">
                <p className="text-surface-500">Total Marks</p>
                <p className="font-bold text-surface-900 mt-0.5">{selectedTest.total_marks} Marks</p>
              </div>
            </div>

            <div className="flex items-center justify-end gap-3 pt-2">
              <button
                onClick={() => setSelectedTest(null)}
                className="px-4 py-2 text-xs font-semibold text-surface-600 hover:bg-surface-100 rounded-xl"
              >
                Cancel
              </button>
              <button
                onClick={() => handleStartExam(selectedTest.id)}
                disabled={!selectedTest.available}
                className="px-5 py-2.5 bg-brand-600 hover:bg-brand-700 text-white font-semibold text-xs rounded-xl shadow-sm transition-all"
              >
                Confirm & Launch Simulation
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
