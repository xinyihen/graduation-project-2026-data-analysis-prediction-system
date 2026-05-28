<template>
  <div class="screen-wrapper">
    <FluidBackground />
    <div class="screen-container">
      <!-- Top header -->
      <div class="screen-header">
        <div class="header-brand">
          <span class="brand-mark"></span>
          <span class="brand-title">Analysis</span>
          <span class="brand-badge">LIVE</span>
        </div>
        <div class="header-time">
          <div class="time-value">{{ currentTime }}</div>
          <div class="date-value">{{ currentDate }}</div>
        </div>
        <div class="header-meta">
          <div class="meta-dot"></div>
          <span class="meta-text">实时监控中</span>
        </div>
      </div>

      <!-- Stats row -->
      <div class="stats-row">
        <div
          class="stat-card"
          v-for="(stat, index) in statsData"
          :key="index"
        >
          <div class="stat-icon" v-html="stat.icon"></div>
          <div class="stat-body">
            <div class="stat-value">{{ stat.value }}</div>
            <div class="stat-label">{{ stat.label }}</div>
          </div>
          <div class="stat-trend" :class="stat.trend >= 0 ? 'trend--up' : 'trend--down'">
            <svg v-if="stat.trend >= 0" width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="18 15 12 9 6 15"/></svg>
            <svg v-else width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="6 9 12 15 18 9"/></svg>
            {{ Math.abs(stat.trend) }}%
          </div>
        </div>
      </div>

      <!-- Charts grid: 2 rows x 3 cols -->
      <div class="charts-grid">
        <div
          class="chart-card"
          v-for="(chartData, index) in allCharts"
          :key="chartData.key"
        >
          <div class="chart-card-header">
            <span class="chart-card-icon" v-html="chartIcons[index]"></span>
            <span class="chart-card-title">{{ chartData.config.init_option.title.text }}</span>
          </div>
          <div class="chart-card-body">
            <component
              :is="chartData.component"
              :chart-config="chartData.config"
            />
          </div>
        </div>
      </div>

      <!-- Footer -->
      <div class="screen-footer">
        <div class="footer-item">
          <span class="footer-label">数据更新时间</span>
          <span class="footer-value">{{ updateTime }}</span>
        </div>
        <div class="footer-divider"></div>
        <div class="footer-item">
          <span class="footer-label">分析周期</span>
          <span class="footer-value">近30天</span>
        </div>
        <div class="footer-divider"></div>
        <div class="footer-item">
          <span class="footer-label">数据源</span>
          <span class="footer-value">抖音开放平台</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import FluidBackground from "./FluidBackground.vue";
import {
  ref,
  onMounted,
  onUnmounted,
  defineAsyncComponent,
  markRaw,
  nextTick,
} from "vue";

const currentTime = ref("");
const currentDate = ref("");
const updateTime = ref("");

const chartIcons = [
  `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>`,
  `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>`,
  `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>`,
  `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/></svg>`,
  `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 00-3-3.87"/><path d="M16 3.13a4 4 0 010 7.75"/></svg>`,
  `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/><circle cx="12" cy="10" r="3"/></svg>`,
];

const updateDateTime = () => {
  const now = new Date();
  currentTime.value = now.toLocaleTimeString("zh-CN", { hour12: false });
  currentDate.value = now.toLocaleDateString("zh-CN", {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    weekday: "long",
  });
  updateTime.value = now.toLocaleString("zh-CN");
};

const statsData = ref([
  {
    icon: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="2" y="2" width="20" height="20" rx="2.18"/><path d="M7 2v20M17 2v20M2 12h20M2 7h5M2 17h5M17 7h5M17 17h5"/></svg>`,
    label: "视频总数",
    value: "2.8万",
    trend: 12.5,
  },
  {
    icon: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>`,
    label: "总播放量",
    value: "1.2亿",
    trend: 8.3,
  },
  {
    icon: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z"/></svg>`,
    label: "总点赞数",
    value: "856万",
    trend: 15.2,
  },
  {
    icon: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"/></svg>`,
    label: "总评论数",
    value: "128万",
    trend: -2.1,
  },
  {
    icon: `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/></svg>`,
    label: "总分享数",
    value: "45万",
    trend: 6.8,
  },
]);

const allCharts = ref([]);

const charts = [
  {
    init_option: { title: { text: "视频分类播放量分析" }, tooltip: { trigger: "axis" } },
    api_params: { chart_type: { value: "bar" }, group_original: "", name_original: "视频分类", value_original: "播放量" },
  },
  {
    init_option: { title: { text: "视频分类占比分布" }, tooltip: { trigger: "item" } },
    api_params: { chart_type: { value: "pie" }, group_original: "", name_original: "视频分类", value_original: "播放量" },
  },
  {
    init_option: { title: { text: "用户活跃时段分析" }, tooltip: { trigger: "axis" } },
    api_params: { chart_type: { value: "line" }, group_original: "", name_original: "用户活跃时段", value_original: "播放量" },
  },
  {
    init_option: { title: { text: "热门话题标签分析" }, tooltip: { trigger: "item" } },
    api_params: { chart_type: { value: "word" }, group_original: "", name_original: ["话题标签"], value_original: "" },
  },
  {
    init_option: { title: { text: "用户等级分布分析" }, tooltip: { trigger: "axis" } },
    api_params: { chart_type: { value: "bar" }, group_original: "", name_original: "用户等级", value_original: "点赞数" },
  },
  {
    init_option: { title: { text: "地域播放量分布" }, tooltip: { trigger: "axis" } },
    api_params: { chart_type: { value: "bar" }, group_original: "", name_original: "省份", value_original: "播放量" },
  },
];

const loadDynamicComponent = (chartType) => {
  const componentName = chartType.charAt(0).toUpperCase() + chartType.slice(1);
  return markRaw(
    defineAsyncComponent(() => import(`./screen/${componentName}.vue`))
  );
};

const initDynamicComponents = () => {
  allCharts.value = charts.map((chart, index) => {
    const chartType = chart.api_params.chart_type.value;
    return {
      component: loadDynamicComponent(chartType),
      config: chart,
      key: `chart_${index}_${chartType}`,
    };
  });
};

let timeInterval = null;

onMounted(async () => {
  await nextTick();
  updateDateTime();
  timeInterval = setInterval(updateDateTime, 1000);
  setTimeout(() => {
    initDynamicComponents();
  }, 200);
});

onUnmounted(() => {
  if (timeInterval) {
    clearInterval(timeInterval);
  }
});
</script>

<style scoped>
.screen-wrapper {
  position: relative;
  width: 100%;
  min-height: 100vh;
}

.screen-container {
  position: relative;
  z-index: 1;
  width: 100%;
  min-height: 100vh;
  background: transparent;
  display: flex;
  flex-direction: column;
  padding: 16px 24px;
  box-sizing: border-box;
  gap: 12px;
}

.screen-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 24px;
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  position: relative;
  z-index: 1;
}

.header-brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand-mark {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--color-accent);
  box-shadow: 0 0 10px var(--color-accent-glow);
}

.brand-title {
  font-family: var(--font-display);
  font-size: 1.15rem;
  font-weight: 400;
  color: var(--color-text-primary);
  letter-spacing: -0.02em;
}

.brand-badge {
  font-family: var(--font-sans);
  font-size: 0.6rem;
  font-weight: 600;
  letter-spacing: 0.1em;
  color: var(--color-success);
  border: 1px solid rgba(48, 209, 88, 0.2);
  background: rgba(48, 209, 88, 0.06);
  padding: 2px 8px;
  border-radius: 100px;
}

.header-time {
  text-align: center;
}

.time-value {
  font-family: var(--font-mono);
  font-size: 1.6rem;
  font-weight: 500;
  color: var(--color-text-primary);
  line-height: 1.2;
  letter-spacing: 0.05em;
}

.date-value {
  font-family: var(--font-sans);
  font-size: 0.72rem;
  color: var(--color-text-muted);
  margin-top: 2px;
}

.header-meta {
  display: flex;
  align-items: center;
  gap: 8px;
}

.meta-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--color-success);
  box-shadow: 0 0 12px rgba(48, 209, 88, 0.4);
  animation: metaPulse 2s ease-in-out infinite;
}

@keyframes metaPulse {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.5; transform: scale(1.15); }
}

.meta-text {
  font-family: var(--font-sans);
  font-size: 0.78rem;
  color: var(--color-success);
  font-weight: 500;
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 10px;
  position: relative;
  z-index: 1;
}

.stat-card {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 12px 14px;
  display: flex;
  align-items: center;
  gap: 10px;
  transition: all var(--transition-base);
}

.stat-card:hover {
  border-color: var(--color-border-hover);
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.stat-icon {
  width: 42px;
  height: 42px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  color: var(--color-accent);
  background: var(--color-accent-soft);
}

.stat-body {
  flex: 1;
  min-width: 0;
}

.stat-value {
  font-family: var(--font-display);
  font-size: 1.1rem;
  font-weight: 400;
  color: var(--color-text-primary);
  line-height: 1.2;
}

.stat-label {
  font-family: var(--font-sans);
  font-size: 0.72rem;
  color: var(--color-text-muted);
  margin-top: 2px;
}

.stat-trend {
  display: flex;
  align-items: center;
  gap: 3px;
  font-family: var(--font-sans);
  font-size: 0.7rem;
  font-weight: 500;
  padding: 3px 8px;
  border-radius: 100px;
  flex-shrink: 0;
}

.trend--up {
  color: var(--color-success);
  background: rgba(48, 209, 88, 0.08);
}

.trend--down {
  color: var(--color-error);
  background: var(--color-error-soft);
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  grid-template-rows: repeat(2, 1fr);
  gap: 10px;
  flex: 1;
  min-height: 0;
  position: relative;
  z-index: 1;
}

.chart-card {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  transition: all var(--transition-base);
  min-height: 0;
}

.chart-card:hover {
  border-color: var(--color-border-hover);
  box-shadow: var(--shadow-md);
  transform: translateY(-1px);
}

.chart-card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  border-bottom: 1px solid var(--color-border);
}

.chart-card-icon {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-accent);
  background: var(--color-accent-soft);
  border-radius: var(--radius-sm);
}

.chart-card-title {
  font-family: var(--font-sans);
  font-size: 0.8rem;
  font-weight: 500;
  color: var(--color-text-primary);
}

.chart-card-body {
  flex: 1;
  padding: 6px;
  min-height: 0;
}

.screen-footer {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 32px;
  padding: 12px 24px;
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  position: relative;
  z-index: 1;
}

.footer-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.footer-label {
  font-family: var(--font-sans);
  font-size: 0.75rem;
  color: var(--color-text-muted);
}

.footer-value {
  font-family: var(--font-sans);
  font-size: 0.78rem;
  font-weight: 500;
  color: var(--color-text-secondary);
}

.footer-divider {
  width: 1px;
  height: 16px;
  background: var(--color-border);
}

@media (max-width: 1200px) {
  .charts-grid {
    grid-template-columns: repeat(2, 1fr);
    grid-template-rows: repeat(3, 1fr);
  }

  .stats-row {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 768px) {
  .charts-grid {
    grid-template-columns: 1fr;
    grid-template-rows: auto;
  }

  .stats-row {
    grid-template-columns: repeat(2, 1fr);
  }

  .screen-header {
    flex-direction: column;
    gap: 12px;
    padding: 16px;
  }

  .screen-container {
    padding: 16px;
  }
}
</style>
