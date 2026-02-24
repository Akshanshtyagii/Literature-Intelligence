export type SourceFilter = 'pubmed' | 'biorxiv' | 'all';

export type SearchRequest = {
  query: string;
  n_results?: number;
  source_filter?: 'pubmed' | 'biorxiv' | null;
};

export type SearchResult = {
  paper_id: string;
  title: string;
  abstract: string;
  publication_date: string;
  source: string;
  query_tag: string;
  authors: string[];
  keywords: string[];
  similarity_score: number;
};

export type SearchResponse = {
  results: SearchResult[];
};

export type IndexRequest = {
  query: string;
  sources: Array<'pubmed' | 'biorxiv'>;
  max_results: number;
  days_back: number;
};

export type IndexResponse = {
  total_fetched: number;
  newly_added: number;
  already_existed: number;
};

export type HealthStatus = {
  service: 'ok' | 'degraded' | string;
  model_loaded: boolean;
  db_connected: boolean;
  total_papers: number;
  by_source: Record<string, number>;
  uptime_seconds: number;
  version?: string;
  timestamp: string;
};

