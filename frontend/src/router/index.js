import { createRouter, createWebHistory } from 'vue-router'
import Home from '../Home.vue'
import TestPage from '../TestPage.vue'
import FinetunePage from '../FinetunePage.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/test',
    name: 'Test',
    component: TestPage
  },
  {
    path: '/finetune',
    name: 'Finetune',
    component: FinetunePage
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router