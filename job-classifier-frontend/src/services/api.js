import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const jobAPI = {
  // Traiter une offre
  processJob: async (jobData) => {
    const response = await api.post('/jobs/process', jobData);
    return response.data;
  },

  // Rechercher des offres
  searchJobs: async (params = {}) => {
    const response = await api.get('/jobs/search', { params });
    return response.data;
  },

  // Statistiques
  getStatistics: async () => {
    const response = await api.get('/jobs/stats');
    return response.data;
  },

  // Health check
  healthCheck: async () => {
    const response = await api.get('/health');
    return response.data;
  },

  uploadBulkJobs: async (jobs) => {
    const response = await api.post('/jobs/upload-bulk', { jobs });
    return response.data;
  },

  chatSearch: async (message) => {
    const response = await api.post('/jobs/chat', { message });
    return response.data;
  },

};

export default api;