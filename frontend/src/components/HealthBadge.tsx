import { useEffect, useMemo, useState } from 'react';
import type { HealthStatus } from '../api/types';
import { health } from '../api/endpoints';

type Props = {
  pollMs?: number;
};

function statusToColor(service?: string) {
  if (service === 'ok') return 'badge badge--ok';
  if (service === 'degraded') return 'badge badge--warn';
  return 'badge badge--muted';
}

export function HealthBadge({ pollMs = 10000 }: Props) {
  const [data, setData] = useState<HealthStatus | null>(null);
  const [error, setError] = useState<string | null>(null);

  const label = useMemo(() => {
    if (error) return 'API: unavailable';
    if (!data) return 'API: checking…';
    return `API: ${data.service} | papers: ${data.total_papers}`;
  }, [data, error]);

  useEffect(() => {
    let cancelled = false;

    async function tick() {
      try {
        const res = await health();
        if (cancelled) return;
        setData(res);
        setError(null);
      } catch (e) {
        if (cancelled) return;
        setError(e instanceof Error ? e.message : 'Health check failed');
      }
    }

    tick();
    const id = window.setInterval(tick, pollMs);
    return () => {
      cancelled = true;
      window.clearInterval(id);
    };
  }, [pollMs]);

  return (
    <span className={statusToColor(error ? 'down' : data?.service)} title={error ?? undefined}>
      {label}
    </span>
  );
}

