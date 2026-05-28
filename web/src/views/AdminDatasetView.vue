<template>
  <div class="dataset-view">
    <!-- Header -->
    <div class="section-header">
      <h3>数据集管理</h3>
      <div class="header-actions">
        <div class="search-box">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg>
          <input type="text" v-model="searchQuery" placeholder="搜索数据..." @input="handleSearch" />
        </div>
        <button class="add-btn" @click="showAddModal = true">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
          添加数据
        </button>
      </div>
    </div>

    <!-- Table -->
    <div class="table-wrapper" v-if="displayFields.length > 0 && !loading">
      <table class="dataset-table">
        <thead>
          <tr>
            <th @click="sortBy('id')" class="sortable">
              ID
              <span class="sort-arrow" v-if="sortField === 'id'">{{ sortOrder === 'asc' ? '▲' : '▼' }}</span>
            </th>
            <th v-for="field in displayFields" :key="field.field" @click="sortBy(field.field)" class="sortable">
              {{ field.display_name }}
              <span class="sort-arrow" v-if="sortField === field.field">{{ sortOrder === 'asc' ? '▲' : '▼' }}</span>
            </th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in sortedAndFilteredDatasets" :key="item.id">
            <td class="cell-id">#{{ item.id }}</td>
            <td v-for="field in displayFields" :key="field.field">
              <template v-if="field.data_type === 'image_url' || field.data_type === 'image'">
                <img v-if="item[field.field]" :src="item[field.field]" alt="" class="cell-image" />
                <span v-else class="cell-empty">-</span>
              </template>
              <template v-else-if="field.data_type === 'video_url'">
                <video v-if="item[field.field]" :src="item[field.field]" controls class="cell-video"></video>
                <span v-else class="cell-empty">-</span>
              </template>
              <template v-else>
                <span class="cell-text">{{ item[field.field] || '-' }}</span>
              </template>
            </td>
            <td>
              <div class="action-group">
                <button class="action-btn action-btn--edit" @click="editItem(item)">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
                  编辑
                </button>
                <button class="action-btn action-btn--delete" @click="deleteItem(item.id)">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2"/></svg>
                  删除
                </button>
              </div>
            </td>
          </tr>
          <tr v-if="sortedAndFilteredDatasets.length === 0">
            <td :colspan="displayFields.length + 2" class="empty-row">{{ searchQuery ? '未找到匹配的数据' : '暂无数据' }}</td>
          </tr>
        </tbody>
      </table>

      <div v-if="fields.length > 8" class="column-info">
        <span>显示前 8 列，共 {{ fields.length }} 列</span>
        <button class="toggle-columns-btn" @click="showAllColumns = !showAllColumns">
          {{ showAllColumns ? '收起' : '显示所有列' }}
        </button>
      </div>
    </div>

    <!-- Pagination -->
    <div class="pagination" v-if="totalPages > 1 && !loading">
      <button class="page-btn" :disabled="currentPage <= 1" @click="prevPage">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m15 18-6-6 6-6"/></svg>
        上一页
      </button>
      <div class="page-numbers">
        <span class="page-info">{{ currentPage }} / {{ totalPages }}</span>
      </div>
      <button class="page-btn" :disabled="currentPage >= totalPages" @click="nextPage">
        下一页
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m9 18 6-6-6-6"/></svg>
      </button>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="loading-state">
      <div class="loading-spinner"></div>
      <p>加载中...</p>
    </div>

    <!-- Add/Edit Modal -->
    <div v-if="showAddModal || showEditModal" class="modal-overlay" @click="closeModal">
      <div class="modal-panel" @click.stop>
        <div class="modal-header">
          <div class="modal-header-icon" :class="{ 'modal-header-icon--edit': showEditModal }">
            <svg v-if="showAddModal" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
            <svg v-else width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
          </div>
          <div class="modal-header-text">
            <h4>{{ showAddModal ? '添加数据' : '编辑数据' }}</h4>
            <p>{{ showAddModal ? '新增一条数据集记录' : '修改当前数据记录' }}</p>
          </div>
          <button class="modal-close" @click="closeModal">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
          </button>
        </div>
        <div class="modal-body">
          <form @submit.prevent="submitForm">
            <div v-for="field in fields" :key="field.field" class="field-group">
              <label>{{ field.display_name }}</label>

              <template v-if="field.data_type === 'image'">
                <div class="file-upload" @click="$refs['img-' + field.field]?.click()">
                  <input type="file" :ref="'img-' + field.field"
                    @change="handleImageChange($event, field.field)" accept="image/*" hidden />
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg>
                  <span>点击上传图片</span>
                </div>
                <div v-if="imagePreviewUrls[field.field]" class="image-preview-box">
                  <img :src="imagePreviewUrls[field.field]" alt="预览" />
                  <button type="button" class="clear-image-btn" @click="clearImage(field.field)">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
                  </button>
                </div>
              </template>

              <template v-else>
                <input :type="getInputType(field.data_type)" v-model="formData[field.field]"
                  :placeholder="'请输入' + field.display_name"
                  :required="!['image_url','video_url','image'].includes(field.data_type)" />
              </template>
            </div>
          </form>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn--ghost" @click="closeModal">取消</button>
          <button type="button" class="btn btn--primary" @click="submitForm">
            {{ showAddModal ? '确认添加' : '确认更新' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive, watch, computed } from 'vue'
import http from '@/utils/http'

const fields = ref([])
const datasets = ref([])
const loading = ref(false)
const currentPage = ref(1)
const totalPages = ref(1)
const totalCount = ref(0)

const searchQuery = ref('')
const sortField = ref('')
const sortOrder = ref('asc')
const showAllColumns = ref(false)

const showAddModal = ref(false)
const showEditModal = ref(false)
const editingItem = ref(null)
const formData = reactive({})

const selectedFiles = ref({})
const imagePreviewUrls = ref({})

const displayFields = computed(() => {
  if (showAllColumns.value || fields.value.length <= 8) return fields.value
  return fields.value.slice(0, 8)
})

const sortedAndFilteredDatasets = computed(() => {
  let result = [...datasets.value]

  if (searchQuery.value.trim()) {
    const query = searchQuery.value.toLowerCase().trim()
    result = result.filter(item => {
      if (item.id.toString().includes(query)) return true
      return displayFields.value.some(field => {
        const val = item[field.field]
        return val != null && val.toString().toLowerCase().includes(query)
      })
    })
  }

  if (sortField.value) {
    result.sort((a, b) => {
      let aVal = sortField.value === 'id' ? a.id : a[sortField.value]
      let bVal = sortField.value === 'id' ? b.id : b[sortField.value]
      if (aVal == null) aVal = ''
      if (bVal == null) bVal = ''
      if (typeof aVal === 'number' && typeof bVal === 'number') {
        return sortOrder.value === 'asc' ? aVal - bVal : bVal - aVal
      }
      return sortOrder.value === 'asc'
        ? aVal.toString().localeCompare(bVal.toString())
        : bVal.toString().localeCompare(aVal.toString())
    })
  }
  return result
})

const sortBy = (field) => {
  if (sortField.value === field) {
    sortOrder.value = sortOrder.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortField.value = field
    sortOrder.value = 'asc'
  }
}

const handleSearch = () => { currentPage.value = 1 }

const getFields = async () => {
  try {
    const response = await http.get('/api/dataset/fields/')
    fields.value = response.data
  } catch (error) {
    console.error('获取字段信息失败:', error)
  }
}

const getDatasets = async (page = 1) => {
  loading.value = true
  try {
    const response = await http.get(`/api/dataset/dataset/?page=${page}`)
    datasets.value = response.data.results
    totalCount.value = response.data.count
    currentPage.value = page
    totalPages.value = Math.ceil(totalCount.value / 10)
  } catch (error) {
    console.error('获取数据集失败:', error)
  } finally {
    loading.value = false
  }
}

const addItem = async () => {
  try {
    const hasImage = fields.value.some(f => f.data_type === 'image')
    if (hasImage) {
      const fd = new FormData()
      fields.value.forEach(field => {
        if (field.data_type === 'image') {
          const file = selectedFiles.value[field.field]
          if (file) fd.append(field.field, file)
        } else {
          const val = formData[field.field]
          if (val !== undefined && val !== null && val !== '') fd.append(field.field, val)
        }
      })
      await http.post('/api/dataset/dataset/', fd)
    } else {
      await http.post('/api/dataset/dataset/', transformFormData(formData))
    }
    await getDatasets(currentPage.value)
    closeModal()
  } catch (error) {
    console.error('添加失败:', error)
  }
}

const updateItem = async () => {
  try {
    const hasImage = fields.value.some(f => f.data_type === 'image')
    if (hasImage) {
      const fd = new FormData()
      fields.value.forEach(field => {
        if (field.data_type === 'image') {
          const file = selectedFiles.value[field.field]
          if (file) fd.append(field.field, file)
        } else {
          const val = formData[field.field]
          if (val !== undefined && val !== null && val !== '') fd.append(field.field, val)
        }
      })
      await http.put(`/api/dataset/dataset/${editingItem.value.id}/`, fd)
    } else {
      await http.put(`/api/dataset/dataset/${editingItem.value.id}/`, transformFormData(formData))
    }
    await getDatasets(currentPage.value)
    closeModal()
  } catch (error) {
    console.error('更新失败:', error)
  }
}

const deleteItem = async (id) => {
  if (!confirm('确定要删除这条数据吗？')) return
  try {
    await http.delete(`/api/dataset/dataset/${id}/`)
    await getDatasets(currentPage.value)
  } catch (error) {
    console.error('删除失败:', error)
  }
}

const editItem = (item) => {
  editingItem.value = item
  Object.keys(formData).forEach(k => delete formData[k])
  clearAllImages()
  fields.value.forEach(field => {
    if (field.data_type === 'image') {
      if (item[field.field]) imagePreviewUrls.value[field.field] = item[field.field]
    } else {
      formData[field.field] = item[field.field] || ''
    }
  })
  showEditModal.value = true
}

const submitForm = () => {
  if (showAddModal.value) addItem()
  else if (showEditModal.value) updateItem()
}

const closeModal = () => {
  showAddModal.value = false
  showEditModal.value = false
  editingItem.value = null
  Object.keys(formData).forEach(k => delete formData[k])
  clearAllImages()
}

const handleImageChange = (event, fieldName) => {
  const file = event.target.files[0]
  if (file) {
    selectedFiles.value[fieldName] = file
    imagePreviewUrls.value[fieldName] = URL.createObjectURL(file)
  }
}

const clearImage = (fieldName) => {
  selectedFiles.value[fieldName] = null
  if (imagePreviewUrls.value[fieldName]) {
    URL.revokeObjectURL(imagePreviewUrls.value[fieldName])
    imagePreviewUrls.value[fieldName] = null
  }
}

const clearAllImages = () => {
  Object.keys(imagePreviewUrls.value).forEach(k => {
    if (imagePreviewUrls.value[k]) URL.revokeObjectURL(imagePreviewUrls.value[k])
  })
  selectedFiles.value = {}
  imagePreviewUrls.value = {}
}

const getInputType = (dataType) => {
  switch (dataType) {
    case 'float': case 'int': return 'number'
    case 'image_url': case 'video_url': return 'url'
    default: return 'text'
  }
}

const transformFormData = (data) => {
  const processed = {}
  fields.value.forEach(field => {
    const val = data[field.field]
    if (val === undefined || val === null || val === '') {
      processed[field.field] = field.data_type === 'float' || field.data_type === 'int' ? 0 : ''
    } else {
      processed[field.field] = field.data_type === 'float' ? parseFloat(val) || 0
        : field.data_type === 'int' ? parseInt(val) || 0
        : String(val)
    }
  })
  return processed
}

const prevPage = () => { if (currentPage.value > 1) getDatasets(currentPage.value - 1) }
const nextPage = () => { if (currentPage.value < totalPages.value) getDatasets(currentPage.value + 1) }

const initFormData = () => {
  Object.keys(formData).forEach(k => delete formData[k])
  fields.value.forEach(field => {
    formData[field.field] = field.data_type === 'float' ? 0 : ''
  })
}

onMounted(async () => {
  await getFields()
  await getDatasets()
})

watch(() => showAddModal.value, (val) => { if (val) initFormData() })
</script>

<style scoped>
.dataset-view {
  padding: 24px 28px;
  height: 100%;
  overflow-y: auto;
}

/* ===== HEADER ===== */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 28px;
}

.section-header h3 {
  margin: 0;
  font-size: 1.3rem;
  font-weight: 600;
  color: var(--color-text-primary);
  letter-spacing: -0.02em;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.search-box {
  position: relative;
  display: flex;
  align-items: center;
}

.search-box svg {
  position: absolute;
  left: 12px;
  color: var(--color-text-muted);
  pointer-events: none;
}

.search-box input {
  width: 240px;
  padding: 9px 12px 9px 38px;
  background: var(--color-bg);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  font-family: var(--font-sans);
  font-size: 0.8rem;
  color: var(--color-text-primary);
  outline: none;
  transition: all var(--transition-fast);
}

.search-box input:focus {
  border-color: var(--color-border-active);
  box-shadow: 0 0 0 3px var(--color-accent-soft);
}

.search-box input::placeholder {
  color: var(--color-text-muted);
}

.add-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 9px 18px;
  background: var(--color-accent);
  color: #FFFFFF;
  border: none;
  border-radius: var(--radius-md);
  font-family: var(--font-sans);
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.add-btn:hover {
  background: var(--color-accent-hover);
  box-shadow: var(--shadow-glow);
  transform: translateY(-1px);
}

/* ===== TABLE ===== */
.table-wrapper {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  overflow: hidden;
  margin-bottom: 20px;
}

.dataset-table {
  width: 100%;
  border-collapse: collapse;
}

.dataset-table th {
  padding: 14px 20px;
  text-align: left;
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.06em;
  background: var(--color-bg-tertiary);
  border-bottom: 1px solid var(--color-border);
  white-space: nowrap;
}

.dataset-table th.sortable {
  cursor: pointer;
  user-select: none;
  transition: color var(--transition-fast);
}

.dataset-table th.sortable:hover {
  color: var(--color-text-primary);
}

.sort-arrow {
  margin-left: 4px;
  font-size: 0.65rem;
  color: var(--color-accent);
}

.dataset-table td {
  padding: 12px 20px;
  font-size: 0.85rem;
  color: var(--color-text-primary);
  border-bottom: 1px solid var(--color-border);
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.dataset-table tr:last-child td {
  border-bottom: none;
}

.dataset-table tbody tr {
  transition: background var(--transition-fast);
}

.dataset-table tbody tr:hover {
  background: var(--color-highlight-row);
}

.cell-id {
  color: var(--color-text-muted) !important;
  font-family: var(--font-mono);
  font-size: 0.8rem !important;
}

.cell-text {
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 180px;
  display: block;
}

.cell-empty {
  color: var(--color-text-muted);
}

.cell-image {
  width: 48px;
  height: 48px;
  object-fit: cover;
  border-radius: var(--radius-sm);
  border: 1px solid var(--color-border);
}

.cell-video {
  width: 100px;
  height: 48px;
  border-radius: var(--radius-sm);
}

/* ===== COLUMN INFO ===== */
.column-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 20px;
  border-top: 1px solid var(--color-border);
  font-size: 0.8rem;
  color: var(--color-text-muted);
}

.toggle-columns-btn {
  padding: 6px 14px;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text-secondary);
  font-family: var(--font-sans);
  font-size: 0.75rem;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.toggle-columns-btn:hover {
  border-color: var(--color-border-hover);
  color: var(--color-text-primary);
}

/* ===== ACTIONS ===== */
.action-group {
  display: flex;
  gap: 6px;
}

.action-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 6px 12px;
  border: 1px solid var(--color-border);
  background: transparent;
  border-radius: var(--radius-sm);
  font-family: var(--font-sans);
  font-size: 0.75rem;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
  color: var(--color-text-secondary);
  white-space: nowrap;
}

.action-btn:hover {
  border-color: var(--color-border-hover);
  color: var(--color-text-primary);
}

.action-btn--edit:hover {
  border-color: var(--color-accent);
  background: var(--color-accent-soft);
  color: var(--color-accent);
}

.action-btn--delete:hover {
  border-color: rgba(239, 83, 80, 0.4);
  background: rgba(239, 83, 80, 0.1);
  color: var(--color-error);
}

/* ===== PAGINATION ===== */
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 12px;
}

.page-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  color: var(--color-text-secondary);
  font-family: var(--font-sans);
  font-size: 0.8rem;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.page-btn:hover:not(:disabled) {
  border-color: var(--color-border-hover);
  color: var(--color-text-primary);
}

.page-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.page-numbers {
  display: flex;
  align-items: center;
}

.page-info {
  font-size: 0.85rem;
  color: var(--color-text-muted);
  font-family: var(--font-mono);
}

/* ===== LOADING ===== */
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 0;
  gap: 16px;
}

.loading-spinner {
  width: 28px;
  height: 28px;
  border: 2px solid var(--color-border);
  border-top: 2px solid var(--color-accent);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-state p {
  color: var(--color-text-muted);
  font-size: 0.85rem;
}

.empty-row {
  text-align: center !important;
  color: var(--color-text-muted) !important;
  padding: 48px 20px !important;
  font-size: 0.85rem;
}

/* ===== MODAL ===== */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.4);
  backdrop-filter: blur(12px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-panel {
  width: 520px;
  max-width: 90vw;
  max-height: 80vh;
  overflow-y: auto;
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(32px);
  -webkit-backdrop-filter: blur(32px);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg);
}

.modal-header {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  padding: 24px 24px 0;
}

.modal-header-icon {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-md);
  background: var(--color-accent-soft);
  color: var(--color-accent);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.modal-header-icon--edit {
  background: var(--color-accent-soft);
  color: var(--color-accent);
}

.modal-header-text {
  flex: 1;
}

.modal-header-text h4 {
  margin: 0 0 4px;
  font-size: 1.05rem;
  font-weight: 600;
  color: var(--color-text-primary);
}

.modal-header-text p {
  margin: 0;
  font-size: 0.8rem;
  color: var(--color-text-muted);
}

.modal-close {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: transparent;
  border: none;
  color: var(--color-text-muted);
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
  flex-shrink: 0;
}

.modal-close:hover {
  background: var(--color-bg-tertiary);
  color: var(--color-text-primary);
}

.modal-body {
  padding: 24px;
}

.field-group {
  margin-bottom: 20px;
}

.field-group:last-child {
  margin-bottom: 0;
}

.field-group label {
  display: block;
  font-size: 0.8rem;
  font-weight: 500;
  color: var(--color-text-secondary);
  margin-bottom: 8px;
}

.field-group input {
  width: 100%;
  padding: 10px 14px;
  background: var(--color-bg);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  font-family: var(--font-sans);
  font-size: 0.85rem;
  color: var(--color-text-primary);
  outline: none;
  transition: all var(--transition-fast);
  box-sizing: border-box;
}

.field-group input:focus {
  border-color: var(--color-border-active);
  box-shadow: 0 0 0 3px var(--color-accent-soft);
}

.field-group input::placeholder {
  color: var(--color-text-muted);
}

/* ===== FILE UPLOAD ===== */
.file-upload {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  background: var(--color-bg-tertiary);
  border: 1px dashed var(--color-border);
  border-radius: var(--radius-md);
  color: var(--color-text-muted);
  font-size: 0.85rem;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.file-upload:hover {
  border-color: var(--color-border-active);
  color: var(--color-accent);
  background: var(--color-accent-soft);
}

.image-preview-box {
  position: relative;
  margin-top: 12px;
  display: inline-block;
}

.image-preview-box img {
  width: 120px;
  height: 120px;
  object-fit: cover;
  border-radius: var(--radius-md);
  border: 1px solid var(--color-border);
}

.clear-image-btn {
  position: absolute;
  top: -8px;
  right: -8px;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: var(--color-error);
  color: white;
  border: 2px solid var(--color-surface);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.clear-image-btn:hover {
  background: #FF6B5E;
  transform: scale(1.1);
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  padding: 16px 24px 24px;
}

.btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  border-radius: var(--radius-md);
  font-family: var(--font-sans);
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.btn--primary {
  background: var(--color-accent);
  color: #FFFFFF;
  border: none;
}

.btn--primary:hover {
  background: var(--color-accent-hover);
  box-shadow: var(--shadow-glow);
  transform: translateY(-1px);
}

.btn--ghost {
  background: transparent;
  color: var(--color-text-secondary);
  border: 1px solid var(--color-border);
}

.btn--ghost:hover {
  border-color: var(--color-border-hover);
  color: var(--color-text-primary);
}

/* ===== SCROLL ===== */
.dataset-view::-webkit-scrollbar {
  width: 6px;
}
.dataset-view::-webkit-scrollbar-thumb {
  background: var(--color-border);
  border-radius: 3px;
}
.dataset-view::-webkit-scrollbar-track {
  background: transparent;
}

.modal-panel::-webkit-scrollbar {
  width: 6px;
}
.modal-panel::-webkit-scrollbar-thumb {
  background: var(--color-border);
  border-radius: 3px;
}
</style>
