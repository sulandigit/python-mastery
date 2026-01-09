'use client'

import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { 
  Plus, 
  Calendar, 
  Flag, 
  FolderOpen, 
  Search, 
  Check,
  Trash2,
  Repeat,
  Inbox,
  Sun,
  Filter,
  ChevronRight
} from 'lucide-react'

interface Task {
  id: string
  title: string
  completed: boolean
  priority: 'high' | 'medium' | 'low' | null
  dueDate: string | null
  project: string
  recurring: boolean
  createdAt: number
}

export default function Home() {
  const [tasks, setTasks] = useState<Task[]>([])
  const [newTask, setNewTask] = useState('')
  const [currentView, setCurrentView] = useState<'inbox' | 'today' | 'project'>('inbox')
  const [selectedProject, setSelectedProject] = useState('个人')
  const [showQuickAdd, setShowQuickAdd] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [filterPriority, setFilterPriority] = useState<'all' | 'high' | 'medium' | 'low'>('all')

  const projects = ['个人', '工作', '学习', '健康']

  useEffect(() => {
    const handleKeyPress = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault()
        setShowQuickAdd(true)
      }
    }
    window.addEventListener('keydown', handleKeyPress)
    return () => window.removeEventListener('keydown', handleKeyPress)
  }, [])

  const addTask = (e: React.FormEvent) => {
    e.preventDefault()
    if (!newTask.trim()) return

    const task: Task = {
      id: Date.now().toString(),
      title: newTask,
      completed: false,
      priority: null,
      dueDate: null,
      project: selectedProject,
      recurring: false,
      createdAt: Date.now()
    }

    setTasks([task, ...tasks])
    setNewTask('')
    setShowQuickAdd(false)
  }

  const toggleTask = (id: string) => {
    setTasks(tasks.map(task => 
      task.id === id ? { ...task, completed: !task.completed } : task
    ))
  }

  const deleteTask = (id: string) => {
    setTasks(tasks.filter(task => task.id !== id))
  }

  const setPriority = (id: string, priority: 'high' | 'medium' | 'low') => {
    setTasks(tasks.map(task => 
      task.id === id ? { ...task, priority } : task
    ))
  }

  const setDueDate = (id: string, date: string) => {
    setTasks(tasks.map(task => 
      task.id === id ? { ...task, dueDate: date } : task
    ))
  }

  const toggleRecurring = (id: string) => {
    setTasks(tasks.map(task => 
      task.id === id ? { ...task, recurring: !task.recurring } : task
    ))
  }

  const getFilteredTasks = () => {
    let filtered = tasks

    if (currentView === 'today') {
      const today = new Date().toISOString().split('T')[0]
      filtered = filtered.filter(task => task.dueDate === today || 
        (task.dueDate && task.dueDate < today && !task.completed))
    } else if (currentView === 'project') {
      filtered = filtered.filter(task => task.project === selectedProject)
    }

    if (searchQuery) {
      filtered = filtered.filter(task => 
        task.title.toLowerCase().includes(searchQuery.toLowerCase())
      )
    }

    if (filterPriority !== 'all') {
      filtered = filtered.filter(task => task.priority === filterPriority)
    }

    return filtered
  }

  const getPriorityColor = (priority: string | null) => {
    switch (priority) {
      case 'high': return 'text-destructive'
      case 'medium': return 'text-accent'
      case 'low': return 'text-primary'
      default: return 'text-muted-foreground'
    }
  }

  const isOverdue = (date: string | null) => {
    if (!date) return false
    return new Date(date) < new Date() && date !== new Date().toISOString().split('T')[0]
  }

  const filteredTasks = getFilteredTasks()
  const completedCount = filteredTasks.filter(t => t.completed).length
  const totalCount = filteredTasks.length

  return (
    <main className="min-h-screen p-4 md:p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <header className="mb-8 slide-in">
          <h1 className="text-4xl md:text-5xl font-bold mb-2 bg-gradient-to-r from-primary to-primary/60 bg-clip-text text-transparent">
            智能待办
          </h1>
          <p className="text-muted-foreground">高效管理你的每一天</p>
        </header>

        <div className="grid md:grid-cols-4 gap-6">
          {/* Sidebar */}
          <aside className="md:col-span-1 space-y-4 slide-in">
            <Card className="p-4 shadow-sm">
              <nav className="space-y-2">
                <button
                  onClick={() => setCurrentView('inbox')}
                  className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg transition-all ${
                    currentView === 'inbox' 
                      ? 'bg-primary text-primary-foreground shadow-sm' 
                      : 'hover:bg-secondary'
                  }`}
                >
                  <Inbox className="w-5 h-5" />
                  <span>收件箱</span>
                  <span className="ml-auto text-xs">{tasks.length}</span>
                </button>

                <button
                  onClick={() => setCurrentView('today')}
                  className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg transition-all ${
                    currentView === 'today' 
                      ? 'bg-primary text-primary-foreground shadow-sm' 
                      : 'hover:bg-secondary'
                  }`}
                >
                  <Sun className="w-5 h-5" />
                  <span>今日</span>
                </button>
              </nav>
            </Card>

            <Card className="p-4 shadow-sm">
              <h3 className="text-sm font-semibold mb-3 flex items-center gap-2">
                <FolderOpen className="w-4 h-4" />
                项目
              </h3>
              <nav className="space-y-1">
                {projects.map(project => (
                  <button
                    key={project}
                    onClick={() => {
                      setCurrentView('project')
                      setSelectedProject(project)
                    }}
                    className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm transition-all ${
                      currentView === 'project' && selectedProject === project
                        ? 'bg-secondary text-foreground'
                        : 'hover:bg-secondary/50'
                    }`}
                  >
                    <div className="w-2 h-2 rounded-full bg-primary" />
                    <span>{project}</span>
                    <span className="ml-auto text-xs text-muted-foreground">
                      {tasks.filter(t => t.project === project).length}
                    </span>
                  </button>
                ))}
              </nav>
            </Card>
          </aside>

          {/* Main Content */}
          <div className="md:col-span-3 space-y-4">
            {/* Quick Add */}
            <Card className="p-4 shadow-md slide-in">
              <form onSubmit={addTask} className="space-y-3">
                <div className="relative">
                  <input
                    type="text"
                    value={newTask}
                    onChange={(e) => setNewTask(e.target.value)}
                    placeholder="添加任务... (⌘K 快捷键)"
                    className="w-full px-4 py-3 bg-background border border-border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary transition-all"
                  />
                  <Button
                    type="submit"
                    size="sm"
                    className="absolute right-2 top-1/2 -translate-y-1/2"
                  >
                    <Plus className="w-4 h-4" />
                  </Button>
                </div>
                
                <div className="flex flex-wrap gap-2">
                  <select
                    value={selectedProject}
                    onChange={(e) => setSelectedProject(e.target.value)}
                    className="px-3 py-1 bg-background border border-border rounded-md text-sm"
                  >
                    {projects.map(p => (
                      <option key={p} value={p}>{p}</option>
                    ))}
                  </select>
                </div>
              </form>
            </Card>

            {/* Filters */}
            <Card className="p-4 shadow-sm slide-in">
              <div className="flex flex-wrap gap-3 items-center">
                <div className="flex items-center gap-2 flex-1 min-w-[200px]">
                  <Search className="w-4 h-4 text-muted-foreground" />
                  <input
                    type="text"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    placeholder="搜索任务..."
                    className="flex-1 bg-transparent border-none focus:outline-none text-sm"
                  />
                </div>

                <div className="flex items-center gap-2">
                  <Filter className="w-4 h-4 text-muted-foreground" />
                  <select
                    value={filterPriority}
                    onChange={(e) => setFilterPriority(e.target.value as any)}
                    className="px-3 py-1 bg-background border border-border rounded-md text-sm"
                  >
                    <option value="all">全部优先级</option>
                    <option value="high">高优先级</option>
                    <option value="medium">中优先级</option>
                    <option value="low">低优先级</option>
                  </select>
                </div>

                <div className="text-sm text-muted-foreground">
                  {completedCount}/{totalCount} 已完成
                </div>
              </div>
            </Card>

            {/* Tasks List */}
            <div className="space-y-2">
              {filteredTasks.length === 0 ? (
                <Card className="p-12 text-center shadow-sm">
                  <div className="flex flex-col items-center gap-3 text-muted-foreground">
                    <Check className="w-12 h-12 opacity-50" />
                    <p>暂无任务</p>
                    <p className="text-sm">按 ⌘K 快速添加任务</p>
                  </div>
                </Card>
              ) : (
                filteredTasks.map((task, index) => (
                  <Card
                    key={task.id}
                    className={`p-4 shadow-sm hover:shadow-md transition-all slide-in ${
                      task.completed ? 'opacity-60 bg-secondary/50' : ''
                    }`}
                    style={{ animationDelay: `${index * 50}ms` }}
                  >
                    <div className="flex items-start gap-3">
                      <button
                        onClick={() => toggleTask(task.id)}
                        className={`mt-1 w-5 h-5 rounded-full border-2 flex items-center justify-center transition-all ${
                          task.completed
                            ? 'bg-primary border-primary'
                            : 'border-muted-foreground hover:border-primary'
                        }`}
                      >
                        {task.completed && <Check className="w-3 h-3 text-primary-foreground" />}
                      </button>

                      <div className="flex-1 min-w-0">
                        <p className={`font-medium ${task.completed ? 'line-through text-muted-foreground' : ''}`}>
                          {task.title}
                        </p>

                        <div className="flex flex-wrap gap-2 mt-2">
                          {task.priority && (
                            <span className={`inline-flex items-center gap-1 text-xs px-2 py-1 rounded-full bg-secondary ${getPriorityColor(task.priority)}`}>
                              <Flag className="w-3 h-3" />
                              {task.priority === 'high' ? '高' : task.priority === 'medium' ? '中' : '低'}
                            </span>
                          )}

                          {task.dueDate && (
                            <span className={`inline-flex items-center gap-1 text-xs px-2 py-1 rounded-full ${
                              isOverdue(task.dueDate) 
                                ? 'bg-destructive/10 text-destructive' 
                                : 'bg-secondary text-muted-foreground'
                            }`}>
                              <Calendar className="w-3 h-3" />
                              {new Date(task.dueDate).toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' })}
                            </span>
                          )}

                          {task.recurring && (
                            <span className="inline-flex items-center gap-1 text-xs px-2 py-1 rounded-full bg-secondary text-muted-foreground">
                              <Repeat className="w-3 h-3" />
                              重复
                            </span>
                          )}

                          <span className="inline-flex items-center gap-1 text-xs px-2 py-1 rounded-full bg-secondary text-muted-foreground">
                            {task.project}
                          </span>
                        </div>
                      </div>

                      <div className="flex items-center gap-1">
                        <button
                          onClick={() => setPriority(task.id, task.priority === 'high' ? 'medium' : task.priority === 'medium' ? 'low' : 'high')}
                          className="p-2 hover:bg-secondary rounded-lg transition-colors"
                          title="设置优先级"
                        >
                          <Flag className={`w-4 h-4 ${getPriorityColor(task.priority)}`} />
                        </button>

                        <button
                          onClick={() => {
                            const date = prompt('设置截止日期 (YYYY-MM-DD)', task.dueDate || '')
                            if (date) setDueDate(task.id, date)
                          }}
                          className="p-2 hover:bg-secondary rounded-lg transition-colors"
                          title="设置截止日期"
                        >
                          <Calendar className="w-4 h-4 text-muted-foreground" />
                        </button>

                        <button
                          onClick={() => toggleRecurring(task.id)}
                          className={`p-2 hover:bg-secondary rounded-lg transition-colors ${task.recurring ? 'text-primary' : ''}`}
                          title="设置重复"
                        >
                          <Repeat className="w-4 h-4" />
                        </button>

                        <button
                          onClick={() => deleteTask(task.id)}
                          className="p-2 hover:bg-destructive/10 hover:text-destructive rounded-lg transition-colors"
                          title="删除任务"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  </Card>
                ))
              )}
            </div>
          </div>
        </div>
      </div>
    </main>
  )
}
