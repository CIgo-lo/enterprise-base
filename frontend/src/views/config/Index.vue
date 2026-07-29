<template>
  <div class="config-page">
    <el-card
      v-for="group in groupList"
      :key="group.key"
      class="config-card"
      shadow="never"
    >
      <template #header>
        <div class="card-header">
          <span>{{ group.label }}</span>
        </div>
      </template>

      <el-form label-width="160px" label-position="left">
        <div
          v-for="item in groupedConfigs[group.key]"
          :key="item.id"
          class="config-row"
        >
          <el-form-item :label="item.config_key">
            <div class="config-item-content">
              <!-- View mode -->
              <template v-if="editingKey !== item.config_key">
                <span class="config-value-text">{{ item.config_value }}</span>
                <el-button
                  link
                  type="primary"
                  size="small"
                  v-permission="['config:edit']"
                  @click="startEdit(item)"
                >
                  编辑
                </el-button>
              </template>

              <!-- Edit mode -->
              <template v-else>
                <!-- Dict-driven select -->
                <el-select
                  v-if="item.dict_type_code"
                  v-model="editForm.value"
                  placeholder="请选择"
                  style="width: 260px;"
                  size="small"
                >
                  <el-option
                    v-for="opt in dictOptions[item.dict_type_code] || []"
                    :key="opt.value"
                    :label="opt.label"
                    :value="opt.value"
                  />
                </el-select>

                <!-- Numeric input -->
                <el-input-number
                  v-else-if="isNumericKey(item.config_key)"
                  v-model="editForm.valueNum"
                  :min="0"
                  :max="999999"
                  controls-position="right"
                  style="width: 260px;"
                  size="small"
                />

                <!-- Text input -->
                <el-input
                  v-else
                  v-model="editForm.value"
                  placeholder="请输入"
                  style="width: 260px;"
                  size="small"
                  clearable
                />

                <div class="edit-actions">
                  <el-button
                    type="primary"
                    size="small"
                    :loading="saving"
                    v-permission="['config:edit']"
                    @click="handleSave(item)"
                  >
                    保存
                  </el-button>
                  <el-button size="small" @click="cancelEdit">取消</el-button>
                </div>
              </template>
            </div>
          </el-form-item>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getConfigs, updateConfig } from '@/api/config'
import type { ConfigRecord } from '@/api/config'
import http from '@/api/client'

// ---------- Group Labels ----------
interface GroupItem {
  key: string
  label: string
}

const groupList: GroupItem[] = [
  { key: 'system', label: '系统设置' },
  { key: 'ui', label: '界面设置' },
  { key: 'security', label: '安全设置' },
]

// ---------- Numeric key detection ----------
const numericKeys = new Set(['page_size', 'max_login_attempts', 'session_timeout', 'password_min_length'])

function isNumericKey(key: string): boolean {
  return numericKeys.has(key)
}

// ---------- Data ----------
const configs = ref<ConfigRecord[]>([])
const loading = ref(false)

const groupedConfigs = computed(() => {
  const groups: Record<string, ConfigRecord[]> = {
    system: [],
    ui: [],
    security: [],
  }
  for (const item of configs.value) {
    if (groups[item.config_group]) {
      groups[item.config_group].push(item)
    }
  }
  return groups
})

async function fetchConfigs() {
  loading.value = true
  try {
    const res: any = await getConfigs()
    if (res.code === 200) {
      configs.value = res.data ?? []
    } else {
      ElMessage.error(res.message || '获取配置列表失败')
    }
  } catch {
    ElMessage.error('获取配置列表失败')
  } finally {
    loading.value = false
  }
}

// ---------- Dict Options ----------
const dictOptions = ref<Record<string, { label: string; value: string }[]>>({})

async function fetchDictOptions(dictTypeCode: string) {
  if (dictOptions.value[dictTypeCode]) return
  try {
    const res: any = await http.get(`/dict/types/${dictTypeCode}/data`)
    if (res.code === 200) {
      dictOptions.value[dictTypeCode] = res.data ?? []
    }
  } catch {
    dictOptions.value[dictTypeCode] = []
  }
}

// ---------- Edit Mode ----------
const editingKey = ref<string | null>(null)
const saving = ref(false)

const editForm = reactive({
  value: '',
  valueNum: 0,
})

function startEdit(item: ConfigRecord) {
  editingKey.value = item.config_key
  if (isNumericKey(item.config_key)) {
    editForm.valueNum = Number(item.config_value) || 0
    editForm.value = ''
  } else {
    editForm.value = item.config_value
    editForm.valueNum = 0
  }

  // Pre-fetch dict options if needed
  if (item.dict_type_code) {
    fetchDictOptions(item.dict_type_code)
  }
}

function cancelEdit() {
  editingKey.value = null
  editForm.value = ''
  editForm.valueNum = 0
}

async function handleSave(item: ConfigRecord) {
  saving.value = true
  try {
    const newValue = isNumericKey(item.config_key)
      ? String(editForm.valueNum)
      : editForm.value

    const res: any = await updateConfig(item.config_key, { config_value: newValue })
    if (res.code === 200) {
      ElMessage.success('配置更新成功')
      item.config_value = newValue
      editingKey.value = null
    } else {
      ElMessage.error(res.message || '更新失败')
    }
  } catch {
    ElMessage.error('更新失败')
  } finally {
    saving.value = false
  }
}

// ---------- Lifecycle ----------
onMounted(() => {
  fetchConfigs()
})
</script>

<style scoped lang="scss">
.config-page {
  padding: 16px;

  .config-card {
    margin-bottom: 16px;

    .card-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-weight: 600;
      font-size: 16px;
    }
  }

  .config-row {
    border-bottom: 1px solid #f0f0f0;
    padding: 4px 0;

    &:last-child {
      border-bottom: none;
    }
  }

  .config-item-content {
    display: flex;
    align-items: center;
    gap: 12px;
    width: 100%;

    .config-value-text {
      color: #303133;
      font-size: 14px;
      min-width: 60px;
    }

    .edit-actions {
      display: flex;
      gap: 8px;
      flex-shrink: 0;
    }
  }

  :deep(.el-form-item) {
    margin-bottom: 0;
  }

  :deep(.el-form-item__label) {
    font-weight: 500;
    color: #606266;
  }
}
</style>
