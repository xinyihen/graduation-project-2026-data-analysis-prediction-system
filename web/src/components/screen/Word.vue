<template>
  <div class="chart-container" :style="containerStyle">
    <!-- 分组选择器 -->
    <div v-if="groupOptions.length > 0" class="group-selector">
      <select v-model="currentGroup" @change="switchGroup(currentGroup)" class="group-select">
        <option v-for="group in groupOptions" :key="group" :value="group">
          {{ group }}
        </option>
      </select>
    </div>
    <div ref="wordChart" class="word-chart" :style="chartStyle"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, computed, nextTick } from 'vue'
import * as echarts from 'echarts'
import 'echarts-wordcloud'
import http from '@/utils/http'

const props = defineProps({
  chartConfig: {
    type: Object,
    required: true
  }
})

// 组件引用
const wordChart = ref(null)
let chartInstance = null

// 响应式数据
const chartData = ref(null)
const groupOptions = ref([])
const currentGroup = ref('')

// 样式配置
const style_option = {
  tooltip: {
    show: true,
    formatter: function (params) {
      return `${params.name}: ${params.value}`
    },
    textStyle: {
      color: '#FFFFFF',
      fontSize: 14
    },
    backgroundColor: 'rgba(30,30,40,0.95)',
    borderColor: 'rgba(255,255,255,0.08)',
    borderWidth: 1
  },
  series: [{
    type: 'wordCloud',
    gridSize: 4,
    sizeRange: [12, 45],
    rotationRange: [-45, 45],
    rotationStep: 15,
    shape: 'circle',
    width: '100%',
    height: '100%',
    drawOutOfBound: true,
    layoutAnimation: true,
    textStyle: {
      fontFamily: '-apple-system, sans-serif',
      fontWeight: 'bold',
      color: function () {
        const colors = [
          '#3B82F6', '#30D158', '#FF9F0A', '#FF453A',
          '#BF5AF2', '#5E5CE6', '#FF9F0A', '#8E8E93'
        ];
        return colors[Math.floor(Math.random() * colors.length)];
      }
    },
    emphasis: {
      focus: 'self'
    }
  }]
}

// 容器样式配置
const containerStyleConfig = {
  backgroundColor: 'transparent',
  borderRadius: '10px',
  borderColor: 'transparent',
  padding: '0'
}

// 计算属性
const displayTitle = computed(() => {
  // 直接从配置中获取标题，避免循环依赖
  const baseTitle = props.chartConfig?.init_option?.title?.text || '词云图'
  return currentGroup.value ? `${baseTitle} - ${currentGroup.value}` : baseTitle
})

// 初始化配置合并
const initialOptions = computed(() => {
  // 合并初始化配置和样式配置
  const initOption = props.chartConfig?.init_option || {}
  return {
    ...initOption,
    ...style_option,
    // 确保title配置正确合并
    title: {
      text: displayTitle.value,
      textStyle: {
        color: '#FFFFFF',
        fontSize: 16
      },
      left: 'center',
      top: '10px',
      ...initOption.title
    }
  }
})

// 动态样式应用
const containerStyle = computed(() => ({
  background: containerStyleConfig.backgroundColor,
  borderRadius: containerStyleConfig.borderRadius,
  border: `1px solid ${containerStyleConfig.borderColor}`,
  padding: containerStyleConfig.padding,
  position: 'relative',
  height: '100%',
  minHeight: '180px'
}))

const chartStyle = computed(() => ({
  width: '100%',
  height: '100%',
  minHeight: '250px'
}))

// 处理词云数据
const processWordCloudData = (data) => {
  console.log('处理词云数据，输入数据:', data, '数据类型:', typeof data, '是否为数组:', Array.isArray(data))

  if (!data) {
    console.log('数据为空，返回空数组')
    return []
  }

  // 处理不同格式的数据
  let processedData = []

  if (Array.isArray(data)) {
    // 如果是数组，处理每个元素
    processedData = data.map((item, index) => {
      if (typeof item === 'string') {
        // 如果是字符串，直接使用
        return {
          name: item,
          value: 60 - index * 3 // 递减权重，确保所有词汇都能显示
        }
      } else if (Array.isArray(item) && item.length > 0) {
        // 如果是数组（表格数据行），取第一个元素作为名称
        return {
          name: String(item[0]),
          value: 60 - index * 3 // 递减权重
        }
      } else if (typeof item === 'object' && item !== null) {
        // 如果是对象，尝试获取名称字段
        const name = item.name || item.公司名称 || item.text || String(item)
        return {
          name: String(name),
          value: 60 - index * 3 // 递减权重
        }
      }
      return null
    }).filter(item => item !== null && item.name && item.name.trim() !== '')
  } else if (typeof data === 'object') {
    // 如果是对象，尝试提取值
    const values = Object.values(data)
    if (values.length > 0) {
      processedData = values.map((item, index) => ({
        name: String(item),
        value: 60 - index * 3 // 递减权重，确保所有词汇都能显示
      }))
    }
  }

  console.log('处理后的词云数据:', processedData, '数据长度:', processedData.length)
  return processedData
}

// 获取图表数据
const getChartData = async () => {
  try {
    // 确保发送正确的API参数格式
    const requestData = {
      chart_type: {
        value: props.chartConfig.api_params.chart_type.value || 'word'
      },
      group_original: props.chartConfig.api_params.group_original,
      name_original: props.chartConfig.api_params.name_original,
      value_original: props.chartConfig.api_params.value_original
    }

    console.log('发送词云图API请求:', requestData)

    const response = await http.post('/api/dataset/chart/', requestData)

    if (response.data.code === 200) {
      console.log('词云图API返回数据:', response.data.data)
      chartData.value = response.data.data

      // 处理分组选项
      if (props.chartConfig.api_params.group_original && props.chartConfig.api_params.group_original !== '') {
        groupOptions.value = Object.keys(response.data.data)
        if (groupOptions.value.length > 0) {
          currentGroup.value = groupOptions.value[0]
        }
      } else {
        console.log('无分组配置，数据结构:', response.data.data)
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

// 初始化词云图
const initWordChart = () => {
  if (!wordChart.value) return

  if (chartInstance) {
    chartInstance.dispose()
  }

  chartInstance = echarts.init(wordChart.value)

  // 获取当前数据
  let wordData = []
  console.log('处理词云数据，chartData:', chartData.value, 'currentGroup:', currentGroup.value)

  if (chartData.value && currentGroup.value) {
    const currentData = chartData.value[currentGroup.value]
    console.log('有分组数据:', currentData)
    if (currentData && currentData.data) {
      wordData = processWordCloudData(currentData.data)
    }
  } else if (chartData.value && !currentGroup.value) {
    // 如果没有分组，直接检查数据结构
    console.log('无分组，数据类型:', typeof chartData.value, '是否为数组:', Array.isArray(chartData.value))

    if (Array.isArray(chartData.value)) {
      // 如果chartData.value直接是数组
      wordData = processWordCloudData(chartData.value)
    } else if (chartData.value.data && Array.isArray(chartData.value.data)) {
      // 如果chartData.value是对象，包含data字段（API返回格式：{data: [...], name: '...'}）
      console.log('发现data字段，数据:', chartData.value.data)
      wordData = processWordCloudData(chartData.value.data)
    } else {
      // 如果chartData.value是对象，使用第一个可用数据
      const firstKey = Object.keys(chartData.value)[0]
      console.log('第一个键:', firstKey, '数据:', chartData.value[firstKey])
      if (firstKey && chartData.value[firstKey]?.data) {
        wordData = processWordCloudData(chartData.value[firstKey].data)
      }
    }
  }

  console.log('最终词云数据长度:', wordData.length, '数据:', wordData)

  // 如果没有数据，使用默认数据
  if (wordData.length === 0) {
    console.log('没有有效的词云数据，使用默认数据')
    wordData = [
      { name: '无数据', value: 50 },
    ]
  }

  // 合并配置
  const options = {
    ...initialOptions.value,
    series: [{
      ...initialOptions.value.series[0],
      data: wordData
    }]
  }

  chartInstance.setOption(options)

  // 监听窗口变化
  const handleResize = () => {
    if (chartInstance) {
      chartInstance.resize()
    }
  }

  window.addEventListener('resize', handleResize)

  // 设置 ResizeObserver
  if (wordChart.value?.parentElement) {
    const ro = new ResizeObserver(() => {
      if (chartInstance) chartInstance.resize()
    })
    ro.observe(wordChart.value.parentElement)
    // 保存到 chartInstance 以便清理
    chartInstance.__resizeObserver = ro
  }

  return () => {
    window.removeEventListener('resize', handleResize)
  }
}

// 切换分组
const switchGroup = (group) => {
  currentGroup.value = group
  nextTick(() => {
    initWordChart()
  })
}

// 监听配置变化
watch(() => props.chartConfig, async () => {
  await loadChartData()
}, { deep: true })

// 监听当前分组变化
watch(() => currentGroup.value, () => {
  nextTick(() => {
    initWordChart()
  })
})

// 加载图表数据
const loadChartData = async () => {
  await getChartData()
  nextTick(() => {
    initWordChart()
  })
}

// 定时刷新间隔（30秒）
let refreshInterval = null

onMounted(async () => {
  await loadChartData()
  
  // 设置定时刷新
  refreshInterval = setInterval(async () => {
    await loadChartData()
  }, 30000)
})

onUnmounted(() => {
  if (chartInstance) {
    // 断开 ResizeObserver
    if (chartInstance.__resizeObserver) {
      chartInstance.__resizeObserver.disconnect()
    }
    chartInstance.dispose()
    chartInstance = null
  }

  // 清除定时器
  if (refreshInterval) {
    clearInterval(refreshInterval)
  }
})
</script>

<style scoped>
.chart-container {
  backdrop-filter: blur(10px);
  flex: 1;
  min-height: 0;
  position: relative;
  width: 100%;
  height: 100%;
  background: transparent;
  border-radius: 10px;
  padding: 5px;
}

.word-chart {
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