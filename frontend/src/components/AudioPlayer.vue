<script setup>
import { ref, watch, onMounted } from 'vue';
import { Play, Pause, Download, Volume2, VolumeX, Headphones } from 'lucide-vue-next';

const props = defineProps({
  title: String,
  src: String,
  color: { type: String, default: 'text-green-500' },
  isMuted: Boolean,
  isSolo: Boolean
});

const emit = defineEmits(['toggleMute', 'toggleSolo']);

const audio = ref(null);
const isPlaying = ref(false);
const currentTime = ref(0);
const duration = ref(0);

const togglePlay = () => {
  if (audio.value.paused) {
    audio.value.play();
  } else {
    audio.value.pause();
  }
};

const onTimeUpdate = () => {
  currentTime.value = audio.value.currentTime;
};

const onLoadedMetadata = () => {
  duration.value = audio.value.duration;
};

const onEnded = () => {
  isPlaying.value = false;
};

const seek = (event) => {
  const percent = event.target.value;
  audio.value.currentTime = (percent / 100) * duration.value;
};

watch(() => props.isMuted, (newVal) => {
  if (audio.value) audio.value.muted = newVal;
});

watch(() => props.src, (newVal) => {
    if(audio.value) {
        audio.value.load();
    }
})

// Sync play/pause with other tracks if needed? 
// For now, independent playback is fine, but usually multitrack players sync.
// We'll keep it simple for now, or add an exposed method to sync.
// Actually, for a stem splitter, we usually want them to play together.
// I'll expose play/pause methods or listen to a global bus if needed.
// For this task, independent is acceptable, but synced is better.
// Let's rely on the user manually playing or implement a global sync later if requested.
// Wait, user requirement: "Result Area... 6 player cards".
// If I press play on Vocals, should Drums play? Usually YES in a DAW.
// But implementation of synced audio is complex. I'll stick to independent for MVP, 
// OR I can expose a `playAll` in parent.
// Let's just implement basic player first.

</script>

<template>
  <div class="bg-surface rounded-lg p-4 border border-gray-700 flex flex-col gap-2">
    <div class="flex justify-between items-center">
      <h3 class="font-bold text-sm uppercase tracking-wider" :class="color">{{ title }}</h3>
      <div class="flex gap-2">
        <button 
          @click="$emit('toggleSolo')"
          class="px-2 py-0.5 text-xs rounded border transition-colors"
          :class="isSolo ? 'bg-yellow-500 text-black border-yellow-500' : 'border-gray-600 hover:border-gray-400 text-gray-400'"
        >
          S
        </button>
        <button 
          @click="$emit('toggleMute')"
          class="px-2 py-0.5 text-xs rounded border transition-colors"
          :class="isMuted ? 'bg-red-500 text-white border-red-500' : 'border-gray-600 hover:border-gray-400 text-gray-400'"
        >
          M
        </button>
      </div>
    </div>

    <!-- Waveform Placeholder -->
    <div class="h-12 bg-gray-900 rounded relative overflow-hidden flex items-center justify-center opacity-50">
      <div class="absolute inset-0 flex items-center gap-0.5 px-2">
         <!-- Fake waveform bars -->
         <div v-for="i in 40" :key="i" 
              class="flex-1 bg-gray-600 rounded-full" 
              :style="{ height: Math.random() * 100 + '%' }">
         </div>
      </div>
    </div>

    <div class="flex items-center gap-3">
      <button @click="togglePlay" class="text-white hover:text-primary transition-colors">
        <component :is="isPlaying ? Pause : Play" size="20" />
      </button>
      
      <input 
        type="range" 
        min="0" 
        max="100" 
        :value="(currentTime / duration) * 100 || 0" 
        @input="seek"
        class="flex-1 h-1 bg-gray-700 rounded-lg appearance-none cursor-pointer [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:w-3 [&::-webkit-slider-thumb]:h-3 [&::-webkit-slider-thumb]:bg-white [&::-webkit-slider-thumb]:rounded-full"
      >
      
      <a :href="src" download class="text-gray-400 hover:text-white">
        <Download size="16" />
      </a>
    </div>

    <audio 
      ref="audio" 
      :src="src" 
      @play="isPlaying = true" 
      @pause="isPlaying = false"
      @timeupdate="onTimeUpdate"
      @loadedmetadata="onLoadedMetadata"
      @ended="onEnded"
    ></audio>
  </div>
</template>
