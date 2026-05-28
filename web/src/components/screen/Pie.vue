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
    <div ref="pieChart" class="pie-chart"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import http from '@/utils/http'

const props = defineProps({
  chartConfig: {
    type: Object,
    required: true
  }
})

const pieChart = ref(null)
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
    show: false
  }
}

// 获取图表数据
const getChartData = async () => {
  try {
    // 确保发送正确的API参数格式
    const requestData = {
      chart_type: {
        value: props.chartConfig.api_params.chart_type.value || 'pie'
      },
      group_original: props.chartConfig.api_params.group_original,
      name_original: props.chartConfig.api_params.name_original,
      value_original: props.chartConfig.api_params.value_original
    }

    console.log('饼图API请求参数:', requestData)

    const response = await http.post('/api/dataset/chart/', requestData)

    console.log('饼图API返回:', response.data)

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
    console.error('饼图API请求失败:', error)
    return null
  }
}

// 初始化饼图
const initPieChart = () => {
  if (!pieChart.value) return

  chartInstance = echarts.init(pieChart.value)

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
    series: []
  }

  chartInstance.setOption(initialOptions)
}

// 更新图表数据
const updateChart = (data) => {
  if (!chartInstance || !data) {
    console.log('饼图: chartInstance或data为空', { chartInstance: !!chartInstance, data })
    return
  }

  let updateData

  // 判断是否需要分组显示
  if (props.chartConfig.api_params.group_original && props.chartConfig.api_params.group_original !== '') {
    // 分组显示：使用当前选中分组的数据
    updateData = data[currentGroup.value]
  } else {
    // 不分组：直接使用数据
    updateData = data
  }

  console.log('饼图更新数据:', updateData)

  if (!updateData) {
    console.log('饼图: updateData为空')
    return
  }

  // 处理数据格式 - 饼图需要 [{name, value}] 格式
  let seriesData = []
  
  if (updateData.series && Array.isArray(updateData.series)) {
    // 标准格式
    seriesData = updateData.series
  } else if (updateData.data && Array.isArray(updateData.data)) {
    // data字段格式
    seriesData = [{ data: updateData.data }]
  } else if (Array.isArray(updateData)) {
    // 直接是数组
    seriesData = [{ data: updateData }]
  }

  console.log('饼图series数据:', seriesData)

  const updateOptions = {
    series: seriesData.map(seriesItem => ({
      ...seriesItem,
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['50%', '55%'],
      avoidLabelOverlap: true,
      itemStyle: {
        borderRadius: 10,
        borderColor: 'rgba(255,255,255,0.15)',
        borderWidth: 2
      },
      label: {
        show: true,
        color: 'rgba(255,255,255,0.85)',
        fontSize: 12,
        formatter: '{b}: {d}%'
      },
      labelLine: {
        lineStyle: {
          color: 'rgba(255,255,255,0.35)'
        }
      },
      emphasis: {
        label: {
          show: true,
          fontSize: 14,
          fontWeight: 'bold'
        }
      },
      color: ['#3B82F6', '#30D158', '#FF9F0A', '#FF453A', '#BF5AF2', '#5E5CE6', '#64D2FF', '#8E8E93']
    }))
  }

  chartInstance.setOption(updateOptions)
  nextTick(() => {
    if (chartInstance) chartInstance.resize()
  })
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

// 计时器刷新间隔（30秒）
let refreshInterval = null

// ResizeObserver 监听父容器尺寸变化
let resizeObserver = null

onMounted(async () => {
  initPieChart()
  await loadChartData()
  window.addEventListener('resize', handleResize)

  // 设置 ResizeObserver 监听父容器
  if (pieChart.value?.parentElement) {
    resizeObserver = new ResizeObserver(() => {
      nextTick(() => {
        if (chartInstance) chartInstance.resize()
      })
    })
    resizeObserver.observe(pieChart.value.parentElement)
  }

  // 设置定时刷新
  refreshInterval = setInterval(async () => {
    await loadChartData()
  }, 30000)
})

onUnmounted(() => {
  if (chartInstance) {
    chartInstance.dispose()
  }
  window.removeEventListener('resize', handleResize)
  if (resizeObserver) {
    resizeObserver.disconnect()
  }

  // 清除定时器
  if (refreshInterval) {
    clearInterval(refreshInterval)
  }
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

.pie-chart {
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
  background: rgba(59, 130, 246, 0.1);
  border-color: var(--color-accent);
}

.group-select option {
  background: var(--color-bg-secondary);
  color: var(--color-text-primary);
}
</style>