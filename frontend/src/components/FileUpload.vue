<script setup>
import { ref } from 'vue';
import { UploadCloud } from 'lucide-vue-next';

const emit = defineEmits(['file-selected']);
const isDragging = ref(false);

const handleDrop = (e) => {
  isDragging.value = false;
  const file = e.dataTransfer.files[0];
  if (file && file.type.startsWith('audio/')) {
    emit('file-selected', file);
  }
};

const handleFileSelect = (e) => {
  const file = e.target.files[0];
  if (file) {
    emit('file-selected', file);
  }
};
</script>

<template>
  <div 
    class="border-2 border-dashed rounded-xl p-10 text-center transition-colors cursor-pointer"
    :class="isDragging ? 'border-primary bg-primary/10' : 'border-gray-700 hover:border-gray-500 bg-surface'"
    @dragover.prevent="isDragging = true"
    @dragleave.prevent="isDragging = false"
    @drop.prevent="handleDrop"
    @click="$refs.fileInput.click()"
  >
    <input 
      ref="fileInput" 
      type="file" 
      accept="audio/*" 
      class="hidden" 
      @change="handleFileSelect" 
    />
    <div class="flex flex-col items-center gap-4 text-gray-400">
      <div class="p-4 bg-gray-800 rounded-full">
        <UploadCloud size="32" class="text-primary" />
      </div>
      <div>
        <p class="text-lg font-medium text-white">拖拽音频文件到此处</p>
        <p class="text-sm mt-1">或点击浏览</p>
      </div>
      <p class="text-xs text-gray-500">支持格式: MP3, WAV, FLAC</p>
    </div>
  </div>
</template>
