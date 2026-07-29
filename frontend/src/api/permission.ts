import http from './client'

export function getPermissionTree() {
  return http.get('/permissions')
}
