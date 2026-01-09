import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: '智能待办 - 高效任务管理工具',
  description: '简洁强大的在线待办事项管理应用,支持快捷键、优先级、项目分组、今日视图和重复任务。让你的工作更高效。',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="zh-CN">
      <body className={inter.className}>{children}</body>
    </html>
  )
}
