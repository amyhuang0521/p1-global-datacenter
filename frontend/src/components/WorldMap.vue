<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'
import { enName } from '../countryMap'

const emit = defineEmits(['country-click'])

const el = ref(null)
let chart = null
let countryData = []   // [{code, count}]

async function init() {
  if (chart) return
  chart = echarts.init(el.value)
  window.__p1_world_chart__ = chart

  // 世界地图
  if (window.__P1_GEOJSON__) {
    echarts.registerMap('world', window.__P1_GEOJSON__)
  } else {
    const res = await fetch('/data/world.geojson')
    echarts.registerMap('world', await res.json())
  }

  // 聚合国家数据中心数量
  const allCenters = window.__P1_CENTERS__ || []
  const map = new Map()
  for (const c of allCenters) {
    if (!c.country_code) continue
    map.set(c.country_code, (map.get(c.country_code) || 0) + 1)
  }
  countryData = Array.from(map.entries()).map(([code, count]) => ({ code, count }))

  const maxCount = Math.max(...countryData.map(c => c.count), 1)
  const mapData = countryData.map(c => ({
    name: enName(c.code),
    value: c.count,
    code: c.code,
  }))

  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(10,20,40,.92)',
      borderColor: 'rgba(120,160,255,.4)',
      textStyle: { color: '#dbe6ff', fontSize: 12 },
      formatter: (params) => {
        const c = countryData.find(x => enName(x.code) === params.name)
        if (!c) return ''
        return `<b style="font-size:14px">${c.code === 'CN' ? '中国' : c.code}</b><br/>` +
          `数据中心：<b style="color:#6ea8ff">${c.count}</b> 个<br/>` +
          `<span style="color:#7d8fb0">点击进入该国 →</span>`
      },
    },
    geo: {
      map: 'world',
      roam: true,
      zoom: 1.1,
      center: [0, 20],
      scaleLimit: { min: 0.5, max: 30 },
      label: { show: false },
      itemStyle: {
        areaColor: 'rgba(28,42,66,0.55)',
        borderColor: '#5b7ab8',
        borderWidth: 0.5,
      },
      emphasis: {
        label: { show: true, color: '#fff', fontSize: 11, fontWeight: 'bold' },
        itemStyle: { areaColor: '#4d8dff', shadowBlur: 8, shadowColor: 'rgba(77,141,255,.4)' },
      },
      // 国家色块（数量深浅）
      regions: mapData.map(d => ({
        name: d.name,
        itemStyle: {
          areaColor: (() => {
            const r = d.value / maxCount
            return `rgba(${Math.round(20 + r * 70)},${Math.round(40 + r * 105)},${Math.round(85 + r * 175)},0.88)`
          })(),
        },
      })),
    },
    series: [
      {
        type: 'map',
        map: 'world',
        geoIndex: 0,
        silent: true,
        data: mapData,
        itemStyle: { borderWidth: 0.3, borderColor: '#1a2a4a' },
      },
    ],
  })

  // 国家点击跳转：用 geo 区域的 click（map 系列 silent 后，geo 本身可点）
  chart.on('click', (params) => {
    const c = countryData.find(x => enName(x.code) === params.name)
    if (c) emit('country-click', c)
  })
}

onMounted(init)
onBeforeUnmount(() => { if (chart) { chart.dispose(); chart = null } })
</script>

<template>
  <div ref="el" class="world-map" />
</template>

<style scoped>
.world-map {
  width: 100%;
  height: 100%;
  position: absolute;
  inset: 0;
}
</style>
