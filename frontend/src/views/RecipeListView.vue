<template>
  <div>
    <div class="page-header">
      <div>
        <h2 class="page-title">菜谱库</h2>
        <div class="page-subtitle">系统已收录 {{ total }} 道菜谱，含 30+ 经典配方</div>
      </div>
      <el-button v-if="userStore.canPublish" type="success" @click="$router.push('/publish')">
        <el-icon><Plus /></el-icon> 发布菜谱
      </el-button>
    </div>

    <div class="section-card filter-bar">
      <el-input
        v-model="keyword" placeholder="搜索菜谱标题或描述..."
        clearable style="width: 280px" @keyup.enter="reload">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-select v-model="difficulty" placeholder="难度" clearable style="width:130px" @change="reload">
        <el-option label="简单" value="easy" />
        <el-option label="中等" value="medium" />
        <el-option label="困难" value="hard" />
      </el-select>
      <el-button type="success" @click="reload">查询</el-button>
    </div>

    <el-row :gutter="16" v-loading="loading">
      <el-col v-for="r in items" :key="r.id" :span="6">
        <el-card class="rcp-card" shadow="hover" @click="$router.push(`/recipes/${r.id}`)">
          <div class="rcp-cover" :style="{background: coverColor(r.id)}">
            <span>{{ r.title.slice(0, 4) }}</span>
          </div>
          <div class="rcp-body">
            <div class="rcp-title">{{ r.title }}</div>
            <div class="rcp-desc">{{ r.description }}</div>
            <div class="rcp-meta">
              <el-tag size="small" :type="diffType(r.difficulty)">{{ diffLabel(r.difficulty) }}</el-tag>
              <span><el-icon><Clock /></el-icon> {{ r.cook_minutes }} 分钟</span>
              <span><el-icon><User /></el-icon> {{ r.author_name }}</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <div v-if="!loading && items.length === 0" class="empty-tip">没有匹配的菜谱</div>

    <div class="pagination">
      <el-pagination
        background layout="prev, pager, next, total"
        :total="total" :page-size="size" :current-page="page"
        @current-change="onPage"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { recipeApi } from "../api/modules";
import { useUserStore } from "../store/user";

const userStore = useUserStore();
const items = ref([]);
const total = ref(0);
const page = ref(1);
const size = ref(12);
const keyword = ref("");
const difficulty = ref("");
const loading = ref(false);

const diffMap = { easy: "简单", medium: "中等", hard: "困难" };
const diffLabel = (d) => diffMap[d] || d;
const diffType = (d) => ({ easy: "success", medium: "warning", hard: "danger" }[d] || "info");

const colorPalette = ["#a3d9b1", "#ffd082", "#ffb1a3", "#a3c4ff", "#d0a3ff", "#ffe4a3"];
const coverColor = (id) => colorPalette[id % colorPalette.length];

async function reload() {
  loading.value = true;
  try {
    const res = await recipeApi.list({
      keyword: keyword.value, difficulty: difficulty.value,
      page: page.value, size: size.value,
    });
    items.value = res.data.items;
    total.value = res.data.total;
  } finally { loading.value = false; }
}

function onPage(p) { page.value = p; reload(); }

onMounted(reload);
</script>

<style scoped>
.filter-bar { display: flex; gap: 12px; align-items: center; }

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
  font-size: 22px;
}
.rcp-body { padding: 14px; }
.rcp-title { font-weight: 600; font-size: 15px; }
.rcp-desc {
  color: #606266; font-size: 12px; margin: 6px 0 8px;
  display: -webkit-box; -webkit-line-clamp: 2; line-clamp: 2;
  -webkit-box-orient: vertical; overflow: hidden;
}
.rcp-meta {
  display: flex; gap: 10px; align-items: center;
  font-size: 12px; color: #909399; flex-wrap: wrap;
}
.pagination { margin-top: 12px; display: flex; justify-content: center; }
</style>
