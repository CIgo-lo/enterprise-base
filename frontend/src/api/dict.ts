import http from './client'

export interface DictTypeQueryParams {
  keyword?: string
  status?: string
  page?: number
  page_size?: number
}

export interface DictTypeFormData {
  code: string
  name: string
  description?: string
  status?: string
}

export interface DictItemQueryParams {
  page?: number
  page_size?: number
  dict_type_id?: number
}

export interface DictItemFormData {
  dict_type_id?: number
  label: string
  value: string
  css_class?: string
  is_default?: boolean
  sort?: number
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
  return http.get('/dict/data', { params: { ...params, dict_type_id: typeId } })
}

export function createDictItem(typeId: number, data: DictItemFormData) {
  return http.post('/dict/data', { ...data, dict_type_id: typeId })
}

export function updateDictItem(id: number, data: Partial<DictItemFormData>) {
  return http.put(`/dict/data/${id}`, data)
}

export function deleteDictItem(id: number) {
  return http.delete(`/dict/data/${id}`)
}
