import { X, MapPin, Briefcase, TrendingUp, Clock, ExternalLink } from 'lucide-react';

const JobDetailModal = ({ job, onClose, searchQuery }) => {
  if (!job) return null;

  // Fonction pour surligner les mots recherchés
  const highlightText = (text, query) => {
    if (!text || !query || query.trim() === '') return text;
    
    const words = query.trim().split(/\s+/);
    let result = text;
    
    words.forEach(word => {
      if (word.length < 2) return; // Ignorer les mots trop courts
      const regex = new RegExp(`(${word})`, 'gi');
      result = result.replace(regex, '%%HIGHLIGHT_START%%$1%%HIGHLIGHT_END%%');
    });
    
    // Convertir les marqueurs en JSX
    const parts = result.split(/(%%HIGHLIGHT_START%%|%%HIGHLIGHT_END%%)/);
    let isHighlighted = false;
    
    return parts.map((part, idx) => {
      if (part === '%%HIGHLIGHT_START%%') {
        isHighlighted = true;
        return null;
      }
      if (part === '%%HIGHLIGHT_END%%') {
        isHighlighted = false;
        return null;
      }
      if (isHighlighted) {
        return (
          <mark key={idx} className="bg-yellow-300 text-yellow-900 px-0.5 rounded">
            {part}
          </mark>
        );
      }
      return part;
    }).filter(Boolean);
  };

  // Formatage confiance
  const confidence = job.domain_confidence 
    ? `${(job.domain_confidence * 100).toFixed(0)}%` 
    : 'N/A';
  
  const confidenceColor = job.domain_confidence >= 0.8 
    ? 'bg-green-100 text-green-800' 
    : job.domain_confidence >= 0.6 
      ? 'bg-yellow-100 text-yellow-800' 
      : 'bg-red-100 text-red-800';

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto">
      {/* Backdrop */}
      <div 
        className="fixed inset-0 bg-black bg-opacity-50 transition-opacity"
        onClick={onClose}
      />
      
      {/* Modal */}
      <div className="flex items-start justify-center min-h-screen pt-8 pb-20 px-4">
        <div className="relative bg-white rounded-2xl shadow-2xl max-w-3xl w-full mx-auto z-50 max-h-[90vh] overflow-y-auto">
          
          {/* Header */}
          <div className="sticky top-0 bg-white border-b border-gray-200 p-6 rounded-t-2xl z-10">
            <div className="flex items-start justify-between">
              <div className="flex-1 pr-4">
                <h2 className="text-2xl font-bold text-gray-900 mb-2">
                  {highlightText(job.title || 'Titre non disponible', searchQuery)}
                </h2>
                <div className="flex items-center space-x-4 text-gray-600">
                  <div className="flex items-center space-x-1">
                    <Briefcase className="w-4 h-4" />
                    <span>{highlightText(job.company || 'Non spécifié', searchQuery)}</span>
                  </div>
                  {job.location && (
                    <div className="flex items-center space-x-1">
                      <MapPin className="w-4 h-4" />
                      <span>{highlightText(job.location, searchQuery)}</span>
                    </div>
                  )}
                </div>
              </div>
              <button
                onClick={onClose}
                className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
              >
                <X className="w-6 h-6 text-gray-600" />
              </button>
            </div>
            
            {/* Badges */}
            <div className="flex flex-wrap gap-2 mt-4">
              {job.domain && (
                <span className={`badge ${confidenceColor}`}>
                  {job.domain} ({confidence})
                </span>
              )}
              {job.contract_type && job.contract_type !== 'Unknown' && (
                <span className="badge bg-blue-100 text-blue-800">
                  {job.contract_type}
                </span>
              )}
              {job.experience_level && job.experience_level !== 'Unknown' && (
                <span className="badge bg-purple-100 text-purple-800">
                  {job.experience_level}
                </span>
              )}
              {job.needs_review === 'true' && (
                <span className="badge bg-yellow-100 text-yellow-800">
                  ⚠️ Revue nécessaire
                </span>
              )}
            </div>
          </div>

          {/* Body */}
          <div className="p-6 space-y-6">
            
            {/* Informations clés */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              {job.salary_min && (
                <div className="p-3 bg-green-50 rounded-lg">
                  <p className="text-xs text-gray-500 mb-1">💰 Salaire</p>
                  <p className="text-sm font-bold text-green-700">
                    {job.salary_min}€ - {job.salary_max || '?'}€
                  </p>
                </div>
              )}
              {job.city && (
                <div className="p-3 bg-blue-50 rounded-lg">
                  <p className="text-xs text-gray-500 mb-1">🏙️ Ville</p>
                  <p className="text-sm font-bold text-blue-700">{job.city}</p>
                </div>
              )}
              {job.remote_policy && (
                <div className="p-3 bg-indigo-50 rounded-lg">
                  <p className="text-xs text-gray-500 mb-1">🏠 Télétravail</p>
                  <p className="text-sm font-bold text-indigo-700">{job.remote_policy}</p>
                </div>
              )}
              {job.domain_confidence && (
                <div className="p-3 bg-purple-50 rounded-lg">
                  <p className="text-xs text-gray-500 mb-1">📊 Confiance IA</p>
                  <p className="text-sm font-bold text-purple-700">{confidence}</p>
                </div>
              )}
            </div>

            {/* Compétences */}
            {job.key_skills && job.key_skills.length > 0 && (
              <div>
                <h3 className="text-lg font-bold text-gray-900 mb-3">🛠️ Compétences détectées</h3>
                <div className="flex flex-wrap gap-2">
                  {job.key_skills.map((skill, idx) => (
                    <span key={idx} className="px-3 py-1.5 bg-blue-100 text-blue-800 text-sm rounded-lg font-medium">
                      {highlightText(skill, searchQuery)}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {job.required_skills && job.required_skills.length > 0 && (
              <div>
                <h3 className="text-lg font-bold text-gray-900 mb-3">📋 Compétences requises</h3>
                <div className="flex flex-wrap gap-2">
                  {job.required_skills.map((skill, idx) => (
                    <span key={idx} className="px-3 py-1.5 bg-gray-100 text-gray-800 text-sm rounded-lg">
                      {highlightText(skill, searchQuery)}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Description complète */}
            {job.description && (
              <div>
                <h3 className="text-lg font-bold text-gray-900 mb-3">📝 Description complète</h3>
                <div className="bg-gray-50 rounded-lg p-4 text-sm text-gray-700 leading-relaxed whitespace-pre-line max-h-96 overflow-y-auto">
                  {highlightText(job.description, searchQuery)}
                </div>
              </div>
            )}

            {/* Métadonnées */}
            <div className="border-t border-gray-200 pt-4">
              <h3 className="text-sm font-bold text-gray-500 mb-3">ℹ️ Métadonnées</h3>
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <span className="text-gray-500">ID :</span>
                  <span className="ml-2 font-mono text-gray-700">{job.id}</span>
                </div>
                <div>
                  <span className="text-gray-500">Statut :</span>
                  <span className="ml-2 text-gray-700">{job.processing_status}</span>
                </div>
                {job.processed_at && (
                  <div>
                    <span className="text-gray-500">Traité le :</span>
                    <span className="ml-2 text-gray-700">
                      {new Date(job.processed_at).toLocaleString('fr-FR')}
                    </span>
                  </div>
                )}
                {job.scraped_at && (
                  <div>
                    <span className="text-gray-500">Scrapé le :</span>
                    <span className="ml-2 text-gray-700">
                      {new Date(job.scraped_at).toLocaleString('fr-FR')}
                    </span>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Footer */}
          <div className="sticky bottom-0 bg-white border-t border-gray-200 p-4 rounded-b-2xl flex justify-end space-x-3">
            <button onClick={onClose} className="btn-secondary">
              Fermer
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default JobDetailModal;