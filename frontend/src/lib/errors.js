export const extractApiError = (err, fallbackMessage = 'Something went wrong') => {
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
