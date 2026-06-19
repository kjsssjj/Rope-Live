'use client'

import { useEffect, useState } from 'react'
import { apiClient } from '@/lib/api'
import toast from 'react-hot-toast'
import Link from 'next/link'
import { PackageIcon, CalendarIcon, ClockIcon, BarChart3Icon } from 'lucide-react'
import { StatCard, QuickActionCard, AlertCard, MetricItem } from '@/components/DashboardCards'
import { OrderTrendChart, StatusDistributionChart, ProcessingTimeChart, HourlyActivityChart } from '@/components/Charts'

interface OrderStats {
  total_orders: number
  today_orders: number
  total_by_status: Record<string, number>
  avg_processing_time: number
}

export default function EnhancedDashboard() {
  const [stats, setStats] = useState<OrderStats | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [chartData, setChartData] = useState({
    trend: [],
    processing: [],
    hourly: [],
  })

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const data = await apiClient.getOrderStats()
        setStats(data)

        // 生成示例图表数据
        const now = new Date()
        const trendData = Array.from({ length: 7 }, (_, i) => ({
          date: new Date(now.getTime() - (6 - i) * 24 * 60 * 60 * 1000)
            .toLocaleDateString('zh-CN', { month: '2-digit', day: '2-digit' }),
          orders: Math.floor(Math.random() * 50) + 20,
          completed: Math.floor(Math.random() * 40) + 10,
        }))

        const statusArray = Object.entries(data.total_by_status).map(([name, value]) => ({
          name,
          value,
        }))

        const processingData = statusArray.slice(0, 3).map((status) => ({
          status: status.name,
          avg_time: Math.random() * 240 + 30,
          max_time: Math.random() * 480 + 120,
        }))

        const hourlyData = Array.from({ length: 24 }, (_, i) => ({
          hour: `${i}:00`,
          count: Math.floor(Math.random() * 20) + 5,
        }))

        setChartData({
          trend: trendData,
          processing: processingData,
          hourly: hourlyData,
        })
      } catch (error) {
        toast.error('获取统计数据失败')
      } finally {
        setIsLoading(false)
      }
    }

    fetchStats()
  }, [])

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="inline-block h-12 w-12 animate-spin rounded-full border-4 border-gray-300 border-t-blue-600" />
          <p className="mt-4 text-gray-600 dark:text-gray-400">加载数据中...</p>
        </div>
      </div>
    )
  }

  const statusData = stats
    ? Object.entries(stats.total_by_status).map(([name, value]) => ({ name, value }))
    : []

  return (
    <div className="space-y-8">
      {/* 页面头部 */}
      <div>
        <h1 className="text-4xl font-bold text-gray-900 dark:text-white">仪表板</h1>
        <p className="mt-2 text-gray-600 dark:text-gray-400">
          实时监控您的订单系统。最后更新：{new Date().toLocaleTimeString('zh-CN')}
        </p>
      </div>

      {/* 告警区域 */}
      {stats && stats.total_orders > 100 && (
        <AlertCard
          type="warning"
          title="订单积压提示"
          description={`当前有 ${stats.total_orders} 个订单，建议及时处理。`}
          action={{ label: '查看详情', onClick: () => {} }}
        />
      )}

      {/* 关键指标卡片 */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="总订单数"
          value={stats?.total_orders || 0}
          subtitle="全部时间"
          icon={<PackageIcon className="w-6 h-6" />}
          color="blue"
          trend={12}
        />
        <StatCard
          title="今日订单"
          value={stats?.today_orders || 0}
          subtitle="今天新增"
          icon={<CalendarIcon className="w-6 h-6" />}
          color="green"
          trend={8}
        />
        <StatCard
          title="平均处理时间"
          value={`${Math.round((stats?.avg_processing_time || 0) / 60)} 分钟`}
          subtitle="平均耗时"
          icon={<ClockIcon className="w-6 h-6" />}
          color="orange"
          trend={-5}
        />
        <StatCard
          title="订单分类"
          value={Object.keys(stats?.total_by_status || {}).length}
          subtitle="状态类型"
          icon={<BarChart3Icon className="w-6 h-6" />}
          color="purple"
        />
      </div>

      {/* 图表区域 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {chartData.trend.length > 0 && <OrderTrendChart data={chartData.trend} />}
        {statusData.length > 0 && <StatusDistributionChart data={statusData} />}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {chartData.processing.length > 0 && <ProcessingTimeChart data={chartData.processing} />}
        {chartData.hourly.length > 0 && <HourlyActivityChart data={chartData.hourly} />}
      </div>

      {/* 状态分布详细信息 */}
      {stats && Object.keys(stats.total_by_status).length > 0 && (
        <div className="bg-white dark:bg-gray-900 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-800">
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-6">订单状态概览</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {Object.entries(stats.total_by_status).map(([status, count], index) => (
              <div key={status}>
                <div className="flex items-center gap-3 mb-2">
                  <div className="w-3 h-3 rounded-full" style={{ backgroundColor: ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#14b8a6'][index % 7] }} />
                  <span className="font-medium text-gray-900 dark:text-white">{status}</span>
                  <span className="text-sm text-gray-500">({count})</span>
                </div>
                <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2 overflow-hidden">
                  <div
                    className="h-full"
                    style={{
                      width: `${((count as number) / (stats.total_orders || 1)) * 100}%`,
                      backgroundColor: ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#14b8a6'][index % 7],
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 快速操作 */}
      <div>
        <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">快速操作</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Link href="/orders">
            <QuickActionCard
              title="查看所有订单"
              description="浏览和管理所有订单"
              icon="📋"
              variant="primary"
            />
          </Link>

          <Link href="/admin/groups">
            <QuickActionCard
              title="群组配置"
              description="管理 Telegram 群组映射"
              icon="⚙️"
              variant="success"
            />
          </Link>

          <Link href="/logs">
            <QuickActionCard
              title="系统日志"
              description="查看操作审计日志"
              icon="📝"
              variant="warning"
            />
          </Link>
        </div>
      </div>

      {/* 系统信息 */}
      <div className="bg-white dark:bg-gray-900 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-800">
        <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">系统信息</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div>
            <h3 className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-3">订单处理统计</h3>
            <div className="space-y-2">
              <MetricItem label="平均响应时间" value="45" unit="ms" change={-8} />
              <MetricItem label="成功率" value="99.8" unit="%" change={0} />
              <MetricItem label="日均处理" value={Math.round((stats?.today_orders || 0) * 1.5)} unit="单" change={12} />
            </div>
          </div>

          <div>
            <h3 className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-3">系统资源</h3>
            <div className="space-y-2">
              <MetricItem label="CPU 使用率" value="32" unit="%" change={5} />
              <MetricItem label="内存占用" value="256" unit="MB" change={-2} />
              <MetricItem label="数据库连接" value="8" unit="个" change={0} />
            </div>
          </div>

          <div>
            <h3 className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-3">缓存效率</h3>
            <div className="space-y-2">
              <MetricItem label="缓存命中率" value="85.3" unit="%" change={12} />
              <MetricItem label="缓存大小" value="128" unit="MB" change={3} />
              <MetricItem label="缓存条目" value="1,250" unit="个" change={25} />
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
