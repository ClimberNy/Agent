<template>
  <div v-if="visible" class="loading-state">
    <el-skeleton :rows="rows" animated />
  </div>
</template>

<script setup>
defineProps({
  visible: { type: Boolean, default: true },
  rows: { type: Number, default: 3 },
})
</script>
