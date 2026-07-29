<template>
  <div class="dict-page">
    <!-- ====== Dict Type Section ====== -->
    <el-card class="section-card" shadow="never">
      <template #header>
        <div class="card-header">
          <span>字典类型</span>
          <el-button
            type="primary"
            v-permission="['dict:create']"
            :icon="Plus"
            @click="handleTypeCreate"
          >
            新增类型
          </el-button>
        </div>
      </template>

      <!-- Type Search -->
      <el-form :inline="true" :model="typeSearchForm" size="default" class="search-form">
        <el-form-item label="关键词">
          <el-input
            v-model="typeSearchForm.keyword"
            placeholder="编码 / 名称"
            clearable
            @keyup.enter="handleTypeSearch"
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select
            v-model="typeSearchForm.status"
            placeholder="全部"
            clearable
            style="width: 120px;"
          >
            <el-option label="启用" value="active" />
            <el-option label="停用" value="inactive" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Search" @click="handleTypeSearch">搜索</el-button>
          <el-button @click="handleTypeReset">重置</el-button>
        </el-form-item>
      </el-form>

      <!-- Type Table -->
      <el-table
        :data="typeTableData"
        v-loading="typeLoading"
        stripe
        border
        style="width: 100%;"
        highlight-current-row
        @current-change="handleTypeSelect"
      >
        <el-table-column prop="code" label="编码" min-width="140" show-overflow-tooltip />
        <el-table-column prop="name" label="名称" min-width="140" show-overflow-tooltip />
        <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'danger'" size="small" disable-transitions>
              {{ row.status === 'active' ? '启用' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" v-permission="['dict:edit']" @click="handleTypeEdit(row)">
              编辑
            </el-button>
            <el-button link type="danger" v-permission="['dict:delete']" @click="handleTypeDelete(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="typePagination.page"
          v-model:page-size="typePagination.pageSize"
          :total="typePagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          size="default"
          background
          @size-change="fetchTypeData"
          @current-change="fetchTypeData"
        />
      </div>
    </el-card>

    <!-- ====== Dict Items Section ====== -->
    <el-card v-if="selectedType" class="section-card" shadow="never">
      <template #header>
        <div class="card-header">
          <span>字典项 — {{ selectedType.name }} ({{ selectedType.code }})</span>
          <el-button
            type="primary"
            v-permission="['dict:create']"
            :icon="Plus"
            @click="handleItemCreate"
          >
            新增字典项
          </el-button>
        </div>
      </template>

      <el-table
        :data="itemTableData"
        v-loading="itemLoading"
        stripe
        border
        style="width: 100%;"
      >
        <el-table-column prop="label" label="显示名" min-width="140" show-overflow-tooltip />
        <el-table-column prop="value" label="值" min-width="140" show-overflow-tooltip />
        <el-table-column prop="css_class" label="CSS 类" min-width="120" show-overflow-tooltip />
        <el-table-column prop="is_default" label="默认" width="80" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.is_default" type="success" size="small" disable-transitions>是</el-tag>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="sort_order" label="排序" width="80" align="center" />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" v-permission="['dict:edit']" @click="handleItemEdit(row)">
              编辑
            </el-button>
            <el-button link type="danger" v-permission="['dict:delete']" @click="handleItemDelete(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="itemPagination.page"
          v-model:page-size="itemPagination.pageSize"
          :total="itemPagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          size="default"
          background
          @size-change="fetchItemData"
          @current-change="fetchItemData"
        />
      </div>
    </el-card>

    <el-card v-else class="section-card hint-card" shadow="never">
      <el-empty description="请从上方表格中选择一个字典类型以查看其字典项" :image-size="80" />
    </el-card>

    <!-- ====== Type Create / Edit Dialog ====== -->
    <el-dialog
      v-model="typeDialogVisible"
      :title="typeDialogTitle"
      width="540px"
      :close-on-click-modal="false"
      @closed="handleTypeDialogClosed"
    >
      <el-form ref="typeFormRef" :model="typeFormData" :rules="typeFormRules" label-width="80px">
        <el-form-item label="编码" prop="code">
          <el-input
            v-model="typeFormData.code"
            placeholder="请输入字典编码（唯一）"
            maxlength="50"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="名称" prop="name">
          <el-input
            v-model="typeFormData.name"
            placeholder="请输入字典名称"
            maxlength="50"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="typeFormData.description"
            type="textarea"
            :rows="3"
            placeholder="请输入描述"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="typeFormData.status">
            <el-radio value="active">启用</el-radio>
            <el-radio value="inactive">停用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="typeDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="typeSubmitLoading" @click="handleTypeSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- ====== Item Create / Edit Dialog ====== -->
    <el-dialog
      v-model="itemDialogVisible"
      :title="itemDialogTitle"
      width="540px"
      :close-on-click-modal="false"
      @closed="handleItemDialogClosed"
    >
      <el-form ref="itemFormRef" :model="itemFormData" :rules="itemFormRules" label-width="90px">
        <el-form-item label="显示名" prop="label">
          <el-input
            v-model="itemFormData.label"
            placeholder="请输入显示名"
            maxlength="50"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="值" prop="value">
          <el-input
            v-model="itemFormData.value"
            placeholder="请输入字典值"
            maxlength="100"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="CSS 类" prop="css_class">
          <el-input
            v-model="itemFormData.css_class"
            placeholder="如：success / danger / warning / info"
            maxlength="50"
          />
        </el-form-item>
        <el-form-item label="默认" prop="is_default">
          <el-radio-group v-model="itemFormData.is_default">
            <el-radio :value="true">是</el-radio>
            <el-radio :value="false">否</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="排序" prop="sort_order">
          <el-input-number
            v-model="itemFormData.sort_order"
            :min="0"
            :max="9999"
            placeholder="排序号"
            controls-position="right"
            style="width: 100%;"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="itemDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="itemSubmitLoading" @click="handleItemSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus } from '@element-plus/icons-vue'
import type { FormInstance, FormRules } from 'element-plus'
import {
  getDictTypes,
  createDictType,
  updateDictType,
  deleteDictType,
  getDictItems,
  createDictItem,
  updateDictItem,
  deleteDictItem,
} from '@/api/dict'
import type {
  DictTypeQueryParams,
  DictTypeFormData,
  DictItemQueryParams,
  DictItemFormData,
} from '@/api/dict'

// ---------- Types ----------
interface DictTypeRecord {
  id: number
  code: string
  name: string
  description: string
  status: string
  created_at: string
}

interface DictItemRecord {
  id: number
  label: string
  value: string
  css_class: string
  is_default: boolean
  sort_order: number
}

// ===================================================================
//  Dict Type
// ===================================================================

// ---------- Type Search ----------
const typeSearchForm = reactive<DictTypeQueryParams>({
  keyword: '',
  status: '',
})

function handleTypeSearch() {
  typePagination.page = 1
  fetchTypeData()
}

function handleTypeReset() {
  typeSearchForm.keyword = ''
  typeSearchForm.status = ''
  typePagination.page = 1
  fetchTypeData()
}

// ---------- Type Table ----------
const typeTableData = ref<DictTypeRecord[]>([])
const typeLoading = ref(false)

const typePagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0,
})

const selectedType = ref<DictTypeRecord | null>(null)

async function fetchTypeData() {
  typeLoading.value = true
  try {
    const params: DictTypeQueryParams = {
      page: typePagination.page,
      pageSize: typePagination.pageSize,
    }
    if (typeSearchForm.keyword) params.keyword = typeSearchForm.keyword
    if (typeSearchForm.status) params.status = typeSearchForm.status

    const res: any = await getDictTypes(params)
    if (res.code === 200) {
      typeTableData.value = res.data?.records ?? res.data ?? []
      typePagination.total = res.data?.total ?? 0

      // Re-select the previously selected type if it still exists in the new data
      if (selectedType.value) {
        const found = typeTableData.value.find((t) => t.id === selectedType.value!.id)
        if (found) {
          selectedType.value = found
        } else {
          selectedType.value = null
        }
      }
    } else {
      ElMessage.error(res.message || '获取字典类型列表失败')
    }
  } catch {
    ElMessage.error('获取字典类型列表失败')
  } finally {
    typeLoading.value = false
  }
}

function handleTypeSelect(row: DictTypeRecord | null) {
  selectedType.value = row
  if (row) {
    itemPagination.page = 1
    fetchItemData()
  }
}

// ---------- Type Create / Edit Dialog ----------
const typeDialogVisible = ref(false)
const typeDialogTitle = ref('新增字典类型')
const isTypeCreating = ref(true)
const typeSubmitLoading = ref(false)
const typeEditingId = ref<number | null>(null)
const typeFormRef = ref<FormInstance>()

const initialTypeFormData = (): DictTypeFormData => ({
  code: '',
  name: '',
  description: '',
  status: 'active',
})

const typeFormData = reactive<DictTypeFormData>(initialTypeFormData())

const typeFormRules: FormRules = {
  code: [
    { required: true, message: '请输入字典编码', trigger: 'blur' },
    { min: 2, max: 50, message: '编码长度在 2 到 50 个字符', trigger: 'blur' },
  ],
  name: [
    { required: true, message: '请输入字典名称', trigger: 'blur' },
    { min: 2, max: 50, message: '名称长度在 2 到 50 个字符', trigger: 'blur' },
  ],
}

function handleTypeCreate() {
  isTypeCreating.value = true
  typeDialogTitle.value = '新增字典类型'
  typeEditingId.value = null
  resetTypeFormData()
  typeDialogVisible.value = true
}

function handleTypeEdit(row: DictTypeRecord) {
  isTypeCreating.value = false
  typeDialogTitle.value = '编辑字典类型'
  typeEditingId.value = row.id
  typeFormData.code = row.code
  typeFormData.name = row.name
  typeFormData.description = row.description || ''
  typeFormData.status = row.status
  typeDialogVisible.value = true
}

function resetTypeFormData() {
  Object.assign(typeFormData, initialTypeFormData())
}

function handleTypeDialogClosed() {
  resetTypeFormData()
  typeFormRef.value?.resetFields()
}

async function handleTypeSubmit() {
  if (!typeFormRef.value) return
  const valid = await typeFormRef.value.validate().catch(() => false)
  if (!valid) return

  typeSubmitLoading.value = true
  try {
    const payload: DictTypeFormData = {
      code: typeFormData.code,
      name: typeFormData.name,
      description: typeFormData.description,
      status: typeFormData.status,
    }

    const res: any = isTypeCreating.value
      ? await createDictType(payload)
      : await updateDictType(typeEditingId.value!, payload)

    if (res.code === 200) {
      ElMessage.success(isTypeCreating.value ? '新增字典类型成功' : '编辑字典类型成功')
      typeDialogVisible.value = false
      fetchTypeData()
    } else {
      ElMessage.error(res.message || '操作失败')
    }
  } catch {
    ElMessage.error('操作失败')
  } finally {
    typeSubmitLoading.value = false
  }
}

// ---------- Type Delete ----------
function handleTypeDelete(row: DictTypeRecord) {
  ElMessageBox.confirm(
    `确认删除字典类型「${row.name} (${row.code})」？删除后不可恢复。`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    },
  )
    .then(async () => {
      try {
        const res: any = await deleteDictType(row.id)
        if (res.code === 200) {
          ElMessage.success('删除字典类型成功')
          if (selectedType.value?.id === row.id) {
            selectedType.value = null
          }
          fetchTypeData()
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

// ===================================================================
//  Dict Items
// ===================================================================

// ---------- Item Table ----------
const itemTableData = ref<DictItemRecord[]>([])
const itemLoading = ref(false)

const itemPagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0,
})

async function fetchItemData() {
  if (!selectedType.value) return
  itemLoading.value = true
  try {
    const params: DictItemQueryParams = {
      page: itemPagination.page,
      pageSize: itemPagination.pageSize,
    }

    const res: any = await getDictItems(selectedType.value.id, params)
    if (res.code === 200) {
      itemTableData.value = res.data?.records ?? res.data ?? []
      itemPagination.total = res.data?.total ?? 0
    } else {
      ElMessage.error(res.message || '获取字典项列表失败')
    }
  } catch {
    ElMessage.error('获取字典项列表失败')
  } finally {
    itemLoading.value = false
  }
}

// ---------- Item Create / Edit Dialog ----------
const itemDialogVisible = ref(false)
const itemDialogTitle = ref('新增字典项')
const isItemCreating = ref(true)
const itemSubmitLoading = ref(false)
const itemEditingId = ref<number | null>(null)
const itemFormRef = ref<FormInstance>()

const initialItemFormData = (): DictItemFormData => ({
  label: '',
  value: '',
  css_class: '',
  is_default: false,
  sort_order: 0,
})

const itemFormData = reactive<DictItemFormData>(initialItemFormData())

const itemFormRules: FormRules = {
  label: [
    { required: true, message: '请输入显示名', trigger: 'blur' },
    { min: 1, max: 50, message: '显示名长度在 1 到 50 个字符', trigger: 'blur' },
  ],
  value: [
    { required: true, message: '请输入字典值', trigger: 'blur' },
    { min: 1, max: 100, message: '字典值长度在 1 到 100 个字符', trigger: 'blur' },
  ],
}

function handleItemCreate() {
  isItemCreating.value = true
  itemDialogTitle.value = '新增字典项'
  itemEditingId.value = null
  resetItemFormData()
  itemDialogVisible.value = true
}

function handleItemEdit(row: DictItemRecord) {
  isItemCreating.value = false
  itemDialogTitle.value = '编辑字典项'
  itemEditingId.value = row.id
  itemFormData.label = row.label
  itemFormData.value = row.value
  itemFormData.css_class = row.css_class || ''
  itemFormData.is_default = row.is_default ?? false
  itemFormData.sort_order = row.sort_order ?? 0
  itemDialogVisible.value = true
}

function resetItemFormData() {
  Object.assign(itemFormData, initialItemFormData())
}

function handleItemDialogClosed() {
  resetItemFormData()
  itemFormRef.value?.resetFields()
}

async function handleItemSubmit() {
  if (!itemFormRef.value || !selectedType.value) return
  const valid = await itemFormRef.value.validate().catch(() => false)
  if (!valid) return

  itemSubmitLoading.value = true
  try {
    const payload: DictItemFormData = {
      label: itemFormData.label,
      value: itemFormData.value,
      css_class: itemFormData.css_class,
      is_default: itemFormData.is_default,
      sort_order: itemFormData.sort_order,
    }

    const res: any = isItemCreating.value
      ? await createDictItem(selectedType.value.id, payload)
      : await updateDictItem(itemEditingId.value!, payload)

    if (res.code === 200) {
      ElMessage.success(isItemCreating.value ? '新增字典项成功' : '编辑字典项成功')
      itemDialogVisible.value = false
      fetchItemData()
    } else {
      ElMessage.error(res.message || '操作失败')
    }
  } catch {
    ElMessage.error('操作失败')
  } finally {
    itemSubmitLoading.value = false
  }
}

// ---------- Item Delete ----------
function handleItemDelete(row: DictItemRecord) {
  ElMessageBox.confirm(
    `确认删除字典项「${row.label}」？删除后不可恢复。`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    },
  )
    .then(async () => {
      try {
        const res: any = await deleteDictItem(row.id)
        if (res.code === 200) {
          ElMessage.success('删除字典项成功')
          fetchItemData()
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

// ---------- Lifecycle ----------
onMounted(() => {
  fetchTypeData()
})
</script>

<style scoped lang="scss">
.dict-page {
  padding: 16px;

  .section-card {
    margin-bottom: 16px;

    .card-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
    }

    .search-form {
      margin-bottom: 8px;
    }

    .pagination-wrapper {
      display: flex;
      justify-content: flex-end;
      margin-top: 16px;
    }
  }

  .hint-card {
    :deep(.el-card__body) {
      display: flex;
      justify-content: center;
      padding: 40px 0;
    }
  }

  .text-muted {
    color: #909399;
  }
}
</style>
