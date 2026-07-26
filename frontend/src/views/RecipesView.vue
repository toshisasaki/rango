<template>
  <div class="p-4 sm:p-6 space-y-6">
    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-100 flex items-center gap-2">
          <span>📖</span> {{ t('recipes.title') }}
        </h1>
        <p class="text-slate-400 text-sm">{{ t('recipes.subtitle') }}</p>
      </div>
      <button
        @click="openModal()"
        class="flex items-center justify-center gap-2 px-4 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold text-sm rounded-xl shadow-lg shadow-emerald-500/20 transition-all"
      >
        <span>➕</span> {{ t('recipes.newRecipe') }}
      </button>
    </div>

    <!-- Search & Dynamic Filter Tags Bar -->
    <div class="flex flex-col sm:flex-row gap-3">
      <div class="relative flex-1">
        <span class="absolute left-3 top-2.5 text-slate-500">🔍</span>
        <input
          v-model="search"
          type="text"
          :placeholder="t('recipes.searchPlaceholder')"
          class="w-full pl-9 pr-4 py-2 rounded-xl bg-slate-900 border border-slate-800 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-emerald-500"
        />
      </div>

      <!-- Tag Filters with Create & Delete options -->
      <div class="flex items-center gap-1.5 overflow-x-auto pb-1">
        <button
          @click="selectedTagId = null"
          class="px-3 py-1.5 rounded-lg text-xs font-medium border transition-colors whitespace-nowrap"
          :class="selectedTagId === null ? 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200'"
        >
          {{ t('recipes.allTags') }}
        </button>

        <div
          v-for="tag in tags"
          :key="tag.id"
          class="flex items-center rounded-lg border transition-colors whitespace-nowrap group"
          :class="[
            selectedTagId === tag.id
              ? 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30'
              : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200'
          ]"
        >
          <button
            @click="selectedTagId = selectedTagId === tag.id ? null : tag.id"
            class="px-3 py-1.5 text-xs font-medium"
          >
            {{ tag.name }}
          </button>
          <button
            @click.stop="deleteCustomTag(tag)"
            class="pr-2 pl-0 text-[10px] text-slate-500 hover:text-rose-400 opacity-0 group-hover:opacity-100 transition-opacity"
            title="Excluir tag"
          >
            ✕
          </button>
        </div>

        <button
          @click="createNewTag"
          class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-emerald-400 border border-slate-700 whitespace-nowrap"
        >
          {{ t('recipes.addTag') }}
        </button>
      </div>
    </div>

    <!-- Recipe Grid -->
    <div v-if="filteredRecipes.length === 0" class="text-center py-12 bg-slate-900/50 rounded-2xl border border-slate-800">
      <span class="text-4xl">🍳</span>
      <p class="text-slate-400 mt-2 text-sm">{{ t('recipes.noRecipesFound') }}</p>
    </div>

    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
      <div
        v-for="recipe in filteredRecipes"
        :key="recipe.id"
        class="bg-slate-900 border border-slate-800 rounded-2xl p-5 flex flex-col justify-between hover:border-slate-700 transition-all shadow-md group"
      >
        <div class="space-y-3">
          <div class="flex items-start justify-between">
            <h2 class="font-bold text-lg text-slate-100 group-hover:text-emerald-400 transition-colors">
              {{ recipe.title }}
            </h2>
            <div class="flex gap-1">
              <button @click="openModal(recipe)" class="p-1 text-slate-400 hover:text-slate-200 text-xs">✏️</button>
              <button @click="deleteRecipe(recipe.id)" class="p-1 text-slate-400 hover:text-rose-400 text-xs">🗑️</button>
            </div>
          </div>

          <p v-if="recipe.description" class="text-xs text-slate-400 line-clamp-2">
            {{ recipe.description }}
          </p>

          <!-- Times & Prep Info -->
          <div class="flex items-center gap-3 text-xs text-slate-400 font-medium">
            <span v-if="recipe.prep_time_min">⏱️ {{ t('recipes.prep') }}: {{ recipe.prep_time_min }}m</span>
            <span v-if="recipe.cook_time_min">🔥 {{ t('recipes.cook') }}: {{ recipe.cook_time_min }}m</span>
          </div>

          <!-- Tags -->
          <div class="flex flex-wrap gap-1">
            <span
              v-for="tag in recipe.tags"
              :key="tag.id"
              class="px-2 py-0.5 rounded text-[11px] font-medium bg-slate-800 text-slate-300 border border-slate-700"
            >
              {{ tag.name }}
            </span>
          </div>
        </div>

        <!-- Recipe Ingredients snippet -->
        <div class="mt-4 pt-3 border-t border-slate-800/80 text-xs text-slate-400 flex justify-between items-center">
          <span>{{ t('recipes.ingredientsCount', { count: recipe.recipe_ingredients.length }) }}</span>
          <button @click="openModal(recipe)" class="text-emerald-400 hover:underline font-medium">{{ t('recipes.viewEdit') }}</button>
        </div>
      </div>
    </div>

    <!-- Create/Edit Recipe Modal -->
    <div v-if="isModalOpen" class="fixed inset-0 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4 z-50 overflow-y-auto">
      <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6 max-w-2xl w-full shadow-2xl space-y-5 my-8">
        <div class="flex justify-between items-center border-b border-slate-800 pb-3">
          <h2 class="text-xl font-bold text-slate-100">{{ editingRecipeId ? t('recipes.editTitle') : t('recipes.createTitle') }}</h2>
          <button @click="closeModal" class="text-slate-400 hover:text-slate-200 text-xl font-bold">✕</button>
        </div>

        <!-- Form fields -->
        <div class="space-y-4">
          <div>
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">{{ t('recipes.fieldTitle') }}</label>
            <input
              v-model="form.title"
              type="text"
              :placeholder="t('recipes.titlePlaceholder')"
              class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
            />
          </div>

          <div>
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">{{ t('recipes.fieldDescription') }}</label>
            <input
              v-model="form.description"
              type="text"
              :placeholder="t('recipes.descPlaceholder')"
              class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
            />
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">{{ t('recipes.prepTime') }}</label>
              <input
                v-model.number="form.prep_time_min"
                type="number"
                min="0"
                class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
              />
            </div>
            <div>
              <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">{{ t('recipes.cookTime') }}</label>
              <input
                v-model.number="form.cook_time_min"
                type="number"
                min="0"
                class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
              />
            </div>
          </div>

          <!-- Dynamic Tags Selection in Modal -->
          <div>
            <div class="flex justify-between items-center mb-1">
              <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider">{{ t('recipes.audienceTags') }}</label>
              <button @click="createNewTag" type="button" class="text-xs text-emerald-400 hover:underline font-semibold">
                {{ t('recipes.addTag') }}
              </button>
            </div>

            <div class="flex flex-wrap gap-2">
              <button
                v-for="tag in tags"
                :key="tag.id"
                type="button"
                @click="toggleTag(tag.id)"
                class="px-3 py-1 rounded-lg text-xs font-medium border transition-colors"
                :class="[
                  form.tag_ids.includes(tag.id)
                    ? 'bg-emerald-500/20 text-emerald-400 border-emerald-500'
                    : 'bg-slate-950 text-slate-400 border-slate-800 hover:text-slate-200'
                ]"
              >
                {{ tag.name }}
              </button>
            </div>
          </div>

          <!-- Ingredient list mapping -->
          <div class="space-y-2">
            <div class="flex justify-between items-center">
              <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider">{{ t('recipes.ingredientsMapping') }}</label>
              <button @click="addIngredientRow" type="button" class="text-xs font-semibold text-emerald-400 hover:underline">
                {{ t('recipes.addIngredientRow') }}
              </button>
            </div>

            <div v-for="(row, idx) in form.ingredients" :key="idx" class="flex gap-2 items-center">
              <select
                v-model="row.ingredient_id"
                class="flex-1 px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
              >
                <option :value="0" disabled>{{ t('recipes.selectIngredientPlaceholder') }}</option>
                <option v-for="ing in allIngredients" :key="ing.id" :value="ing.id">
                  {{ ing.name }} ({{ ing.category }})
                </option>
              </select>

              <input
                v-model="row.display_amount"
                type="text"
                :placeholder="t('recipes.amountPlaceholder')"
                class="w-40 px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
              />

              <button @click="removeIngredientRow(idx)" type="button" class="p-2 text-slate-400 hover:text-rose-400 text-sm">
                ✕
              </button>
            </div>
          </div>

          <!-- Instructions (Markdown) -->
          <div>
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">{{ t('recipes.instructions') }}</label>
            <textarea
              v-model="form.instructions"
              rows="4"
              :placeholder="t('recipes.instructionsPlaceholder')"
              class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500 font-mono"
            ></textarea>
          </div>
        </div>

        <div class="flex justify-end gap-3 border-t border-slate-800 pt-4">
          <button @click="closeModal" type="button" class="px-4 py-2 rounded-xl text-sm font-medium text-slate-400 bg-slate-800/40">
            {{ t('planner.cancel') }}
          </button>
          <button @click="saveRecipe" type="button" class="px-5 py-2 rounded-xl text-sm font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950 shadow-lg shadow-emerald-500/20">
            {{ t('recipes.saveRecipe') }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import type { Recipe, Tag, Ingredient } from '@/api/types'
import { api } from '@/api/client'

const { t } = useI18n()

const recipes = ref<Recipe[]>([])
const tags = ref<Tag[]>([])
const allIngredients = ref<Ingredient[]>([])

const search = ref('')
const selectedTagId = ref<number | null>(null)

const isModalOpen = ref(false)
const editingRecipeId = ref<number | null>(null)

const form = ref({
  title: '',
  description: '',
  prep_time_min: 0,
  cook_time_min: 0,
  instructions: '',
  tag_ids: [] as number[],
  ingredients: [] as { ingredient_id: number; display_amount: string }[],
})

const filteredRecipes = computed(() => {
  return recipes.value.filter((r) => {
    const matchesSearch = !search.value || r.title.toLowerCase().includes(search.value.toLowerCase())
    const matchesTag = selectedTagId.value === null || r.tags.some((t) => t.id === selectedTagId.value)
    return matchesSearch && matchesTag
  })
})

onMounted(async () => {
  await loadData()
})

async function loadData() {
  const [rList, tList, iList] = await Promise.all([
    api.getRecipes(),
    api.getTags(),
    api.getIngredients(),
  ])
  recipes.value = rList
  tags.value = tList
  allIngredients.value = iList
}

async function createNewTag() {
  const name = prompt(t('recipes.newTagPrompt'))
  if (name && name.trim()) {
    try {
      await api.createTag({ name: name.trim() })
      tags.value = await api.getTags()
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to create tag')
    }
  }
}

async function deleteCustomTag(tag: Tag) {
  if (confirm(t('recipes.deleteTagConfirm', { name: tag.name }))) {
    await api.deleteTag(tag.id)
    if (selectedTagId.value === tag.id) {
      selectedTagId.value = null
    }
    await loadData()
  }
}

function openModal(recipe?: Recipe) {
  if (recipe) {
    editingRecipeId.value = recipe.id
    form.value = {
      title: recipe.title,
      description: recipe.description || '',
      prep_time_min: recipe.prep_time_min || 0,
      cook_time_min: recipe.cook_time_min || 0,
      instructions: recipe.instructions || '',
      tag_ids: recipe.tags.map((t) => t.id),
      ingredients: recipe.recipe_ingredients.map((ri) => ({
        ingredient_id: ri.ingredient_id,
        display_amount: ri.display_amount || '',
      })),
    }
  } else {
    editingRecipeId.value = null
    form.value = {
      title: '',
      description: '',
      prep_time_min: 0,
      cook_time_min: 0,
      instructions: '',
      tag_ids: [],
      ingredients: [],
    }
  }
  isModalOpen.value = true
}

function closeModal() {
  isModalOpen.value = false
}

function toggleTag(tagId: number) {
  const idx = form.value.tag_ids.indexOf(tagId)
  if (idx > -1) {
    form.value.tag_ids.splice(idx, 1)
  } else {
    form.value.tag_ids.push(tagId)
  }
}

function addIngredientRow() {
  form.value.ingredients.push({ ingredient_id: 0, display_amount: '' })
}

function removeIngredientRow(idx: number) {
  form.value.ingredients.splice(idx, 1)
}

async function saveRecipe() {
  if (!form.value.title.trim()) {
    alert(t('recipes.enterTitleAlert'))
    return
  }

  const payload = {
    ...form.value,
    ingredients: form.value.ingredients.filter((i) => i.ingredient_id > 0),
  }

  if (editingRecipeId.value) {
    await api.updateRecipe(editingRecipeId.value, payload)
  } else {
    await api.createRecipe(payload)
  }

  closeModal()
  await loadData()
}

async function deleteRecipe(id: number) {
  if (confirm(t('recipes.deleteConfirm'))) {
    await api.deleteRecipe(id)
    await loadData()
  }
}
</script>
