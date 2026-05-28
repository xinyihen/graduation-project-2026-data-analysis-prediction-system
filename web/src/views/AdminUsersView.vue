<template>
  <div class="users-view">
    <!-- Header -->
    <div class="section-header">
      <h3>用户管理</h3>
      <div class="header-actions">
        <div class="search-box">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg>
          <input type="text" v-model="searchKeyword" placeholder="搜索用户名或邮箱..." @input="handleSearch" />
        </div>
        <button v-if="canManageUsers" class="add-btn" @click="showAddUser = true">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
          添加用户
        </button>
      </div>
    </div>

    <!-- Stats -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon stat-icon--total">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 00-3-3.87"/><path d="M16 3.13a4 4 0 010 7.75"/></svg>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ filteredUsers.length }}</span>
          <span class="stat-label">总用户数</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon stat-icon--admin">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ adminCount }}</span>
          <span class="stat-label">管理员</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon stat-icon--user">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ userCount }}</span>
          <span class="stat-label">用户</span>
        </div>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="loading-state">
      <div class="loading-spinner"></div>
      <p>加载中...</p>
    </div>

    <!-- Table -->
    <div v-else class="table-wrapper">
      <table class="users-table">
        <thead>
          <tr>
            <th>用户ID</th>
            <th>用户名</th>
            <th>邮箱</th>
            <th>角色</th>
            <th>创建时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in paginatedUsers" :key="user.id">
            <td class="cell-id">#{{ user.id }}</td>
            <td>
              <div class="user-cell">
                <div class="user-avatar">{{ user.username.charAt(0).toUpperCase() }}</div>
                <span>{{ user.username }}</span>
              </div>
            </td>
            <td class="cell-muted">{{ user.email || '未设置' }}</td>
            <td>
              <span class="role-badge" :class="'role-' + user.role">{{ getRoleLabel(user.role) }}</span>
            </td>
            <td class="cell-muted">{{ formatDate(user.create_time) }}</td>
            <td>
              <div class="action-group">
                <button v-if="canManageUsers" class="action-btn action-btn--edit" @click="editUser(user)">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
                  编辑
                </button>
                <button v-if="canManageUsers" class="action-btn action-btn--delete" @click="deleteUser(user)"
                  :disabled="user.id === currentUserId">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2"/></svg>
                  删除
                </button>
                <span v-if="!canManageUsers" class="no-permission">无权限</span>
              </div>
            </td>
          </tr>
          <tr v-if="filteredUsers.length === 0">
            <td colspan="6" class="empty-row">暂无数据</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Pagination -->
    <div class="pagination" v-if="!loading && totalPages > 1">
      <button class="page-btn" :disabled="currentPage === 1" @click="currentPage--">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m15 18-6-6 6-6"/></svg>
        上一页
      </button>
      <div class="page-numbers">
        <button v-for="p in visiblePages" :key="p"
          :class="['page-num', { active: p === currentPage }]"
          @click="currentPage = p">{{ p }}</button>
      </div>
      <button class="page-btn" :disabled="currentPage === totalPages" @click="currentPage++">
        下一页
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m9 18 6-6-6-6"/></svg>
      </button>
    </div>

    <!-- Add Modal -->
    <div v-if="showAddUser" class="modal-overlay" @click="showAddUser = false">
      <div class="modal-panel" @click.stop>
        <div class="modal-header">
          <div class="modal-header-icon">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
          </div>
          <div class="modal-header-text">
            <h4>添加新用户</h4>
            <p>填写用户信息以创建新账户</p>
          </div>
          <button class="modal-close" @click="showAddUser = false">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
          </button>
        </div>
        <div class="modal-body">
          <div class="field-group">
            <label>用户名</label>
            <input type="text" v-model="newUser.username" placeholder="请输入用户名" />
          </div>
          <div class="field-group">
            <label>邮箱</label>
            <input type="email" v-model="newUser.email" placeholder="请输入邮箱" />
          </div>
          <div class="field-group">
            <label>角色</label>
            <div class="role-selector">
              <button v-for="role in roles" :key="role.role"
                :class="['role-chip', { active: newUser.role === role.role }]"
                @click="newUser.role = role.role">
                <span class="role-dot"></span>
                {{ role.display_name }}
              </button>
            </div>
          </div>
          <div class="field-group">
            <label>初始密码</label>
            <input type="password" v-model="newUser.password" placeholder="请输入初始密码" />
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn--ghost" @click="showAddUser = false">取消</button>
          <button class="btn btn--primary" @click="addUser" :disabled="isSubmitting">
            <span v-if="isSubmitting" class="btn-spinner"></span>
            {{ isSubmitting ? '添加中...' : '确认添加' }}
          </button>
        </div>
      </div>
    </div>

    <!-- Edit Modal -->
    <div v-if="showEditUser" class="modal-overlay" @click="showEditUser = false">
      <div class="modal-panel" @click.stop>
        <div class="modal-header">
          <div class="modal-header-icon modal-header-icon--edit">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
          </div>
          <div class="modal-header-text">
            <h4>编辑用户</h4>
            <p>修改用户信息</p>
          </div>
          <button class="modal-close" @click="showEditUser = false">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
          </button>
        </div>
        <div class="modal-body">
          <div class="field-group">
            <label>用户名</label>
            <input type="text" v-model="editingUser.username" placeholder="请输入用户名" />
          </div>
          <div class="field-group">
            <label>邮箱</label>
            <input type="email" v-model="editingUser.email" placeholder="请输入邮箱" />
          </div>
          <div class="field-group">
            <label>角色</label>
            <div class="role-selector">
              <button v-for="role in roles" :key="role.role"
                :class="['role-chip', { active: editingUser.role === role.role }]"
                @click="editingUser.role = role.role">
                <span class="role-dot"></span>
                {{ role.display_name }}
              </button>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn--ghost" @click="showEditUser = false">取消</button>
          <button class="btn btn--primary" @click="updateUser" :disabled="isSubmitting">
            <span v-if="isSubmitting" class="btn-spinner"></span>
            {{ isSubmitting ? '更新中...' : '确认更新' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '@/stores/userStore'
import http from '@/utils/http'

const userStore = useUserStore()

const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const showAddUser = ref(false)
const showEditUser = ref(false)
const loading = ref(false)
const isSubmitting = ref(false)
const users = ref([])

const currentUserId = computed(() => userStore.userId)
const canManageUsers = computed(() => userStore.userRole === 'admin')

const roles = [
  { role: 'admin', display_name: '管理员' },
  { role: 'user', display_name: '用户' }
]

const newUser = ref({
  username: '',
  email: '',
  role: 'user',
  password: ''
})

const editingUser = ref({
  id: null,
  username: '',
  email: '',
  role: 'user'
})

const filteredUsers = computed(() => {
  if (!searchKeyword.value) return users.value
  const kw = searchKeyword.value.toLowerCase()
  return users.value.filter(user =>
    user.username.toLowerCase().includes(kw) ||
    (user.email && user.email.toLowerCase().includes(kw))
  )
})

const totalPages = computed(() => {
  return Math.ceil(filteredUsers.value.length / pageSize.value)
})

const paginatedUsers = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  return filteredUsers.value.slice(start, start + pageSize.value)
})

const adminCount = computed(() => users.value.filter(u => u.role === 'admin').length)
const userCount = computed(() => users.value.filter(u => u.role === 'user').length)

const visiblePages = computed(() => {
  const total = totalPages.value
  const cur = currentPage.value
  if (total <= 7) return Array.from({ length: total }, (_, i) => i + 1)
  if (cur <= 3) return [1, 2, 3, 4, '...', total]
  if (cur >= total - 2) return [1, '...', total - 3, total - 2, total - 1, total]
  return [1, '...', cur - 1, cur, cur + 1, '...', total]
})

const fetchUsers = async () => {
  try {
    loading.value = true
    const response = await http.get('/api/users/users/')
    if (response.data.code === 0) {
      users.value = response.data.data
    } else {
      console.error('获取用户列表失败:', response.data.message)
    }
  } catch (error) {
    console.error('获取用户列表失败:', error)
  } finally {
    loading.value = false
  }
}

const createUser = async (userData) => {
  const response = await http.post('/api/users/users/', userData)
  if (response.data.code === 0) return response.data.data
  throw new Error(response.data.message)
}

const updateUserData = async (userId, userData) => {
  const response = await http.put(`/api/users/users/${userId}/`, userData)
  return response.data
}

const deleteUserData = async (userId) => {
  await http.delete(`/api/users/users/${userId}/`)
}

const handleSearch = () => { currentPage.value = 1 }

const getRoleLabel = (role) => {
  const roleObj = roles.find(r => r.role === role)
  return roleObj ? roleObj.display_name : role
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString('zh-CN', {
    year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit'
  })
}

const editUser = (user) => {
  editingUser.value = {
    id: user.id,
    username: user.username,
    email: user.email || '',
    role: user.role
  }
  showEditUser.value = true
}

const deleteUser = async (user) => {
  if (user.id === currentUserId.value) {
    alert('不能删除当前登录的用户')
    return
  }
  if (confirm(`确定要删除用户 ${user.username} 吗？此操作不可恢复！`)) {
    try {
      await deleteUserData(user.id)
      await fetchUsers()
    } catch (error) {
      console.error('删除用户失败:', error)
      alert('删除用户失败，请稍后重试')
    }
  }
}

const addUser = async () => {
  if (!newUser.value.username || !newUser.value.email || !newUser.value.password) {
    alert('请填写完整信息')
    return
  }
  try {
    isSubmitting.value = true
    await createUser({
      username: newUser.value.username,
      email: newUser.value.email,
      password: newUser.value.password,
      role: newUser.value.role
    })
    newUser.value = { username: '', email: '', role: 'user', password: '' }
    showAddUser.value = false
    await fetchUsers()
  } catch (error) {
    console.error('添加用户失败:', error)
    alert('添加用户失败: ' + (error.response?.data?.message || error.message || '请稍后重试'))
  } finally {
    isSubmitting.value = false
  }
}

const updateUser = async () => {
  if (!editingUser.value.username || !editingUser.value.email) {
    alert('请填写完整信息')
    return
  }
  try {
    isSubmitting.value = true
    await updateUserData(editingUser.value.id, {
      username: editingUser.value.username,
      email: editingUser.value.email,
      role: editingUser.value.role
    })
    showEditUser.value = false
    await fetchUsers()
  } catch (error) {
    console.error('更新用户失败:', error)
    alert('更新用户失败: ' + (error.response?.data?.message || error.message || '请稍后重试'))
  } finally {
    isSubmitting.value = false
  }
}

onMounted(() => {
  fetchUsers()
})
</script>

<style scoped>
.users-view {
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

/* ===== STATS ===== */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 28px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  transition: all var(--transition-base);
}

.stat-card:hover {
  border-color: var(--color-border-hover);
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.stat-icon {
  width: 44px;
  height: 44px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-icon--total {
  background: var(--color-accent-soft);
  color: var(--color-accent);
}

.stat-icon--admin {
  background: rgba(255, 167, 38, 0.12);
  color: var(--color-warning);
}

.stat-icon--user {
  background: rgba(102, 187, 106, 0.12);
  color: var(--color-success);
}

.stat-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.stat-value {
  font-size: 1.5rem;
  font-weight: 700;
  font-family: var(--font-mono);
  color: var(--color-text-primary);
  letter-spacing: -0.02em;
  line-height: 1;
}

.stat-label {
  font-size: 0.8rem;
  color: var(--color-text-muted);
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

.users-table {
  width: 100%;
  border-collapse: collapse;
}

.users-table th {
  padding: 14px 20px;
  text-align: left;
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.06em;
  background: var(--color-bg-tertiary);
  border-bottom: 1px solid var(--color-border);
}

.users-table td {
  padding: 14px 20px;
  font-size: 0.85rem;
  color: var(--color-text-primary);
  border-bottom: 1px solid var(--color-border);
}

.users-table tr:last-child td {
  border-bottom: none;
}

.users-table tbody tr {
  transition: background var(--transition-fast);
}

.users-table tbody tr:hover {
  background: var(--color-highlight-row);
}

.cell-id {
  color: var(--color-text-muted) !important;
  font-family: var(--font-mono);
  font-size: 0.8rem !important;
}

.cell-muted {
  color: var(--color-text-secondary) !important;
}

.user-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--color-accent);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.8rem;
  font-weight: 600;
  color: #FFFFFF;
  flex-shrink: 0;
}

/* ===== ROLE BADGES ===== */
.role-badge {
  display: inline-flex;
  padding: 4px 12px;
  border-radius: 100px;
  font-size: 0.75rem;
  font-weight: 500;
}

.role-admin {
  background: var(--color-accent-soft);
  color: var(--color-accent);
  border: 1px solid var(--color-accent-soft);
}

.role-super_admin {
  background: rgba(48, 209, 88, 0.1);
  color: var(--color-success);
  border: 1px solid rgba(48, 209, 88, 0.15);
}

.role-user {
  background: var(--color-bg-tertiary);
  color: var(--color-text-secondary);
  border: 1px solid var(--color-border);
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
}

.action-btn:hover:not(:disabled) {
  border-color: var(--color-border-hover);
  color: var(--color-text-primary);
}

.action-btn--edit:hover:not(:disabled) {
  border-color: var(--color-accent);
  background: var(--color-accent-soft);
  color: var(--color-accent);
}

.action-btn--delete:hover:not(:disabled) {
  border-color: rgba(239, 83, 80, 0.4);
  background: rgba(239, 83, 80, 0.1);
  color: var(--color-error);
}

.action-btn:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.no-permission {
  font-size: 0.75rem;
  color: var(--color-text-muted);
}

.empty-row {
  text-align: center !important;
  color: var(--color-text-muted) !important;
  padding: 48px 20px !important;
  font-size: 0.85rem;
}

/* ===== PAGINATION ===== */
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 8px;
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
  gap: 4px;
}

.page-num {
  min-width: 34px;
  height: 34px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid var(--color-border);
  background: rgba(255, 255, 255, 0.04);
  color: var(--color-text-secondary);
  border-radius: var(--radius-sm);
  font-family: var(--font-sans);
  font-size: 0.8rem;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.page-num:hover {
  border-color: var(--color-border-hover);
  color: var(--color-text-primary);
}

.page-num.active {
  border-color: var(--color-border-active);
  background: var(--color-accent-soft);
  color: var(--color-accent);
  font-weight: 600;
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
  width: 480px;
  max-width: 90vw;
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(32px);
  -webkit-backdrop-filter: blur(32px);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg);
  overflow: hidden;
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
  background: rgba(255, 167, 38, 0.12);
  color: var(--color-warning);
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

.role-selector {
  display: flex;
  gap: 8px;
}

.role-chip {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  font-family: var(--font-sans);
  font-size: 0.85rem;
  font-weight: 500;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.role-chip:hover {
  border-color: var(--color-border-hover);
}

.role-chip.active {
  border-color: var(--color-border-active);
  background: var(--color-accent-soft);
  color: var(--color-accent);
}

.role-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--color-text-muted);
  transition: all var(--transition-fast);
}

.role-chip.active .role-dot {
  background: var(--color-accent);
  box-shadow: 0 0 8px var(--color-accent-glow);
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

.btn--primary:hover:not(:disabled) {
  background: var(--color-accent-hover);
  box-shadow: var(--shadow-glow);
  transform: translateY(-1px);
}

.btn--primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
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

.btn-spinner {
  width: 14px;
  height: 14px;
  border: 2px solid var(--color-border);
  border-top: 2px solid var(--color-accent);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

/* ===== SCROLL ===== */
.users-view::-webkit-scrollbar {
  width: 6px;
}
.users-view::-webkit-scrollbar-thumb {
  background: var(--color-border);
  border-radius: 3px;
}
.users-view::-webkit-scrollbar-track {
  background: transparent;
}
</style>
