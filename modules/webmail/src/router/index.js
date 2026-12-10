import { createRouter, createWebHistory } from 'vue-router'
import { getToken } from '@/utils/session'

const routes = [
  {
    path: '/splash',
    name: 'splash',
    component: () => import('@/views/Splash.vue'),
    meta: { public: true }
  },
  {
    path: '/onboarding',
    name: 'onboarding',
    component: () => import('@/views/Onboarding.vue'),
    meta: { public: true }
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/Login.vue'),
    meta: { public: true }
  },
  {
    path: '/register',
    redirect: '/login'
  },
  {
    path: '/forgot',
    redirect: '/login'
  },
  {
    path: '/reset-password',
    redirect: '/login'
  },
  {
    path: '/',
    component: () => import('@/components/AppShell.vue'),
    meta: { requiresAuth: true },
    children: [
      { path: '', name: 'inbox', component: () => import('@/views/Inbox.vue') },
      { path: 'starred', name: 'starred', component: () => import('@/views/Starred.vue') },
      { path: 'folders', name: 'folders', component: () => import('@/views/Folders.vue') },
      { path: 'settings', name: 'settings', component: () => import('@/views/Settings.vue') },
      { path: 'message/:id', name: 'message', component: () => import('@/views/MessageDetail.vue') },
      { path: 'compose', name: 'compose', component: () => import('@/views/Compose.vue') },
      { path: 'accounts', name: 'accounts', component: () => import('@/views/Accounts.vue') },
      { path: 'accounts/add', name: 'accounts-add', component: () => import('@/views/AddAccount.vue') },
      { path: 'oauth/callback', name: 'oauth-callback', component: () => import('@/views/OAuthCallback.vue') }
    ]
  },
  { path: '/:pathMatch(.*)*', redirect: '/splash' }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.PROD ? '/webmail/' : '/'),
  routes
})

router.beforeEach((to, from, next) => {
  const token = getToken()
  if (to.meta.requiresAuth && !token) {
    next('/login')
  } else if (to.meta.public && token && !to.query.timeout_minutes) {
    next('/')
  } else {
    next()
  }
})

export default router
