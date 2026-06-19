import axios, { AxiosInstance, AxiosError } from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface ApiResponse<T = any> {
  success?: boolean
  data?: T
  message?: string
  error_code?: string
  detail?: string
}

interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

class ApiClient {
  private client: AxiosInstance
  private tokenKey = 'access_token'
  private refreshTokenKey = 'refresh_token'

  constructor() {
    this.client = axios.create({
      baseURL: API_URL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // 请求拦截器
    this.client.interceptors.request.use((config) => {
      const token = this.getToken()
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    })

    // 响应拦截器
    this.client.interceptors.response.use(
      (response) => response,
      async (error: AxiosError) => {
        const originalRequest = error.config as any

        // 如果是 401 且不是刷新令牌请求，尝试刷新令牌
        if (error.response?.status === 401 && !originalRequest._retry) {
          originalRequest._retry = true

          try {
            const refreshToken = this.getRefreshToken()
            if (refreshToken) {
              const response = await this.client.post('/api/auth/refresh', {
                refresh_token: refreshToken,
              })
              const { access_token } = response.data
              this.setToken(access_token)
              originalRequest.headers.Authorization = `Bearer ${access_token}`
              return this.client(originalRequest)
            }
          } catch (refreshError) {
            this.clearTokens()
            window.location.href = '/login'
          }
        }

        return Promise.reject(error)
      }
    )
  }

  // Token 管理
  setToken(token: string, refreshToken?: string) {
    localStorage.setItem(this.tokenKey, token)
    if (refreshToken) {
      localStorage.setItem(this.refreshTokenKey, refreshToken)
    }
  }

  getToken(): string | null {
    return typeof window !== 'undefined' ? localStorage.getItem(this.tokenKey) : null
  }

  getRefreshToken(): string | null {
    return typeof window !== 'undefined' ? localStorage.getItem(this.refreshTokenKey) : null
  }

  clearTokens() {
    if (typeof window !== 'undefined') {
      localStorage.removeItem(this.tokenKey)
      localStorage.removeItem(this.refreshTokenKey)
    }
  }

  // 认证
  async login(username: string, password: string) {
    const response = await this.client.post('/api/auth/login', {
      username,
      password,
    })
    const { access_token, refresh_token } = response.data
    this.setToken(access_token, refresh_token)
    return response.data
  }

  async getCurrentUser() {
    const response = await this.client.get('/api/auth/me')
    return response.data
  }

  async changePassword(oldPassword: string, newPassword: string) {
    const response = await this.client.post('/api/auth/change-password', {
      old_password: oldPassword,
      new_password: newPassword,
    })
    return response.data
  }

  // 订单
  async getOrders(params: {
    keyword?: string
    status?: string
    source_group?: number
    start_date?: string
    end_date?: string
    page?: number
    page_size?: number
  }): Promise<PaginatedResponse<any>> {
    const response = await this.client.get('/api/orders', { params })
    return response.data
  }

  async getOrder(orderId: string) {
    const response = await this.client.get(`/api/orders/${orderId}`)
    return response.data
  }

  async getOrderLogs(orderId: string) {
    const response = await this.client.get(`/api/orders/${orderId}/logs`)
    return response.data
  }

  async getOrderStats() {
    const response = await this.client.get('/api/orders/stats/overview')
    return response.data
  }

  async deleteOrder(orderId: string) {
    const response = await this.client.delete(`/api/orders/${orderId}`)
    return response.data
  }

  // 用户
  async getUsers(params: {
    keyword?: string
    is_active?: boolean
    page?: number
    page_size?: number
  }): Promise<PaginatedResponse<any>> {
    const response = await this.client.get('/api/users', { params })
    return response.data
  }

  async getUser(userId: number) {
    const response = await this.client.get(`/api/users/${userId}`)
    return response.data
  }

  async createUser(data: {
    username: string
    email?: string
    password: string
    role_ids?: number[]
  }) {
    const response = await this.client.post('/api/users', data)
    return response.data
  }

  async updateUser(userId: number, data: any) {
    const response = await this.client.put(`/api/users/${userId}`, data)
    return response.data
  }

  async deleteUser(userId: number) {
    const response = await this.client.delete(`/api/users/${userId}`)
    return response.data
  }

  // 群组
  async getGroups(params: {
    is_enabled?: boolean
    page?: number
    page_size?: number
  }): Promise<PaginatedResponse<any>> {
    const response = await this.client.get('/api/groups', { params })
    return response.data
  }

  async getGroup(groupId: number) {
    const response = await this.client.get(`/api/groups/${groupId}`)
    return response.data
  }

  async createGroup(data: {
    source_group: number
    target_group: number
    description?: string
  }) {
    const response = await this.client.post('/api/groups', data)
    return response.data
  }

  async updateGroup(groupId: number, data: any) {
    const response = await this.client.put(`/api/groups/${groupId}`, data)
    return response.data
  }

  async deleteGroup(groupId: number) {
    const response = await this.client.delete(`/api/groups/${groupId}`)
    return response.data
  }

  async toggleGroup(groupId: number) {
    const response = await this.client.post(`/api/groups/${groupId}/toggle`)
    return response.data
  }

  // 健康检查
  async healthCheck() {
    const response = await this.client.get('/health')
    return response.data
  }
}

export const apiClient = new ApiClient()
