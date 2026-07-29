import http from './client'

export interface PermissionFormData {
  name: string
  code: string
  type: 'menu' | 'button'
  parent_id: number | null
  path?: string
  component?: string
  icon?: string
  sort?: number
  visible?: boolean
  enable?: boolean
}

export function getPermissionTree() {
  return http.get('/permissions')
}

export function createPermission(data: PermissionFormData) {
  return http.post('/permissions', data)
}

export function updatePermission(id: number, data: Partial<PermissionFormData>) {
  return http.put(`/permissions/${id}`, data)
}

export function deletePermission(id: number) {
  return http.delete(`/permissions/${id}`)
}

export function updatePermissionSort(id: number, sortOrder: number) {
  return http.put(`/permissions/${id}/sort`, null, { params: { sort: sortOrder } })
}
