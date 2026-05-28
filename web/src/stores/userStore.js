import { ref } from 'vue'
import { defineStore } from 'pinia'

export const useUserStore = defineStore('user', () => {
  const username = ref('')
  const userId = ref(null)
  const userRole = ref('')
  const userPermissions = ref([])
  const isAuthenticated = ref(false)
  const avatar = ref('')
  
  function setUsername(name) {
    username.value = name
    // 同步到localStorage
    localStorage.setItem('username', name)
  }

  function setUserId(id) {
    userId.value = id
    isAuthenticated.value = !!id
    // 同步到localStorage
    if (id) {
      localStorage.setItem('userId', id)
    } else {
      localStorage.removeItem('userId')
    }
  }

  function setUserRole(role) {
    userRole.value = role
    // 同步到localStorage
    localStorage.setItem('userRole', role)
  }

  function setUserPermissions(permissions) {
    userPermissions.value = permissions
    // 同步到localStorage
    localStorage.setItem('userPermissions', JSON.stringify(permissions))
  }

  function setAvatar(avatarData) {
    avatar.value = avatarData
    // 同步到localStorage (按用户ID存储)
    if (userId.value) {
      localStorage.setItem(`user_avatar_${userId.value}`, avatarData)
    }
  }

  function logout() {
    // 清理头像缓存
    if (userId.value) {
      localStorage.removeItem(`user_avatar_${userId.value}`)
    }
    
    username.value = ''
    userId.value = null
    userRole.value = ''
    userPermissions.value = []
    isAuthenticated.value = false
    avatar.value = ''
    localStorage.removeItem('userId')
    localStorage.removeItem('username')
    localStorage.removeItem('userRole')
    localStorage.removeItem('userPermissions')
    localStorage.removeItem('sessionId')
  }

  // Initialize from localStorage if sessionId exists
  const storedSessionId = localStorage.getItem('sessionId')
  const storedUsername = localStorage.getItem('username')
  const storedUserId = localStorage.getItem('userId')
  const storedRole = localStorage.getItem('userRole')
  const storedPermissions = localStorage.getItem('userPermissions')
  
  if (storedSessionId && storedUserId) {
    username.value = storedUsername || ''
    userId.value = storedUserId
    isAuthenticated.value = true
    
    // 加载头像
    const storedAvatar = localStorage.getItem(`user_avatar_${storedUserId}`)
    if (storedAvatar) {
      avatar.value = storedAvatar
    }
  }
  
  if (storedRole) {
    userRole.value = storedRole
  }

  if (storedPermissions) {
    userPermissions.value = JSON.parse(storedPermissions)
  }

  return { 
    username,
    userId,
    userRole,
    userPermissions,
    isAuthenticated,
    avatar,
    setUsername,
    setUserId,
    setUserRole,
    setUserPermissions,
    setAvatar,
    logout
  }
}) 