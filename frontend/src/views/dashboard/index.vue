<template>
  <div class="dashboard">
    <div class="welcome-section">
      <h2 class="welcome-title">欢迎使用 企业基础平台</h2>
      <p class="welcome-greeting">
        你好，{{ userStore.userInfo?.real_name || userStore.userInfo?.username || '用户' }}
      </p>
    </div>

    <el-row :gutter="20" class="stats-row">
      <el-col :span="8">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon users">
              <el-icon :size="36"><User /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.userCount }}</div>
              <div class="stat-label">用户总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon roles">
              <el-icon :size="36"><UserFilled /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.roleCount }}</div>
              <div class="stat-label">角色总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon menus">
              <el-icon :size="36"><Menu /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.menuCount }}</div>
              <div class="stat-label">菜单/权限数</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="info-row">
      <el-col :span="12">
        <el-card shadow="hover" class="info-card">
          <template #header>
            <span class="card-title">快捷操作</span>
          </template>
          <div class="quick-actions">
            <el-button type="primary" plain @click="$router.push('/system/user')">
              <el-icon><User /></el-icon>
              用户管理
            </el-button>
            <el-button type="success" plain @click="$router.push('/system/role')">
              <el-icon><UserFilled /></el-icon>
              角色管理
            </el-button>
            <el-button type="warning" plain @click="$router.push('/system/menu')">
              <el-icon><Menu /></el-icon>
              菜单管理
            </el-button>
            <el-button type="info" plain @click="$router.push('/dict')">
              <el-icon><Notebook /></el-icon>
              数据字典
            </el-button>
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover" class="info-card">
          <template #header>
            <span class="card-title">账号信息</span>
          </template>
          <div class="account-info">
            <el-descriptions :column="1" border>
              <el-descriptions-item label="用户名">{{ userStore.userInfo?.username }}</el-descriptions-item>
              <el-descriptions-item label="姓名">{{ userStore.userInfo?.real_name || '-' }}</el-descriptions-item>
              <el-descriptions-item label="邮箱">{{ userStore.userInfo?.email || '-' }}</el-descriptions-item>
              <el-descriptions-item label="手机号">{{ userStore.userInfo?.phone || '-' }}</el-descriptions-item>
              <el-descriptions-item label="角色">
                <el-tag
                  v-for="role in userStore.userInfo?.roles || []"
                  :key="role.id"
                  size="small"
                  style="margin-right: 4px"
                >
                  {{ role.name }}
                </el-tag>
                <span v-if="!userStore.userInfo?.roles?.length">-</span>
              </el-descriptions-item>
            </el-descriptions>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { reactive, onMounted } from 'vue'
import { User, UserFilled, Menu, Notebook } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { getUsers } from '@/api/user'
import { getRoles } from '@/api/role'
import { getPermissionTree } from '@/api/permission'

const userStore = useUserStore()

const stats = reactive({
  userCount: 0,
  roleCount: 0,
  menuCount: 0,
})

function countTreeItems(tree: any[]): number {
  let count = 0
  for (const node of tree) {
    count += 1
    if (node.children && node.children.length > 0) {
      count += countTreeItems(node.children)
    }
  }
  return count
}

onMounted(async () => {
  try {
    const [usersRes, rolesRes, permsRes] = await Promise.all([
      getUsers({ pageSize: 1 }),
      getRoles({ pageSize: 1 }),
      getPermissionTree(),
    ])
    if (usersRes.data?.code === 200 && usersRes.data?.data) {
      stats.userCount = usersRes.data.data.total || 0
    }
    if (rolesRes.data?.code === 200 && rolesRes.data?.data) {
      stats.roleCount = rolesRes.data.data.total || 0
    }
    if (permsRes.data?.code === 200 && permsRes.data?.data) {
      const treeData = Array.isArray(permsRes.data.data) ? permsRes.data.data : []
      stats.menuCount = countTreeItems(treeData)
    }
  } catch {
    // silently ignore fetch errors on dashboard
  }
})
</script>

<style scoped lang="scss">
.dashboard {
  padding: 24px;
}

.welcome-section {
  margin-bottom: 24px;

  .welcome-title {
    font-size: 24px;
    font-weight: 600;
    color: #303133;
    margin: 0 0 8px 0;
  }

  .welcome-greeting {
    font-size: 15px;
    color: #606266;
    margin: 0;
  }
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  .stat-content {
    display: flex;
    align-items: center;
    gap: 20px;
    padding: 8px 0;
  }

  .stat-icon {
    width: 64px;
    height: 64px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;

    &.users {
      background: #ecf5ff;
      color: #409eff;
    }

    &.roles {
      background: #f0f9eb;
      color: #67c23a;
    }

    &.menus {
      background: #fdf6ec;
      color: #e6a23c;
    }
  }

  .stat-info {
    flex: 1;
  }

  .stat-value {
    font-size: 32px;
    font-weight: 700;
    color: #303133;
    line-height: 1.2;
  }

  .stat-label {
    font-size: 14px;
    color: #909399;
    margin-top: 4px;
  }
}

.info-row {
  margin-bottom: 20px;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.quick-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.account-info {
  :deep(.el-descriptions__label) {
    width: 80px;
  }
}
</style>
