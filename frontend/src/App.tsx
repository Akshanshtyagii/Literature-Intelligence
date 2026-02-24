import { useEffect, useMemo, useState } from 'react';
import type { IndexResponse, SearchResponse, SearchResult, SourceFilter } from './api/types';
import { indexPapers, predict } from './api/endpoints';
import { ApiError } from './api/client';
import { HealthBadge } from './components/HealthBadge';

type Tab = 'search' | 'index';

type HistoryItem = {
  at: number;
  query: string;
  nResults: number;
  source: SourceFilter;
};

const HISTORY_KEY = 'litintel.history.v1';

function loadHistory(): HistoryItem[] {
  try {
    const raw = localStorage.getItem(HISTORY_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw) as HistoryItem[];
    return Array.isArray(parsed) ? parsed.slice(0, 20) : [];
  } catch {
    return [];
  }
}

function saveHistory(items: HistoryItem[]) {
  localStorage.setItem(HISTORY_KEY, JSON.stringify(items.slice(0, 20)));
}

function formatSource(source: string) {
  return source.toUpperCase();
}

function ResultCard({ r }: { r: SearchResult }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="card">
      <div className="row row--space">
        <div className="stack">
          <div className="muted">
            {formatSource(r.source)} · {r.publication_date} · similarity {r.similarity_score.toFixed(3)}
          </div>
          <div className="title">{r.title}</div>
          <div className="muted">
            {r.authors?.length ? `${r.authors.slice(0, 6).join(', ')}${r.authors.length > 6 ? '…' : ''}` : '—'}
          </div>
        </div>
        <button className="btn btn--ghost" onClick={() => setOpen((v) => !v)}>
          {open ? 'Hide abstract' : 'Show abstract'}
        </button>
      </div>
      {open ? <div className="abstract">{r.abstract || 'No abstract.'}</div> : null}
      <div className="muted small">paper_id: {r.paper_id}</div>
    </div>
  );
}

export default function App() {
  const [tab, setTab] = useState<Tab>('search');

  // Search form state
  const [query, setQuery] = useState('');
  const [nResults, setNResults] = useState(10);
  const [source, setSource] = useState<SourceFilter>('all');

  // Index form state
  const [indexQuery, setIndexQuery] = useState('');
  const [indexPubmed, setIndexPubmed] = useState(true);
  const [indexBiorxiv, setIndexBiorxiv] = useState(false);
  const [maxResults, setMaxResults] = useState(100);
  const [daysBack, setDaysBack] = useState(90);

  // Results / status
  const [searchRes, setSearchRes] = useState<SearchResponse | null>(null);
  const [indexRes, setIndexRes] = useState<IndexResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [history, setHistory] = useState<HistoryItem[]>(() => loadHistory());

  useEffect(() => {
    saveHistory(history);
  }, [history]);

  const sourceFilterPayload = useMemo(() => {
    if (source === 'all') return null;
    return source;
  }, [source]);

  async function onSearch() {
    setLoading(true);
    setError(null);
    setIndexRes(null);
    try {
      const res = await predict({
        query,
        n_results: nResults,
        source_filter: sourceFilterPayload,
      });
      setSearchRes(res);
      setHistory((prev) => [
        { at: Date.now(), query, nResults, source },
        ...prev.filter((p) => !(p.query === query && p.nResults === nResults && p.source === source)),
      ]);
    } catch (e) {
      if (e instanceof ApiError) setError(e.message);
      else setError(e instanceof Error ? e.message : 'Search failed');
    } finally {
      setLoading(false);
    }
  }

  async function onIndex() {
    setLoading(true);
    setError(null);
    setSearchRes(null);
    try {
      const sources: Array<'pubmed' | 'biorxiv'> = [];
      if (indexPubmed) sources.push('pubmed');
      if (indexBiorxiv) sources.push('biorxiv');
      const res = await indexPapers({
        query: indexQuery,
        sources,
        max_results: maxResults,
        days_back: daysBack,
      });
      setIndexRes(res);
    } catch (e) {
      if (e instanceof ApiError) setError(e.message);
      else setError(e instanceof Error ? e.message : 'Indexing failed');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <header className="header">
        <div className="stack">
          <div className="h1">Literature Intelligence</div>
          <div className="muted">Production inference service UI (FastAPI + ChromaDB + sentence-transformers)</div>
        </div>
        <div className="row">
          <HealthBadge />
          <a className="btn btn--ghost" href="/docs" target="_blank" rel="noreferrer">
            Open API docs
          </a>
        </div>
      </header>

      <nav className="tabs">
        <button className={tab === 'search' ? 'tab tab--active' : 'tab'} onClick={() => setTab('search')}>
          Semantic search
        </button>
        <button className={tab === 'index' ? 'tab tab--active' : 'tab'} onClick={() => setTab('index')}>
          Fetch & index
        </button>
      </nav>

      {error ? (
        <div className="alert alert--error">
          <div className="strong">Error</div>
          <div className="muted">{error}</div>
        </div>
      ) : null}

      {tab === 'search' ? (
        <section className="grid">
          <div className="panel">
            <div className="h2">Search</div>
            <label className="label">
              Query
              <input
                className="input"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="e.g., resistance mechanisms to EGFR inhibitors"
              />
            </label>

            <div className="row">
              <label className="label grow">
                Results
                <input
                  className="input"
                  type="number"
                  min={1}
                  max={50}
                  value={nResults}
                  onChange={(e) => setNResults(Number(e.target.value || 10))}
                />
              </label>
              <label className="label grow">
                Source
                <select className="input" value={source} onChange={(e) => setSource(e.target.value as SourceFilter)}>
                  <option value="all">All</option>
                  <option value="pubmed">PubMed</option>
                  <option value="biorxiv">bioRxiv</option>
                </select>
              </label>
            </div>

            <button className="btn btn--primary" disabled={loading || !query.trim()} onClick={onSearch}>
              {loading ? 'Searching…' : 'Search'}
            </button>

            <div className="h2" style={{ marginTop: 16 }}>
              History
            </div>
            {history.length ? (
              <div className="list">
                {history.map((h) => (
                  <button
                    key={`${h.at}`}
                    className="listItem"
                    onClick={() => {
                      setQuery(h.query);
                      setNResults(h.nResults);
                      setSource(h.source);
                      setTab('search');
                    }}
                  >
                    <div className="strong">{h.query}</div>
                    <div className="muted small">
                      {new Date(h.at).toLocaleString()} · {h.source} · top {h.nResults}
                    </div>
                  </button>
                ))}
              </div>
            ) : (
              <div className="muted">No searches yet.</div>
            )}
          </div>

          <div className="panel">
            <div className="h2">Results</div>
            {searchRes ? (
              searchRes.results.length ? (
                <div className="stack">
                  {searchRes.results.map((r) => (
                    <ResultCard key={r.paper_id} r={r} />
                  ))}
                </div>
              ) : (
                <div className="muted">No results. Try indexing papers first.</div>
              )
            ) : (
              <div className="muted">Run a search to see results.</div>
            )}
          </div>
        </section>
      ) : null}

      {tab === 'index' ? (
        <section className="grid">
          <div className="panel">
            <div className="h2">Fetch & index</div>
            <label className="label">
              Query tag
              <input
                className="input"
                value={indexQuery}
                onChange={(e) => setIndexQuery(e.target.value)}
                placeholder='e.g., "CAR-T cell therapy leukemia"'
              />
            </label>

            <div className="row">
              <label className="check">
                <input type="checkbox" checked={indexPubmed} onChange={(e) => setIndexPubmed(e.target.checked)} />
                PubMed
              </label>
              <label className="check">
                <input type="checkbox" checked={indexBiorxiv} onChange={(e) => setIndexBiorxiv(e.target.checked)} />
                bioRxiv
              </label>
            </div>

            <div className="row">
              <label className="label grow">
                Max results / source
                <input
                  className="input"
                  type="number"
                  min={10}
                  max={500}
                  value={maxResults}
                  onChange={(e) => setMaxResults(Number(e.target.value || 100))}
                />
              </label>
              <label className="label grow">
                Days back
                <input
                  className="input"
                  type="number"
                  min={7}
                  max={365}
                  value={daysBack}
                  onChange={(e) => setDaysBack(Number(e.target.value || 90))}
                />
              </label>
            </div>

            <button
              className="btn btn--primary"
              disabled={loading || !indexQuery.trim() || (!indexPubmed && !indexBiorxiv)}
              onClick={onIndex}
            >
              {loading ? 'Indexing…' : 'Fetch & index'}
            </button>

            {indexRes ? (
              <div className="alert alert--ok" style={{ marginTop: 16 }}>
                <div className="strong">Indexing complete</div>
                <div className="muted">
                  Total fetched: {indexRes.total_fetched} · Newly added: {indexRes.newly_added} · Already existed:{' '}
                  {indexRes.already_existed}
                </div>
              </div>
            ) : null}
          </div>

          <div className="panel">
            <div className="h2">Notes</div>
            <div className="muted">
              Indexing downloads papers from PubMed/bioRxiv and stores embeddings in ChromaDB. The first run may be slow
              because the embedding model downloads and caches.
            </div>
          </div>
        </section>
      ) : null}

      <footer className="footer">
        <div className="muted small">
          Configure backend URL with <code>VITE_API_BASE_URL</code> (defaults to same origin). For local dev, Vite proxies
          <code> /api</code> to <code>http://localhost:8000</code>.
        </div>
      </footer>
    </div>
  );
}
