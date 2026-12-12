import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { 
  Flame, 
  Filter, 
  CheckCircle2, 
  XCircle, 
  HelpCircle, 
  Bookmark, 
  ArrowRight, 
  RotateCcw,
  Sparkles 
} from 'lucide-react';
import { apiClient } from '../services/api';
import { Question } from '../types';

export const PracticeArena: React.FC = () => {
  const [searchParams] = useSearchParams();
  const [questions, setQuestions] = useState<Question[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [loading, setLoading] = useState(true);

  // Filter States
  const [examFilter, setExamFilter] = useState('UCEED');
  const [typeFilter, setTypeFilter] = useState('');
  const [difficultyFilter, setDifficultyFilter] = useState('');
  const [topicFilter, setTopicFilter] = useState(searchParams.get('topic') || '');

  // Answer states for active question
  const [selectedOptionId, setSelectedOptionId] = useState<string>('');
  const [selectedOptionIds, setSelectedOptionIds] = useState<string[]>([]);
  const [numericalValue, setNumericalValue] = useState<string>('');
  const [subjectiveText, setSubjectiveText] = useState<string>('');

  // Evaluation Result State
  const [evalResult, setEvalResult] = useState<any>(null);
  const [isVerifying, setIsVerifying] = useState(false);

  const fetchQuestions = () => {
    setLoading(true);
    setEvalResult(null);
    setSelectedOptionId('');
    setSelectedOptionIds([]);
    setNumericalValue('');
    setSubjectiveText('');

    const params = new URLSearchParams();
    if (examFilter) params.append('exam_code', examFilter);
    if (topicFilter) params.append('topic_id', topicFilter);
    if (typeFilter) params.append('question_type', typeFilter);
    if (difficultyFilter) params.append('difficulty', difficultyFilter);

    apiClient.get(`/practice/questions?${params.toString()}`)
      .then(res => {
        if (res.data?.success) {
          setQuestions(res.data.data || []);
          setCurrentIndex(0);
        }
      })
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchQuestions();
  }, [examFilter, topicFilter, typeFilter, difficultyFilter]);

  const currentQ = questions[currentIndex];

  const handleToggleMsqOption = (optId: string) => {
    if (selectedOptionIds.includes(optId)) {
      setSelectedOptionIds(selectedOptionIds.filter(id => id !== optId));
    } else {
      setSelectedOptionIds([...selectedOptionIds, optId]);
    }
  };

  const handleVerifyAnswer = async () => {
    if (!currentQ) return;
    setIsVerifying(true);
    try {
      const payload: any = {};
      if (currentQ.question_type === 'NAT') {
        payload.numerical_value = numericalValue;
      } else if (currentQ.question_type === 'MSQ') {
        payload.selected_option_ids = selectedOptionIds;
      } else if (currentQ.question_type === 'MCQ') {
        payload.selected_option_id = selectedOptionId;
      } else if (currentQ.question_type === 'SUBJECTIVE') {
        payload.subjective_text = subjectiveText;
      }

      const res = await apiClient.post(`/practice/questions/${currentQ.id}/verify`, payload);
      if (res.data?.success) {
        setEvalResult(res.data.data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setIsVerifying(false);
    }
  };

  const handleNextQuestion = () => {
    if (currentIndex < questions.length - 1) {
      setCurrentIndex(currentIndex + 1);
      setEvalResult(null);
      setSelectedOptionId('');
      setSelectedOptionIds([]);
      setNumericalValue('');
      setSubjectiveText('');
    }
  };

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Header and Filter Controls */}
      <div className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-orange-50 text-orange-600 flex items-center justify-center border border-orange-200">
              <Flame className="w-5 h-5 fill-orange-500" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-surface-900">Practice Arena</h2>
              <p className="text-xs text-surface-500">Solve topic-wise questions with instant verified feedback</p>
            </div>
          </div>

          <div className="text-xs font-semibold text-surface-500">
            {questions.length > 0 ? `Question ${currentIndex + 1} of ${questions.length}` : '0 Questions found'}
          </div>
        </div>

        {/* Filter Pills */}
        <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-surface-100">
          <span className="text-xs font-bold text-surface-400 mr-1 flex items-center gap-1">
            <Filter className="w-3.5 h-3.5" /> Filters:
          </span>

          <select
            value={examFilter}
            onChange={(e) => setExamFilter(e.target.value)}
            className="text-xs font-semibold px-3 py-1.5 rounded-xl border border-surface-200 bg-surface-50 text-surface-700 outline-none focus:border-brand-500"
          >
            <option value="UCEED">UCEED</option>
          </select>

          <select
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
            className="text-xs font-semibold px-3 py-1.5 rounded-xl border border-surface-200 bg-surface-50 text-surface-700 outline-none focus:border-brand-500"
          >
            <option value="">All Question Types</option>
            <option value="NAT">NAT (Numerical)</option>
            <option value="MSQ">MSQ (Multi-Select)</option>
            <option value="MCQ">MCQ (Single-Choice)</option>
            <option value="SUBJECTIVE">Subjective Drawing</option>
          </select>

          <select
            value={difficultyFilter}
            onChange={(e) => setDifficultyFilter(e.target.value)}
            className="text-xs font-semibold px-3 py-1.5 rounded-xl border border-surface-200 bg-surface-50 text-surface-700 outline-none focus:border-brand-500"
          >
            <option value="">All Difficulties</option>
            <option value="Easy">Easy</option>
            <option value="Medium">Medium</option>
            <option value="Hard">Hard</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div className="flex items-center justify-center h-80">
          <div className="w-8 h-8 border-4 border-brand-200 border-t-brand-600 rounded-full animate-spin"></div>
        </div>
      ) : currentQ ? (
        <div className="bg-white p-8 rounded-2xl border border-surface-200 shadow-xs space-y-6">
          {/* Question Metadata Tags */}
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="text-xs font-bold px-2.5 py-1 rounded-lg bg-brand-50 text-brand-700 border border-brand-200">
                {currentQ.question_type}
              </span>
              <span className="text-xs font-semibold text-surface-500 bg-surface-100 px-2.5 py-1 rounded-lg">
                {currentQ.difficulty}
              </span>
            </div>
            <div className="text-xs font-semibold text-emerald-600 bg-emerald-50 px-2.5 py-1 rounded-lg border border-emerald-200">
              +{currentQ.marks_positive} Marks • {currentQ.marks_negative ? `${currentQ.marks_negative > 0 ? '-' : ''}${Math.abs(currentQ.marks_negative)} Neg` : 'No Negative'}
            </div>
          </div>

          {/* Statement */}
          <div className="text-base font-semibold text-surface-900 leading-relaxed">
            {currentQ.statement}
          </div>

          {/* Interactive Answer Inputs based on Question Type */}
          <div className="space-y-3 pt-2">
            {/* NAT Input */}
            {currentQ.question_type === 'NAT' && (
              <div className="space-y-2">
                <label className="text-xs font-bold text-surface-600">Enter Numerical Value:</label>
                <input
                  type="text"
                  placeholder="e.g. 48"
                  value={numericalValue}
                  onChange={(e) => setNumericalValue(e.target.value)}
                  disabled={evalResult !== null}
                  className="w-full sm:w-64 px-4 py-2.5 text-base font-mono font-bold rounded-xl border border-surface-300 focus:border-brand-600 outline-none"
                />
              </div>
            )}

            {/* MSQ Multi-select Options */}
            {currentQ.question_type === 'MSQ' && (
              <div className="space-y-2.5">
                <p className="text-xs font-bold text-brand-700">Select ONE or MORE options (Partial marking rules apply):</p>
                {currentQ.options?.map((opt) => (
                  <div
                    key={opt.id}
                    onClick={() => !evalResult && handleToggleMsqOption(opt.id)}
                    className={`p-3.5 rounded-xl border flex items-center gap-3 cursor-pointer transition-all ${
                      selectedOptionIds.includes(opt.id)
                        ? 'border-brand-500 bg-brand-50/40 text-brand-900'
                        : 'border-surface-200 hover:border-surface-300 bg-white text-surface-800'
                    }`}
                  >
                    <div className={`w-5 h-5 rounded flex items-center justify-center font-bold text-xs border ${
                      selectedOptionIds.includes(opt.id)
                        ? 'bg-brand-600 border-brand-600 text-white'
                        : 'border-surface-300 text-surface-500'
                    }`}>
                      {opt.option_identifier}
                    </div>
                    <span className="text-sm font-medium">{opt.option_text}</span>
                  </div>
                ))}
              </div>
            )}

            {/* MCQ Single-choice Options */}
            {currentQ.question_type === 'MCQ' && (
              <div className="space-y-2.5">
                <p className="text-xs font-bold text-surface-500">Select ONE correct option:</p>
                {currentQ.options?.map((opt) => (
                  <div
                    key={opt.id}
                    onClick={() => !evalResult && setSelectedOptionId(opt.id)}
                    className={`p-3.5 rounded-xl border flex items-center gap-3 cursor-pointer transition-all ${
                      selectedOptionId === opt.id
                        ? 'border-brand-500 bg-brand-50/40 text-brand-900'
                        : 'border-surface-200 hover:border-surface-300 bg-white text-surface-800'
                    }`}
                  >
                    <div className={`w-5 h-5 rounded-full flex items-center justify-center font-bold text-xs border ${
                      selectedOptionId === opt.id
                        ? 'bg-brand-600 border-brand-600 text-white'
                        : 'border-surface-300 text-surface-500'
                    }`}>
                      {opt.option_identifier}
                    </div>
                    <span className="text-sm font-medium">{opt.option_text}</span>
                  </div>
                ))}
              </div>
            )}

            {/* Subjective Drawing Prompt */}
            {currentQ.question_type === 'SUBJECTIVE' && (
              <div className="space-y-3">
                <p className="text-xs font-bold text-surface-600">Sketching Submission & Composition Concept:</p>
                <textarea
                  rows={4}
                  placeholder="Describe your horizon line placement, vanishing points, light source angle, and proportion rationale..."
                  value={subjectiveText}
                  onChange={(e) => setSubjectiveText(e.target.value)}
                  disabled={evalResult !== null}
                  className="w-full p-3.5 text-sm rounded-xl border border-surface-200 focus:border-brand-500 outline-none"
                ></textarea>
              </div>
            )}
          </div>

          {/* Verification Feedback Banner */}
          {evalResult && (
            <div className={`p-5 rounded-xl border space-y-3 ${
              evalResult.score_is_provisional
                ? 'bg-amber-50 border-amber-200 text-amber-900'
                : evalResult.is_correct 
                ? 'bg-emerald-50 border-emerald-200 text-emerald-900' 
                : 'bg-rose-50 border-rose-200 text-rose-900'
            }`}>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  {evalResult.score_is_provisional ? (
                    <HelpCircle className="w-5 h-5 text-amber-600" />
                  ) : evalResult.is_correct ? (
                    <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                  ) : (
                    <XCircle className="w-5 h-5 text-rose-600" />
                  )}
                  <span className="font-bold text-sm">
                    {evalResult.score_is_provisional
                      ? 'Self-review this response'
                      : evalResult.is_correct ? 'Correct Answer!' : 'Incorrect / Partial Attempt'}
                  </span>
                </div>
                <span className="text-xs font-bold px-2 py-0.5 rounded bg-white/70">
                  {evalResult.score_is_provisional ? 'Not automatically scored' : `Marks Awarded: ${evalResult.marks_obtained}`}
                </span>
              </div>

              {evalResult.explanation && (
                <div className="pt-2 border-t border-black/10 text-xs leading-relaxed text-surface-700">
                  <span className="font-bold text-surface-900">Step-by-step Solution:</span>
                  <p className="mt-1">{evalResult.explanation}</p>
                </div>
              )}

              {evalResult.rubric_breakdown && (
                <div className="pt-2 border-t border-black/10 space-y-1.5 text-xs">
                  <span className="font-bold text-surface-900">Practice self-review rubric:</span>
                  {Object.entries(evalResult.rubric_breakdown).map(([k, v]: any) => (
                    <div key={k} className="flex gap-2">
                      <span className="font-semibold text-brand-800">{k}:</span>
                      <span>{v}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Action Footer */}
          <div className="flex items-center justify-between pt-4 border-t border-surface-100">
            <button
              onClick={fetchQuestions}
              className="flex items-center gap-1.5 text-xs font-semibold text-surface-500 hover:text-surface-800"
            >
              <RotateCcw className="w-3.5 h-3.5" /> Shuffle Practice Set
            </button>

            <div className="flex items-center gap-3">
              {!evalResult ? (
                <button
                  onClick={handleVerifyAnswer}
                  disabled={isVerifying}
                  className="px-5 py-2.5 bg-brand-600 hover:bg-brand-700 text-white font-semibold text-xs rounded-xl shadow-xs transition-all"
                >
                  {isVerifying ? 'Evaluating...' : 'Check Answer'}
                </button>
              ) : (
                <button
                  onClick={handleNextQuestion}
                  disabled={currentIndex >= questions.length - 1}
                  className="flex items-center gap-1 px-5 py-2.5 bg-brand-600 hover:bg-brand-700 text-white font-semibold text-xs rounded-xl shadow-xs transition-all disabled:opacity-50"
                >
                  Next Question <ArrowRight className="w-3.5 h-3.5" />
                </button>
              )}
            </div>
          </div>
        </div>
      ) : (
        <div className="bg-white p-12 text-center rounded-2xl border border-surface-200 text-surface-500 space-y-2">
          <p className="font-semibold">No questions match the selected filter criteria.</p>
          <button 
          onClick={() => { setExamFilter('UCEED'); setTypeFilter(''); setDifficultyFilter(''); setTopicFilter(''); }}
            className="text-xs font-bold text-brand-600 hover:underline"
          >
            Clear all filters
          </button>
        </div>
      )}
    </div>
  );
};
