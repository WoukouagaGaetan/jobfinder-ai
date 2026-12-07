import { useState } from 'react';
import JobCard from '../components/jobcard';
import JobForm from '../components/JobForm';
import { jobAPI } from '../services/api';
import { Loader2, CheckCircle, XCircle } from 'lucide-react';

const Process = () => {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (jobData) => {
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const processedJob = await jobAPI.processJob(jobData);
      setResult(processedJob);
    } catch (err) {
      console.error('Error processing job:', err);
      setError(err.response?.data?.detail || 'Erreur lors du traitement de l\'offre');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="text-center mb-12">
        <h1 className="text-4xl font-bold mb-4 bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
          Traiter une offre d'emploi
        </h1>
        <p className="text-gray-600 max-w-2xl mx-auto">
          Soumettez une offre pour obtenir une classification automatique du domaine, 
          type de contrat, compétences requises, et bien plus encore.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Formulaire */}
        <div className="card">
          <h2 className="text-2xl font-bold mb-6 text-gray-900">
            📝 Détails de l'offre
          </h2>
          <JobForm onSubmit={handleSubmit} loading={loading} />
        </div>

        {/* Résultat */}
        <div>
          <div className="card min-h-[400px] flex items-center justify-center">
            {loading && (
              <div className="text-center">
                <Loader2 className="w-16 h-16 text-blue-600 animate-spin mx-auto mb-4" />
                <p className="text-gray-600 font-semibold">
                  Analyse en cours avec Azure OpenAI...
                </p>
                <p className="text-sm text-gray-500 mt-2">
                  Classification, extraction de données, détection de doublons
                </p>
              </div>
            )}

            {!loading && !result && !error && (
              <div className="text-center text-gray-400">
                <div className="text-6xl mb-4">🤖</div>
                <p className="text-lg font-semibold">En attente de soumission</p>
                <p className="text-sm mt-2">
                  Remplissez le formulaire et cliquez sur "Traiter l'offre"
                </p>
              </div>
            )}

            {error && (
              <div className="text-center">
                <XCircle className="w-16 h-16 text-red-500 mx-auto mb-4" />
                <p className="text-red-600 font-semibold mb-2">Erreur de traitement</p>
                <p className="text-sm text-gray-600 bg-red-50 p-4 rounded-lg">
                  {error}
                </p>
              </div>
            )}
          </div>

          {result && !loading && (
            <div className="mt-4">
              <div className="flex items-center space-x-2 mb-4">
                <CheckCircle className="w-6 h-6 text-green-600" />
                <h3 className="text-xl font-bold text-gray-900">
                  Traitement terminé
                </h3>
              </div>
              <JobCard job={result} />

              {/* Metrics */}
              <div className="grid grid-cols-3 gap-4 mt-4">
                <div className="card bg-gradient-to-br from-blue-50 to-indigo-50">
                  <p className="text-sm text-gray-600 mb-1">Durée</p>
                  <p className="text-2xl font-bold text-blue-600">
                    {result.processing_duration_ms?.toFixed(0)}ms
                  </p>
                </div>
                <div className="card bg-gradient-to-br from-green-50 to-emerald-50">
                  <p className="text-sm text-gray-600 mb-1">Confiance</p>
                  <p className="text-2xl font-bold text-green-600">
                    {(result.classification.domain_confidence * 100).toFixed(0)}%
                  </p>
                </div>
                <div className="card bg-gradient-to-br from-purple-50 to-pink-50">
                  <p className="text-sm text-gray-600 mb-1">Statut</p>
                  <p className="text-sm font-bold text-purple-600">
                    {result.processing_status}
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Process;