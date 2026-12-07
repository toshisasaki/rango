import { defineStore } from 'pinia'
import { ref } from 'vue'
import { api } from '@/api/client'
import type { FamilyMember, FreezerItem, Ingredient, Recipe, Store, Tag } from '@/api/types'

export const useCatalogStore = defineStore('catalog', () => {
  const stores = ref<Store[]>([])
  const recipes = ref<Recipe[]>([])
  const ingredients = ref<Ingredient[]>([])
  const tags = ref<Tag[]>([])
  const familyMembers = ref<FamilyMember[]>([])
  const freezerItems = ref<FreezerItem[]>([])

  const loaded = ref({
    stores: false,
    recipes: false,
    ingredients: false,
    tags: false,
    familyMembers: false,
    freezerItems: false,
  })
  const dataRevision = ref(0)
  const isDataTransferModalOpen = ref(false)

  async function fetchStores(force = false) {
    if (loaded.value.stores && !force) return stores.value
    stores.value = await api.getStores()
    loaded.value.stores = true
    return stores.value
  }

  async function fetchRecipes(force = false) {
    if (loaded.value.recipes && !force) return recipes.value
    recipes.value = await api.getRecipes()
    loaded.value.recipes = true
    return recipes.value
  }

  async function fetchIngredients(force = false) {
    if (loaded.value.ingredients && !force) return ingredients.value
    ingredients.value = await api.getIngredients()
    loaded.value.ingredients = true
    return ingredients.value
  }

  async function fetchTags(force = false) {
    if (loaded.value.tags && !force) return tags.value
    tags.value = await api.getTags()
    loaded.value.tags = true
    return tags.value
  }

  async function fetchFamilyMembers(force = false) {
    if (loaded.value.familyMembers && !force) return familyMembers.value
    familyMembers.value = await api.getFamilyMembers()
    loaded.value.familyMembers = true
    return familyMembers.value
  }

  async function fetchFreezerItems(force = false) {
    if (loaded.value.freezerItems && !force) return freezerItems.value
    freezerItems.value = await api.getFreezerItems()
    loaded.value.freezerItems = true
    return freezerItems.value
  }

  function invalidateAll() {
    loaded.value = {
      stores: false,
      recipes: false,
      ingredients: false,
      tags: false,
      familyMembers: false,
      freezerItems: false,
    }
    dataRevision.value += 1
  }

  function openDataTransferModal() {
    isDataTransferModalOpen.value = true
  }

  function closeDataTransferModal() {
    isDataTransferModalOpen.value = false
  }

  return {
    stores,
    recipes,
    ingredients,
    tags,
    familyMembers,
    freezerItems,
    dataRevision,
    isDataTransferModalOpen,
    fetchStores,
    fetchRecipes,
    fetchIngredients,
    fetchTags,
    fetchFamilyMembers,
    fetchFreezerItems,
    invalidateAll,
    openDataTransferModal,
    closeDataTransferModal,
  }
})
