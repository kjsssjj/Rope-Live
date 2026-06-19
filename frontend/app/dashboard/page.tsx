'use client'

import { useEffect, useState } from 'react'
import { apiClient } from '@/lib/api'
import toast from 'react-hot-toast'
import Link from 'next/link'

interface OrderStats {
  total_orders: number
  today_orders: number
  total_by_status: Record<string, number>
  avg_processing_time: number
}

export default function DashboardPage() {
  const [stats, setStats] = useState<OrderStats | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const data = await apiClient.getOrderStats()
        setStats(data)
      } catch (error) {
        toast.error('获取统计数据失败')
      } finally {
        setIsLoading(false)
      }
    }

    fetchStats()
  }, [])

  const StatCard = ({ title, value, subtitle, icon }: any) => (
    <div className="bg-white dark:bg-gray-900 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-800">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-gray-600 dark:text-gray-400">{title}</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white mt-2">{value}</p>
          {subtitle && <p className="text-xs text-gray-500 dark:text-gray-500 mt-1">{subtitle}</p>}
        </div>
        <div className="text-3xl">{icon}</div>
      </div>
    </div>
  )

  const statusColors: Record<string, string> = {
    '已转发': 'bg-blue-100 text-blue-800',
    '已接单': 'bg-green-100 text-green-800',
    '处理中': 'bg-yellow-100 text-yellow-800',
    '已完成': 'bg-purple-100 text-purple-800',
    '已发货': 'bg-indigo-100 text-indigo-800',
    '已回调': 'bg-emerald-100 text-emerald-800',
    '失败': 'bg-red-100 text-red-800',
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <div className="inline-block h-12 w-12 animate-spin rounded-full border-4 border-gray-300 border-t-blue-600"></div>
          <p className="mt-4 text-gray-600 dark:text-gray-400">加载统计数据中...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">仪表板</h1>
        <p className="mt-1 text-gray-600 dark:text-gray-400">
          欢迎回来！这是您的订单系统概览。
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="总订单数"
          value={stats?.total_orders || 0}
          icon="📦"
        />
        <StatCard
          title="今日订单"
          value={stats?.today_orders || 0}
          icon="📅"
        />
        <StatCard
          title="平均处理时间"
          value={`${Math.round((stats?.avg_processing_time || 0) / 60)}分钟`}
          icon="⏱️"
        />
        <StatCard
          title="状态分布"
          value={Object.keys(stats?.total_by_status || {}).length}
          subtitle="已分类"
          icon="📊"
        />
      </div>

      {/* Status Distribution */}
      {stats && Object.keys(stats.total_by_status).length > 0 && (
        <div className="bg-white dark:bg-gray-900 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-800">
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">订单状态分布</h2>
          <div className="space-y-3">
            {Object.entries(stats.total_by_status).map(([status, count]) => (
              <div key={status} className="flex items-center justify-between">
                <div className="flex items-center gap-2 flex-1">
                  <span className={`px-2 py-1 text-xs font-semibold rounded ${statusColors[status] || 'bg-gray-100 text-gray-800'}`}>
                    {status}
                  </span>
                  <div className="flex-1 bg-gray-200 dark:bg-gray-700 rounded-full h-2 overflow-hidden">
                    <div
                      className="bg-blue-600 h-full"
                      style={{
                        width: `${((count as number) / (stats.total_orders || 1)) * 100}%`,
                      }}
                    />
                  </div>
                </div>
                <span className="text-sm font-semibold text-gray-900 dark:text-white">{count}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Quick Links */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Link
          href="/orders"
          className="bg-white dark:bg-gray-900 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-800 hover:shadow-lg hover:border-blue-300 dark:hover:border-blue-700 transition cursor-pointer"
        >
          <div className="flex items-center gap-4">
            <div className="text-4xl">📋</div>
            <div>
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white">查看所有订单</h3>
              <p className="text-sm text-gray-600 dark:text-gray-400">浏览和管理订单</p>
            </div>
          </div>
        </Link>

        <Link
          href="/logs"
          className="bg-white dark:bg-gray-900 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-800 hover:shadow-lg hover:border-blue-300 dark:hover:border-blue-700 transition cursor-pointer"
        >
          <div className="flex items-center gap-4">
            <div className="text-4xl">📝</div>
            <div>
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white">系统日志</h3>
              <p className="text-sm text-gray-600 dark:text-gray-400">查看操作日志</p>
            </div>
          </div>
        </Link>

        <Link
          href="/admin/groups"
          className="bg-white dark:bg-gray-900 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-800 hover:shadow-lg hover:border-blue-300 dark:hover:border-blue-700 transition cursor-pointer"
        >
          <div className="flex items-center gap-4">
            <div className="text-4xl">⚙️</div>
            <div>
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white">群组配置</h3>
              <p className="text-sm text-gray-600 dark:text-gray-400">管理群组映射</p>
            </div>
          </div>
        </Link>
      </div>
    </div>
  )
}
