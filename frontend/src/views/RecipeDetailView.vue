<template>
  <div v-loading="loading">
    <el-button text @click="$router.back()" style="margin-bottom: 12px">
      <el-icon><ArrowLeft /></el-icon> 返回
    </el-button>

    <div v-if="recipe" class="detail-grid">
      <div>
        <div class="cover" :style="{background: coverColor(recipe.id)}">
          <span class="cover-title">{{ recipe.title }}</span>
        </div>
        <div class="section-card">
          <h3 class="page-title" style="font-size:16px">所需食材</h3>
          <el-descriptions :column="2" border size="default">
            <el-descriptions-item v-for="ing in recipe.ingredients" :key="ing.id" :label="ing.name">
              {{ ing.amount }}
            </el-descriptions-item>
          </el-descriptions>
        </div>
        <div class="section-card">
          <h3 class="page-title" style="font-size:16px">制作步骤</h3>
          <pre class="steps">{{ recipe.steps || '暂无详细步骤' }}</pre>
        </div>
      </div>

      <div>
        <div class="section-card">
          <h2 class="page-title">{{ recipe.title }}</h2>
          <div class="meta-row">
            <el-tag :type="diffType(recipe.difficulty)" size="large">{{ diffLabel(recipe.difficulty) }}</el-tag>
            <span><el-icon><Clock /></el-icon> {{ recipe.cook_minutes }} 分钟</span>
            <span><el-icon><User /></el-icon> {{ recipe.author_name }}</span>
          </div>
          <p class="desc">{{ recipe.description }}</p>

          <div class="action-row">
            <el-button :type="favorited ? 'warning' : 'default'" :icon="favorited ? 'StarFilled' : 'Star'" @click="toggleFav">
              {{ favorited ? '取消收藏' : '收藏' }}
            </el-button>
            <el-button type="success" @click="recordDialog = true">
              <el-icon><Edit /></el-icon> 记录烹饪
            </el-button>
          </div>
        </div>

        <div class="section-card">
          <h3 class="page-title" style="font-size:16px">大家的评价</h3>
          <div v-if="records.length === 0" class="empty-tip">还没有人记录过这道菜</div>
          <div v-for="rec in records" :key="rec.id" class="record-row">
            <el-avatar :size="34" style="background:#67c23a">{{ rec.user_name.slice(0,1).toUpperCase() }}</el-avatar>
            <div class="record-body">
              <div class="record-head">
                <b>{{ rec.user_name }}</b>
                <span class="rating">{{ '★'.repeat(rec.rating) }}<span class="muted">{{ '★'.repeat(5 - rec.rating) }}</span></span>
                <span class="muted">{{ rec.created_at }}</span>
              </div>
              <div class="record-note">{{ rec.note || '（无评论）' }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <el-dialog v-model="recordDialog" title="记录烹饪" width="400px">
      <el-form :model="recordForm" label-width="80px">
        <el-form-item label="评分">
          <el-rate v-model="recordForm.rating" />
        </el-form-item>
        <el-form-item label="心得">
          <el-input v-model="recordForm.note" type="textarea" rows="4" placeholder="味道、改进点、家人反馈..." />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="recordDialog = false">取消</el-button>
        <el-button type="success" :loading="submitting" @click="submitRecord">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRoute } from "vue-router";
import { ElMessage } from "element-plus";
import { recipeApi, favoriteApi, cookRecordApi } from "../api/modules";

const route = useRoute();
const id = Number(route.params.id);
const recipe = ref(null);
const records = ref([]);
const favorited = ref(false);
const loading = ref(false);
const recordDialog = ref(false);
const submitting = ref(false);
const recordForm = ref({ rating: 5, note: "" });

const diffMap = { easy: "简单", medium: "中等", hard: "困难" };
const diffLabel = (d) => diffMap[d] || d;
const diffType = (d) => ({ easy: "success", medium: "warning", hard: "danger" }[d] || "info");

const colorPalette = ["#a3d9b1", "#ffd082", "#ffb1a3", "#a3c4ff", "#d0a3ff", "#ffe4a3"];
const coverColor = (id) => colorPalette[id % colorPalette.length];

async function load() {
  loading.value = true;
  try {
    const res = await recipeApi.detail(id);
    recipe.value = res.data;
    const fav = await favoriteApi.check(id);
    favorited.value = fav.data.favorited;
    const recs = await cookRecordApi.list();
    records.value = recs.data.items.filter((r) => r.recipe_id === id);
  } finally { loading.value = false; }
}

async function toggleFav() {
  if (favorited.value) {
    await favoriteApi.remove(id);
    favorited.value = false;
    ElMessage.success("已取消收藏");
  } else {
    await favoriteApi.add(id);
    favorited.value = true;
    ElMessage.success("收藏成功");
  }
}

async function submitRecord() {
  submitting.value = true;
  try {
    await cookRecordApi.add({ recipe_id: id, rating: recordForm.value.rating, note: recordForm.value.note });
    recordDialog.value = false;
    recordForm.value = { rating: 5, note: "" };
    ElMessage.success("已保存烹饪记录");
    load();
  } finally { submitting.value = false; }
}

onMounted(load);
</script>

<style scoped>
.detail-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}
.cover {
  height: 220px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 26px;
  font-weight: 600;
  margin-bottom: 16px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.08);
}
.cover-title { padding: 0 24px; text-align: center; }
.meta-row {
  display: flex; gap: 16px; align-items: center; font-size: 13px; color: #606266;
  margin: 12px 0;
}
.desc { color: #4a4a4a; line-height: 1.8; }
.action-row { display: flex; gap: 12px; margin-top: 16px; }

.steps {
  font-family: inherit;
  white-space: pre-wrap;
  color: #303133;
  background: #f9fbf6;
  padding: 12px;
  border-radius: 8px;
  line-height: 2;
}

.record-row { display: flex; gap: 12px; padding: 12px 0; border-bottom: 1px dashed #ebeef5; }
.record-row:last-child { border-bottom: none; }
.record-body { flex: 1; }
.record-head { display: flex; gap: 12px; align-items: center; font-size: 13px; }
.rating { color: #e6a23c; }
.record-note { font-size: 13px; color: #606266; margin-top: 4px; line-height: 1.7; }

@media (max-width: 1024px) { .detail-grid { grid-template-columns: 1fr; } }
</style>
