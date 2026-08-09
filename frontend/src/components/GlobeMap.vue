<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'
import 'echarts-gl'
import { enName } from '../countryMap'

const emit = defineEmits(['country-click', 'center-click'])

const el = ref(null)
let chart = null
let countryData = []      // [{code, count}]
let centerPoints = []     // [{id, lon, lat, ...}]
let autoRotateTimer = null
let hoverCountryCode = null

// 年份色阶
function yearColor(y) {
  if (y == null) return '#8fa8c8'
  if (y <= 2010) return '#C5D9F1'
  if (y <= 2014) return '#99BBE6'
  if (y <= 2018) return '#6B9BD6'
  if (y <= 2022) return '#3D7BC6'
  return '#123C7E'
}
function typeSize(t) {
  if (!t) return 4
  if (t.includes('AI') || t.includes('智算')) return 6
  if (t.includes('超算')) return 5
  if (t.includes('云') || t.includes('IDC')) return 4
  return 3
}

async function init() {
  if (chart) return
  chart = echarts.init(el.value)

  // 加载世界地图 GeoJSON：优先用 window.__P1_GEOJSON__（内联版），fallback 到 fetch
  if (window.__P1_GEOJSON__) {
    echarts.registerMap('world', window.__P1_GEOJSON__)
  } else {
    const res = await fetch('/data/world.geojson')
    const geojson = await res.json()
    echarts.registerMap('world', geojson)
  }

  // 内置数据中心点（不再依赖后端）
  const allCenters = window.__P1_CENTERS__ || []
  centerPoints = allCenters
  countryData = aggregateCountries(allCenters)

  render()
  bindEvents()
  startAutoRotate()
}

function aggregateCountries(centers) {
  const map = new Map()
  for (const c of centers) {
    if (!c.country_code) continue
    map.set(c.country_code, (map.get(c.country_code) || 0) + 1)
  }
  return Array.from(map.entries()).map(([code, count]) => ({ code, count }))
}

function render() {
  const maxCount = Math.max(...countryData.map(c => c.count), 1)
  const mapData = countryData.map(c => ({
    name: enName(c.code),
    value: c.count,
    code: c.code,
  }))

  const scatterData = centerPoints.map(p => ({
    name: p.name,
    value: [p.lon, p.lat, typeSize(p.operator_type)],
    dcId: p.id,
    year: p.year,
    operatorType: p.operator_type,
  }))

  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(10,20,40,.92)',
      borderColor: 'rgba(120,160,255,.4)',
      textStyle: { color: '#dbe6ff', fontSize: 12 },
      formatter: (params) => {
        const d = params.data
        if (!d) return ''
        if (params.seriesType === 'map3D') {
          const c = countryData.find(x => enName(x.code) === d.name)
          if (!c) return ''
          return `<b style="font-size:14px">${d.name}</b><br/>数据中心：<b style="color:#6ea8ff">${c.count}</b> 个<br/><span style="color:#7d8fb0">点击跳转到该国 →</span>`
        }
        if (params.seriesType === 'scatter3D') {
          return `<b style="font-size:13px">${d.name}</b><br/>年份：${d.year ?? '待核实'}<br/>类型：${d.operatorType}<br/><span style="color:#7d8fb0">点击查看详情 ↓</span>`
        }
        return ''
      },
    },
    globe: {
      baseTexture: window.__P1_EARTH__ || '/data/earth.jpg',
      displacementScale: 0,           // 不让纹理产生高度起伏（避免和 map3D 叠加成"两层"）
      shading: 'lambert',
      environment: 'none',
      diffuseTexture: window.__P1_EARTH__ || '/data/earth.jpg',
      atmosphere: { show: true, color: '#3d6bff', glowPower: 90, innerGlowPower: 3 },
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
        alpha: 40, beta: 0,
        panSensitivity: 0,
        rotateSensitivity: 1,
      },
    },
    series: [
      {
        type: 'map3D',
        map: 'world',
        data: mapData,
        regionHeight: 0,         // 国家贴平（不凸出立体块，避免和球面叠加）
        boxHeight: 0,
        shading: 'lambert',
        itemStyle: {
          color: (params) => {
            const c = countryData.find(x => enName(x.code) === params.name)
            if (!c) return '#1a2a4a'
            const r = c.count / maxCount
            const R = Math.round(22 + r * 70)
            const G = Math.round(42 + r * 100)
            const B = Math.round(80 + r * 170)
            return `rgb(${R},${G},${B})`
          },
          borderWidth: 0.4,
          borderColor: '#0c1626',
          opacity: 0.9,
        },
        emphasis: {
          itemStyle: { color: '#4d8dff', opacity: 1 },
        },
        label: { show: false },
      },
      {
        type: 'scatter3D',
        coordinateSystem: 'globe',
        data: scatterData,
        symbolSize: (val) => val[2] || 4,
        itemStyle: {
          color: (params) => yearColor(params.data.year),
          opacity: 0.95,
          borderColor: '#ffffff',
          borderWidth: 0.5,
        },
        emphasis: { scale: 1.6, itemStyle: { borderColor: '#fff', borderWidth: 1.2 } },
      },
    ],
  })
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

// 自转控制
function startAutoRotate() {
  if (autoRotateTimer) return
  autoRotateTimer = setInterval(() => {
    if (!chart) return
    chart.setOption({ globe: { viewControl: { autoRotate: true } } })
  }, 100)
}
function stopAutoRotate() {
  if (autoRotateTimer) {
    clearInterval(autoRotateTimer)
    autoRotateTimer = null
  }
}

onMounted(init)
onBeforeUnmount(() => {
  stopAutoRotate()
  if (chart) { chart.dispose(); chart = null }
})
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
