import * as echarts from 'echarts'

export function useTrendChart(el, data) {
  if (!el) return
  const chart = echarts.init(el)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['总互动量', '爆款数量'], bottom: 0 },
    grid: { left: 50, right: 50, top: 20, bottom: 40 },
    xAxis: { type: 'category', data: data.map((d) => d.date) },
    yAxis: [
      { type: 'value', name: '互动量' },
      { type: 'value', name: '爆款数' },
    ],
    series: [
      {
        name: '总互动量',
        type: 'line',
        data: data.map((d) => d.engagement),
        smooth: true,
        lineStyle: { color: '#3370FF', width: 2 },
        itemStyle: { color: '#3370FF' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(51,112,255,0.15)' },
            { offset: 1, color: 'rgba(51,112,255,0)' },
          ]),
        },
        symbol: 'none',
      },
      {
        name: '爆款数量',
        type: 'line',
        yAxisIndex: 1,
        data: data.map((d) => d.viral_count),
        smooth: true,
        lineStyle: { color: '#FF6A3D', width: 2, type: 'dashed' },
        itemStyle: { color: '#FF6A3D' },
        symbol: 'none',
      },
    ],
  })
  return chart
}

export function useKeywordChart(el, keywords) {
  if (!el) return
  const chart = echarts.init(el)
  const names = keywords.map((k) => k.keyword).reverse()
  const values = keywords.map((k) => k.count).reverse()
  chart.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: 10, right: 40, top: 10, bottom: 10, containLabel: true },
    xAxis: { type: 'value', axisLabel: { show: false }, splitLine: { show: false } },
    yAxis: {
      type: 'category',
      data: names,
      axisLabel: { fontSize: 12, color: '#646A73' },
      axisLine: { show: false },
      axisTick: { show: false },
      inverse: true,
    },
    series: [
      {
        type: 'bar',
        data: values.map((v) => ({ value: v, itemStyle: { color: '#3370FF', borderRadius: [0, 6, 6, 0] } })),
        barWidth: 14,
        label: { show: true, position: 'right', fontSize: 11 },
      },
    ],
  })
  return chart
}

export function useDonutChart(el, data) {
  if (!el) return
  const chart = echarts.init(el)
  chart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0, itemWidth: 10, itemHeight: 10, textStyle: { fontSize: 11 } },
    series: [
      {
        type: 'pie',
        radius: ['55%', '78%'],
        center: ['50%', '45%'],
        label: { show: true, position: 'outside', fontSize: 10, formatter: '{b}\n{d}%' },
        data: data.map((d, i) => ({
          value: d.value,
          name: d.name,
          itemStyle: { color: ['#3370FF', '#36CFC9', '#FFA940', '#9254DE', '#FF6A3D'][i % 5] },
        })),
      },
    ],
  })
  return chart
}

export function useHeatmapChart(el, heatmap) {
  if (!el) return
  const hrs = ['6-8时', '8-10时', '10-12时', '12-14时', '14-16时', '16-18时', '18-20时', '20-22时', '22-24时']
  const dys = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
  const chart = echarts.init(el)
  chart.setOption({
    tooltip: { position: 'top' },
    grid: { left: 60, right: 68, top: 10, bottom: 60 },
    xAxis: { type: 'category', data: hrs, axisLabel: { fontSize: 10, color: '#646A73' }, splitArea: { show: true } },
    yAxis: { type: 'category', data: dys, axisLabel: { fontSize: 11, color: '#646A73' }, splitArea: { show: true } },
    visualMap: {
      min: 0,
      max: 100,
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: 0,
      inRange: { color: ['#f0f5ff', '#bdd6ff', '#85a9ff', '#4d7dff', '#3370FF', '#1a3fa0'] },
    },
    series: [{ type: 'heatmap', data: heatmap, label: { show: false } }],
  })
  return chart
}

export function useBarChart(el, data, horizontal = true) {
  if (!el) return
  const chart = echarts.init(el)
  const names = data.map((d) => d.name).reverse()
  const values = data.map((d) => d.value).reverse()
  chart.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: 10, right: 30, top: 10, bottom: 10, containLabel: true },
    xAxis: horizontal
      ? { type: 'value', axisLabel: { show: false }, splitLine: { show: false } }
      : { type: 'category', data: names },
    yAxis: horizontal
      ? {
          type: 'category',
          data: names,
          axisLabel: { fontSize: 11, color: '#646A73' },
          axisLine: { show: false },
          axisTick: { show: false },
        }
      : { type: 'value' },
    series: [
      {
        type: 'bar',
        data: values.map((v, i) => ({
          value: v,
          itemStyle: { color: ['#3370FF', '#36CFC9', '#FFA940', '#9254DE', '#FF6A3D'][i % 5], borderRadius: [0, 4, 4, 0] },
        })),
        barWidth: 16,
      },
    ],
  })
  return chart
}

export function useMultiTrendChart(el, series) {
  if (!el) return
  const chart = echarts.init(el)
  const names = Object.keys(series)
  const length = series[names[0]]?.length || 0
  const colors = ['#3370FF', '#FF6A3D', '#36CFC9', '#FFA940']
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: names, bottom: 0 },
    grid: { left: 50, right: 20, top: 20, bottom: 40 },
    xAxis: { type: 'category', data: Array.from({ length }, (_, i) => `D${i + 1}`), axisLabel: { show: false } },
    yAxis: { type: 'value' },
    series: names.map((name, i) => ({
      name,
      type: 'line',
      data: series[name],
      smooth: true,
      lineStyle: { color: colors[i % colors.length], width: 2 },
      symbol: 'none',
    })),
  })
  return chart
}
