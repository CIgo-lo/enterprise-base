import http from './client'

export interface DictTypeQueryParams {
  keyword?: string
  status?: string
  page?: number
  pageSize?: number
}

export interface DictTypeFormData {
  code: string
  name: string
  description?: string
  status?: string
}

export interface DictItemQueryParams {
  page?: number
  pageSize?: number
}

export interface DictItemFormData {
  label: string
  value: string
  css_class?: string
  is_default?: boolean
  sort_order?: number
}

export function getDictTypes(params: DictTypeQueryParams) {
  return http.get('/dict/types', { params })
}

export function createDictType(data: DictTypeFormData) {
  return http.post('/dict/types', data)
}

export function updateDictType(id: number, data: Partial<DictTypeFormData>) {
  return http.put(`/dict/types/${id}`, data)
}

export function deleteDictType(id: number) {
  return http.delete(`/dict/types/${id}`)
}

export function getDictItems(typeId: number, params: DictItemQueryParams) {
  return http.get(`/dict/types/${typeId}/items`, { params })
}

export function createDictItem(typeId: number, data: DictItemFormData) {
  return http.post(`/dict/types/${typeId}/items`, data)
}

export function updateDictItem(id: number, data: Partial<DictItemFormData>) {
  return http.put(`/dict/items/${id}`, data)
}

export function deleteDictItem(id: number) {
  return http.delete(`/dict/items/${id}`)
}
