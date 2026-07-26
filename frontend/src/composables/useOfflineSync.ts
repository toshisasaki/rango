import { ref, onMounted, onUnmounted } from 'vue'
import { get, set } from 'idb-keyval'
import type { GroceryItem } from '@/api/types'

const OFFLINE_GROCERY_KEY = 'rango_offline_grocery_items'

export function useOfflineSync() {
  const isOnline = ref(navigator.onLine)

  function updateOnlineStatus() {
    isOnline.value = navigator.onLine
  }

  onMounted(() => {
    window.addEventListener('online', updateOnlineStatus)
    window.addEventListener('offline', updateOnlineStatus)
  })

  onUnmounted(() => {
    window.removeEventListener('online', updateOnlineStatus)
    window.removeEventListener('offline', updateOnlineStatus)
  })

  async function cacheGroceryItems(items: GroceryItem[]) {
    await set(OFFLINE_GROCERY_KEY, items)
  }

  async function getCachedGroceryItems(): Promise<GroceryItem[] | undefined> {
    return await get<GroceryItem[]>(OFFLINE_GROCERY_KEY)
  }

  return {
    isOnline,
    cacheGroceryItems,
    getCachedGroceryItems,
  }
}
