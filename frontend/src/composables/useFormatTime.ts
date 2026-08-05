import { format } from 'date-fns'

export function useFormatTime() {
  const formatTime = (time) => {
    if (!time) {
      return new Date().toLocaleString('zh-CN', {
        year: 'numeric', month: '2-digit', day: '2-digit',
        hour: '2-digit', minute: '2-digit', hour12: false,
      }).replace(/\//g, '-')
    }
    return format(new Date(time), 'yyyy/MM/dd HH:mm').replace(/\//g, '-')
  }

  const formatDate = (time) => {
    if (!time) return '未知时间'
    return format(new Date(time), 'yyyy-MM-dd')
  }

  return { formatTime, formatDate }
}
