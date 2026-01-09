'use client'

import { useState, useEffect } from 'react'
import { Plus, CheckCircle2, Trophy, Calendar, TrendingUp, Trash2 } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { format, startOfMonth, endOfMonth, eachDayOfInterval, isSameDay, differenceInDays } from 'date-fns'
import { zhCN } from 'date-fns/locale'

interface Habit {
  id: string
  name: string
  emoji: string
  checkIns: string[]
  createdAt: string
}

const MILESTONE_BADGES = [
  { days: 7, label: '7天', icon: '🌱' },
  { days: 30, label: '30天', icon: '🌿' },
  { days: 60, label: '60天', icon: '🌳' },
  { days: 100, label: '100天', icon: '🏆' },
  { days: 365, label: '365天', icon: '💎' },
]

export default function Home() {
  const [habits, setHabits] = useState<Habit[]>([])
  const [newHabitName, setNewHabitName] = useState('')
  const [selectedEmoji, setSelectedEmoji] = useState('✨')
  const [currentDate] = useState(new Date())

  useEffect(() => {
    const stored = localStorage.getItem('habits')
    if (stored) {
      setHabits(JSON.parse(stored))
    }
  }, [])

  useEffect(() => {
    if (habits.length > 0) {
      localStorage.setItem('habits', JSON.stringify(habits))
    }
  }, [habits])

  const addHabit = () => {
    if (!newHabitName.trim()) return

    const newHabit: Habit = {
      id: Date.now().toString(),
      name: newHabitName,
      emoji: selectedEmoji,
      checkIns: [],
      createdAt: new Date().toISOString(),
    }

    setHabits([...habits, newHabit])
    setNewHabitName('')
  }

  const toggleCheckIn = (habitId: string) => {
    const today = format(new Date(), 'yyyy-MM-dd')
    setHabits(habits.map(habit => {
      if (habit.id === habitId) {
        const isChecked = habit.checkIns.includes(today)
        return {
          ...habit,
          checkIns: isChecked
            ? habit.checkIns.filter(date => date !== today)
            : [...habit.checkIns, today]
        }
      }
      return habit
    }))
  }

  const deleteHabit = (habitId: string) => {
    setHabits(habits.filter(h => h.id !== habitId))
  }

  const getStreak = (habit: Habit) => {
    if (habit.checkIns.length === 0) return 0
    
    const sortedDates = habit.checkIns
      .map(d => new Date(d))
      .sort((a, b) => b.getTime() - a.getTime())
    
    let streak = 0
    const today = new Date()
    today.setHours(0, 0, 0, 0)
    
    for (let i = 0; i < sortedDates.length; i++) {
      const checkDate = new Date(sortedDates[i])
      checkDate.setHours(0, 0, 0, 0)
      const expectedDate = new Date(today)
      expectedDate.setDate(today.getDate() - i)
      expectedDate.setHours(0, 0, 0, 0)
      
      if (differenceInDays(expectedDate, checkDate) === 0) {
        streak++
      } else {
        break
      }
    }
    
    return streak
  }

  const getCompletionRate = (habit: Habit) => {
    const daysSinceCreation = differenceInDays(new Date(), new Date(habit.createdAt)) + 1
    return Math.round((habit.checkIns.length / daysSinceCreation) * 100)
  }

  const getEarnedBadges = (habit: Habit) => {
    const streak = getStreak(habit)
    return MILESTONE_BADGES.filter(badge => streak >= badge.days)
  }

  const monthDays = eachDayOfInterval({
    start: startOfMonth(currentDate),
    end: endOfMonth(currentDate),
  })

  const EMOJI_OPTIONS = ['✨', '💪', '📚', '🏃', '🧘', '💧', '🎯', '🌟', '🔥', '⚡']

  return (
    <main className="min-h-screen bg-background">
      {/* Hero Section */}
      <div className="relative overflow-hidden">
        <div className="absolute inset-0 gradient-primary opacity-10"></div>
        <div className="container mx-auto px-4 py-16 relative">
          <div className="max-w-3xl mx-auto text-center space-y-4">
            <h1 className="text-5xl font-bold bg-clip-text text-transparent gradient-primary inline-block">
              习惯追踪器
            </h1>
            <p className="text-lg text-muted-foreground">
              每天进步一点点，成就更好的自己
            </p>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-8 max-w-6xl">
        {/* Add Habit Section */}
        <Card className="mb-8 animate-fade-in">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Plus className="w-6 h-6" />
              添加新习惯
            </CardTitle>
            <CardDescription>选择一个表情和输入习惯名称</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex flex-col sm:flex-row gap-4">
              <div className="flex gap-2 flex-wrap">
                {EMOJI_OPTIONS.map(emoji => (
                  <button
                    key={emoji}
                    onClick={() => setSelectedEmoji(emoji)}
                    className={`text-2xl p-2 rounded-lg transition-smooth hover:scale-110 ${
                      selectedEmoji === emoji ? 'bg-primary/10 shadow-glow' : 'hover:bg-secondary'
                    }`}
                  >
                    {emoji}
                  </button>
                ))}
              </div>
              <div className="flex gap-2 flex-1">
                <Input
                  placeholder="输入习惯名称..."
                  value={newHabitName}
                  onChange={(e) => setNewHabitName(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && addHabit()}
                  className="flex-1"
                />
                <Button onClick={addHabit} size="lg">
                  添加
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Habits Grid */}
        {habits.length === 0 ? (
          <Card className="text-center py-12">
            <CardContent>
              <div className="text-6xl mb-4">🎯</div>
              <h3 className="text-xl font-semibold mb-2">还没有习惯</h3>
              <p className="text-muted-foreground">添加你的第一个习惯开始追踪吧！</p>
            </CardContent>
          </Card>
        ) : (
          <div className="grid md:grid-cols-2 gap-6">
            {habits.map((habit) => {
              const streak = getStreak(habit)
              const completionRate = getCompletionRate(habit)
              const earnedBadges = getEarnedBadges(habit)
              const isCheckedToday = habit.checkIns.includes(format(new Date(), 'yyyy-MM-dd'))

              return (
                <Card key={habit.id} className="animate-scale-in">
                  <CardHeader>
                    <div className="flex items-start justify-between">
                      <div className="flex items-center gap-3">
                        <span className="text-4xl">{habit.emoji}</span>
                        <div>
                          <CardTitle className="text-xl">{habit.name}</CardTitle>
                          <div className="flex items-center gap-2 mt-2">
                            <Badge variant={streak > 0 ? 'success' : 'secondary'}>
                              🔥 {streak} 天连续
                            </Badge>
                            <Badge variant="secondary">
                              {completionRate}% 完成率
                            </Badge>
                          </div>
                        </div>
                      </div>
                      <Button
                        variant="ghost"
                        size="icon"
                        onClick={() => deleteHabit(habit.id)}
                        className="text-destructive hover:bg-destructive/10"
                      >
                        <Trash2 className="w-4 h-4" />
                      </Button>
                    </div>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    {/* Check-in Button */}
                    <Button
                      onClick={() => toggleCheckIn(habit.id)}
                      variant={isCheckedToday ? 'success' : 'outline'}
                      className="w-full"
                      size="lg"
                    >
                      <CheckCircle2 className="w-5 h-5 mr-2" />
                      {isCheckedToday ? '今日已打卡' : '今日打卡'}
                    </Button>

                    {/* Mini Calendar */}
                    <div>
                      <h4 className="text-sm font-semibold mb-2 flex items-center gap-2">
                        <Calendar className="w-4 h-4" />
                        {format(currentDate, 'yyyy年M月', { locale: zhCN })}
                      </h4>
                      <div className="grid grid-cols-7 gap-1">
                        {monthDays.map((day) => {
                          const dateStr = format(day, 'yyyy-MM-dd')
                          const isChecked = habit.checkIns.includes(dateStr)
                          const isToday = isSameDay(day, new Date())
                          
                          return (
                            <div
                              key={dateStr}
                              className={`aspect-square rounded-md flex items-center justify-center text-xs transition-smooth ${
                                isChecked
                                  ? 'gradient-success text-success-foreground font-semibold shadow-soft'
                                  : isToday
                                  ? 'border-2 border-primary'
                                  : 'bg-secondary/50'
                              }`}
                            >
                              {format(day, 'd')}
                            </div>
                          )
                        })}
                      </div>
                    </div>

                    {/* Badges */}
                    {earnedBadges.length > 0 && (
                      <div>
                        <h4 className="text-sm font-semibold mb-2 flex items-center gap-2">
                          <Trophy className="w-4 h-4" />
                          已获得成就
                        </h4>
                        <div className="flex gap-2 flex-wrap">
                          {earnedBadges.map((badge) => (
                            <div
                              key={badge.days}
                              className="flex items-center gap-1 px-3 py-1 rounded-full bg-warning/10 border border-warning/20"
                            >
                              <span className="text-lg">{badge.icon}</span>
                              <span className="text-xs font-semibold">{badge.label}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Stats */}
                    <div className="grid grid-cols-2 gap-4 pt-2">
                      <div className="text-center">
                        <div className="text-2xl font-bold gradient-primary bg-clip-text text-transparent">
                          {habit.checkIns.length}
                        </div>
                        <div className="text-xs text-muted-foreground">总打卡</div>
                      </div>
                      <div className="text-center">
                        <div className="text-2xl font-bold gradient-primary bg-clip-text text-transparent">
                          {differenceInDays(new Date(), new Date(habit.createdAt)) + 1}
                        </div>
                        <div className="text-xs text-muted-foreground">追踪天数</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )
            })}
          </div>
        )}
      </div>
    </main>
  )
}
