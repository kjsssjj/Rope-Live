'use client'

import { TrendingUp, TrendingDown, Clock, AlertCircle } from 'lucide-react'

interface StatCardProps {
  title: string
  value: string | number
  subtitle?: string
  icon: React.ReactNode
  trend?: number
  color?: 'blue' | 'green' | 'orange' | 'red' | 'purple'
}

const colorClasses = {
  blue: 'bg-blue-50 dark:bg-blue-900/20 text-blue-600 dark:text-blue-400',
  green: 'bg-green-50 dark:bg-green-900/20 text-green-600 dark:text-green-400',
  orange: 'bg-orange-50 dark:bg-orange-900/20 text-orange-600 dark:text-orange-400',
  red: 'bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400',
  purple: 'bg-purple-50 dark:bg-purple-900/20 text-purple-600 dark:text-purple-400',
}

export const StatCard = ({ title, value, subtitle, icon, trend, color = 'blue' }: StatCardProps) => {
  const isTrendingUp = trend && trend > 0
  const isTrendingDown = trend && trend < 0

  return (
    <div className="bg-white dark:bg-gray-900 rounded-lg shadow-md p-6 border border-gray-200 dark:border-gray-800 hover:shadow-lg transition-shadow">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <p className="text-sm font-medium text-gray-600 dark:text-gray-400">{title}</p>
          <div className="flex items-baseline gap-2 mt-2">
            <p className="text-3xl font-bold text-gray-900 dark:text-white">{value}</p>
            {trend !== undefined && (
              <div className={`flex items-center gap-1 text-sm font-semibold ${isTrendingUp ? 'text-green-600' : isTrendingDown ? 'text-red-600' : 'text-gray-600'}`}>
                {isTrendingUp && <TrendingUp className="w-4 h-4" />}
                {isTrendingDown && <TrendingDown className="w-4 h-4" />}
                {Math.abs(trend)}%
              </div>
            )}
          </div>
          {subtitle && <p className="text-xs text-gray-500 dark:text-gray-500 mt-1">{subtitle}</p>}
        </div>
        <div className={`p-3 rounded-lg ${colorClasses[color]}`}>
          {icon}
        </div>
      </div>
    </div>
  )
}

export const QuickActionCard = ({ title, description, icon, onClick, variant = 'primary' }: any) => {
  const variants = {
    primary: 'bg-white dark:bg-gray-900 border-gray-200 dark:border-gray-800 hover:shadow-lg hover:border-blue-300 dark:hover:border-blue-700',
    success: 'bg-white dark:bg-gray-900 border-gray-200 dark:border-gray-800 hover:shadow-lg hover:border-green-300 dark:hover:border-green-700',
    warning: 'bg-white dark:bg-gray-900 border-gray-200 dark:border-gray-800 hover:shadow-lg hover:border-orange-300 dark:hover:border-orange-700',
  }

  return (
    <button
      onClick={onClick}
      className={`w-full rounded-lg shadow p-6 border transition-all text-left ${variants[variant]}`}
    >
      <div className="flex items-start gap-4">
        <div className="text-3xl">{icon}</div>
        <div>
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white">{title}</h3>
          <p className="text-sm text-gray-600 dark:text-gray-400">{description}</p>
        </div>
      </div>
    </button>
  )
}

export const AlertCard = ({ title, description, type = 'info', action }: any) => {
  const typeClasses = {
    info: 'bg-blue-50 dark:bg-blue-900/20 border-blue-200 dark:border-blue-800 text-blue-800 dark:text-blue-200',
    warning: 'bg-orange-50 dark:bg-orange-900/20 border-orange-200 dark:border-orange-800 text-orange-800 dark:text-orange-200',
    error: 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800 text-red-800 dark:text-red-200',
    success: 'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800 text-green-800 dark:text-green-200',
  }

  const iconClasses = {
    info: 'text-blue-600 dark:text-blue-400',
    warning: 'text-orange-600 dark:text-orange-400',
    error: 'text-red-600 dark:text-red-400',
    success: 'text-green-600 dark:text-green-400',
  }

  return (
    <div className={`rounded-lg border p-4 ${typeClasses[type]}`}>
      <div className="flex items-start gap-3">
        <AlertCircle className={`w-5 h-5 mt-0.5 flex-shrink-0 ${iconClasses[type]}`} />
        <div className="flex-1">
          <h4 className="font-semibold">{title}</h4>
          <p className="text-sm mt-1">{description}</p>
        </div>
        {action && (
          <button
            onClick={action.onClick}
            className="text-sm font-semibold whitespace-nowrap hover:underline ml-2"
          >
            {action.label}
          </button>
        )}
      </div>
    </div>
  )
}

export const MetricItem = ({ label, value, unit, change }: any) => {
  const isPositive = change >= 0

  return (
    <div className="py-3 border-b border-gray-200 dark:border-gray-700 last:border-0">
      <div className="flex items-center justify-between">
        <span className="text-sm text-gray-600 dark:text-gray-400">{label}</span>
        <div className="flex items-baseline gap-2">
          <span className="text-lg font-semibold text-gray-900 dark:text-white">{value}</span>
          <span className="text-xs text-gray-500">{unit}</span>
          {change !== undefined && (
            <span className={`text-xs font-semibold ${isPositive ? 'text-green-600' : 'text-red-600'}`}>
              {isPositive ? '+' : ''}{change}%
            </span>
          )}
        </div>
      </div>
    </div>
  )
}
