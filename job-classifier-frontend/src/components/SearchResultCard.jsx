const SearchResultCard = ({ job, onClick }) => {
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
    <div 
      className="card hover:border-blue-300 transition-all cursor-pointer group relative"
      onClick={() => onClick && onClick(job)}
    >
      {/* Indicateur cliquable */}
      <div className="absolute top-3 right-3 opacity-0 group-hover:opacity-100 transition-opacity">
        <span className="text-xs text-blue-500 bg-blue-50 px-2 py-1 rounded">
          Cliquer pour détails
        </span>
      </div>

      {/* Header */}
      <div className="mb-4">
        <h3 className="text-lg font-bold text-gray-900 mb-1 group-hover:text-blue-600 transition-colors">
          {job.title || 'Titre non disponible'}
        </h3>
        <div className="flex items-center space-x-2 text-sm text-gray-600">
          <span>🏢</span>
          <span>{job.company || 'Non spécifié'}</span>
        </div>
      </div>

      {/* Badges */}
      <div className="flex flex-wrap gap-2 mb-4">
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
      </div>

      {/* Infos */}
      <div className="grid grid-cols-2 gap-3 mb-4 text-sm">
        {job.location && (
          <div className="flex items-center space-x-2">
            <span>📍</span>
            <span className="text-gray-700">{job.location}</span>
          </div>
        )}
        {job.salary_min && (
          <div className="flex items-center space-x-2">
            <span>💰</span>
            <span className="text-gray-700">{job.salary_min}€ - {job.salary_max || '?'}€</span>
          </div>
        )}
      </div>

      {/* Skills */}
      {job.key_skills && job.key_skills.length > 0 && (
        <div className="mb-3">
          <div className="flex flex-wrap gap-1">
            {job.key_skills.slice(0, 5).map((skill, idx) => (
              <span key={idx} className="px-2 py-1 bg-gray-100 text-gray-700 text-xs rounded">
                {skill}
              </span>
            ))}
            {job.key_skills.length > 5 && (
              <span className="px-2 py-1 text-gray-500 text-xs">
                +{job.key_skills.length - 5}
              </span>
            )}
          </div>
        </div>
      )}

      {/* Description tronquée sans surlignage */}
      {job.description && (
        <div className="mt-3 text-sm text-gray-600 line-clamp-3">
          {job.description.substring(0, 200)}...
        </div>
      )}

      {/* Footer */}
      <div className="mt-4 pt-3 border-t border-gray-100 flex items-center justify-between text-xs text-gray-400">
        <span>ID: {job.id?.substring(0, 20)}...</span>
        <span className="text-blue-500 group-hover:underline">Voir les détails →</span>
      </div>
    </div>
  );
};

export default SearchResultCard;