<template>
  <div class="role-list">
    <!-- Search Bar -->
    <el-card class="search-card" shadow="never">
      <el-form :inline="true" :model="searchForm" size="default">
        <el-form-item label="关键词">
          <el-input
            v-model="searchForm.keyword"
            placeholder="角色名称 / 编码"
            clearable
            @keyup.enter="handleSearch"
          />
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
        <el-button type="primary" v-permission="['role:create']" :icon="Plus" @click="handleCreate">
          新增角色
        </el-button>
      </div>

      <el-table :data="tableData" v-loading="loading" stripe border style="width: 100%;">
        <el-table-column prop="name" label="角色名称" min-width="140" show-overflow-tooltip />
        <el-table-column prop="code" label="角色编码" min-width="140" show-overflow-tooltip />
        <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)" size="small" disable-transitions>
              {{ statusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="sort_order" label="排序" width="80" align="center" />
        <el-table-column prop="created_at" label="创建时间" width="170" show-overflow-tooltip />
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" v-permission="['role:edit']" @click="handleEdit(row)">
              编辑
            </el-button>
            <el-button
              link
              type="primary"
              v-permission="['role:assign-permission']"
              @click="handleAssignPermissions(row)"
            >
              分配权限
            </el-button>
            <el-button link type="danger" v-permission="['role:delete']" @click="handleDelete(row)">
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
        <el-form-item label="角色名称" prop="name">
          <el-input
            v-model="formData.name"
            placeholder="请输入角色名称"
            maxlength="50"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="角色编码" prop="code">
          <el-input
            v-model="formData.code"
            placeholder="请输入角色编码（唯一）"
            maxlength="50"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="3"
            placeholder="请输入角色描述"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="formData.status">
            <el-radio value="active">启用</el-radio>
            <el-radio value="inactive">停用</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="排序" prop="sort_order">
          <el-input-number
            v-model="formData.sort_order"
            :min="0"
            :max="9999"
            placeholder="排序号"
            controls-position="right"
            style="width: 100%;"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- Permission Assignment Dialog -->
    <el-dialog
      v-model="permDialogVisible"
      title="分配权限"
      width="640px"
      :close-on-click-modal="false"
      @closed="handlePermDialogClosed"
    >
      <div v-loading="permLoading">
        <template v-if="permissionTree.length > 0">
          <el-tree
            ref="treeRef"
            :data="permissionTree"
            show-checkbox
            node-key="id"
            default-expand-all
            :props="treeProps"
            :default-checked-keys="checkedPermissionIds"
            highlight-current
          />
        </template>
        <el-empty v-else description="暂无权限数据" :image-size="80" />
      </div>
      <template #footer>
        <el-button @click="permDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="permSubmitLoading" @click="handlePermSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus } from '@element-plus/icons-vue'
import type { FormInstance, FormRules } from 'element-plus'
import type { ElTree } from 'element-plus'
import {
  getRoles,
  getRoleDetail,
  createRole,
  updateRole,
  deleteRole,
  assignPermissions,
} from '@/api/role'
import type { RoleQueryParams, RoleFormData } from '@/api/role'
import { getPermissionTree } from '@/api/permission'

// ---------- Types ----------
interface PermissionNode {
  id: number
  name: string
  code: string
  type: string
  parent_id: number | null
  children?: PermissionNode[]
}

interface RoleRecord {
  id: number
  name: string
  code: string
  description: string
  status: string
  sort_order: number
  permission_ids?: number[]
  created_at: string
}

// ---------- Search ----------
const searchForm = reactive<RoleQueryParams>({
  keyword: '',
})

function handleSearch() {
  pagination.page = 1
  fetchData()
}

function handleReset() {
  searchForm.keyword = ''
  pagination.page = 1
  fetchData()
}

// ---------- Status helpers ----------
function statusTagType(status: string): 'success' | 'danger' | 'info' {
  if (status === 'active') return 'success'
  if (status === 'inactive') return 'danger'
  return 'info'
}

function statusLabel(status: string): string {
  if (status === 'active') return '启用'
  if (status === 'inactive') return '停用'
  return status
}

// ---------- Table ----------
const tableData = ref<RoleRecord[]>([])
const loading = ref(false)

const pagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0,
})

async function fetchData() {
  loading.value = true
  try {
    const params: RoleQueryParams = {
      page: pagination.page,
      pageSize: pagination.pageSize,
    }
    if (searchForm.keyword) params.keyword = searchForm.keyword

    const res: any = await getRoles(params)
    if (res.code === 200) {
      tableData.value = res.data?.records ?? res.data ?? []
      pagination.total = res.data?.total ?? 0
    } else {
      ElMessage.error(res.message || '获取角色列表失败')
    }
  } catch {
    ElMessage.error('获取角色列表失败')
  } finally {
    loading.value = false
  }
}

// ---------- Create / Edit Dialog ----------
const dialogVisible = ref(false)
const dialogTitle = ref('新增角色')
const isCreating = ref(true)
const submitLoading = ref(false)
const editingId = ref<number | null>(null)
const formRef = ref<FormInstance>()

const initialFormData = (): RoleFormData => ({
  name: '',
  code: '',
  description: '',
  status: 'active',
  sort_order: 0,
})

const formData = reactive<RoleFormData>(initialFormData())

const formRules: FormRules = {
  name: [
    { required: true, message: '请输入角色名称', trigger: 'blur' },
    { min: 2, max: 50, message: '角色名称长度在 2 到 50 个字符', trigger: 'blur' },
  ],
  code: [
    { required: true, message: '请输入角色编码', trigger: 'blur' },
    { min: 2, max: 50, message: '角色编码长度在 2 到 50 个字符', trigger: 'blur' },
  ],
}

function handleCreate() {
  isCreating.value = true
  dialogTitle.value = '新增角色'
  editingId.value = null
  resetFormData()
  dialogVisible.value = true
}

function handleEdit(row: RoleRecord) {
  isCreating.value = false
  dialogTitle.value = '编辑角色'
  editingId.value = row.id
  formData.name = row.name
  formData.code = row.code
  formData.description = row.description || ''
  formData.status = row.status
  formData.sort_order = row.sort_order ?? 0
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
    const payload: RoleFormData = {
      name: formData.name,
      code: formData.code,
      description: formData.description,
      status: formData.status,
      sort_order: formData.sort_order,
    }

    const res: any = isCreating.value
      ? await createRole(payload)
      : await updateRole(editingId.value!, payload)

    if (res.code === 200) {
      ElMessage.success(isCreating.value ? '新增角色成功' : '编辑角色成功')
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
function handleDelete(row: RoleRecord) {
  ElMessageBox.confirm(`确认删除角色「${row.name}」？删除后不可恢复。`, '删除确认', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  })
    .then(async () => {
      try {
        const res: any = await deleteRole(row.id)
        if (res.code === 200) {
          ElMessage.success('删除角色成功')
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

// ---------- Permission Assignment Dialog ----------
const permDialogVisible = ref(false)
const permLoading = ref(false)
const permSubmitLoading = ref(false)
const assigningRole = ref<RoleRecord | null>(null)
const permissionTree = ref<PermissionNode[]>([])
const checkedPermissionIds = ref<number[]>([])
const treeRef = ref<InstanceType<typeof ElTree>>()

const treeProps = {
  children: 'children',
  label: 'name',
}

async function fetchPermissionTree() {
  permLoading.value = true
  try {
    const res: any = await getPermissionTree()
    if (res.code === 200) {
      permissionTree.value = res.data ?? []
    } else {
      ElMessage.error(res.message || '获取权限树失败')
    }
  } catch {
    ElMessage.error('获取权限树失败')
  } finally {
    permLoading.value = false
  }
}

function handleAssignPermissions(row: RoleRecord) {
  assigningRole.value = row
  permLoading.value = true
  // Fetch both the permission tree and the role detail (for existing permission_ids)
  Promise.all([fetchPermissionTree(), fetchRoleDetailForPerm(row.id)])
    .finally(() => {
      permLoading.value = false
    })
  permDialogVisible.value = true
}

async function fetchRoleDetailForPerm(id: number) {
  try {
    const res: any = await getRoleDetail(id)
    if (res.code === 200) {
      checkedPermissionIds.value = res.data?.permission_ids ?? []
    }
  } catch {
    // Use empty if detail fetch fails
    checkedPermissionIds.value = []
  }
}

function handlePermDialogClosed() {
  assigningRole.value = null
  permissionTree.value = []
  checkedPermissionIds.value = []
}

async function handlePermSubmit() {
  if (!assigningRole.value) return

  // Gather all checked keys from tree (including half-checked if needed)
  const checkedKeys = treeRef.value?.getCheckedKeys() as number[]
  const halfCheckedKeys = treeRef.value?.getHalfCheckedKeys() as number[]
  const allKeys = [...checkedKeys, ...halfCheckedKeys]

  permSubmitLoading.value = true
  try {
    const res: any = await assignPermissions(assigningRole.value.id, allKeys)
    if (res.code === 200) {
      ElMessage.success('权限分配成功')
      permDialogVisible.value = false
      fetchData()
    } else {
      ElMessage.error(res.message || '权限分配失败')
    }
  } catch {
    ElMessage.error('权限分配失败')
  } finally {
    permSubmitLoading.value = false
  }
}

// ---------- Lifecycle ----------
onMounted(() => {
  fetchData()
})
</script>

<style scoped lang="scss">
.role-list {
  padding: 16px;

  .search-card {
    margin-bottom: 16px;
  }

  .table-card {
    .toolbar {
      margin-bottom: 16px;
    }

    .pagination-wrapper {
      display: flex;
      justify-content: flex-end;
      margin-top: 16px;
    }
  }
}
</style>
