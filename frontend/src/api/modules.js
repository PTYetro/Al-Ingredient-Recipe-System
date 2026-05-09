import http from "./index";

export const authApi = {
  login: (username, password) => http.post("/auth/login", { username, password }),
  register: (data) => http.post("/auth/register", data),
  me: () => http.get("/auth/me"),
};

export const recipeApi = {
  list: (params) => http.get("/recipes", { params }),
  detail: (id) => http.get(`/recipes/${id}`),
  create: (data) => http.post("/recipes", data),
  update: (id, data) => http.put(`/recipes/${id}`, data),
  remove: (id) => http.delete(`/recipes/${id}`),
  approve: (id) => http.post(`/recipes/${id}/approve`),
};

export const recommendApi = {
  byIngredients: (ingredients, limit = 10) =>
    http.post("/recommend/by-ingredients", { ingredients, limit }),
};

export const predictApi = {
  detect: (file) => {
    const fd = new FormData();
    fd.append("file", file);
    return http.post("/predict/detect", fd);
  },
};

export const favoriteApi = {
  list: () => http.get("/favorites"),
  add: (recipeId) => http.post("/favorites", { recipe_id: recipeId }),
  remove: (recipeId) => http.delete(`/favorites/${recipeId}`),
  check: (recipeId) => http.get(`/favorites/check/${recipeId}`),
};

export const cookRecordApi = {
  list: () => http.get("/cook-records"),
  add: (data) => http.post("/cook-records", data),
  remove: (id) => http.delete(`/cook-records/${id}`),
};

export const ingredientApi = {
  list: (params) => http.get("/ingredients", { params }),
  create: (data) => http.post("/ingredients", data),
  remove: (id) => http.delete(`/ingredients/${id}`),
};

export const dashboardApi = {
  stats: () => http.get("/dashboard/stats"),
};

export const trainApi = {
  tasks: (params) => http.get("/train/tasks", { params }),
  create: (data) => http.post("/train/tasks", data),
  detail: (id) => http.get(`/train/tasks/${id}`),
  cancel: (id) => http.post(`/train/tasks/${id}/cancel`),
  remove: (id) => http.delete(`/train/tasks/${id}`),
};

export const datasetApi = {
  list: () => http.get("/datasets"),
  create: (data) => http.post("/datasets", data),
  detail: (id) => http.get(`/datasets/${id}`),
  update: (id, data) => http.put(`/datasets/${id}`, data),
  remove: (id) => http.delete(`/datasets/${id}`),
};

export const modelApi = {
  list: () => http.get("/models"),
  create: (data) => http.post("/models", data),
  activate: (id) => http.post(`/models/${id}/activate`),
  remove: (id) => http.delete(`/models/${id}`),
};

export const userApi = {
  list: () => http.get("/users"),
  updateMe: (data) => http.put("/users/me", data),
  changeRole: (id, role) => http.put(`/users/${id}/role`, { role }),
  remove: (id) => http.delete(`/users/${id}`),
};

export const uploadApi = {
  image: (file, type = "recipe") => {
    const fd = new FormData();
    fd.append("file", file);
    fd.append("type", type);
    return http.post("/upload/image", fd);
  },
};
