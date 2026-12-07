// Formatage de la confiance en pourcentage
export const formatConfidence = (confidence) => {
  return `${(confidence * 100).toFixed(0)}%`;
};

// Badge de couleur selon la confiance
export const getConfidenceBadgeColor = (confidence) => {
  if (confidence >= 0.8) return 'bg-green-100 text-green-800';
  if (confidence >= 0.6) return 'bg-yellow-100 text-yellow-800';
  return 'bg-red-100 text-red-800';
};

// Badge de couleur selon le statut
export const getStatusBadgeColor = (status) => {
  const colors = {
    'classified_auto': 'bg-green-100 text-green-800',
    'needs_review': 'bg-yellow-100 text-yellow-800',
    'validated': 'bg-blue-100 text-blue-800',
    'processing': 'bg-purple-100 text-purple-800',
  };
  return colors[status] || 'bg-gray-100 text-gray-800';
};

// Formater la durée
export const formatDuration = (ms) => {
  if (ms < 1000) return `${ms.toFixed(0)}ms`;
  return `${(ms / 1000).toFixed(1)}s`;
};

// Générer un ID unique
export const generateJobId = () => {
  return `job-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
};