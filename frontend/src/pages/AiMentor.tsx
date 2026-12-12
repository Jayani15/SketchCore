import React, { useEffect, useState, useRef } from 'react';
import { useSearchParams } from 'react-router-dom';
import ReactMarkdown from 'react-markdown';
import { 
  Bot, 
  Send, 
  Sparkles, 
  BookOpen, 
  CheckCircle, 
  AlertCircle, 
  Plus, 
  MessageSquare,
  ShieldCheck 
} from 'lucide-react';
import { apiClient } from '../services/api';

interface ChatMessage {
  id: string;
  sender: 'user' | 'mentor' | 'system';
  content: string;
  citations?: Array<{ title: string; section: string; page: number }>;
}

export const AiMentor: React.FC = () => {
  const [searchParams] = useSearchParams();
  const [conversations, setConversations] = useState<any[]>([]);
  const [activeConvId, setActiveConvId] = useState<string>('');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputText, setInputText] = useState('');
  const [isSending, setIsSending] = useState(false);
  const examFilter = 'UCEED';
  const [chatError, setChatError] = useState('');

  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto scroll to latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Load conversation list
  useEffect(() => {
    apiClient.get('/ai/conversations')
      .then(res => {
        if (res.data?.success && res.data.data.length > 0) {
          setConversations(res.data.data);
          setActiveConvId(res.data.data[0].id);
        } else {
          handleNewSession();
        }
      })
      .catch(() => setChatError('Could not connect to the mentor. Make sure the backend server is running.'));
  }, []);

  // Load messages when activeConvId changes
  useEffect(() => {
    if (activeConvId) {
      apiClient.get(`/ai/conversations/${activeConvId}/messages`)
        .then(res => {
          if (res.data?.success) {
            setMessages(res.data.data);
          }
        })
        .catch(err => console.error(err));
    }
  }, [activeConvId]);

  // Check if topic was passed in URL query
  useEffect(() => {
    const topicPrompt = searchParams.get('topic');
    if (topicPrompt) {
      setInputText(`Explain key concepts, geometric principles, and common UCEED question traps for: ${topicPrompt}`);
    }
  }, [searchParams]);

  const handleNewSession = async () => {
    setChatError('');
    try {
      const res = await apiClient.post('/ai/conversations', { title: 'Design Mentoring Session' });
      if (res.data?.success) {
        setConversations(prev => [res.data.data, ...prev]);
        setActiveConvId(res.data.data.id);
        setMessages([
          {
            id: 'init_welcome',
            sender: 'mentor',
            content: "Hello! I am your **PrepFaster AI Mentor**. I am grounded in verified design literature, official syllabus guidelines, and perspective theory. What design concept would you like to explore today?"
          }
        ]);
      }
    } catch (e) {
      setChatError('Could not create a mentoring session. Please try again.');
    }
  };

  const handleSendMessage = async (customText?: string) => {
    const textToSend = customText || inputText;
    if (!textToSend.trim() || isSending) return;
    setChatError('');

    let conversationId = activeConvId;
    if (!conversationId) {
      try {
        const created = await apiClient.post('/ai/conversations', { title: 'Design Mentoring Session' });
        if (!created.data?.success) throw new Error('Conversation creation failed');
        conversationId = created.data.data.id;
        setActiveConvId(conversationId);
        setConversations(prev => [created.data.data, ...prev]);
      } catch {
        setChatError('Could not create a mentoring session. Please try again.');
        return;
      }
    }

    const tempUserMsg: ChatMessage = {
      id: `temp_${Date.now()}`,
      sender: 'user',
      content: textToSend
    };

    setMessages(prev => [...prev, tempUserMsg]);
    setInputText('');
    setIsSending(true);

    try {
      const res = await apiClient.post(`/ai/conversations/${conversationId}/messages`, {
        message: textToSend,
        exam_filter: examFilter || undefined
      });

      if (res.data?.success) {
        const mentorMsg: ChatMessage = {
          id: res.data.data.mentor_message.id,
          sender: 'mentor',
          content: res.data.data.mentor_message.content,
          citations: res.data.data.mentor_message.citations
        };
        setMessages(prev => [...prev, mentorMsg]);
      }
    } catch (e) {
      setChatError('The mentor could not respond. The backend may be offline or your session may have expired.');
      setMessages(prev => [
        ...prev,
        {
          id: `err_${Date.now()}`,
          sender: 'mentor',
          content: "I couldn't reach the knowledge base. Please retry, and make sure you are signed in."
        }
      ]);
    } finally {
      setIsSending(false);
    }
  };

  const quickPrompts = [
    "Explain 2-point perspective horizon dynamics",
    "How do I count faces and fold cube nets for UCEED?",
    "Explain Munsell color wheel value and chroma with examples",
    "How does UCEED MSQ partial marking work?"
  ];

  return (
    <div className="max-w-7xl mx-auto h-[calc(100vh-7.5rem)] min-h-[520px] flex flex-col lg:flex-row rounded-2xl border border-surface-200 bg-white overflow-hidden shadow-sm">
      {/* Left Conversations Sidebar */}
      <div className="lg:w-72 w-full lg:border-r border-b lg:border-b-0 border-surface-200 bg-surface-50 flex lg:flex-col flex-row lg:justify-between">
        <div className="p-3 lg:p-4 border-b lg:border-b border-surface-200">
          <button
            onClick={handleNewSession}
            className="w-full flex items-center justify-center gap-2 py-2.5 bg-brand-600 hover:bg-brand-700 text-white font-semibold text-xs rounded-xl shadow-xs transition-colors"
          >
            <Plus className="w-4 h-4" /> New Mentoring Thread
          </button>
        </div>

        <div className="flex-1 overflow-x-auto lg:overflow-y-auto p-2 lg:p-3 flex lg:flex-col gap-1">
          <p className="px-2 mb-2 text-[10px] font-bold uppercase tracking-wider text-surface-400">Previous Sessions</p>
          {conversations.map(conv => (
            <button
              key={conv.id}
              onClick={() => setActiveConvId(conv.id)}
              className={`lg:w-full min-w-[180px] lg:min-w-0 text-left p-2.5 rounded-xl text-xs font-semibold flex items-center gap-2.5 transition-all ${
                activeConvId === conv.id
                  ? 'bg-brand-100 text-brand-900 border border-brand-200'
                  : 'text-surface-700 hover:bg-surface-100'
              }`}
            >
              <MessageSquare className="w-3.5 h-3.5 text-brand-600 shrink-0" />
              <span className="truncate">{conv.title}</span>
            </button>
          ))}
        </div>

        {/* Anti-Hallucination Grounding Assurance */}
        <div className="hidden lg:block p-4 border-t border-surface-200 bg-white">
          <div className="flex items-start gap-2 text-[11px] text-surface-500">
            <ShieldCheck className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
            <span>Strictly grounded in verified design syllabus and notes.</span>
          </div>
        </div>
      </div>

      {/* Main Chat Thread Area */}
      <div className="flex-1 flex flex-col justify-between bg-white">
        {/* Chat Header */}
        <div className="p-4 border-b border-surface-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-brand-600 to-indigo-600 text-white flex items-center justify-center shadow-xs">
              <Bot className="w-5 h-5" />
            </div>
            <div>
              <h3 className="font-bold text-sm text-surface-900">AI Mentor • RAG Design Assistant</h3>
              <p className="text-[11px] text-surface-500">Retrieval-Augmented Generation with Source Attribution</p>
            </div>
          </div>

          <span className="text-xs font-semibold px-2.5 py-1 rounded-lg border border-surface-200 bg-surface-50 text-surface-700">
            UCEED-only knowledge
          </span>
        </div>

        {/* Message Thread */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          {chatError && (
            <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-xs font-semibold text-rose-700">
              {chatError}
            </div>
          )}
          {messages.map((m) => (
            <div
              key={m.id}
              className={`flex gap-3.5 ${m.sender === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              {m.sender === 'mentor' && (
                <div className="w-8 h-8 rounded-xl bg-brand-50 text-brand-700 flex items-center justify-center shrink-0 border border-brand-200 mt-1">
                  <Bot className="w-4 h-4" />
                </div>
              )}

              <div className={`max-w-2xl space-y-3 ${
                m.sender === 'user' 
                  ? 'bg-brand-600 text-white p-4 rounded-2xl rounded-tr-xs shadow-xs' 
                  : 'bg-surface-50 border border-surface-200 text-surface-900 p-5 rounded-2xl rounded-tl-xs shadow-xs'
              }`}>
                <div className="text-sm leading-relaxed [&>*:first-child]:mt-0 [&>*:last-child]:mb-0 [&_strong]:font-bold [&_h3]:mt-3 [&_h3]:mb-2 [&_h3]:text-base [&_ul]:list-disc [&_ul]:pl-5 [&_ol]:list-decimal [&_ol]:pl-5">
                  <ReactMarkdown>{m.content}</ReactMarkdown>
                </div>

                {/* Citations Badges */}
                {m.citations && m.citations.length > 0 && (
                  <div className="pt-3 border-t border-surface-200/60 space-y-1.5">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-surface-400 flex items-center gap-1">
                      <BookOpen className="w-3 h-3 text-brand-600" /> Grounded Source References:
                    </span>
                    <div className="flex flex-wrap gap-1.5">
                      {m.citations.map((c, idx) => (
                        <span key={idx} className="text-[11px] font-semibold bg-white border border-surface-200 px-2 py-0.5 rounded-md text-surface-700 shadow-2xs">
                          {c.title} • Section {c.section} (p. {c.page})
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          ))}

          {isSending && (
            <div className="flex items-center gap-2 text-xs font-semibold text-brand-600">
              <Sparkles className="w-4 h-4 animate-spin text-brand-500" />
              <span>Retrieving relevant design knowledge chunks & synthesizing response...</span>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Suggested Quick Prompt Chips & Input Bar */}
        <div className="p-4 border-t border-surface-200 space-y-3 bg-surface-50">
          <div className="flex items-center gap-2 overflow-x-auto pb-1 text-xs">
            <span className="text-surface-400 font-bold shrink-0">Try asking:</span>
            {quickPrompts.map((q, idx) => (
              <button
                key={idx}
                onClick={() => handleSendMessage(q)}
                className="whitespace-nowrap px-3 py-1 bg-white hover:bg-brand-50 border border-surface-200 hover:border-brand-200 rounded-lg text-surface-700 hover:text-brand-700 text-xs transition-colors shrink-0"
              >
                {q}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-2 bg-white rounded-xl border border-surface-200 p-1.5 shadow-xs focus-within:border-brand-500">
            <textarea
              rows={1}
              placeholder="Ask a question about perspective, spatial reasoning, color theory, or syllabus rules..."
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleSendMessage();
                }
              }}
              className="flex-1 resize-none px-3 py-2 text-sm outline-none bg-transparent text-surface-900 placeholder:text-surface-400 max-h-28"
            />
            <button
              onClick={() => handleSendMessage()}
              disabled={!inputText.trim() || isSending}
              className="p-2.5 bg-brand-600 hover:bg-brand-700 text-white rounded-lg transition-colors disabled:opacity-40"
            >
              <Send className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
