import { describe, it, expect, vi, beforeEach } from 'vitest'
import { api } from '@/api/client'
import {
  cacheGrocerySnapshot,
  enqueueOfflineMutation,
  getCachedGrocerySnapshot,
  syncPendingMutations,
  useOfflineSync,
} from './useOfflineSync'

describe('useOfflineSync', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it('caches and retrieves grocery snapshots', async () => {
    await cacheGrocerySnapshot({
      items: [],
      stores: [{ id: 1, name: 'Market', icon: '🛒', is_default: true }],
      staples: [],
    })
    const cached = await getCachedGrocerySnapshot()
    expect(cached?.stores).toHaveLength(1)
    expect(cached?.stores[0].name).toBe('Market')
  })

  it('coalesces toggle mutations and replays queue when online', async () => {
    const updateSpy = vi
      .spyOn(api, 'updateGroceryItem')
      .mockResolvedValue({} as never)

    const { pendingCount, isOnline } = useOfflineSync()
    isOnline.value = true

    await enqueueOfflineMutation({ type: 'toggle_check', itemId: 42, isChecked: true })
    await enqueueOfflineMutation({ type: 'toggle_check', itemId: 42, isChecked: false })
    expect(pendingCount.value).toBe(1)

    const result = await syncPendingMutations()
    expect(result.synced).toBe(1)
    expect(result.remaining).toBe(0)
    expect(updateSpy).toHaveBeenCalledTimes(1)
    expect(updateSpy).toHaveBeenCalledWith(42, { is_checked: false })
  })
})
