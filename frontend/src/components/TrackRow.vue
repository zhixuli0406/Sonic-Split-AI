<script setup>
import { ref, onMounted, onUnmounted, watch, computed } from 'vue';
import { Volume2, VolumeX, Mic, Drum, Guitar, Music, Disc } from 'lucide-vue-next';

const props = defineProps({
  src: String,
  name: String,
  color: String,
  isMuted: Boolean,
  isSolo: Boolean,
  volume: { type: Number, default: 1.0 },
  isPlaying: Boolean,
  currentTime: Number,
});

const emit = defineEmits(['toggleMute', 'toggleSolo', 'update:volume', 'audioLoaded', 'audioEnded']);

// ... (existing refs and audio logic)
const audioRef = ref(null);
const canvasRef = ref(null);
const audioContext = ref(null);
const analyser = ref(null);
const source = ref(null);
const animationId = ref(null);

// Stem Translations
const stemMap = {
  'vocals': '人声',
  'drums': '鼓组',
  'bass': '贝斯',
  'guitar': '吉他',
  'piano': '钢琴',
  'other': '其他',
  'others': '其他'
};

const displayName = computed(() => {
  if (!props.name) return '未知音轨';
  const lower = props.name.toLowerCase();
  // Check exact match or inclusion
  for (const [key, val] of Object.entries(stemMap)) {
    if (lower.includes(key)) return val;
  }
  return props.name;
});

// Instrument Icons
const getIcon = (name) => {
  if (!name) return Music;
  const n = name.toLowerCase();
  if (n.includes('vocals') || n.includes('人声')) return Mic;
  if (n.includes('drums') || n.includes('鼓组')) return Drum;
  if (n.includes('bass') || n.includes('贝斯')) return Disc;
  if (n.includes('guitar') || n.includes('吉他')) return Guitar;
  if (n.includes('piano') || n.includes('钢琴')) return Music;
  return Music;
};

// Initialize Web Audio API
const initAudioContext = () => {
  if (!audioRef.value || source.value) return;

  const AudioContext = window.AudioContext || window.webkitAudioContext;
  audioContext.value = new AudioContext();
  analyser.value = audioContext.value.createAnalyser();
  analyser.value.fftSize = 256; // Trade-off between resolution and performance
  
  // Create source from audio element
  source.value = audioContext.value.createMediaElementSource(audioRef.value);
  source.value.connect(analyser.value);
  analyser.value.connect(audioContext.value.destination);
  
  drawSpectrum();
};

const drawSpectrum = () => {
  if (!canvasRef.value || !analyser.value) return;
  
  const canvas = canvasRef.value;
  const ctx = canvas.getContext('2d');
  const bufferLength = analyser.value.frequencyBinCount;
  const dataArray = new Uint8Array(bufferLength);
  
  const draw = () => {
    animationId.value = requestAnimationFrame(draw);
    
    if (!props.isPlaying) {
        // Optional: Clear or keep last frame? Let's keep distinct visual state.
        // If paused, we might stop updating, but for now let's keep loop running but check playing state
        // actually if paused, frequency data will be silence or static.
    }

    analyser.value.getByteFrequencyData(dataArray);
    
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    const barWidth = (canvas.width / bufferLength) * 2.5;
    let barHeight;
    let x = 0;
    
    for(let i = 0; i < bufferLength; i++) {
      barHeight = dataArray[i] / 2; // Scale down to fit
      
      // Use prop color for bars
      ctx.fillStyle = props.color || 'rgb(50, 200, 50)';
      ctx.fillRect(x, canvas.height - barHeight, barWidth, barHeight);
      
      x += barWidth + 1;
    }
  };
  
  draw();
};

// Watchers for parent control
watch(() => props.volume, (newVal) => {
  if (audioRef.value) audioRef.value.volume = newVal;
});

watch(() => props.isMuted, (newVal) => {
  if (audioRef.value) audioRef.value.muted = newVal;
});

// Playback control is handled by parent calling methods or props?
// Ideally parent calls play() on all refs.
// But to ensure sync, parent might just change a prop? 
// Actually, audio element play/pause is imperative. 
// We will expose the audio element to parent via ref, or expose methods.
// Let's expose the audio element.

defineExpose({
  audio: audioRef,
  initAudioContext // Parent can call this on user interaction to resume AudioContext if needed
});

onMounted(() => {
    // We delay initAudioContext until user interaction (play) usually, 
    // but here we might do it on mounted if context is allowed.
    // Browsers block AudioContext until gesture.
    // We will init on first play or let parent handle it.
    
    // Set initial volume
    if (audioRef.value) {
        audioRef.value.volume = props.volume;
    }
});

onUnmounted(() => {
  if (animationId.value) cancelAnimationFrame(animationId.value);
  if (audioContext.value) audioContext.value.close();
});

</script>

<template>
  <div class="flex items-center gap-4 bg-gray-900/50 border-b border-gray-800 p-4 hover:bg-gray-800/50 transition-colors group">
    
    <!-- Left Panel: Controls -->
    <div class="w-56 flex-shrink-0 flex flex-col gap-3">
      <!-- Name & Icon -->
      <div class="flex items-center gap-3">
        <div class="p-3 rounded-lg bg-gray-800 shadow-sm transition-colors group-hover:bg-gray-700" :style="{ color: color }">
             <component :is="getIcon(name)" size="28" />
        </div>
        <div class="flex flex-col min-w-0">
             <span class="font-bold text-gray-200 text-lg leading-tight truncate" :title="name">{{ displayName }}</span>
             <span class="text-[10px] text-gray-500 uppercase tracking-wider font-bold truncate max-w-[120px]">{{ name }}</span>
        </div>
      </div>
      
      <!-- Vol & Mute/Solo -->
      <div class="flex items-center gap-2">
        <!-- Volume Slider -->
        <Volume2 size="14" class="text-gray-500" />
        <input 
          type="range" 
          min="0" 
          max="1" 
          step="0.01" 
          :value="volume"
          @input="$emit('update:volume', parseFloat($event.target.value))"
          class="w-20 h-1 bg-gray-700 rounded-lg appearance-none cursor-pointer [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:w-3 [&::-webkit-slider-thumb]:h-3 [&::-webkit-slider-thumb]:bg-gray-400 [&::-webkit-slider-thumb]:rounded-full hover:[&::-webkit-slider-thumb]:bg-white"
        >
        
        <!-- Mute / Solo Buttons -->
        <div class="flex gap-1 ml-auto">
          <button 
            @click="$emit('toggleMute')"
            class="w-6 h-6 flex items-center justify-center rounded text-[10px] font-bold border transition-colors"
            :class="isMuted ? 'bg-red-500/20 text-red-500 border-red-500/50' : 'bg-gray-800 text-gray-500 border-gray-700 hover:border-gray-500'"
            title="Mute"
          >
            M
          </button>
          <button 
            @click="$emit('toggleSolo')"
            class="w-6 h-6 flex items-center justify-center rounded text-[10px] font-bold border transition-colors"
            :class="isSolo ? 'bg-yellow-500/20 text-yellow-500 border-yellow-500/50' : 'bg-gray-800 text-gray-500 border-gray-700 hover:border-gray-500'"
            title="Solo"
          >
            S
          </button>
        </div>
      </div>
    </div>

    <!-- Right Panel: Visualization -->
    <div class="flex-1 h-16 bg-black/40 rounded border border-gray-800 relative overflow-hidden">
      <canvas 
        ref="canvasRef" 
        width="600" 
        height="64" 
        class="w-full h-full opacity-80"
      ></canvas>
      
      <!-- Audio Element (Hidden) -->
      <audio 
        ref="audioRef" 
        :src="src" 
        crossorigin="anonymous"
        @loadedmetadata="$emit('audioLoaded', $event)"
        @ended="$emit('audioEnded')"
      ></audio>
    </div>
  </div>
</template>
