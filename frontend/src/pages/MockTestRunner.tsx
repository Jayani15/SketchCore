import React, { useEffect, useState, useRef } from 'react';
import { useParams, useNavigate, useLocation } from 'react-router-dom';
import { 
  Clock, 
  AlertCircle, 
  CheckCircle, 
  ChevronLeft, 
  ChevronRight, 
  ShieldAlert, 
  Save 
} from 'lucide-react';
import { apiClient } from '../services/api';

type QuestionStatus = 'NOT_VISITED' | 'NOT_ANSWERED' | 'ANSWERED' | 'MARKED_FOR_REVIEW' | 'ANSWERED_AND_MARKED';

export const MockTestRunner: React.FC = () => {
  const { attemptId } = useParams<{ attemptId: string }>();
  const navigate = useNavigate();
  const location = useLocation();

  const [examData, setExamData] = useState<any>(location.state?.examData || null);
  const [activeSectionIdx, setActiveSectionIdx] = useState(0);
  const [activeQuestionIdx, setActiveQuestionIdx] = useState(0);

  // Remaining time in seconds
  const [remainingSeconds, setRemainingSeconds] = useState<number>(180 * 60);

  // Answers map: { [questionId]: { status, selected_option_ids, numerical_value, subjective_text, time_spent_seconds } }
  const [answersMap, setAnswersMap] = useState<Record<string, any>>({});

  // Confirm submit modal
  const [showSubmitModal, setShowSubmitModal] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Autosave status indicator
  const [lastSavedTime, setLastSavedTime] = useState<string>('Just now');

  const answersRef = useRef(answersMap);
  answersRef.current = answersMap;
  const remainingSecondsRef = useRef(remainingSeconds);
  remainingSecondsRef.current = remainingSeconds;

  // Initialize questions and answers map
  useEffect(() => {
    if (!examData) {
      // In production/recovery, fetch state from backend
      apiClient.get('/mock-tests')
        .then(() => navigate('/mock-tests'))
        .catch(() => navigate('/mock-tests'));
      return;
    }

    const initialMap: Record<string, any> = {};
    examData.sections.forEach((sec: any) => {
      sec.questions.forEach((q: any) => {
        initialMap[q.id] = {
          status: 'NOT_VISITED',
          selected_option_ids: [],
          numerical_value: '',
          subjective_text: '',
          time_spent_seconds: 0
        };
      });
    });

    // Mark very first question as NOT_ANSWERED
    const firstQ = examData.sections[0]?.questions[0];
    if (firstQ) {
      initialMap[firstQ.id].status = 'NOT_ANSWERED';
    }

    setAnswersMap(initialMap);
    setRemainingSeconds(examData.remaining_seconds || 180 * 60);
  }, []);

  // Timer countdown hook
  useEffect(() => {
    const timer = setInterval(() => {
      setRemainingSeconds(prev => {
        if (prev <= 1) {
          clearInterval(timer);
          handleFinalSubmit();
          return 0;
        }
        if (prev === 3601 && examData?.sections.length > 1) {
          setActiveSectionIdx(1);
          setActiveQuestionIdx(0);
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(timer);
  }, []);

  // Heartbeat Autosave every 12 seconds
  useEffect(() => {
    const autosaveInterval = setInterval(() => {
      if (attemptId) {
        apiClient.post(`/test-attempts/${attemptId}/heartbeat-save`, {
          answers: answersRef.current,
          time_spent_seconds: (examData?.total_duration_seconds || 10800) - remainingSecondsRef.current
        }).then(() => {
          const now = new Date();
          setLastSavedTime(now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }));
        }).catch(err => console.error("Autosave ping failed", err));
      }
    }, 12000);

    return () => clearInterval(autosaveInterval);
  }, [attemptId, examData?.total_duration_seconds]);

  if (!examData) {
    return (
      <div className="flex items-center justify-center h-screen bg-surface-100">
        <div className="w-8 h-8 border-4 border-brand-200 border-t-brand-600 rounded-full animate-spin"></div>
      </div>
    );
  }

  const currentSection = examData.sections[activeSectionIdx];
  const allQuestionsInSection = currentSection?.questions || [];
  const currentQuestion = allQuestionsInSection[activeQuestionIdx];
  const currentAns = answersMap[currentQuestion?.id] || {};

  const formatTimer = (totalSecs: number) => {
    const hours = Math.floor(totalSecs / 3600);
    const mins = Math.floor((totalSecs % 3600) / 60);
    const secs = totalSecs % 60;
    return `${hours.toString().padStart(2, '0')}:${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  // Status updates
  const updateCurrentQuestionState = (newStatus: QuestionStatus) => {
    if (!currentQuestion) return;
    setAnswersMap(prev => ({
      ...prev,
      [currentQuestion.id]: {
        ...prev[currentQuestion.id],
        status: newStatus
      }
    }));
  };

  const handleSaveAndNext = () => {
    const hasAnswered = 
      (currentAns.selected_option_ids && currentAns.selected_option_ids.length > 0) ||
      (currentAns.numerical_value && currentAns.numerical_value.trim() !== '') ||
      (currentAns.subjective_text && currentAns.subjective_text.trim() !== '');

    updateCurrentQuestionState(hasAnswered ? 'ANSWERED' : 'NOT_ANSWERED');
    navigateQuestion(activeQuestionIdx + 1);
  };

  const handleMarkForReviewAndNext = () => {
    const hasAnswered = 
      (currentAns.selected_option_ids && currentAns.selected_option_ids.length > 0) ||
      (currentAns.numerical_value && currentAns.numerical_value.trim() !== '') ||
      (currentAns.subjective_text && currentAns.subjective_text.trim() !== '');

    updateCurrentQuestionState(hasAnswered ? 'ANSWERED_AND_MARKED' : 'MARKED_FOR_REVIEW');
    navigateQuestion(activeQuestionIdx + 1);
  };

  const handleClearResponse = () => {
    if (!currentQuestion) return;
    setAnswersMap(prev => ({
      ...prev,
      [currentQuestion.id]: {
        ...prev[currentQuestion.id],
        status: 'NOT_ANSWERED',
        selected_option_ids: [],
        numerical_value: '',
        subjective_text: ''
      }
    }));
  };

  const navigateQuestion = (nextIdx: number) => {
    if (nextIdx >= 0 && nextIdx < allQuestionsInSection.length) {
      setActiveQuestionIdx(nextIdx);
      const nextQ = allQuestionsInSection[nextIdx];
      if (answersMap[nextQ.id]?.status === 'NOT_VISITED') {
        setAnswersMap(prev => ({
          ...prev,
          [nextQ.id]: { ...prev[nextQ.id], status: 'NOT_ANSWERED' }
        }));
      }
    }
  };

  const handleFinalSubmit = async () => {
    if (!attemptId) return;
    setIsSubmitting(true);
    try {
      const res = await apiClient.post(`/test-attempts/${attemptId}/submit`, {
        answers: answersRef.current,
        time_spent_seconds: (examData?.total_duration_seconds || 10800) - remainingSecondsRef.current
      });
      if (res.data?.success) {
        navigate(`/mock-tests/results/${attemptId}`);
      }
    } catch (e) {
      console.error(e);
      setIsSubmitting(false);
    }
  };

  // Palette Counts
  const allExamQuestions: any[] = [];
  examData.sections.forEach((s: any) => allExamQuestions.push(...s.questions));
  const counts = {
    answered: Object.values(answersMap).filter((a: any) => a.status === 'ANSWERED').length,
    notAnswered: Object.values(answersMap).filter((a: any) => a.status === 'NOT_ANSWERED').length,
    notVisited: Object.values(answersMap).filter((a: any) => a.status === 'NOT_VISITED').length,
    marked: Object.values(answersMap).filter((a: any) => a.status === 'MARKED_FOR_REVIEW').length,
    answeredAndMarked: Object.values(answersMap).filter((a: any) => a.status === 'ANSWERED_AND_MARKED').length,
  };

  return (
    <div className="fixed inset-0 bg-surface-100 flex flex-col z-50 select-none overflow-hidden font-sans">
      {/* Official Exam Header */}
      <header className="min-h-14 bg-surface-900 text-white px-2 sm:px-6 py-2 flex items-center justify-between gap-2 border-b border-surface-800">
        <div className="flex items-center gap-3 min-w-0">
          <div className="w-7 h-7 rounded-lg bg-brand-600 flex items-center justify-center font-bold text-xs text-white">
            P
          </div>
          <div>
            <h1 className="text-xs font-bold tracking-tight text-white truncate">{examData.mock_test.title}</h1>
            <p className="hidden sm:block text-[10px] text-surface-400">Timed practice • answers autosaved</p>
          </div>
        </div>

        <div className="flex items-center gap-2 sm:gap-5 shrink-0">
          {/* Autosave badge */}
          <span className="hidden sm:inline-flex items-center gap-1.5 text-[11px] text-surface-400">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
            Autosaved: {lastSavedTime}
          </span>

          {/* Countdown Clock */}
          <div className="flex items-center gap-2 px-3.5 py-1.5 bg-surface-800 rounded-xl border border-surface-700 text-amber-400 font-mono font-bold text-sm">
            <Clock className="w-4 h-4 text-amber-400" />
            <span>{formatTimer(remainingSeconds)}</span>
          </div>

          <button
            onClick={() => setShowSubmitModal(true)}
            className="px-2.5 sm:px-4 py-1.5 bg-rose-600 hover:bg-rose-700 text-white text-xs font-bold rounded-xl shadow-xs transition-colors"
          >
            Submit Exam
          </button>
        </div>
      </header>

      {/* Section Selection Bar */}
      <div className="bg-white border-b border-surface-200 px-3 sm:px-6 py-2 flex items-center gap-3 overflow-x-auto">
        <span className="text-xs font-bold text-surface-500 uppercase tracking-wider mr-2">Sections:</span>
        {examData.sections.map((sec: any, idx: number) => (
          <button
            key={sec.section_id}
            disabled={(idx === 1 && remainingSeconds > 3600) || (idx === 0 && remainingSeconds <= 3600)}
            onClick={() => {
              if ((idx === 1 && remainingSeconds > 3600) || (idx === 0 && remainingSeconds <= 3600)) return;
              setActiveSectionIdx(idx);
              setActiveQuestionIdx(0);
            }}
            className={`px-3 py-1 rounded-xl text-xs font-semibold transition-all whitespace-nowrap ${
              activeSectionIdx === idx
                ? 'bg-brand-600 text-white shadow-xs'
                : 'bg-surface-100 text-surface-700 hover:bg-surface-200'
            } disabled:cursor-not-allowed disabled:opacity-40`}
          >
            {sec.section_name}
          </button>
        ))}
      </div>

      {/* Main Examination Workspace */}
      <div className="flex-1 min-h-0 flex flex-col lg:flex-row overflow-hidden">
        {/* Left: Active Question Area */}
        <div className="flex-1 min-h-0 min-w-0 flex flex-col justify-between bg-white overflow-y-auto p-3 sm:p-8 border-r border-surface-200">
          <div className="space-y-6 max-w-4xl">
            {/* Question Header & Marking Scheme */}
            <div className="flex items-center justify-between pb-3 border-b border-surface-100">
              <span className="text-xs font-bold text-surface-900 bg-surface-100 px-3 py-1 rounded-lg">
                Question {activeQuestionIdx + 1}
              </span>

              <div className="flex items-center gap-2 text-xs font-semibold">
                <span className="px-2 py-0.5 rounded bg-brand-50 text-brand-700 font-mono">
                  Type: {currentQuestion?.question_type}
                </span>
                <span className="text-emerald-600 bg-emerald-50 px-2 py-0.5 rounded">
                  +{currentQuestion?.marks_positive} Marks
                </span>
                {currentQuestion && currentQuestion.marks_negative !== 0 && (
                  <span className="text-rose-600 bg-rose-50 px-2 py-0.5 rounded">
                    {currentQuestion.marks_negative > 0 ? -currentQuestion.marks_negative : currentQuestion.marks_negative} Neg
                  </span>
                )}
              </div>
            </div>

            {/* Question Statement */}
            <div className="text-base font-semibold text-surface-900 leading-relaxed">
              {currentQuestion?.statement}
            </div>

            {/* Response Section */}
            <div className="pt-4 space-y-4">
              {/* NAT Numerical Pad */}
              {currentQuestion?.question_type === 'NAT' && (
                <div className="space-y-2">
                  <label className="text-xs font-bold text-surface-600">Your Numerical Answer:</label>
                  <input
                    type="text"
                    value={currentAns.numerical_value || ''}
                    onChange={(e) => {
                      setAnswersMap(prev => ({
                        ...prev,
                        [currentQuestion.id]: {
                          ...prev[currentQuestion.id],
                          numerical_value: e.target.value
                        }
                      }));
                    }}
                    placeholder="Enter numbers (e.g. 48)"
                    className="w-full sm:w-64 px-4 py-2.5 text-lg font-mono font-bold rounded-xl border border-surface-300 focus:border-brand-600 outline-none"
                  />
                </div>
              )}

              {/* MSQ Multi-select Checkboxes */}
              {currentQuestion?.question_type === 'MSQ' && (
                <div className="space-y-2.5">
                  <p className="text-xs font-bold text-brand-700">Choose all applicable options:</p>
                  {currentQuestion?.options?.map((opt: any) => {
                    const isSelected = (currentAns.selected_option_ids || []).includes(opt.id);
                    return (
                      <div
                        key={opt.id}
                        onClick={() => {
                          const currentSelected = currentAns.selected_option_ids || [];
                          const updated = isSelected 
                            ? currentSelected.filter((id: string) => id !== opt.id)
                            : [...currentSelected, opt.id];
                          setAnswersMap(prev => ({
                            ...prev,
                            [currentQuestion.id]: {
                              ...prev[currentQuestion.id],
                              selected_option_ids: updated
                            }
                          }));
                        }}
                        className={`p-4 rounded-xl border flex items-center gap-3 cursor-pointer transition-all ${
                          isSelected
                            ? 'border-brand-500 bg-brand-50/50 text-brand-900'
                            : 'border-surface-200 hover:border-surface-300 text-surface-800'
                        }`}
                      >
                        <div className={`w-5 h-5 rounded flex items-center justify-center font-bold text-xs border ${
                          isSelected ? 'bg-brand-600 border-brand-600 text-white' : 'border-surface-300'
                        }`}>
                          {opt.option_identifier}
                        </div>
                        <span className="text-sm font-medium">{opt.option_text}</span>
                      </div>
                    );
                  })}
                </div>
              )}

              {/* MCQ Single-choice Radios */}
              {currentQuestion?.question_type === 'MCQ' && (
                <div className="space-y-2.5">
                  <p className="text-xs font-bold text-surface-500">Choose ONE option:</p>
                  {currentQuestion?.options?.map((opt: any) => {
                    const isSelected = (currentAns.selected_option_ids || [])[0] === opt.id;
                    return (
                      <div
                        key={opt.id}
                        onClick={() => {
                          setAnswersMap(prev => ({
                            ...prev,
                            [currentQuestion.id]: {
                              ...prev[currentQuestion.id],
                              selected_option_ids: [opt.id]
                            }
                          }));
                        }}
                        className={`p-4 rounded-xl border flex items-center gap-3 cursor-pointer transition-all ${
                          isSelected
                            ? 'border-brand-500 bg-brand-50/50 text-brand-900'
                            : 'border-surface-200 hover:border-surface-300 text-surface-800'
                        }`}
                      >
                        <div className={`w-5 h-5 rounded-full flex items-center justify-center font-bold text-xs border ${
                          isSelected ? 'bg-brand-600 border-brand-600 text-white' : 'border-surface-300'
                        }`}>
                          {opt.option_identifier}
                        </div>
                        <span className="text-sm font-medium">{opt.option_text}</span>
                      </div>
                    );
                  })}
                </div>
              )}

              {/* Subjective Drawing Workspace */}
              {currentQuestion?.question_type === 'SUBJECTIVE' && (
                <div className="space-y-3">
                  <p className="text-xs font-bold text-surface-600">Draw your response on paper, then use these notes to self-review:</p>
                  <textarea
                    rows={6}
                    value={currentAns.subjective_text || ''}
                    onChange={(e) => {
                      setAnswersMap(prev => ({
                        ...prev,
                        [currentQuestion.id]: {
                          ...prev[currentQuestion.id],
                          subjective_text: e.target.value
                        }
                      }));
                    }}
                    placeholder="Note your user, composition, viewpoint, proportions, and design decisions..."
                    className="w-full p-4 text-sm rounded-xl border border-surface-300 focus:border-brand-600 outline-none"
                  ></textarea>
                </div>
              )}
            </div>
          </div>

          {/* Bottom Action Controls */}
          <div className="pt-6 border-t border-surface-200 flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <button
                onClick={handleClearResponse}
                className="px-3.5 py-2 text-xs font-semibold text-surface-600 hover:bg-surface-100 rounded-xl transition-colors"
              >
                Clear Response
              </button>
              <button
                onClick={handleMarkForReviewAndNext}
                className="px-3.5 py-2 text-xs font-semibold bg-purple-50 text-purple-700 hover:bg-purple-100 border border-purple-200 rounded-xl transition-colors"
              >
                Mark for Review & Next
              </button>
            </div>

            <div className="flex items-center gap-2">
              <button
                onClick={() => navigateQuestion(activeQuestionIdx - 1)}
                disabled={activeQuestionIdx === 0}
                className="flex items-center gap-1 px-3.5 py-2 text-xs font-semibold text-surface-700 hover:bg-surface-100 rounded-xl border border-surface-200 disabled:opacity-40"
              >
                <ChevronLeft className="w-3.5 h-3.5" /> Previous
              </button>
              <button
                onClick={handleSaveAndNext}
                className="flex items-center gap-1 px-5 py-2 text-xs font-bold bg-brand-600 hover:bg-brand-700 text-white rounded-xl shadow-xs transition-colors"
              >
                Save & Next <ChevronRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>

        {/* Right: High-Fidelity Question Palette Sidebar */}
        <div className="w-full lg:w-80 max-h-44 lg:max-h-none shrink-0 bg-surface-50 p-3 sm:p-5 flex flex-col justify-between overflow-y-auto border-t lg:border-t-0 lg:border-l border-surface-200">
          <div className="space-y-5">
            {/* Legend */}
            <div className="p-3 bg-white rounded-xl border border-surface-200 space-y-2 text-[11px] font-medium text-surface-600">
              <div className="grid grid-cols-2 gap-2">
                <div className="flex items-center gap-1.5">
                  <span className="w-3 h-3 rounded bg-emerald-500"></span>
                  <span>Answered ({counts.answered})</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <span className="w-3 h-3 rounded bg-rose-500"></span>
                  <span>Not Answered ({counts.notAnswered})</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <span className="w-3 h-3 rounded bg-purple-500"></span>
                  <span>Review ({counts.marked})</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <span className="w-3 h-3 rounded bg-surface-300"></span>
                  <span>Not Visited ({counts.notVisited})</span>
                </div>
              </div>
            </div>

            {/* Question Numbers Grid */}
            <div>
              <h4 className="text-xs font-bold text-surface-900 mb-3 uppercase tracking-wider">
                {currentSection?.section_name}
              </h4>
              <div className="grid grid-cols-5 gap-2">
                {allQuestionsInSection.map((q: any, idx: number) => {
                  const status: QuestionStatus = answersMap[q.id]?.status || 'NOT_VISITED';
                  const isActive = activeQuestionIdx === idx;

                  let bgClass = "bg-surface-200 text-surface-700";
                  if (status === 'ANSWERED') bgClass = "bg-emerald-500 text-white font-bold";
                  else if (status === 'NOT_ANSWERED') bgClass = "bg-rose-500 text-white font-bold";
                  else if (status === 'MARKED_FOR_REVIEW') bgClass = "bg-purple-500 text-white font-bold";
                  else if (status === 'ANSWERED_AND_MARKED') bgClass = "bg-purple-600 text-white font-bold ring-2 ring-emerald-400";

                  return (
                    <button
                      key={q.id}
                      onClick={() => navigateQuestion(idx)}
                      className={`h-9 rounded-lg text-xs font-mono transition-all flex items-center justify-center relative ${bgClass} ${
                        isActive ? 'ring-2 ring-brand-600 ring-offset-2' : ''
                      }`}
                    >
                      {idx + 1}
                    </button>
                  );
                })}
              </div>
            </div>
          </div>

          <div className="pt-4 border-t border-surface-200">
            <button
              onClick={() => setShowSubmitModal(true)}
              className="w-full py-2.5 bg-brand-700 hover:bg-brand-800 text-white font-bold text-xs rounded-xl shadow-xs transition-colors"
            >
              Finish & Submit Test
            </button>
          </div>
        </div>
      </div>

      {/* Submit Confirmation Modal */}
      {showSubmitModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 space-y-5 shadow-2xl border border-surface-200">
            <div className="text-center space-y-1">
              <ShieldAlert className="w-10 h-10 text-brand-600 mx-auto" />
              <h3 className="text-lg font-bold text-surface-900">Confirm Test Submission</h3>
              <p className="text-xs text-surface-500">Are you sure you want to finalize your examination attempt?</p>
            </div>

            <div className="bg-surface-50 p-4 rounded-xl border border-surface-200 grid grid-cols-2 gap-3 text-xs">
              <div>
                <p className="text-surface-500">Answered Questions:</p>
                <p className="font-bold text-emerald-600 text-base">{counts.answered + counts.answeredAndMarked}</p>
              </div>
              <div>
                <p className="text-surface-500">Unattempted Questions:</p>
                <p className="font-bold text-rose-600 text-base">{counts.notAnswered + counts.notVisited}</p>
              </div>
            </div>

            <div className="flex items-center justify-end gap-3 pt-2">
              <button
                onClick={() => setShowSubmitModal(false)}
                disabled={isSubmitting}
                className="px-4 py-2 text-xs font-semibold text-surface-600 hover:bg-surface-100 rounded-xl"
              >
                Resume Exam
              </button>
              <button
                onClick={handleFinalSubmit}
                disabled={isSubmitting}
                className="px-5 py-2.5 bg-rose-600 hover:bg-rose-700 text-white font-bold text-xs rounded-xl shadow-xs transition-all"
              >
                {isSubmitting ? 'Evaluating Marks...' : 'Yes, Submit Now'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
