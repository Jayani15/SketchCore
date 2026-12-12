export type UserRole = 'admin' | 'student';

export interface User {
  id: string;
  email: string;
  name: string;
  role: UserRole;
}

export interface Examination {
  id: string;
  code: string;
  title: string;
  description: string;
  official_website_url: string;
}

export interface Topic {
  id: string;
  subject_id: string;
  title: string;
  slug: string;
  summary: string;
  content_markdown: string;
  order_index: number;
  difficulty: string;
  estimated_study_minutes: number;
  is_completed?: number;
  question_count?: number;
  video_count?: number;
}

export interface SubjectTree {
  subject_id: string;
  subject_name: string;
  slug: string;
  topics: Topic[];
}

export interface QuestionOption {
  id: string;
  option_identifier: string;
  option_text: string;
  is_correct?: number;
}

export interface Question {
  id: string;
  topic_id?: string;
  question_type: 'NAT' | 'MSQ' | 'MCQ' | 'SUBJECTIVE';
  statement: string;
  marks_positive: number;
  marks_negative: number;
  explanation?: string;
  difficulty: string;
  options?: QuestionOption[];
}

export interface VideoResource {
  id: string;
  youtube_video_id: string;
  title: string;
  channel_name: string;
  thumbnail_url: string;
  duration_seconds: number;
  description: string;
}

export interface MockTest {
  id: string;
  title: string;
  description: string;
  instructions: string;
  duration_minutes: number;
  total_marks: number;
  exam_code: string;
  question_count?: number;
  available?: boolean;
  is_next_paper?: boolean;
  next_available_at?: string | null;
}

export interface DailyGoal {
  id: string;
  title: string;
  category: 'PRACTICE' | 'VIDEO' | 'REVISION' | 'MOCK';
  is_completed: boolean | number;
}

export interface DashboardMetrics {
  study_streak_days: number;
  total_questions_solved: number;
  total_mock_tests_completed: number;
  average_test_score: number;
  overall_accuracy_percentage: number;
  uceed_progress_percentage: number;
  daily_goals: DailyGoal[];
  strongest_topics: string[];
  weakest_topics: string[];
  recommendations: string[];
}
