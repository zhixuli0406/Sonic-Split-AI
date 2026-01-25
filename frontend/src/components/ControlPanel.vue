<script setup>
import { ref } from 'vue';

const props = defineProps({
  isProcessing: Boolean,
  hasFile: Boolean,
  modelValue: { type: String, default: 'htdemucs_6s' },
  format: { type: String, default: 'MP3' }
});

const emit = defineEmits(['start', 'update:model', 'update:format']);
const selectedModel = ref(props.modelValue);

const models = [
  { id: 'htdemucs_6s', name: '6音轨 (全乐器) - 高保真' },
  { id: 'htdemucs', name: '4音轨 (标准)' },
  { id: 'roformer', name: '纯人声 (RoFormer)' }
];

const formats = ['MP3', 'WAV', 'FLAC'];
</script>

<template>
  <div class="bg-surface p-6 rounded-xl border border-gray-700 flex flex-col gap-6">
    <div>
      <label class="block text-xs font-bold text-gray-500 uppercase tracking-wider mb-2">模型选择</label>
      <div class="relative">
        <select 
          v-model="selectedModel"
          @change="$emit('update:model', selectedModel)"
          class="w-full bg-gray-900 border border-gray-700 text-white rounded-lg p-3 appearance-none focus:border-primary focus:outline-none"
        >
          <option v-for="m in models" :key="m.id" :value="m.id">{{ m.name }}</option>
        </select>
        <div class="absolute right-3 top-3.5 pointer-events-none text-gray-500">▼</div>
      </div>
    </div>

    <div>
      <label class="block text-xs font-bold text-gray-500 uppercase tracking-wider mb-2">输出格式</label>
      <div class="flex gap-2">
        <button 
          v-for="fmt in formats" 
          :key="fmt"
          @click="$emit('update:format', fmt)"
          class="flex-1 py-2 rounded border text-sm font-medium transition-colors"
          :class="format === fmt 
            ? 'bg-gray-800 border-primary text-primary' 
            : 'bg-gray-900 border-gray-700 text-gray-400 hover:bg-gray-800'"
        >
          {{ fmt }}
        </button>
      </div>
    </div>

    <button 
      @click="$emit('start')"
      :disabled="!hasFile || isProcessing"
      class="w-full py-4 rounded-lg font-bold text-lg tracking-wide transition-all transform active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed"
      :class="isProcessing ? 'bg-gray-700 text-gray-400' : 'bg-primary text-black hover:bg-green-400 shadow-[0_0_20px_rgba(29,185,84,0.3)]'"
    >
      {{ isProcessing ? '分轨中...' : '开始分轨' }}
    </button>
  </div>
</template>
