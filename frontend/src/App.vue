<template>
  <div class="min-h-screen bg-slate-950 text-slate-100 flex flex-col md:flex-row">
    <!-- Navigation Sidebar for Desktop -->
    <aside class="hidden md:flex flex-col w-64 bg-slate-900 border-r border-slate-800 p-4 space-y-6">
      <div class="flex items-center gap-3 px-2">
        <div
          class="w-10 h-10 rounded-xl bg-gradient-to-tr from-emerald-500 to-teal-400 flex items-center justify-center text-slate-950 shadow-lg shadow-emerald-500/20"
        >
          <UtensilsCrossed class="w-5 h-5" />
        </div>
        <div>
          <h1 class="font-bold text-lg text-white tracking-wide">{{ t('app.title') }}</h1>
          <p class="text-xs text-slate-400">{{ t('app.subtitle') }}</p>
        </div>
      </div>

      <nav class="flex-1 space-y-1">
        <RouterLink
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-colors"
          :class="[
            $route.path === item.path
              ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50 border border-transparent',
          ]"
        >
          <component :is="item.icon" class="w-4 h-4 shrink-0" />
          <span>{{ item.label }}</span>
        </RouterLink>
      </nav>

      <!-- Import / Export Trigger -->
      <button
        type="button"
        @click="catalog.openDataTransferModal()"
        class="px-3 py-2 bg-slate-800/40 hover:bg-slate-800 rounded-xl border border-slate-800 text-xs text-slate-300 hover:text-emerald-300 flex items-center justify-between transition-colors cursor-pointer"
      >
        <span class="flex items-center gap-1.5">
          <ArrowDownUp class="w-3.5 h-3.5 text-emerald-400" />
          <span>{{ t('dataTransfer.buttonLabel') }}</span>
        </span>
        <span class="text-[10px] font-mono uppercase text-slate-500">JSON</span>
      </button>

      <!-- Language Selector -->
      <div class="flex items-center justify-between px-3 py-2 bg-slate-800/40 rounded-xl border border-slate-800 text-xs">
        <span class="text-slate-400 flex items-center gap-1.5">
          <Globe class="w-3.5 h-3.5" />
          {{ t('app.language') }}
        </span>
        <select
          v-model="currentLocale"
          @change="changeLocale"
          :aria-label="t('app.language')"
          class="bg-slate-950 border border-slate-700 text-slate-200 rounded-lg px-2 py-1 text-xs focus:outline-none focus:border-emerald-500 cursor-pointer"
        >
          <option value="pt-BR">PT-BR</option>
          <option value="en">EN</option>
        </select>
      </div>

      <!-- Real Connectivity & Offline Sync Status -->
      <button
        type="button"
        @click="handleManualSync"
        :disabled="!isOnline || isSyncing || pendingCount === 0"
        class="px-3 py-2 bg-slate-800/40 rounded-xl border text-xs flex items-center justify-between transition-colors disabled:cursor-default"
        :class="
          !isOnline
            ? 'border-amber-500/40 text-amber-300'
            : pendingCount > 0
              ? 'border-sky-500/40 text-sky-300 hover:bg-slate-800 cursor-pointer'
              : 'border-slate-800 text-slate-400'
        "
      >
        <span class="flex items-center gap-1.5">
          <Wifi v-if="isOnline" class="w-3.5 h-3.5 text-emerald-400" />
          <WifiOff v-else class="w-3.5 h-3.5 text-amber-400" />
          <span v-if="isSyncing">{{ t('common.syncing') }}</span>
          <span v-else-if="!isOnline">{{ t('app.offlinePwaMode') }}</span>
          <span v-else-if="pendingCount > 0">{{ t('common.pendingSync', { count: pendingCount }) }}</span>
          <span v-else>{{ t('app.onlinePwaMode') }}</span>
        </span>
        <span
          class="w-2 h-2 rounded-full"
          :class="!isOnline ? 'bg-amber-400' : pendingCount > 0 ? 'bg-sky-400 animate-pulse' : 'bg-emerald-400'"
        ></span>
      </button>
    </aside>

    <!-- Top bar for Mobile -->
    <header class="md:hidden flex items-center justify-between p-4 bg-slate-900 border-b border-slate-800">
      <div class="flex items-center gap-2.5">
        <div class="w-8 h-8 rounded-lg bg-gradient-to-tr from-emerald-500 to-teal-400 flex items-center justify-center text-slate-950">
          <UtensilsCrossed class="w-4 h-4" />
        </div>
        <span class="font-bold text-slate-100">{{ t('app.title') }}</span>
      </div>
      <div class="flex items-center gap-2">
        <button
          type="button"
          @click="catalog.openDataTransferModal()"
          :aria-label="t('dataTransfer.buttonLabel')"
          :title="t('dataTransfer.buttonLabel')"
          class="p-1.5 rounded-lg bg-slate-950 border border-slate-700 text-emerald-400 hover:bg-slate-800"
        >
          <ArrowDownUp class="w-3.5 h-3.5" />
        </button>
        <select
          v-model="currentLocale"
          @change="changeLocale"
          :aria-label="t('app.language')"
          class="bg-slate-950 border border-slate-700 text-slate-200 rounded-lg px-2 py-1 text-xs"
        >
          <option value="pt-BR">PT</option>
          <option value="en">EN</option>
        </select>
        <span
          class="text-xs px-2 py-1 rounded-lg font-medium flex items-center gap-1"
          :class="isOnline ? 'bg-slate-800 text-emerald-400' : 'bg-amber-500/20 text-amber-300'"
        >
          <Wifi v-if="isOnline" class="w-3 h-3" />
          <WifiOff v-else class="w-3 h-3" />
          {{ isOnline ? t('app.pwaReady') : t('app.pwaOffline') }}
        </span>
      </div>
    </header>

    <!-- Main Content Area -->
    <main class="flex-1 overflow-y-auto pb-20 md:pb-6">
      <RouterView :key="catalog.dataRevision" />
    </main>

    <!-- Bottom Navigation Bar for Mobile -->
    <nav class="md:hidden fixed bottom-0 left-0 right-0 bg-slate-900/95 backdrop-blur-lg border-t border-slate-800 flex justify-around p-1.5 z-40">
      <RouterLink
        v-for="item in navItems"
        :key="item.path"
        :to="item.path"
        class="flex flex-col items-center gap-1 px-2 py-1.5 text-[11px] rounded-lg transition-colors"
        :class="[
          $route.path === item.path
            ? 'text-emerald-400 font-semibold'
            : 'text-slate-400 hover:text-slate-200',
        ]"
      >
        <component :is="item.icon" class="w-5 h-5" />
        <span>{{ item.label }}</span>
      </RouterLink>
    </nav>

    <DataTransferModal
      :is-open="catalog.isDataTransferModalOpen"
      @close="catalog.closeDataTransferModal()"
    />

    <ToastContainer />
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { RouterLink, RouterView, useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import {
  ArrowDownUp,
  BookOpen,
  CalendarDays,
  Globe,
  Package,
  ShoppingCart,
  Snowflake,
  Users,
  UtensilsCrossed,
  Wifi,
  WifiOff,
} from 'lucide-vue-next'
import DataTransferModal from '@/components/DataTransferModal.vue'
import ToastContainer from '@/components/ToastContainer.vue'
import { useOfflineSync } from '@/composables/useOfflineSync'
import { useCatalogStore } from '@/stores/catalogStore'

const { t, locale } = useI18n()
const $route = useRoute()
const currentLocale = ref(locale.value)
const { isOnline, pendingCount, isSyncing, syncPendingMutations } = useOfflineSync()
const catalog = useCatalogStore()

function changeLocale() {
  locale.value = currentLocale.value
  localStorage.setItem('rango_locale', currentLocale.value)
  document.documentElement.lang = currentLocale.value
}

async function handleManualSync() {
  if (!isOnline.value || pendingCount.value === 0) return
  await syncPendingMutations()
}

const navItems = computed(() => [
  { name: 'Planner', label: t('nav.planner'), path: '/', icon: CalendarDays },
  { name: 'Recipes', label: t('nav.recipes'), path: '/recipes', icon: BookOpen },
  { name: 'Grocery', label: t('nav.grocery'), path: '/grocery', icon: ShoppingCart },
  { name: 'Pantry', label: t('nav.pantry'), path: '/inventory', icon: Package },
  { name: 'Freezer', label: t('nav.freezer'), path: '/freezer', icon: Snowflake },
  { name: 'Family', label: t('nav.family'), path: '/family', icon: Users },
])
</script>
