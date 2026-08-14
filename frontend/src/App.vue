<script setup>
import { ref, onMounted } from 'vue';
import axios from 'axios';
import { Activity, Cpu } from 'lucide-vue-next';
import FileUpload from './components/FileUpload.vue';
import ControlPanel from './components/ControlPanel.vue';
import LogViewer from './components/LogViewer.vue';
import MultiTrackPlayer from './components/MultiTrackPlayer.vue';

const API_BASE = 'http://127.0.0.1:8000';
const WS_URL = 'ws://127.0.0.1:8000/ws/progress';

const currentFile = ref(null);
const fileId = ref(null);
const logs = ref([]);
const isProcessing = ref(false);
const results = ref(null);
const selectedModel = ref('htdemucs_6s');
const selectedFormat = ref('MP3');
const ws = ref(null);
const gpuAvailable = ref(false);
const deviceName = ref('Unknown');

const checkSystemStatus = async () => {
  try {
    const res = await axios.get(`${API_BASE}/system-status`);
    gpuAvailable.value = res.data.gpu_available ?? res.data.cuda_available;
    deviceName.value = res.data.device_name;
    if (gpuAvailable.value) {
      logs.value.push(`检测到 GPU 加速: ${deviceName.value}`);
    } else {
      logs.value.push("未检测到 GPU，使用 CPU 模式。");
    }
  } catch (e) {
    console.error("Failed to check system status:", e);
  }
};

const connectWS = () => {
  ws.value = new WebSocket(WS_URL);
  
  ws.value.onopen = () => {
    logs.value.push("已连接到服务器。");
    checkSystemStatus();
  };
  
  ws.value.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      if (data.type === 'log') {
        logs.value.push(data.data);
      } else if (data.type === 'complete') {
        logs.value.push("分轨完成！");
        results.value = data.results.map(r => ({
          ...r,
          url: `${API_BASE}${r.url}`
        }));
        isProcessing.value = false;
      } else if (data.type === 'error') {
        logs.value.push(`错误: ${data.message}`);
        isProcessing.value = false;
      }
    } catch (e) {
      console.error(e);
    }
  };
  
  ws.value.onclose = () => {
    // logs.value.push("Disconnected from server. Reconnecting...");
    setTimeout(() => connectWS(), 3000);
  };
};

onMounted(() => {
  connectWS();
});

const handleFileSelected = async (file) => {
  currentFile.value = file;
  logs.value.push(`已选择文件: ${file.name}`);
  
  const formData = new FormData();
  formData.append('file', file);
  
  try {
    logs.value.push("正在上传...");
    const res = await axios.post(`${API_BASE}/upload`, formData);
    fileId.value = res.data.file_path; 
    logs.value.push("上传成功。");
  } catch (e) {
    logs.value.push(`上传失败: ${e.message}`);
  }
};

const startSeparation = async () => {
  if (!fileId.value) return;
  
  isProcessing.value = true;
  results.value = null;
  logs.value.push(`开始分轨，使用模型: ${selectedModel.value}...`);
  
  try {
    await axios.post(`${API_BASE}/separate`, {
      file_path: fileId.value,
      model: selectedModel.value,
      output_format: selectedFormat.value
    });
  } catch (e) {
    logs.value.push(`请求失败: ${e.message}`);
    isProcessing.value = false;
  }
};
</script>

<template>
  <div class="min-h-screen bg-background text-white p-6 font-sans">
    <header class="flex justify-between items-center mb-8 border-b border-gray-800 pb-4">
      <div class="flex items-center gap-3">
        <div class="bg-primary/20 p-2 rounded-lg">
          <Activity class="text-primary" size="24" />
        </div>
        <h1 class="text-2xl font-bold tracking-tight">SonicSplit AI</h1>
      </div>
      <div class="flex items-center gap-2 text-sm text-gray-400 bg-surface px-3 py-1.5 rounded-full border border-gray-700">
        <Cpu size="16" :class="gpuAvailable ? 'text-green-500' : 'text-gray-500'" />
        <span>{{ gpuAvailable ? `GPU 加速: ${deviceName}` : 'CPU 模式' }}</span>
      </div>
    </header>

    <main class="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-12 gap-6">
      <!-- Left Column: Controls & Logs -->
      <div class="lg:col-span-4 flex flex-col gap-6">
        <FileUpload @file-selected="handleFileSelected" v-if="!results" />
        
        <div v-else class="bg-surface p-6 rounded-xl border border-gray-700 text-center">
            <h3 class="text-xl font-bold text-white mb-2">分轨完成</h3>
            <p class="text-gray-400 text-sm mb-4">原文件: {{ currentFile?.name }}</p>
            <button 
                @click="results = null; currentFile = null; logs = []" 
                class="text-primary hover:underline text-sm"
            >
                处理新文件
            </button>
        </div>

        <ControlPanel 
          :hasFile="!!currentFile" 
          :isProcessing="isProcessing"
          :modelValue="selectedModel"
          :format="selectedFormat"
          @start="startSeparation"
          @update:model="selectedModel = $event"
          @update:format="selectedFormat = $event"
        />
        
        <div class="flex-1 min-h-[300px]">
          <LogViewer :logs="logs" />
        </div>
      </div>

      <!-- Right Column: Results -->
      <div class="lg:col-span-8">
        <div v-if="!results" class="h-full flex items-center justify-center border border-gray-800 rounded-xl bg-surface/50">
          <div class="text-center text-gray-500">
            <Activity size="48" class="mx-auto mb-4 opacity-20" />
            <p>上传音频并开始分轨以查看结果</p>
          </div>
        </div>

        <div v-else class="h-full">
          <MultiTrackPlayer :tracks="results" />
        </div>
      </div>
    </main>
  </div>
</template>
