import { createRouter, createWebHistory } from 'vue-router'
import HomePage from '../pages/user/HomePage.vue'
import AdminHomePage from '../pages/admin/AdminHomePage.vue'

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: HomePage },
    { path: '/admin', component: AdminHomePage },
  ],
})
