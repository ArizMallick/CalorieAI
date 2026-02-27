import axios from 'axios';

const fallbackApiBases = (() => {
  const configured = import.meta.env.VITE_API_URL;
  const defaults = ['/api', 'http://localhost:7200', 'http://localhost:7500'];
  if (configured) {
    return [configured, ...defaults.filter((u) => u !== configured)];
  }
  return defaults;
})();

let activeApiBase = fallbackApiBases[0];

const api = axios.create({
  baseURL: activeApiBase,
});

const switchToNextBase = () => {
  const currentIdx = fallbackApiBases.indexOf(activeApiBase);
  if (currentIdx >= 0 && currentIdx < fallbackApiBases.length - 1) {
    activeApiBase = fallbackApiBases[currentIdx + 1];
    api.defaults.baseURL = activeApiBase;
    return true;
  }
  return false;
};

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config || {};
    const isNetworkError = error.code === 'ERR_NETWORK' && !error.response;

    if (isNetworkError && !originalRequest._apiRetried) {
      const switched = switchToNextBase();
      if (switched) {
        originalRequest._apiRetried = true;
        originalRequest.baseURL = activeApiBase;
        return api.request(originalRequest);
      }
    }
    return Promise.reject(error);
  }
);

export const getActiveApiBase = () => activeApiBase;

export default api;
