<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import * as echarts from 'echarts'
import 'echarts-gl'
import { api } from '../api'
import { enName, zhName } from '../countryMap'

const props = defineProps({
  /** 当前选中国家代码（父组件驱动，用于地球转动） */
  activeCountry: { type: String, default: null },
  /** 高亮中心点（父组件传入 {id, lon, lat} 时聚焦） */
  focusPoint: { type: Object, default: null },
})

const emit = defineEmits(['country-click', 'center-click'])

const el = ref(null)
let chart = null
let mapRegistered = false
let countryData = []      // [{code, count, lon, lat, ...}]
let centerPoints = []     // [{id, lon, lat, name, ...}]
let autoRotateTimer = null

// ---------- 颜色工具 ----------
function yearColor(y) {
  if (y == null) return '#8fa8c8'
  if (y <= 2010) return '#C5D9F1'
  if (y <= 2014) return '#99BBE6'
  if (y <= 2018) return '#6B9BD6'
  if (y <= 2022) return '#3D7BC6'
  return '#123C7E'
}
function typeSize(t) {
  if (t.includes('AI') || t.includes('智算')) return 6
  if (t.includes('超算')) return 5
  if (t.includes('云') || t.includes('IDC')) return 4
  return 3
}

// ---------- 初始化 ----------
async function init() {
  if (chart) return
  chart = echarts.init(el.value)

  // 加载世界地图 GeoJSON：优先用 window.__P1_GEOJSON__（内联版），fallback 到 fetch
  if (window.__P1_GEOJSON__) {
    echarts.registerMap('world', window.__P1_GEOJSON__)
    mapRegistered = true
  } else {
    const res = await fetch('/data/world.geojson')
    const geojson = await res.json()
    echarts.registerMap('world', geojson)
    mapRegistered = true
  }

  // 拉取国家聚合 + 全部中心点（失败时降级为空，不阻断地球渲染）
  const [cRes, pRes] = await Promise.allSettled([api.countries(), api.centers()])
  countryData = cRes.status === 'fulfilled' ? cRes.value : []
  centerPoints = pRes.status === 'fulfilled' ? pRes.value : []

  render()
  bindEvents()
  startAutoRotate()
}

function render() {
  // map3D 数据：国家 -> 数据中心数量
  const maxCount = Math.max(...countryData.map(c => c.count), 1)
  const mapData = countryData.map(c => ({
    name: enName(c.code),
    value: c.count,
    code: c.code,
  }))

  // scatter3D 数据：数据中心点
  const scatterData = centerPoints.map(p => ({
    name: p.name,
    value: [p.lon, p.lat, 0],
    dcId: p.id,
    year: p.year,
    operatorType: p.operator_type,
  }))

  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: {
      show: true,
      backgroundColor: 'rgba(10,20,40,.88)',
      borderColor: 'rgba(120,160,255,.3)',
      textStyle: { color: '#dbe6ff', fontSize: 12 },
      formatter: (params) => {
        const d = params.data
        if (!d) return ''
        if (params.seriesType === 'map3D') {
          const c = countryData.find(x => enName(x.code) === d.name)
          if (!c) return ''
          return `<b style="font-size:14px">${zhName(c.code)}（${c.name_zh}）</b><br/>数据中心：<b style="color:#6ea8ff">${c.count}</b> 个<br/>启用年份：${c.year_min ?? '—'} ~ ${c.year_max ?? '—'}<br/><span style="color:#7d8fb0">点击查看详情 ↓</span>`
        }
        if (params.seriesType === 'scatter3D') {
          return `<b style="font-size:14px">${d.name}</b><br/>年份：${d.year ?? '待核实'}<br/>类型：${d.operatorType}<br/><span style="color:#7d8fb0">点击查看详情 ↓</span>`
        }
        return ''
      },
    },

    globe: {
      baseTexture: window.__P1_EARTH__ || '/data/earth.jpg',
      heightTexture: window.__P1_EARTH__ || '/data/earth.jpg',
      displacementScale: 0.05,
      shading: 'lambert',
      environment: 'none',
      diffuseTexture: window.__P1_EARTH__ || '/data/earth.jpg',
      atmosphere: {
        show: true,
        color: '#3d6bff',
        glowPower: 90,
        innerGlowPower: 3,
      },
      light: {
        ambient: { intensity: 0.9, color: '#ffffff' },
        main: { intensity: 1.2, shadow: false, color: '#ffffff' },
      },
      viewControl: {
        autoRotate: true,
        autoRotateSpeed: 3,
        distance: 260,
        minDistance: 120,
        maxDistance: 600,
        alpha: 40,
        beta: 0,
        panSensitivity: 0,
        rotateSensitivity: 1,
      },
    },

    series: [
      {
        type: 'map3D',
        map: 'world',
        data: mapData,
        regionHeight: 2,
        shading: 'lambert',
        boxHeight: 2,
        itemStyle: {
          color: (params) => {
            const c = countryData.find(x => enName(x.code) === params.name)
            if (!c) return '#1a2a4a'
            const r = c.count / maxCount
            const R = Math.round(22 + r * 60)
            const G = Math.round(42 + r * 90)
            const B = Math.round(80 + r * 160)
            return `rgb(${R},${G},${B})`
          },
          borderWidth: 0.5,
          borderColor: '#0c1626',
        },
        emphasis: {
          itemStyle: { color: '#4d8dff' },
          label: { show: true, color: '#fff', fontSize: 11 },
        },
        label: { show: false },
      },
      {
        type: 'scatter3D',
        coordinateSystem: 'globe',
        data: scatterData,
        symbolSize: (val, params) => typeSize(params.data.operatorType),
        itemStyle: {
          color: (params) => yearColor(params.data.year),
          opacity: 0.95,
          borderColor: '#ffffff',
          borderWidth: 0.6,
        },
        emphasis: {
          scale: 1.6,
          itemStyle: { borderColor: '#fff', borderWidth: 1.2 },
        },
      },
    ],
  })

  // 初始面向中国
  setTimeout(() => {
    if (chart) chart.setOption({ globe: { center: [104, 35] } })
  }, 300)
}

function bindEvents() {
  chart.on('click', 'series.map3D', (params) => {
    const c = countryData.find(x => enName(x.code) === params.name)
    if (c) {
      stopAutoRotate()
      emit('country-click', c)
    }
  })
  chart.on('click', 'series.scatter3D', (params) => {
    const d = params.data
    if (d && d.dcId != null) {
      stopAutoRotate()
      emit('center-click', d)
    }
  })
}

// ---------- 自转控制 ----------
function startAutoRotate() {
  if (autoRotateTimer) return
  autoRotateTimer = setInterval(() => {
    if (!chart) return
    const opt = chart.getOption()
    // 若无 activeCountry 才自转
    if (!props.activeCountry && !props.focusPoint) {
      const cur = chart.getOption().globe[0]?.center || [0, 0]
      chart.setOption({ globe: { center: [cur[0] + 0.2, cur[1]] } })
    }
  }, 100)
}
function stopAutoRotate() {
  if (autoRotateTimer) {
    clearInterval(autoRotateTimer)
    autoRotateTimer = null
  }
}

// ---------- 响应父组件：转动到某国 ----------
watch(
  () => props.activeCountry,
  (code) => {
    if (!chart || !code) return
    const c = countryData.find(x => x.code === code)
    if (c) {
      stopAutoRotate()
      chart.setOption({ globe: { center: [c.lon, c.lat] } })
    }
  }
)

// ---------- 响应父组件：聚焦某中心点 ----------
watch(
  () => props.focusPoint,
  (fp) => {
    if (!chart || !fp) return
    stopAutoRotate()
    chart.setOption({ globe: { center: [fp.lon, fp.lat] } })
  }
)

onMounted(init)
onBeforeUnmount(() => {
  stopAutoRotate()
  if (chart) { chart.dispose(); chart = null }
})

defineExpose({ chart })
</script>

<template>
  <div ref="el" class="globe" />
</template>

<style scoped>
.globe {
  width: 100%;
  height: 100%;
  position: absolute;
  inset: 0;
}
</style>
