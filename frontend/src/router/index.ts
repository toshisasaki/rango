import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'planner',
      component: () => import('../views/PlannerView.vue'),
    },
    {
      path: '/recipes',
      name: 'recipes',
      component: () => import('../views/RecipesView.vue'),
    },
    {
      path: '/inventory',
      name: 'inventory',
      component: () => import('../views/InventoryView.vue'),
    },
    {
      path: '/freezer',
      name: 'freezer',
      component: () => import('../views/FreezerView.vue'),
    },
    {
      path: '/grocery',
      name: 'grocery',
      component: () => import('../views/GroceryView.vue'),
    },
    {
      path: '/family',
      name: 'family',
      component: () => import('../views/FamilyView.vue'),
    },
  ],
})

export default router
