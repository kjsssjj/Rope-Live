'use client'

import { BarChart, Bar, LineChart, Line, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { Activity, AlertCircle, TrendingUp, Users, Package, Clock } from 'lucide-react'

// 模拟数据
const orderData = [
  { date: '周一', orders: 120, processed: 95, failed: 5 },
  { date: '周二', orders: 180, processed: 165, failed: 8 },
  { date: '周三', orders: 150, processed: 145, failed: 4 },
  { date: '周四', orders: 200, processed: 185, failed: 12 },
  { date: '周五', orders: 220, processed: 210, failed: 8 },
]

const statusData = [
  { name: '已处理', value: 715, color: '#10b981' },
  { name: '待处理', value: 45, color: '#f59e0b' },
  { name: '失败', value: 37, color: '#ef4444' },
]

const StatCard = ({ icon: Icon, label, value, change }) => (
  <div className="rounded-lg border border-gray-200 bg-white p-6 dark:border-gray-700 dark:bg-gray-800">
    <div className="flex items-start justify-between">
      <div>
        <p className="text-sm text-gray-600 dark:text-gray-400">{label}</p>
        <p className="mt-2 text-3xl font-bold text-gray-900 dark:text-white">{value}</p>
      </div>
      <Icon className="size-8 text-blue-600" />
    </div>
    <p className="mt-4 text-sm text-green-600">{change}</p>
  </div>
)

export default function DashboardPage() {
  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      {/* 顶部栏 */}
      <div className="border-b border-gray-200 bg-white px-8 py-4 dark:border-gray-700 dark:bg-gray-800">
        <div className="flex items-center justify-between">
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white">仪表板</h1>
          <div className="flex gap-4">
            <button className="rounded-lg border border-gray-300 px-4 py-2 text-gray-700 hover:bg-gray-50 dark:border-gray-600 dark:text-gray-300 dark:hover:bg-gray-700">
              导出报表
            </button>
            <button className="rounded-lg bg-blue-600 px-4 py-2 text-white hover:bg-blue-700">
              刷新
            </button>
          </div>
        </div>
      </div>

      {/* 主内容 */}
      <div className="p-8">
        {/* 统计卡片 */}
        <div className="mb-8 grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          <StatCard icon={Package} label="总订单数" value="797" change="↑ 15% vs 上周" />
          <StatCard icon={TrendingUp} label="处理成功率" value="95.2%" change="↑ 2% vs 上周" />
          <StatCard icon={Clock} label="平均处理时间" value="0.32s" change="↓ 45% vs 优化前" />
          <StatCard icon={Users} label="活跃用户" value="156" change="↑ 8% vs 上周" />
          <StatCard icon={Activity} label="系统健康度" value="98.5%" change="99.2% 正常运行" />
          <StatCard icon={AlertCircle} label="待处理告警" value="2" change="较上周 ↓ 60%" />
        </div>

        {/* 图表 */}
        <div className="grid gap-8 lg:grid-cols-3">
          {/* 订单趋势 */}
          <div className="col-span-2 rounded-lg border border-gray-200 bg-white p-6 dark:border-gray-700 dark:bg-gray-800">
            <h2 className="mb-4 text-lg font-semibold text-gray-900 dark:text-white">订单处理趋势</h2>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={orderData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="orders" fill="#3b82f6" name="总订单" />
                <Bar dataKey="processed" fill="#10b981" name="已处理" />
                <Bar dataKey="failed" fill="#ef4444" name="失败" />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* 订单状态分布 */}
          <div className="rounded-lg border border-gray-200 bg-white p-6 dark:border-gray-700 dark:bg-gray-800">
            <h2 className="mb-4 text-lg font-semibold text-gray-900 dark:text-white">订单状态分布</h2>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie data={statusData} cx="50%" cy="50%" innerRadius={60} outerRadius={100} paddingAngle={5} dataKey="value">
                  {statusData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>

          {/* 实时处理速度 */}
          <div className="col-span-2 rounded-lg border border-gray-200 bg-white p-6 dark:border-gray-700 dark:bg-gray-800">
            <h2 className="mb-4 text-lg font-semibold text-gray-900 dark:text-white">处理性能实时监控</h2>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={orderData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="orders" stroke="#3b82f6" name="订单数" strokeWidth={2} />
                <Line type="monotone" dataKey="processed" stroke="#10b981" name="处理成功数" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* 优化信息 */}
          <div className="rounded-lg border border-green-200 bg-green-50 p-6 dark:border-green-900 dark:bg-green-950">
            <h3 className="mb-3 font-semibold text-green-900 dark:text-green-100">✨ 系统优化</h3>
            <ul className="space-y-2 text-sm text-green-800 dark:text-green-200">
              <li>✓ Redis 缓存已启用</li>
              <li>✓ 查询优化已应用</li>
              <li>✓ WebSocket 推送就绪</li>
              <li>✓ 数据导出功能可用</li>
              <li>✓ 高级搜索已激活</li>
            </ul>
          </div>
        </div>

        {/* 最近订单表格 */}
        <div className="mt-8 rounded-lg border border-gray-200 bg-white p-6 dark:border-gray-700 dark:bg-gray-800">
          <h2 className="mb-4 text-lg font-semibold text-gray-900 dark:text-white">最近订单</h2>
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-200 dark:border-gray-700">
                <th className="pb-3 text-left font-semibold text-gray-700 dark:text-gray-300">订单 ID</th>
                <th className="pb-3 text-left font-semibold text-gray-700 dark:text-gray-300">客户</th>
                <th className="pb-3 text-left font-semibold text-gray-700 dark:text-gray-300">金额</th>
                <th className="pb-3 text-left font-semibold text-gray-700 dark:text-gray-300">状态</th>
                <th className="pb-3 text-left font-semibold text-gray-700 dark:text-gray-300">时间</th>
              </tr>
            </thead>
            <tbody>
              {[
                { id: 'ORD-001', customer: '张三', amount: '¥299.00', status: '已完成', time: '2分钟前' },
                { id: 'ORD-002', customer: '李四', amount: '¥599.00', status: '处理中', time: '5分钟前' },
                { id: 'ORD-003', customer: '王五', amount: '¥399.00', status: '已完成', time: '12分钟前' },
                { id: 'ORD-004', customer: '赵六', amount: '¥899.00', status: '已完成', time: '20分钟前' },
                { id: 'ORD-005', customer: '孙七', amount: '¥199.00', status: '已完成', time: '35分钟前' },
              ].map((order) => (
                <tr key={order.id} className="border-b border-gray-100 hover:bg-gray-50 dark:border-gray-700 dark:hover:bg-gray-700/50">
                  <td className="py-3 text-gray-900 dark:text-white">{order.id}</td>
                  <td className="py-3 text-gray-600 dark:text-gray-300">{order.customer}</td>
                  <td className="py-3 text-gray-900 dark:text-white">{order.amount}</td>
                  <td className="py-3">
                    <span className={`rounded-full px-3 py-1 text-xs font-semibold ${order.status === '已完成' ? 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-100' : 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-100'}`}>
                      {order.status}
                    </span>
                  </td>
                  <td className="py-3 text-gray-600 dark:text-gray-400">{order.time}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
