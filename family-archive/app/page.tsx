'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Upload, Clock, Users, Share2, Download, Image as ImageIcon, Calendar, Tag } from 'lucide-react'

interface Memory {
  id: string
  title: string
  story: string
  date: string
  tags: string[]
  imageUrl?: string
}

export default function Home() {
  const [memories, setMemories] = useState<Memory[]>([
    {
      id: '1',
      title: '第一次全家旅行',
      story: '2020年夏天,我们一家人第一次去海边度假。孩子们在沙滩上玩得很开心,夕阳下的照片至今让我们回味无穷。',
      date: '2020-07-15',
      tags: ['旅行', '海边', '夏天'],
    },
    {
      id: '2',
      title: '爷爷的生日派对',
      story: '爷爷80岁生日那天,全家人聚在一起为他庆祝。看着他吹灭蜡烛时脸上的笑容,我们都非常感动。',
      date: '2021-03-20',
      tags: ['生日', '家庭聚会'],
    },
  ])

  const [showUploadForm, setShowUploadForm] = useState(false)
  const [newMemory, setNewMemory] = useState({
    title: '',
    story: '',
    date: '',
    tags: '',
  })

  const handleUpload = () => {
    if (newMemory.title && newMemory.story && newMemory.date) {
      const memory: Memory = {
        id: Date.now().toString(),
        title: newMemory.title,
        story: newMemory.story,
        date: newMemory.date,
        tags: newMemory.tags.split(',').map(t => t.trim()).filter(t => t),
      }
      setMemories([memory, ...memories])
      setNewMemory({ title: '', story: '', date: '', tags: '' })
      setShowUploadForm(false)
    }
  }

  const sortedMemories = [...memories].sort((a, b) => 
    new Date(b.date).getTime() - new Date(a.date).getTime()
  )

  return (
    <div className="min-h-screen bg-gradient-soft">
      {/* Hero Section */}
      <header className="relative overflow-hidden bg-gradient-hero border-b">
        <div className="container mx-auto px-4 py-16 md:py-24">
          <div className="max-w-4xl mx-auto text-center animate-fade-in">
            <h1 className="text-4xl md:text-6xl font-bold mb-6 bg-gradient-warm bg-clip-text text-transparent">
              家庭数字档案
            </h1>
            <p className="text-lg md:text-xl text-muted-foreground mb-8">
              珍藏每一个珍贵时刻,与家人共同编织温馨回忆
            </p>
            <Button 
              size="lg" 
              variant="warm"
              onClick={() => setShowUploadForm(!showUploadForm)}
            >
              <Upload className="mr-2 h-5 w-5" />
              上传新回忆
            </Button>
          </div>
        </div>
      </header>

      {/* Features Section */}
      <section className="container mx-auto px-4 py-12">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
          <Card className="text-center">
            <CardHeader>
              <div className="mx-auto w-12 h-12 bg-gradient-warm rounded-full flex items-center justify-center mb-4">
                <ImageIcon className="h-6 w-6 text-primary-foreground" />
              </div>
              <CardTitle className="text-lg">上传照片</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                添加照片并记录背后的故事
              </p>
            </CardContent>
          </Card>

          <Card className="text-center">
            <CardHeader>
              <div className="mx-auto w-12 h-12 bg-gradient-warm rounded-full flex items-center justify-center mb-4">
                <Clock className="h-6 w-6 text-primary-foreground" />
              </div>
              <CardTitle className="text-lg">时间线</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                按时间顺序查看家庭重要事件
              </p>
            </CardContent>
          </Card>

          <Card className="text-center">
            <CardHeader>
              <div className="mx-auto w-12 h-12 bg-gradient-warm rounded-full flex items-center justify-center mb-4">
                <Users className="h-6 w-6 text-primary-foreground" />
              </div>
              <CardTitle className="text-lg">标记家人</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                在照片中标记家庭成员
              </p>
            </CardContent>
          </Card>

          <Card className="text-center">
            <CardHeader>
              <div className="mx-auto w-12 h-12 bg-gradient-warm rounded-full flex items-center justify-center mb-4">
                <Share2 className="h-6 w-6 text-primary-foreground" />
              </div>
              <CardTitle className="text-lg">分享回忆</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                与家人一起共享美好时光
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Upload Form */}
        {showUploadForm && (
          <Card className="max-w-2xl mx-auto mb-12 animate-fade-in">
            <CardHeader>
              <CardTitle>添加新回忆</CardTitle>
              <CardDescription>分享您的家庭故事和照片</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="text-sm font-medium mb-2 block">标题</label>
                <Input
                  placeholder="例如: 第一次全家旅行"
                  value={newMemory.title}
                  onChange={(e) => setNewMemory({ ...newMemory, title: e.target.value })}
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-2 block">日期</label>
                <Input
                  type="date"
                  value={newMemory.date}
                  onChange={(e) => setNewMemory({ ...newMemory, date: e.target.value })}
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-2 block">故事</label>
                <Textarea
                  placeholder="记录这个特殊时刻的故事..."
                  rows={4}
                  value={newMemory.story}
                  onChange={(e) => setNewMemory({ ...newMemory, story: e.target.value })}
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-2 block">标签 (用逗号分隔)</label>
                <Input
                  placeholder="例如: 旅行, 海边, 夏天"
                  value={newMemory.tags}
                  onChange={(e) => setNewMemory({ ...newMemory, tags: e.target.value })}
                />
              </div>
              <div className="flex gap-3 pt-4">
                <Button onClick={handleUpload} className="flex-1">
                  <Upload className="mr-2 h-4 w-4" />
                  保存回忆
                </Button>
                <Button 
                  variant="outline" 
                  onClick={() => setShowUploadForm(false)}
                  className="flex-1"
                >
                  取消
                </Button>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Timeline Section */}
        <div className="max-w-4xl mx-auto">
          <div className="flex items-center justify-between mb-8">
            <h2 className="text-3xl font-bold">家庭时间线</h2>
            <Button variant="outline" size="sm">
              <Download className="mr-2 h-4 w-4" />
              导出相册
            </Button>
          </div>

          <div className="space-y-6">
            {sortedMemories.map((memory, index) => (
              <Card key={memory.id} className="animate-fade-in" style={{ animationDelay: `${index * 0.1}s` }}>
                <CardHeader>
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <CardTitle className="mb-2">{memory.title}</CardTitle>
                      <div className="flex items-center gap-4 text-sm text-muted-foreground mb-3">
                        <div className="flex items-center gap-1">
                          <Calendar className="h-4 w-4" />
                          {new Date(memory.date).toLocaleDateString('zh-CN', {
                            year: 'numeric',
                            month: 'long',
                            day: 'numeric'
                          })}
                        </div>
                      </div>
                      {memory.tags.length > 0 && (
                        <div className="flex flex-wrap gap-2">
                          {memory.tags.map((tag, i) => (
                            <span
                              key={i}
                              className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-medium bg-secondary text-secondary-foreground"
                            >
                              <Tag className="h-3 w-3" />
                              {tag}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <p className="text-muted-foreground leading-relaxed">{memory.story}</p>
                  <div className="flex gap-2 mt-4">
                    <Button variant="ghost" size="sm">
                      <Users className="mr-2 h-4 w-4" />
                      标记家人
                    </Button>
                    <Button variant="ghost" size="sm">
                      <Share2 className="mr-2 h-4 w-4" />
                      分享
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t mt-16 py-8">
        <div className="container mx-auto px-4 text-center text-sm text-muted-foreground">
          <p>家庭数字档案 - 用心珍藏每一个温馨时刻</p>
          <p className="mt-2">仅限家庭成员访问 · 隐私安全保护</p>
        </div>
      </footer>
    </div>
  )
}
