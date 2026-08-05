<template>
  <div class="chat-bubble" :class="role === 'user' ? 'user-msg-wrapper' : 'ai-msg-wrapper'">
    <div v-if="role === 'user'" class="user-info">
      <span class="user-name">{{ userName }}</span>
    </div>
    <div :class="role === 'user' ? 'user-msg' : 'ai-msg'">
      <template v-if="role === 'ai'">
        <el-avatar icon="ChatDotRound" class="avatar" />
        <div class="msg-content">{{ content }}</div>
      </template>
      <template v-else>
        <div class="msg-content">{{ content }}</div>
        <el-avatar icon="User" class="avatar" />
      </template>
    </div>
    <div v-if="role === 'ai'" class="ai-info">
      <span class="ai-name">心理助手</span>
    </div>
  </div>
</template>

<script setup>
defineProps({
  role: { type: String, required: true, validator: v => ['user', 'ai'].includes(v) },
  content: { type: String, required: true },
  userName: { type: String, default: '我' },
})
</script>

<style scoped>
.user-msg-wrapper {
  display: flex; flex-direction: column; align-items: flex-end;
}
.user-info { margin-right: 50px; margin-bottom: 5px; font-size: 12px; color: #333; }
.user-msg, .ai-msg {
  display: flex; align-items: flex-start; gap: 10px;
}
.user-msg .msg-content {
  background: #007aff; color: #fff; padding: 10px 15px; border-radius: 10px;
  border-bottom-right-radius: 4px; max-width: 70%; word-wrap: break-word; line-height: 1.6;
}
.ai-msg-wrapper { margin-top: 10px; }
.ai-info { margin-left: 50px; margin-bottom: 5px; font-size: 12px; color: #333; }
.ai-msg .msg-content {
  background: #fff; border: 1px solid #e5e5e5; padding: 10px 15px; border-radius: 10px;
  border-bottom-left-radius: 4px; max-width: 70%; word-wrap: break-word; line-height: 1.6;
}
.avatar { width: 40px; height: 40px; flex-shrink: 0; }
</style>
