#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成《中国数据中心热力图》v5 —— 统一坐标系版
修复：
  - 地图和散点分裂成两张图（map系列 + geo坐标系，两套独立坐标）
  - 缩放平移不同步（点不跟着地图动）
方案：只用 geo 组件（统一坐标系），省份着色用 regions 配置，散点挂 geo 坐标系
"""
import json, os
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_SRC = os.path.join(BASE, "data", "china_map.geojson")
PTS_SRC = os.path.join(BASE, "data", "china_dc_points.json")
ECHARTS_SRC = os.path.join(BASE, "data", "lib", "echarts.min.js")
OUT = os.path.join(BASE, "交付物", "中国数据中心热力图.html")

import base64
with open(ECHARTS_SRC, "rb") as f:
    ECHARTS_B64 = base64.b64encode(f.read()).decode("ascii")

# ========== 1. 加载并简化 GeoJSON ==========
with open(MAP_SRC, encoding="utf-8") as f:
    geojson = json.load(f)

for feat in geojson["features"]:
    if not feat["properties"].get("name"):
        feat["properties"]["name"] = "南海诸岛"

from shapely.geometry import shape, mapping
from shapely.geometry import LineString

simplified_features = []
for feat in geojson["features"]:
    g = shape(feat["geometry"]).buffer(0)
    if g.is_empty: continue
    if g.geom_type == "Polygon":
        exterior = list(LineString(g.exterior.coords).simplify(0.02, preserve_topology=True).coords)
        interiors = [list(LineString(i.coords).simplify(0.02, preserve_topology=True).coords) for i in g.interiors]
        new_g = type(g)(exterior, interiors)
    elif g.geom_type == "MultiPolygon":
        polys = []
        for p in g.geoms:
            ext = list(LineString(p.exterior.coords).simplify(0.02, preserve_topology=True).coords)
            ints = [list(LineString(i.coords).simplify(0.02, preserve_topology=True).coords) for i in p.interiors]
            polys.append(type(p)(ext, ints))
        new_g = type(g)(polys)
    else:
        new_g = g
    simplified_features.append({"type":"Feature","properties":feat["properties"],"geometry":mapping(new_g)})

simple_geojson = {"type": "FeatureCollection", "features": simplified_features}
geo_js = json.dumps(simple_geojson, ensure_ascii=False)
print(f"GeoJSON: {len(geo_js)//1024} KB, {len(simplified_features)} features")

# ========== 2. 数据点 ==========
with open(PTS_SRC, encoding="utf-8") as f:
    points = json.load(f)

def year_color(y):
    if y <= 2014: return "#C5D9F1"
    if y <= 2016: return "#99BBE6"
    if y <= 2019: return "#6B9BD6"
    if y <= 2021: return "#3D7BC6"
    if y <= 2023: return "#1F5B6"
    return "#0D3B80"

def symbol_size(features):
    if any("AI" in t or "智算" in t for t in features): return 16
    if any("超算" in t for t in features): return 14
    if any("云" in t or "通算" in t for t in features): return 11
    return 9

seen = {}
data_pts = []
for p in points:
    key = (round(p["lon"], 1), round(p["lat"], 1))
    j = seen.get(key, 0); seen[key] = j + 1
    dx = (j % 3 - 1) * 0.12; dy = ((j // 3) % 3 - 1) * 0.12
    data_pts.append({
        "name": p["name"],
        "value": [round(p["lon"] + dx, 3), round(p["lat"] + dy, 3)],
        "year": p["year"], "city": p["city"],
        "operator": p["operator"], "operator_type": p["operator_type"],
        "scale": p["scale"], "features": p["features"],
        "source": p["source"],
        "itemStyle": {"color": year_color(p["year"])},
        "symbolSize": symbol_size(p["features"]),
    })

# ========== 3. 省份统计 & regions 配置 ==========
province_map = {
    "山西阳泉":"山西省","天津滨海新区":"天津市","广东深圳":"广东省",
    "山东济南":"山东省","广东广州":"广东省","湖南长沙":"湖南省",
    "江苏无锡":"江苏省","江苏昆山":"江苏省","河南郑州":"河南省",
    "四川成都":"四川省","山西太原":"山西省","浙江桐乡乌镇":"浙江省",
    "陕西西安":"陕西省","海南文昌":"海南省","重庆":"重庆市",
    "重庆两江新区":"重庆市","贵州贵安新区":"贵州省",
    "内蒙古乌兰察布":"内蒙古自治区","河北张家口张北":"河北省",
    "内蒙古呼和浩特":"内蒙古自治区","宁夏中卫":"宁夏回族自治区",
    "河北张家口怀来":"河北省","江苏扬州仪征":"江苏省",
    "广东河源":"广东省","广东清远":"广东省","河北保定徐水":"河北省",
    "山西大同灵丘":"山西省","山西大同广灵":"山西省",
    "广东韶关":"广东省","安徽芜湖":"安徽省","甘肃庆阳":"甘肃省",
    "浙江嘉善":"浙江省","河北廊坊":"河北省",
}
prov_counts = Counter()
prov_points = {}
for i, p in enumerate(points):
    prov = province_map.get(p["city"], p["city"])
    prov_counts[prov] += 1
    prov_points.setdefault(prov, []).append(i)

PROV_NAME_MAP = {
    "北京市":"北京","天津市":"天津","河北省":"河北省","山西省":"山西省",
    "内蒙古自治区":"内蒙古自治区","辽宁省":"辽宁省","吉林省":"吉林省",
    "黑龙江省":"黑龙江省","上海市":"上海","江苏省":"江苏省","浙江省":"浙江省",
    "安徽省":"安徽省","福建省":"福建省","江西省":"江西省","山东省":"山东省",
    "河南省":"河南省","湖北省":"湖北省","湖南省":"湖南省","广东省":"广东省",
    "广西壮族自治区":"广西壮族自治区","海南省":"海南省","重庆市":"重庆",
    "四川省":"四川省","贵州省":"贵州省","云南省":"云南省","西藏自治区":"西藏自治区",
    "陕西省":"陕西省","甘肃省":"甘肃省","青海省":"青海省","宁夏回族自治区":"宁夏回族自治区",
    "新疆维吾尔自治区":"新疆维吾尔自治区","台湾省":"台湾省","香港特别行政区":"中国香港",
    "澳门特别行政区":"中国澳门",
}

max_count = max(prov_counts.values()) if prov_counts else 1

# 构建 geo.regions 配置（省份着色 + 悬停 tooltip 数据）
regions_config = []
for feat in simple_geojson["features"]:
    name = feat["properties"].get("name", "")
    if not name or name == "南海诸岛":
        regions_config.append({"name": name or "南海诸岛", "itemStyle": {"areaColor": "#eef5fa"}})
        continue
    # 找该省的数据中心数量
    count = 0
    for prov_name, c in prov_counts.items():
        if PROV_NAME_MAP.get(prov_name, prov_name) == name:
            count = c; break
    ratio = count / max_count
    r = int(232 - ratio * 210)
    g_val = int(240 - ratio * 175)
    b = int(250 - ratio * 130)
    color = f"rgb({r},{g_val},{b})" if count > 0 else "#eef2f7"
    regions_config.append({
        "name": name,
        "value": count,
        "itemStyle": {"areaColor": color},
    })

# 构建省份→数据点索引映射（用于 tooltip）
prov_points_out = {}
for prov, indices in prov_points.items():
    geo_name = PROV_NAME_MAP.get(prov, prov)
    prov_points_out[geo_name] = indices

pts_js = json.dumps(data_pts, ensure_ascii=False)
regions_js = json.dumps(regions_config, ensure_ascii=False)

# ========== 4. 生成 HTML（统一 geo 坐标系）==========
html = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>中国数据中心热力图 · 全球大数据中心分布</title>
<script id="echarts-b64" type="text/plain">__ECHARTS_B64__</script>
<script>
(function(){
  var b64 = document.getElementById('echarts-b64').textContent;
  var bin = atob(b64);
  var bytes = new Uint8Array(bin.length);
  for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  var code = new TextDecoder('utf-8').decode(bytes);
  (0, eval)(code);
})();
</script>
<style>
  *{margin:0;padding:0;box-sizing:border-box}
  html,body{height:100%;font-family:"PingFang SC","Microsoft YaHei","Helvetica Neue",sans-serif;background:#f0f2f5;overflow:hidden}
  .app{display:flex;height:100vh;width:100vw}
  .map-wrap{flex:1;position:relative;min-width:0}
  #chart{width:100%;height:100%}

  /* 右侧详情面板 */
  .panel{width:380px;background:#fff;border-left:1px solid #e0e4ec;display:flex;flex-direction:column;
    box-shadow:-2px 0 12px rgba(0,20,60,.06);z-index:10;transition:transform .3s ease}
  .panel.hidden{transform:translateX(100%);position:absolute;right:0;top:0;bottom:0}
  .panel-header{padding:18px 20px 14px;border-bottom:1px solid #eef1f6;display:flex;align-items:center;justify-content:space-between}
  .panel-title{font-size:16px;font-weight:700;color:#1a2332}
  .panel-close{cursor:pointer;font-size:22px;color:#b0bcc8;line-height:1;
    background:none;border:none;padding:0 4px;border-radius:4px;transition:color .15s}
  .panel-close:hover{color:#e74c3c}
  .panel-body{flex:1;overflow-y:auto;padding:16px 20px}

  /* 详情卡片 */
  .dc-name{font-size:18px;font-weight:700;color:#1a2332;margin-bottom:12px;line-height:1.3}
  .dc-meta{display:grid;grid-template-columns:auto 1fr;gap:6px 12px;font-size:13px;margin-bottom:14px}
  .dc-label{color:#6b7a8f}
  .dc-value{color:#2c3e50;font-weight:500}
  .dc-tags{display:flex;flex-wrap:wrap;gap:5px;margin-bottom:14px}
  .tag{display:inline-block;padding:3px 10px;border-radius:12px;font-size:11px;font-weight:600;
    background:#eaf0fb;color:#2a5298}
  .tag.ai{background:#fef3e8;color:#c45c00}
  .tag.super{background:#f0e8fa;color:#6b21a8}
  .tag.storage{background:#e8faf0;color:#1a7a37}
  .dc-scale{font-size:13px;color:#3d5a80;line-height:1.6;background:#f7f9fc;border-radius:8px;padding:10px 12px;margin-bottom:12px}
  .dc-source{font-size:11px;color:#9aa8b8;border-top:1px solid #eef1f6;padding-top:10px}

  .panel-placeholder{display:flex;flex-direction:column;align-items:center;justify-content:center;
    height:100%;color:#b0bcc8;text-align:center;padding:30px}
  .placeholder-icon{font-size:48px;margin-bottom:12px;opacity:.4}
  .placeholder-text{font-size:14px;line-height:1.6}

  /* 左下角图例 */
  .legend{position:absolute;left:16px;bottom:16px;background:rgba(255,255,255,.96);
    border-radius:10px;padding:14px 18px;box-shadow:0 2px 16px rgba(20,40,80,.08);
    font-size:12px;color:#3d4f5f;z-index:5;max-width:320px}
  .legend h3{font-size:13px;font-weight:700;margin-bottom:8px;color:#1a2332}
  .legend-row{display:flex;align-items:center;margin:4px 0}
  .sw{display:inline-block;width:14px;height:14px;border-radius:3px;margin-right:8px;vertical-align:-2px}
  .sw-dot{border-radius:50%;width:10px;height:10px}
  .bar-wrap{margin-top:6px}
  .bar-labels{display:flex;justify-content:space-between;font-size:10px;color:#8899aa;margin-top:2px}
  .grad-bar{height:8px;border-radius:4px;background:linear-gradient(90deg,#C5D9F1,#99BBE6,#6B9BD6,#3D7BC6,#1F5B6,#0D3B80)}
  .note{margin-top:8px;font-size:11px;color:#99aabb;line-height:1.5}

  /* 标题 */
  .main-title{position:absolute;left:50%;top:14px;transform:translateX(-50%);
    text-align:center;z-index:5;pointer-events:none}
  .main-title h1{font-size:20px;font-weight:700;color:#1a2332;letter-spacing:1px}
  .main-title p{font-size:12px;color:#8899aa;margin-top:2px}
</style>
</head>
<body>
<div class="app">
  <div class="map-wrap">
    <div class="main-title">
      <h1>中国大数据中心分布热力图</h1>
      <p>点击数据点查看详情 · 颜色越深启用年份越新 · 省份色深=数据中心越多</p>
    </div>
    <div id="chart"></div>
    <div class="legend">
      <h3>图例说明</h3>
      <div class="bar-wrap"><div class="grad-bar"></div></div>
      <div class="bar-labels"><span>2014 更早</span><span>2016</span><span>2019</span><span>2021</span><span>2023</span><span>2025 最新</span></div>
      <div class="legend-row"><span class="sw sw-dot" style="background:#0D3B80;width:14px;height:14px"></span> AI智算 / 超算（大圆点）</div>
      <div class="legend-row"><span class="sw sw-dot" style="background:#6B9BD6;width:10px;height:10px"></span> 通用云 / 存储（小圆点）</div>
      <div class="legend-row"><span class="sw" style="background:#d0dae8"></span> 省份底色深浅 = 该省数据中心数量</div>
      <div class="note">悬停省份显示统计 · 点击圆点打开右侧详情卡片<br/>数据来源：国家发改委、工信部、各省政府官网、企业公开信息</div>
    </div>
  </div>

  <!-- 右侧详情面板 -->
  <div class="panel hidden" id="detailPanel">
    <div class="panel-header">
      <span class="panel-title">数据中心详情</span>
      <button class="panel-close" id="panelClose" title="关闭">&times;</button>
    </div>
    <div class="panel-body" id="panelBody">
      <div class="panel-placeholder">
        <div class="placeholder-icon">📍</div>
        <div class="placeholder-text">点击地图上的<br/><strong>数据点圆点</strong><br/>查看详细信息</div>
      </div>
    </div>
  </div>
</div>

<script>
// ====== 数据 ======
var GEO_DATA = __GEO__;
var DATA_POINTS = __PTS__;
var REGIONS_CONFIG = __REGIONS__;
var PROV_POINT_LIST = __PROVPOINTS__;

// ====== 注册地图 ======
echarts.registerMap('china', GEO_DATA);

// ====== DOM ======
var panel = document.getElementById('detailPanel');
var panelBody = document.getElementById('panelBody');
var panelClose = document.getElementById('panelClose');

function showPanel(html) { panelBody.innerHTML = html; panel.classList.remove('hidden'); }
function hidePanel() { panel.classList.add('hidden'); }
panelClose.addEventListener('click', hidePanel);

// ====== 省份颜色函数 ======
function provColor(count) {
  var max = Math.max.apply(null, REGIONS_CONFIG.map(function(d){return d.value||0;}));
  if(max===0) max=1;
  var ratio = count / max;
  var r = Math.round(232 - ratio*210), g = Math.round(240 - ratio*175), b = Math.round(250 - ratio*130);
  return 'rgb('+r+','+g+','+b+')';
}

// ====== 统一 geo 坐标系配置 ======
var chart = echarts.init(document.getElementById('chart'));

chart.setOption({
  backgroundColor: '#f0f2f5',

  // ★ 唯一的地图组件 —— 所有图层共享此坐标系
  geo: {
    map: 'china',
    roam: true,           // 允许缩放平移
    zoom: 1.15,
    scaleLimit: {min: 0.8, max: 15},
    label: {show: false},
    itemStyle: {
      areaColor: '#e8eef5',
      borderColor: '#c8d2e0',
      borderWidth: 0.8,
    },
    emphasis: {
      label: {show: true, color:'#1a2332', fontSize:13, fontWeight:'bold'},
      itemStyle: {areaColor: '#d0dae8'}
    },
    // ★ 省份着色通过 regions 配置（挂在 geo 上，不是独立 map 系列）
    regions: REGIONS_CONFIG.map(function(r){
      return {
        name: r.name,
        value: r.value || 0,
        itemStyle: {areaColor: r.itemStyle ? r.itemStyle.areaColor : '#eef2f7'}
      };
    }),
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(255,255,255,.97)',
      borderColor: '#d0dae8',
      textStyle: {color:'#1a2332', fontSize:12},
      formatter: function(params){
        var name = params.name;
        var count = params.value || 0;
        var list = PROV_POINT_LIST[name] || [];
        var lines = list.map(function(idx){
          var p = DATA_POINTS[idx];
          return '\u00b7 ' + p.name + ' (' + p.year + ')';
        });
        var h = '<div style="font-weight:700;font-size:14px;margin-bottom:6px">' + name +
          '<span style="color:#3D7BC6;font-weight:normal;margin-left:6px">(' + count + ' \u4e2a)</span></div>';
        if(lines.length > 0){
          h += '<div style="color:#55657a;line-height:1.9;font-size:12px">' + lines.slice(0,8).join('<br/>') + '</div>';
          if(lines.length > 8) h += '<div style="color:#99aabb;font-size:11px;margin-top:4px">\u2026 \u7b49 ' + lines.length + ' \u4e2a\u6570\u636e\u4e2d\u5fc3</div>';
        } else {
          h += '<div style="color:#99aabb;font-size:12px">\u6682\u65e0\u6536\u5f55\u7684\u6570\u636e\u4e2d\u5fc3</div>';
        }
        return h;
      }
    }
  },

  // ★ 散点系列 —— 挂在同一个 geo 坐标系上，缩放平移完全同步
  series: [{
    type: 'effectScatter',
    coordinateSystem: 'geo',     // 关键：使用 geo 坐标系
    data: DATA_POINTS.map(function(p){ return {name:p.name, value:[p.value[0],p.value[1],p.symbolSize], _raw:p}; }),
    symbolSize: function(val){ return val[2] || 10; },
    itemStyle: {
      color: function(params){ return params.data._raw.itemStyle.color; },
      opacity: 0.92,
      borderColor: '#ffffff',
      borderWidth: 1.5,
    },
    emphasis: {
      scale: 1.8,
      itemStyle: {
        borderColor: '#0b1c3d',
        borderWidth: 2.5,
        shadowBlur: 16,
        shadowColor: 'rgba(0,40,120,.45)'
      }
    },
    zlevel: 10,
    showEffectOn: 'render',
    rippleEffect: {brushType: 'stroke', scale: 2.5, period: 4},

    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(255,255,255,.97)',
      borderColor: '#c9d4e4',
      textStyle: {color:'#1a2332'},
      formatter: function(params){
        var d = params.data._raw;
        var tags = d.features.map(function(t){
          var cls='';
          if(t.indexOf('AI')>=0||t.indexOf('\u667a\u7b97')>=0) cls='ai';
          else if(t.indexOf('\u8d85\u7b97')>=0) cls='super';
          else if(t.indexOf('\u5b58\u50a8')>=0) cls='storage';
          return '<span class="tag '+cls+'">'+t+'</span>';
        }).join('');
        return '<div style="font-weight:700;font-size:14px;margin-bottom:6px">'+d.name+
          '</div><div style="color:#55657a;line-height:1.85;font-size:12px">'+
          '\ud83d\ccd0 \u5730\u533a\uff1a'+d.city+'<br/>\ud83d\udcc5 \u542f\u7528\u5e74\u4efd\uff1a'+d.year+
          '<br/>\ud83c\udfe8 \u8fd0\u8425\u65b9\uff1a'+d.operator+'<br/>\ud83c\udff7\ufe0f \u7c7b\u578b\uff1a'+d.operator_type+
          '<br/>\ud83d\udcca \u89c4\u6a21\uff1a'+(d.scale||'\u5f85\u6838\u5b9e')+'</div>'+
          (tags?'<div style="margin-top:8px">'+tags+'</div>':'')+
          '<div style="margin-top:8px;color:#9aa8b8;font-size:10px;border-top:1px dashed #e0e4ec;padding-top:6px">'+
          '\u70b9\u51fb\u5706\u70b9\u67e5\u770b\u5b8c\u6574\u8be6\u60c5 \u2192</div>';
      }
    }
  }]
});

// ★ 点击散点 → 右侧详情卡片
chart.on('click', 'series.effectScatter', function(params){
  var d = params.data._raw;
  var tags = d.features.map(function(t){
    var cls='';
    if(t.indexOf('AI')>=0||t.indexOf('\u667a\u7b97')>=0) cls='ai';
    else if(t.indexOf('\u8d85\u7b97')>=0) cls='super';
    else if(t.indexOf('\u5b58\u50a8')>=0) cls='storage';
    return '<span class="tag '+cls+'">'+t+'</span>';
  }).join('');

  var cardHtml =
    '<div class="dc-card">'+
      '<div class="dc-name">'+d.name+'</div>'+
      '<div class="dc-meta">'+
        '<span class="dc-label">\u6240\u5728\u5730\u533a</span><span class="dc-value">'+d.city+'</span>'+
        '<span class="dc-label">\u542f\u7528\u5e74\u4efd</span><span class="dc-value">'+d.year+' \u5e74</span>'+
        '<span class="dc-label">\u8fd0\u8425\u65b9</span><span class="dc-value">'+d.operator+'</span>'+
        '<span class="dc-label">\u8fd0\u8425\u65b9\u7c7b\u578b</span><span class="dc-value">'+d.operator_type+'</span>'+
      '</div>'+
      (tags?'<div class="dc-tags">'+tags+'</div>':'')+
      '<div class="dc-scale"><strong>\u89c4\u6a21\uff1a</strong>'+(d.scale||'\u5f85\u6838\u5b9e')+'</div>'+
      '<div class="dc-source">\ud83d\udcce \u6570\u636e\u6765\u6e90\uff1a'+d.source+'</div>'+
    '</div>';
  showPanel(cardHtml);
});

window.addEventListener('resize', function(){ chart.resize(); });
</script>
</body>
</html>'''

html = html.replace("__ECHARTS_B64__", ECHARTS_B64)
html = html.replace("__GEO__", geo_js)
html = html.replace("__PTS__", pts_js)
html = html.replace("__REGIONS__", regions_js)
html = html.replace("__PROVPOINTS__", json.dumps(prov_points_out, ensure_ascii=False))

with open(OUT, "w", encoding="utf-8") as f:
    f.write(html)

print(f"\n✅ 已写入: {OUT}")
print(f"   大小: {len(html)//1024} KB")
print(f"   数据点: {len(data_pts)}")
print(f"   省份区域: {len(regions_config)} 个")
print(f"   坐标系: 统一 geo（地图+散点同步缩放平移）")
