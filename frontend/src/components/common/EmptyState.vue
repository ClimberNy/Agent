<template>
  <div v-if="visible" class="empty-state">
    <el-empty :description="description" :image-size="imageSize">
      <slot>
        <el-button v-if="actionText" type="primary" @click="$emit('action')">
          {{ actionText }}
        </el-button>
      </slot>
    </el-empty>
  </div>
</template>

<script setup>
defineProps({
  visible: { type: Boolean, default: true },
  description: { type: String, default: '暂无数据' },
  imageSize: { type: Number, default: 120 },
  actionText: { type: String, default: '' },
})
defineEmits(['action'])
</script>
