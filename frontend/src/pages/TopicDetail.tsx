import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  ArrowLeft, 
  CheckCircle2, 
  Circle, 
  Play, 
  Bot, 
  Sparkles, 
  Bookmark, 
  ExternalLink 
} from 'lucide-react';
import { apiClient } from '../services/api';
import { Topic, VideoResource, Question } from '../types';
import ReactMarkdown from 'react-markdown';

export const TopicDetail: React.FC = () => {
  const { topicId } = useParams<{ topicId: string }>();
  const navigate = useNavigate();
  const [topic, setTopic] = useState<Topic | null>(null);
  const [videos, setVideos] = useState<VideoResource[]>([]);
  const [questions, setQuestions] = useState<Question[]>([]);
  const [isCompleted, setIsCompleted] = useState(false);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState('');

  useEffect(() => {
    if (topicId) {
      apiClient.get(`/topics/${topicId}`)
        .then(res => {
          if (res.data?.success) {
            setTopic(res.data.data.topic);
            setVideos(res.data.data.videos || []);
            setQuestions(res.data.data.questions || []);
            setIsCompleted(Boolean(res.data.data.topic.is_completed));
          }
        })
        .catch(() => setLoadError('Could not load this UCEED lesson. Return to the syllabus and try again.'))
        .finally(() => setLoading(false));
    }
  }, [topicId]);

  const handleToggleComplete = async () => {
    if (!topicId) return;
    try {
      const res = await apiClient.post(`/topics/${topicId}/progress`);
      if (res.data?.success) {
        setIsCompleted(res.data.data.is_completed);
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

  if (loadError || !topic) {
    return (
      <div role="alert" className="max-w-3xl mx-auto rounded-2xl border border-rose-200 bg-rose-50 p-5 text-sm text-rose-800">
        {loadError || 'This topic could not be found in the UCEED syllabus.'}
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Top Breadcrumb & Action bar */}
      <div className="flex items-center justify-between">
        <button
          onClick={() => navigate(-1)}
          className="flex items-center gap-1.5 text-xs font-semibold text-surface-500 hover:text-surface-900 transition-colors"
        >
          <ArrowLeft className="w-4 h-4" /> Back to Syllabus
        </button>

        <div className="flex items-center gap-2.5">
          <button
            onClick={() => navigate(`/ai-mentor?topic=${encodeURIComponent(topic.title)}`)}
            className="flex items-center gap-1.5 px-3 py-1.5 bg-brand-50 text-brand-700 hover:bg-brand-100 border border-brand-200 rounded-xl text-xs font-semibold shadow-xs"
          >
            <Sparkles className="w-3.5 h-3.5" /> Ask AI Mentor
          </button>

          <button
            onClick={handleToggleComplete}
            className={`flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl text-xs font-semibold transition-all shadow-xs ${
              isCompleted
                ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                : 'bg-brand-600 text-white hover:bg-brand-700'
            }`}
          >
            {isCompleted ? <CheckCircle2 className="w-4 h-4 text-emerald-600" /> : <Circle className="w-4 h-4" />}
            {isCompleted ? 'Completed' : 'Mark as Completed'}
          </button>
        </div>
      </div>

      {/* Main Topic Header */}
      <div className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs space-y-2">
        <div className="flex items-center gap-2">
          <span className="text-[10px] font-bold uppercase tracking-wider bg-surface-100 text-surface-600 px-2.5 py-0.5 rounded-full">
            {topic.difficulty}
          </span>
          <span className="text-xs text-surface-400">• Estimated: {topic.estimated_study_minutes} mins</span>
        </div>
        <h1 className="text-2xl font-bold text-surface-900">{topic.title}</h1>
        <p className="text-sm text-surface-600 leading-relaxed">{topic.summary}</p>
      </div>

          {/* Curated YouTube Video Section */}
          {videos.length > 0 ? (
        <div className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-bold text-base text-surface-900 flex items-center gap-2">
              <Play className="w-4 h-4 text-rose-500 fill-rose-500" /> Curated Video Lecture
            </h3>
            <span className="text-xs text-surface-400">{videos[0].channel_name}</span>
          </div>

          <div className="aspect-video w-full rounded-xl overflow-hidden bg-black shadow-md">
            <iframe
              src={`https://www.youtube-nocookie.com/embed/${videos[0].youtube_video_id}?rel=0&modestbranding=1`}
              title={videos[0].title}
              className="w-full h-full border-0"
              referrerPolicy="strict-origin-when-cross-origin"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
              allowFullScreen
            ></iframe>
          </div>

          <div className="pt-2">
            <h4 className="font-bold text-sm text-surface-900">{videos[0].title}</h4>
            <p className="text-xs text-surface-500 mt-1">{videos[0].description}</p>
            <a
              href={`https://www.youtube.com/watch?v=${videos[0].youtube_video_id}`}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1.5 mt-3 text-xs font-bold text-rose-600 hover:text-rose-700"
            >
              Open in YouTube <ExternalLink className="w-3.5 h-3.5" />
            </a>
          </div>
        </div>
      ) : (
        <div className="bg-white p-6 rounded-2xl border border-dashed border-surface-300 text-center">
          <Play className="w-8 h-8 mx-auto text-surface-300 mb-2" />
          <p className="text-sm font-semibold text-surface-700">No video lecture linked yet</p>
          <p className="text-xs text-surface-500 mt-1">Use the AI Mentor or practice section while this topic is being updated.</p>
        </div>
      )}

      {/* Structured Lesson Markdown Content */}
      <div className="bg-white p-5 sm:p-8 rounded-2xl border border-surface-200 shadow-xs prose prose-slate max-w-none">
        <ReactMarkdown
          components={{
            a: ({ href, children }) => (
              <a href={href} target="_blank" rel="noreferrer">{children}</a>
            )
          }}
        >
          {topic.content_markdown}
        </ReactMarkdown>
      </div>

      {/* Related Practice Questions Section */}
      {questions.length > 0 && (
        <div className="bg-white p-6 rounded-2xl border border-surface-200 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-bold text-base text-surface-900">
              High-Yield Practice Questions ({questions.length})
            </h3>
            <button
              onClick={() => navigate(`/practice?topic=${topic.id}`)}
              className="text-xs font-semibold text-brand-600 hover:underline"
            >
              Open in Practice Arena
            </button>
          </div>

          <div className="space-y-4">
            {questions.map((q, idx) => (
              <div key={q.id} className="p-4 rounded-xl border border-surface-200 bg-surface-50/50 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-brand-100 text-brand-700">
                    {q.question_type}
                  </span>
                  <span className="text-xs font-semibold text-emerald-600">+{q.marks_positive} Marks</span>
                </div>
                <p className="text-sm font-medium text-surface-900">
                  <span className="font-bold mr-1">Q{idx + 1}.</span> {q.statement}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
