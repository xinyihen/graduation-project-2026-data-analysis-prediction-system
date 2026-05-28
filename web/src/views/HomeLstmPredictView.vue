<template>
  <div class="predict-page">
    <!-- UnicornStudio animation background -->
    <div style="position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 0; pointer-events: none; overflow: hidden;" data-us-project="fVeXHEobUFrYu0BcGBGp"></div>
    <!-- Dark overlay for text readability -->
    <div style="position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 1; pointer-events: none; background: rgba(0,0,0,0.35);"></div>
    <aside class="sidebar">
      <div class="sidebar-inner">
        <div class="sidebar-header">
          <span class="sidebar-title">LSTM 预测</span>
          <span class="sidebar-badge">v2.0</span>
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
            <span>[ 系统状态：神经网络引擎已就绪 ]</span>
          </button>
        </div>
      </div>
    </aside>

    <!-- ── 单视频预测 ── -->
    <main class="center-panel" v-if="currentNav === 'single'">
      <div class="panel-glass single-layout">
        <div class="panel-header">
          <h2 class="panel-title">{{ currentItem?.label || 'LSTM 时序预测' }}</h2>
          <p class="panel-desc">{{ currentItem?.desc || '基于长短期记忆网络的时间序列预测' }}</p>
        </div>

        <!-- 输入区 -->
        <div class="form-section">
          <h3 class="form-section-title">视频选择</h3>
          <div class="form-field">
            <label>视频 ID</label>
            <div class="input-row">
              <div class="input-with-suggestions">
                <input type="text" v-model="singleForm.video_id" class="glass-input" placeholder="输入视频 ID，如 v24045630376" @focus="showSuggestions = true" @blur="hideSuggestions" />
                <div v-if="showSuggestions" class="suggestions-dropdown">
                  <div v-for="id in videoSuggestions" :key="id" class="suggestion-item" @mousedown.prevent="selectSuggestion(id)">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><polygon points="5 3 19 12 5 21 5 3"/></svg>
                    {{ id }}
                  </div>
                </div>
              </div>
              <button class="btn-primary" @click="submitSingle" :disabled="singleLoading">
                <span v-if="singleLoading" class="spinner"></span>
                <svg v-else width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M5 3l14 9-14 9V3z"/></svg>
                {{ singleLoading ? 'Neural Weights Loading...' : '预测未来 7 天' }}
              </button>
            </div>
          </div>
        </div>

        <!-- 全屏磨砂 loading -->
        <Transition name="fade">
          <div v-if="singleLoading" class="fullscreen-loading">
            <div class="scanline-bar"></div>
            <div class="loading-text">
              <span class="loading-dot"></span>
              Neural Weights Loading...
            </div>
            <div class="loading-progress"><div class="loading-progress-bar"></div></div>
          </div>
        </Transition>

        <!-- 结果区 -->
        <Transition name="fade">
          <div v-if="singleResult" class="single-result-area">
            <!-- 算法标签 -->
            <div class="engine-badge">
              <span class="scanline-sim"></span>
              核心引擎：LSTM (Long Short-Term Memory) 神经网络
            </div>

            <!-- 指标条 -->
            <div class="metrics-bar">
              <div class="metric-chip">
                <div class="metric-label">7 天总播放量</div>
                <div class="metric-row">
                  <span class="metric-value">{{ singleResult.total_pred.toLocaleString() }}</span>
                  <svg class="trend-arrow up" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="18 15 12 9 6 15"/></svg>
                </div>
              </div>
              <div class="metric-chip">
                <div class="metric-label">日均播放量</div>
                <div class="metric-row">
                  <span class="metric-value">{{ singleResult.avg_pred.toLocaleString() }}</span>
                  <svg class="trend-arrow up" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="18 15 12 9 6 15"/></svg>
                </div>
              </div>
              <div class="metric-chip">
                <div class="metric-label">峰值播放量</div>
                <div class="metric-row">
                  <span class="metric-value">{{ singleResult.peak_value.toLocaleString() }}</span>
                  <svg class="trend-arrow" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2"><circle cx="12" cy="12" r="6"/></svg>
                </div>
              </div>
              <div class="metric-chip">
                <div class="metric-label">趋势方向</div>
                <div class="metric-row">
                  <span class="metric-value" :style="{ color: singleResult.trend === '上升' ? '#10B981' : singleResult.trend === '下降' ? '#EF4444' : '#94A3B8' }">{{ singleResult.trend }}</span>
                  <svg v-if="singleResult.trend === '上升'" class="trend-arrow up" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#10B981" stroke-width="2"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>
                  <svg v-else-if="singleResult.trend === '下降'" class="trend-arrow down" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#EF4444" stroke-width="2"><polyline points="23 18 13.5 8.5 8.5 13.5 1 6"/><polyline points="17 18 23 18 23 12"/></svg>
                  <svg v-else width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94A3B8" stroke-width="2"><line x1="5" y1="12" x2="19" y2="12"/></svg>
                </div>
              </div>
            </div>

            <!-- 图表 -->
            <div ref="chartRef" class="lstm-chart"></div>

            <!-- 明细表 -->
            <div class="detail-section">
              <h4 class="detail-title">
                逐日预测明细
                <span class="detail-count">{{ singleResult.details.length }} 天</span>
              </h4>
              <table class="detail-table w-full">
                <thead>
                  <tr><th>天数</th><th>预测播放量</th><th>较前日变化</th><th>变化率</th></tr>
                </thead>
                <tbody>
                  <tr v-for="(d, i) in singleResult.details" :key="i">
                    <td>第 {{ singleResult.history_views.length + d.day }} 天</td>
                    <td class="num-cell">{{ d.predicted_views.toLocaleString() }}</td>
                    <td :class="changeClass(d, singleResult.history_views, i)">{{ changeText(d, singleResult.history_views, i) }}</td>
                    <td :class="pctClass(d, singleResult.history_views, i)">{{ pctText(d, singleResult.history_views, i) }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </Transition>
      </div>
    </main>

    <!-- ── 批量预测 ── -->
    <main class="center-panel" v-if="currentNav === 'batch'">
      <div class="panel-glass batch-layout">
        <div class="panel-header">
          <h2 class="panel-title">{{ currentItem?.label || '批量预测' }}</h2>
          <p class="panel-desc tech-subtitle">深度学习引擎：多维LSTM批量预测处理器</p>
        </div>

        <!-- 控制栏 -->
        <div class="batch-controls">
          <div class="control-group">
            <span class="control-label">排序</span>
            <select v-model="batchForm.sort_by" class="mini-select">
              <option value="total_desc">预测总量降序</option>
              <option value="total_asc">预测总量升序</option>
            </select>
          </div>
          <div class="control-group">
            <span class="control-label">视频 ID 范围</span>
            <input type="text" v-model="batchForm.video_id_start" class="range-input" placeholder="起始 (如 v00000000000)" />
            <span class="range-sep">~</span>
            <input type="text" v-model="batchForm.video_id_end" class="range-input" placeholder="结束 (如 v99999999999)" />
          </div>
          <div class="control-group">
            <span class="control-label">显示</span>
            <div class="mini-slider-row">
              <input type="range" min="5" max="100" v-model.number="batchForm.top_n" class="glass-slider" />
              <span class="slider-value">{{ batchForm.top_n }}</span>
            </div>
          </div>
          <button class="btn-glass compact" @click="submitBatch" :disabled="batchLoading">
            <span v-if="batchLoading" class="spinner"></span>
            {{ batchLoading ? '正在计算权重...' : '浏览批量预测' }}
          </button>
        </div>

        <!-- 加载进度条 -->
        <Transition name="fade">
          <div v-if="batchLoading" class="top-progress"><div class="top-progress-bar"></div></div>
        </Transition>

        <!-- 结果 -->
        <Transition name="fade">
          <div v-if="batchResult" class="batch-result-area">
            <!-- 指标 -->
            <div class="metrics-bar">
              <div class="metric-chip">
                <div class="metric-label">视频总数</div>
                <div class="metric-row">
                  <span class="metric-value">{{ batchResult.total_videos }}</span>
                </div>
              </div>
              <div class="metric-chip">
                <div class="metric-label">平均预测总量</div>
                <div class="metric-row">
                  <span class="metric-value">{{ batchResult.avg_prediction.toLocaleString() }}</span>
                </div>
              </div>
              <div class="metric-chip">
                <div class="metric-label">中位数</div>
                <div class="metric-row">
                  <span class="metric-value">{{ batchResult.median_prediction.toLocaleString() }}</span>
                </div>
              </div>
            </div>

            <!-- 表格 -->
            <div class="batch-table-wrapper">
              <table class="detail-table batch-table w-full">
                <thead>
                  <tr>
                    <th class="col-idx">#</th>
                    <th class="col-vid">视频 ID</th>
                    <th class="col-hot">热门</th>
                    <th class="col-total">预测总量</th>
                    <th v-for="i in 7" :key="i" class="col-day">第{{i}}天</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(item, idx) in batchResult.items" :key="idx" :class="idx % 2 === 0 ? 'row-even' : ''">
                    <td class="col-idx idx-cell">{{ idx + 1 }}</td>
                    <td class="col-vid vid-cell">{{ item.video_id }}</td>
                    <td class="col-hot"><span :class="item.is_hot === '是' ? 'hot-badge' : 'cold-badge'">{{ item.is_hot }}</span></td>
                    <td class="col-total num-cell">{{ item.total_pred.toLocaleString() }}</td>
                    <td v-for="(v, di) in item.daily" :key="di" class="col-day num-cell">{{ v.toLocaleString() }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </Transition>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, onUnmounted } from "vue";
import http from "@/utils/http";
import * as echarts from "echarts";

const currentNav = ref("single");
const singleLoading = ref(false);
const batchLoading = ref(false);
const singleResult = ref(null);
const batchResult = ref(null);
const chartRef = ref(null);
let chartInstance = null;
let resizeObserver = null;

const navItems = [
  { key: "single", label: "单视频预测", desc: "输入视频 ID，预测未来 7 天播放量趋势", icon: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>` },
  { key: "batch", label: "批量浏览", desc: "查看批量预测结果列表", icon: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="9" y1="21" x2="9" y2="9"/></svg>` },
];

const currentItem = computed(() => navItems.find(i => i.key === currentNav.value));
const singleForm = ref({ video_id: "v24045630376" });
const batchForm = ref({ sort_by: "total_desc", top_n: 20, video_id_start: "", video_id_end: "" });
const showSuggestions = ref(false);
const videoSuggestions = ["v24045630376", "v57906958932", "v95928326600", "v31604376530", "v10529238234", "v92935385584", "v83215685407", "v13938680425", "v48279937134", "v56874557906"];

function selectSuggestion(id) {
  singleForm.value.video_id = id;
  showSuggestions.value = false;
}
function hideSuggestions() {
  setTimeout(() => { showSuggestions.value = false; }, 150);
}

function switchNav(key) {
  currentNav.value = key;
  singleResult.value = null;
  batchResult.value = null;
  destroyChart();
}

function changeText(d, history, i) {
  const prev = i === 0 ? (history.length > 0 ? history[history.length - 1] : 0) : singleResult.value.details[i - 1].predicted_views;
  const diff = d.predicted_views - prev;
  return diff === 0 ? "0" : (diff > 0 ? "+" : "") + diff.toLocaleString();
}

function changeClass(d, history, i) {
  const prev = i === 0 ? (history.length > 0 ? history[history.length - 1] : 0) : singleResult.value.details[i - 1].predicted_views;
  const diff = d.predicted_views - prev;
  if (diff > 0) return "change-up";
  if (diff < 0) return "change-down";
  return "";
}

function pctText(d, history, i) {
  const prev = i === 0 ? (history.length > 0 ? history[history.length - 1] : 0) : singleResult.value.details[i - 1].predicted_views;
  if (prev === 0) return "—";
  const pct = ((d.predicted_views - prev) / prev * 100);
  return (pct > 0 ? "+" : "") + pct.toFixed(1) + "%";
}

function pctClass(d, history, i) {
  const prev = i === 0 ? (history.length > 0 ? history[history.length - 1] : 0) : singleResult.value.details[i - 1].predicted_views;
  if (prev === 0) return "";
  const pct = ((d.predicted_views - prev) / prev * 100);
  if (pct > 0) return "change-up";
  if (pct < 0) return "change-down";
  return "";
}

function destroyChart() {
  if (chartInstance) {
    if (resizeObserver) { resizeObserver.disconnect(); resizeObserver = null; }
    chartInstance.dispose(); chartInstance = null;
  }
}

function renderChart(data) {
  nextTick(() => {
    destroyChart();
    if (!chartRef.value) return;
    chartInstance = echarts.init(chartRef.value);
    const hLen = data.history_views.length;
    const hLabels = data.history_views.map((_, i) => `第${i+1}天`);
    const fLabels = data.future_predictions.map((_, i) => `第${hLen+i+1}天`);
    const option = {
      tooltip: {
        trigger: 'axis',
        backgroundColor: 'rgba(30,30,40,0.95)',
        borderColor: 'rgba(255,255,255,0.08)',
        textStyle: { color: '#FFFFFF' }
      },
      legend: {
        data: ['历史播放量', 'LSTM 预测播放量'],
        textStyle: { color: 'rgba(255,255,255,0.6)' },
        top: 0
      },
      grid: {
        left: '5%',
        right: '5%',
        bottom: '8%',
        top: '18%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: [...hLabels, ...fLabels],
        axisLabel: { color: 'rgba(255,255,255,0.4)', fontSize: 10, rotate: 30 },
        axisLine: { lineStyle: { color: 'rgba(255,255,255,0.08)' } }
      },
      yAxis: {
        type: 'value',
        name: '播放量',
        nameTextStyle: { color: 'rgba(255,255,255,0.5)' },
        axisLabel: { color: 'rgba(255,255,255,0.4)', formatter: v => v >= 10000 ? (v/10000).toFixed(1) + '万' : v },
        splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } }
      },
      series: [
        {
          name: '历史播放量',
          type: 'line',
          data: data.history_views,
          smooth: true,
          symbol: 'circle',
          symbolSize: 6,
          lineStyle: { color: '#38BDF8', width: 2 },
          itemStyle: { color: '#38BDF8' },
          areaStyle: { color: 'rgba(56,189,248,0.12)' }
        },
        {
          name: 'LSTM 预测播放量',
          type: 'line',
          data: [...new Array(hLen - 1).fill(null), data.history_views[hLen - 1], ...data.future_predictions],
          smooth: true,
          symbol: 'diamond',
          symbolSize: 8,
          lineStyle: { color: '#A78BFA', width: 2.5, type: 'dashed' },
          itemStyle: { color: '#A78BFA' },
          areaStyle: {
            color: {
              type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
              colorStops: [
                { offset: 0, color: 'rgba(167,139,250,0.35)' },
                { offset: 1, color: 'rgba(167,139,250,0.04)' },
              ],
            }
          },
          connectNulls: false,
        },
      ],
    };
    chartInstance.setOption(option);
    chartInstance.resize();

    if (resizeObserver) resizeObserver.disconnect();
    if (chartRef.value?.parentElement) {
      resizeObserver = new ResizeObserver(() => {
        nextTick(() => { if (chartInstance) chartInstance.resize(); });
      });
      resizeObserver.observe(chartRef.value.parentElement);
    }
  });
}

async function submitSingle() {
  if (!singleForm.value.video_id) { alert("请输入视频 ID"); return; }
  singleLoading.value = true;
  singleResult.value = null;
  try {
    const { data } = await http.post("/api/predict/lstm/", { mode: "single", video_id: singleForm.value.video_id });
    singleResult.value = data;
    renderChart(data);
  } catch (e) {
    alert("预测失败：" + (e.response?.data?.error || e.message));
  } finally { singleLoading.value = false; }
}

async function submitBatch() {
  batchLoading.value = true;
  batchResult.value = null;
  try {
    const { data } = await http.post("/api/predict/lstm/", { mode: "batch", sort_by: batchForm.value.sort_by, top_n: batchForm.value.top_n });
    batchResult.value = data;
  } catch (e) {
    alert("加载失败：" + (e.response?.data?.error || e.message));
  } finally { batchLoading.value = false; }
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

onUnmounted(() => { destroyChart(); });
window.addEventListener('resize', () => { if (chartInstance) chartInstance.resize(); });
</script>

<style scoped>
/* ── Layout ── */
.predict-page { width: 100%; height: 100vh; display: flex; position: relative; overflow: hidden; }
.sidebar { width: 240px; flex-shrink: 0; background: rgba(255,255,255,0.03); backdrop-filter: blur(30px); border-right: 1px solid rgba(255,255,255,0.1); position: relative; z-index: 2; display: flex; flex-direction: column; }
.sidebar-inner { display: flex; flex-direction: column; height: 100%; padding: 10px; }
.sidebar-header { display: flex; align-items: center; gap: 8px; padding: 12px 8px 16px; border-bottom: 1px solid rgba(255,255,255,0.06); margin-bottom: 8px; }
.sidebar-title { font-family: var(--font-display); font-size: .95rem; font-weight: 600; color: #fff; letter-spacing: -.02em; }
.sidebar-badge { font-size: .6rem; font-weight: 600; color: #38BDF8; border: 1px solid rgba(56,189,248,.2); background: rgba(56,189,248,.06); padding: 1px 6px; border-radius: 100px; }
.sidebar-nav { display: flex; flex-direction: column; gap: 2px; flex: 1; }
.nav-btn { display: flex; align-items: center; gap: 8px; width: 100%; padding: 8px 10px; border: none; background: transparent; border-radius: 8px; cursor: pointer; transition: all .2s ease; text-align: left; }
.nav-btn:hover { background: rgba(255,255,255,.05); }
.nav-btn.active { background: rgba(56,189,248,.1); }
.nav-icon { width: 24px; height: 24px; display: flex; align-items: center; justify-content: center; border-radius: 6px; color: rgba(255,255,255,.4); background: rgba(255,255,255,.04); flex-shrink: 0; transition: all .2s ease; }
.nav-btn.active .nav-icon { color: #38BDF8; background: rgba(56,189,248,.12); }
.nav-label { font-family: var(--font-sans); font-size: .78rem; font-weight: 500; color: rgba(255,255,255,.5); transition: color .2s ease; }
.nav-btn.active .nav-label { color: #fff; }
.sidebar-footer { padding-top: 6px; border-top: 1px solid rgba(255,255,255,.06); min-height: 38px; }
.ghost-btn { display: flex; align-items: center; justify-content: center; gap: 6px; width: 100%; padding: 6px 10px; border: 1px solid rgba(255,255,255,.08); background: transparent; border-radius: 8px; color: rgba(255,255,255,.4); font-family: var(--font-mono); font-size: .62rem; font-weight: 400; cursor: pointer; transition: all .2s ease; letter-spacing: .04em; }
.ghost-btn:hover { border-color: rgba(59,130,246,.3); color: rgba(255,255,255,.6); }
.ghost-btn svg { flex-shrink: 0; opacity: .6; }

/* ── Center Panel ── */
.center-panel { flex: 1; display: flex; align-items: center; justify-content: center; padding: 10px; position: relative; z-index: 2; min-width: 0; overflow: hidden; }
.panel-glass { width: 100%; max-width: 1400px; background: rgba(255,255,255,.03); backdrop-filter: blur(30px); border: 1px solid rgba(255,255,255,.1); border-radius: 16px; display: flex; flex-direction: column; overflow: hidden; }
.panel-header { padding: 10px 16px; border-bottom: 1px solid rgba(255,255,255,.06); flex-shrink: 0; }
.panel-title { font-family: var(--font-display); font-size: 1rem; font-weight: 600; color: #fff; margin: 0; letter-spacing: -.02em; }
.panel-desc { font-family: var(--font-sans); font-size: .78rem; color: rgba(255,255,255,.4); margin: 3px 0 0; }

/* ── Single layout: flex column, no scroll ── */
.single-layout { height: 100%; flex: 1; position: relative; }
.form-section { background: rgba(255,255,255,.03); border: 1px solid rgba(255,255,255,.06); border-radius: 14px; padding: 16px; margin: 10px 20px 0; flex-shrink: 0; width: auto; }
.form-section-title { font-family: var(--font-sans); font-size: .82rem; font-weight: 600; color: rgba(255,255,255,.7); margin: 0 0 12px; }
.form-field { margin-bottom: 0; }
.form-field label { display: block; font-size: .75rem; color: rgba(255,255,255,.5); margin-bottom: 5px; font-weight: 500; }
.input-row { display: flex; align-items: center; gap: 10px; }
.input-with-suggestions { position: relative; flex: 1; }
.form-actions { margin-top: 14px; text-align: center; }
.input-group { flex: 1; max-width: 480px; }
.input-label { display: block; font-size: .68rem; color: rgba(255,255,255,.4); margin-bottom: 4px; font-weight: 500; letter-spacing: .04em; }

/* Ghost Input */

.glass-input { width: 100%; padding: 10px 14px; background: rgba(255,255,255,.05); backdrop-filter: blur(12px); border: 1px solid rgba(255,255,255,.15); border-radius: 8px; color: #fff; font-size: .82rem; font-family: var(--font-sans); outline: none; transition: border-color .2s ease; box-sizing: border-box; }
.glass-input:focus { border-color: #3B82F6; }
.input-with-suggestions { position: relative; }
.suggestions-dropdown { position: absolute; top: 100%; left: 0; right: 0; z-index: 50; margin-top: 4px; background: rgba(255,255,255,.05); backdrop-filter: blur(24px); border: 1px solid rgba(255,255,255,.1); border-radius: 10px; overflow: hidden; box-shadow: 0 8px 40px rgba(0,0,0,.4); }
.suggestion-item { display: flex; align-items: center; gap: 8px; padding: 8px 12px; cursor: pointer; color: rgba(255,255,255,0.7); font-size: .82rem; font-family: var(--font-sans); transition: all .15s ease; }
.suggestion-item:hover { background: rgba(59,130,246,0.1); color: #fff; }
.suggestion-item svg { flex-shrink: 0; opacity: .4; }

/* Predict Button — blue-purple gradient */
.btn-primary { display: inline-flex; align-items: center; gap: 8px; padding: 8px 28px; background: linear-gradient(135deg, #3B82F6, #2563EB); color: #fff; border: none; border-radius: 10px; font-size: .82rem; font-weight: 600; cursor: pointer; transition: all .2s ease; box-shadow: 0 0 20px rgba(59,130,246,.25); }
.btn-primary:hover { box-shadow: 0 0 30px rgba(59,130,246,.45); transform: translateY(-1px); }
.btn-primary:active { transform: translateY(0); }
.btn-primary:disabled { opacity: .5; cursor: not-allowed; transform: none; }

.spinner { width: 14px; height: 14px; border: 2px solid rgba(255,255,255,.3); border-top-color: #fff; border-radius: 50%; animation: spin .6s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

/* ── Fullscreen loading overlay ── */
.fullscreen-loading { position: absolute; inset: 0; z-index: 100; background: rgba(10,10,25,0.85); backdrop-filter: blur(16px); display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 16px; border-radius: 16px; }
.scanline-bar { width: 200px; height: 2px; background: linear-gradient(90deg, transparent, #3B82F6, #8B5CF6, transparent); animation: scanlineMove 1.5s ease-in-out infinite; border-radius: 1px; }
@keyframes scanlineMove { 0% { transform: translateX(-60px); opacity: 0; } 50% { opacity: 1; } 100% { transform: translateX(60px); opacity: 0; } }
.loading-text { font-family: var(--font-mono); font-size: .82rem; color: rgba(255,255,255,.6); letter-spacing: .12em; display: flex; align-items: center; gap: 10px; }
.loading-dot { width: 6px; height: 6px; border-radius: 50%; background: #3B82F6; animation: pulse 1s ease-in-out infinite; }
@keyframes pulse { 0%,100% { opacity: .3; } 50% { opacity: 1; } }
.loading-progress { width: 160px; height: 3px; background: rgba(255,255,255,.06); border-radius: 2px; overflow: hidden; }
.loading-progress-bar { height: 100%; width: 0; background: linear-gradient(90deg, #3B82F6, #8B5CF6); border-radius: 2px; animation: progressFill 2s ease-in-out infinite; }
@keyframes progressFill { 0% { width: 0; } 50% { width: 70%; } 100% { width: 100%; } }

/* ── Single result area ── */
.single-result-area { flex: 1; display: flex; flex-direction: column; padding: 0 20px 12px; overflow-y: auto; scrollbar-width: none; }
.single-result-area::-webkit-scrollbar { display: none; }

/* Engine badge with scanline animation */
.engine-badge { position: relative; overflow: hidden; font-family: var(--font-mono); font-size: .65rem; color: rgba(255,255,255,.38); letter-spacing: .3em; padding: 8px 14px; margin: 8px 0 10px; background: rgba(255,255,255,.02); border: 1px solid rgba(255,255,255,.04); border-radius: 8px; flex-shrink: 0; }
.scanline-sim { position: absolute; left: 0; top: -100%; width: 1px; height: 300%; background: linear-gradient(180deg, transparent, rgba(59,130,246,.4), transparent); animation: scanVert 3s ease-in-out infinite; }
@keyframes scanVert {
  0% { left: 5%; top: -60%; }
  50% { left: 85%; top: 80%; }
  100% { left: 5%; top: -60%; }
}

/* Metrics bar — full-width frosted chips */
.metrics-bar { display: flex; gap: 10px; margin-bottom: 10px; flex-shrink: 0; }
.metric-chip { flex: 1; background: rgba(255,255,255,.04); border: 1px solid rgba(255,255,255,.06); border-radius: 10px; padding: 10px 14px; min-width: 0; }
.metric-label { font-size: .64rem; color: rgba(255,255,255,.35); margin-bottom: 4px; letter-spacing: .04em; }
.metric-row { display: flex; align-items: baseline; gap: 6px; }
.metric-value { font-size: 1.05rem; font-weight: 600; color: #fff; font-family: var(--font-display); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.trend-arrow { flex-shrink: 0; opacity: .6; }
.trend-arrow.up { color: #10B981; }
.trend-arrow.down { color: #EF4444; }

/* Chart — 45vh */
.lstm-chart { width: 100%; height: 40vh; min-height: 220px; flex-shrink: 0; margin: 2px 0 8px; }

/* Detail table */
.detail-section { flex-shrink: 0; margin-top: 4px; overflow: visible; }
.detail-title { font-size: .82rem; font-weight: 600; color: rgba(255,255,255,.6); margin: 0 0 6px; display: flex; align-items: center; gap: 8px; }
.detail-count { font-size: .68rem; font-weight: 400; color: rgba(255,255,255,.3); }
.detail-table { width: 100%; border-collapse: collapse; font-size: .8rem; }
.detail-table th { text-align: left; padding: 8px 10px; color: rgba(255,255,255,.4); font-weight: 500; border-bottom: 1px solid rgba(255,255,255,.06); font-size: .72rem; }
.detail-table td { padding: 8px 10px; color: rgba(255,255,255,.7); border-bottom: 1px solid rgba(255,255,255,.04); }
.change-up { color: #10B981; }
.change-down { color: #EF4444; }
.num-cell { text-align: right; font-family: var(--font-mono); font-size: .75rem; }

/* ── Batch layout ── */
.batch-layout { height: 100%; display: flex; flex-direction: column; }
.panel-desc.tech-subtitle { font-family: var(--font-sans); color: rgba(255,255,255,.55); font-size: .72rem; letter-spacing: .05em; margin: 0; line-height: 1.3; }

/* Control bar — compact horizontal */
.batch-controls { display: flex; align-items: center; gap: 16px; padding: 10px 20px; background: rgba(255,255,255,.03); border-bottom: 1px solid rgba(255,255,255,.05); flex-shrink: 0; justify-content: center; }
.control-group { display: flex; align-items: center; gap: 8px; }
.control-label { font-size: .7rem; color: rgba(255,255,255,.35); font-weight: 500; white-space: nowrap; }
.mini-select { padding: 5px 10px; background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.1); border-radius: 6px; color: #fff; font-size: .75rem; font-family: var(--font-sans); outline: none; cursor: pointer; }
.mini-select option { background: #1a1a2e; color: #fff; }
.range-input { padding: 5px 10px; background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.1); border-radius: 6px; color: #fff; font-size: .75rem; font-family: var(--font-mono); outline: none; width: 140px; }
.range-input::placeholder { color: rgba(255,255,255,.2); font-family: var(--font-sans); }
.range-input:focus { border-color: rgba(59,130,246,.5); }
.range-sep { color: rgba(255,255,255,.3); font-size: .8rem; }
.mini-slider-row { display: flex; align-items: center; gap: 8px; min-width: 100px; }
.glass-slider { flex: 1; -webkit-appearance: none; appearance: none; height: 4px; background: rgba(255,255,255,.1); border-radius: 2px; outline: none; }
.glass-slider::-webkit-slider-thumb { -webkit-appearance: none; width: 14px; height: 14px; border-radius: 50%; background: #38BDF8; border: 2px solid rgba(255,255,255,.3); cursor: pointer; box-shadow: 0 0 14px rgba(56,189,248,.5); }
.glass-slider::-moz-range-thumb { width: 14px; height: 14px; border-radius: 50%; background: #38BDF8; border: 2px solid rgba(255,255,255,.3); cursor: pointer; }
.slider-value { font-family: var(--font-mono); font-size: .82rem; color: #38BDF8; min-width: 36px; text-align: right; }

/* Top progress bar */
.top-progress { height: 3px; flex-shrink: 0; background: rgba(255,255,255,.04); overflow: hidden; }
.top-progress-bar { height: 100%; width: 0; background: linear-gradient(90deg, #3B82F6, #8B5CF6); border-radius: 2px; animation: progressFill 2s ease-in-out infinite; }

/* Batch result area */
.batch-result-area { flex: 1; display: flex; flex-direction: column; padding: 0 20px 12px; overflow: hidden; }
.batch-table-wrapper { flex: 1; overflow-y: auto; scrollbar-width: none; }
.batch-table-wrapper::-webkit-scrollbar { display: none; }

/* Batch table — zebra stripes, sticky header, HL col */
.batch-table { table-layout: fixed; border-collapse: collapse; font-size: .72rem; width: 100%; }
.batch-table th { position: sticky; top: 0; z-index: 2; padding: 10px 4px; color: rgba(255,255,255,.5); font-weight: 500; background: rgba(255,255,255,.08); backdrop-filter: blur(8px); border-bottom: 1px solid rgba(255,255,255,.06); font-size: .68rem; white-space: nowrap; text-align: right; }
.batch-table th:first-child { text-align: center; }
.batch-table th:nth-child(2) { text-align: left; }
.batch-table th:nth-child(3) { text-align: center; }
.batch-table td { padding: 10px 4px; color: rgba(255,255,255,.85); font-weight: 600; border-bottom: 1px solid rgba(255,255,255,.04); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.row-even { background: rgba(255,255,255,.018); }
.hl-col { color: #38BDF8; font-weight: 600; }
.batch-table .hl-col { color: #38BDF8; font-weight: 600; }

/* Column width rules — match header and data */
.col-idx { width: 3%; text-align: center; }
.col-vid { width: 11%; text-align: left; }
.col-hot { width: 1%; text-align: center; }
.col-total { width: 10%; text-align: right; color: #38BDF8; font-weight: 600; }
.col-day { width: calc(75% / 7); text-align: right; }

.idx-cell { color: rgba(255,255,255,.3); font-family: var(--font-mono); font-size: .68rem; }
.vid-cell { font-family: var(--font-mono); font-size: .7rem; color: rgba(255,255,255,.5); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.num-cell { font-family: var(--font-mono); font-size: .7rem; text-align: right; }
.hot-badge { color: #F59E0B; font-size: .68rem; font-weight: 600; }
.cold-badge { color: rgba(255,255,255,.25); font-size: .68rem; }

.w-full { width: 100%; }

/* Glass button */
.btn-glass { display: inline-flex; align-items: center; gap: 8px; padding: 8px 20px; background: rgba(255,255,255,.06); backdrop-filter: blur(12px); border: 1px solid rgba(255,255,255,.1); color: #fff; border-radius: 10px; font-size: .78rem; font-weight: 500; cursor: pointer; transition: all .2s ease; white-space: nowrap; }
.btn-glass:hover { background: rgba(255,255,255,.1); border-color: rgba(255,255,255,.2); }
.btn-glass:disabled { opacity: .4; cursor: not-allowed; }

/* ── Transitions ── */
.fade-enter-active, .fade-leave-active { transition: opacity .3s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

/* ── Responsive ── */
@media (max-width: 900px) {
  .sidebar { width: 56px; }
  .sidebar-title, .sidebar-badge, .nav-label, .ghost-btn span { display: none; }
  .sidebar-header { justify-content: center; padding: 12px 0; }
  .center-panel { padding: 10px; }
  .panel-glass { border-radius: 16px; }
  .metrics-bar { flex-wrap: wrap; }
  .metric-chip { min-width: calc(50% - 6px); }
}
@media (max-width: 640px) {
  .sidebar { display: none; }
  .center-panel { padding: 6px; }
  .panel-glass { border-radius: 12px; }
  .panel-header { padding: 12px 14px; }
  .single-input-area { flex-direction: column; align-items: stretch; }
  .input-group { max-width: none; }
  .metrics-bar { flex-direction: column; }
  .batch-controls { flex-wrap: wrap; gap: 8px; }
}
</style>
