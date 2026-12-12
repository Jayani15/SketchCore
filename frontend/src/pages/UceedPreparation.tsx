import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Compass, CheckCircle2, PlayCircle, HelpCircle, ArrowRight, ExternalLink } from 'lucide-react';
import { apiClient } from '../services/api';
import { SubjectTree } from '../types';

export const UceedPreparation: React.FC = () => {
  const navigate = useNavigate();
  const [subjects, setSubjects] = useState<SubjectTree[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState('');

  useEffect(() => {
    apiClient.get('/exams/UCEED/syllabus')
      .then(res => {
        if (res.data?.success) {
          setSubjects(res.data.data.subjects || []);
        }
      })
      .catch(() => setLoadError('Could not load the UCEED syllabus. Check that the backend is running, then try again.'))
      .finally(() => setLoading(false));
  }, []);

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
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-amber-50 text-amber-600 flex items-center justify-center border border-amber-200">
            <Compass className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-surface-900">UCEED Comprehensive Syllabus Hub</h2>
            <p className="text-xs text-surface-500">UCEED 2027 syllabus • Part A and Part B</p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button 
            onClick={() => navigate('/practice?exam=UCEED')}
            className="px-3.5 py-2 bg-brand-50 text-brand-700 hover:bg-brand-100 font-semibold text-xs rounded-xl border border-brand-200"
          >
            Practice UCEED Questions
          </button>
          <button 
            onClick={() => navigate('/mock-tests')}
            className="px-3.5 py-2 bg-brand-600 text-white hover:bg-brand-700 font-semibold text-xs rounded-xl shadow-xs"
          >
            Take Full Simulation
          </button>
          <a
            href="https://www.uceed.iitb.ac.in/2027/syllabus.html"
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1 px-3 py-2 text-xs font-semibold text-surface-600 hover:text-brand-700"
          >
            Official syllabus <ExternalLink className="w-3.5 h-3.5" />
          </a>
        </div>
      </div>

      {/* Subjects & Topics Hierarchy */}
      <div className="space-y-6">
        {subjects.map((sub, sIdx) => (
          <div key={sub.subject_id} className="bg-white rounded-2xl border border-surface-200 shadow-xs p-6 space-y-4">
            <div className="flex items-center justify-between border-b border-surface-100 pb-3">
              <div className="flex items-center gap-2.5">
                <span className="w-6 h-6 rounded-lg bg-surface-100 text-surface-700 font-bold text-xs flex items-center justify-center">
                  0{sIdx + 1}
                </span>
                <h3 className="font-bold text-base text-surface-900">{sub.subject_name}</h3>
              </div>
              <span className="text-xs font-medium text-surface-500">
                {sub.topics.length} Topics
              </span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {sub.topics.map(topic => (
                <button
                  type="button"
                  key={topic.id}
                  onClick={() => navigate(`/uceed/topics/${topic.id}`)}
                  className="w-full p-4 text-left rounded-xl border border-surface-200 hover:border-brand-300 hover:shadow-xs hover:bg-brand-50/10 transition-all cursor-pointer group flex flex-col justify-between"
                >
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                        topic.difficulty === 'Beginner' ? 'bg-emerald-50 text-emerald-700' :
                        topic.difficulty === 'Advanced' ? 'bg-purple-50 text-purple-700' :
                        'bg-blue-50 text-blue-700'
                      }`}>
                        {topic.difficulty}
                      </span>
                      {topic.is_completed ? (
                        <span className="flex items-center gap-1 text-[11px] font-semibold text-emerald-600">
                          <CheckCircle2 className="w-3.5 h-3.5" /> Completed
                        </span>
                      ) : (
                        <span className="text-[11px] text-surface-400">~{topic.estimated_study_minutes} mins</span>
                      )}
                    </div>

                    <h4 className="font-bold text-sm text-surface-900 group-hover:text-brand-600 transition-colors">
                      {topic.title}
                    </h4>
                    <p className="text-xs text-surface-500 mt-1 line-clamp-2">
                      {topic.summary}
                    </p>
                  </div>

                  <div className="flex items-center justify-between mt-4 pt-3 border-t border-surface-100 text-[11px] text-surface-500">
                    <div className="flex items-center gap-3">
                      <span className="flex items-center gap-1">
                        <HelpCircle className="w-3.5 h-3.5 text-surface-400" />
                        {topic.question_count ?? 0} Questions
                      </span>
                      <span className="flex items-center gap-1">
                        <PlayCircle className="w-3.5 h-3.5 text-surface-400" />
                        {topic.video_count ?? 0} Videos
                      </span>
                    </div>
                    <span className="text-brand-600 font-semibold group-hover:translate-x-0.5 transition-transform flex items-center">
                      Study <ArrowRight className="w-3 h-3 ml-0.5" />
                    </span>
                </div>
                </button>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
