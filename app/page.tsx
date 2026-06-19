import { MessageCircle, Send, BarChart3, Zap, Shield, Clock } from 'lucide-react'

export default function Page() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 dark:from-slate-950 dark:to-slate-900">
      {/* 导航栏 */}
      <nav className="border-b border-white/20 bg-white/10 backdrop-blur-md">
        <div className="mx-auto max-w-7xl px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <MessageCircle className="size-8 text-blue-600" />
              <span className="text-xl font-bold text-gray-900 dark:text-white">订单转发系统</span>
            </div>
            <div className="flex gap-4">
              <a href="/dashboard" className="rounded-lg bg-blue-600 px-4 py-2 text-white hover:bg-blue-700">
                进入系统
              </a>
            </div>
          </div>
        </div>
      </nav>

      {/* 主内容 */}
      <main className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        {/* 英雄段落 */}
        <div className="text-center">
          <h1 className="mb-4 text-5xl font-bold text-gray-900 dark:text-white sm:text-6xl">
            Telegram 订单
            <span className="block text-blue-600">自动化管理平台</span>
          </h1>
          <p className="mx-auto mb-8 max-w-2xl text-xl text-gray-600 dark:text-gray-300">
            实时接收、处理和转发来自 Telegram 的订单，构建一个高效、智能的订单管理系统。
          </p>
          <div className="flex justify-center gap-4">
            <a
              href="/dashboard"
              className="rounded-lg bg-blue-600 px-8 py-3 font-semibold text-white hover:bg-blue-700"
            >
              开始使用
            </a>
            <a
              href="#features"
              className="rounded-lg border-2 border-blue-600 px-8 py-3 font-semibold text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-950"
            >
              了解更多
            </a>
          </div>
        </div>

        {/* 功能介绍 */}
        <section id="features" className="mt-24">
          <h2 className="mb-12 text-center text-4xl font-bold text-gray-900 dark:text-white">
            系统功能
          </h2>
          <div className="grid gap-8 md:grid-cols-2 lg:grid-cols-3">
            {/* 功能卡片 */}
            {[
              {
                icon: Send,
                title: '实时转发',
                description: '即时接收和处理 Telegram 订单，自动转发至相关系统',
              },
              {
                icon: BarChart3,
                title: '数据分析',
                description: '完整的订单分析和统计，支持多维度数据展示',
              },
              {
                icon: Zap,
                title: '高性能',
                description: '缓存加速、查询优化、支持高并发场景',
              },
              {
                icon: Shield,
                title: '安全保护',
                description: '企业级安全机制，保护用户数据和隐私',
              },
              {
                icon: Clock,
                title: '实时推送',
                description: 'WebSocket 实时推送，即时更新订单状态',
              },
              {
                icon: MessageCircle,
                title: '智能搜索',
                description: '高级搜索引擎，快速定位需要的订单',
              },
            ].map((feature, idx) => (
              <div
                key={idx}
                className="rounded-xl border border-white/20 bg-white/10 p-6 backdrop-blur-sm hover:bg-white/20 dark:bg-slate-800/50 dark:hover:bg-slate-800/80"
              >
                <feature.icon className="mb-4 size-8 text-blue-600" />
                <h3 className="mb-2 text-lg font-semibold text-gray-900 dark:text-white">
                  {feature.title}
                </h3>
                <p className="text-gray-600 dark:text-gray-300">{feature.description}</p>
              </div>
            ))}
          </div>
        </section>

        {/* 统计数据 */}
        <section className="mt-24 rounded-xl bg-gradient-to-r from-blue-600 to-indigo-600 p-12 text-white">
          <div className="grid gap-8 md:grid-cols-4">
            {[
              { label: '处理速度', value: '2.5x 提升' },
              { label: '缓存命中率', value: '>80%' },
              { label: '吞吐量', value: '2000+ req/s' },
              { label: 'API 端点', value: '36+' },
            ].map((stat, idx) => (
              <div key={idx} className="text-center">
                <p className="mb-2 text-lg opacity-80">{stat.label}</p>
                <p className="text-3xl font-bold">{stat.value}</p>
              </div>
            ))}
          </div>
        </section>

        {/* 快速开始 */}
        <section className="mt-24">
          <h2 className="mb-8 text-3xl font-bold text-gray-900 dark:text-white">快速开始</h2>
          <div className="space-y-4 rounded-xl bg-white/10 p-8 backdrop-blur-sm dark:bg-slate-800/50">
            <p className="text-gray-600 dark:text-gray-300">
              📖 查看详细文档：
              <a href="/ENHANCEMENT_SUMMARY.md" className="ml-2 text-blue-600 hover:underline">
                优化总结
              </a>
              、
              <a href="/PERFORMANCE_TUNING.md" className="ml-2 text-blue-600 hover:underline">
                性能指南
              </a>
              、
              <a href="/FEATURES_ENHANCEMENT.md" className="ml-2 text-blue-600 hover:underline">
                功能指南
              </a>
            </p>
            <p className="text-gray-600 dark:text-gray-300">
              🎯 演示账户：用户名 <code className="bg-gray-200 px-2 py-1 dark:bg-gray-700">admin</code>，密码
              <code className="ml-1 bg-gray-200 px-2 py-1 dark:bg-gray-700">admin123</code>
            </p>
            <p className="text-gray-600 dark:text-gray-300">
              🚀 进入系统：
              <a href="/dashboard" className="ml-2 text-blue-600 hover:underline">
                点击这里
              </a>
            </p>
          </div>
        </section>
      </main>

      {/* 页脚 */}
      <footer className="mt-24 border-t border-white/20 bg-white/5 py-12 text-center text-gray-600 dark:text-gray-400">
        <p>Telegram 订单转发系统 © 2024 - 构建高效的订单管理流程</p>
      </footer>
    </div>
  )
}
