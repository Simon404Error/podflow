import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'PodFlow - AI 播客生成',
  description: '基于 NotebookLM 的 AI 播客生成平台',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-CN">
      <body className="min-h-screen flex flex-col">
        {children}
      </body>
    </html>
  );
}
