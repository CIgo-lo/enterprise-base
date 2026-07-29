import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { loginApi, getCurrentUserApi, logoutApi } from '@/api/auth'
import { getToken, setTokens, removeTokens } from '@/utils/token'
import router from '@/router'

export interface UserInfo {
  id: number
  username: string
  real_name: string
  email: string
  phone: string
  avatar: string
  dept_id: number | null
  status: string
  roles: { id: number; name: string; code: string }[]
}

export const useUserStore = defineStore('user', () => {
  const token = ref<string | null>(getToken())
  const userInfo = ref<UserInfo | null>(null)
  const permissions = ref<string[]>([])
  const menus = ref<any[]>([])

  const isLoggedIn = computed(() => !!token.value)

  async function login(username: string, password: string) {
    const res: any = await loginApi({ username, password })
    if (res.code === 200) {
      setTokens(res.data.access_token, res.data.refresh_token)
      token.value = res.data.access_token
      await fetchUserInfo()
    }
    return res
  }

  async function fetchUserInfo() {
    const res: any = await getCurrentUserApi()
    if (res.code === 200) {
      userInfo.value = res.data
      permissions.value = res.data.permissions || []
      menus.value = buildMenuTree(res.data.permissions || [])
    }
  }

  interface MenuItem {
    name: string
    path: string
    icon: string
    code: string
    children?: MenuItem[]
  }

  function buildMenuTree(perms: string[]): any[] {
    // Hardcoded menu structure matching seed data permission tree
    const menuItems: MenuItem[] = [
      {
        name: '系统管理',
        path: '/system',
        icon: 'Setting',
        code: 'system',
        children: [
          { name: '用户管理', path: '/system/user', icon: 'User', code: 'system:user' },
          { name: '角色管理', path: '/system/role', icon: 'UserFilled', code: 'system:role' },
          { name: '菜单管理', path: '/system/menu', icon: 'Menu', code: 'system:menu' },
        ],
      },
      { name: '数据字典', path: '/dict', icon: 'Notebook', code: 'dict' },
      { name: '系统配置', path: '/config', icon: 'Tools', code: 'config' },
    ]

    // Filter menu items based on user permissions
    return menuItems
      .filter((item) => perms.includes(item.code))
      .map((item) => {
        if (item.children) {
          return {
            ...item,
            children: item.children.filter((child) => perms.includes(child.code)),
          }
        }
        return item
      })
  }

  function hasPermission(perm: string): boolean {
    return permissions.value.includes(perm)
  }

  function hasAnyPermission(perms: string[]): boolean {
    return perms.some((p) => permissions.value.includes(p))
  }

  async function logout() {
    try {
      await logoutApi()
    } catch {
      // ignore errors during logout
    }
    removeTokens()
    token.value = null
    userInfo.value = null
    permissions.value = []
    menus.value = []
    router.push('/login')
  }

  return {
    token,
    userInfo,
    permissions,
    menus,
    isLoggedIn,
    login,
    fetchUserInfo,
    logout,
    hasPermission,
    hasAnyPermission,
  }
})
