export type Prediction = { disease: string; score: number; confidence: string };
export type PredictionResponse = { top_3_diseases: Prediction[]; limited_input: boolean; truncated: boolean };
export type Message = { role: 'user' | 'assistant'; content: string };

async function request<T>(path: string, body?: unknown, signal?: AbortSignal): Promise<T> {
  const response = await fetch(path, {
    method: body === undefined ? 'GET' : 'POST',
    headers: body === undefined ? {} : { 'Content-Type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
    signal,
    cache: 'no-store',
  });
  const data = await response.json().catch(() => null);
  if (!response.ok || data === null) {
    throw new Error(typeof data?.detail === 'string' ? data.detail : 'Something went wrong. Please try again.');
  }
  return data as T;
}

export const predict = (symptoms: string, signal?: AbortSignal) =>
  request<PredictionResponse>('/api/predict', { symptoms }, signal);
export const ask = (message: string, history: Message[], signal?: AbortSignal) =>
  request<{ response: string }>('/api/chat', { message, history }, signal);
export const health = (signal?: AbortSignal) => request<{ status: string; chat_configured: boolean }>('/api/health', undefined, signal);
