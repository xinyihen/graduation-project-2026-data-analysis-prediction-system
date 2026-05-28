<template>
  <div class="admin">
    <!-- UnicornStudio animation background -->
    <div style="position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 0; pointer-events: none; overflow: hidden;" data-us-project="fVeXHEobUFrYu0BcGBGp"></div>
    <!-- Dark overlay for text readability -->
    <div style="position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 1; pointer-events: none; background: rgba(0,0,0,0.35);"></div>
    <!-- Sidebar -->
    <aside class="sidebar">
      <div class="sidebar-header">
        <div class="sidebar-brand">
          <span class="sidebar-brand-dot"></span>
          <div class="sidebar-brand-text">
            <h3>Analysis</h3>
            <span>管理控制台</span>
          </div>
        </div>
      </div>

      <div class="sidebar-user">
        <div class="sidebar-user-avatar">
          {{ userStore.username?.charAt(0)?.toUpperCase() || 'A' }}
        </div>
        <div class="sidebar-user-info">
          <div class="sidebar-user-name">{{ userStore.username || 'Admin' }}</div>
          <div class="sidebar-user-role">超级管理员</div>
        </div>
      </div>

      <nav class="sidebar-nav">
        <div class="sidebar-nav-label">导航</div>
        <ul class="sidebar-menu">
          <li
            v-for="item in adminMenuItems"
            :key="item.key"
            :class="{ active: currentTab === item.key }"
            @click="currentTab = item.key"
          >
            <span class="sidebar-menu-icon">
              <svg v-if="item.icon === 'user'" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
              <svg v-else-if="item.icon === 'database'" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>
              <svg v-else-if="item.icon === 'chart'" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>
            </span>
            <span class="sidebar-menu-text">{{ item.title }}</span>
          </li>
        </ul>
      </nav>

      <div class="sidebar-footer">
        <button class="sidebar-footer-btn" @click="goBack">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="m15 18-6-6 6-6"/></svg>
          返回首页
        </button>
        <button class="sidebar-footer-btn sidebar-footer-btn--danger" @click="handleLogout">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
          退出
        </button>
      </div>
    </aside>

    <!-- Main -->
    <div class="admin-main">
      <header class="admin-bar">
        <div class="admin-bar-title">{{ getCurrentTabTitle() }}</div>
        <div class="admin-bar-right">
          <div class="admin-bar-avatar">
            {{ userStore.username?.charAt(0)?.toUpperCase() || 'A' }}
          </div>
        </div>
      </header>

      <div class="admin-content">
        <component :is="currentComponent" v-if="currentComponent" />
      </div>
    </div>
  </div>
</template>

<script setup>
  import { ref, computed, onMounted, watch, markRaw } from 'vue'
  import { useRouter } from 'vue-router'
  import { useUserStore } from '@/stores/userStore'

  const adminComponents = import.meta.glob('@/views/Admin*View.vue', { eager: false });
  const loadedComponents = ref({});

  const router = useRouter();
  const userStore = useUserStore();

  const currentTab = ref('');

  const menu = [
    { title: 'users', description: '用户管理', icon: 'user' },
    { title: 'dataset', description: '数据集', icon: 'database' },
    { title: 'history', description: '模型预测', icon: 'chart' }
  ];

  const functions = [];
  const page = [];

  const menuItems = computed(() => {
    const allItems = [...menu, ...functions, ...page];
    return allItems
      .filter(item => userStore.userPermissions.includes(item.title))
      .map(item => ({
        key: item.title,
        title: item.description,
        icon: item.icon,
        component: getComponentName(item.title)
      }));
  });

  const adminMenuItems = computed(() => menuItems.value);

  const toCamelCase = (text) => {
    if (!text) return "";
    return text.split('_').map(word => word.charAt(0).toUpperCase() + word.slice(1)).join('');
  };

  const generateComponentKey = (title) => {
    const camelCaseTitle = toCamelCase(title);
    const componentName = 'Admin' + camelCaseTitle + 'View';
    return `/src/views/${componentName}.vue`;
  };

  const loadComponent = async (componentName) => {
    try {
      const componentKey = generateComponentKey(componentName);
      const camelCaseTitle = toCamelCase(componentName);

      const possibleKeys = [
        componentKey,
        `@/views/Admin${camelCaseTitle}View.vue`,
        `/src/views/Admin${camelCaseTitle}View.vue`
      ];

      for (const key of possibleKeys) {
        if (adminComponents[key]) {
          const module = await adminComponents[key]();
          loadedComponents.value[componentName] = markRaw(module.default);
          return module.default;
        }
      }

      console.error(`未找到组件: ${componentName}`);
      return null;
    } catch (error) {
      console.error(`加载组件失败 ${componentName}:`, error);
      return null;
    }
  };

  const getComponentName = (title) => {
    const camelCaseTitle = toCamelCase(title);
    return 'Admin' + camelCaseTitle + 'View'
  }

  const currentComponent = computed(() => {
    return loadedComponents.value[currentTab.value];
  });

  watch(currentTab, async (newValue) => {
    if (newValue && !loadedComponents.value[newValue]) {
      const component = await loadComponent(newValue);
      if (component) {
        loadedComponents.value = { ...loadedComponents.value };
      }
    }
  });

  onMounted(async () => {
    // UnicornStudio self-loading script
    !function(){var u=window.UnicornStudio;if(u&&u.init){if(document.readyState==="loading"){document.addEventListener("DOMContentLoaded",function(){u.init()})}else{u.init()}}else{window.UnicornStudio={isInitialized:!1};var i=document.createElement("script");i.src="https://cdn.jsdelivr.net/gh/hiunicornstudio/unicornstudio.js@v2.1.12/dist/unicornStudio.umd.js",i.onload=function(){if(document.readyState==="loading"){document.addEventListener("DOMContentLoaded",function(){UnicornStudio.init()})}else{UnicornStudio.init()}},(document.head||document.body).appendChild(i)}}();

    if (userStore.userPermissions.length === 0) {
      userStore.setUserPermissions(['users', 'dataset']);
    }

    if (menuItems.value.length > 0) {
      currentTab.value = menuItems.value[0].key
      await loadComponent(currentTab.value);
      loadedComponents.value = { ...loadedComponents.value };
    }
  })

  const getCurrentTabTitle = () => {
    const item = menuItems.value.find(item => item.key === currentTab.value)
    return item ? item.title : '管理面板'
  }

  const goBack = () => {
    router.push('/')
  }

  const handleLogout = () => {
    userStore.logout()
    router.push('/login')
  }
</script>

<style scoped>
/* ===== LAYOUT ===== */
.admin {
  height: 100vh;
  display: flex;
  position: relative;
  z-index: 2;
  background: transparent;
  color: var(--color-text-primary);
}

/* ===== SIDEBAR (Apple style) ===== */
.sidebar {
  width: 240px;
  background: rgba(0, 0, 0, 0.45);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border-right: 1px solid rgba(255, 255, 255, 0.08);
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  position: relative;
  z-index: 3;
}

.sidebar-header {
  padding: 20px 20px 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 10px;
}

.sidebar-brand-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--color-accent);
  flex-shrink: 0;
}

.sidebar-brand-text h3 {
  margin: 0;
  font-family: var(--font-display);
  font-size: 0.95rem;
  font-weight: 600;
  letter-spacing: -0.02em;
  color: #ffffff;
}

.sidebar-brand-text span {
  font-size: 0.65rem;
  color: rgba(255, 255, 255, 0.5);
}

/* ===== SIDEBAR USER ===== */
.sidebar-user {
  padding: 14px 20px;
  display: flex;
  align-items: center;
  gap: 10px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.sidebar-user-avatar {
  width: 34px;
  height: 34px;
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

.sidebar-user-info {
  flex: 1;
  min-width: 0;
}

.sidebar-user-name {
  font-size: 0.8rem;
  font-weight: 600;
  color: #ffffff;
  margin-bottom: 1px;
}

.sidebar-user-role {
  font-size: 0.7rem;
  color: rgba(255, 255, 255, 0.5);
}

/* ===== SIDEBAR NAV ===== */
.sidebar-nav {
  flex: 1;
  padding: 12px 0;
  overflow-y: auto;
}

.sidebar-nav-label {
  padding: 8px 20px;
  font-size: 0.6rem;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.4);
  text-transform: uppercase;
  letter-spacing: 0.08em;
}

.sidebar-menu {
  list-style: none;
  padding: 0;
  margin: 0;
}

.sidebar-menu li {
  margin: 2px 8px;
  padding: 9px 12px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
  display: flex;
  align-items: center;
  gap: 10px;
  color: rgba(255, 255, 255, 0.65);
  font-size: 0.82rem;
  font-weight: 500;
}

.sidebar-menu li:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #ffffff;
}

.sidebar-menu li.active {
  background: rgba(99, 102, 241, 0.25);
  color: #818cf8;
}

.sidebar-menu-icon {
  display: flex;
  align-items: center;
  width: 18px;
  text-align: center;
}

.sidebar-menu-text {
  flex: 1;
}

/* ===== SIDEBAR FOOTER ===== */
.sidebar-footer {
  padding: 12px 20px 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.sidebar-footer-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
  padding: 8px 12px;
  background: transparent;
  border: none;
  color: rgba(255, 255, 255, 0.5);
  font-family: var(--font-sans);
  font-size: 0.78rem;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.sidebar-footer-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: rgba(255, 255, 255, 0.8);
}

.sidebar-footer-btn--danger:hover {
  color: #ef4444;
  background: rgba(239, 68, 68, 0.15);
}

/* ===== ADMIN MAIN ===== */
.admin-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  min-width: 0;
  background: rgba(0, 0, 0, 0.3);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  position: relative;
  z-index: 3;
}

/* ===== TOP BAR ===== */
.admin-bar {
  height: 52px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  background: rgba(0, 0, 0, 0.25);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  flex-shrink: 0;
}

.admin-bar-title {
  font-size: 0.9rem;
  font-weight: 600;
  color: #ffffff;
}

.admin-bar-right {
  display: flex;
  align-items: center;
}

.admin-bar-avatar {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: var(--color-accent);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.7rem;
  font-weight: 600;
  color: #FFFFFF;
}

/* ===== CONTENT ===== */
.admin-content {
  flex: 1;
  overflow: hidden;
}

.admin-content > :deep(*) {
  height: 100%;
  overflow-y: auto;
  color: #ffffff;
}

/* ===== RESPONSIVE ===== */
@media (max-width: 768px) {
  .sidebar {
    width: 200px;
  }

  .admin-bar {
    padding: 0 16px;
  }
}

@media (max-width: 576px) {
  .admin {
    flex-direction: column;
  }

  .sidebar {
    width: 100%;
    height: auto;
    max-height: 180px;
    overflow-y: auto;
  }

  .sidebar-menu {
    display: flex;
    overflow-x: auto;
    padding: 0 8px;
  }

  .sidebar-menu li {
    margin: 0 4px;
    white-space: nowrap;
    flex-shrink: 0;
  }

  .sidebar-footer {
    display: none;
  }

  .admin-bar {
    height: 48px;
    padding: 0 12px;
  }
}
</style>
