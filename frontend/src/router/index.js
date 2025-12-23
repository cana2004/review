import { createRouter, createWebHistory } from 'vue-router';
import Login from '../components/Login.vue';
import SubmitReview from '../components/SubmitReview.vue';
import AdminReviews from '../components/AdminReviews.vue';

const routes = [
  {
    path: '/',
    name: 'Login',
    component: Login
  },
  {
    path: '/submit',
    name: 'SubmitReview',
    component: SubmitReview
  },
  {
    path: '/admin',
    name: 'AdminReviews',
    component: AdminReviews
  }
]
const router = createRouter({ history: createWebHistory(), routes });
export default router;