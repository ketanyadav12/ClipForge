const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface HealthResponse {
  status: string;
  version: string;
  env: string;
}

export async function fetchHealth(): Promise<HealthResponse> {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) throw new Error("API unreachable");
  return res.json();
}

export async function createProject(data: FormData): Promise<unknown> {
  const res = await fetch(`${API_BASE}/projects`, {
    method: "POST",
    body: data,
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export function createEventSource(projectId: string): EventSource {
  return new EventSource(`${API_BASE}/projects/${projectId}/events`);
}
