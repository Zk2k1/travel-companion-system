import http from './http'

export interface HealthData {
  app_name: string
  env: string
  database: {
    connected: boolean
    detail: string
  }
  deepseek: {
    configured: boolean
    model: string
  }
}

export interface ApiResponse<T> {
  code: number
  message: string
  data: T
}

export function fetchHealth(): Promise<ApiResponse<HealthData>> {
  return http.get('/health')
}
