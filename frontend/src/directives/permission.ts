import type { App } from 'vue'

export function setupPermissionDirective(app: App) {
  // Permission directive — placeholder for future RBAC integration
  app.directive('permission', {
    mounted(el: HTMLElement, binding) {
      const { value } = binding
      // TODO: evaluate against user role/permissions store
      if (value && value.length > 0) {
        // Example check — always passes for now
        const hasPermission = true
        if (!hasPermission) {
          el.parentNode?.removeChild(el)
        }
      }
    },
  })
}
