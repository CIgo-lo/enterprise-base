import http from './client'

export interface LoginParams {
  username: string
  password: string
}

export interface RegisterParams {
  username: string
  password: string
  real_name?: string
  email?: string
}

export function loginApi(data: LoginParams) {
  return http.post('/auth/login', data)
}

export function registerApi(data: RegisterParams) {
  return http.post('/auth/register', data)
}

export function getCurrentUserApi() {
  return http.get('/auth/me')
}

export function refreshTokenApi() {
  return http.get('/auth/refresh')
}

export function logoutApi() {
  return http.post('/auth/logout')
}

export function changePasswordApi(data: { old_password: string; new_password: string }) {
  return http.put('/auth/password', data)
}
