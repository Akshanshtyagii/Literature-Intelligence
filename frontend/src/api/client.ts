type ApiErrorPayload = {
  detail?: unknown;
  errors?: unknown;
};

export class ApiError extends Error {
  status: number;
  payload?: ApiErrorPayload;

  constructor(message: string, status: number, payload?: ApiErrorPayload) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.payload = payload;
  }
}

function getBaseUrl() {
  const runtime = (window as any).__ENV__?.API_BASE_URL as string | undefined;
  const buildTime = import.meta.env.VITE_API_BASE_URL as string | undefined;
  const raw = (runtime ?? buildTime ?? '').trim();
  return raw.replace(/\/+$/, '');
}

export async function apiFetch<TResponse>(
  path: string,
  init?: RequestInit & { json?: unknown },
): Promise<TResponse> {
  const baseUrl = getBaseUrl();
  const url = `${baseUrl}${path.startsWith('/') ? '' : '/'}${path}`;

  const headers = new Headers(init?.headers);
  if (init?.json !== undefined) {
    headers.set('Content-Type', 'application/json');
  }

  const res = await fetch(url, {
    ...init,
    headers,
    body: init?.json !== undefined ? JSON.stringify(init.json) : init?.body,
  });

  const contentType = res.headers.get('content-type') || '';
  const isJson = contentType.includes('application/json');
  const payload = isJson ? ((await res.json()) as ApiErrorPayload) : undefined;

  if (!res.ok) {
    const detail = typeof payload?.detail === 'string' ? payload.detail : undefined;
    throw new ApiError(detail ?? `Request failed (${res.status})`, res.status, payload);
  }

  if (isJson) return (payload as unknown) as TResponse;
  return (await res.text()) as unknown as TResponse;
}

