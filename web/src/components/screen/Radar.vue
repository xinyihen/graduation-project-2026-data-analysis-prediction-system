<template>
  <div class="chart-container">
    <!-- 分组选择器 -->
    <div v-if="groupOptions.length > 0" class="group-selector">
      <select v-model="currentGroup" @change="switchGroup(currentGroup)" class="group-select">
        <option v-for="group in groupOptions" :key="group" :value="group">
          {{ group }}
        </option>
      </select>
    </div>
    <div ref="radarChart" class="radar-chart"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'
import http from '@/utils/http'

const props = defineProps({
  chartConfig: {
    type: Object,
    required: true
  }
})

const radarChart = ref(null)
let chartInstance = null

// 分组相关状态
const groupOptions = ref([])
const currentGroup = ref('')
const chartData = ref(null)

// 样式配置
const style_option = {
  tooltip: {
    trigger: 'item',
    backgroundColor: 'rgba(30,30,40,0.95)',
    borderColor: 'rgba(255,255,255,0.08)',
    textStyle: {
      color: '#FFFFFF'
    }
  },
  legend: {
    data: [],
    textStyle: {
      color: '#FFFFFF'
    }
  }
}

// 获取图表数据
const getChartData = async () => {
  try {
    // 确保发送正确的API参数格式
    const requestData = {
      chart_type: {
        value: props.chartConfig.api_params.chart_type.value || 'radar'
      },
      group_original: props.chartConfig.api_params.group_original,
      name_original: props.chartConfig.api_params.name_original,
      value_original: props.chartConfig.api_params.value_original
    }

    const response = await http.post('/api/dataset/chart/', requestData)

    if (response.data.code === 200) {
      chartData.value = response.data.data

      // 处理分组选项
      if (props.chartConfig.api_params.group_original && props.chartConfig.api_params.group_original !== '') {
        groupOptions.value = Object.keys(response.data.data)
        if (groupOptions.value.length > 0) {
          currentGroup.value = groupOptions.value[0]
        }
      }

      return response.data.data
    } else {
      console.error('获取图表数据失败:', response.data.message)
      return null
    }
  } catch (error) {
    console.error('API请求失败:', error)
    return null
  }
}

// 初始化雷达图
const initRadarChart = () => {
  if (!radarChart.value) return

  chartInstance = echarts.init(radarChart.value)

  // 合并初始配置和样式配置
  const initialOptions = {
    ...props.chartConfig.init_option,
    ...style_option,
    title: {
      ...props.chartConfig.init_option.title,
      textStyle: {
        color: '#FFFFFF',
        fontSize: 14
      }
    },
    radar: {
      indicator: [],
      axisName: {
        color: 'rgba(255,255,255,0.65)'
      },
      axisLine: {
        lineStyle: {
          color: 'rgba(255,255,255,0.08)'
        }
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(255,255,255,0.08)'
        }
      },
      splitArea: {
        areaStyle: {
          color: ['rgba(255,255,255,0.04)']
        }
      }
    },
    series: []
  }

  chartInstance.setOption(initialOptions)
}

// 更新图表数据
const updateChart = (data) => {
  if (!chartInstance || !data) return

  let updateData

  // 判断是否需要分组显示
  if (props.chartConfig.api_params.group_original && props.chartConfig.api_params.group_original !== '') {
    // 分组显示：使用当前选中分组的数据
    updateData = data[currentGroup.value]
  } else {
    // 不分组：直接使用数据
    updateData = data
  }

  if (!updateData) return

  const updateOptions = {
    radar: updateData.radar || {
      indicator: updateData.indicator || []
    },
    series: updateData.series.map(seriesItem => ({
      ...seriesItem,
      type: 'radar',
      areaStyle: {
        color: 'rgba(59,130,246,0.15)'
      },
      lineStyle: {
        color: '#3B82F6',
        width: 2
      },
      itemStyle: {
        color: '#3B82F6',
        borderColor: 'rgba(255,255,255,0.2)',
        borderWidth: 2
      },
      symbol: 'circle',
      symbolSize: 8
    }))
  }

  chartInstance.setOption(updateOptions)
}

// 切换分组
const switchGroup = (group) => {
  currentGroup.value = group
  updateChart(chartData.value)
}

// 窗口大小变化时重新调整图表
const handleResize = () => {
  if (chartInstance) {
    chartInstance.resize()
  }
}

// 监听配置变化
watch(() => props.chartConfig, async () => {
  if (chartInstance) {
    await loadChartData()
  }
}, { deep: true })

// 监听分组变化
watch(currentGroup, () => {
  updateChart(chartData.value)
})

// 加载图表数据
const loadChartData = async () => {
  const data = await getChartData()
  if (data) {
    updateChart(data)
  }
}

onMounted(async () => {
  initRadarChart()
  await loadChartData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (chartInstance) {
    chartInstance.dispose()
  }
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.chart-container {
  width: 100%;
  height: 100%;
  background: transparent;
  border-radius: 10px;
  padding: 5px;
  flex: 1;
  min-height: 0;
  overflow: hidden;
  position: relative;
}

.radar-chart {
  width: 100%;
  height: 100%;
  min-height: 180px;
}

.group-selector {
  position: absolute;
  top: 5px;
  right: 10px;
  z-index: 10;
}

.group-select {
  background: var(--color-accent-soft);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text-primary);
  padding: 5px 12px;
  font-size: 12px;
  outline: none;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.group-select:hover {
  background: rgba(0, 113, 227, 0.1);
  border-color: var(--color-accent);
}

.group-select option {
  background: var(--color-bg-secondary);
  color: var(--color-text-primary);
}
</style>