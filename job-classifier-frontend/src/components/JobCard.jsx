import { Briefcase, MapPin, Clock, TrendingUp, AlertCircle } from 'lucide-react';
import { formatConfidence, getConfidenceBadgeColor, getStatusBadgeColor } from '../utils/helpers';

const JobCard = ({ job }) => {
  const { raw_job, classification, extracted_data, processing_status, processing_duration_ms } = job;

  return (
    <div className="card hover:border-blue-200 transition-all">
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1">
          <h3 className="text-lg font-bold text-gray-900 mb-1">{raw_job.title}</h3>
          <div className="flex items-center space-x-2 text-sm text-gray-600">
            <Briefcase className="w-4 h-4" />
            <span>{raw_job.company || 'Non spécifié'}</span>
          </div>
        </div>
        
        {classification.needs_human_review && (
          <AlertCircle className="w-5 h-5 text-yellow-500" />
        )}
      </div>

      {/* Classification badges */}
      <div className="flex flex-wrap gap-2 mb-4">
        <span className={`badge ${getConfidenceBadgeColor(classification.domain_confidence)}`}>
          {classification.domain} ({formatConfidence(classification.domain_confidence)})
        </span>
        <span className="badge bg-blue-100 text-blue-800">
          {classification.contract_type}
        </span>
        <span className="badge bg-purple-100 text-purple-800">
          {classification.experience_level}
        </span>
        <span className={`badge ${getStatusBadgeColor(processing_status)}`}>
          {processing_status}
        </span>
      </div>

      {/* Extracted data */}
      <div className="grid grid-cols-2 gap-4 mb-4 text-sm">
        {extracted_data.salary_min && (
          <div className="flex items-center space-x-2">
            <TrendingUp className="w-4 h-4 text-green-600" />
            <span className="text-gray-700">
              {extracted_data.salary_min / 1000}k - {extracted_data.salary_max / 1000}k €
            </span>
          </div>
        )}
        
        {raw_job.location && (
          <div className="flex items-center space-x-2">
            <MapPin className="w-4 h-4 text-blue-600" />
            <span className="text-gray-700">{raw_job.location}</span>
          </div>
        )}
        
        {processing_duration_ms && (
          <div className="flex items-center space-x-2">
            <Clock className="w-4 h-4 text-gray-600" />
            <span className="text-gray-700">{processing_duration_ms.toFixed(0)}ms</span>
          </div>
        )}
      </div>

      {/* Skills */}
      {classification.key_skills.length > 0 && (
        <div>
          <p className="text-xs font-semibold text-gray-500 mb-2">Compétences clés :</p>
          <div className="flex flex-wrap gap-1">
            {classification.key_skills.slice(0, 5).map((skill, idx) => (
              <span key={idx} className="px-2 py-1 bg-gray-100 text-gray-700 text-xs rounded">
                {skill}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Review reasons */}
      {classification.needs_human_review && (
        <div className="mt-4 p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
          <p className="text-xs font-semibold text-yellow-800 mb-1">⚠️ Revue nécessaire :</p>
          <ul className="text-xs text-yellow-700 list-disc list-inside">
            {classification.review_reasons.map((reason, idx) => (
              <li key={idx}>{reason}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

export default JobCard;