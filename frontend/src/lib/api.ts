import axios from "axios";

const api = axios.create({
  baseURL: "/api/v1",
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("lims_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("lims_token");
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);

export default api;

// Auth
export const authApi = {
  login: (username: string, password: string) => {
    const form = new URLSearchParams();
    form.append("username", username);
    form.append("password", password);
    return api.post<{ access_token: string }>("/auth/login", form, {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });
  },
  register: (data: { username: string; password: string; email: string; full_name: string }) =>
    api.post("/auth/register", data),
  me: () => api.get("/auth/me"),
};

// Samples
export const samplesApi = {
  list: (params?: Record<string, string | number>) => api.get("/samples/", { params }),
  get: (id: string) => api.get(`/samples/${id}`),
  create: (data: Record<string, unknown>) => api.post("/samples/", data),
  update: (id: string, data: Record<string, unknown>) => api.patch(`/samples/${id}`, data),
  getChainOfCustody: (id: string) => api.get(`/samples/${id}/chain-of-custody`),
  addCustodyEvent: (id: string, data: Record<string, unknown>) =>
    api.post(`/samples/${id}/chain-of-custody`, data),
};

// Equipment
export const equipmentApi = {
  list: (params?: Record<string, string | number>) => api.get("/equipment/", { params }),
  get: (id: string) => api.get(`/equipment/${id}`),
  create: (data: Record<string, unknown>) => api.post("/equipment/", data),
  getCalibrations: (id: string) => api.get(`/equipment/${id}/calibrations`),
  addCalibration: (id: string, data: Record<string, unknown>) =>
    api.post(`/equipment/${id}/calibrations`, data),
  getChecks: (id: string) => api.get(`/equipment/${id}/checks`),
  addCheck: (id: string, data: Record<string, unknown>) =>
    api.post(`/equipment/${id}/checks`, data),
  getOverdue: () => api.get("/equipment/scheduling/overdue"),
  getUpcoming: (days?: number) => api.get("/equipment/scheduling/upcoming", { params: { days } }),
  scan: () => api.post("/equipment/scheduling/scan"),
  quarantine: (id: string, reason: string) =>
    api.post(`/equipment/${id}/quarantine`, null, { params: { reason } }),
};

// Tests
export const testsApi = {
  listMethods: () => api.get("/tests/methods"),
  createMethod: (data: Record<string, unknown>) => api.post("/tests/methods", data),
  listRequests: (params?: Record<string, string | number>) => api.get("/tests/requests", { params }),
  createRequest: (data: Record<string, unknown>) => api.post("/tests/requests", data),
  listResults: (requestId: string) => api.get(`/tests/requests/${requestId}/results`),
  addResult: (requestId: string, data: Record<string, unknown>) =>
    api.post(`/tests/requests/${requestId}/results`, data),
};

// Reports
export const reportsApi = {
  list: (params?: Record<string, string | number>) => api.get("/reports/", { params }),
  get: (id: string) => api.get(`/reports/${id}`),
  create: (data: Record<string, unknown>) => api.post("/reports/", data),
  generate: (id: string) => api.post(`/reports/${id}/generate`),
  approve: (id: string) => api.post(`/reports/${id}/approve`),
  release: (id: string) => api.post(`/reports/${id}/release`),
  amend: (id: string, data: { content_markdown: string; change_reason: string }) =>
    api.post(`/reports/${id}/amend`, data),
  getVersions: (id: string) => api.get(`/reports/${id}/versions`),
};

// Personnel
export const personnelApi = {
  list: () => api.get("/personnel/"),
  get: (id: string) => api.get(`/personnel/${id}`),
  create: (data: Record<string, unknown>) => api.post("/personnel/", data),
  addQualification: (id: string, data: Record<string, unknown>) =>
    api.post(`/personnel/${id}/qualifications`, data),
  addTraining: (id: string, data: Record<string, unknown>) =>
    api.post(`/personnel/${id}/training`, data),
};

// Audit
export const auditApi = {
  query: (params?: Record<string, string | number>) => api.get("/audit/", { params }),
  verifyIntegrity: () => api.get("/audit/verify-integrity"),
};

// Nonconformance
export const ncApi = {
  list: (params?: Record<string, string | number>) => api.get("/nonconformances/", { params }),
  get: (id: string) => api.get(`/nonconformances/${id}`),
  create: (data: Record<string, unknown>) => api.post("/nonconformances/", data),
  recordRootCause: (id: string, data: { root_cause: string; impact_assessment: string }) =>
    api.post(`/nonconformances/${id}/root-cause`, data),
  addAction: (id: string, data: Record<string, unknown>) =>
    api.post(`/nonconformances/${id}/actions`, data),
  getActions: (id: string) => api.get(`/nonconformances/${id}/actions`),
  verifyAction: (actionId: string, data: { notes: string; effective: boolean }) =>
    api.post(`/nonconformances/actions/${actionId}/verify`, data),
  close: (id: string) => api.post(`/nonconformances/${id}/close`),
  getOverdueActions: () => api.get("/nonconformances/overdue-actions"),
};

// Proficiency Testing
export const ptApi = {
  list: (params?: Record<string, string | number>) => api.get("/proficiency-testing/", { params }),
  get: (id: string) => api.get(`/proficiency-testing/${id}`),
  create: (data: Record<string, unknown>) => api.post("/proficiency-testing/", data),
  addResult: (id: string, data: Record<string, unknown>) =>
    api.post(`/proficiency-testing/${id}/results`, data),
  getResults: (id: string) => api.get(`/proficiency-testing/${id}/results`),
  checkCompliance: () => api.get("/proficiency-testing/compliance/check"),
  getUnsatisfactory: () => api.get("/proficiency-testing/results/unsatisfactory"),
};
