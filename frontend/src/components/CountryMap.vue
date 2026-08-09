<script setup>
import { ref, onMounted, onBeforeUnmount, watch, computed } from 'vue'
import * as echarts from 'echarts'
import { getCountryInfo } from '../countryInfo'

const props = defineProps({
  code: { type: String, required: true },
  centers: { type: Array, default: () => [] },   // 该国数据中心（含 id/region/jlon/jlat）
})
const emit = defineEmits(['center-click', 'back'])

const el = ref(null)

// chart 与 pts 用 ref 保存，供 document 级 click handler 读取最新状态
const chartRef = ref(null)
const ptsRef = ref([])
let admin1 = null

// 区域色阶：max_year 越新 → 越深蓝
function regionColor(maxYear) {
  if (maxYear == null) return 'rgba(28,42,66,0.55)'
  if (maxYear <= 2012) return 'rgba(120,180,255,0.55)'
  if (maxYear <= 2016) return 'rgba(88,150,235,0.6)'
  if (maxYear <= 2020) return 'rgba(52,116,205,0.68)'
  if (maxYear <= 2023) return 'rgba(30,84,165,0.78)'
  return 'rgba(12,56,120,0.9)'
}

// 点颜色（数据中心本身按年份深浅区分）
function yearColor(y) {
  if (y == null) return '#9ab4d8'
  if (y <= 2012) return '#BBD6F2'
  if (y <= 2016) return '#8FB8E6'
  if (y <= 2020) return '#5B8FD4'
  if (y <= 2023) return '#2E66BC'
  return '#0D3B80'
}

function typeSize(t) {
  if (!t) return 12
  if (t.includes('AI') || t.includes('智算')) return 20
  if (t.includes('超算')) return 17
  if (t.includes('云') || t.includes('IDC')) return 14
  return 11
}

const info = computed(() => getCountryInfo(props.code))

function init() {
  if (!el.value || !window.__P1_ADMIN1__) return
  admin1 = window.__P1_ADMIN1__[props.code]
  if (!admin1 || !admin1.regions || !admin1.regions.length) return

  // 创建 chart（首次）
  if (!chartRef.value) {
    chartRef.value = echarts.init(el.value)
    window.__p1_chart__ = chartRef.value
  }
  const chart = chartRef.value

  // 数据中心点
  const pts = props.centers.map(c => ({
    name: c.name,
    value: [c.jlon ?? c.lon, c.jlat ?? c.lat, typeSize(c.operator_type)],
    dcId: c.id,
    year: c.year,
    operatorType: c.operator_type,
    city: c.city,
  }))
  ptsRef.value = pts

  // 居中 + zoom
  const [cx, cy] = admin1.center || [0, 0]
  const [x0, y0, x1, y1] = admin1.bounds || [cx - 5, cy - 5, cx + 5, cy + 5]
  const span = Math.max(x1 - x0, (y1 - y0) * 1.4)
  let zoom = 1.1
  if (span > 60) zoom = 0.85
  else if (span > 30) zoom = 1.05
  else if (span > 15) zoom = 1.5
  else if (span > 8) zoom = 2.2
  else if (span > 4) zoom = 3.2
  else if (span > 2) zoom = 4.5
  else zoom = 6

  // 行政区域色块（geo.regions，不创建可交互 zrender 元素）
  const regionsConfig = admin1.regions.map(r => ({
    name: r.name,
    itemStyle: { areaColor: regionColor(r.max_year) },
  }))

  // 注册单国地图
  const mapName = 'admin1_' + props.code
  const fc = {
    type: 'FeatureCollection',
    features: admin1.regions.map(r => ({
      type: 'Feature',
      properties: { name: r.name },
      geometry: { type: r.type, coordinates: r.coordinates },
    })),
  }
  try { echarts.registerMap(mapName, fc) } catch (e) { /* 忽略 */ }

  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(10,20,40,.92)',
      borderColor: 'rgba(120,160,255,.4)',
      textStyle: { color: '#dbe6ff', fontSize: 12 },
      formatter: (params) => {
        if (params.seriesType === 'scatter' && params.data) {
          const d = params.data
          return `<b style="font-size:13px">${d.name}</b><br/>` +
            `地区：${d.city || ''}<br/>` +
            `年份：${d.year ?? '待核实'}<br/>` +
            `类型：${d.operatorType}<br/>` +
            `<span style="color:#7d8fb0">点击查看详情 ↓</span>`
        }
        if (params.name) {
          const r = admin1.regions.find(x => x.name === params.name)
          if (r) {
            return `<b style="font-size:13px">${r.name}</b><br/>` +
              `数据中心：<b style="color:#6ea8ff">${r.count}</b> 个<br/>` +
              `最新启用：${r.max_year ?? '—'}`
          }
        }
        return ''
      },
    },
    geo: {
      map: mapName,
      roam: true,
      zoom,
      center: [cx, cy],
      scaleLimit: { min: 0.5, max: 30 },
      label: { show: false },
      itemStyle: { areaColor: 'rgba(28,42,66,0.55)', borderColor: '#5b7ab8', borderWidth: 0.7 },
      emphasis: {
        label: { show: true, color: '#fff', fontSize: 11, fontWeight: 'bold' },
        itemStyle: { areaColor: '#4d8dff', shadowBlur: 8, shadowColor: 'rgba(77,141,255,.4)' },
      },
      regions: regionsConfig,
    },
    series: [{
      type: 'scatter',
      coordinateSystem: 'geo',
      data: pts,
      symbolSize: (val) => val[2],
      itemStyle: {
        color: (params) => yearColor(params.data.year),
        opacity: 1,
        borderColor: '#ffffff',
        borderWidth: 1.6,
        shadowBlur: 8,
        shadowColor: 'rgba(0,0,0,.4)',
      },
      emphasis: {
        scale: 1.8,
        itemStyle: { borderColor: '#ffd700', borderWidth: 2.5, shadowBlur: 12, shadowColor: 'rgba(255,215,0,.6)' },
      },
      z: 100,
      cursor: 'pointer',
    }],
  })
}

// ★ 唯一的 click 处理：document 级监听（组件挂载时绑定一次，通过 ref 读取最新状态）
function onDocClick(e) {
  const chart = chartRef.value
  const pts = ptsRef.value
  const root = el.value
  if (!chart || !pts.length || !root) return
  // 判断点击是否来自当前地图区域
  let target = e.target
  let inMap = false
  while (target && target !== document) {
    if (target === root) { inMap = true; break }
    target = target.parentElement
  }
  if (!inMap) return
  // 找 canvas
  let canvas = e.target
  while (canvas && canvas.tagName !== 'CANVAS' && canvas !== root) canvas = canvas.parentElement
  if (!canvas || canvas === root) return
  const rect = canvas.getBoundingClientRect()
  const x = e.clientX - rect.left
  const y = e.clientY - rect.top
  // 找最近的 scatter 点
  let closest = null, minPxD = Infinity
  for (let i = 0; i < pts.length; i++) {
    const p = pts[i]
    if (p.dcId == null) continue
    let px, py
    try {
      const ret = chart.convertToPixel('geo', [p.value[0], p.value[1]])
      px = ret[0]; py = ret[1]
    } catch (err) { continue }
    const pxD = (px - x) ** 2 + (py - y) ** 2
    if (pxD < minPxD) { minPxD = pxD; closest = p }
  }
  if (closest && minPxD < 30 * 30) {
    emit('center-click', closest.dcId)
  }
}

onMounted(() => {
  document.addEventListener('click', onDocClick)
  init()
})
onBeforeUnmount(() => {
  document.removeEventListener('click', onDocClick)
  if (chartRef.value) { chartRef.value.dispose(); chartRef.value = null }
})

watch(() => [props.code, props.centers], init, { deep: true })
</script>

<template>
  <div class="country-wrap">
    <div class="country-header">
      <button class="back-btn" @click="emit('back')">← 返回世界地图</button>
      <div class="country-title">
        <h2>{{ info.name_zh }}</h2>
        <span class="count">{{ centers.length }} 个数据中心</span>
      </div>
    </div>

    <div class="info-bar">
      <p class="summary">{{ info.summary }}</p>
      <div v-if="info.tags.length" class="tags">
        <span v-for="t in info.tags" :key="t" class="tag">{{ t }}</span>
      </div>
    </div>

    <div class="map-area" ref="el"></div>

    <div v-if="info.highlights.length" class="highlights">
      <h3>关键事实</h3>
      <ul>
        <li v-for="(h, i) in info.highlights" :key="i">{{ h }}</li>
      </ul>
    </div>
  </div>
</template>

<style scoped>
.country-wrap {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  background: radial-gradient(ellipse at center, #0a1226 0%, #05070f 70%);
}
.country-header {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 12px 20px;
  background: rgba(8, 14, 30, 0.7);
  border-bottom: 1px solid rgba(90, 130, 255, 0.12);
  flex-shrink: 0;
}
.back-btn {
  background: rgba(110, 168, 255, 0.1);
  border: 1px solid rgba(110, 168, 255, 0.3);
  color: #a8c4ff;
  padding: 6px 14px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12.5px;
  transition: all 0.15s;
}
.back-btn:hover { background: rgba(110, 168, 255, 0.2); }
.country-title { display: flex; align-items: baseline; gap: 10px; flex: 1; }
.country-title h2 { font-size: 18px; color: #fff; margin: 0; }
.count { font-size: 12px; color: #6ea8ff; }

.info-bar {
  padding: 10px 20px;
  background: rgba(110, 168, 255, 0.04);
  border-bottom: 1px solid rgba(90, 130, 255, 0.08);
  flex-shrink: 0;
}
.summary {
  font-size: 12.5px;
  color: #b8c4d8;
  line-height: 1.6;
  margin: 0 0 6px;
}
.tags { display: flex; flex-wrap: wrap; gap: 5px; }
.tag {
  font-size: 10.5px;
  padding: 2px 8px;
  background: rgba(110, 168, 255, 0.12);
  border: 1px solid rgba(110, 168, 255, 0.25);
  color: #a8c4ff;
  border-radius: 10px;
}

.map-area {
  flex: 1;
  position: relative;
  min-height: 0;
}

.highlights {
  background: rgba(8, 14, 30, 0.85);
  border-top: 1px solid rgba(90, 130, 255, 0.12);
  padding: 12px 20px;
  max-height: 30%;
  overflow-y: auto;
  flex-shrink: 0;
}
.highlights h3 {
  font-size: 13px;
  color: #6ea8ff;
  margin: 0 0 8px;
  font-weight: 600;
}
.highlights ul {
  margin: 0;
  padding-left: 18px;
  list-style: disc;
}
.highlights li {
  font-size: 12px;
  color: #b8c4d8;
  line-height: 1.7;
  margin-bottom: 3px;
}
</style>
