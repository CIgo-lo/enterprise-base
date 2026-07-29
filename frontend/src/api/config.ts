import http from './client'

export interface ConfigQueryParams {
  group?: string
}

export interface ConfigRecord {
  id: number
  config_key: string
  config_name: string
  config_group: string
  config_value: string
  dict_type_code: string | null
  sort_order: number
}

export interface ConfigUpdateData {
  value: string
}

export function getConfigs(params?: ConfigQueryParams) {
  return http.get('/configs', { params })
}

export function getConfigByKey(key: string) {
  return http.get(`/configs/${key}`)
}

export function updateConfig(key: string, data: ConfigUpdateData) {
  return http.put(`/configs/${key}`, data)
}
