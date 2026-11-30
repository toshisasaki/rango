import { ref } from 'vue'

export interface ToastMessage {
  id: number
  type: 'success' | 'error' | 'info'
  message: string
}

const toasts = ref<ToastMessage[]>([])
let nextId = 1

export function useToast() {
  function show(message: string, type: ToastMessage['type'] = 'info', durationMs = 4000) {
    const id = nextId++
    toasts.value.push({ id, type, message })
    if (durationMs > 0) {
      window.setTimeout(() => dismiss(id), durationMs)
    }
    return id
  }

  function dismiss(id: number) {
    const idx = toasts.value.findIndex((t) => t.id === id)
    if (idx !== -1) {
      toasts.value.splice(idx, 1)
    }
  }

  return {
    toasts,
    show,
    dismiss,
    success: (message: string) => show(message, 'success', 3200),
    error: (message: string) => show(message, 'error', 5500),
    info: (message: string) => show(message, 'info', 3500),
  }
}
