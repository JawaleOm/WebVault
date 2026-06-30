// Unified Types for WebVault Frontend

export interface User {
  id: string;
  email: string;
  username: string;
  full_name: string | null;
  avatar_url: string | null;
  role: 'user' | 'admin' | 'superadmin';
  is_active: boolean;
  is_verified: boolean;
  plan: 'free' | 'pro' | 'enterprise';
  crawl_quota: number;
  crawls_used: number;
  created_at: string;
  last_login: string | null;
}

export interface Crawl {
  id: string;
  user_id: string;
  url: string;
  status: 'pending' | 'queued' | 'running' | 'paused' | 'completed' | 'failed' | 'cancelled';
  crawl_depth: number;
  max_pages: number;
  respect_robots: boolean;
  follow_external_links: boolean;
  include_pdfs: boolean;
  include_images: boolean;
  pages_discovered: number;
  pages_crawled: number;
  pages_failed: number;
  images_extracted: number;
  pdfs_extracted: number;
  emails_extracted: number;
  phones_extracted: number;
  tables_extracted: number;
  keywords_extracted: number;
  crawl_speed_pages_per_min: number;
  queue_size: number;
  error_count: number;
  started_at: string | null;
  completed_at: string | null;
  duration_seconds: number | null;
  created_at: string;
  updated_at: string;
}

export interface PageItem {
  id: string;
  crawl_id: string;
  url: string;
  title: string | null;
  meta_description: string | null;
  word_count: number;
  summary: string | null;
  ai_category: string | null;
  ai_tags: string[];
  ai_keywords: string[];
  status_code: number | null;
  load_time_ms: number | null;
  page_size_bytes: number | null;
  depth: number;
  crawl_status: 'pending' | 'crawled' | 'failed' | 'skipped';
  is_duplicate: boolean;
  crawled_at: string | null;
  created_at: string;
}

export interface PageDetail extends PageItem {
  canonical_url: string | null;
  meta_keywords: string[];
  meta_author: string | null;
  meta_og_title: string | null;
  meta_og_description: string | null;
  meta_og_image: string | null;
  h1_tags: string[];
  h2_tags: string[];
  h3_tags: string[];
  paragraph_count: number;
  full_text: string | null;
  language: string | null;
  content_type: string | null;
  error_message: string | null;
}

export interface ImageItem {
  id: string;
  src_url: string;
  alt_text: string | null;
  title: string | null;
  width: number | null;
  height: number | null;
  file_size_bytes: number | null;
  mime_type: string | null;
  ai_description: string | null;
  created_at: string;
}

export interface PdfItem {
  id: string;
  src_url: string;
  file_name: string | null;
  file_size_bytes: number | null;
  page_count: number | null;
  summary: string | null;
  ai_keywords: string[];
  ai_category: string | null;
  created_at: string;
}

export interface ContactItem {
  id: string;
  contact_type: 'email' | 'phone' | 'social';
  value: string;
  context: string | null;
  created_at: string;
}

export interface LinkItem {
  id: string;
  href: string;
  anchor_text: string | null;
  is_internal: boolean;
  is_broken: boolean;
  status_code: number | null;
  link_type: 'internal' | 'external' | 'mailto' | 'tel' | 'pdf' | 'image' | 'other' | null;
  created_at: string;
}

export interface KeywordItem {
  keyword: string;
  frequency: number;
  score: number;
  source: string | null;
}

export interface TableItem {
  id: string;
  headers: string[];
  table_data: any;
  row_count: number;
  col_count: number;
  created_at: string;
}

export interface ReportItem {
  id: string;
  crawl_id: string;
  title: string;
  summary: string | null;
  stats: any;
  categories: any;
  top_keywords: KeywordItem[];
  contact_summary: any;
  error_summary: any;
  ai_insights: string | null;
  is_public: boolean;
  share_token: string | null;
  created_at: string;
  updated_at: string;
}

export interface SearchResult {
  id: string;
  type: 'page' | 'pdf' | 'image';
  url: string;
  title: string | null;
  snippet: string | null;
  highlights: any;
  ai_category: string | null;
  ai_tags: string[];
  score: number;
  crawled_at: string | null;
}
