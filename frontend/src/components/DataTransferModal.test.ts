import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { api } from '@/api/client'
import { i18n } from '@/i18n'
import { useCatalogStore } from '@/stores/catalogStore'
import DataTransferModal from './DataTransferModal.vue'

describe('DataTransferModal', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    i18n.global.locale.value = 'en'
    vi.restoreAllMocks()
  })

  it('shows validation error for malformed JSON', async () => {
    const importSpy = vi.spyOn(api, 'importData')
    const wrapper = mount(DataTransferModal, {
      props: { isOpen: true },
      global: {
        plugins: [createPinia(), i18n],
        stubs: { Teleport: true },
      },
    })

    await wrapper.find('textarea').setValue('{ bad json')
    await wrapper.find('[data-testid="dry-run-btn"]').trigger('click')

    expect(importSpy).not.toHaveBeenCalled()
    expect(wrapper.text()).toContain('Invalid JSON')
  })

  it('runs dry-run preview and then imports, invalidating catalog store', async () => {
    const emptyCounts = { created: 0, updated: 0, skipped: 0 }
    const importSpy = vi
      .spyOn(api, 'importData')
      .mockResolvedValueOnce({
        dry_run: true,
        stores: emptyCounts,
        staples: emptyCounts,
        family_members: emptyCounts,
        tags: emptyCounts,
        pantry: { created: 2, updated: 0, skipped: 0 },
        recipes: emptyCounts,
        freezer: { created: 1, updated: 0, skipped: 0 },
        warnings: [],
      })
      .mockResolvedValueOnce({
        dry_run: false,
        stores: emptyCounts,
        staples: emptyCounts,
        family_members: emptyCounts,
        tags: emptyCounts,
        pantry: { created: 2, updated: 0, skipped: 0 },
        recipes: emptyCounts,
        freezer: { created: 1, updated: 0, skipped: 0 },
        warnings: [],
      })

    const pinia = createPinia()
    setActivePinia(pinia)
    const catalog = useCatalogStore()
    const initialRev = catalog.dataRevision

    const wrapper = mount(DataTransferModal, {
      props: { isOpen: true },
      global: {
        plugins: [pinia, i18n],
        stubs: { Teleport: true },
      },
    })

    const payload = JSON.stringify({
      schema_version: 1,
      pantry: [{ name: 'Olive Oil' }, { name: 'Garlic' }],
      freezer: [{ name: 'Soup', quantity: 2 }],
    })
    await wrapper.find('textarea').setValue(payload)

    await wrapper.find('[data-testid="dry-run-btn"]').trigger('click')

    expect(importSpy).toHaveBeenNthCalledWith(1, {
      data: JSON.parse(payload),
      on_conflict: 'skip',
      missing_ingredient_status: 'out_of_stock',
      dry_run: true,
    })
    expect(catalog.dataRevision).toBe(initialRev)

    await wrapper.find('[data-testid="import-submit-btn"]').trigger('click')

    expect(importSpy).toHaveBeenNthCalledWith(2, {
      data: JSON.parse(payload),
      on_conflict: 'skip',
      missing_ingredient_status: 'out_of_stock',
      dry_run: false,
    })
    expect(catalog.dataRevision).toBe(initialRev + 1)
  })
})
