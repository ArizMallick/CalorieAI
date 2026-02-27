export const isAuthenticated = () => Boolean(localStorage.getItem('token'));

export const clearAuth = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('user_id');
  localStorage.removeItem('user_email');
};
