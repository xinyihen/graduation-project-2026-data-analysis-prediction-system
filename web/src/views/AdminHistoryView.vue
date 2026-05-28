<template>
  <div class="history-view">
    <div class="view-header">
      <h3>模型预测历史</h3>
      <div class="header-actions">
        <div class="search-container">
          <div class="search-input-wrapper">
            <svg class="search-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg>
            <input type="text" v-model="searchKeyword" placeholder="搜索输入内容、结果或备注..." class="search-input"
              @input="onSearch">
            <button v-if="searchKeyword" class="clear-search" @click="clearSearch">×</button>
          </div>
        </div>
        <button class="btn-refresh" @click="refreshData">刷新</button>
      </div>
    </div>

    <div v-if="searchKeyword" class="search-info">
      <span>搜索关键词: "{{ searchKeyword }}" | 找到 {{ filteredAndSortedRecords.length }} 条记录</span>
    </div>

    <div class="history-table">
      <table>
        <thead>
          <tr>
            <th class="sortable" @click="sortBy('id')" :class="{ 'sorted': sortField === 'id' }">
              ID
              <span class="sort-indicator">
                <i v-if="sortField === 'id'" :class="sortOrder === 'asc' ? 'arrow-up' : 'arrow-down'"></i>
                <i v-else class="arrow-default"></i>
              </span>
            </th>
            <th class="sortable" @click="sortBy('input')" :class="{ 'sorted': sortField === 'input' }">
              输入内容
              <span class="sort-indicator">
                <i v-if="sortField === 'input'" :class="sortOrder === 'asc' ? 'arrow-up' : 'arrow-down'"></i>
                <i v-else class="arrow-default"></i>
              </span>
            </th>
            <th class="sortable" @click="sortBy('result')" :class="{ 'sorted': sortField === 'result' }">
              结果
              <span class="sort-indicator">
                <i v-if="sortField === 'result'" :class="sortOrder === 'asc' ? 'arrow-up' : 'arrow-down'"></i>
                <i v-else class="arrow-default"></i>
              </span>
            </th>
            <th v-if="category !== 'algorithm'">图片</th>
            <th v-if="category !== 'algorithm'">视频</th>
            <th class="sortable" @click="sortBy('comment')" :class="{ 'sorted': sortField === 'comment' }">
              备注
              <span class="sort-indicator">
                <i v-if="sortField === 'comment'" :class="sortOrder === 'asc' ? 'arrow-up' : 'arrow-down'"></i>
                <i v-else class="arrow-default"></i>
              </span>
            </th>
            <th class="sortable" @click="sortBy('datatime')" :class="{ 'sorted': sortField === 'datatime' }">
              创建时间
              <span class="sort-indicator">
                <i v-if="sortField === 'datatime'" :class="sortOrder === 'asc' ? 'arrow-up' : 'arrow-down'"></i>
                <i v-else class="arrow-default"></i>
              </span>
            </th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="record in filteredAndSortedRecords" :key="record.id">
            <td>{{ record.id }}</td>
            <td class="input-cell">{{ record.input }}</td>
            <td class="result-cell">{{ record.result }}</td>
            <td v-if="category !== 'algorithm'" class="media-cell">
              <div v-if="record.image" class="media-preview">
                <img :src="record.image" alt="预览图片" class="preview-image" @click="viewImage(record.image)">
                <a :href="record.image" target="_blank" class="media-link">查看</a>
              </div>
              <span v-else class="no-media">无</span>
            </td>
            <td v-if="category !== 'algorithm'" class="media-cell">
              <div v-if="record.video" class="media-preview">
                <video :src="record.video" class="preview-video" controls></video>
                <a :href="record.video" target="_blank" class="media-link">查看</a>
              </div>
              <span v-else class="no-media">无</span>
            </td>
            <td class="comment-cell">{{ record.comment }}</td>
            <td>{{ record.datatime }}</td>
            <td>
              <div class="action-buttons">
                <button class="btn-delete" @click="deleteRecord(record.id)" :disabled="loading">删除</button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="filteredAndSortedRecords.length === 0 && !loading" class="empty-state">
      <p v-if="searchKeyword">未找到匹配 "{{ searchKeyword }}" 的记录</p>
      <p v-else>暂无预测记录</p>
    </div>

    <div v-if="loading" class="loading-state">
      <p>加载中...</p>
    </div>

    <!-- 分页控件 -->
    <div v-if="totalCount > 0" class="pagination">
      <button class="btn-page" @click="goToPage(currentPage - 1)" :disabled="!hasPrevious || loading">
        上一页
      </button>
      <span class="page-info">
        第 {{ currentPage }} 页，共 {{ totalPages }} 页 (总计 {{ totalCount }} 条)
      </span>
      <button class="btn-page" @click="goToPage(currentPage + 1)" :disabled="!hasNext || loading">
        下一页
      </button>
    </div>

    <!-- 图片预览模态框 -->
    <div v-if="imageModalVisible" class="image-modal" @click="closeImageModal">
      <div class="modal-content" @click.stop>
        <img :src="selectedImage" alt="图片预览" class="modal-image">
        <button class="modal-close" @click="closeImageModal">×</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import http from '@/utils/http';

const category = "";

const records = ref([])
const loading = ref(false)
const currentPage = ref(1)
const totalCount = ref(0)
const nextUrl = ref(null)
const previousUrl = ref(null)
const imageModalVisible = ref(false)
const selectedImage = ref('')

// 排序相关状态
const sortField = ref('')
const sortOrder = ref('asc') // 'asc' 或 'desc'

// 搜索相关状态
const searchKeyword = ref('')

// 计算属性
const totalPages = computed(() => {
  return Math.ceil(totalCount.value / 10) // 假设每页10条
})

const hasNext = computed(() => {
  return nextUrl.value !== null
})

const hasPrevious = computed(() => {
  return previousUrl.value !== null
})

// 搜索过滤后的记录
const filteredRecords = computed(() => {
  if (!searchKeyword.value) {
    return records.value
  }

  const keyword = searchKeyword.value.toLowerCase()
  return records.value.filter(record => {
    const inputMatch = String(record.input || '').toLowerCase().includes(keyword)
    const resultMatch = String(record.result || '').toLowerCase().includes(keyword)
    const commentMatch = String(record.comment || '').toLowerCase().includes(keyword)
    return inputMatch || resultMatch || commentMatch
  })
})

// 排序并搜索后的记录
const filteredAndSortedRecords = computed(() => {
  const recordsToSort = filteredRecords.value

  if (!sortField.value) {
    return recordsToSort
  }

  const sorted = [...recordsToSort].sort((a, b) => {
    let aValue = a[sortField.value]
    let bValue = b[sortField.value]

    // 处理空值
    if (aValue === null || aValue === undefined) aValue = ''
    if (bValue === null || bValue === undefined) bValue = ''

    // 根据字段类型进行不同的处理
    if (sortField.value === 'id') {
      // ID字段按数字排序
      aValue = Number(aValue) || 0
      bValue = Number(bValue) || 0
    } else if (sortField.value === 'datatime') {
      // 时间字段转换为Date对象进行比较
      aValue = new Date(aValue)
      bValue = new Date(bValue)
    } else {
      // 其他字段（input, result, comment）转换为字符串进行比较
      aValue = String(aValue).toLowerCase()
      bValue = String(bValue).toLowerCase()
    }

    let comparison = 0
    if (aValue > bValue) {
      comparison = 1
    } else if (aValue < bValue) {
      comparison = -1
    }

    return sortOrder.value === 'asc' ? comparison : -comparison
  })

  return sorted
})

// 排序函数
const sortBy = (field) => {
  if (sortField.value === field) {
    // 如果点击的是当前排序字段，切换排序顺序
    sortOrder.value = sortOrder.value === 'asc' ? 'desc' : 'asc'
  } else {
    // 如果点击的是新字段，设置为该字段并默认升序
    sortField.value = field
    sortOrder.value = 'asc'
  }
}

// 搜索功能
const onSearch = () => {
  // 搜索是在本地数据中进行，不需要重新请求服务器
  console.log('搜索关键词:', searchKeyword.value)
}

const clearSearch = () => {
  searchKeyword.value = ''
  console.log('清除搜索')
}

// 获取数据
const fetchData = async (page = 1) => {
  loading.value = true
  try {
    const response = await http.get(`/api/history/history/?page=${page}`, {
      headers: {
        'accept': 'application/json'
      }
    })

    if (response.data) {
      totalCount.value = response.data.count
      nextUrl.value = response.data.next
      previousUrl.value = response.data.previous

      if (response.data.results && response.data.results.code === 0) {
        records.value = response.data.results.data
      } else {
        console.error('API返回错误:', response.data.results?.message)
        records.value = []
      }
    }
  } catch (error) {
    console.error('获取历史记录失败:', error)
    records.value = []
  } finally {
    loading.value = false
  }
}

// 刷新数据
const refreshData = () => {
  fetchData(currentPage.value)
}

// 删除记录
const deleteRecord = async (id) => {
  if (!confirm('确定要删除这条预测记录吗？')) {
    return
  }

  loading.value = true
  try {
    await http.delete(`/api/history/history/${id}/`, {
      headers: {
        'accept': 'application/json'
      }
    })

    // 删除成功后刷新数据
    await fetchData(currentPage.value)
    console.log('删除成功')
  } catch (error) {
    console.error('删除失败:', error)
    alert('删除失败，请重试')
  } finally {
    loading.value = false
  }
}

// 分页导航
const goToPage = (page) => {
  if (page >= 1 && page <= totalPages.value) {
    currentPage.value = page
    fetchData(page)
  }
}

// 图片预览功能
const viewImage = (imageUrl) => {
  selectedImage.value = imageUrl
  imageModalVisible.value = true
}

const closeImageModal = () => {
  imageModalVisible.value = false
  selectedImage.value = ''
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.history-view {
  padding: 24px 28px;
  height: 100%;
  overflow-y: auto;
}

/* ===== HEADER ===== */
.view-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 28px;
}

.view-header h3 {
  margin: 0;
  font-size: 1.3rem;
  font-weight: 600;
  color: var(--color-text-primary);
  letter-spacing: -0.02em;
}

.header-actions {
  display: flex;
  gap: 12px;
  align-items: center;
}

.btn-refresh {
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

.btn-refresh:hover {
  background: var(--color-accent-hover);
  box-shadow: var(--shadow-glow);
  transform: translateY(-1px);
}

/* ===== TABLE ===== */
.history-table {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  overflow: hidden;
  margin-bottom: 20px;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  padding: 14px 20px;
  text-align: left;
  border-bottom: 1px solid var(--color-border);
}

th {
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.06em;
  background: var(--color-bg-tertiary);
}

td {
  font-size: 0.85rem;
  color: var(--color-text-primary);
}

tbody tr:last-child td {
  border-bottom: none;
}

tbody tr {
  transition: background var(--transition-fast);
}

tbody tr:hover {
  background: var(--color-highlight-row);
}

.input-cell,
.result-cell,
.comment-cell {
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  word-break: break-all;
  color: var(--color-text-secondary);
}

/* ===== SORT ===== */
.sortable {
  cursor: pointer;
  user-select: none;
  transition: color var(--transition-fast);
}

.sortable:hover {
  color: var(--color-text-primary);
}

.sortable.sorted {
  color: var(--color-accent);
}

.sort-indicator {
  display: inline-block;
  margin-left: 6px;
  width: 10px;
  text-align: center;
}

.arrow-up,
.arrow-down,
.arrow-default {
  display: inline-block;
  width: 0;
  height: 0;
  vertical-align: middle;
}

.arrow-up {
  border-left: 5px solid transparent;
  border-right: 5px solid transparent;
  border-bottom: 6px solid var(--color-accent);
}

.arrow-down {
  border-left: 5px solid transparent;
  border-right: 5px solid transparent;
  border-top: 6px solid var(--color-accent);
}

.arrow-default {
  border-left: 4px solid transparent;
  border-right: 4px solid transparent;
  border-top: 5px solid var(--color-text-muted);
  opacity: 0.4;
}

/* ===== MEDIA ===== */
.media-cell {
  max-width: 150px;
}

.media-preview {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}

.preview-image {
  width: 72px;
  height: 54px;
  object-fit: cover;
  border-radius: var(--radius-sm);
  cursor: pointer;
  border: 1px solid var(--color-border);
  transition: opacity var(--transition-fast);
}

.preview-image:hover {
  opacity: 0.8;
}

.preview-video {
  width: 110px;
  height: 72px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--color-border);
}

.media-link {
  font-size: 0.7rem;
  color: var(--color-text-muted);
  text-decoration: none;
  transition: color var(--transition-fast);
}

.media-link:hover {
  color: var(--color-accent);
}

.no-media {
  color: var(--color-text-muted);
  font-style: italic;
  font-size: 0.8rem;
}

/* ===== ACTIONS ===== */
.action-buttons {
  display: flex;
  gap: 6px;
}

.btn-delete {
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

.btn-delete:hover:not(:disabled) {
  border-color: rgba(239, 83, 80, 0.4);
  background: rgba(239, 83, 80, 0.08);
  color: var(--color-error);
}

.btn-delete:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

/* ===== EMPTY & LOADING ===== */
.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: var(--color-text-muted);
  font-size: 0.9rem;
}

.loading-state {
  text-align: center;
  padding: 60px 20px;
  color: var(--color-text-muted);
  font-size: 0.9rem;
}

/* ===== PAGINATION ===== */
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
  padding: 12px 0;
}

.btn-page {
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

.btn-page:hover:not(:disabled) {
  border-color: var(--color-border-hover);
  color: var(--color-text-primary);
}

.btn-page:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.page-info {
  color: var(--color-text-muted);
  font-size: 0.85rem;
}

/* ===== SEARCH ===== */
.search-container {
  display: flex;
  align-items: center;
}

.search-input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.search-icon {
  position: absolute;
  left: 12px;
  color: var(--color-text-muted);
  pointer-events: none;
}

.search-input {
  width: 250px;
  padding: 9px 12px 9px 38px;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  font-family: var(--font-sans);
  font-size: 0.8rem;
  color: var(--color-text-primary);
  outline: none;
  transition: all var(--transition-fast);
}

.search-input:focus {
  border-color: var(--color-border-active);
  box-shadow: 0 0 0 3px var(--color-accent-soft);
}

.search-input::placeholder {
  color: var(--color-text-muted);
}

.clear-search {
  position: absolute;
  right: 8px;
  background: none;
  border: none;
  color: var(--color-text-muted);
  font-size: 16px;
  cursor: pointer;
  padding: 0;
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: all var(--transition-fast);
}

.clear-search:hover {
  background: var(--color-bg-tertiary);
  color: var(--color-text-secondary);
}

.search-info {
  text-align: center;
  margin-bottom: 16px;
  color: var(--color-text-muted);
  font-size: 0.8rem;
}

/* ===== IMAGE MODAL ===== */
.image-modal {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.8);
  backdrop-filter: blur(8px);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  position: relative;
  max-width: 90%;
  max-height: 90%;
}

.modal-image {
  max-width: 100%;
  max-height: 90vh;
  border-radius: var(--radius-lg);
}

.modal-close {
  position: absolute;
  top: -36px;
  right: 0;
  background: none;
  border: none;
  color: rgba(255, 255, 255, 0.7);
  font-size: 28px;
  cursor: pointer;
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: all var(--transition-fast);
}

.modal-close:hover {
  background: rgba(255, 255, 255, 0.1);
  color: white;
}

/* ===== RESPONSIVE ===== */
@media (max-width: 1200px) {
  .input-cell,
  .result-cell {
    max-width: 140px;
  }
}

@media (max-width: 768px) {
  .history-table {
    overflow-x: auto;
  }

  table {
    min-width: 720px;
  }

  .history-view {
    padding: 16px;
  }
}

.history-view::-webkit-scrollbar {
  width: 6px;
}
.history-view::-webkit-scrollbar-thumb {
  background: var(--color-border);
  border-radius: 3px;
}
.history-view::-webkit-scrollbar-track {
  background: transparent;
}
</style>