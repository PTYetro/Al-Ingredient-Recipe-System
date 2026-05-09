import { createRouter, createWebHashHistory } from "vue-router";

const routes = [
  { path: "/login", component: () => import("../views/LoginView.vue"), meta: { public: true } },
  {
    path: "/",
    component: () => import("../layouts/MainLayout.vue"),
    redirect: "/home",
    children: [
      { path: "home", name: "home", component: () => import("../views/HomeView.vue") },
      { path: "detect", name: "detect", component: () => import("../views/DetectView.vue") },
      { path: "recommend", name: "recommend", component: () => import("../views/RecommendView.vue") },
      { path: "recipes", name: "recipes", component: () => import("../views/RecipeListView.vue") },
      { path: "recipes/:id", name: "recipe-detail", component: () => import("../views/RecipeDetailView.vue") },
      { path: "favorites", name: "favorites", component: () => import("../views/FavoriteView.vue") },
      { path: "profile", name: "profile", component: () => import("../views/ProfileView.vue") },
      { path: "dashboard", name: "dashboard", component: () => import("../views/DashboardView.vue"), meta: { roles: ["admin"] } },
      { path: "train", name: "train", component: () => import("../views/TrainView.vue"), meta: { roles: ["admin"] } },
      { path: "dataset", name: "dataset", component: () => import("../views/DatasetView.vue"), meta: { roles: ["admin"] } },
      { path: "model", name: "model", component: () => import("../views/ModelView.vue"), meta: { roles: ["admin"] } },
      { path: "publish", name: "publish", component: () => import("../views/PublishView.vue"), meta: { roles: ["admin", "nutritionist"] } },
    ],
  },
  { path: "/:pathMatch(.*)*", redirect: "/home" },
];

const router = createRouter({
  history: createWebHashHistory(),
  routes,
});

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem("token");
  const userStr = localStorage.getItem("user");
  const user = userStr ? JSON.parse(userStr) : null;
  if (!to.meta.public && !token) {
    return next({ path: "/login", query: { redirect: to.fullPath } });
  }
  if (to.meta.roles && (!user || !to.meta.roles.includes(user.role))) {
    return next("/home");
  }
  next();
});

export default router;
