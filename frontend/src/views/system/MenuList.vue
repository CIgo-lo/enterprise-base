<template>
  <div class="menu-list">
    <!-- Toolbar and Tree Table -->
    <el-card class="table-card" shadow="never">
      <div class="toolbar">
        <el-button type="primary" v-permission="['menu:create']" :icon="Plus" @click="handleCreate">
          新增菜单
        </el-button>
        <el-button @click="fetchData" :icon="RefreshRight" :loading="loading">刷新</el-button>
      </div>

      <el-table
        :data="tableData"
        v-loading="loading"
        row-key="id"
        :tree-props="{ children: 'children', hasChildren: 'hasChildren' }"
        default-expand-all
        stripe
        border
        style="width: 100%;"
      >
        <el-table-column prop="name" label="名称" min-width="180" show-overflow-tooltip />
        <el-table-column prop="code" label="编码" min-width="160" show-overflow-tooltip />
        <el-table-column prop="type" label="类型" width="90" align="center">
          <template #default="{ row }">
            <el-tag
              :type="row.type === 'menu' ? 'primary' : 'warning'"
              size="small"
              disable-transitions
            >
              {{ row.type === 'menu' ? '菜单' : '按钮' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="path" label="路径" min-width="160" show-overflow-tooltip>
          <template #default="{ row }">
            <template v-if="row.type === 'menu'">{{ row.path || '-' }}</template>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="icon" label="图标" width="80" align="center">
          <template #default="{ row }">
            <template v-if="row.type === 'menu' && row.icon">
              <el-icon><component :is="row.icon" /></el-icon>
            </template>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="sort_order" label="排序" width="80" align="center" />
        <el-table-column label="可见" width="70" align="center">
          <template #default="{ row }">
            <el-switch
              :model-value="row.visible !== false"
              size="small"
              @change="(val: boolean) => handleToggleField(row, 'visible', val)"
            />
          </template>
        </el-table-column>
        <el-table-column label="启用" width="70" align="center">
          <template #default="{ row }">
            <el-switch
              :model-value="row.enable !== false"
              size="small"
              @change="(val: boolean) => handleToggleField(row, 'enable', val)"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="340" fixed="right">
          <template #default="{ row }">
            <el-button
              link
              type="primary"
              size="small"
              v-permission="['menu:create']"
              @click="handleCreateChild(row)"
            >
              添加子级
            </el-button>
            <el-button
              link
              type="primary"
              size="small"
              v-permission="['menu:edit']"
              @click="handleEdit(row)"
            >
              编辑
            </el-button>
            <el-button
              link
              type="primary"
              size="small"
              v-permission="['menu:edit']"
              @click="handleMoveUp(row)"
            >
              上移
            </el-button>
            <el-button
              link
              type="primary"
              size="small"
              v-permission="['menu:edit']"
              @click="handleMoveDown(row)"
            >
              下移
            </el-button>
            <el-button
              link
              type="danger"
              size="small"
              v-permission="['menu:delete']"
              @click="handleDelete(row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- Create / Edit Dialog -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="600px"
      :close-on-click-modal="false"
      @closed="handleDialogClosed"
    >
      <el-form ref="formRef" :model="formData" :rules="formRules" label-width="100px">
        <el-form-item label="父级菜单" prop="parent_id">
          <el-cascader
            v-model="parentPath"
            :options="cascaderOptions"
            :props="cascaderProps"
            placeholder="留空为顶级菜单"
            clearable
            style="width: 100%"
            :disabled="!isCreating"
          />
        </el-form-item>
        <el-form-item label="名称" prop="name">
          <el-input v-model="formData.name" placeholder="请输入名称" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="编码" prop="code">
          <el-input v-model="formData.code" placeholder="如 user:list、user:create" maxlength="100" show-word-limit />
        </el-form-item>
        <el-form-item label="类型" prop="type">
          <el-radio-group v-model="formData.type" @change="handleTypeChange">
            <el-radio value="menu">菜单</el-radio>
            <el-radio value="button">按钮</el-radio>
          </el-radio-group>
        </el-form-item>
        <template v-if="formData.type === 'menu'">
          <el-form-item label="路由路径" prop="path">
            <el-input v-model="formData.path" placeholder="如 /system/user" maxlength="200" />
          </el-form-item>
          <el-form-item label="组件路径" prop="component">
            <el-input v-model="formData.component" placeholder="如 system/UserList" maxlength="200" />
          </el-form-item>
          <el-form-item label="图标" prop="icon">
            <el-input v-model="formData.icon" placeholder="Element Plus 图标名，如 UserFilled" maxlength="50" />
          </el-form-item>
        </template>
        <template v-if="formData.type === 'button'">
          <el-form-item label="可见">
            <el-switch v-model="formData.visible" active-text="可见" inactive-text="隐藏" />
          </el-form-item>
          <el-form-item label="启用">
            <el-switch v-model="formData.enable" active-text="启用" inactive-text="停用" />
          </el-form-item>
        </template>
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
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, RefreshRight } from '@element-plus/icons-vue'
import type { FormInstance, FormRules } from 'element-plus'
import {
  getPermissionTree,
  createPermission,
  updatePermission,
  deletePermission,
  updatePermissionSort,
} from '@/api/permission'
import type { PermissionFormData } from '@/api/permission'

// ---------- Types ----------
interface PermissionNode {
  id: number
  name: string
  code: string
  type: 'menu' | 'button'
  parent_id: number | null
  path?: string
  component?: string
  icon?: string
  sort_order: number
  visible: boolean
  enable: boolean
  children?: PermissionNode[]
  hasChildren?: boolean
}

interface CascaderOption {
  value: number
  label: string
  children?: CascaderOption[]
}

// ---------- Table ----------
const tableData = ref<PermissionNode[]>([])
const loading = ref(false)

async function fetchData() {
  loading.value = true
  try {
    const res: any = await getPermissionTree()
    if (res.code === 200) {
      tableData.value = res.data ?? []
    } else {
      ElMessage.error(res.message || '获取权限树失败')
    }
  } catch {
    ElMessage.error('获取权限树失败')
  } finally {
    loading.value = false
  }
}

// ---------- Cascader ----------
const cascaderProps = {
  checkStrictly: true,
  value: 'value',
  label: 'label',
  children: 'children',
}

const cascaderOptions = computed<CascaderOption[]>(() => {
  return transformToCascaderOptions(tableData.value)
})

function transformToCascaderOptions(nodes: PermissionNode[]): CascaderOption[] {
  return nodes.map((node) => ({
    value: node.id,
    label: node.name,
    children: node.children ? transformToCascaderOptions(node.children) : undefined,
  }))
}

// Given a node id, find its path from root in the tree
function findPathInTree(tree: PermissionNode[], targetId: number): number[] {
  for (const node of tree) {
    if (node.id === targetId) return [node.id]
    if (node.children && node.children.length > 0) {
      const childPath = findPathInTree(node.children, targetId)
      if (childPath.length > 0) return [node.id, ...childPath]
    }
  }
  return []
}

// ---------- Create / Edit Dialog ----------
const dialogVisible = ref(false)
const dialogTitle = ref('新增菜单')
const isCreating = ref(true)
const submitLoading = ref(false)
const editingId = ref<number | null>(null)
const formRef = ref<FormInstance>()
const parentPath = ref<number[]>([])

const initialFormData = (): PermissionFormData => ({
  name: '',
  code: '',
  type: 'menu',
  parent_id: null,
  path: '',
  component: '',
  icon: '',
  sort_order: 0,
  visible: true,
  enable: true,
})

const formData = reactive<PermissionFormData>(initialFormData())

const formRules: FormRules = {
  name: [
    { required: true, message: '请输入名称', trigger: 'blur' },
    { min: 1, max: 50, message: '名称长度在 1 到 50 个字符', trigger: 'blur' },
  ],
  code: [
    { required: true, message: '请输入编码', trigger: 'blur' },
    { min: 1, max: 100, message: '编码长度在 1 到 100 个字符', trigger: 'blur' },
  ],
  type: [{ required: true, message: '请选择类型', trigger: 'change' }],
}

function handleTypeChange() {
  // Reset type-specific fields when switching type
  if (formData.type === 'menu') {
    formData.visible = true
    formData.enable = true
  } else {
    formData.path = ''
    formData.component = ''
    formData.icon = ''
  }
}

function handleCreate() {
  isCreating.value = true
  dialogTitle.value = '新增菜单'
  editingId.value = null
  resetFormData()
  parentPath.value = []
  dialogVisible.value = true
}

function handleCreateChild(row: PermissionNode) {
  isCreating.value = true
  dialogTitle.value = `新增子级 — ${row.name}`
  editingId.value = null
  resetFormData()
  formData.parent_id = row.id
  parentPath.value = findPathInTree(tableData.value, row.id)
  dialogVisible.value = true
}

function handleEdit(row: PermissionNode) {
  isCreating.value = false
  dialogTitle.value = `编辑 — ${row.name}`
  editingId.value = row.id

  formData.name = row.name
  formData.code = row.code
  formData.type = row.type
  formData.parent_id = row.parent_id
  formData.sort_order = row.sort_order ?? 0
  formData.path = row.path || ''
  formData.component = row.component || ''
  formData.icon = row.icon || ''
  formData.visible = row.visible !== false
  formData.enable = row.enable !== false

  if (row.parent_id !== null && row.parent_id !== undefined) {
    parentPath.value = findPathInTree(tableData.value, row.parent_id)
  } else {
    parentPath.value = []
  }

  dialogVisible.value = true
}

function resetFormData() {
  Object.assign(formData, initialFormData())
}

function handleDialogClosed() {
  resetFormData()
  parentPath.value = []
  formRef.value?.resetFields()
}

async function handleSubmit() {
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  // Determine parent_id from cascader path
  const selectedParentId: number | null =
    parentPath.value.length > 0 ? parentPath.value[parentPath.value.length - 1] : null

  submitLoading.value = true
  try {
    const payload: PermissionFormData = {
      name: formData.name,
      code: formData.code,
      type: formData.type,
      parent_id: selectedParentId,
      sort_order: formData.sort_order,
    }

    if (formData.type === 'menu') {
      payload.path = formData.path
      payload.component = formData.component
      payload.icon = formData.icon
    } else {
      payload.visible = formData.visible
      payload.enable = formData.enable
    }

    const res: any = isCreating.value
      ? await createPermission(payload)
      : await updatePermission(editingId.value!, payload)

    if (res.code === 200) {
      ElMessage.success(isCreating.value ? '新增成功' : '编辑成功')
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
function handleDelete(row: PermissionNode) {
  const hasChildren = row.children && row.children.length > 0
  const warnText = hasChildren
    ? `确认删除「${row.name}」及其所有子级菜单/按钮？此操作不可恢复，将级联删除所有下级。`
    : `确认删除「${row.name}」？此操作不可恢复。`

  ElMessageBox.confirm(warnText, '删除确认', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  })
    .then(async () => {
      try {
        const res: any = await deletePermission(row.id)
        if (res.code === 200) {
          ElMessage.success('删除成功')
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

// ---------- Inline Toggle (visible / enable) ----------
async function handleToggleField(
  row: PermissionNode,
  field: 'visible' | 'enable',
  value: boolean,
) {
  try {
    const res: any = await updatePermission(row.id, { [field]: value })
    if (res.code === 200) {
      // Update local state optimistically
      ;(row as any)[field] = value
      ElMessage.success(`${field === 'visible' ? '可见性' : '启用状态'}已更新`)
    } else {
      ElMessage.error(res.message || '更新失败')
    }
  } catch {
    ElMessage.error('更新失败')
    // Revert the switch — need to force refresh
    fetchData()
  }
}

// ---------- Sort Move ----------
function flattenTree(nodes: PermissionNode[]): PermissionNode[] {
  const result: PermissionNode[] = []
  function walk(list: PermissionNode[]) {
    for (const node of list) {
      result.push(node)
      if (node.children && node.children.length > 0) {
        walk(node.children)
      }
    }
  }
  walk(nodes)
  return result
}

function findSiblings(
  tree: PermissionNode[],
  targetId: number,
): { siblings: PermissionNode[]; index: number } | null {
  // Check each level
  function search(list: PermissionNode[]): { siblings: PermissionNode[]; index: number } | null {
    for (let i = 0; i < list.length; i++) {
      if (list[i].id === targetId) {
        return { siblings: list, index: i }
      }
      if (list[i].children && list[i].children.length > 0) {
        const found = search(list[i].children!)
        if (found) return found
      }
    }
    return null
  }
  return search(tree)
}

async function handleMoveUp(row: PermissionNode) {
  const result = findSiblings(tableData.value, row.id)
  if (!result || result.index <= 0) {
    ElMessage.info('已是同级第一个，无法上移')
    return
  }

  const { siblings, index } = result
  const prev = siblings[index - 1]

  // Swap sort_order
  const currentSort = row.sort_order ?? 0
  const prevSort = prev.sort_order ?? 0

  try {
    const [res1, res2] = await Promise.all([
      updatePermissionSort(row.id, prevSort),
      updatePermissionSort(prev.id, currentSort),
    ])
    if ((res1 as any).code === 200 && (res2 as any).code === 200) {
      ElMessage.success('排序已更新')
      fetchData()
    } else {
      ElMessage.error('排序更新失败')
    }
  } catch {
    ElMessage.error('排序更新失败')
  }
}

async function handleMoveDown(row: PermissionNode) {
  const result = findSiblings(tableData.value, row.id)
  if (!result || result.index >= result.siblings.length - 1) {
    ElMessage.info('已是同级最后一个，无法下移')
    return
  }

  const { siblings, index } = result
  const next = siblings[index + 1]

  const currentSort = row.sort_order ?? 0
  const nextSort = next.sort_order ?? 0

  try {
    const [res1, res2] = await Promise.all([
      updatePermissionSort(row.id, nextSort),
      updatePermissionSort(next.id, currentSort),
    ])
    if ((res1 as any).code === 200 && (res2 as any).code === 200) {
      ElMessage.success('排序已更新')
      fetchData()
    } else {
      ElMessage.error('排序更新失败')
    }
  } catch {
    ElMessage.error('排序更新失败')
  }
}

// ---------- Lifecycle ----------
onMounted(() => {
  fetchData()
})
</script>

<style scoped lang="scss">
.menu-list {
  padding: 16px;

  .table-card {
    .toolbar {
      display: flex;
      gap: 8px;
      margin-bottom: 16px;
    }

    .text-muted {
      color: #909399;
    }
  }
}
</style>
