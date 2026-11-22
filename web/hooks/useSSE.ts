"use client";

import { useEffect, useRef, useState } from "react";

export interface SSEEvent {
  stage: string;
  progress: number;
  message: string;
  clip_count: number | null;
  done: boolean;
  error: string | null;
}

export function useSSE(projectId: string | null) {
  const [event, setEvent] = useState<SSEEvent | null>(null);
  const [connected, setConnected] = useState(false);
  const esRef = useRef<EventSource | null>(null);

  useEffect(() => {
    if (!projectId) return;
    const url = `${process.env.NEXT_PUBLIC_API_URL}/projects/${projectId}/events`;
    const es = new EventSource(url);
    esRef.current = es;
    setConnected(true);

    es.onmessage = (e) => {
      try {
        const data = JSON.parse(e.data) as SSEEvent;
        setEvent(data);
        if (data.done || data.error) {
          es.close();
          setConnected(false);
        }
      } catch {
        // ignore parse errors
      }
    };

    es.onerror = () => {
      setConnected(false);
    };

    return () => {
      es.close();
      setConnected(false);
    };
  }, [projectId]);

  return { event, connected };
}
