<template>
  <div class="user-list">
    <!-- Search Bar -->
    <el-card class="search-card" shadow="never">
      <el-form :inline="true" :model="searchForm" size="default">
        <el-form-item label="关键词">
          <el-input
            v-model="searchForm.keyword"
            placeholder="用户名 / 姓名 / 邮箱"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable style="width: 140px;">
            <el-option
              v-for="item in statusOptions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- Toolbar and Table -->
    <el-card class="table-card" shadow="never">
      <div class="toolbar">
        <el-button type="primary" v-permission="['user:create']" :icon="Plus" @click="handleCreate">
          新增用户
        </el-button>
      </div>

      <el-table :data="tableData" v-loading="loading" stripe border style="width: 100%;">
        <el-table-column prop="username" label="用户名" min-width="120" show-overflow-tooltip />
        <el-table-column prop="real_name" label="姓名" min-width="100" show-overflow-tooltip />
        <el-table-column prop="email" label="邮箱" min-width="180" show-overflow-tooltip />
        <el-table-column prop="phone" label="手机" min-width="130" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)" size="small" disable-transitions>
              {{ statusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="角色" min-width="160">
          <template #default="{ row }">
            <template v-if="row.roles && row.roles.length > 0">
              <el-tag
                v-for="role in row.roles"
                :key="role.id"
                size="small"
                type="info"
                class="role-tag"
                disable-transitions
              >
                {{ role.name }}
              </el-tag>
            </template>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="170" show-overflow-tooltip />
        <el-table-column label="操作" width="320" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" v-permission="['user:edit']" @click="handleEdit(row)">
              编辑
            </el-button>
            <el-button
              link
              type="primary"
              v-permission="['user:assign-role']"
              @click="handleAssignRoles(row)"
            >
              分配角色
            </el-button>
            <el-button
              link
              :type="row.status === 'active' ? 'warning' : 'success'"
              v-permission="['user:edit']"
              @click="handleToggleStatus(row)"
            >
              {{ row.status === 'active' ? '停用' : '启用' }}
            </el-button>
            <el-button link type="danger" v-permission="['user:delete']" @click="handleDelete(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          size="default"
          background
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>

    <!-- Create / Edit Dialog -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="560px"
      :close-on-click-modal="false"
      @closed="handleDialogClosed"
    >
      <el-form ref="formRef" :model="formData" :rules="formRules" label-width="90px">
        <el-form-item label="用户名" prop="username">
          <el-input
            v-model="formData.username"
            placeholder="请输入用户名"
            maxlength="50"
            show-word-limit
          />
        </el-form-item>
        <el-form-item v-if="isCreating" label="密码" prop="password">
          <el-input
            v-model="formData.password"
            type="password"
            placeholder="请输入密码"
            show-password
            maxlength="50"
          />
        </el-form-item>
        <el-form-item label="姓名" prop="real_name">
          <el-input v-model="formData.real_name" placeholder="请输入姓名" maxlength="50" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="formData.email" placeholder="请输入邮箱" maxlength="100" />
        </el-form-item>
        <el-form-item label="手机" prop="phone">
          <el-input v-model="formData.phone" placeholder="请输入手机号" maxlength="20" />
        </el-form-item>
        <el-form-item label="部门" prop="dept_id">
          <el-input-number
            v-model="formData.dept_id"
            :min="1"
            placeholder="请输入部门ID"
            controls-position="right"
            style="width: 100%;"
          />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="formData.status">
            <el-radio value="active">启用</el-radio>
            <el-radio value="inactive">停用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- Assign Roles Dialog -->
    <el-dialog
      v-model="roleDialogVisible"
      title="分配角色"
      width="520px"
      :close-on-click-modal="false"
      @closed="handleRoleDialogClosed"
    >
      <div v-loading="roleLoading">
        <template v-if="allRoles.length > 0">
          <el-checkbox-group v-model="selectedRoleIds" class="role-checkbox-group">
            <el-checkbox
              v-for="role in allRoles"
              :key="role.id"
              :label="role.id"
              :value="role.id"
              class="role-checkbox-item"
            >
              <span class="role-name">{{ role.name }}</span>
              <span v-if="role.code" class="role-code">{{ role.code }}</span>
            </el-checkbox>
          </el-checkbox-group>
        </template>
        <el-empty v-else description="暂无角色数据" :image-size="80" />
      </div>
      <template #footer>
        <el-button @click="roleDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="roleSubmitLoading" @click="handleRoleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus } from '@element-plus/icons-vue'
import type { FormInstance, FormRules } from 'element-plus'
import {
  getUsers,
  createUser,
  updateUser,
  deleteUser,
  updateUserStatus,
  assignUserRoles,
} from '@/api/user'
import type { UserQueryParams, UserFormData } from '@/api/user'
import http from '@/api/client'

// ---------- Types ----------
interface RoleItem {
  id: number
  name: string
  code: string
}

interface UserRecord {
  id: number
  username: string
  real_name: string
  email: string
  phone: string
  dept_id: number | null
  status: string
  roles: RoleItem[]
  created_at: string
}

interface DictItem {
  label: string
  value: string
}

// ---------- Search ----------
const searchForm = reactive<UserQueryParams>({
  keyword: '',
  status: '',
})

const statusOptions = ref<DictItem[]>([])

async function fetchStatusDict() {
  try {
    const res: any = await http.get('/dict/items', { params: { code: 'user_status' } })
    if (res.code === 200 && res.data) {
      statusOptions.value = res.data
    }
  } catch {
    // Fallback to defaults if dict endpoint is unavailable
    statusOptions.value = [
      { label: '启用', value: 'active' },
      { label: '停用', value: 'inactive' },
    ]
  }
}

function statusTagType(status: string): 'success' | 'danger' | 'info' {
  if (status === 'active') return 'success'
  if (status === 'inactive') return 'danger'
  return 'info'
}

function statusLabel(status: string): string {
  const found = statusOptions.value.find((item) => item.value === status)
  return found ? found.label : status
}

function handleSearch() {
  pagination.page = 1
  fetchData()
}

function handleReset() {
  searchForm.keyword = ''
  searchForm.status = ''
  pagination.page = 1
  fetchData()
}

// ---------- Table ----------
const tableData = ref<UserRecord[]>([])
const loading = ref(false)

const pagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0,
})

async function fetchData() {
  loading.value = true
  try {
    const params: UserQueryParams = {
      page: pagination.page,
      pageSize: pagination.pageSize,
    }
    if (searchForm.keyword) params.keyword = searchForm.keyword
    if (searchForm.status) params.status = searchForm.status

    const res: any = await getUsers(params)
    if (res.code === 200) {
      tableData.value = res.data?.records ?? res.data ?? []
      pagination.total = res.data?.total ?? 0
    } else {
      ElMessage.error(res.message || '获取用户列表失败')
    }
  } catch {
    ElMessage.error('获取用户列表失败')
  } finally {
    loading.value = false
  }
}

// ---------- Create / Edit Dialog ----------
const dialogVisible = ref(false)
const dialogTitle = ref('新增用户')
const isCreating = ref(true)
const submitLoading = ref(false)
const editingId = ref<number | null>(null)
const formRef = ref<FormInstance>()

const initialFormData = (): UserFormData => ({
  username: '',
  password: '',
  real_name: '',
  email: '',
  phone: '',
  dept_id: null,
  status: 'active',
})

const formData = reactive<UserFormData>(initialFormData())

const formRules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 2, max: 50, message: '用户名长度在 2 到 50 个字符', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 50, message: '密码长度在 6 到 50 个字符', trigger: 'blur' },
  ],
  real_name: [
    { required: true, message: '请输入姓名', trigger: 'blur' },
  ],
  email: [
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' },
  ],
}

function handleCreate() {
  isCreating.value = true
  dialogTitle.value = '新增用户'
  editingId.value = null
  resetFormData()
  dialogVisible.value = true
}

function handleEdit(row: UserRecord) {
  isCreating.value = false
  dialogTitle.value = '编辑用户'
  editingId.value = row.id
  formData.username = row.username
  formData.password = ''
  formData.real_name = row.real_name || ''
  formData.email = row.email || ''
  formData.phone = row.phone || ''
  formData.dept_id = row.dept_id
  formData.status = row.status
  dialogVisible.value = true
}

function resetFormData() {
  Object.assign(formData, initialFormData())
}

function handleDialogClosed() {
  resetFormData()
  formRef.value?.resetFields()
}

async function handleSubmit() {
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitLoading.value = true
  try {
    const payload: UserFormData = {
      username: formData.username,
      real_name: formData.real_name,
      email: formData.email,
      phone: formData.phone,
      dept_id: formData.dept_id,
      status: formData.status,
    }
    if (isCreating.value) {
      payload.password = formData.password
    }

    const res: any = isCreating.value
      ? await createUser(payload)
      : await updateUser(editingId.value!, payload)

    if (res.code === 200) {
      ElMessage.success(isCreating.value ? '新增用户成功' : '编辑用户成功')
      dialogVisible.value = false
      fetchData()
    } else {
      ElMessage.error(res.message || '操作失败')
    }
  } catch {
    ElMessage.error('操作失败')
  } finally {
    submitLoading.value = false
  }
}

// ---------- Delete ----------
function handleDelete(row: UserRecord) {
  ElMessageBox.confirm(`确认删除用户「${row.username}」？删除后不可恢复。`, '删除确认', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  })
    .then(async () => {
      try {
        const res: any = await deleteUser(row.id)
        if (res.code === 200) {
          ElMessage.success('删除用户成功')
          fetchData()
        } else {
          ElMessage.error(res.message || '删除失败')
        }
      } catch {
        ElMessage.error('删除失败')
      }
    })
    .catch(() => {
      // User cancelled
    })
}

// ---------- Toggle Status ----------
async function handleToggleStatus(row: UserRecord) {
  const newStatus = row.status === 'active' ? 'inactive' : 'active'
  const actionLabel = newStatus === 'active' ? '启用' : '停用'

  try {
    await ElMessageBox.confirm(
      `确认${actionLabel}用户「${row.username}」？`,
      '操作确认',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
  } catch {
    return
  }

  try {
    const res: any = await updateUserStatus(row.id, newStatus)
    if (res.code === 200) {
      ElMessage.success(`${actionLabel}成功`)
      fetchData()
    } else {
      ElMessage.error(res.message || `${actionLabel}失败`)
    }
  } catch {
    ElMessage.error(`${actionLabel}失败`)
  }
}

// ---------- Assign Roles Dialog ----------
const roleDialogVisible = ref(false)
const roleLoading = ref(false)
const roleSubmitLoading = ref(false)
const assignRoleUser = ref<UserRecord | null>(null)
const allRoles = ref<RoleItem[]>([])
const selectedRoleIds = ref<number[]>([])

async function fetchAllRoles() {
  roleLoading.value = true
  try {
    const res: any = await http.get('/roles')
    if (res.code === 200) {
      allRoles.value = res.data?.records ?? res.data ?? []
    }
  } catch {
    ElMessage.error('获取角色列表失败')
  } finally {
    roleLoading.value = false
  }
}

function handleAssignRoles(row: UserRecord) {
  assignRoleUser.value = row
  selectedRoleIds.value = (row.roles || []).map((r: RoleItem) => r.id)
  roleDialogVisible.value = true
  fetchAllRoles()
}

function handleRoleDialogClosed() {
  assignRoleUser.value = null
  selectedRoleIds.value = []
}

async function handleRoleSubmit() {
  if (!assignRoleUser.value) return

  roleSubmitLoading.value = true
  try {
    const res: any = await assignUserRoles(assignRoleUser.value.id, selectedRoleIds.value)
    if (res.code === 200) {
      ElMessage.success('角色分配成功')
      roleDialogVisible.value = false
      fetchData()
    } else {
      ElMessage.error(res.message || '角色分配失败')
    }
  } catch {
    ElMessage.error('角色分配失败')
  } finally {
    roleSubmitLoading.value = false
  }
}

// ---------- Lifecycle ----------
onMounted(() => {
  fetchStatusDict()
  fetchData()
})
</script>

<style scoped lang="scss">
.user-list {
  padding: 16px;

  .search-card {
    margin-bottom: 16px;
  }

  .table-card {
    .toolbar {
      margin-bottom: 16px;
    }

    .role-tag {
      margin-right: 4px;
      margin-bottom: 2px;
    }

    .text-muted {
      color: #909399;
    }

    .pagination-wrapper {
      display: flex;
      justify-content: flex-end;
      margin-top: 16px;
    }
  }

  .role-checkbox-group {
    display: flex;
    flex-direction: column;
    gap: 12px;

    .role-checkbox-item {
      margin-right: 0;
      padding: 8px 12px;
      border: 1px solid #e4e7ed;
      border-radius: 4px;
      transition: border-color 0.2s;

      &:hover {
        border-color: #409eff;
      }
    }

    .role-name {
      font-weight: 500;
      margin-right: 8px;
    }

    .role-code {
      font-size: 12px;
      color: #909399;
    }
  }
}
</style>
