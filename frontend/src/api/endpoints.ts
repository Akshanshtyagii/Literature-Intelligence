import { apiFetch } from './client';
import type { HealthStatus, IndexRequest, IndexResponse, SearchRequest, SearchResponse } from './types';

export function predict(body: SearchRequest) {
  return apiFetch<SearchResponse>('/api/v1/predict', { method: 'POST', json: body });
}

export function indexPapers(body: IndexRequest) {
  return apiFetch<IndexResponse>('/api/v1/index', { method: 'POST', json: body });
}

export function health() {
  return apiFetch<HealthStatus>('/api/v1/health');
}

