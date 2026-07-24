'use client';

import { Trash2, Play, Loader2, AlertCircle } from 'lucide-react';
import type { PodcastItem } from '@/lib/api';
import { formatDuration, formatDate, statusLabel, statusColor } from '@/lib/utils';

interface PodcastCardProps {
  podcast: PodcastItem;
  onPlay: (podcast: PodcastItem) => void;
  onDelete: (id: number) => void;
}

export default function PodcastCard({ podcast, onPlay, onDelete }: PodcastCardProps) {
  const isReady = podcast.status === 'completed';
  const isProcessing = ['pending', 'processing', 'generating'].includes(podcast.status);

  return (
    <div className="bg-zinc-900 border border-zinc-800 rounded-lg p-4 hover:border-zinc-700 transition-colors group">
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <h3 className="text-sm font-medium text-zinc-100 truncate">{podcast.title}</h3>
          <div className="flex items-center gap-2 mt-1">
            <span className={`text-xs ${statusColor(podcast.status)}`}>
              {isProcessing && <Loader2 size={10} className="inline animate-spin mr-1" />}
              {podcast.status === 'failed' && <AlertCircle size={10} className="inline mr-1" />}
              {statusLabel(podcast.status)}
            </span>
            <span className="text-xs text-zinc-600">·</span>
            <span className="text-xs text-zinc-500">{formatDuration(podcast.duration_seconds)}</span>
            <span className="text-xs text-zinc-600">·</span>
            <span className="text-xs text-zinc-500">{formatDate(podcast.created_at)}</span>
          </div>
        </div>
        <div className="flex items-center gap-1">
          {isReady && (
            <button
              onClick={() => onPlay(podcast)}
              className="p-2 rounded-md text-emerald-400 hover:bg-zinc-800 transition-colors"
              title="播放"
            >
              <Play size={18} />
            </button>
          )}
          <button
            onClick={() => onDelete(podcast.id)}
            className="p-2 rounded-md text-zinc-500 hover:text-red-400 hover:bg-zinc-800 opacity-0 group-hover:opacity-100 transition-all"
            title="删除"
          >
            <Trash2 size={16} />
          </button>
        </div>
      </div>
    </div>
  );
}
