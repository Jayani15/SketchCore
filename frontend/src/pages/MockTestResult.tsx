import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  Award, 
  CheckCircle2, 
  XCircle, 
  Clock, 
  Target, 
  ArrowLeft, 
  BarChart2, 
  HelpCircle 
} from 'lucide-react';
import { apiClient } from '../services/api';

export const MockTestResult: React.FC = () => {
  const { attemptId } = useParams<{ attemptId: string }>();
  const navigate = useNavigate();
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState('');

  useEffect(() => {
    if (attemptId) {
      apiClient.get(`/test-attempts/${attemptId}/results`)
        .then(res => {
          if (res.data?.success) {
            setResult(res.data.data);
          }
        })
        .catch(() => setLoadError('Could not load these practice results. Try returning to the mock-test list.'))
        .finally(() => setLoading(false));
    }
  }, [attemptId]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="w-8 h-8 border-4 border-brand-200 border-t-brand-600 rounded-full animate-spin"></div>
      </div>
    );
  }

  if (loadError || !result) {
    return (
      <div role="alert" className="max-w-3xl mx-auto rounded-2xl border border-rose-200 bg-rose-50 p-5 text-sm text-rose-800">
        {loadError || 'No submitted practice result was found.'}
      </div>
    );
  }

  const { attempt, question_solutions, subjective_questions_pending: subjectivePending } = result;
  const correctCount = question_solutions.filter((q: any) => q.marks_obtained > 0).length;
  const incorrectCount = question_solutions.filter((q: any) => q.marks_obtained < 0).length;
  const unattemptedCount = question_solutions.length - correctCount - incorrectCount;
  const accuracy = Math.round((correctCount / Math.max(correctCount + incorrectCount, 1)) * 100);

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Top Navigation */}
      <div className="flex items-center justify-between">
        <button
          onClick={() => navigate('/mock-tests')}
          className="flex items-center gap-1.5 text-xs font-semibold text-surface-500 hover:text-surface-900"
        >
          <ArrowLeft className="w-4 h-4" /> Back to Mock Tests
        </button>

        <button
          onClick={() => navigate('/dashboard')}
          className="px-4 py-2 bg-brand-600 hover:bg-brand-700 text-white font-semibold text-xs rounded-xl shadow-xs"
        >
          Go to Dashboard
        </button>
      </div>

      {/* Scorecard Hero */}
      <div className="bg-gradient-to-r from-surface-900 via-surface-800 to-brand-950 p-8 rounded-2xl text-white shadow-xl flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div className="space-y-2">
          <span className="text-xs font-bold uppercase tracking-wider bg-brand-500/20 text-brand-300 border border-brand-500/30 px-3 py-1 rounded-full">
          Practice Paper Review
          </span>
          <h2 className="text-2xl font-bold">{attempt.test_title}</h2>
          <p className="text-xs text-surface-400">Attempt ID: {attempt.id.slice(0, 8)} • Part B is self-reviewed</p>
        </div>

        <div className="flex items-center gap-6 bg-white/5 backdrop-blur-md p-5 rounded-2xl border border-white/10">
          <div>
            <p className="text-xs text-surface-400 font-medium">Part A Score</p>
            <h3 className="text-3xl font-extrabold text-brand-400 mt-0.5">
              {attempt.total_score} <span className="text-sm text-surface-400 font-normal">/ 200</span>
            </h3>
          </div>
          <div className="w-px h-10 bg-white/10"></div>
          <div>
            <p className="text-xs text-surface-400 font-medium">Accuracy</p>
            <h3 className="text-3xl font-extrabold text-emerald-400 mt-0.5">{accuracy}%</h3>
          </div>
        </div>
      </div>

      {subjectivePending > 0 && (
        <div className="rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
          Part A is scored automatically. Part B ({subjectivePending} prompts, 100 marks) is not included in this score;
          review your drawings with the practice rubrics below.
        </div>
      )}

      {/* Performance Summary Metrics */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-white p-5 rounded-2xl border border-surface-200 shadow-xs flex items-center gap-4">
          <div className="w-10 h-10 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center border border-emerald-200">
            <CheckCircle2 className="w-5 h-5" />
          </div>
          <div>
            <p className="text-xs font-medium text-surface-500">Correct Answers</p>
            <h4 className="text-lg font-bold text-surface-900">{correctCount} Questions</h4>
          </div>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-surface-200 shadow-xs flex items-center gap-4">
          <div className="w-10 h-10 rounded-xl bg-rose-50 text-rose-600 flex items-center justify-center border border-rose-200">
            <XCircle className="w-5 h-5" />
          </div>
          <div>
            <p className="text-xs font-medium text-surface-500">Incorrect / Penalized</p>
            <h4 className="text-lg font-bold text-surface-900">{incorrectCount} Questions</h4>
          </div>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-surface-200 shadow-xs flex items-center gap-4">
          <div className="w-10 h-10 rounded-xl bg-surface-100 text-surface-600 flex items-center justify-center border border-surface-200">
            <Clock className="w-5 h-5" />
          </div>
          <div>
            <p className="text-xs font-medium text-surface-500">Time Expended</p>
            <h4 className="text-lg font-bold text-surface-900">
              {Math.floor(attempt.time_spent_seconds / 60)} Mins {attempt.time_spent_seconds % 60}s
            </h4>
          </div>
        </div>
      </div>

      {/* Solutions & Analysis Breakdown */}
      <div className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs space-y-6">
        <div className="flex items-center justify-between border-b border-surface-100 pb-3">
          <h3 className="font-bold text-base text-surface-900">Detailed Solutions & Step-by-Step Analysis</h3>
          <span className="text-xs text-surface-500">{question_solutions.length} Questions</span>
        </div>

        <div className="space-y-6">
          {question_solutions.map((q: any, idx: number) => {
            const isCorrect = q.marks_obtained > 0;
            return (
              <div 
                key={q.id}
                className={`p-5 rounded-xl border space-y-3 ${
                  isCorrect ? 'border-emerald-200 bg-emerald-50/20' : 'border-surface-200 bg-surface-50/40'
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="w-6 h-6 rounded-md bg-surface-100 text-surface-800 font-bold text-xs flex items-center justify-center">
                      Q{idx + 1}
                    </span>
                    <span className="text-xs font-bold px-2 py-0.5 rounded bg-brand-100 text-brand-700">
                      {q.question_type}
                    </span>
                  </div>

                  <span className={`text-xs font-bold px-2.5 py-1 rounded-lg ${
                    q.question_type === 'SUBJECTIVE'
                      ? 'bg-amber-100 text-amber-800'
                      : isCorrect ? 'bg-emerald-100 text-emerald-800' : 'bg-surface-200 text-surface-700'
                  }`}>
                    {q.question_type === 'SUBJECTIVE' ? 'Self-review pending' : `Marks: ${q.marks_obtained ?? 0}`}
                  </span>
                </div>

                <p className="text-sm font-semibold text-surface-900 leading-relaxed">
                  {q.statement}
                </p>

                {q.question_type === 'SUBJECTIVE' && q.subjective_text && (
                  <div className="rounded-lg border border-surface-200 bg-white p-3 text-xs text-surface-700">
                    <span className="font-bold text-surface-900">Your self-review notes:</span>
                    <p className="mt-1 whitespace-pre-wrap">{q.subjective_text}</p>
                  </div>
                )}

                {/* For Options */}
                {q.options && q.options.length > 0 && (
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 pt-2">
                    {q.options.map((opt: any) => {
                      const isCorrectOpt = opt.is_correct === 1;
                      const isStudentSelected = (q.selected_options || []).includes(opt.id);

                      let optClass = "border-surface-200 bg-white text-surface-700";
                      if (isCorrectOpt) {
                        optClass = "border-emerald-400 bg-emerald-50 text-emerald-900 font-bold";
                      } else if (isStudentSelected && !isCorrectOpt) {
                        optClass = "border-rose-400 bg-rose-50 text-rose-900";
                      }

                      return (
                        <div key={opt.id} className={`p-2.5 rounded-lg border text-xs flex items-center gap-2 ${optClass}`}>
                          <span className="font-bold">{opt.option_identifier}.</span>
                          <span>{opt.option_text}</span>
                          {isCorrectOpt && <span className="text-[10px] text-emerald-700 ml-auto font-bold">(Correct)</span>}
                        </div>
                      );
                    })}
                  </div>
                )}

                {/* Explanation */}
                {q.explanation && (
                  <div className="p-3.5 bg-white rounded-xl border border-surface-200 text-xs text-surface-700 leading-relaxed space-y-1">
                    <span className="font-bold text-surface-900">
                      {q.question_type === 'SUBJECTIVE' ? 'Practice rubric:' : 'Solution:'}
                    </span>
                    <p>{q.explanation}</p>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
