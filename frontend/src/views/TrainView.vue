<template>
  <div>
    <div class="page-header">
      <div>
        <h2 class="page-title">模型训练任务</h2>
        <div class="page-subtitle">创建训练任务并监控训练进度（演示模式：进度按时间模拟）</div>
      </div>
      <el-button type="success" @click="openCreate"><el-icon><Plus /></el-icon> 新建任务</el-button>
    </div>

    <div class="section-card">
      <el-table :data="tasks" v-loading="loading" stripe style="width:100%">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="name" label="任务名称" min-width="200" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="进度" width="240">
          <template #default="{ row }">
            <el-progress :percentage="Math.round(row.current_epoch / row.epochs * 100)" :stroke-width="10" />
            <span class="muted" style="font-size:12px">{{ row.current_epoch }} / {{ row.epochs }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="loss" label="Loss" width="90" />
        <el-table-column prop="map50" label="mAP@.5" width="90" />
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="160">
          <template #default="{ row }">
            <el-button text type="warning" size="small" v-if="row.status==='running'" @click="cancel(row.id)">取消</el-button>
            <el-button text type="danger" size="small" @click="remove(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="dialog" title="新建训练任务" width="480px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="任务名称"><el-input v-model="form.name" placeholder="如：yolov5n_food_v1" /></el-form-item>
        <el-form-item label="数据集">
          <el-select v-model="form.dataset_id" placeholder="选择数据集" style="width:100%">
            <el-option v-for="d in datasets" :key="d.id" :label="d.name" :value="d.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="训练轮次"><el-input-number v-model="form.epochs" :min="1" :max="500" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="form.note" type="textarea" rows="2" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialog = false">取消</el-button>
        <el-button type="success" :loading="submitting" @click="create">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { trainApi, datasetApi } from "../api/modules";

const tasks = ref([]);
const datasets = ref([]);
const loading = ref(false);
const dialog = ref(false);
const submitting = ref(false);
const form = reactive({ name: "", dataset_id: null, epochs: 50, note: "" });
let timer = null;

const statusMap = {
  pending: { label: "待启动", type: "info" },
  running: { label: "训练中", type: "warning" },
  done: { label: "已完成", type: "success" },
  failed: { label: "失败", type: "danger" },
};
const statusLabel = (s) => statusMap[s]?.label || s;
const statusType = (s) => statusMap[s]?.type || "info";

async function load() {
  loading.value = true;
  try {
    const res = await trainApi.tasks();
    tasks.value = res.data.items;
  } finally { loading.value = false; }
}

async function openCreate() {
  if (datasets.value.length === 0) {
    const res = await datasetApi.list();
    datasets.value = res.data.items;
    if (datasets.value.length) form.dataset_id = datasets.value[0].id;
  }
  dialog.value = true;
}

async function create() {
  if (!form.name) { ElMessage.warning("请输入任务名称"); return; }
  submitting.value = true;
  try {
    await trainApi.create(form);
    ElMessage.success("已创建");
    dialog.value = false;
    Object.assign(form, { name: "", epochs: 50, note: "" });
    load();
  } finally { submitting.value = false; }
}

async function cancel(id) {
  await ElMessageBox.confirm("确定取消该任务？", "提示", { type: "warning" }).catch(() => null);
  await trainApi.cancel(id);
  ElMessage.success("已取消");
  load();
}

async function remove(id) {
  await ElMessageBox.confirm("确定删除该任务？", "提示", { type: "warning" }).catch(() => null);
  await trainApi.remove(id);
  ElMessage.success("已删除");
  load();
}

onMounted(() => {
  load();
  timer = setInterval(load, 5000);
});
onBeforeUnmount(() => clearInterval(timer));
</script>
