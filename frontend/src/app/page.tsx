'use client';

import { useState, useEffect, useCallback } from 'react';
import { Radio, RefreshCw } from 'lucide-react';
import ContentInput from '@/components/ContentInput';
import PodcastCard from '@/components/PodcastCard';
import AudioPlayer from '@/components/AudioPlayer';
import { listPodcasts, deletePodcast } from '@/lib/api';
import type { PodcastItem } from '@/lib/api';

export default function HomePage() {
  const [podcasts, setPodcasts] = useState<PodcastItem[]>([]);
  const [playing, setPlaying] = useState<PodcastItem | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchPodcasts = useCallback(async () => {
    try {
      const data = await listPodcasts();
      setPodcasts(data.items);
      setError('');
    } catch {
      setError('无法连接到后端服务');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchPodcasts();
    const interval = setInterval(fetchPodcasts, 10000);  // 每10秒轮询
    return () => clearInterval(interval);
  }, [fetchPodcasts]);

  async function handleDelete(id: number) {
    try {
      await deletePodcast(id);
      if (playing?.id === id) setPlaying(null);
      await fetchPodcasts();
    } catch {
      // ignore
    }
  }

  return (
    <div className="min-h-screen">
      {/* Header */}
      <header className="border-b border-zinc-800 bg-zinc-950/80 backdrop-blur sticky top-0 z-40">
        <div className="max-w-4xl mx-auto px-4 h-14 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Radio size={22} className="text-emerald-400" />
            <span className="font-semibold text-zinc-100">PodFlow</span>
          </div>
          <button
            onClick={fetchPodcasts}
            className="flex items-center gap-1 text-xs text-zinc-400 hover:text-zinc-200 transition-colors"
          >
            <RefreshCw size={14} />
            刷新
          </button>
        </div>
      </header>

      {/* Main */}
      <main className="max-w-4xl mx-auto px-4 py-6">
        {/* Input Section */}
        <section className="mb-8">
          <ContentInput onSuccess={fetchPodcasts} />
        </section>

        {/* Library Section */}
        <section>
          <div className="flex items-center gap-2 mb-3">
            <h2 className="text-sm font-medium text-zinc-400 uppercase tracking-wide">
              播客库
            </h2>
            {podcasts.length > 0 && (
              <span className="text-xs text-zinc-600 bg-zinc-800 px-1.5 py-0.5 rounded">
                {podcasts.length}
              </span>
            )}
          </div>

          {loading && podcasts.length === 0 && (
            <div className="text-center py-12 text-zinc-500 text-sm">
              加载中...
            </div>
          )}

          {error && podcasts.length === 0 && (
            <div className="text-center py-12">
              <p className="text-zinc-500 text-sm mb-2">{error}</p>
              <button
                onClick={fetchPodcasts}
                className="text-sm text-emerald-400 hover:text-emerald-300"
              >
                点击重试
              </button>
            </div>
          )}

          {!loading && !error && podcasts.length === 0 && (
            <div className="text-center py-12 text-zinc-500 text-sm">
              还没有播客，提交一个链接或文本开始生成
            </div>
          )}

          <div className="space-y-2">
            {podcasts.map((p) => (
              <PodcastCard
                key={p.id}
                podcast={p}
                onPlay={setPlaying}
                onDelete={handleDelete}
              />
            ))}
          </div>
        </section>
      </main>

      {/* Audio Player */}
      {playing && (
        <AudioPlayer podcast={playing} onClose={() => setPlaying(null)} />
      )}
    </div>
  );
}
