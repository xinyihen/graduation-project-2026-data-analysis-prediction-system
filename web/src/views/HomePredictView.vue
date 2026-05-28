<template>
  <div class="predict-page">
    <!-- UnicornStudio animation background -->
    <div style="position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 0; pointer-events: none; overflow: hidden;" data-us-project="fVeXHEobUFrYu0BcGBGp"></div>
    <!-- Dark overlay for text readability -->
    <div style="position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 1; pointer-events: none; background: rgba(0,0,0,0.35);"></div>
    <aside class="sidebar">
      <div class="sidebar-inner">
        <div class="sidebar-header">
          <span class="sidebar-title">模型预测</span>
          <span class="sidebar-badge">v2.0</span>
        </div>
        <nav class="sidebar-nav">
          <button
            v-for="item in navItems"
            :key="item.key"
            :class="['nav-btn', { active: currentNav === item.key }]"
            @click="switchNav(item.key)"
          >
            <span class="nav-icon" v-html="item.icon"></span>
            <span class="nav-label">{{ item.label }}</span>
          </button>
        </nav>
        <div class="sidebar-footer">
          <button class="ghost-btn">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"/></svg>
            已加载 2 个模型
          </button>
        </div>
      </div>
    </aside>

    <main class="center-panel">
      <div class="panel-glass">
        <div class="panel-header">
          <h2 class="panel-title">{{ currentItem?.label || '模型预测' }}</h2>
          <p class="panel-desc">{{ currentItem?.desc || '输入特征参数进行预测' }}</p>
        </div>

        <div class="panel-body" v-if="currentNav === 'popularity'">
          <div class="form-grid two-col">
            <div class="form-section">
              <h3 class="form-section-title">视频特征</h3>
              <div class="form-field">
                <label>视频时长（秒）</label>
                <div class="slider-row">
                  <input type="range" min="5" max="300" v-model.number="popForm.video_duration" class="glass-slider" />
                  <span class="slider-value">{{ popForm.video_duration }}</span>
                </div>
              </div>
              <div class="form-field">
                <label>发布时间（小时）</label>
                <div class="slider-row">
                  <input type="range" min="0" max="23" v-model.number="popForm.publish_hour" class="glass-slider" />
                  <span class="slider-value">{{ popForm.publish_hour }}:00</span>
                </div>
              </div>
              <div class="form-field">
                <label>视频分类</label>
                <select v-model="popForm.category" class="glass-select">
                  <option v-for="c in categories" :key="c" :value="c">{{ c }}</option>
                </select>
              </div>
              <div class="form-field">
                <label>发布星期</label>
                <select v-model="popForm.weekday" class="glass-select">
                  <option v-for="d in weekdays" :key="d" :value="d">{{ d }}</option>
                </select>
              </div>
            </div>
            <div class="form-section">
              <h3 class="form-section-title">用户特征</h3>
              <div class="form-field">
                <label>用户年龄</label>
                <div class="slider-row">
                  <input type="range" min="16" max="60" v-model.number="popForm.user_age" class="glass-slider" />
                  <span class="slider-value">{{ popForm.user_age }}</span>
                </div>
              </div>
              <div class="form-field">
                <label>用户等级</label>
                <div class="slider-row">
                  <input type="range" min="1" max="50" v-model.number="popForm.user_level" class="glass-slider" />
                  <span class="slider-value">{{ popForm.user_level }}</span>
                </div>
              </div>
              <div class="form-field">
                <label>粉丝数</label>
                <input type="number" v-model.number="popForm.follower_count" class="glass-input" min="0" />
              </div>
              <div class="form-field">
                <label>关注数</label>
                <input type="number" v-model.number="popForm.following_count" class="glass-input" min="0" />
              </div>
              <div class="form-field">
                <label>注册天数</label>
                <div class="slider-row">
                  <input type="range" min="1" max="3000" v-model.number="popForm.days_registered" class="glass-slider" />
                  <span class="slider-value">{{ popForm.days_registered }}</span>
                </div>
              </div>
              <div class="form-row two-col">
                <div class="form-field">
                  <label>性别</label>
                  <select v-model="popForm.gender" class="glass-select">
                    <option value="男">男</option>
                    <option value="女">女</option>
                  </select>
                </div>
                <div class="form-field">
                  <label>认证类型</label>
                  <select v-model="popForm.auth_type" class="glass-select">
                    <option v-for="a in authTypes" :key="a" :value="a">{{ a }}</option>
                  </select>
                </div>
              </div>
              <div class="form-row two-col">
                <div class="form-field">
                  <label>设备类型</label>
                  <select v-model="popForm.device_type" class="glass-select">
                    <option v-for="d in deviceTypes" :key="d" :value="d">{{ d }}</option>
                  </select>
                </div>
                <div class="form-field">
                  <label>省份</label>
                  <select v-model="popForm.province" class="glass-select">
                    <option v-for="p in provinces" :key="p" :value="p">{{ p }}</option>
                  </select>
                </div>
              </div>
              <div class="form-field">
                <label>活跃时段</label>
                <select v-model="popForm.active_time" class="glass-select">
                  <option v-for="t in activeTimes" :key="t" :value="t">{{ t }}</option>
                </select>
              </div>
            </div>
          </div>
          <div class="form-actions">
            <button class="btn-primary" @click="submitPopularity" :disabled="popLoading">
              <span v-if="popLoading" class="spinner"></span>
              {{ popLoading ? '预测中...' : '预测热度' }}
            </button>
          </div>

          <div class="model-hint">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>
            <span>基于随机森林回归模型，综合视频特征与用户特征进行热度预测</span>
          </div>

          <Transition name="fade">
            <div v-if="popResult" class="result-card">
              <h3 class="result-title">预测结果</h3>
              <div class="result-metrics">
                <div class="metric-item">
                  <span class="metric-label">预测播放量</span>
                  <span class="metric-value">{{ popResult.estimated_views.toLocaleString() }}</span>
                </div>
                <div class="metric-item">
                  <span class="metric-label">热度等级</span>
                  <span class="metric-value" :style="{ color: popResult.level_color }">{{ popResult.popularity_level }}</span>
                </div>
                <div class="metric-item" v-if="popResult.confidence">
                  <span class="metric-label">置信度</span>
                  <div class="confidence-bar-bg">
                    <div class="confidence-bar-fill" :style="{ width: (popResult.confidence * 100) + '%' }"></div>
                  </div>
                  <span class="metric-value">{{ (popResult.confidence * 100).toFixed(0) }}%</span>
                </div>
              </div>
            </div>
          </Transition>
        </div>

        <div class="panel-body" v-if="currentNav === 'cluster'">
          <div class="form-grid two-col">
            <div class="form-section">
              <h3 class="form-section-title">用户基本信息</h3>
              <div class="form-field">
                <label>用户年龄</label>
                <div class="slider-row">
                  <input type="range" min="16" max="60" v-model.number="clusterForm.user_age" class="glass-slider" />
                  <span class="slider-value">{{ clusterForm.user_age }}</span>
                </div>
              </div>
              <div class="form-field">
                <label>用户等级</label>
                <div class="slider-row">
                  <input type="range" min="1" max="50" v-model.number="clusterForm.user_level" class="glass-slider" />
                  <span class="slider-value">{{ clusterForm.user_level }}</span>
                </div>
              </div>
              <div class="form-field">
                <label>注册天数</label>
                <div class="slider-row">
                  <input type="range" min="1" max="3000" v-model.number="clusterForm.days_registered" class="glass-slider" />
                  <span class="slider-value">{{ clusterForm.days_registered }}</span>
                </div>
              </div>
              <div class="form-field">
                <label>粉丝数</label>
                <input type="number" v-model.number="clusterForm.follower_count" class="glass-input" min="0" />
              </div>
              <div class="form-field">
                <label>关注数</label>
                <input type="number" v-model.number="clusterForm.following_count" class="glass-input" min="0" />
              </div>
              <div class="form-field">
                <label>发布视频数</label>
                <input type="number" v-model.number="clusterForm.video_count" class="glass-input" min="0" />
              </div>
            </div>
            <div class="form-section">
              <h3 class="form-section-title">互动数据</h3>
              <div class="form-field">
                <label>总播放量</label>
                <input type="number" v-model.number="clusterForm.total_views" class="glass-input" min="0" />
              </div>
              <div class="form-field">
                <label>总点赞数</label>
                <input type="number" v-model.number="clusterForm.total_likes" class="glass-input" min="0" />
              </div>
              <div class="form-field">
                <label>总评论数</label>
                <input type="number" v-model.number="clusterForm.total_comments" class="glass-input" min="0" />
              </div>
              <div class="form-field">
                <label>总分享数</label>
                <input type="number" v-model.number="clusterForm.total_shares" class="glass-input" min="0" />
              </div>
              <div class="form-field">
                <label>总收藏数</label>
                <input type="number" v-model.number="clusterForm.total_favorites" class="glass-input" min="0" />
              </div>
            </div>
          </div>
          <div class="form-actions">
            <button class="btn-primary" @click="submitCluster" :disabled="clusterLoading">
              <span v-if="clusterLoading" class="spinner"></span>
              {{ clusterLoading ? '预测中...' : '预测用户群体' }}
            </button>
          </div>

          <div class="model-hint">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>
            <span>基于 KMeans 聚类算法，根据用户行为特征自动划分用户群体</span>
          </div>

          <Transition name="fade">
            <div v-if="clusterResult" class="result-card">
              <h3 class="result-title">预测结果</h3>
              <div class="cluster-display" :style="{ borderColor: clusterResult.cluster_color }">
                <div class="cluster-name" :style="{ color: clusterResult.cluster_color }">{{ clusterResult.cluster_name }}</div>
                <div class="cluster-desc">{{ clusterResult.cluster_desc }}</div>
                <div class="cluster-id">群体 {{ clusterResult.cluster_id }}</div>
              </div>
              <div class="metric-item">
                <span class="metric-label">互动率</span>
                <span class="metric-value">{{ clusterResult.avg_engagement }}</span>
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

const currentNav = ref("popularity");
const popLoading = ref(false);
const clusterLoading = ref(false);
const popResult = ref(null);
const clusterResult = ref(null);

const categories = ["美食","旅行","宠物","音乐","舞蹈","搞笑","知识科普","美妆护肤","穿搭","游戏","运动健身","汽车","母婴","家居","数码科技","情感","剧情","影视剪辑","三农","生活记录"];
const weekdays = ["周一","周二","周三","周四","周五","周六","周日"];
const authTypes = ["无认证","个人认证","企业认证","官方认证"];
const deviceTypes = ["iPhone","Android","iPad","其他"];
const provinces = ["北京","上海","广东","浙江","江苏","四川","湖北","湖南","河南","河北","山东","福建","陕西","辽宁","重庆","其他"];
const activeTimes = ["早间(6-9点)","上午(9-12点)","午间(12-14点)","下午(14-18点)","傍晚(18-20点)","晚间(20-23点)","深夜(23-2点)"];

const navItems = [
  {
    key: "popularity",
    label: "视频热度预测",
    desc: "输入视频和用户特征，预测视频热度等级",
    icon: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>`,
  },
  {
    key: "cluster",
    label: "用户分群预测",
    desc: "输入用户特征，预测用户所属群体",
    icon: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 00-3-3.87"/><path d="M16 3.13a4 4 0 010 7.75"/></svg>`,
  },
];

const currentItem = computed(() => navItems.find(i => i.key === currentNav.value));

const initPopForm = () => ({
  gender: "男",
  auth_type: "无认证",
  device_type: "iPhone",
  category: "美食",
  province: "北京",
  weekday: "周一",
  active_time: "早间(6-9点)",
  user_age: 25,
  user_level: 10,
  follower_count: 1000,
  following_count: 500,
  days_registered: 365,
  video_duration: 60,
  publish_hour: 12,
});
const initClusterForm = () => ({
  user_age: 29,
  user_level: 20,
  follower_count: 8000,
  following_count: 1000,
  days_registered: 900,
  total_views: 3000000,
  total_likes: 100000,
  total_comments: 3000,
  total_shares: 1700,
  total_favorites: 5000,
  video_count: 4,
});

const popForm = ref(initPopForm());
const clusterForm = ref(initClusterForm());

function switchNav(key) {
  currentNav.value = key;
  popResult.value = null;
  clusterResult.value = null;
}

async function submitPopularity() {
  popLoading.value = true;
  popResult.value = null;
  try {
    const { data } = await http.post("/api/predict/popularity/", popForm.value);
    popResult.value = data;
  } catch (e) {
    alert("预测失败：" + (e.response?.data?.error || e.message));
  } finally {
    popLoading.value = false;
  }
}

async function submitCluster() {
  clusterLoading.value = true;
  clusterResult.value = null;
  try {
    const { data } = await http.post("/api/predict/cluster/", clusterForm.value);
    clusterResult.value = data;
  } catch (e) {
    alert("预测失败：" + (e.response?.data?.error || e.message));
  } finally {
    clusterLoading.value = false;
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
});
</script>

<style scoped>
.predict-page {
  width: 100%;
  height: 100%;
  display: flex;
  position: relative;
  overflow: hidden;
}
/* ── Sidebar ── */
.sidebar {
  width: 240px;
  flex-shrink: 0;
  background: rgba(255,255,255,0.03);
  backdrop-filter: blur(30px);
  border-right: 1px solid rgba(255,255,255,0.1);
  position: relative;
  z-index: 2;
  display: flex;
  flex-direction: column;
  height: 100%;
}
.sidebar-inner { display: flex; flex-direction: column; height: 100%; padding: 10px; }
.sidebar-header { display: flex; align-items: center; gap: 6px; padding: 10px 8px 16px; border-bottom: 1px solid rgba(255,255,255,0.06); margin-bottom: 6px; }
.sidebar-title { font-family: var(--font-display); font-size: .9rem; font-weight: 600; color: #fff; letter-spacing: -.02em; }
.sidebar-badge { font-size: .58rem; font-weight: 600; color: #38BDF8; border: 1px solid rgba(56,189,248,.2); background: rgba(56,189,248,.06); padding: 1px 6px; border-radius: 100px; }
.sidebar-nav { display: flex; flex-direction: column; gap: 2px; flex: 1; }
.nav-btn { display: flex; align-items: center; gap: 8px; width: 100%; padding: 8px 10px; border: none; background: transparent; border-radius: 8px; cursor: pointer; transition: all .2s ease; text-align: left; }
.nav-btn:hover { background: rgba(255,255,255,.05); }
.nav-btn.active { background: rgba(56,189,248,.1); }
.nav-icon { width: 26px; height: 26px; display: flex; align-items: center; justify-content: center; border-radius: 6px; color: rgba(255,255,255,.4); background: rgba(255,255,255,.04); flex-shrink: 0; transition: all .2s ease; }
.nav-btn.active .nav-icon { color: #38BDF8; background: rgba(56,189,248,.12); }
.nav-label { font-family: var(--font-sans); font-size: .78rem; font-weight: 500; color: rgba(255,255,255,.5); transition: color .2s ease; }
.nav-btn.active .nav-label { color: #fff; }
.sidebar-footer { margin-top: auto; padding-top: 6px; border-top: 1px solid rgba(255,255,255,.06); }
.ghost-btn { display: flex; align-items: center; justify-content: center; gap: 6px; width: 100%; padding: 6px 10px; border: 1px solid rgba(255,255,255,.08); background: transparent; border-radius: 8px; color: rgba(255,255,255,.4); font-family: var(--font-sans); font-size: .72rem; font-weight: 500; cursor: pointer; transition: all .2s ease; }
.ghost-btn:hover { border-color: rgba(255,255,255,.15); color: rgba(255,255,255,.6); }

/* ── Center Panel ── */
.center-panel { flex: 1; display: flex; align-items: stretch; justify-content: center; padding: 10px; position: relative; z-index: 2; min-width: 0; overflow: hidden; }
.panel-glass { width: 100%; max-width: 1400px; min-height: 0; background: rgba(255,255,255,.03); backdrop-filter: blur(30px); border: 1px solid rgba(255,255,255,.1); border-radius: 16px; display: flex; flex-direction: column; flex: 1; overflow: hidden; }
.panel-header { padding: 14px 20px; border-bottom: 1px solid rgba(255,255,255,.06); flex-shrink: 0; }
.panel-title { font-family: var(--font-display); font-size: 1rem; font-weight: 600; color: #fff; margin: 0; letter-spacing: -.02em; }
.panel-desc { font-family: var(--font-sans); font-size: .78rem; color: rgba(255,255,255,.4); margin: 2px 0 0; }
.panel-body { flex: 1; padding: 20px; scrollbar-width: none; -ms-overflow-style: none; display: flex; flex-direction: column; justify-content: space-between; }
.panel-body::-webkit-scrollbar { display: none; }

/* ── Glass form elements ── */
.form-grid { display: flex; flex-direction: column; gap: 20px; }
.form-grid.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 32px; width: 100%; }
.form-section { background: rgba(0,0,0,.1); border: 1px solid rgba(255,255,255,.06); border-radius: 16px; padding: 20px; display: flex; flex-direction: column; }
.form-section-title { font-family: var(--font-sans); font-size: .85rem; font-weight: 600; color: rgba(255,255,255,.7); margin: 0 0 20px; }
.form-field { margin-bottom: 16px; }
.form-field label { display: block; font-size: .78rem; color: rgba(255,255,255,.5); margin-bottom: 6px; font-weight: 500; }
.form-row { display: grid; gap: 12px; }
.form-row.two-col { grid-template-columns: 1fr 1fr; }
.slider-row { display: flex; align-items: center; gap: 12px; }
.glass-slider { flex: 1; -webkit-appearance: none; appearance: none; height: 6px; background: rgba(255,255,255,.08); border-radius: 3px; outline: none; transition: background .2s ease; }
.glass-slider:hover { background: rgba(255,255,255,.12); }
.glass-slider::-webkit-slider-thumb { -webkit-appearance: none; width: 18px; height: 18px; border-radius: 50%; background: #3B82F6; border: 2px solid rgba(255,255,255,.4); cursor: pointer; box-shadow: 0 0 16px rgba(59,130,246,.5), 0 0 40px rgba(59,130,246,.15); }
.glass-slider::-moz-range-thumb { width: 18px; height: 18px; border-radius: 50%; background: #3B82F6; border: 2px solid rgba(255,255,255,.4); cursor: pointer; box-shadow: 0 0 16px rgba(59,130,246,.5), 0 0 40px rgba(59,130,246,.15); }
.slider-value { font-family: var(--font-mono); font-size: .85rem; color: #38BDF8; min-width: 54px; text-align: right; font-weight: 600; }
.glass-input, .glass-select { width: 100%; padding: 10px 14px; background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.15); border-radius: 8px; color: #fff; font-size: .82rem; font-family: var(--font-sans); outline: none; transition: border-color .2s ease; }
.glass-input:focus, .glass-select:focus { border-color: #3B82F6; }
.glass-select option { background: #1a1a2e; color: #fff; }
.form-actions { margin-top: 20px; text-align: center; }
.btn-primary { display: inline-flex; align-items: center; gap: 10px; padding: 14px 52px; background: linear-gradient(135deg, #3B82F6, #2563EB); color: #fff; border: none; border-radius: 12px; font-size: .95rem; font-weight: 600; cursor: pointer; transition: all .2s ease; box-shadow: 0 0 20px rgba(59,130,246,.25), 0 0 60px rgba(59,130,246,.12); position: relative; }
.btn-primary::before { content: ''; position: absolute; inset: -6px; border-radius: 18px; background: radial-gradient(circle, rgba(59,130,246,.2), transparent 70%); opacity: 0; transition: opacity .25s ease; pointer-events: none; }
.btn-primary:hover { box-shadow: 0 0 30px rgba(59,130,246,.45), 0 0 80px rgba(59,130,246,.2); transform: translateY(-1px); }
.btn-primary:hover::before { opacity: 1; }
.btn-primary:active { transform: translateY(0); }
.btn-primary:disabled { opacity: .5; cursor: not-allowed; transform: none; }
.btn-primary:disabled::before { display: none; }
.spinner { width: 16px; height: 16px; border: 2px solid rgba(255,255,255,.3); border-top-color: #fff; border-radius: 50%; animation: spin .6s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

/* ── Result card ── */
.result-card { margin-top: 24px; background: rgba(255,255,255,.03); backdrop-filter: blur(24px); border: 1px solid rgba(255,255,255,.1); border-radius: 24px; padding: 24px; }
.result-title { font-size: 1rem; font-weight: 600; color: #fff; margin: 0 0 16px; }
.result-metrics { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
.metric-item { text-align: center; }
.metric-label { display: block; font-size: .75rem; color: rgba(255,255,255,.4); margin-bottom: 4px; }
.metric-value { font-size: 1.1rem; font-weight: 600; color: #fff; font-family: var(--font-display); }
.confidence-bar-bg { width: 100%; height: 6px; background: rgba(255,255,255,.08); border-radius: 3px; margin: 6px 0; overflow: hidden; }
.confidence-bar-fill { height: 100%; background: linear-gradient(90deg, #3B82F6, #38BDF8); border-radius: 3px; transition: width .5s ease; }
.cluster-display { text-align: center; padding: 16px; margin-bottom: 12px; border: 1px solid; border-radius: 16px; background: rgba(255,255,255,.03); }
.cluster-name { font-size: 1.3rem; font-weight: 700; font-family: var(--font-display); }
.cluster-desc { font-size: .85rem; color: rgba(255,255,255,.5); margin-top: 4px; }
.cluster-id { font-size: .75rem; color: rgba(255,255,255,.3); margin-top: 6px; }

/* ── Model hint ── */
.model-hint { display: flex; align-items: center; justify-content: center; gap: 8px; margin-top: 16px; padding: 10px 16px; background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.06); border-radius: 10px; color: rgba(255,255,255,.35); font-size: .72rem; line-height: 1.4; flex-shrink: 0; }
.model-hint svg { flex-shrink: 0; opacity: .5; }

/* ── Fade transition ── */
.fade-enter-active, .fade-leave-active { transition: opacity .3s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

/* ── Responsive ── */
@media (max-width: 900px) {
  .sidebar { width: 56px; }
  .sidebar-title, .sidebar-badge, .nav-label, .ghost-btn span { display: none; }
  .sidebar-header { justify-content: center; padding: 12px 0; }
  .center-panel { padding: 12px; }
  .panel-glass { border-radius: 20px; }
  .form-grid.two-col { grid-template-columns: 1fr; }
}
@media (max-width: 640px) {
  .sidebar { display: none; }
  .center-panel { padding: 8px; }
  .panel-glass { border-radius: 16px; }
  .panel-header { padding: 14px 18px; }
  .result-metrics { grid-template-columns: 1fr; }
}
</style>
