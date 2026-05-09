import axios from "axios";
import { ElMessage } from "element-plus";
import router from "../router";

export const API_ORIGIN = "http://127.0.0.1:5010";
const isFileProtocol = window.location.protocol === "file:";
const isElectron = Boolean(window.electronWindow);
const baseURL = isFileProtocol || isElectron ? `${API_ORIGIN}/api` : "/api";

export function resolveBackendUrl(url) {
  if (!url || /^https?:\/\//i.test(url) || url.startsWith("blob:") || url.startsWith("data:")) {
    return url;
  }
  return isFileProtocol || isElectron ? `${API_ORIGIN}${url.startsWith("/") ? url : `/${url}`}` : url;
}

const http = axios.create({
  baseURL,
  timeout: 30000,
});

http.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

http.interceptors.response.use(
  (resp) => {
    const { code, msg } = resp.data || {};
    if (code !== 200) {
      ElMessage.error(msg || "请求失败");
      return Promise.reject(resp.data);
    }
    return resp.data;
  },
  (err) => {
    const status = err?.response?.status;
    const msg = err?.response?.data?.msg || err.message || "网络异常";
    if (status === 401) {
      localStorage.removeItem("token");
      localStorage.removeItem("user");
      if (router.currentRoute.value.path !== "/login") {
        ElMessage.warning("登录已过期，请重新登录");
        router.push("/login");
      }
    } else if (status === 403) {
      ElMessage.error("权限不足");
    } else {
      ElMessage.error(msg);
    }
    return Promise.reject(err);
  }
);

export default http;
