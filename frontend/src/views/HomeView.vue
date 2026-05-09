<template>
  <div class="home-wrap">
    <div class="hero-banner">
      <div class="hero-text">
        <h1>欢迎回来，{{ userStore.user?.nickname || userStore.user?.username }}！</h1>
        <p>上传一张食材图，YOLOv5 帮你识别食材；点几下鼠标，10 万种菜谱里挑出最合适的几道。</p>
        <div class="cta-row">
          <el-button type="success" size="large" @click="$router.push('/detect')">
            <el-icon><Camera /></el-icon>&nbsp;上传食材识别
          </el-button>
          <el-button size="large" @click="$router.push('/recommend')">
            <el-icon><MagicStick /></el-icon>&nbsp;按食材推荐
          </el-button>
        </div>
      </div>
      <div class="hero-illust"><el-icon :size="160" color="#fff"><ForkSpoon /></el-icon></div>
    </div>

    <el-row :gutter="16" class="feature-row">
      <el-col :span="6" v-for="f in features" :key="f.title">
        <el-card shadow="hover" class="feature-card" @click="$router.push(f.to)">
          <el-icon :size="28" :style="{color: f.color}"><component :is="f.icon" /></el-icon>
          <div class="ft-title">{{ f.title }}</div>
          <div class="ft-desc">{{ f.desc }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16">
      <el-col :span="14">
        <div class="section-card">
          <div class="page-header">
            <div>
              <h3 class="page-title">最新菜谱</h3>
              <div class="page-subtitle">根据用户收藏与上架时间排序</div>
            </div>
            <el-button text type="success" @click="$router.push('/recipes')">查看全部 →</el-button>
          </div>
          <el-row :gutter="12">
            <el-col :span="12" v-for="r in recipes" :key="r.id">
              <div class="rcp-mini" @click="$router.push(`/recipes/${r.id}`)">
                <div class="rcp-cover" :style="{background: coverColor(r.id)}">
                  <span>{{ r.title.slice(0, 2) }}</span>
                </div>
                <div class="rcp-info">
                  <div class="rcp-title">{{ r.title }}</div>
                  <div class="rcp-meta">
                    <el-tag size="small" :type="diffType(r.difficulty)">{{ diffLabel(r.difficulty) }}</el-tag>
                    <span class="muted">{{ r.cook_minutes }} 分钟</span>
                  </div>
                </div>
              </div>
            </el-col>
          </el-row>
        </div>
      </el-col>
      <el-col :span="10">
        <div class="section-card">
          <h3 class="page-title">支持识别的食材类别</h3>
          <div class="page-subtitle">基于 COCO 公开数据集，YOLOv5n 预训练模型</div>
          <div class="ing-grid">
            <div class="ing-chip" v-for="ing in supportedIngredients" :key="ing.en">
              <span class="ing-cn">{{ ing.cn }}</span>
              <span class="ing-en">{{ ing.en }}</span>
            </div>
          </div>
        </div>

        <div class="section-card">
          <h3 class="page-title">使用流程</h3>
          <ol class="steps">
            <li><b>登录</b>系统并进入「食材识别」</li>
            <li>上传一张含食材的照片，等待 YOLOv5 识别</li>
            <li>核对识别出的食材，点击「获取推荐菜谱」</li>
            <li>挑选菜谱查看做法、收藏或写下烹饪心得</li>
          </ol>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useUserStore } from "../store/user";
import { recipeApi } from "../api/modules";

const userStore = useUserStore();
const recipes = ref([]);

const features = [
  { title: "食材识别", desc: "YOLOv5 多目标检测", icon: "Camera", to: "/detect", color: "#67c23a" },
  { title: "菜谱推荐", desc: "按食材匹配排序", icon: "MagicStick", to: "/recommend", color: "#e6a23c" },
  { title: "菜谱库", desc: "30+ 精选食谱", icon: "Notebook", to: "/recipes", color: "#409eff" },
  { title: "我的收藏", desc: "一键管理喜爱配方", icon: "StarFilled", to: "/favorites", color: "#f56c6c" },
];

const supportedIngredients = [
  { cn: "香蕉", en: "banana" }, { cn: "苹果", en: "apple" },
  { cn: "三明治", en: "sandwich" }, { cn: "橙子", en: "orange" },
  { cn: "西兰花", en: "broccoli" }, { cn: "胡萝卜", en: "carrot" },
  { cn: "热狗", en: "hot dog" }, { cn: "比萨", en: "pizza" },
  { cn: "甜甜圈", en: "donut" }, { cn: "蛋糕", en: "cake" },
];

const diffMap = { easy: "简单", medium: "中等", hard: "困难" };
const diffLabel = (d) => diffMap[d] || d;
const diffType = (d) => ({ easy: "success", medium: "warning", hard: "danger" }[d] || "info");

const colorPalette = ["#a3d9b1", "#ffd082", "#ffb1a3", "#a3c4ff", "#d0a3ff", "#ffe4a3"];
const coverColor = (id) => colorPalette[id % colorPalette.length];

onMounted(async () => {
  const res = await recipeApi.list({ size: 6 });
  recipes.value = res.data.items;
});
</script>

<style scoped>
.home-wrap { padding: 4px; }

.hero-banner {
  border-radius: 14px;
  background:
    linear-gradient(120deg, rgba(113, 207, 98, 0.96) 0%, rgba(47, 155, 107, 0.96) 100%),
    radial-gradient(circle at 82% 25%, rgba(255,255,255,0.38), transparent 24%);
  color: #fff;
  padding: 32px 40px;
  display: flex;
  align-items: center;
  gap: 32px;
  box-shadow: 0 24px 52px rgba(78, 160, 36, 0.26);
  margin-bottom: 16px;
  position: relative;
  overflow: hidden;
  animation: heroFloat 5.8s ease-in-out infinite;
}
.hero-banner::after {
  content: "";
  position: absolute;
  inset: -60% auto auto -18%;
  width: 28%;
  height: 220%;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
  transform: rotate(24deg);
  animation: heroSheen 4.8s ease-in-out infinite;
}
.hero-text { flex: 1; }
.hero-text h1 { margin: 0 0 12px; font-size: 26px; }
.hero-text p { margin: 0 0 20px; opacity: 0.9; font-size: 14px; line-height: 1.7; }
.hero-illust {
  opacity: 0.72;
  filter: drop-shadow(0 18px 30px rgba(11, 71, 45, 0.25));
  animation: utensilDrift 4.4s ease-in-out infinite;
}

.cta-row { display: flex; gap: 12px; }
.cta-row :deep(.el-button) { background: #fff; color: #4ea024; border: none; }
.cta-row :deep(.el-button.el-button--success) { background: #fff; color: #4ea024; }
.cta-row :deep(.el-button:not(.el-button--success)) { background: rgba(255,255,255,0.15); color: #fff; }

.feature-row { margin-bottom: 8px; }
.feature-card {
  cursor: pointer;
  border-radius: 12px;
  text-align: center;
  padding: 8px 4px;
  border: 1px solid rgba(41, 89, 69, 0.08);
}
.ft-title { font-weight: 600; margin-top: 8px; font-size: 15px; }
.ft-desc { color: #909399; font-size: 12px; margin-top: 4px; }

.rcp-mini {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px;
  border-radius: 8px;
  cursor: pointer;
  margin-bottom: 8px;
  border: 1px solid transparent;
}
.rcp-mini:hover {
  background: rgba(103, 194, 58, 0.07);
  border-color: rgba(103, 194, 58, 0.14);
}
.rcp-cover {
  width: 56px;
  height: 56px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 600;
  font-size: 18px;
}
.rcp-info { flex: 1; min-width: 0; }
.rcp-title { font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.rcp-meta { display: flex; align-items: center; gap: 8px; margin-top: 4px; font-size: 12px; }

.ing-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(110px, 1fr));
  gap: 8px;
  margin-top: 12px;
}
.ing-chip {
  background: rgba(249, 251, 246, 0.9);
  border: 1px solid rgba(103, 194, 58, 0.16);
  padding: 8px;
  border-radius: 6px;
  text-align: center;
}
.ing-cn { display: block; font-weight: 500; color: #1d3a1d; }
.ing-en { font-size: 11px; color: #909399; }

.steps {
  padding-left: 20px;
  margin: 12px 0 0;
  color: #4a4a4a;
  line-height: 1.9;
}

@keyframes heroFloat {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-4px); }
}

@keyframes utensilDrift {
  0%, 100% { transform: translateY(0) rotate(0deg); }
  50% { transform: translateY(-8px) rotate(3deg); }
}

@keyframes heroSheen {
  0%, 18% { transform: rotate(24deg) translateX(-130%); opacity: 0; }
  35% { opacity: 1; }
  58%, 100% { transform: rotate(24deg) translateX(520%); opacity: 0; }
}
</style>
