import { mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { describe, it, expect } from 'vitest'
import { createRouter, createMemoryHistory } from 'vue-router'
import { i18n } from './i18n'
import App from './App.vue'

const router = createRouter({
  history: createMemoryHistory(),
  routes: [
    { path: '/', component: { template: '<div>Planner</div>' } },
    { path: '/recipes', component: { template: '<div>Recipes</div>' } },
    { path: '/grocery', component: { template: '<div>Grocery</div>' } },
    { path: '/inventory', component: { template: '<div>Inventory</div>' } },
    { path: '/freezer', component: { template: '<div>Freezer</div>' } },
    { path: '/family', component: { template: '<div>Family</div>' } },
  ],
})

describe('App.vue', () => {
  it('renders application title and navigation links', async () => {
    router.push('/')
    await router.isReady()
    const wrapper = mount(App, {
      global: {
        plugins: [createPinia(), router, i18n],
      },
    })
    expect(wrapper.text()).toContain('Rango')
    expect(wrapper.findAll('a').length).toBeGreaterThanOrEqual(6)
  })
})
