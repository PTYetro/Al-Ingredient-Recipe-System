<template>
  <div>
    <div class="page-header">
      <div>
        <h2 class="page-title">食材识别</h2>
        <div class="page-subtitle">上传含食材的图片 → YOLOv5 自动检测食材种类与位置</div>
      </div>
      <el-tag v-if="detectMode === 'demo'" type="warning" effect="plain">
        当前为离线演示模式（未下载到 ONNX 模型）
      </el-tag>
    </div>

    <el-row :gutter="16">
      <el-col :span="14">
        <div class="section-card upload-card">
          <el-upload
            class="uploader"
            drag
            :show-file-list="false"
            :before-upload="onBefore"
            :http-request="onUpload"
            accept="image/*"
          >
            <template v-if="!resultImage">
              <el-icon class="ev-upload-icon" :size="48"><UploadFilled /></el-icon>
              <div class="ev-upload-text">将图片拖到此处，或<em>点击上传</em></div>
              <div class="ev-upload-hint">支持 JPG/PNG/WEBP，最大 16 MB</div>
            </template>
            <template v-else>
              <div class="result-canvas-wrap">
                <img ref="imgRef" :src="resultImage" class="result-img" @load="drawBoxes" />
                <canvas ref="canvasRef" class="result-canvas"></canvas>
              </div>
              <div class="re-upload-hint">点击图片可重新上传</div>
            </template>
          </el-upload>

          <div v-if="resultImage" class="action-row">
            <el-button @click="reset">
              <el-icon><RefreshLeft /></el-icon> 重新识别
            </el-button>
            <el-button type="success" :disabled="selectedNames.length === 0" @click="goRecommend">
              <el-icon><MagicStick /></el-icon>
              获取菜谱推荐（已选 {{ selectedNames.length }} 种）
            </el-button>
          </div>
        </div>
      </el-col>

      <el-col :span="10">
        <div class="section-card">
          <h3 class="page-title" style="font-size:16px">识别结果</h3>
          <div v-if="detecting" class="empty-tip">
            <el-icon class="is-loading" :size="32"><Loading /></el-icon>
            <div style="margin-top:8px">YOLOv5 推理中...</div>
          </div>
          <div v-else-if="detections.length === 0" class="empty-tip">尚未识别 / 未检测到食材</div>
          <div v-else>
            <div class="meta-line">
              <span>耗时：<b>{{ costMs }}</b> ms</span>
              <span style="margin-left:16px">检出：<b>{{ detections.length }}</b> 个目标</span>
            </div>
            <el-checkbox-group v-model="selectedNames" class="det-list">
              <el-checkbox
                v-for="(d, i) in detections"
                :key="i"
                :value="d.label"
                class="det-row"
              >
                <span class="det-name">{{ d.label_cn }}</span>
                <span class="det-en">{{ d.label }}</span>
                <el-progress
                  :percentage="Math.round(d.confidence * 100)"
                  :color="confColor(d.confidence)"
                  :stroke-width="6"
                  style="width: 100px; margin-left: auto"
                />
              </el-checkbox>
            </el-checkbox-group>
          </div>
        </div>

        <div class="section-card">
          <h3 class="page-title" style="font-size:16px">使用提示</h3>
          <ul class="tip-list">
            <li>支持识别：香蕉/苹果/三明治/橙子/西兰花/胡萝卜/热狗/比萨/甜甜圈/蛋糕</li>
            <li>图片光线充足、单一背景识别效果更佳</li>
            <li>多种食材可同框，YOLO 会逐一检测</li>
            <li>识别完成后默认全选，可手动取消</li>
          </ul>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, watch } from "vue";
import { useRouter } from "vue-router";
import { ElMessage } from "element-plus";
import { predictApi } from "../api/modules";
import { resolveBackendUrl } from "../api";

const router = useRouter();
const detecting = ref(false);
const resultImage = ref("");
const detections = ref([]);
const selectedNames = ref([]);
const costMs = ref(0);
const detectMode = ref("real");
const imgRef = ref();
const canvasRef = ref();

function onBefore(file) {
  const ok = ["image/jpeg", "image/png", "image/webp", "image/gif", "image/bmp"].includes(file.type);
  if (!ok) { ElMessage.error("仅支持图片格式"); return false; }
  if (file.size > 16 * 1024 * 1024) { ElMessage.error("图片不能超过 16MB"); return false; }
  return true;
}

async function onUpload({ file }) {
  detecting.value = true;
  detections.value = [];
  selectedNames.value = [];
  try {
    const res = await predictApi.detect(file);
    const d = res.data;
    resultImage.value = resolveBackendUrl(d.image_url);
    detections.value = d.detections;
    costMs.value = d.cost_ms;
    detectMode.value = d.mode;
    selectedNames.value = d.detections.map((x) => x.label);
    if (d.detections.length === 0) {
      ElMessage.warning("未检测到可识别的食材，请换一张图试试");
    } else {
      ElMessage.success(`识别成功，共检出 ${d.detections.length} 个食材`);
    }
  } catch (e) {
    /* handled by interceptor */
  } finally {
    detecting.value = false;
  }
}

function drawBoxes() {
  const img = imgRef.value;
  const canvas = canvasRef.value;
  if (!img || !canvas) return;
  canvas.width = img.naturalWidth;
  canvas.height = img.naturalHeight;
  canvas.style.width = img.clientWidth + "px";
  canvas.style.height = img.clientHeight + "px";
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.lineWidth = Math.max(2, canvas.width / 320);
  ctx.font = `${Math.max(14, canvas.width / 50)}px sans-serif`;
  detections.value.forEach((d) => {
    const [x, y, w, h] = d.box;
    ctx.strokeStyle = "#67c23a";
    ctx.fillStyle = "rgba(103, 194, 58, 0.85)";
    ctx.strokeRect(x, y, w, h);
    const label = `${d.label_cn} ${(d.confidence * 100).toFixed(1)}%`;
    const tw = ctx.measureText(label).width + 12;
    const th = parseInt(ctx.font) + 8;
    ctx.fillRect(x, Math.max(y - th, 0), tw, th);
    ctx.fillStyle = "#fff";
    ctx.fillText(label, x + 6, Math.max(y - 6, th - 6));
  });
}

watch(detections, () => {
  setTimeout(drawBoxes, 50);
});

function confColor(c) {
  if (c >= 0.7) return "#67c23a";
  if (c >= 0.5) return "#e6a23c";
  return "#f56c6c";
}

function reset() {
  resultImage.value = "";
  detections.value = [];
  selectedNames.value = [];
}

function goRecommend() {
  router.push({ path: "/recommend", query: { ingredients: selectedNames.value.join(",") } });
}
</script>

<style scoped>
.upload-card { padding: 16px; }
.uploader :deep(.el-upload-dragger) {
  width: 100%;
  height: auto;
  min-height: 320px;
  border: 2px dashed #c2e7c2;
  border-radius: 12px;
  background: #f9fbf6;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-direction: column;
  padding: 16px;
}
.uploader :deep(.el-upload-dragger:hover) {
  border-color: #67c23a;
  background: #f0f9e8;
}
.ev-upload-icon { color: #67c23a; }
.ev-upload-text { color: #606266; margin-top: 8px; font-size: 15px; }
.ev-upload-text em { color: #67c23a; font-style: normal; font-weight: 600; }
.ev-upload-hint { color: #909399; font-size: 12px; margin-top: 4px; }

.result-canvas-wrap {
  position: relative;
  display: inline-block;
  max-width: 100%;
}
.result-img {
  max-width: 100%;
  max-height: 480px;
  display: block;
  border-radius: 8px;
}
.result-canvas {
  position: absolute;
  left: 0;
  top: 0;
  pointer-events: none;
}
.re-upload-hint {
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
}

.action-row {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 12px;
}

.meta-line {
  font-size: 13px;
  color: #606266;
  padding-bottom: 8px;
  border-bottom: 1px dashed #ebeef5;
}

.det-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-top: 8px;
}
.det-row {
  height: auto;
  padding: 8px 10px;
  background: #f9fbf6;
  border-radius: 6px;
}
.det-row :deep(.el-checkbox__label) {
  display: flex;
  align-items: center;
  width: 100%;
}
.det-name { font-weight: 500; }
.det-en { color: #909399; font-size: 12px; margin-left: 8px; }

.tip-list {
  margin: 8px 0 0;
  padding-left: 20px;
  color: #606266;
  line-height: 1.9;
  font-size: 13px;
}
</style>
