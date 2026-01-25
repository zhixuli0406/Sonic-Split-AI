<script setup>
import { ref, watch, onUnmounted } from 'vue';
import { Terminal, ChevronDown, ChevronUp, CheckCircle, Loader2, AlertCircle } from 'lucide-vue-next';

const props = defineProps({
  logs: Array
});

const showLogs = ref(false);
const progress = ref(0);
const status = ref('等待开始...');
const isError = ref(false);
const isComplete = ref(false);
const logContainer = ref(null);

let fakeProgressInterval = null;

const startFakeProgress = () => {
  stopFakeProgress();
  // Simulate slow progress from 30% to 90% over 60 seconds
  fakeProgressInterval = setInterval(() => {
    if (progress.value < 90) {
      progress.value += 0.5; 
    }
  }, 500);
};

const stopFakeProgress = () => {
  if (fakeProgressInterval) {
    clearInterval(fakeProgressInterval);
    fakeProgressInterval = null;
  }
};

watch(() => props.logs, (newLogs) => {
  // Auto-scroll raw logs
  if (logContainer.value) {
    setTimeout(() => {
      if (logContainer.value) logContainer.value.scrollTop = logContainer.value.scrollHeight;
    }, 0);
  }

  // Reset if empty
  if (newLogs.length === 0) {
    progress.value = 0;
    status.value = '等待开始...';
    isError.value = false;
    isComplete.value = false;
    stopFakeProgress();
    return;
  }

  const lastLog = newLogs[newLogs.length - 1];
  
  // Parse Status
  if (lastLog.includes('Loading model')) {
    status.value = '正在加载模型...';
    progress.value = 10;
    isError.value = false;
  } else if (lastLog.includes('Starting separation')) {
    status.value = '正在分离音轨...';
    progress.value = 30;
    isError.value = false;
    startFakeProgress();
  } else if (lastLog.includes('Separation completed')) {
    status.value = '分轨完成！';
    progress.value = 100;
    isComplete.value = true;
    stopFakeProgress();
  } else if (lastLog.toLowerCase().includes('error') || lastLog.toLowerCase().includes('failed')) {
    status.value = '处理出错';
    isError.value = true;
    stopFakeProgress();
  } else {
    // Try to catch real progress if available (e.g. "45%")
    const match = lastLog.match(/(\d+)%/);
    if (match) {
      const p = parseFloat(match[1]);
      if (p > progress.value) progress.value = p;
    }
  }
}, { deep: true });

onUnmounted(() => {
  stopFakeProgress();
});
</script>

<template>
  <div class="bg-surface rounded-xl border border-gray-700 flex flex-col h-full overflow-hidden relative shadow-inner">
    <!-- Main Progress Display -->
    <div class="flex-1 flex flex-col items-center justify-center p-8 text-center space-y-6 min-h-[300px]">
      
      <!-- Icon/Status Ring -->
      <div class="relative flex items-center justify-center">
        <div v-if="isComplete" class="text-green-500 animate-bounce">
          <CheckCircle :size="80" />
        </div>
        <div v-else-if="isError" class="text-red-500">
          <AlertCircle :size="80" />
        </div>
        <div v-else class="relative">
          <!-- Spinner Ring -->
          <svg class="w-32 h-32 transform -rotate-90">
            <circle
              cx="64"
              cy="64"
              r="60"
              stroke="currentColor"
              stroke-width="8"
              fill="transparent"
              class="text-gray-800"
            />
            <circle
              cx="64"
              cy="64"
              r="60"
              stroke="currentColor"
              stroke-width="8"
              fill="transparent"
              :stroke-dasharray="2 * Math.PI * 60"
              :stroke-dashoffset="2 * Math.PI * 60 * (1 - progress / 100)"
              class="text-primary transition-all duration-300 ease-out"
              stroke-linecap="round"
            />
          </svg>
          <!-- Percentage Text -->
          <div class="absolute inset-0 flex items-center justify-center flex-col">
            <span class="text-3xl font-bold font-mono">{{ Math.floor(progress) }}%</span>
          </div>
        </div>
      </div>

      <!-- Text Status -->
      <div class="max-w-[80%]">
        <h3 class="text-xl font-bold text-white mb-2">{{ status }}</h3>
        <p v-if="!isComplete && !isError && progress > 0" class="text-xs text-gray-500 animate-pulse">
          AI 正在进行复杂运算，请耐心等待...
        </p>
      </div>

      <!-- Linear Bar (Optional decoration) -->
      <div class="w-full max-w-xs bg-gray-800 h-1.5 rounded-full overflow-hidden mt-4">
        <div 
          class="h-full bg-gradient-to-r from-primary/50 to-primary transition-all duration-300" 
          :style="{ width: `${progress}%` }"
        ></div>
      </div>
    </div>

    <!-- Toggle Detailed Logs -->
    <div class="border-t border-gray-800 bg-black/20">
      <button 
        @click="showLogs = !showLogs" 
        class="w-full flex items-center justify-between px-4 py-3 text-xs font-medium text-gray-500 hover:text-white hover:bg-white/5 transition-colors"
      >
        <span class="flex items-center gap-2">
          <Terminal :size="14"/> 
          详细运行日志
        </span>
        <component :is="showLogs ? ChevronDown : ChevronUp" :size="14" />
      </button>
      
      <div 
        v-if="showLogs" 
        class="h-48 bg-black p-4 overflow-y-auto font-mono text-xs border-t border-gray-800 shadow-inner" 
        ref="logContainer"
      >
        <div v-if="logs.length === 0" class="text-gray-700 italic">暂无日志...</div>
        <div v-for="(log, i) in logs" :key="i" class="mb-1 break-words leading-relaxed">
          <span class="text-green-600 mr-2 opacity-50">$</span>
          <span class="text-gray-400">{{ log }}</span>
        </div>
      </div>
    </div>
  </div>
</template>
