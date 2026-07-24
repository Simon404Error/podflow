const API_BASE = '/api';

export interface PodcastItem {
  id: number;
  title: string;
  source_type: string;
  status: string;
  audio_url: string | null;
  duration_seconds: number | null;
  error_message: string | null;
  created_at: string;
  updated_at: string;
}

export interface PodcastListResponse {
  total: number;
  items: PodcastItem[];
}

export async function listPodcasts(page = 1, pageSize = 20): Promise<PodcastListResponse> {
  const res = await fetch(`${API_BASE}/podcasts?page=${page}&page_size=${pageSize}`);
  if (!res.ok) throw new Error('Failed to fetch podcasts');
  return res.json();
}

export async function getPodcast(id: number): Promise<PodcastItem> {
  const res = await fetch(`${API_BASE}/podcasts/${id}`);
  if (!res.ok) throw new Error('Failed to fetch podcast');
  return res.json();
}

export async function createPodcast(data: {
  title: string;
  source_type: string;
  source_content: string;
}): Promise<PodcastItem> {
  const res = await fetch(`${API_BASE}/podcasts`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error('Failed to create podcast');
  return res.json();
}

export async function deletePodcast(id: number): Promise<void> {
  const res = await fetch(`${API_BASE}/podcasts/${id}`, { method: 'DELETE' });
  if (!res.ok) throw new Error('Failed to delete podcast');
}

export function getAudioUrl(id: number): string {
  return `${API_BASE}/podcasts/${id}/audio`;
}
