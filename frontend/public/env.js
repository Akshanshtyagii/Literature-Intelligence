// This file is overwritten at container startup (see Dockerfile entrypoint).
// Local dev can ignore it; default API base URL is same-origin.
window.__ENV__ = {
  API_BASE_URL: "",
};

