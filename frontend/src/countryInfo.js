// 每个国家/地区的数据中心整体现状与战略
// 数据基于已采集的 220+ 数据点 + 公开行业事实
// 字段：size（数量）/ landscape（结构）/ strategy（战略）

export const COUNTRY_INFO = {
  CN: {
    name_zh: '中国',
    summary: '中国数据中心建设进入"东数西算"国家战略引领的快速扩张期，2022 年 2 月 8 大国家算力枢纽与 10 大数据中心集群全部批复，正形成"东部实时算力 + 西部冷数据存储"的算力一体化布局。',
    highlights: [
      '工信部数据：截至 2025-06，全国在用算力中心标准机架 1085 万架，智能算力规模 788 EFLOPS',
      '14 家国家超级计算中心覆盖全国（科技部批复），2020 年起集体向"超算+AI"融合升级',
      '东数西算 10 大集群（贵安/和林格尔/庆阳/中卫/张家口/示范区/芜湖/韶关/天府/重庆）成为新基建主战场',
    ],
    tags: ['国家战略', '智算扩张', '绿色能源', '14 国家超算', '8 大枢纽'],
  },
  US: {
    name_zh: '美国',
    summary: '全球最大数据中心市场，集中于弗吉尼亚/俄勒冈/德州/爱荷华等电力便宜、气候宜人的地区。AI 算力爆发（xAI Colossus、Stargate、Crusoe、CoreWeave）正在重塑格局，2025 年新增算力规模远超历史。',
    highlights: [
      'AWS 弗吉尼亚北部（us-east-1）是全球最大云区域，达吉瓦级容量',
      'xAI Colossus（孟菲斯）2024-09 上线，2025 年中扩至约 23 万 GPU，规划总功率 2 GW',
      'Oracle + OpenAI Stargate 阿比林园区规划约 1.8 GW（约 70 万 GPU），2025 年开始投运',
      'Meta、Google、Microsoft 各自在 4-6 个州自建大规模数据中心园区',
    ],
    tags: ['全球最大', 'AI 爆发', '超大规模', '云区域密集'],
  },
  IN: {
    name_zh: '印度',
    summary: '印度数据中心市场正以全球最快速度扩张，本土巨头 Reliance Jio、Yotta、CtrlS、AdaniConneX、Nxtra 主导，叠加 AWS/Azure/Google 三大云密集落地，孟买/海得拉巴/金奈形成"南三角"格局。',
    highlights: [
      'AWS 孟买（2016）+ 海得拉巴（2023）双区域，Azure 4 区域（含 2026 海得拉巴）',
      'Yotta NM1（2020）是印度首个 Tier IV 数据中心，52 MW/首批 9000 机架',
      'CtrlS 海得拉巴（2008）是印度首个 Rated-4 数据中心',
      'Nxtra（Airtel 子公司）已建 12 大型 DC + 120+ 边缘节点',
      'AdaniConneX 海得拉巴规划 600 MW（在印度规模前列）',
    ],
    tags: ['南三角', '本土巨头崛起', 'Tier IV', 'AI Ready'],
  },
  GB: {
    name_zh: '英国',
    summary: '英国数据中心高度集中在伦敦西走廊（Slough/Reading/Hayes 等），是欧洲金融科技与云互联核心。Equinix、Digital Realty、Iron Mountain、Virtus 等第三方 IDC 集中，AWS/Azure/Google 三大云区域均落地伦敦。',
    highlights: [
      'AWS 伦敦 eu-west-2（2016）+ Google 沃尔瑟姆克罗斯自建（2025 启用，10 亿美元投资）',
      'Equinix LD4/LD5（Slough）是伦敦西区最大互联枢纽',
      'Virtus Stockley Park 园区 165 MW（STT GDC 子公司）',
      'Ark Data Centres 服务英国 Crown Hosting JV（政府级）',
    ],
    tags: ['西伦敦走廊', '金融互联', 'AI Ready'],
  },
  AU: {
    name_zh: '澳大利亚',
    summary: '澳大利亚数据中心市场以悉尼、墨尔本两大枢纽为主，本土运营商 NEXTDC、AirTrunk、Macquarie、Equinix 主导。AirTrunk 2024 年被黑石收购，反映市场对超大规模 + 亚太节点的看好。',
    highlights: [
      'AWS 悉尼（2012）+ 墨尔本（2023）双区域，Azure 堪培拉（2018 面向政府）',
      'AirTrunk SYD1（130 MW）+ MEL1（185 MW）澳大利亚最大超大规模',
      'NEXTDC 上市运营商，悉尼 S1（2013）+ 墨尔本 M1（2012）+ 珀斯 P1',
      'Macquarie Intellicentre 面向政府云与主权云需求',
    ],
    tags: ['两大枢纽', '超大规模', '主权云'],
  },
  CA: {
    name_zh: '加拿大',
    summary: '加拿大数据中心以魁北克省的廉价清洁水电为核心优势，AWS、Azure、Google 都在蒙特利尔落地大区域，本地 AI 算力新贵（如 QScale）专攻高密度液冷 AI 集群。',
    highlights: [
      'AWS 加拿大中部（蒙特利尔，2016）+ Azure 加拿大中部（多伦多）+ 加拿大东部（魁北克城）',
      'Google Cloud 蒙特利尔（2017）+ 多伦多（2022）双区域',
      'OVHcloud Beauharnois（BHS）由废弃电解铝厂改造，100% 魁北克水电',
      'QScale（魁北克）专攻 AI 液冷高密度数据中心',
    ],
    tags: ['清洁水电', 'AI 集群', '液冷'],
  },
  JP: {
    name_zh: '日本',
    summary: '日本数据中心高度集中在东京/大阪两圈，AWS/Azure/Google 三大云区域均落地，本土电信 NTT、软银也在自建。东京是日本云与游戏市场核心，近年软银等加大 AI 算力投入。',
    highlights: [
      'AWS 东京 ap-northeast-1（2011，4 个可用区）+ 大阪 ap-northeast-3（2021）',
      'Azure 日本东部（东京，2014）+ Azure 日本西部（大阪）',
      'Google Cloud 东京（2016）+ 大阪（2018）',
      'NTT 全球东京、Equinix TY2（品川互联枢纽）',
    ],
    tags: ['东京大阪', '云 + 游戏', '电信主导'],
  },
  DE: {
    name_zh: '德国',
    summary: '法兰克福是欧洲大陆最大数据中心枢纽，DE-CIX 互联网交换中心驱动网络密度。AWS 法兰克福（2014）+ Google 哈瑙（2023 自建）+ Azure、OVH 集群共同构成欧洲核心算力节点。',
    highlights: [
      'AWS 法兰克福 eu-central-1（2014）是欧洲核心区域',
      'Google 哈瑙（2023-10 启用）是 Google 在德国首个自有数据中心',
      'Interxion / Digital Realty 法兰克福园区托管 DE-CIX（全球最大 IX 之一）',
      'Equinix FR2/FR5 + 大量金融级互联机房',
    ],
    tags: ['法兰克福', 'DE-CIX', '欧洲核心'],
  },
  FR: {
    name_zh: '法国',
    summary: '法国数据中心以巴黎为核心，AWS 巴黎（2017）+ 本土云 OVHcloud 格拉沃利讷园区（2012，欧洲最大本土云节点之一）。OVHcloud 以低成本、规模化的欧洲本土云服务著称。',
    highlights: [
      'AWS 巴黎 eu-west-3（2017）',
      'OVHcloud 格拉沃利讷（GRA1-4）是欧洲最大本土云园区之一',
      'Equinix / Interxion 巴黎多个 IBX 园区',
    ],
    tags: ['巴黎核心', 'OVH 本土', '低延迟'],
  },
  NL: {
    name_zh: '荷兰',
    summary: '荷兰以阿姆斯特丹互联枢纽 + 沿海风能驱动的 Eemshaven 绿色数据中心为核心。Google Eemshaven（2016，沿海风能 100% 可再生）、Azure West Europe、Equinix / Interxion 互联枢纽共同构成欧洲北方关键节点。',
    highlights: [
      'Google Eemshaven（2016）多次扩建，约 400 MW 容量',
      'Azure West Europe（阿姆斯特丹）是最繁忙欧洲区域之一',
      'Equinix + Interxion 阿姆斯特丹多个 IBX 园区（AMS-IX 接入）',
    ],
    tags: ['阿姆斯特丹', '沿海风能', 'AMS-IX'],
  },
  IE: {
    name_zh: '爱尔兰',
    summary: '都柏林是 AWS 欧洲最大区域（2007 启用，eu-west-1）+ Microsoft 都柏林（2009）+ Google 都柏林（Profile Park）+ Meta Clonee，是欧洲超大规模数据中心核心枢纽，得益于爱尔兰低税率与绿色电网。',
    highlights: [
      'AWS 都柏林 eu-west-1（2007-12，AWS 欧洲首个区域）',
      'Microsoft 都柏林 Grange Castle（2009，欧洲最早大型自建 DC 之一）',
      'Google 都柏林 Profile Park（2012 一期 + 2016 二期 + 2018 扩建）',
      'Meta Clonee（2016，Meta 欧洲最大园区）',
    ],
    tags: ['AWS 欧洲首站', '都柏林', '绿色电网'],
  },
  SE: {
    name_zh: '瑞典',
    summary: '瑞典以北极圈 Luleå（Meta）+ Microsoft Gävle + AWS 斯德哥尔摩为标志，是欧洲北部最绿色、最具规模的数据中心集群。北方气候与水电驱动极致 PUE。',
    highlights: [
      'Meta Luleå（2013，北极圈，室外空气冷却，欧洲最大之一）',
      'Microsoft Gävle Azure Sweden Central（2021）',
      'AWS 斯德哥尔摩 eu-north-1（2018-12，北欧首个 AWS 区域）',
      'EcoDataCenter Falun（碳中和 + 木结构建筑）',
    ],
    tags: ['北极圈', '绿色 PUE', '水电'],
  },
  RU: {
    name_zh: '俄罗斯',
    summary: '俄罗斯数据中心由本土巨头 Yandex、VK 主导，受国际云厂商退出影响，本土云加速自建。Yandex 萨索沃（2014，曾是俄罗斯最大 DC）持续扩张，并规划卡卢加 63 MW 巨型园区。',
    highlights: [
      'Yandex 萨索沃（2014，曾为俄罗斯最大 DC）',
      'Yandex 规划卡卢加（63 MW / 13 万 m² / 3800+ 机架）',
      'VK（原 Mail.ru）莫斯科数据中心',
    ],
    tags: ['本土云', '自建', 'Yandex 主导'],
  },
  PL: {
    name_zh: '波兰',
    summary: '波兰是中东欧云区域新兴枢纽，AWS 暂无区域但 Google 华沙（2021）+ Microsoft 华沙（Poland Central，2023）已落地。OVHcloud 华沙也提供节点。',
    highlights: [
      'Google Cloud 华沙 europe-central2（2021）',
      'Microsoft 华沙 Poland Central（2023）',
      'OVHcloud 华沙节点',
    ],
    tags: ['中东欧', 'Google + Azure'],
  },
  CH: {
    name_zh: '瑞士',
    summary: '瑞士是欧洲高端金融与数据主权枢纽，AWS 苏黎世（2022）+ Google Cloud 苏黎世（2018）以低延迟和高合规著称。',
    highlights: [
      'AWS 苏黎世 eu-central-2（2022-11）',
      'Google Cloud 苏黎世 europe-west6（2018）',
    ],
    tags: ['数据主权', '低延迟', '金融级'],
  },
  IT: {
    name_zh: '意大利',
    summary: 'AWS 米兰（2020）+ Microsoft 米兰 Azure Italy North（2021）+ Google Cloud 米兰共同构成南欧核心节点。',
    highlights: [
      'AWS 米兰 eu-south-1（2020-04）',
      'Microsoft 米兰 Azure Italy North（2021）',
    ],
    tags: ['南欧', 'AWS + Azure'],
  },
  ES: {
    name_zh: '西班牙',
    summary: 'AWS 西班牙（萨拉戈萨，2022）+ Microsoft 马德里 Spain Central（2024）双云区域，西班牙正成为欧洲西南算力新中心。',
    highlights: [
      'AWS 萨拉戈萨 eu-south-2（2022）',
      'Microsoft 马德里 Spain Central（2024-06）',
    ],
    tags: ['西南欧', '可再生能源'],
  },
  SG: {
    name_zh: '新加坡',
    summary: '新加坡是亚洲云与互联核心枢纽，AWS（2010）+ Azure + Google 三大云区域均落地。受 2022 年新规约束，新建数据中心必须 PUE < 1.3，Equinix SG6、Digital Realty 等持续扩建以支持 AI 推理。',
    highlights: [
      'AWS 新加坡 ap-southeast-1（2010，AWS 亚洲首个之一）',
      'Azure / Google Cloud 新加坡区域（2010 / 2017）',
      'Equinix SG1-SG6 + Digital Realty SIN 系列',
      '受 2022 新规约束（PUE<1.3），新建强调绿色与高密度',
    ],
    tags: ['亚洲枢纽', '绿色新规', 'PUE<1.3'],
  },
  KR: {
    name_zh: '韩国',
    summary: '韩国数据中心以首尔 + 本土 Naver 世宗 GW 级 AI 工厂为代表。AWS / Azure / Google 三大云均在首尔落地，Naver Cloud 2023 年在世宗建成韩国最大 AI 算力中心（与 NVIDIA 合作）。',
    highlights: [
      'AWS 首尔 ap-northeast-2（2016，4 个可用区）',
      'Azure 韩国中部（首尔，2020）',
      'Google Cloud 首尔 asia-northeast3（2019）',
      'Naver Cloud 春川（2019）+ 世宗（2023，与 NVIDIA GW 级 AI 工厂）',
    ],
    tags: ['首尔', 'Naver GW AI', 'NVIDIA 合作'],
  },
  ID: {
    name_zh: '印度尼西亚',
    summary: '印尼作为东南亚最大经济体，AWS 雅加达（2021）+ Equinix JK1（2025 与 Astra 合资）正在建设本地云基础设施。',
    highlights: [
      'AWS 雅加达 ap-southeast-3（2021-12）',
      'Equinix JK1（2025-05，Astra 合资）',
    ],
    tags: ['东南亚', '雅加达', 'Astra'],
  },
  MY: {
    name_zh: '马来西亚',
    summary: '马来西亚作为新加坡近邻（柔佛州），正成为新兴数据中心走廊。AWS 马来西亚（2024-08）+ AirTrunk JHB1（柔佛，2024）服务超大规模云与 AI 客户。',
    highlights: [
      'AWS 马来西亚 ap-southeast-5（2024-08）',
      'AirTrunk JHB1 柔佛（2024-08，150 MW）',
    ],
    tags: ['柔佛走廊', '近新加坡', 'AWS + AirTrunk'],
  },
  FI: {
    name_zh: '芬兰',
    summary: 'Google Hamina（2011）由废弃造纸厂改造 + 海水冷却，PUE 约 1.1，是全球最绿色超大规模数据中心之一。',
    highlights: [
      'Google 哈米纳（2011，海水冷却，超低 PUE 1.1）',
    ],
    tags: ['海水冷却', '超低 PUE', 'Google'],
  },
  AT: {
    name_zh: '奥地利',
    summary: '奥地利维也纳作为中欧互联枢纽，Digital Realty / Interxion 维也纳数据中心服务中欧金融客户。',
    highlights: [
      'Digital Realty / Interxion 维也纳 IDC',
    ],
    tags: ['中欧', '金融'],
  },
  TH: {
    name_zh: '泰国',
    summary: 'AWS 泰国（2025-01 启用）助力泰国 4.0 数字化战略。',
    highlights: [
      'AWS 曼谷 ap-southeast-7（2025-01）',
    ],
    tags: ['东南亚', '泰国 4.0'],
  },
}

export function getCountryInfo(code) {
  return COUNTRY_INFO[code] || {
    name_zh: '该地区',
    summary: '该国家/地区数据正在持续完善中。可点击下方数据中心点查看详情。',
    highlights: [],
    tags: [],
  }
}
