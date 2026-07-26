<template>
  <div class="min-h-screen bg-slate-950 text-slate-100 flex flex-col md:flex-row">
    <!-- Navigation Sidebar for Desktop -->
    <aside class="hidden md:flex flex-col w-64 bg-slate-900 border-r border-slate-800 p-4 space-y-6">
      <div class="flex items-center gap-3 px-2">
        <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-emerald-500 to-teal-400 flex items-center justify-center text-xl shadow-lg shadow-emerald-500/20">
          🦎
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
          class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors"
          :class="[
            $route.path === item.path
              ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
          ]"
        >
          <span class="text-lg">{{ item.icon }}</span>
          <span>{{ item.label }}</span>
        </RouterLink>
      </nav>

      <!-- Language Selector -->
      <div class="flex items-center justify-between px-3 py-2 bg-slate-800/40 rounded-xl border border-slate-800 text-xs">
        <span class="text-slate-400">🌐 {{ t('app.language') }}</span>
        <select
          v-model="currentLocale"
          @change="changeLocale"
          class="bg-slate-950 border border-slate-700 text-slate-200 rounded px-2 py-1 text-xs focus:outline-none focus:border-emerald-500 cursor-pointer"
        >
          <option value="pt-BR">🇧🇷 Português</option>
          <option value="en">🇺🇸 English</option>
        </select>
      </div>

      <div class="px-3 py-2 bg-slate-800/40 rounded-xl border border-slate-800 text-xs text-slate-400 flex items-center justify-between">
        <span>{{ t('app.offlinePwaMode') }}</span>
        <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
      </div>
    </aside>

    <!-- Top bar for Mobile -->
    <header class="md:hidden flex items-center justify-between p-4 bg-slate-900 border-b border-slate-800">
      <div class="flex items-center gap-2">
        <span class="text-2xl">🦎</span>
        <span class="font-bold text-slate-100">{{ t('app.title') }}</span>
      </div>
      <div class="flex items-center gap-2">
        <select
          v-model="currentLocale"
          @change="changeLocale"
          class="bg-slate-950 border border-slate-700 text-slate-200 rounded px-2 py-1 text-xs"
        >
          <option value="pt-BR">🇧🇷 PT</option>
          <option value="en">🇺🇸 EN</option>
        </select>
        <span class="text-xs px-2 py-1 rounded bg-slate-800 text-emerald-400 font-medium">{{ t('app.pwaReady') }}</span>
      </div>
    </header>

    <!-- Main Content Area -->
    <main class="flex-1 overflow-y-auto pb-20 md:pb-6">
      <RouterView />
    </main>

    <!-- Bottom Navigation Bar for Mobile -->
    <nav class="md:hidden fixed bottom-0 left-0 right-0 bg-slate-900/95 backdrop-blur-lg border-t border-slate-800 flex justify-around p-2 z-50">
      <RouterLink
        v-for="item in navItems"
        :key="item.path"
        :to="item.path"
        class="flex flex-col items-center gap-1 p-2 text-xs transition-colors"
        :class="[
          $route.path === item.path
            ? 'text-emerald-400 font-semibold'
            : 'text-slate-400 hover:text-slate-200'
        ]"
      >
        <span class="text-xl">{{ item.icon }}</span>
        <span>{{ item.label }}</span>
      </RouterLink>
    </nav>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { RouterLink, RouterView, useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'

const { t, locale } = useI18n()
const $route = useRoute()
const currentLocale = ref(locale.value)

function changeLocale() {
  locale.value = currentLocale.value
  localStorage.setItem('rango_locale', currentLocale.value)
}

const navItems = computed(() => [
  { name: 'Planner', label: t('nav.planner'), path: '/', icon: '📅' },
  { name: 'Recipes', label: t('nav.recipes'), path: '/recipes', icon: '📖' },
  { name: 'Grocery', label: t('nav.grocery'), path: '/grocery', icon: '🛒' },
  { name: 'Pantry', label: t('nav.pantry'), path: '/inventory', icon: '🥫' },
  { name: 'Freezer', label: t('nav.freezer'), path: '/freezer', icon: '🧊' },
  { name: 'Family', label: t('nav.family'), path: '/family', icon: '👨‍👩‍👧‍👦' },
])
</script>
