<template>
  <div>
    <div class="page-header">
      <div>
        <h2 class="page-title">菜谱推荐</h2>
        <div class="page-subtitle">根据食材匹配度，从菜谱库中挑出最合适的几道</div>
      </div>
    </div>

    <div class="section-card">
      <div class="ing-input-wrap">
        <span class="label">已选食材</span>
        <el-tag
          v-for="(ing, idx) in ingredients"
          :key="idx"
          closable
          @close="ingredients.splice(idx, 1)"
          type="success" effect="light" style="margin: 4px"
        >
          {{ ing }}
        </el-tag>
        <el-input
          v-if="addingTag"
          v-model="addingValue"
          ref="tagInputRef"
          size="small"
          style="width: 100px; margin-left: 6px"
          @keyup.enter="confirmAdd"
          @blur="confirmAdd"
        />
        <el-button v-else size="small" @click="startAdd"><el-icon><Plus /></el-icon> 添加食材</el-button>
        <el-button type="success" :disabled="ingredients.length === 0" :loading="loading" @click="search">
          <el-icon><Search /></el-icon> 推荐菜谱
        </el-button>
      </div>

      <div class="ing-quick">
        <span class="muted">常用快选：</span>
        <el-tag
          v-for="ing in quickIngredients"
          :key="ing"
          @click="quickPick(ing)"
          :type="ingredients.includes(ing) ? 'success' : 'info'"
          :effect="ingredients.includes(ing) ? 'dark' : 'plain'"
          style="margin: 4px; cursor: pointer"
        >
          {{ ing }}
        </el-tag>
      </div>
    </div>

    <div class="section-card">
      <h3 class="page-title" style="font-size:16px">推荐结果</h3>
      <div v-if="!searched" class="empty-tip">添加食材后点击「推荐菜谱」</div>
      <div v-else-if="results.length === 0" class="empty-tip">没找到相关菜谱，试试别的食材组合？</div>
      <el-row v-else :gutter="16">
        <el-col v-for="r in results" :key="r.id" :span="8">
          <el-card class="rcp-card" shadow="hover" @click="$router.push(`/recipes/${r.id}`)">
            <div class="rcp-cover" :style="{background: coverColor(r.id)}">
              <span>{{ r.title.slice(0, 4) }}</span>
              <div class="match-badge">匹配 {{ r.match_count }}/{{ r.total_count }}</div>
            </div>
            <div class="rcp-body">
              <div class="rcp-title">{{ r.title }}</div>
              <div class="rcp-desc">{{ r.description }}</div>
              <div class="rcp-meta">
                <el-tag size="small" :type="diffType(r.difficulty)">{{ diffLabel(r.difficulty) }}</el-tag>
                <span><el-icon><Clock /></el-icon> {{ r.cook_minutes }} 分钟</span>
                <span><el-icon><StarFilled /></el-icon> {{ r.favorite_count }}</span>
                <span v-if="r.avg_rating > 0">★ {{ r.avg_rating }}</span>
              </div>
              <div class="ing-tags">
                <el-tag size="small" type="success" v-for="ing in r.matched_ingredients" :key="ing">
                  {{ ing }}
                </el-tag>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from "vue";
import { useRoute } from "vue-router";
import { ElMessage } from "element-plus";
import { recommendApi } from "../api/modules";

const route = useRoute();
const ingredients = ref([]);
const results = ref([]);
const loading = ref(false);
const searched = ref(false);
const addingTag = ref(false);
const addingValue = ref("");
const tagInputRef = ref();

const quickIngredients = [
  "苹果", "香蕉", "橙子", "西兰花", "胡萝卜",
  "三明治", "热狗", "比萨", "甜甜圈", "蛋糕",
  "鸡蛋", "面粉", "牛奶", "大蒜", "番茄", "洋葱",
];

const diffMap = { easy: "简单", medium: "中等", hard: "困难" };
const diffLabel = (d) => diffMap[d] || d;
const diffType = (d) => ({ easy: "success", medium: "warning", hard: "danger" }[d] || "info");

const colorPalette = ["#a3d9b1", "#ffd082", "#ffb1a3", "#a3c4ff", "#d0a3ff", "#ffe4a3"];
const coverColor = (id) => colorPalette[id % colorPalette.length];

async function startAdd() {
  addingTag.value = true;
  await nextTick();
  tagInputRef.value?.focus();
}

function confirmAdd() {
  const v = addingValue.value.trim();
  if (v && !ingredients.value.includes(v)) ingredients.value.push(v);
  addingValue.value = "";
  addingTag.value = false;
}

function quickPick(ing) {
  const idx = ingredients.value.indexOf(ing);
  if (idx >= 0) ingredients.value.splice(idx, 1);
  else ingredients.value.push(ing);
}

async function search() {
  loading.value = true;
  try {
    const res = await recommendApi.byIngredients(ingredients.value, 12);
    results.value = res.data.items;
    searched.value = true;
    if (res.data.items.length === 0) ElMessage.info("没找到匹配菜谱");
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  const fromQuery = (route.query.ingredients || "").toString();
  if (fromQuery) {
    const enToCn = {
      apple: "苹果", banana: "香蕉", orange: "橙子", broccoli: "西兰花",
      carrot: "胡萝卜", sandwich: "三明治", "hot dog": "热狗", pizza: "比萨",
      donut: "甜甜圈", cake: "蛋糕",
    };
    ingredients.value = fromQuery.split(",").filter(Boolean).map((n) => enToCn[n] || n);
    if (ingredients.value.length) search();
  }
});
</script>

<style scoped>
.ing-input-wrap {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  padding-bottom: 12px;
  border-bottom: 1px dashed #ebeef5;
}
.label { color: #909399; font-size: 13px; margin-right: 8px; }
.ing-quick {
  margin-top: 12px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
}

.rcp-card {
  cursor: pointer;
  margin-bottom: 16px;
  border-radius: 12px;
  overflow: hidden;
  transition: transform 0.2s;
}
.rcp-card:hover { transform: translateY(-2px); }
.rcp-card :deep(.el-card__body) { padding: 0; }

.rcp-cover {
  height: 130px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 600;
  font-size: 24px;
  position: relative;
}
.match-badge {
  position: absolute;
  top: 8px;
  right: 8px;
  background: rgba(255,255,255,0.92);
  color: #4ea024;
  font-size: 12px;
  padding: 2px 10px;
  border-radius: 12px;
  font-weight: 600;
}
.rcp-body { padding: 14px; }
.rcp-title { font-weight: 600; font-size: 15px; }
.rcp-desc {
  color: #606266;
  font-size: 12px;
  margin: 6px 0 8px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.rcp-meta {
  display: flex;
  gap: 12px;
  align-items: center;
  font-size: 12px;
  color: #909399;
  margin-bottom: 8px;
}
.ing-tags { display: flex; flex-wrap: wrap; gap: 4px; }
</style>
