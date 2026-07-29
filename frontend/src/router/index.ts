import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import { getToken } from '@/utils/token'

const staticRoutes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/auth/Login.vue'),
    meta: { title: '登录' },
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/auth/Register.vue'),
    meta: { title: '注册' },
  },
  {
    path: '/',
    name: 'Home',
    component: () => import('@/layouts/MainLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: '/dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '仪表盘', icon: 'DataBoard' },
      },
      {
        path: '/system/user',
        name: 'UserList',
        component: () => import('@/views/system/UserList.vue'),
        meta: { title: '用户管理', permission: 'system:user' },
      },
      {
        path: '/system/role',
        name: 'RoleList',
        component: () => import('@/views/system/RoleList.vue'),
        meta: { title: '角色管理', permission: 'system:role' },
      },
      {
        path: '/system/menu',
        name: 'MenuList',
        component: () => import('@/views/system/MenuList.vue'),
        meta: { title: '菜单管理', permission: 'system:menu' },
      },
      {
        path: '/dict',
        name: 'DictManage',
        component: () => import('@/views/dict/Index.vue'),
        meta: { title: '数据字典', permission: 'dict' },
      },
      {
        path: '/config',
        name: 'ConfigManage',
        component: () => import('@/views/config/Index.vue'),
        meta: { title: '系统配置', permission: 'config' },
      },
      {
        path: '/profile',
        name: 'Profile',
        component: () => import('@/views/profile/Index.vue'),
        meta: { title: '个人中心' },
      },
    ],
  },
  {
    path: '/404',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
    meta: { title: '404' },
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/404',
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes: staticRoutes,
})

router.beforeEach(async (to, _from, next) => {
  const token = getToken()

  // Allow access to login/register without token
  if (to.path === '/login' || to.path === '/register') {
    if (token) {
      next('/')
      return
    }
    next()
    return
  }

  // Redirect to login if no token
  if (!token) {
    next('/login')
    return
  }

  // Fetch user info if not loaded yet
  const { useUserStore } = await import('@/stores/user')
  const userStore = useUserStore()
  if (!userStore.userInfo) {
    try {
      await userStore.fetchUserInfo()
    } catch {
      next('/login')
      return
    }
  }

  // Check route permission
  const requiredPerm = to.meta.permission as string | undefined
  if (requiredPerm && !userStore.hasPermission(requiredPerm)) {
    next('/404')
    return
  }

  next()
})

export default router
