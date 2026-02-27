export const extractApiError = (err, fallbackMessage = 'Something went wrong') => {
  if (err?.code === 'ERR_NETWORK' && !err?.response) {
    return 'Backend service is unreachable. Start backend on port 7200 or 7500 and try again.';
  }
  const detail = err?.response?.data?.detail;
  if (typeof detail === 'string') {
    return detail;
  }
  if (detail?.message) {
    return detail.message;
  }
  if (err?.message) {
    return err.message;
  }
  return fallbackMessage;
};
