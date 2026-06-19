'use client'

import { useEffect, useState } from 'react'
import { useParams, useRouter } from 'next/navigation'
import Link from 'next/link'
import { apiClient } from '@/lib/api'
import toast from 'react-hot-toast'

interface OrderLog {
  id: number
  event_type: string
  status_type: string
  message_text: string
  image_path: string
  timestamp: string
}

interface Order {
  order_id: string
  a_msg_id: number
  source_group: number
  target_group: number
  latest_status: string
  created_at: string
  updated_at: string
  logs: OrderLog[]
}

export default function OrderDetailPage() {
  const params = useParams()
  const router = useRouter()
  const orderId = params.id as string

  const [order, setOrder] = useState<Order | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [logs, setLogs] = useState<OrderLog[]>([])

  useEffect(() => {
    const fetchOrder = async () => {
      try {
        const orderData = await apiClient.getOrder(orderId)
        setOrder(orderData)
        
        const logsData = await apiClient.getOrderLogs(orderId)
        setLogs(logsData)
      } catch (error) {
        toast.error('获取订单详情失败')
        router.push('/orders')
      } finally {
        setIsLoading(false)
      }
    }

    fetchOrder()
  }, [orderId, router])

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <div className="inline-block h-12 w-12 animate-spin rounded-full border-4 border-gray-300 border-t-blue-600"></div>
          <p className="mt-4 text-gray-600 dark:text-gray-400">加载中...</p>
        </div>
      </div>
    )
  }

  if (!order) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-600 dark:text-gray-400">订单不存在</p>
        <Link href="/orders" className="mt-4 inline-block text-blue-600 hover:text-blue-700">
          返回订单列表
        </Link>
      </div>
    )
  }

  const statusColors: Record<string, string> = {
    '已转发': 'bg-blue-100 text-blue-800',
    '已接单': 'bg-green-100 text-green-800',
    '处理中': 'bg-yellow-100 text-yellow-800',
    '已完成': 'bg-purple-100 text-purple-800',
    '已发货': 'bg-indigo-100 text-indigo-800',
    '已回调': 'bg-emerald-100 text-emerald-800',
    '失败': 'bg-red-100 text-red-800',
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <Link href="/orders" className="text-blue-600 hover:text-blue-700 text-sm mb-2 inline-block">
            ← 返回订单列表
          </Link>
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white">订单详情</h1>
          <p className="mt-1 text-gray-600 dark:text-gray-400">订单号: {order.order_id}</p>
        </div>
        <button
          onClick={() => window.print()}
          className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded-lg transition"
        >
          打印
        </button>
      </div>

      {/* Order Summary */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white dark:bg-gray-900 rounded-lg shadow p-4 border border-gray-200 dark:border-gray-800">
          <p className="text-sm text-gray-600 dark:text-gray-400">订单号</p>
          <p className="mt-1 text-lg font-mono font-bold text-gray-900 dark:text-white break-all">{order.order_id}</p>
        </div>

        <div className="bg-white dark:bg-gray-900 rounded-lg shadow p-4 border border-gray-200 dark:border-gray-800">
          <p className="text-sm text-gray-600 dark:text-gray-400">当前状态</p>
          <p className="mt-1">
            <span className={`px-2 py-1 text-sm font-semibold rounded inline-block ${statusColors[order.latest_status] || 'bg-gray-100 text-gray-800'}`}>
              {order.latest_status}
            </span>
          </p>
        </div>

        <div className="bg-white dark:bg-gray-900 rounded-lg shadow p-4 border border-gray-200 dark:border-gray-800">
          <p className="text-sm text-gray-600 dark:text-gray-400">创建时间</p>
          <p className="mt-1 text-sm text-gray-900 dark:text-white">
            {new Date(order.created_at).toLocaleString('zh-CN')}
          </p>
        </div>

        <div className="bg-white dark:bg-gray-900 rounded-lg shadow p-4 border border-gray-200 dark:border-gray-800">
          <p className="text-sm text-gray-600 dark:text-gray-400">更新时间</p>
          <p className="mt-1 text-sm text-gray-900 dark:text-white">
            {new Date(order.updated_at).toLocaleString('zh-CN')}
          </p>
        </div>
      </div>

      {/* Order Info */}
      <div className="bg-white dark:bg-gray-900 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-800">
        <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">订单信息</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <p className="text-sm text-gray-600 dark:text-gray-400">消息 ID</p>
            <p className="mt-1 text-lg font-semibold text-gray-900 dark:text-white">{order.a_msg_id}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600 dark:text-gray-400">源群组</p>
            <p className="mt-1 text-lg font-mono text-gray-900 dark:text-white">{order.source_group}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600 dark:text-gray-400">目标群组</p>
            <p className="mt-1 text-lg font-mono text-gray-900 dark:text-white">{order.target_group}</p>
          </div>
        </div>
      </div>

      {/* Event Timeline */}
      {logs.length > 0 && (
        <div className="bg-white dark:bg-gray-900 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-800">
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">状态时间线</h2>
          <div className="space-y-4">
            {logs.map((log, index) => (
              <div key={log.id} className="flex gap-4">
                {/* Timeline dot */}
                <div className="flex flex-col items-center">
                  <div className="w-4 h-4 rounded-full bg-blue-600 border-2 border-blue-600"></div>
                  {index !== logs.length - 1 && (
                    <div className="w-0.5 h-8 bg-gray-300 dark:bg-gray-700 mt-2"></div>
                  )}
                </div>

                {/* Event content */}
                <div className="flex-1 pb-4">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-semibold text-gray-900 dark:text-white">
                      {log.event_type === 'FORWARD' ? '消息转发' : '状态更新'}
                    </span>
                    <span className={`px-2 py-0.5 text-xs font-semibold rounded ${statusColors[log.status_type] || 'bg-gray-100 text-gray-800'}`}>
                      {log.status_type}
                    </span>
                  </div>
                  <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                    {new Date(log.timestamp).toLocaleString('zh-CN')}
                  </p>
                  {log.message_text && (
                    <p className="mt-2 text-sm text-gray-700 dark:text-gray-300 line-clamp-3">
                      {log.message_text}
                    </p>
                  )}
                  {log.image_path && (
                    <p className="mt-2 text-xs text-blue-600">📸 已附加图片</p>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
