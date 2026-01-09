import type { Metadata } from 'next'
import { Inter, Playfair_Display } from 'next/font/google'
import './globals.css'

const inter = Inter({ subsets: ['latin'], variable: '--font-inter' })
const playfair = Playfair_Display({ subsets: ['latin'], variable: '--font-playfair' })

export const metadata: Metadata = {
  title: '家庭数字档案 - 珍藏每一个珍贵时刻',
  description: '创建您的家庭数字档案，保存照片、故事和回忆。与家人一起构建家庭时间线，永久珍藏美好时光。',
  keywords: '家庭档案,数字相册,家庭回忆,照片存储,家庭时间线',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="zh-CN">
      <body className={`${inter.variable} ${playfair.variable} font-sans`}>{children}</body>
    </html>
  )
}
