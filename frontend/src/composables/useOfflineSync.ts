import { ref } from 'vue'
import { get, set } from 'idb-keyval'
import { api } from '@/api/client'
import type { GroceryItem, Store, StoreStaple } from '@/api/types'

const OFFLINE_SNAPSHOT_KEY = 'rango_offline_grocery_snapshot'
const OFFLINE_QUEUE_KEY = 'rango_offline_mutation_queue'

export interface GrocerySnapshot {
  items: GroceryItem[]
  stores: Store[]
  staples: StoreStaple[]
  updatedAt: string
}

export type OfflineMutation =
  | { type: 'toggle_check'; itemId: number; isChecked: boolean }
  | {
      type: 'add_item'
      tempId: number
      payload: {
        store_id: number
        item_name: string
        category: string
        source: 'manual' | 'staple' | 'recipe'
      }
    }
  | { type: 'delete_item'; itemId: number }
  | { type: 'clear_checked'; restockPantry: boolean }

// Singleton reactive state shared between App.vue and GroceryView.vue
const isOnline = ref(typeof navigator !== 'undefined' ? navigator.onLine : true)
const pendingCount = ref(0)
const isSyncing = ref(false)
const memoryFallback = new Map<string, unknown>()
let listenersRegistered = false
const syncCallbacks = new Set<() => void>()

async function safeGet<T>(key: string): Promise<T | undefined> {
  try {
    return await get<T>(key)
  } catch {
    return memoryFallback.get(key) as T | undefined
  }
}

async function safeSet(key: string, value: unknown): Promise<void> {
  memoryFallback.set(key, value)
  try {
    await set(key, value)
  } catch {
    // Fallback to memory store in environments without IndexedDB (e.g., jsdom tests)
  }
}

async function loadQueue(): Promise<OfflineMutation[]> {
  const queue = (await safeGet<OfflineMutation[]>(OFFLINE_QUEUE_KEY)) || []
  pendingCount.value = queue.length
  return queue
}

async function saveQueue(queue: OfflineMutation[]): Promise<void> {
  pendingCount.value = queue.length
  await safeSet(OFFLINE_QUEUE_KEY, queue)
}

export async function cacheGrocerySnapshot(snapshot: Omit<GrocerySnapshot, 'updatedAt'>) {
  const payload: GrocerySnapshot = {
    ...snapshot,
    updatedAt: new Date().toISOString(),
  }
  await safeSet(OFFLINE_SNAPSHOT_KEY, payload)
}

export async function getCachedGrocerySnapshot(): Promise<GrocerySnapshot | undefined> {
  return await safeGet<GrocerySnapshot>(OFFLINE_SNAPSHOT_KEY)
}

export async function enqueueOfflineMutation(mutation: OfflineMutation): Promise<void> {
  const queue = await loadQueue()

  // Coalesce repeated toggles on the same item
  if (mutation.type === 'toggle_check') {
    const existingIdx = queue.findIndex(
      (m) => m.type === 'toggle_check' && m.itemId === mutation.itemId,
    )
    if (existingIdx !== -1) {
      queue[existingIdx] = mutation
      await saveQueue(queue)
      return
    }
  }

  queue.push(mutation)
  await saveQueue(queue)
}

export async function syncPendingMutations(): Promise<{ synced: number; remaining: number }> {
  if (isSyncing.value || !isOnline.value) {
    return { synced: 0, remaining: pendingCount.value }
  }

  const queue = await loadQueue()
  if (queue.length === 0) {
    return { synced: 0, remaining: 0 }
  }

  isSyncing.value = true
  let synced = 0
  const remaining: OfflineMutation[] = []
  const tempIdMap = new Map<number, number>()

  try {
    for (let i = 0; i < queue.length; i++) {
      const m = queue[i]
      try {
        if (m.type === 'toggle_check') {
          const realId = tempIdMap.get(m.itemId) ?? m.itemId
          if (realId > 0) {
            await api.updateGroceryItem(realId, { is_checked: m.isChecked })
          }
        } else if (m.type === 'add_item') {
          const created = await api.addGroceryItem(m.payload)
          tempIdMap.set(m.tempId, created.id)
        } else if (m.type === 'delete_item') {
          const realId = tempIdMap.get(m.itemId) ?? m.itemId
          if (realId > 0) {
            await api.deleteGroceryItem(realId)
          }
        } else if (m.type === 'clear_checked') {
          await api.clearCheckedGrocery(m.restockPantry)
        }
        synced++
      } catch (err) {
        // Stop on network failure and keep remaining mutations queued; drop 404 stale items
        const msg = err instanceof Error ? err.message : ''
        if (msg.includes('not found') || msg.includes('404')) {
          synced++
          continue
        }
        remaining.push(...queue.slice(i))
        break
      }
    }

    await saveQueue(remaining)
    if (synced > 0) {
      for (const cb of syncCallbacks) {
        cb()
      }
    }
    return { synced, remaining: remaining.length }
  } finally {
    isSyncing.value = false
  }
}

function registerWindowListeners() {
  if (listenersRegistered || typeof window === 'undefined') return
  listenersRegistered = true

  window.addEventListener('online', () => {
    isOnline.value = true
    void syncPendingMutations()
  })
  window.addEventListener('offline', () => {
    isOnline.value = false
  })
  void loadQueue()
}

export function useOfflineSync(onSynced?: () => void) {
  registerWindowListeners()

  if (onSynced) {
    syncCallbacks.add(onSynced)
  }

  function unregisterCallback() {
    if (onSynced) {
      syncCallbacks.delete(onSynced)
    }
  }

  return {
    isOnline,
    pendingCount,
    isSyncing,
    cacheGrocerySnapshot,
    getCachedGrocerySnapshot,
    enqueueOfflineMutation,
    syncPendingMutations,
    unregisterCallback,
  }
}
