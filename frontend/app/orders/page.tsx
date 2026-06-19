'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { apiClient } from '@/lib/api'
import toast from 'react-hot-toast'

interface Order {
  order_id: string
  a_msg_id: number
  source_group: number
  target_group: number
  latest_status: string
  created_at: string
  updated_at: string
}

export default function OrdersPage() {
  const [orders, setOrders] = useState<Order[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(50)
  const [total, setTotal] = useState(0)
  const [keyword, setKeyword] = useState('')
  const [status, setStatus] = useState('')

  useEffect(() => {
    const fetchOrders = async () => {
      setIsLoading(true)
      try {
        const response = await apiClient.getOrders({
          keyword: keyword || undefined,
          status: status || undefined,
          page,
          page_size: pageSize,
        })
        setOrders(response.items)
        setTotal(response.total)
      } catch (error) {
        toast.error('获取订单列表失败')
      } finally {
        setIsLoading(false)
      }
    }

    fetchOrders()
  }, [page, keyword, status, pageSize])

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    setPage(1)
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

  const totalPages = Math.ceil(total / pageSize)

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">订单管理</h1>
        <p className="mt-1 text-gray-600 dark:text-gray-400">
          查看和管理所有订单信息
        </p>
      </div>

      {/* Search Form */}
      <div className="bg-white dark:bg-gray-900 rounded-lg shadow p-4 border border-gray-200 dark:border-gray-800">
        <form onSubmit={handleSearch} className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <input
            type="text"
            placeholder="搜索订单号..."
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-600 dark:bg-gray-800 dark:border-gray-700 dark:text-white"
          />

          <select
            value={status}
            onChange={(e) => setStatus(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-600 dark:bg-gray-800 dark:border-gray-700 dark:text-white"
          >
            <option value="">所有状态</option>
            <option value="已转发">已转发</option>
            <option value="已接单">已接单</option>
            <option value="处理中">处理中</option>
            <option value="已完成">已完成</option>
            <option value="已发货">已发货</option>
            <option value="已回调">已回调</option>
            <option value="失败">失败</option>
          </select>

          <button
            type="submit"
            className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded-lg transition"
          >
            搜索
          </button>

          <button
            type="button"
            onClick={() => {
              setKeyword('')
              setStatus('')
              setPage(1)
            }}
            className="bg-gray-300 hover:bg-gray-400 text-gray-800 font-semibold py-2 px-4 rounded-lg transition"
          >
            清除
          </button>
        </form>
      </div>

      {/* Orders Table */}
      {isLoading ? (
        <div className="flex items-center justify-center h-64">
          <div className="text-center">
            <div className="inline-block h-12 w-12 animate-spin rounded-full border-4 border-gray-300 border-t-blue-600"></div>
            <p className="mt-4 text-gray-600 dark:text-gray-400">加载中...</p>
          </div>
        </div>
      ) : orders.length === 0 ? (
        <div className="bg-white dark:bg-gray-900 rounded-lg shadow p-8 border border-gray-200 dark:border-gray-800 text-center">
          <p className="text-gray-600 dark:text-gray-400">无订单数据</p>
        </div>
      ) : (
        <>
          <div className="bg-white dark:bg-gray-900 rounded-lg shadow border border-gray-200 dark:border-gray-800 overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-50 dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700">
                  <tr>
                    <th className="px-4 py-3 text-left text-sm font-semibold text-gray-900 dark:text-white">订单号</th>
                    <th className="px-4 py-3 text-left text-sm font-semibold text-gray-900 dark:text-white">状态</th>
                    <th className="px-4 py-3 text-left text-sm font-semibold text-gray-900 dark:text-white">创建时间</th>
                    <th className="px-4 py-3 text-left text-sm font-semibold text-gray-900 dark:text-white">更新时间</th>
                    <th className="px-4 py-3 text-center text-sm font-semibold text-gray-900 dark:text-white">操作</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
                  {orders.map((order) => (
                    <tr key={order.order_id} className="hover:bg-gray-50 dark:hover:bg-gray-800 transition">
                      <td className="px-4 py-3 text-sm font-mono text-gray-900 dark:text-white">{order.order_id}</td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-1 text-xs font-semibold rounded ${statusColors[order.latest_status] || 'bg-gray-100 text-gray-800'}`}>
                          {order.latest_status}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-600 dark:text-gray-400">
                        {new Date(order.created_at).toLocaleString('zh-CN')}
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-600 dark:text-gray-400">
                        {new Date(order.updated_at).toLocaleString('zh-CN')}
                      </td>
                      <td className="px-4 py-3 text-center text-sm">
                        <Link
                          href={`/orders/${order.order_id}`}
                          className="text-blue-600 hover:text-blue-700 font-semibold transition"
                        >
                          查看
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Pagination */}
          <div className="flex items-center justify-between">
            <div className="text-sm text-gray-600 dark:text-gray-400">
              共 <span className="font-semibold">{total}</span> 条记录，
              第 <span className="font-semibold">{page}</span> / <span className="font-semibold">{totalPages}</span> 页
            </div>

            <div className="flex gap-2">
              <button
                onClick={() => setPage(Math.max(1, page - 1))}
                disabled={page === 1}
                className="px-3 py-2 bg-gray-200 dark:bg-gray-700 text-gray-900 dark:text-white rounded-lg hover:bg-gray-300 dark:hover:bg-gray-600 disabled:opacity-50 disabled:cursor-not-allowed transition"
              >
                上一页
              </button>

              {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                let pageNum
                if (totalPages <= 5) {
                  pageNum = i + 1
                } else if (page <= 3) {
                  pageNum = i + 1
                } else if (page >= totalPages - 2) {
                  pageNum = totalPages - 4 + i
                } else {
                  pageNum = page - 2 + i
                }
                return pageNum
              }).map((pageNum) => (
                <button
                  key={pageNum}
                  onClick={() => setPage(pageNum)}
                  className={`px-3 py-2 rounded-lg transition ${
                    page === pageNum
                      ? 'bg-blue-600 text-white'
                      : 'bg-gray-200 dark:bg-gray-700 text-gray-900 dark:text-white hover:bg-gray-300 dark:hover:bg-gray-600'
                  }`}
                >
                  {pageNum}
                </button>
              ))}

              <button
                onClick={() => setPage(Math.min(totalPages, page + 1))}
                disabled={page === totalPages}
                className="px-3 py-2 bg-gray-200 dark:bg-gray-700 text-gray-900 dark:text-white rounded-lg hover:bg-gray-300 dark:hover:bg-gray-600 disabled:opacity-50 disabled:cursor-not-allowed transition"
              >
                下一页
              </button>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
