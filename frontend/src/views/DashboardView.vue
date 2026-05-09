<template>
  <div v-loading="loading">
    <div class="page-header">
      <div>
        <h2 class="page-title">数据面板</h2>
        <div class="page-subtitle">系统运行的核心指标与统计图表</div>
      </div>
      <el-button @click="load"><el-icon><Refresh /></el-icon> 刷新</el-button>
    </div>

    <el-row :gutter="16" class="kpi-row">
      <el-col :span="6" v-for="k in kpis" :key="k.label">
        <el-card class="kpi-card" shadow="hover">
          <div class="kpi-label">{{ k.label }}</div>
          <div class="kpi-num" :style="{color: k.color}">{{ k.value }}</div>
          <el-icon :size="36" :style="{color: k.color, opacity: 0.25}" class="kpi-icon">
            <component :is="k.icon" />
          </el-icon>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16">
      <el-col :span="12">
        <div class="section-card">
          <h3 class="page-title" style="font-size:16px">菜谱难度分布</h3>
          <div ref="diffChartRef" class="chart" style="height:300px"></div>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="section-card">
          <h3 class="page-title" style="font-size:16px">食材分类构成</h3>
          <div ref="catChartRef" class="chart" style="height:300px"></div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="16">
      <el-col :span="16">
        <div class="section-card">
          <h3 class="page-title" style="font-size:16px">近 30 日趋势</h3>
          <div ref="trendChartRef" class="chart" style="height:320px"></div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="section-card">
          <h3 class="page-title" style="font-size:16px">收藏排行榜</h3>
          <div v-if="topRecipes.length === 0" class="empty-tip">暂无数据</div>
          <ol class="rank-list" v-else>
            <li v-for="(r, idx) in topRecipes" :key="r.id">
              <span class="rank-num" :class="`rank-${idx+1}`">{{ idx + 1 }}</span>
              <span class="rank-title">{{ r.title }}</span>
              <span class="rank-cnt">{{ r.favorite_count }}</span>
            </li>
          </ol>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick } from "vue";
import * as echarts from "echarts";
import { dashboardApi } from "../api/modules";

const loading = ref(false);
const kpis = ref([]);
const topRecipes = ref([]);
const diffChartRef = ref();
const catChartRef = ref();
const trendChartRef = ref();
let charts = [];

const diffMap = { easy: "简单", medium: "中等", hard: "困难" };
const catMap = {
  fruit: "水果", vegetable: "蔬菜", fastfood: "快餐", dessert: "甜品",
  protein: "蛋白", grain: "谷物", dairy: "乳制品", seasoning: "调味",
  other: "其他",
};

async function load() {
  loading.value = true;
  try {
    const res = await dashboardApi.stats();
    const d = res.data;
    const s = d.summary;
    kpis.value = [
      { label: "用户总数", value: s.user_count, color: "#67c23a", icon: "User" },
      { label: "菜谱总数", value: s.recipe_count, color: "#409eff", icon: "Notebook" },
      { label: "食材种类", value: s.ingredient_count, color: "#e6a23c", icon: "ForkSpoon" },
      { label: "收藏次数", value: s.favorite_count, color: "#f56c6c", icon: "StarFilled" },
    ];
    topRecipes.value = d.top_recipes;

    await nextTick();
    renderCharts(d);
  } finally { loading.value = false; }
}

function renderCharts(d) {
  charts.forEach((c) => c.dispose());
  charts = [];

  const c1 = echarts.init(diffChartRef.value);
  c1.setOption({
    tooltip: { trigger: "item" },
    legend: { bottom: 0 },
    series: [{
      type: "pie",
      radius: ["42%", "68%"],
      itemStyle: { borderRadius: 4, borderColor: "#fff", borderWidth: 2 },
      label: { formatter: "{b}: {c}" },
      data: d.difficulty_dist.map((x) => ({ name: diffMap[x.name] || x.name, value: x.value })),
    }],
    color: ["#67c23a", "#e6a23c", "#f56c6c"],
  });

  const c2 = echarts.init(catChartRef.value);
  c2.setOption({
    tooltip: {},
    grid: { left: 40, right: 20, top: 30, bottom: 30 },
    xAxis: { type: "category", data: d.category_dist.map((x) => catMap[x.name] || x.name) },
    yAxis: { type: "value" },
    series: [{
      type: "bar",
      data: d.category_dist.map((x) => x.value),
      itemStyle: {
        borderRadius: [6, 6, 0, 0],
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: "#67c23a" },
          { offset: 1, color: "#a3d9b1" },
        ]),
      },
      barWidth: 28,
    }],
  });

  const c3 = echarts.init(trendChartRef.value);
  c3.setOption({
    tooltip: { trigger: "axis" },
    legend: { data: ["新注册", "烹饪记录"], top: 0 },
    grid: { left: 40, right: 20, top: 36, bottom: 30 },
    xAxis: { type: "category", data: d.trend.days, boundaryGap: false },
    yAxis: { type: "value" },
    series: [
      { name: "新注册", type: "line", smooth: true, data: d.trend.register, areaStyle: { opacity: 0.18 }, lineStyle: { width: 2 }, color: "#67c23a" },
      { name: "烹饪记录", type: "line", smooth: true, data: d.trend.cook, areaStyle: { opacity: 0.18 }, lineStyle: { width: 2 }, color: "#e6a23c" },
    ],
  });

  charts = [c1, c2, c3];
  window.addEventListener("resize", onResize);
}

function onResize() { charts.forEach((c) => c.resize()); }

onBeforeUnmount(() => {
  window.removeEventListener("resize", onResize);
  charts.forEach((c) => c.dispose());
});

onMounted(load);
</script>

<style scoped>
.kpi-row { margin-bottom: 4px; }
.kpi-card {
  border-radius: 12px;
  position: relative;
  overflow: hidden;
}
.kpi-label { color: #909399; font-size: 13px; }
.kpi-num { font-size: 30px; font-weight: 700; margin-top: 6px; }
.kpi-icon { position: absolute; right: 16px; top: 50%; transform: translateY(-50%); }

.rank-list { list-style: none; padding: 0; margin: 8px 0 0; }
.rank-list li {
  display: flex; align-items: center; gap: 12px;
  padding: 8px 0; border-bottom: 1px dashed #ebeef5;
}
.rank-list li:last-child { border-bottom: none; }
.rank-num {
  width: 22px; height: 22px; border-radius: 50%;
  background: #e4e7ed; color: #909399;
  text-align: center; line-height: 22px; font-size: 12px; font-weight: 600;
}
.rank-1 { background: #f56c6c; color: #fff; }
.rank-2 { background: #e6a23c; color: #fff; }
.rank-3 { background: #67c23a; color: #fff; }
.rank-title { flex: 1; }
.rank-cnt { color: #f56c6c; font-weight: 600; }
</style>
