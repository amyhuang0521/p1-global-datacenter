// 国家代码 -> 世界地图英文名 + 中文名
// 世界地图数据源：echarts 官方 world.json（英文名）
export const COUNTRY_MAP = {
  CN: { en: 'China', zh: '中国' },
  US: { en: 'United States', zh: '美国' },
  IN: { en: 'India', zh: '印度' },
  GB: { en: 'United Kingdom', zh: '英国' },
  AU: { en: 'Australia', zh: '澳大利亚' },
  CA: { en: 'Canada', zh: '加拿大' },
  JP: { en: 'Japan', zh: '日本' },
  DE: { en: 'Germany', zh: '德国' },
  FR: { en: 'France', zh: '法国' },
  NL: { en: 'Netherlands', zh: '荷兰' },
  KR: { en: 'Korea', zh: '韩国' },
  SG: { en: 'Singapore', zh: '新加坡' },
  IE: { en: 'Ireland', zh: '爱尔兰' },
  SE: { en: 'Sweden', zh: '瑞典' },
  RU: { en: 'Russia', zh: '俄罗斯' },
  PL: { en: 'Poland', zh: '波兰' },
  CH: { en: 'Switzerland', zh: '瑞士' },
  IT: { en: 'Italy', zh: '意大利' },
  ES: { en: 'Spain', zh: '西班牙' },
  ID: { en: 'Indonesia', zh: '印度尼西亚' },
  MY: { en: 'Malaysia', zh: '马来西亚' },
  FI: { en: 'Finland', zh: '芬兰' },
  AT: { en: 'Austria', zh: '奥地利' },
  TH: { en: 'Thailand', zh: '泰国' },
}

export function enName(code) {
  return COUNTRY_MAP[code]?.en || code
}
export function zhName(code) {
  return COUNTRY_MAP[code]?.zh || code
}
