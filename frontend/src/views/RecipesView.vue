<template>
  <div class="p-4 sm:p-6 space-y-6">
    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-100 flex items-center gap-2.5">
          <BookOpen class="w-6 h-6 text-emerald-400" />
          <span>{{ t('recipes.title') }}</span>
        </h1>
        <p class="text-slate-400 text-sm mt-0.5">{{ t('recipes.subtitle') }}</p>
      </div>
      <div class="flex flex-wrap items-center gap-2 self-start">
        <button
          type="button"
          @click="catalog.openDataTransferModal()"
          class="flex items-center justify-center gap-2 px-3.5 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-100 font-semibold text-sm rounded-xl border border-slate-700 transition-colors"
        >
          <Upload class="w-4 h-4 text-emerald-400" />
          <span>{{ t('bulkAdd.importJsonBtn') }}</span>
        </button>

        <button
          type="button"
          @click="openModal()"
          class="flex items-center justify-center gap-2 px-4 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold text-sm rounded-xl shadow-lg shadow-emerald-500/20 transition-all"
        >
          <Plus class="w-4 h-4" />
          <span>{{ t('recipes.newRecipe') }}</span>
        </button>
      </div>
    </div>

    <!-- Search & Dynamic Filter Tags Bar -->
    <div class="flex flex-col sm:flex-row gap-3">
      <div class="relative flex-1">
        <Search class="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
        <input
          v-model="search"
          type="text"
          :placeholder="t('recipes.searchPlaceholder')"
          class="w-full pl-9 pr-4 py-2 rounded-xl bg-slate-900 border border-slate-800 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-emerald-500"
        />
      </div>

      <!-- Tag Filters -->
      <div class="flex items-center gap-1.5 overflow-x-auto pb-1">
        <button
          type="button"
          @click="selectedTagId = null"
          class="px-3 py-1.5 rounded-lg text-xs font-medium border transition-colors whitespace-nowrap"
          :class="
            selectedTagId === null
              ? 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30'
              : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200'
          "
        >
          {{ t('recipes.allTags') }}
        </button>

        <div
          v-for="tag in catalog.tags"
          :key="tag.id"
          class="flex items-center rounded-lg border transition-colors whitespace-nowrap group"
          :class="[
            selectedTagId === tag.id
              ? 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30'
              : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200',
          ]"
        >
          <button
            type="button"
            @click="selectedTagId = selectedTagId === tag.id ? null : tag.id"
            class="px-3 py-1.5 text-xs font-medium"
          >
            {{ tag.name }}
          </button>
          <button
            type="button"
            @click.stop="tagToDelete = tag"
            class="pr-2 pl-0.5 py-1.5 text-slate-400 hover:text-rose-400 sm:opacity-0 sm:group-hover:opacity-100 focus:opacity-100 transition-opacity"
            :aria-label="t('recipes.deleteTagLabel')"
            :title="t('recipes.deleteTagLabel')"
          >
            <X class="w-3 h-3" />
          </button>
        </div>

        <button
          type="button"
          @click="openTagModal"
          class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-emerald-400 border border-slate-700 whitespace-nowrap flex items-center gap-1"
        >
          <TagIcon class="w-3.5 h-3.5" />
          <span>{{ t('recipes.addTag') }}</span>
        </button>
      </div>
    </div>

    <!-- Loading / Empty -->
    <div v-if="isLoading" class="text-center py-12 text-slate-400 text-sm">
      {{ t('common.loading') }}
    </div>

    <div
      v-else-if="filteredRecipes.length === 0"
      class="text-center py-12 bg-slate-900/50 rounded-2xl border border-slate-800 space-y-2"
    >
      <ChefHat class="w-10 h-10 text-slate-600 mx-auto" />
      <p class="text-slate-400 text-sm">{{ t('recipes.noRecipesFound') }}</p>
    </div>

    <!-- Recipe Grid -->
    <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
      <div
        v-for="recipe in filteredRecipes"
        :key="recipe.id"
        class="bg-slate-900 border border-slate-800 rounded-2xl p-5 flex flex-col justify-between hover:border-slate-700 transition-all shadow-md group"
      >
        <div class="space-y-3">
          <div class="flex items-start justify-between gap-2">
            <button
              type="button"
              @click="viewingRecipe = recipe"
              class="text-left font-bold text-lg text-slate-100 group-hover:text-emerald-400 transition-colors"
            >
              {{ recipe.title }}
            </button>
            <div class="flex gap-1 shrink-0">
              <button
                type="button"
                @click="openModal(recipe)"
                class="p-1.5 rounded-lg text-slate-400 hover:text-slate-100 hover:bg-slate-800"
                :aria-label="t('common.edit')"
              >
                <Pencil class="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                @click="recipeToDelete = recipe"
                class="p-1.5 rounded-lg text-slate-400 hover:text-rose-400 hover:bg-slate-800"
                :aria-label="t('common.delete')"
              >
                <Trash2 class="w-3.5 h-3.5" />
              </button>
            </div>
          </div>

          <p v-if="recipe.description" class="text-xs text-slate-400 line-clamp-2">
            {{ recipe.description }}
          </p>

          <!-- Times -->
          <div class="flex items-center gap-3 text-xs text-slate-400 font-medium">
            <span v-if="recipe.prep_time_min" class="inline-flex items-center gap-1">
              <Clock class="w-3.5 h-3.5 text-emerald-400" />
              {{ t('recipes.prep') }}: {{ recipe.prep_time_min }}m
            </span>
            <span v-if="recipe.cook_time_min" class="inline-flex items-center gap-1">
              <Flame class="w-3.5 h-3.5 text-amber-400" />
              {{ t('recipes.cook') }}: {{ recipe.cook_time_min }}m
            </span>
          </div>

          <!-- Tags -->
          <div v-if="recipe.tags.length > 0" class="flex flex-wrap gap-1">
            <span
              v-for="tag in recipe.tags"
              :key="tag.id"
              class="px-2 py-0.5 rounded text-[11px] font-medium bg-slate-800 text-slate-300 border border-slate-700"
            >
              {{ tag.name }}
            </span>
          </div>
        </div>

        <!-- Footer -->
        <div class="mt-4 pt-3 border-t border-slate-800/80 text-xs text-slate-400 flex justify-between items-center">
          <span>{{ t('recipes.ingredientsCount', { count: recipe.recipe_ingredients.length }) }}</span>
          <div class="flex items-center gap-3">
            <button
              type="button"
              @click="viewingRecipe = recipe"
              class="text-emerald-400 hover:underline font-medium flex items-center gap-1"
            >
              <Eye class="w-3.5 h-3.5" />
              <span>{{ t('recipes.view') }}</span>
            </button>
            <button
              type="button"
              @click="openModal(recipe)"
              class="text-slate-300 hover:text-white hover:underline font-medium"
            >
              {{ t('recipes.viewEdit') }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Read-Only Recipe Cooking Detail Modal -->
    <BaseModal
      :is-open="Boolean(viewingRecipe)"
      :title="viewingRecipe?.title || t('recipes.cookingViewTitle')"
      :subtitle="viewingRecipe?.description || undefined"
      size="xl"
      @close="viewingRecipe = null"
    >
      <div v-if="viewingRecipe" class="space-y-5 max-h-[65vh] overflow-y-auto pr-1">
        <div class="flex flex-wrap items-center gap-3 text-xs text-slate-300">
          <span
            v-if="viewingRecipe.prep_time_min"
            class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-800 border border-slate-700"
          >
            <Clock class="w-3.5 h-3.5 text-emerald-400" />
            {{ t('recipes.prep') }}: {{ viewingRecipe.prep_time_min }}m
          </span>
          <span
            v-if="viewingRecipe.cook_time_min"
            class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-800 border border-slate-700"
          >
            <Flame class="w-3.5 h-3.5 text-amber-400" />
            {{ t('recipes.cook') }}: {{ viewingRecipe.cook_time_min }}m
          </span>
          <span
            v-for="tag in viewingRecipe.tags"
            :key="tag.id"
            class="px-2 py-1 rounded-lg bg-emerald-500/10 text-emerald-300 border border-emerald-500/20"
          >
            {{ tag.name }}
          </span>
        </div>

        <!-- Ingredients list -->
        <div class="space-y-2">
          <h3 class="text-xs font-bold uppercase tracking-wider text-slate-400">
            {{ t('recipes.ingredientsMapping') }}
          </h3>
          <p v-if="viewingRecipe.recipe_ingredients.length === 0" class="text-xs text-slate-500">
            {{ t('recipes.noIngredients') }}
          </p>
          <ul v-else class="grid grid-cols-1 sm:grid-cols-2 gap-1.5">
            <li
              v-for="ri in viewingRecipe.recipe_ingredients"
              :key="ri.ingredient_id"
              class="flex items-center justify-between px-3 py-2 rounded-xl bg-slate-950/70 border border-slate-800 text-sm"
            >
              <span class="text-slate-100 font-medium">{{ ri.ingredient?.name }}</span>
              <span v-if="ri.display_amount" class="text-xs text-emerald-400 font-medium">
                {{ ri.display_amount }}
              </span>
            </li>
          </ul>
        </div>

        <!-- Rendered Markdown Instructions -->
        <div class="space-y-2">
          <h3 class="text-xs font-bold uppercase tracking-wider text-slate-400">
            {{ t('recipes.instructions') }}
          </h3>
          <div
            v-if="viewingRecipe.instructions"
            class="p-4 rounded-xl bg-slate-950/70 border border-slate-800"
            v-html="renderSafeMarkdown(viewingRecipe.instructions)"
          />
          <p v-else class="text-xs text-slate-500">{{ t('recipes.noInstructions') }}</p>
        </div>
      </div>

      <template #footer>
        <button
          type="button"
          @click="editFromViewing"
          class="px-4 py-2 rounded-xl text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 flex items-center gap-1.5"
        >
          <Pencil class="w-3.5 h-3.5" />
          <span>{{ t('common.edit') }}</span>
        </button>
        <button
          type="button"
          @click="viewingRecipe = null"
          class="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950"
        >
          {{ t('common.close') }}
        </button>
      </template>
    </BaseModal>

    <!-- Create / Edit Recipe Modal -->
    <BaseModal
      :is-open="isModalOpen"
      :title="editingRecipeId ? t('recipes.editTitle') : t('recipes.createTitle')"
      size="xl"
      @close="closeModal"
    >
      <div class="space-y-4 max-h-[65vh] overflow-y-auto pr-1">
        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('recipes.fieldTitle') }}
          </label>
          <input
            v-model="form.title"
            type="text"
            :placeholder="t('recipes.titlePlaceholder')"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          />
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('recipes.fieldDescription') }}
          </label>
          <input
            v-model="form.description"
            type="text"
            :placeholder="t('recipes.descPlaceholder')"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          />
        </div>

        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
              {{ t('recipes.prepTime') }}
            </label>
            <input
              v-model.number="form.prep_time_min"
              type="number"
              min="0"
              class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
            />
          </div>
          <div>
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
              {{ t('recipes.cookTime') }}
            </label>
            <input
              v-model.number="form.cook_time_min"
              type="number"
              min="0"
              class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
            />
          </div>
        </div>

        <!-- Tags Selection -->
        <div>
          <div class="flex justify-between items-center mb-1">
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider">
              {{ t('recipes.audienceTags') }}
            </label>
            <button
              type="button"
              @click="openTagModal"
              class="text-xs text-emerald-400 hover:underline font-semibold flex items-center gap-1"
            >
              <Plus class="w-3 h-3" />
              <span>{{ t('recipes.addTag') }}</span>
            </button>
          </div>

          <div class="flex flex-wrap gap-2">
            <button
              v-for="tag in catalog.tags"
              :key="tag.id"
              type="button"
              @click="toggleTag(tag.id)"
              class="px-3 py-1 rounded-lg text-xs font-medium border transition-colors"
              :class="[
                form.tag_ids.includes(tag.id)
                  ? 'bg-emerald-500/20 text-emerald-400 border-emerald-500'
                  : 'bg-slate-950 text-slate-400 border-slate-800 hover:text-slate-200',
              ]"
            >
              {{ tag.name }}
            </button>
          </div>
        </div>

        <!-- Ingredient list mapping -->
        <div class="space-y-2">
          <div class="flex justify-between items-center">
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider">
              {{ t('recipes.ingredientsMapping') }}
            </label>
            <button
              type="button"
              @click="addIngredientRow"
              class="text-xs font-semibold text-emerald-400 hover:underline flex items-center gap-1"
            >
              <Plus class="w-3 h-3" />
              <span>{{ t('recipes.addIngredientRow') }}</span>
            </button>
          </div>

          <div v-for="(row, idx) in form.ingredients" :key="idx" class="flex gap-2 items-center">
            <select
              v-model="row.ingredient_id"
              class="flex-1 px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
            >
              <option :value="0" disabled>{{ t('recipes.selectIngredientPlaceholder') }}</option>
              <option v-for="ing in catalog.ingredients" :key="ing.id" :value="ing.id">
                {{ ing.name }} ({{ getCategoryLabel(ing.category, t) }})
              </option>
            </select>

            <input
              v-model="row.display_amount"
              type="text"
              :placeholder="t('recipes.amountPlaceholder')"
              class="w-36 sm:w-40 px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
            />

            <button
              type="button"
              @click="removeIngredientRow(idx)"
              class="p-2 text-slate-400 hover:text-rose-400 rounded-lg hover:bg-slate-800"
              :aria-label="t('common.delete')"
            >
              <X class="w-4 h-4" />
            </button>
          </div>
        </div>

        <!-- Instructions (Markdown) -->
        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('recipes.instructions') }}
          </label>
          <textarea
            v-model="form.instructions"
            rows="4"
            :placeholder="t('recipes.instructionsPlaceholder')"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500 font-mono"
          ></textarea>
        </div>
      </div>

      <template #footer>
        <button
          type="button"
          @click="closeModal"
          class="px-4 py-2 rounded-xl text-sm font-medium text-slate-300 bg-slate-800 hover:bg-slate-700"
        >
          {{ t('common.cancel') }}
        </button>
        <button
          type="button"
          @click="saveRecipe"
          class="px-5 py-2 rounded-xl text-sm font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950 shadow-lg shadow-emerald-500/20"
        >
          {{ t('recipes.saveRecipe') }}
        </button>
      </template>
    </BaseModal>

    <!-- Create Tag Modal -->
    <BaseModal
      :is-open="isTagModalOpen"
      :title="t('recipes.newTagTitle')"
      size="sm"
      @close="isTagModalOpen = false"
    >
      <input
        v-model="newTagName"
        type="text"
        :placeholder="t('recipes.newTagPlaceholder')"
        @keyup.enter="createNewTag"
        class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
      />
      <template #footer>
        <button
          type="button"
          @click="isTagModalOpen = false"
          class="px-4 py-2 rounded-xl text-xs font-medium text-slate-300 bg-slate-800 hover:bg-slate-700"
        >
          {{ t('common.cancel') }}
        </button>
        <button
          type="button"
          @click="createNewTag"
          class="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950"
        >
          {{ t('common.save') }}
        </button>
      </template>
    </BaseModal>

    <!-- Delete Recipe Confirmation -->
    <ConfirmDialog
      :is-open="Boolean(recipeToDelete)"
      :title="t('common.confirmDeleteTitle')"
      :message="t('recipes.deleteConfirm', { title: recipeToDelete?.title || '' })"
      :confirm-label="t('common.delete')"
      danger
      @cancel="recipeToDelete = null"
      @confirm="executeDeleteRecipe"
    />

    <!-- Delete Tag Confirmation -->
    <ConfirmDialog
      :is-open="Boolean(tagToDelete)"
      :title="t('common.confirmDeleteTitle')"
      :message="t('recipes.deleteTagConfirm', { name: tagToDelete?.name || '' })"
      :confirm-label="t('common.delete')"
      danger
      @cancel="tagToDelete = null"
      @confirm="executeDeleteTag"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import {
  BookOpen,
  ChefHat,
  Clock,
  Eye,
  Flame,
  Pencil,
  Plus,
  Search,
  Tag as TagIcon,
  Trash2,
  Upload,
  X,
} from 'lucide-vue-next'
import type { Recipe, Tag } from '@/api/types'
import { api } from '@/api/client'
import BaseModal from '@/components/BaseModal.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import { useToast } from '@/composables/useToast'
import { useCatalogStore } from '@/stores/catalogStore'
import { getCategoryLabel } from '@/utils/categories'
import { renderSafeMarkdown } from '@/utils/markdown'

const { t } = useI18n()
const toast = useToast()
const catalog = useCatalogStore()

const isLoading = ref(false)
const search = ref('')
const selectedTagId = ref<number | null>(null)

const viewingRecipe = ref<Recipe | null>(null)
const isModalOpen = ref(false)
const editingRecipeId = ref<number | null>(null)

const isTagModalOpen = ref(false)
const newTagName = ref('')

const recipeToDelete = ref<Recipe | null>(null)
const tagToDelete = ref<Tag | null>(null)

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
  return catalog.recipes.filter((r) => {
    const matchesSearch =
      !search.value || r.title.toLowerCase().includes(search.value.toLowerCase())
    const matchesTag =
      selectedTagId.value === null || r.tags.some((tag) => tag.id === selectedTagId.value)
    return matchesSearch && matchesTag
  })
})

onMounted(async () => {
  await loadData()
})

async function loadData(force = false) {
  isLoading.value = true
  try {
    await Promise.all([
      catalog.fetchRecipes(force),
      catalog.fetchTags(force),
      catalog.fetchIngredients(force),
    ])
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  } finally {
    isLoading.value = false
  }
}

function openTagModal() {
  newTagName.value = ''
  isTagModalOpen.value = true
}

async function createNewTag() {
  const name = newTagName.value.trim()
  if (!name) return
  try {
    await api.createTag({ name })
    isTagModalOpen.value = false
    toast.success(t('recipes.tagCreated'))
    await catalog.fetchTags(true)
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

async function executeDeleteTag() {
  const target = tagToDelete.value
  if (!target) return
  tagToDelete.value = null
  try {
    await api.deleteTag(target.id)
    if (selectedTagId.value === target.id) {
      selectedTagId.value = null
    }
    toast.success(t('recipes.tagDeleted'))
    await loadData(true)
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

function editFromViewing() {
  const target = viewingRecipe.value
  viewingRecipe.value = null
  if (target) {
    openModal(target)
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
      tag_ids: recipe.tags.map((tag) => tag.id),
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
    toast.error(t('recipes.enterTitleAlert'))
    return
  }

  const payload = {
    ...form.value,
    title: form.value.title.trim(),
    prep_time_min: Math.max(0, form.value.prep_time_min || 0),
    cook_time_min: Math.max(0, form.value.cook_time_min || 0),
    ingredients: form.value.ingredients.filter((i) => i.ingredient_id > 0),
  }

  try {
    if (editingRecipeId.value) {
      await api.updateRecipe(editingRecipeId.value, payload)
    } else {
      await api.createRecipe(payload)
    }
    toast.success(t('recipes.recipeSaved'))
    closeModal()
    await catalog.fetchRecipes(true)
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

async function executeDeleteRecipe() {
  const target = recipeToDelete.value
  if (!target) return
  recipeToDelete.value = null
  try {
    await api.deleteRecipe(target.id)
    toast.success(t('recipes.recipeDeleted'))
    await catalog.fetchRecipes(true)
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}
</script>
