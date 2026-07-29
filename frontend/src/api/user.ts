import http from './client'

export interface UserQueryParams {
  keyword?: string
  status?: string
  page?: number
  page_size?: number
}

export interface UserFormData {
  username: string
  password?: string
  real_name?: string
  email?: string
  phone?: string
  dept_id?: number | null
  status?: string
}

export function getUsers(params: UserQueryParams) {
  return http.get('/users', { params })
}

export function createUser(data: UserFormData) {
  return http.post('/users', data)
}

export function updateUser(id: number, data: Partial<UserFormData>) {
  return http.put(`/users/${id}`, data)
}

export function deleteUser(id: number) {
  return http.delete(`/users/${id}`)
}

export function updateUserStatus(id: number, status: string) {
  return http.put(`/users/${id}/status`, null, { params: { status_val: status } })
}

export function assignUserRoles(id: number, roleIds: number[]) {
  return http.put(`/users/${id}/roles`, { role_ids: roleIds })
}
