<script setup>
import { ref, watch, onUnmounted, computed } from 'vue';
import { Play, Pause, SkipBack, SkipForward, Download } from 'lucide-vue-next';
import TrackRow from './TrackRow.vue';

const props = defineProps({
  tracks: Array, // [{ name, url, color, ... }]
});

const isPlaying = ref(false);
const currentTime = ref(0);
const duration = ref(0);
const trackRefs = ref([]);

// State for each track (volume, mute, solo)
// We map tracks to internal state to persist while playing
const trackStates = ref([]);

// Initialize track states when tracks prop changes
watch(() => props.tracks, (newTracks) => {
  if (newTracks) {
    trackStates.value = newTracks.map(t => ({
      ...t,
      volume: 1.0,
      isMuted: false,
      isSolo: false
    }));
    // Reset player
    isPlaying.value = false;
    currentTime.value = 0;
    duration.value = 0;
  }
}, { immediate: true });

// Handle Solo Logic
const toggleSolo = (index) => {
  const track = trackStates.value[index];
  track.isSolo = !track.isSolo;
  
  // If any track is soloed, mute all non-soloed tracks
  // This logic needs to be dynamic: audio output = (isMuted || (anySolo && !isSolo)) ? 0 : volume
  // But standard "Mute" button state usually persists independently.
  // The actual audible mute state is calculated.
  updateAudibleState();
};

const toggleMute = (index) => {
  const track = trackStates.value[index];
  track.isMuted = !track.isMuted;
  updateAudibleState();
};

const updateAudibleState = () => {
  const anySolo = trackStates.value.some(t => t.isSolo);
  
  trackStates.value.forEach((track, idx) => {
    const refComponent = trackRefs.value[idx];
    if (!refComponent || !refComponent.audio) return;
    
    const audioEl = refComponent.audio;
    
    // Determine effective mute
    // Muted if: Explicitly Muted OR (Solo mode active AND this track is NOT soloed)
    const effectiveMute = track.isMuted || (anySolo && !track.isSolo);
    
    audioEl.muted = effectiveMute;
  });
};

const setTrackRef = (el, index) => {
  if (el) trackRefs.value[index] = el;
};

// Global Controls
const togglePlay = async () => {
  if (trackStates.value.length === 0) return;

  // Initialize AudioContexts on first user gesture
  trackRefs.value.forEach(comp => comp.initAudioContext());

  if (isPlaying.value) {
    trackRefs.value.forEach(comp => comp.audio.pause());
    isPlaying.value = false;
  } else {
    // Sync all to current time before playing to prevent drift
    trackRefs.value.forEach(comp => {
        comp.audio.currentTime = currentTime.value;
        comp.audio.play();
    });
    isPlaying.value = true;
    startProgressLoop();
  }
};

const seek = (event) => {
  const percent = event.target.value;
  const time = (percent / 100) * duration.value;
  currentTime.value = time;
  
  trackRefs.value.forEach(comp => {
    if (comp.audio) comp.audio.currentTime = time;
  });
};

// Update Loop
let rafId;
const startProgressLoop = () => {
  const loop = () => {
    if (!isPlaying.value) return;
    
    // Use the first track as the time source
    if (trackRefs.value[0] && trackRefs.value[0].audio) {
      currentTime.value = trackRefs.value[0].audio.currentTime;
      // If duration is 0, update it (sometimes metadata loads late)
      if (duration.value === 0) {
        duration.value = trackRefs.value[0].audio.duration;
      }
    }
    
    // Check if ended
    if (currentTime.value >= duration.value && duration.value > 0) {
      isPlaying.value = false;
      currentTime.value = 0;
      trackRefs.value.forEach(comp => {
        comp.audio.pause();
        comp.audio.currentTime = 0;
      });
      return;
    }
    
    rafId = requestAnimationFrame(loop);
  };
  rafId = requestAnimationFrame(loop);
};

// Metadata Loaded
const onAudioLoaded = (event) => {
  // Use longest duration found
  const d = event.target.duration;
  if (d > duration.value && isFinite(d)) {
    duration.value = d;
  }
};

// Format Time
const formatTime = (seconds) => {
  if (!seconds || isNaN(seconds)) return "0:00";
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m}:${s.toString().padStart(2, '0')}`;
};

onUnmounted(() => {
  if (rafId) cancelAnimationFrame(rafId);
});

// Colors for tracks
const trackColors = [
  '#60A5FA', // Blue
  '#F87171', // Red
  '#FACC15', // Yellow
  '#A78BFA', // Purple
  '#F472B6', // Pink
  '#22D3EE'  // Cyan
];

const getTrackColor = (index) => trackColors[index % trackColors.length];

const cleanName = (filename) => {
  if (!filename) return '';
  // Match standard pattern: "filename_(StemName).ext" or similar
  const match = filename.match(/[_\(](Vocals|Drums|Bass|Guitar|Piano|Other|vocals|drums|bass|guitar|piano|other)[_\)]/i);
  if (match) return match[1]; // Returns "Vocals" etc.
  
  // Fallback: Check for keywords anywhere
  const lower = filename.toLowerCase();
  if (lower.includes('vocal')) return 'Vocals';
  if (lower.includes('drum')) return 'Drums';
  if (lower.includes('bass')) return 'Bass';
  if (lower.includes('guitar')) return 'Guitar';
  if (lower.includes('piano')) return 'Piano';
  if (lower.includes('other')) return 'Other';
  
  return filename.split('.')[0]; // Fallback to filename without extension
};

</script>

<template>
  <div class="flex flex-col h-full bg-surface rounded-xl border border-gray-700 overflow-hidden">
    <!-- Global Toolbar -->
    <div class="bg-gray-800 p-4 flex items-center gap-4 border-b border-gray-700">
      <button 
        @click="togglePlay"
        class="w-12 h-12 flex items-center justify-center rounded-full bg-primary text-black hover:bg-green-400 transition-colors shadow-lg"
      >
        <component :is="isPlaying ? Pause : Play" size="24" fill="currentColor" />
      </button>
      
      <div class="flex-1 flex flex-col gap-1">
        <div class="flex justify-between text-xs text-gray-400 font-mono">
          <span>{{ formatTime(currentTime) }}</span>
          <span>{{ formatTime(duration) }}</span>
        </div>
        <input 
          type="range" 
          min="0" 
          max="100" 
          :value="(currentTime / duration) * 100 || 0" 
          @input="seek"
          class="w-full h-2 bg-gray-900 rounded-lg appearance-none cursor-pointer [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:w-4 [&::-webkit-slider-thumb]:h-4 [&::-webkit-slider-thumb]:bg-white [&::-webkit-slider-thumb]:rounded-full hover:[&::-webkit-slider-thumb]:scale-110 transition-all"
        >
      </div>
      
      <!-- Global Actions -->
      <!-- <button class="p-2 text-gray-400 hover:text-white" title="Download All">
        <Download size="20" />
      </button> -->
    </div>
    
    <!-- Tracks List -->
    <div class="flex-1 overflow-y-auto bg-black/20">
      <TrackRow 
        v-for="(track, index) in trackStates" 
        :key="track.filename + index"
        :ref="(el) => setTrackRef(el, index)"
        :src="track.url"
        :name="cleanName(track.filename)"
        :color="getTrackColor(index)"
        :is-muted="track.isMuted"
        :is-solo="track.isSolo"
        v-model:volume="track.volume"
        :is-playing="isPlaying"
        :current-time="currentTime"
        @toggleMute="toggleMute(index)"
        @toggleSolo="toggleSolo(index)"
        @audioLoaded="onAudioLoaded"
      />
    </div>
  </div>
</template>
