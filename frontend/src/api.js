// API 封装：统一请求后端
const BASE = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000'

async function get(path) {
  const res = await fetch(BASE + path)
  if (!res.ok) throw new Error(`${path} -> ${res.status}`)
  return res.json()
}

export const api = {
  /** 国家列表（地球聚合） */
  countries: () => get('/api/countries'),
  /** 某国数据中心列表 */
  centers: (code) => get(`/api/centers?country=${code}`),
  /** 单个数据中心详情 */
  center: (id) => get(`/api/centers/${id}`),
  /** 国家统计（年份/类型分布 + 列表） */
  countryStats: (code) => get(`/api/countries/${code}/stats`),
  health: () => get('/api/health'),
}
