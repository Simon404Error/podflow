'use client';

import { useState, useRef, useEffect } from 'react';
import { Play, Pause, X, Volume2, VolumeX } from 'lucide-react';
import { getAudioUrl } from '@/lib/api';
import type { PodcastItem } from '@/lib/api';
import { formatDuration } from '@/lib/utils';

interface AudioPlayerProps {
  podcast: PodcastItem;
  onClose: () => void;
}

export default function AudioPlayer({ podcast, onClose }: AudioPlayerProps) {
  const audioRef = useRef<HTMLAudioElement>(null);
  const [playing, setPlaying] = useState(false);
  const [muted, setMuted] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);

  const audioUrl = getAudioUrl(podcast.id);

  useEffect(() => {
    const audio = audioRef.current;
    if (!audio) return;

    const onTime = () => setCurrentTime(audio.currentTime);
    const onDur = () => setDuration(audio.duration);
    const onEnd = () => setPlaying(false);
    const onPlay = () => setPlaying(true);
    const onPause = () => setPlaying(false);

    audio.addEventListener('timeupdate', onTime);
    audio.addEventListener('loadedmetadata', onDur);
    audio.addEventListener('ended', onEnd);
    audio.addEventListener('play', onPlay);
    audio.addEventListener('pause', onPause);

    return () => {
      audio.removeEventListener('timeupdate', onTime);
      audio.removeEventListener('loadedmetadata', onDur);
      audio.removeEventListener('ended', onEnd);
      audio.removeEventListener('play', onPlay);
      audio.removeEventListener('pause', onPause);
    };
  }, []);

  function togglePlay() {
    const audio = audioRef.current;
    if (!audio) return;
    if (playing) {
      audio.pause();
    } else {
      audio.play().catch(() => {});
    }
  }

  function toggleMute() {
    const audio = audioRef.current;
    if (!audio) return;
    audio.muted = !audio.muted;
    setMuted(!muted);
  }

  function seek(e: React.MouseEvent<HTMLDivElement>) {
    const audio = audioRef.current;
    if (!audio || !duration) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const pct = (e.clientX - rect.left) / rect.width;
    audio.currentTime = pct * duration;
  }

  const progress = duration ? (currentTime / duration) * 100 : 0;

  return (
    <div className="fixed bottom-0 left-0 right-0 bg-zinc-900 border-t border-zinc-800 px-4 py-3 z-50">
      <audio ref={audioRef} src={audioUrl} preload="auto" />

      <div className="max-w-4xl mx-auto flex items-center gap-4">
        <button
          onClick={togglePlay}
          className="p-2 rounded-full bg-emerald-600 hover:bg-emerald-500 text-white transition-colors"
        >
          {playing ? <Pause size={20} /> : <Play size={20} />}
        </button>

        <div className="flex-1 min-w-0">
          <p className="text-sm text-zinc-200 truncate">{podcast.title}</p>
          <div
            className="h-1 bg-zinc-800 rounded-full mt-1.5 cursor-pointer group"
            onClick={seek}
          >
            <div
              className="h-full bg-emerald-500 rounded-full transition-all"
              style={{ width: `${progress}%` }}
            />
          </div>
          <div className="flex justify-between mt-0.5">
            <span className="text-xs text-zinc-500">{formatDuration(Math.floor(currentTime))}</span>
            <span className="text-xs text-zinc-500">{formatDuration(Math.floor(duration))}</span>
          </div>
        </div>

        <button
          onClick={toggleMute}
          className="p-2 text-zinc-400 hover:text-zinc-200 transition-colors"
        >
          {muted ? <VolumeX size={18} /> : <Volume2 size={18} />}
        </button>

        <button
          onClick={onClose}
          className="p-2 text-zinc-500 hover:text-zinc-200 transition-colors"
        >
          <X size={18} />
        </button>
      </div>
    </div>
  );
}
