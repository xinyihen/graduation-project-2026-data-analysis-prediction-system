<template>
  <div class="predict-page">
    <!-- UnicornStudio animation background -->
    <div style="position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 0; pointer-events: none; overflow: hidden;" data-us-project="fVeXHEobUFrYu0BcGBGp"></div>
    <!-- Dark overlay for text readability -->
    <div style="position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 1; pointer-events: none; background: rgba(0,0,0,0.35);"></div>
    <aside class="sidebar">
      <div class="sidebar-inner">
        <div class="sidebar-header">
          <span class="sidebar-title">视频推荐</span>
          <span class="sidebar-badge">Neural Engine</span>
        </div>
        <nav class="sidebar-nav">
          <button v-for="item in navItems" :key="item.key" :class="['nav-btn', { active: currentNav === item.key }]" @click="switchNav(item.key)">
            <span class="nav-icon" v-html="item.icon"></span>
            <span class="nav-label">{{ item.label }}</span>
          </button>
        </nav>
        <div class="sidebar-footer">
          <button class="ghost-btn">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"/></svg>
            已加载 1 个模型
          </button>
        </div>
      </div>
    </aside>
    <main class="center-panel">
      <div class="panel-glass">
        <div class="panel-header">
          <h2 class="panel-title">{{ currentItem?.label || '视频推荐' }}</h2>
          <p class="panel-desc">{{ currentItem?.desc || '根据偏好为您推荐视频' }}</p>
        </div>
        <div class="panel-body">
          <div class="stats-row" v-if="stats">
            <div class="stat-card"><span class="stat-label">视频总数</span><span class="stat-value">{{ stats.total_videos }}</span></div>
            <div class="stat-card"><span class="stat-label">分类数量</span><span class="stat-value">{{ stats.total_categories }}</span></div>
            <div class="stat-card"><span class="stat-label">热门视频</span><span class="stat-value accent-text">{{ stats.hot_count }}</span></div>
            <div class="stat-card"><span class="stat-label">平均播放</span><span class="stat-value">{{ stats.avg_views }}</span></div>
          </div>
          <Transition name="fade">
            <div v-if="currentNav === 'personalized'" class="user-search-section">
              <div class="form-section">
                <h3 class="form-section-title">用户选择</h3>
                <div class="form-field">
                  <label>搜索用户昵称</label>
                  <input type="text" v-model="userSearch" class="glass-input" placeholder="输入关键词过滤用户..." />
                </div>
                <div class="form-field">
                  <label>选择用户</label>
                  <select v-model="selectedUserId" class="glass-select" :disabled="userOptions.length === 0">
                    <option value="" disabled>请选择用户</option>
                    <option v-for="u in userOptions" :key="u.id" :value="u.id">{{ u.name }} ({{ u.id }})</option>
                  </select>
                </div>
              </div>
            </div>
          </Transition>
          <div class="form-section">
            <h3 class="form-section-title">偏好设置</h3>
            <div class="form-grid two-col">
              <div class="form-field">
                <label>视频分类</label>
                <div class="tag-select">
                  <button v-for="c in allCategories" :key="c" :class="['tag-btn', { active: selectedCategories.includes(c) }]" @click="toggleCategory(c)">{{ c }}</button>
                </div>
              </div>
              <div class="form-field">
                <label>话题标签</label>
                <div class="tag-select">
                  <button v-for="t in allTags" :key="t" :class="['tag-btn', { active: selectedTags.includes(t) }]" @click="toggleTag(t)">{{ t }}</button>
                </div>
              </div>
            </div>
            <div class="form-field">
              <label>视频时长偏好（秒）</label>
              <div class="range-row">
                <span class="range-label">{{ durationMin }}s</span>
                <input type="range" min="0" max="300" v-model.number="durationMin" class="glass-slider" />
                <input type="range" min="0" max="300" v-model.number="durationMax" class="glass-slider" />
                <span class="range-label">{{ durationMax }}s</span>
              </div>
            </div>
            <div class="form-row two-col">
              <div class="form-field">
                <label class="checkbox-label">
                  <input type="checkbox" v-model="preferHot" class="glass-checkbox" />
                  优先推荐热门
                </label>
              </div>
              <div class="form-field">
                <label class="checkbox-label">
                  <input type="checkbox" v-model="onlyHot" class="glass-checkbox" />
                  只看热门视频
                </label>
              </div>
            </div>
            <div class="form-field">
              <label>排序方式</label>
              <div class="sort-radio-group">
                <button v-for="s in sortOptions" :key="s.value" :class="['sort-radio', { active: sortBy === s.value }]" @click="sortBy = s.value">{{ s.label }}</button>
              </div>
            </div>
            <div class="form-field">
              <label>推荐数量</label>
              <div class="slider-row">
                <input type="range" min="5" max="50" v-model.number="topN" class="glass-slider" />
                <span class="slider-value">{{ topN }}</span>
              </div>
            </div>
          </div>
          <div class="form-actions">
            <button class="btn-primary" @click="submitRecommend" :disabled="loading">
              <span v-if="loading" class="spinner"></span>
              {{ loading ? '推荐中...' : '开始推荐' }}
            </button>
          </div>
          <div class="engine-bar">
            <span class="engine-dot"></span>
            <span class="engine-text">[ 核心算法：协同过滤 + 规则匹配混合推荐引擎 ]</span>
          </div>
          <Transition name="fade">
            <div v-if="result" class="result-card">
              <div class="result-header">
                <h3 class="result-title">为您推荐</h3>
                <span class="result-count">共 {{ result.total }} 个视频</span>
                <span v-if="filterInfo" class="filter-info">{{ filterInfo }}</span>
              </div>
              <div class="video-grid">
                <div v-for="(item, idx) in result.items" :key="idx" class="video-card">
                  <div class="vc-header">
                    <span class="vc-rank">#{{ idx + 1 }}</span>
                    <span v-if="item.is_hot === '是'" class="vc-hot-badge">热门</span>
                    <span v-if="item.match_score > 0" class="vc-score">{{ item.match_score }}%</span>
                  </div>
                  <div class="vc-title">{{ item.title }}</div>
                  <div class="vc-meta">
                    <span class="vc-author">👤 {{ item.author }}</span>
                    <span class="vc-cat">🏷️ {{ item.category }}</span>
                    <span class="vc-dur">⏱️ {{ item.duration }}s</span>
                  </div>
                  <div class="vc-stats">
                    <span>▶️ {{ item.views }}</span>
                    <span>❤️ {{ item.likes }}</span>
                    <span>💬 {{ item.comments }}</span>
                    <span>🔄 {{ item.shares }}</span>
                  </div>
                  <div v-if="item.tags" class="vc-tags">{{ item.tags }}</div>
                </div>
              </div>
            </div>
          </Transition>
          <Transition name="fade">
            <div v-if="!result && hotVideos.length > 0" class="result-card">
              <h3 class="result-title">热门视频</h3>
              <div class="video-grid">
                <div v-for="(item, idx) in hotVideos" :key="'hot-'+idx" class="video-card">
                  <div class="vc-header">
                    <span class="vc-rank">#{{ idx + 1 }}</span>
                    <span v-if="item.is_hot === '是'" class="vc-hot-badge">热门</span>
                  </div>
                  <div class="vc-title">{{ item.title }}</div>
                  <div class="vc-meta">
                    <span class="vc-author">👤 {{ item.author }}</span>
                    <span class="vc-cat">🏷️ {{ item.category }}</span>
                    <span class="vc-dur">⏱️ {{ item.duration }}s</span>
                  </div>
                  <div class="vc-stats">
                    <span>▶️ {{ item.views }}</span>
                    <span>❤️ {{ item.likes }}</span>
                    <span>💬 {{ item.comments }}</span>
                    <span>🔄 {{ item.shares }}</span>
                  </div>
                </div>
              </div>
            </div>
          </Transition>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import http from "@/utils/http";

const currentNav = ref("anonymous");
const loading = ref(false);
const result = ref(null);
const stats = ref(null);
const allCategories = ref([]);
const allTags = ref([]);
const hotVideos = ref([]);
const selectedCategories = ref([]);
const selectedTags = ref([]);
const durationMin = ref(0);
const durationMax = ref(300);
const preferHot = ref(false);
const onlyHot = ref(false);
const sortBy = ref("match");
const topN = ref(15);
const userSearch = ref("");
const selectedUserId = ref("");
const userOptions = ref([]);
const filterInfo = ref("");
const allUsers = ref([]);

const navItems = [
  { key: "anonymous", label: "匿名推荐", desc: "根据偏好规则匹配推荐视频", icon: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 00-3-3.87"/><path d="M16 3.13a4 4 0 010 7.75"/></svg>` },
  { key: "personalized", label: "个性化推荐", desc: "基于协同过滤的个性化视频推荐", icon: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>` },
];

const currentItem = computed(() => navItems.find(i => i.key === currentNav.value));

const sortOptions = computed(() => {
  const base = [
    { value: "match", label: "匹配度优先" },
    { value: "views", label: "播放量优先" },
    { value: "likes", label: "点赞数优先" },
    { value: "new", label: "最新发布" },
  ];
  if (currentNav.value === "personalized") {
    base.push({ value: "cf", label: "猜你喜欢" }, { value: "hybrid", label: "综合推荐" });
  }
  return base;
});

function toggleCategory(c) {
  const idx = selectedCategories.value.indexOf(c);
  if (idx >= 0) selectedCategories.value.splice(idx, 1);
  else selectedCategories.value.push(c);
}

function toggleTag(t) {
  const idx = selectedTags.value.indexOf(t);
  if (idx >= 0) selectedTags.value.splice(idx, 1);
  else selectedTags.value.push(t);
}

function switchNav(key) {
  currentNav.value = key;
  result.value = null;
  filterInfo.value = "";
  if (key === "anonymous" && (sortBy.value === "cf" || sortBy.value === "hybrid")) {
    sortBy.value = "match";
  }
}

async function fetchMeta() {
  try {
    const { data } = await http.post("/api/predict/recommend/", { top_n: 1 });
    stats.value = data.stats || null;
    allCategories.value = data.categories || [];
    allTags.value = data.tags || [];
    hotVideos.value = data.hot_videos || [];
    allUsers.value = data.users || [];
    userOptions.value = allUsers.value.slice(0, 200);
  } catch (e) {
    // meta fetch is best-effort
  }
}

function searchUsers() {
  const q = userSearch.value;
  if (!q) {
    userOptions.value = allUsers.value.slice(0, 200);
    return;
  }
  const lower = q.toLowerCase();
  userOptions.value = allUsers.value.filter(u => u.name.toLowerCase().includes(lower)).slice(0, 200);
}

async function submitRecommend() {
  loading.value = true;
  result.value = null;
  filterInfo.value = "";
  const sort = sortBy.value;
  if (currentNav.value === "anonymous" && (sort === "cf" || sort === "hybrid")) {
    sortBy.value = "match";
  }
  try {
    const payload = {
      categories: selectedCategories.value,
      tags: selectedTags.value,
      duration_min: durationMin.value,
      duration_max: durationMax.value,
      prefer_hot: preferHot.value,
      only_hot: onlyHot.value,
      sort_by: sortBy.value,
      top_n: topN.value,
    };
    if (currentNav.value === "personalized" && selectedUserId.value) {
      payload.user_id = selectedUserId.value;
    }
    const { data } = await http.post("/api/predict/recommend/", payload);
    result.value = data;
    const infos = [];
    if (payload.categories.length) infos.push(payload.categories.join(", "));
    if (payload.only_hot) infos.push("仅热门");
    if (payload.user_id) infos.push("个性化");
    const sortLabels = { match: "匹配度", views: "播放量", likes: "点赞", new: "最新", cf: "协同过滤", hybrid: "综合" };
    infos.push(sortLabels[sortBy.value] || "");
    filterInfo.value = infos.filter(Boolean).join(" | ");
  } catch (e) {
    alert("推荐失败：" + (e.response?.data?.error || e.message));
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  // UnicornStudio — re-init for this page's project
  (function(){
    var u = window.UnicornStudio;
    if (u && u.init) {
      if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", function(){ u.init(); });
      } else {
        u.init();
      }
    } else {
      window.UnicornStudio = { isInitialized: false };
      var i = document.createElement("script");
      i.src = "https://cdn.jsdelivr.net/gh/hiunicornstudio/unicornstudio.js@v2.1.12/dist/unicornStudio.umd.js";
      i.onload = function() {
        if (document.readyState === "loading") {
          document.addEventListener("DOMContentLoaded", function(){ UnicornStudio.init(); });
        } else {
          UnicornStudio.init();
        }
      };
      (document.head || document.body).appendChild(i);
    }
  })();

  fetchMeta();
});
</script>

<style scoped>
.predict-page { width: 100%; height: 100%; display: flex; position: relative; overflow: hidden; }
.sidebar { width: 240px; flex-shrink: 0; background: rgba(255,255,255,0.03); backdrop-filter: blur(30px); border-right: 1px solid rgba(255,255,255,0.1); position: relative; z-index: 2; display: flex; flex-direction: column; }
.sidebar-inner { display: flex; flex-direction: column; height: 100%; padding: 10px; }
.sidebar-header { display: flex; align-items: center; gap: 8px; padding: 12px 8px 16px; border-bottom: 1px solid rgba(255,255,255,0.06); margin-bottom: 8px; }
.sidebar-title { font-family: var(--font-display); font-size: .95rem; font-weight: 600; color: #fff; letter-spacing: -.02em; }
.sidebar-badge { font-size: .55rem; font-weight: 600; color: #38BDF8; border: 1px solid rgba(56,189,248,.2); background: rgba(56,189,248,.06); padding: 2px 6px; border-radius: 100px; letter-spacing: .04em; }
.sidebar-nav { display: flex; flex-direction: column; gap: 2px; flex: 1; }
.nav-btn { display: flex; align-items: center; gap: 8px; width: 100%; padding: 8px 10px; border: none; background: transparent; border-radius: 8px; cursor: pointer; transition: all .2s ease; text-align: left; }
.nav-btn:hover { background: rgba(255,255,255,.05); }
.nav-btn.active { background: rgba(56,189,248,.1); }
.nav-icon { width: 24px; height: 24px; display: flex; align-items: center; justify-content: center; border-radius: 6px; color: rgba(255,255,255,.4); background: rgba(255,255,255,.04); flex-shrink: 0; transition: all .2s ease; }
.nav-btn.active .nav-icon { color: #38BDF8; background: rgba(56,189,248,.12); }
.nav-label { font-family: var(--font-sans); font-size: .78rem; font-weight: 500; color: rgba(255,255,255,.5); transition: color .2s ease; }
.nav-btn.active .nav-label { color: #fff; }
.sidebar-footer { padding-top: 6px; border-top: 1px solid rgba(255,255,255,.06); }
.ghost-btn { display: flex; align-items: center; justify-content: center; gap: 6px; width: 100%; padding: 6px 10px; border: 1px solid rgba(255,255,255,.08); background: transparent; border-radius: 8px; color: rgba(255,255,255,.4); font-family: var(--font-sans); font-size: .72rem; font-weight: 500; cursor: pointer; transition: all .2s ease; }
.ghost-btn:hover { border-color: rgba(255,255,255,.15); color: rgba(255,255,255,.6); }
.center-panel { flex: 1; display: flex; align-items: stretch; justify-content: center; padding: 10px; position: relative; z-index: 1; min-width: 0; overflow: hidden; }
.panel-glass { width: 100%; max-width: 1400px; min-height: 0; background: rgba(255,255,255,.03); backdrop-filter: blur(30px); border: 1px solid rgba(255,255,255,.1); border-radius: 16px; display: flex; flex-direction: column; flex: 1; overflow: hidden; }
.panel-header { padding: 14px 20px; border-bottom: 1px solid rgba(255,255,255,.06); flex-shrink: 0; }
.panel-header .nav-label-inline { font-size: .6rem; font-weight: 600; color: #38BDF8; background: rgba(56,189,248,.06); border: 1px solid rgba(56,189,248,.15); padding: 1px 6px; border-radius: 100px; margin-left: 8px; letter-spacing: .04em; vertical-align: middle; }
.panel-title { font-family: var(--font-display); font-size: 1rem; font-weight: 600; color: #fff; margin: 0; letter-spacing: -.02em; }
.panel-desc { font-family: var(--font-sans); font-size: .78rem; color: rgba(255,255,255,.4); margin: 3px 0 0; }
.panel-body { flex: 1; padding: 16px 20px; overflow-y: auto; scrollbar-width: none; -ms-overflow-style: none; display: flex; flex-direction: column; }
.panel-body::-webkit-scrollbar { display: none; }

/* Stats row */
.stats-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 14px; flex-shrink: 0; }
.stat-card { background: rgba(255,255,255,.1); border: 1px solid rgba(255,255,255,.06); border-radius: 12px; padding: 14px 14px; text-align: center; }
.stat-label { display: block; font-size: .68rem; color: rgba(255,255,255,.4); margin-bottom: 4px; letter-spacing: .02em; }
.stat-value { font-size: 1.5rem; font-weight: 700; color: #fff; font-family: var(--font-display); }
.accent-text { color: #38BDF8; }

/* Form sections */
.form-section { background: rgba(0,0,0,.1); border: 1px solid rgba(255,255,255,.06); border-radius: 14px; padding: 16px; margin-bottom: 12px; display: flex; flex-direction: column; }
.form-section-title { font-family: var(--font-sans); font-size: .82rem; font-weight: 600; color: rgba(255,255,255,.7); margin: 0 0 12px; display: flex; align-items: center; gap: 6px; }
.form-section-title .title-badge { font-size: .55rem; font-weight: 600; color: #38BDF8; background: rgba(56,189,248,.08); border: 1px solid rgba(56,189,248,.15); padding: 1px 5px; border-radius: 100px; letter-spacing: .04em; }
.form-field { margin-bottom: 12px; }
.form-field label { display: block; font-size: .75rem; color: rgba(255,255,255,.5); margin-bottom: 5px; font-weight: 500; }
.form-grid { display: flex; flex-direction: column; gap: 10px; }
.form-grid.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.form-row { display: grid; gap: 8px; }
.form-row.two-col { grid-template-columns: 1fr 1fr; }
.slider-row { display: flex; align-items: center; gap: 10px; }
.glass-slider { flex: 1; -webkit-appearance: none; appearance: none; height: 6px; background: rgba(255,255,255,.08); border-radius: 3px; outline: none; transition: background .2s ease; }
.glass-slider:hover { background: rgba(255,255,255,.12); }
.glass-slider::-webkit-slider-thumb { -webkit-appearance: none; width: 18px; height: 18px; border-radius: 50%; background: #38BDF8; border: 2px solid rgba(255,255,255,.4); cursor: pointer; box-shadow: 0 0 15px rgba(56,189,248,.6), 0 0 40px rgba(56,189,248,.15); }
.glass-slider::-moz-range-thumb { width: 18px; height: 18px; border-radius: 50%; background: #38BDF8; border: 2px solid rgba(255,255,255,.4); cursor: pointer; box-shadow: 0 0 15px rgba(56,189,248,.6), 0 0 40px rgba(56,189,248,.15); }
.slider-value { font-family: var(--font-mono); font-size: .82rem; color: #38BDF8; min-width: 40px; text-align: right; font-weight: 600; }
.glass-input, .glass-select { width: 100%; padding: 10px 14px; background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.15); border-radius: 8px; color: #fff; font-size: .8rem; font-family: var(--font-sans); outline: none; transition: border-color .2s ease; box-sizing: border-box; }
.glass-input:focus, .glass-select:focus { border-color: #38BDF8; }
.glass-select option { background: #1a1a2e; color: #fff; }
.range-row { display: flex; align-items: center; gap: 8px; }
.range-label { font-family: var(--font-mono); font-size: .78rem; color: #38BDF8; min-width: 36px; text-align: center; font-weight: 600; }
.checkbox-label { display: flex; align-items: center; gap: 6px; font-size: .8rem; color: rgba(255,255,255,.6); cursor: pointer; }
.glass-checkbox { width: 15px; height: 15px; accent-color: #38BDF8; cursor: pointer; }
.form-actions { margin-top: 14px; text-align: center; flex-shrink: 0; }
.btn-primary { display: inline-flex; align-items: center; gap: 10px; padding: 14px 52px; background: linear-gradient(135deg, #38BDF8, #0EA5E9); color: #fff; border: none; border-radius: 12px; font-size: .95rem; font-weight: 600; cursor: pointer; transition: all .2s ease; box-shadow: 0 0 20px rgba(56,189,248,.25), 0 0 60px rgba(56,189,248,.12); position: relative; }
.btn-primary::before { content: ''; position: absolute; inset: -6px; border-radius: 18px; background: radial-gradient(circle, rgba(56,189,248,.2), transparent 70%); opacity: 0; transition: opacity .25s ease; pointer-events: none; }
.btn-primary:hover { box-shadow: 0 0 30px rgba(56,189,248,.45), 0 0 80px rgba(56,189,248,.2); transform: translateY(-1px); }
.btn-primary:hover::before { opacity: 1; }
.btn-primary:active { transform: translateY(0); }
.btn-primary:disabled { opacity: .5; cursor: not-allowed; transform: none; }
.btn-primary:disabled::before { display: none; }
.spinner { width: 16px; height: 16px; border: 2px solid rgba(255,255,255,.3); border-top-color: #fff; border-radius: 50%; animation: spin .6s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

/* Engine bar */
.engine-bar { display: flex; align-items: center; justify-content: center; gap: 10px; margin-top: 14px; padding: 10px 16px; background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.06); border-radius: 10px; flex-shrink: 0; }
.engine-dot { width: 6px; height: 6px; border-radius: 50%; background: #10B981; box-shadow: 0 0 8px rgba(16,185,129,.6); animation: breathe 2s ease-in-out infinite; flex-shrink: 0; }
@keyframes breathe { 0%,100% { opacity: 1; } 50% { opacity: .3; } }
.engine-text { font-size: .7rem; color: rgba(255,255,255,.4); letter-spacing: .12em; }

/* Tag select */
.tag-select { display: flex; flex-wrap: wrap; gap: 4px; }
.tag-btn { padding: 2px 8px; border: 1px solid rgba(255,255,255,.08); background: rgba(255,255,255,.1); border-radius: 100px; color: rgba(255,255,255,.45); font-size: .68rem; cursor: pointer; transition: all .2s ease; }
.tag-btn:hover { border-color: #38BDF8; color: #38BDF8; background: rgba(56,189,248,.12); }
.tag-btn.active { background: rgba(56,189,248,.18); border-color: #38BDF8; color: #38BDF8; }

/* Sort radio group */
.sort-radio-group { display: flex; flex-wrap: wrap; gap: 5px; }
.sort-radio { padding: 5px 12px; border: 1px solid rgba(255,255,255,.08); background: rgba(255,255,255,.05); border-radius: 8px; color: rgba(255,255,255,.5); font-size: .75rem; cursor: pointer; transition: all .2s ease; font-family: var(--font-sans); }
.sort-radio:hover { border-color: #38BDF8; color: #38BDF8; }
.sort-radio.active { background: rgba(56,189,248,.18); border-color: #38BDF8; color: #38BDF8; }

/* Result card */
.result-card { margin-top: 16px; background: rgba(255,255,255,.03); backdrop-filter: blur(24px); border: 1px solid rgba(255,255,255,.1); border-radius: 16px; padding: 16px; flex-shrink: 0; }
.result-header { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; flex-wrap: wrap; }
.result-title { font-size: .95rem; font-weight: 600; color: #fff; margin: 0; }
.result-count { font-size: .75rem; color: rgba(255,255,255,.4); }
.filter-info { font-size: .72rem; color: #38BDF8; background: rgba(56,189,248,.08); padding: 2px 8px; border-radius: 100px; }

/* Video grid */
.video-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 12px; }
.video-card { background: rgba(255,255,255,.03); border: 1px solid rgba(255,255,255,.06); border-radius: 14px; padding: 14px; transition: all .2s ease; }
.video-card:hover { border-color: rgba(255,255,255,.12); background: rgba(255,255,255,.05); }
.vc-header { display: flex; align-items: center; gap: 6px; margin-bottom: 6px; }
.vc-rank { font-family: var(--font-display); font-size: .82rem; font-weight: 700; color: rgba(255,255,255,.3); }
.vc-hot-badge { font-size: .62rem; font-weight: 600; color: #38BDF8; background: rgba(56,189,248,.1); border: 1px solid rgba(56,189,248,.2); padding: 1px 5px; border-radius: 100px; }
.vc-score { font-size: .68rem; font-weight: 600; color: #10B981; background: rgba(16,185,129,.1); border: 1px solid rgba(16,185,129,.2); padding: 1px 5px; border-radius: 100px; margin-left: auto; }
.vc-title { font-size: .82rem; font-weight: 600; color: #fff; margin-bottom: 6px; line-height: 1.3; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.vc-meta { display: flex; gap: 8px; margin-bottom: 4px; font-size: .7rem; color: rgba(255,255,255,.4); flex-wrap: wrap; }
.vc-stats { display: flex; gap: 8px; margin-bottom: 4px; font-size: .7rem; color: rgba(255,255,255,.4); flex-wrap: wrap; }
.vc-tags { font-size: .68rem; color: rgba(255,255,255,.25); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

/* User search section */
.user-search-section { margin-bottom: 12px; flex-shrink: 0; }

/* Fade transition */
.fade-enter-active, .fade-leave-active { transition: opacity .3s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

/* Responsive */
@media (max-width: 900px) {
  .sidebar { width: 56px; }
  .sidebar-title, .sidebar-badge, .nav-label, .ghost-btn span { display: none; }
  .sidebar-header { justify-content: center; padding: 12px 0; }
  .center-panel { padding: 10px; }
  .panel-glass { border-radius: 16px; }
  .form-grid.two-col { grid-template-columns: 1fr; }
  .stats-row { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 640px) {
  .sidebar { display: none; }
  .center-panel { padding: 6px; }
  .panel-glass { border-radius: 12px; }
  .panel-header { padding: 12px 14px; }
  .stats-row { grid-template-columns: repeat(2, 1fr); }
  .video-grid { grid-template-columns: 1fr; }
  .form-row.two-col { grid-template-columns: 1fr; }
}
</style>

