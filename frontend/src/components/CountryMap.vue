<script setup>
import { ref, onMounted, onBeforeUnmount, watch, computed } from 'vue'
import * as echarts from 'echarts'
import { enName, zhName } from '../countryMap'
import { getCountryInfo } from '../countryInfo'

const props = defineProps({
  code: { type: String, required: true },
  centers: { type: Array, default: () => [] },   // 该国数据中心（App.vue 过滤后传入）
})
const emit = defineEmits(['center-click', 'back'])

const el = ref(null)
let chart = null

// 年份色阶（与 GlobeMap 一致）
function yearColor(y) {
  if (y == null) return '#8fa8c8'
  if (y <= 2010) return '#C5D9F1'
  if (y <= 2014) return '#99BBE6'
  if (y <= 2018) return '#6B9BD6'
  if (y <= 2022) return '#3D7BC6'
  return '#123C7E'
}
function typeSize(t) {
  if (!t) return 8
  if (t.includes('AI') || t.includes('智算')) return 16
  if (t.includes('超算')) return 13
  if (t.includes('云') || t.includes('IDC')) return 10
  return 7
}

const info = computed(() => getCountryInfo(props.code))

function init() {
  if (chart) { chart.dispose(); chart = null }
  if (!el.value) return
  if (!window.__P1_GEOJSON__) return
  const code = props.code
  const en = enName(code)

  // 从世界地图 GeoJSON 提取该国 feature → 注册为单国地图
  const feature = window.__P1_GEOJSON__.features.find(f => f.properties.name === en)
  if (!feature) {
    console.warn('未找到该国地图数据:', en)
    return
  }
  const singleMap = { type: 'FeatureCollection', features: [feature] }
  const mapName = 'country_' + code
  try { echarts.registerMap(mapName, singleMap) } catch (e) { /* 已注册则忽略 */ }

  chart = echarts.init(el.value)

  // 该国数据中心点
  const pts = props.centers.map(c => ({
    name: c.name,
    value: [c.lon, c.lat, typeSize(c.operator_type)],
    dcId: c.id,
    year: c.year,
    operatorType: c.operator_type,
  }))

  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(10,20,40,.92)',
      borderColor: 'rgba(120,160,255,.4)',
      textStyle: { color: '#dbe6ff', fontSize: 12 },
      formatter: (params) => {
        if (params.seriesType !== 'scatter' || !params.data) return ''
        const d = params.data
        return `<b style="font-size:13px">${d.name}</b><br/>` +
          `年份：${d.year ?? '待核实'}<br/>` +
          `类型：${d.operatorType}<br/>` +
          `<span style="color:#7d8fb0">点击查看详情 ↓</span>`
      },
    },
    geo: {
      map: mapName,
      roam: true,
      zoom: 1.2,
      scaleLimit: { min: 0.8, max: 20 },
      label: { show: false },
      itemStyle: {
        areaColor: '#1a2a4a',
        borderColor: '#4d7ec8',
        borderWidth: 0.8,
      },
      emphasis: {
        label: { show: false },
        itemStyle: { areaColor: '#2a4a7a' },
      },
      regions: [{ name: feature.properties.name, itemStyle: { areaColor: '#1a2a4a' } }],
    },
    series: [
      {
        type: 'scatter',
        coordinateSystem: 'geo',
        data: pts,
        symbolSize: (val) => val[2],
        itemStyle: {
          color: (params) => yearColor(params.data.year),
          opacity: 0.95,
          borderColor: '#ffffff',
          borderWidth: 1,
        },
        emphasis: {
          scale: 1.6,
          itemStyle: { borderColor: '#fff', borderWidth: 2 },
        },
      },
    ],
  })
  chart.on('click', 'series.scatter', (params) => {
    if (params.data && params.data.dcId != null) {
      emit('center-click', params.data.dcId)
    }
  })
}

watch(() => [props.code, props.centers], init, { deep: true })
onMounted(init)
onBeforeUnmount(() => { if (chart) { chart.dispose(); chart = null } })
</script>

<template>
  <div class="country-wrap">
    <div class="country-header">
      <button class="back-btn" @click="emit('back')">← 返回地球</button>
      <div class="country-title">
        <h2>{{ info.name_zh }}</h2>
        <span class="count">{{ centers.length }} 个数据中心</span>
      </div>
    </div>

    <!-- 国家战略介绍（顶部条） -->
    <div class="info-bar">
      <p class="summary">{{ info.summary }}</p>
      <div v-if="info.tags.length" class="tags">
        <span v-for="t in info.tags" :key="t" class="tag">{{ t }}</span>
      </div>
    </div>

    <div class="map-area" ref="el"></div>

    <!-- 关键事实列表（页面底部） -->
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
