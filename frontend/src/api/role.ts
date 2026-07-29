import http from './client'

export interface RoleQueryParams {
  keyword?: string
  page?: number
  pageSize?: number
}

export interface RoleFormData {
  name: string
  code: string
  description?: string
  status?: string
  sort_order?: number
}

export function getRoles(params: RoleQueryParams) {
  return http.get('/roles', { params })
}

export function getRoleDetail(id: number) {
  return http.get(`/roles/${id}`)
}

export function createRole(data: RoleFormData) {
  return http.post('/roles', data)
}

export function updateRole(id: number, data: Partial<RoleFormData>) {
  return http.put(`/roles/${id}`, data)
}

export function deleteRole(id: number) {
  return http.delete(`/roles/${id}`)
}

export function assignPermissions(id: number, permissionIds: number[]) {
  return http.put(`/roles/${id}/permissions`, { permission_ids: permissionIds })
}
