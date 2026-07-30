import type { App, DirectiveBinding } from 'vue'
import { useUserStore } from '@/stores/user'

function hasPermission(el: HTMLElement, binding: DirectiveBinding<string | string[]>, arg?: string) {
  // 延迟执行等待 store 初始化
  setTimeout(() => {
    const store = useUserStore()
    const perms = Array.isArray(binding.value) ? binding.value : [binding.value]
    const hasPerm = store.hasAnyPermission(perms)

    if (arg === 'enable') {
      // v-permission:enable — 控制是否可用（disabled 属性）
      if (!hasPerm) {
        el.setAttribute('disabled', 'disabled')
        el.classList.add('is-disabled')
      }
    } else {
      // v-permission（默认）— 控制可见性
      if (!hasPerm && el.parentNode) {
        el.parentNode.removeChild(el)
      }
    }
  }, 0)
}

export function setupPermissionDirective(app: App) {
  app.directive('permission', {
    mounted(el: HTMLElement, binding: DirectiveBinding<string | string[]>) {
      hasPermission(el, binding, binding.arg)
    },
    updated(el: HTMLElement, binding: DirectiveBinding<string | string[]>) {
      hasPermission(el, binding, binding.arg)
    },
  })
}
