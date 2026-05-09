<template>
  <div>
    <div class="page-header">
      <div>
        <h2 class="page-title">我的收藏</h2>
        <div class="page-subtitle">共收藏了 {{ items.length }} 道菜谱</div>
      </div>
    </div>

    <div v-if="items.length === 0" class="section-card empty-tip">
      还没有收藏任何菜谱，<el-link type="success" @click="$router.push('/recipes')">去逛逛菜谱库</el-link>
    </div>

    <el-row :gutter="16" v-else>
      <el-col v-for="f in items" :key="f.id" :span="6">
        <el-card class="rcp-card" shadow="hover">
          <div class="rcp-cover" :style="{background: coverColor(f.recipe.id)}" @click="$router.push(`/recipes/${f.recipe.id}`)">
            <span>{{ f.recipe.title.slice(0, 4) }}</span>
          </div>
          <div class="rcp-body">
            <div class="rcp-title">{{ f.recipe.title }}</div>
            <div class="rcp-meta">
              <el-tag size="small" :type="diffType(f.recipe.difficulty)">{{ diffLabel(f.recipe.difficulty) }}</el-tag>
              <span><el-icon><Clock /></el-icon> {{ f.recipe.cook_minutes }} 分</span>
            </div>
            <div class="action">
              <el-button text type="success" @click="$router.push(`/recipes/${f.recipe.id}`)">查看</el-button>
              <el-button text type="danger" @click="remove(f.recipe.id)">取消收藏</el-button>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { favoriteApi } from "../api/modules";

const items = ref([]);

const diffMap = { easy: "简单", medium: "中等", hard: "困难" };
const diffLabel = (d) => diffMap[d] || d;
const diffType = (d) => ({ easy: "success", medium: "warning", hard: "danger" }[d] || "info");

const colorPalette = ["#a3d9b1", "#ffd082", "#ffb1a3", "#a3c4ff", "#d0a3ff", "#ffe4a3"];
const coverColor = (id) => colorPalette[id % colorPalette.length];

async function load() {
  const res = await favoriteApi.list();
  items.value = res.data.items;
}

async function remove(rid) {
  await ElMessageBox.confirm("确定取消收藏吗？", "提示", { type: "warning" }).catch(() => null);
  await favoriteApi.remove(rid);
  ElMessage.success("已取消");
  load();
}

onMounted(load);
</script>

<style scoped>
.rcp-card { margin-bottom: 16px; border-radius: 12px; overflow: hidden; }
.rcp-card :deep(.el-card__body) { padding: 0; }
.rcp-cover {
  height: 120px; display: flex; align-items: center; justify-content: center;
  color: #fff; font-weight: 600; font-size: 20px; cursor: pointer;
}
.rcp-body { padding: 12px; }
.rcp-title { font-weight: 600; }
.rcp-meta { display: flex; gap: 10px; align-items: center; font-size: 12px; color: #909399; margin: 6px 0; }
.action { display: flex; justify-content: space-between; }
</style>
