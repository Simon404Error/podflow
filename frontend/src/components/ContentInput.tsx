'use client';

import { useState } from 'react';
import { Link, FileText, Youtube, Loader2, Mic } from 'lucide-react';
import { createPodcast } from '@/lib/api';

interface ContentInputProps {
  onSuccess: () => void;
}

type SourceTab = 'url' | 'text' | 'youtube';

export default function ContentInput({ onSuccess }: ContentInputProps) {
  const [activeTab, setActiveTab] = useState<SourceTab>('url');
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const tabs: { key: SourceTab; label: string; icon: React.ReactNode }[] = [
    { key: 'url', label: '网页链接', icon: <Link size={16} /> },
    { key: 'text', label: '文本内容', icon: <FileText size={16} /> },
    { key: 'youtube', label: 'YouTube', icon: <Youtube size={16} /> },
  ];

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!content.trim()) return;

    setLoading(true);
    setError('');

    try {
      await createPodcast({
        title: title.trim() || '未命名播客',
        source_type: activeTab,
        source_content: content.trim(),
      });
      setContent('');
      setTitle('');
      onSuccess();
    } catch (err) {
      setError('提交失败，请检查后端服务是否运行');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="bg-zinc-900 border border-zinc-800 rounded-lg p-6">
      <div className="flex items-center gap-2 mb-4">
        <Mic size={20} className="text-emerald-400" />
        <h2 className="text-lg font-semibold text-zinc-100">生成播客</h2>
      </div>

      <div className="flex gap-1 mb-4 bg-zinc-800 rounded-lg p-1">
        {tabs.map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-sm transition-colors ${
              activeTab === tab.key
                ? 'bg-zinc-700 text-zinc-100'
                : 'text-zinc-400 hover:text-zinc-200'
            }`}
          >
            {tab.icon}
            {tab.label}
          </button>
        ))}
      </div>

      <form onSubmit={handleSubmit} className="space-y-3">
        <input
          type="text"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="播客标题（可选）"
          className="w-full bg-zinc-800 border border-zinc-700 rounded-md px-3 py-2 text-sm text-zinc-200 placeholder:text-zinc-500 focus:outline-none focus:border-emerald-500 transition-colors"
        />
        {activeTab === 'url' && (
          <input
            type="url"
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="输入网页 URL，例如 https://example.com/article"
            className="w-full bg-zinc-800 border border-zinc-700 rounded-md px-3 py-2 text-sm text-zinc-200 placeholder:text-zinc-500 focus:outline-none focus:border-emerald-500 transition-colors"
          />
        )}
        {activeTab === 'text' && (
          <textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="粘贴或输入文本内容..."
            rows={6}
            className="w-full bg-zinc-800 border border-zinc-700 rounded-md px-3 py-2 text-sm text-zinc-200 placeholder:text-zinc-500 focus:outline-none focus:border-emerald-500 transition-colors resize-none"
          />
        )}
        {activeTab === 'youtube' && (
          <input
            type="url"
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="输入 YouTube 视频链接"
            className="w-full bg-zinc-800 border border-zinc-700 rounded-md px-3 py-2 text-sm text-zinc-200 placeholder:text-zinc-500 focus:outline-none focus:border-emerald-500 transition-colors"
          />
        )}
        {error && (
          <p className="text-red-400 text-xs">{error}</p>
        )}
        <button
          type="submit"
          disabled={loading || !content.trim()}
          className="w-full flex items-center justify-center gap-2 bg-emerald-600 hover:bg-emerald-500 disabled:bg-zinc-700 disabled:text-zinc-500 text-white font-medium py-2 rounded-md text-sm transition-colors"
        >
          {loading ? (
            <>
              <Loader2 size={16} className="animate-spin" />
              提交中...
            </>
          ) : (
            <>
              <Mic size={16} />
              生成播客
            </>
          )}
        </button>
      </form>
    </div>
  );
}
