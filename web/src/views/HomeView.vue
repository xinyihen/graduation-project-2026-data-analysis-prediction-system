<template>
  <div class="home">
    <!-- UnicornStudio animation background -->
    <div style="position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 0; pointer-events: none; overflow: hidden;" data-us-project="fVeXHEobUFrYu0BcGBGp"></div>
    <!-- Dark overlay for text readability -->
    <div style="position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 1; pointer-events: none; background: rgba(0,0,0,0.35);"></div>

    <!-- Apple-style navbar -->
    <header class="navbar">
      <div class="navbar-inner">
        <div class="navbar-left">
          <div class="brand">
            <span class="brand-dot"></span>
            <span class="brand-name">Analysis</span>
          </div>
          <nav class="nav-links">
            <button
              v-for="item in menuItems"
              :key="item.title"
              :class="['nav-link', { active: current === item.title }]"
              @click="current = item.title"
            >
              <span class="nav-link-text">{{ item.description }}</span>
            </button>
          </nav>
        </div>

        <div class="navbar-right">
          <div class="user-chip">
            <div class="user-avatar">
              {{ userStore.username ? userStore.username.charAt(0).toUpperCase() : "A" }}
            </div>
            <span class="user-chip-name">{{ userStore.username || "管理员" }}</span>
            <svg class="user-chevron" width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
            <div class="user-dropdown">
              <button class="dropdown-item" @click="goToAdmin" v-if="userStore.userRole === 'admin'">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>
                后台管理
              </button>
              <button class="dropdown-item dropdown-item--danger" @click="handleLogout">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
                退出登录
              </button>
            </div>
          </div>
        </div>
      </div>
    </header>

    <!-- Main content -->
    <main class="main">
      <!-- Hero / Landing -->
      <div class="hero" v-if="!current">
        <div class="hero-content">
          <h1 class="hero-title">{{ topic }}</h1>
          <p class="hero-subtitle">智能数据分析与机器学习平台</p>
          <div class="hero-actions">
            <button class="btn-primary" @click="current = menuItems[0]?.title">
              开始分析
            </button>
          </div>

          <div class="hero-cards">
            <article class="hero-card" v-for="item in menuItems" :key="item.title" @click="current = item.title">
              <div class="hero-card-icon">
                <svg v-if="item.icon === 'analysis'" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M21 12a9 9 0 11-9-9"/><path d="M12 3v9l6.5 3.5"/><circle cx="12" cy="12" r="9"/></svg>
                <svg v-else-if="item.icon === 'predict'" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
                <svg v-else-if="item.icon === 'recommend'" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="12" y1="18" x2="12" y2="12"/><line x1="9" y1="15" x2="15" y2="15"/></svg>
                <svg v-else-if="item.icon === 'lstm'" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="4"/><line x1="12" y1="2" x2="12" y2="6"/><line x1="12" y1="18" x2="12" y2="22"/><line x1="2" y1="12" x2="6" y2="12"/><line x1="18" y1="12" x2="22" y2="12"/></svg>
              </div>
              <h3 class="hero-card-title">{{ item.description }}</h3>
            </article>
          </div>
        </div>
      </div>

      <!-- Dynamic component area -->
      <div class="component-area" v-if="currentComponent">
        <div class="component-area-body">
          <component :is="currentComponent" @back="current = null" />
        </div>
      </div>

      <!-- Loading state -->
      <div v-if="current && !currentComponent" class="loading-area">
        <div class="loading-spinner"></div>
        <p>加载中</p>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, shallowRef, onMounted, watch, markRaw, nextTick } from "vue";
import { useRouter } from "vue-router";
import { useUserStore } from "@/stores/userStore";

const topic = '基于 python 的抖音数据分析与可视化系统设计';
const loadedComponents = shallowRef({});

const menu = [
  { title: 'analysis', description: '数据分析', icon: 'analysis' },
  { title: 'predict', description: '模型预测', icon: 'predict' },
  { title: 'recommend', description: '视频推荐', icon: 'recommend' },
  { title: 'lstm_predict', description: 'LSTM预测', icon: 'lstm' }
];

const functions = [];
const page = [];

const homeComponents = import.meta.glob('@/views/Home*View.vue', { eager: false });
const pageComponents = import.meta.glob('@/views/Page*View.vue', { eager: false });

const userStore = useUserStore();

const menuItems = computed(() => {
  const allItems = [...menu, ...functions, ...page];
  return allItems.filter(item => userStore.userPermissions.includes(item.title));
});

const toCamelCase = (text) => {
  if (!text) return "";
  return text.split('_').map(word => word.charAt(0).toUpperCase() + word.slice(1)).join('');
};

const generateComponentKey = (title) => {
  const camelCaseTitle = toCamelCase(title);
  const componentName = 'Home' + camelCaseTitle + 'View';
  return `/src/views/${componentName}.vue`;
};

const loadComponent = async (componentName) => {
  try {
    const componentKey = generateComponentKey(componentName);
    const camelCaseTitle = toCamelCase(componentName);

    const possibleKeys = [
      componentKey,
      `@/views/Home${camelCaseTitle}View.vue`,
      `/src/views/Home${camelCaseTitle}View.vue`,
      `@/views/Home${componentName.charAt(0).toUpperCase() + componentName.slice(1)}View.vue`,
      `/src/views/Home${componentName.charAt(0).toUpperCase() + componentName.slice(1)}View.vue`
    ];

    for (const key of possibleKeys) {
      if (homeComponents[key]) {
        const module = await homeComponents[key]();
        loadedComponents.value[componentName] = markRaw(module.default);
        return module.default;
      }
    }

    for (const key of possibleKeys) {
      if (pageComponents[key]) {
        const module = await pageComponents[key]();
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

const currentComponent = computed(() => {
  return loadedComponents.value[current.value];
});

const current = ref("");
const router = useRouter();

watch(current, async (newValue) => {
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

  const allItems = [...menu, ...functions, ...page];
  const availableTitles = allItems.map(item => item.title);

  if (userStore.userPermissions.length === 0 ||
      !availableTitles.every(title => userStore.userPermissions.includes(title))) {
    userStore.setUserPermissions(availableTitles);
  }

  await nextTick();

  // 保持 current 为空以显示 hero 首页，用户点击导航时再切换
});

const handleLogout = () => {
  userStore.logout();
  router.push('/login');
};

const goToAdmin = () => {
  router.push('/admin');
};
</script>

<style scoped>
.home {
  width: 100%;
  min-height: 100vh;
  color: var(--color-text-primary);
  background: transparent;
  position: relative;
  z-index: 1;
}

/* ===== NAVBAR (Apple style) ===== */
.navbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  background: rgba(255, 255, 255, 0.02);
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.navbar-inner {
  width: 100%;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 40px;
}

.navbar-left {
  display: flex;
  align-items: center;
  gap: 48px;
  flex-shrink: 0;
}

.brand {
  display: flex;
  align-items: center;
  gap: 8px;
}

.brand-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--color-accent);
  flex-shrink: 0;
}

.brand-name {
  font-family: var(--font-display);
  font-size: 0.95rem;
  font-weight: 600;
  letter-spacing: -0.02em;
  color: var(--color-text-primary);
  text-shadow:
    0 0 3px rgba(255, 255, 255, 0.25),
    0 0 8px rgba(255, 255, 255, 0.04);
}

.nav-links {
  display: flex;
  gap: 4px;
}

.nav-link {
  padding: 8px 20px;
  border: none;
  background: transparent;
  color: #FFFFFF;
  font-family: var(--font-sans);
  font-size: 0.85rem;
  font-weight: 500;
  letter-spacing: 0.02em;
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.nav-link:hover {
  color: #FFFFFF;
  background: var(--color-bg-tertiary);
}

.nav-link.active {
  color: #FFFFFF;
  background: var(--color-accent-soft);
}

.navbar-right {
  display: flex;
  align-items: center;
}

.user-chip {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 3px 8px 3px 3px;
  border-radius: 100px;
  cursor: pointer;
  transition: all var(--transition-fast);
  position: relative;
  border: 1px solid transparent;
}

.user-chip:hover {
  background: var(--color-bg-tertiary);
  border-color: var(--color-border);
}

.user-avatar {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background: var(--color-accent);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.68rem;
  font-weight: 600;
  color: #FFFFFF;
  flex-shrink: 0;
}

.user-chip-name {
  font-size: 0.78rem;
  font-weight: 500;
  color: rgba(255,255,255,0.3);
  text-shadow:
    0 0 3px rgba(255, 255, 255, 0.25),
    0 0 8px rgba(255, 255, 255, 0.04);
}

.user-chevron {
  color: var(--color-text-muted);
}

.user-dropdown {
  position: absolute;
  top: calc(100% + 6px);
  right: 0;
  min-width: 150px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 4px;
  opacity: 0;
  visibility: hidden;
  transform: translateY(-6px);
  transition: all var(--transition-fast);
  box-shadow: var(--shadow-lg);
  z-index: 200;
}

.user-chip:hover .user-dropdown {
  opacity: 1;
  visibility: visible;
  transform: translateY(0);
}

.dropdown-item {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border: none;
  background: transparent;
  color: var(--color-text-secondary);
  font-family: var(--font-sans);
  font-size: 0.8rem;
  text-align: left;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.dropdown-item:hover {
  background: var(--color-accent-soft);
  color: var(--color-accent);
}

.dropdown-item--danger:hover {
  background: var(--color-error-soft);
  color: var(--color-error);
}

/* ===== MAIN ===== */
.main {
  padding-top: 60px;
  min-height: 100vh;
}

/* ===== HERO (Apple style) ===== */
.hero {
  min-height: calc(100vh - 60px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 100px 48px 60px;
  position: relative;
  z-index: 2;
}

.hero-content {
  max-width: 1200px;
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  position: relative;
  z-index: 2;
}

.hero-title {
  font-family: var(--font-display);
  font-size: 3.75rem;
  font-weight: 900;
  line-height: 1.1;
  letter-spacing: -0.04em;
  margin: 0 0 16px;
  max-width: 900px;
  color: #FFFFFF;
  text-shadow: 0 2px 20px rgba(0, 0, 0, 0.5);
}

.hero-subtitle {
  font-size: 0.95rem;
  color: rgba(255,255,255,0.7);
  letter-spacing: 0.6em;
  margin: 0 0 36px;
  line-height: 1.6;
  max-width: 600px;
  text-transform: uppercase;
  text-shadow: 0 2px 12px rgba(0, 0, 0, 0.4);
}

.hero-actions {
  display: flex;
  gap: 10px;
  justify-content: center;
  margin-bottom: 64px;
}

.btn-primary {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 12px 28px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: var(--radius-md);
  background: rgba(255, 255, 255, 0.08);
  color: #FFFFFF;
  font-family: var(--font-sans);
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
  text-shadow:
    0 0 3px rgba(255, 255, 255, 0.3),
    0 0 10px rgba(255, 255, 255, 0.06);
  backdrop-filter: blur(4px);
  -webkit-backdrop-filter: blur(4px);
}

.btn-primary:hover {
  background: rgba(255, 255, 255, 0.06);
  border-color: rgba(255, 255, 255, 0.15);
  box-shadow: 0 0 30px rgba(255, 255, 255, 0.06);
  transform: translateY(-2px);
}

/* ===== HERO CARDS (Apple product grid) ===== */
.hero-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  width: 100%;
  max-width: 900px;
}

.hero-card {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 14px;
  padding: 32px 28px 28px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: var(--radius-lg);
  transition: all var(--transition-base);
  cursor: pointer;
  text-align: left;
}

.hero-card:hover {
  border-color: rgba(255, 255, 255, 0.2);
  transform: translateY(-3px);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
}

.hero-card-icon {
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-md);
  background: rgba(255, 255, 255, 0.05);
  color: #FFFFFF;
}

.hero-card-icon svg {
  width: 22px;
  height: 22px;
  color: #FFFFFF;
  stroke: #FFFFFF;
}

.hero-card-title {
  font-size: 0.95rem;
  font-weight: 600;
  color: #FFFFFF;
  margin: 0;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.4);
}

/* ===== COMPONENT AREA ===== */
.component-area {
  height: calc(100vh - 60px);
  display: flex;
  flex-direction: column;
  position: relative;
  overflow: hidden;
}

.component-area-body {
  width: 100%;
  padding: 0;
  flex: 1;
  min-height: 0;
}

/* ===== LOADING ===== */
.loading-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  gap: 12px;
}

.loading-spinner {
  width: 22px;
  height: 22px;
  border: 1.5px solid var(--color-border);
  border-top: 1.5px solid var(--color-accent);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-area p {
  color: var(--color-text-muted);
  font-size: 0.85rem;
}

/* ===== RESPONSIVE ===== */
@media (max-width: 1024px) {
  .hero-cards {
    grid-template-columns: repeat(2, 1fr);
    max-width: 480px;
  }

  .hero-title {
    font-size: 2.2rem;
  }

  .navbar-inner {
    padding: 0 20px;
  }
}

@media (max-width: 768px) {
  .navbar-inner {
    padding: 0 16px;
  }

  .nav-links {
    gap: 0;
  }

  .nav-link {
    padding: 5px 8px;
    font-size: 0.76rem;
  }

  .hero {
    padding: 60px 16px;
  }

  .hero-title {
    font-size: 1.7rem;
  }

  .hero-cards {
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    max-width: 400px;
  }

  .component-area-body {
    padding: 16px;
  }
}

@media (max-width: 480px) {
  .hero-cards {
    grid-template-columns: 1fr;
    max-width: 280px;
  }

  .brand-name {
    display: none;
  }

  .hero-title {
    font-size: 1.4rem;
  }
}
</style>
