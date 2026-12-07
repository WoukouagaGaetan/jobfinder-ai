import { useState, useEffect } from 'react';
import { jobAPI } from '../services/api';
import SearchResultCard from '../components/SearchResultCard';
import JobDetailModal from '../components/JobDetailModal'; // <-- IMPORT AJOUTÉ
import { Briefcase, CheckCircle, TrendingUp, Loader2, AlertCircle, ArrowLeft, RefreshCw } from 'lucide-react';

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  // Vue détaillée
  const [selectedDomain, setSelectedDomain] = useState(null);
  const [selectedContract, setSelectedContract] = useState(null);
  const [detailJobs, setDetailJobs] = useState([]);
  const [detailLoading, setDetailLoading] = useState(false);
  const [viewMode, setViewMode] = useState('dashboard'); // 'dashboard', 'domain', 'contract', 'all'

  // Modale
  const [selectedJob, setSelectedJob] = useState(null); // <-- STATE AJOUTÉ

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await jobAPI.getStatistics();
      console.log("📊 Stats:", data);
      setStats(data);
    } catch (err) {
      console.error('Stats error:', err);
      setError(err.message || "Erreur de chargement");
    } finally {
      setLoading(false);
    }
  };

  // Voir toutes les offres
  const viewAllJobs = async () => {
    setDetailLoading(true);
    setViewMode('all');
    setSelectedDomain(null);
    setSelectedContract(null);
    
    try {
      const results = await jobAPI.searchJobs({ top: 100 });
      setDetailJobs(results || []);
    } catch (err) {
      console.error('Error loading jobs:', err);
      setDetailJobs([]);
    } finally {
      setDetailLoading(false);
    }
  };

  // Voir les offres d'un domaine
  const viewByDomain = async (domain) => {
    setDetailLoading(true);
    setViewMode('domain');
    setSelectedDomain(domain);
    setSelectedContract(null);
    
    try {
      const results = await jobAPI.searchJobs({ domain: domain, top: 100 });
      setDetailJobs(results || []);
    } catch (err) {
      console.error('Error loading domain jobs:', err);
      setDetailJobs([]);
    } finally {
      setDetailLoading(false);
    }
  };

  // Voir les offres d'un type de contrat
  const viewByContract = async (contract) => {
    setDetailLoading(true);
    setViewMode('contract');
    setSelectedContract(contract);
    setSelectedDomain(null);
    
    try {
      const results = await jobAPI.searchJobs({ contract_type: contract, top: 100 });
      setDetailJobs(results || []);
    } catch (err) {
      console.error('Error loading contract jobs:', err);
      setDetailJobs([]);
    } finally {
      setDetailLoading(false);
    }
  };

  // Retour au dashboard
  const backToDashboard = () => {
    setViewMode('dashboard');
    setSelectedDomain(null);
    setSelectedContract(null);
    setDetailJobs([]);
  };

  // ============= LOADING =============
  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-12">
        <div className="card flex flex-col items-center justify-center py-20">
          <Loader2 className="w-12 h-12 text-blue-600 animate-spin mb-4" />
          <p className="text-gray-600">Chargement des statistiques...</p>
        </div>
      </div>
    );
  }

  // ============= ERROR =============
  if (error) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-12">
        <div className="card text-center py-20">
          <AlertCircle className="w-16 h-16 text-red-500 mx-auto mb-4" />
          <p className="text-red-600 font-semibold mb-2">Erreur</p>
          <p className="text-gray-600 mb-4">{error}</p>
          <button onClick={loadStats} className="btn-primary">
            <RefreshCw className="w-4 h-4 mr-2 inline" />
            Réessayer
          </button>
        </div>
      </div>
    );
  }

  const totalJobs = stats?.total_jobs || 0;

  // ============= VUE DÉTAILLÉE (offres par domaine/contrat) =============
  if (viewMode !== 'dashboard') {
    return (
      <div className="max-w-7xl mx-auto px-4 py-12">
        {/* Header avec bouton retour */}
        <div className="flex items-center justify-between mb-8">
          <div className="flex items-center space-x-4">
            <button 
              onClick={backToDashboard}
              className="btn-secondary flex items-center space-x-2"
            >
              <ArrowLeft className="w-5 h-5" />
              <span>Retour Dashboard</span>
            </button>
            
            <div>
              <h1 className="text-2xl font-bold text-gray-900">
                {viewMode === 'all' && '📋 Toutes les offres'}
                {viewMode === 'domain' && `📊 Domaine : ${selectedDomain}`}
                {viewMode === 'contract' && `📋 Contrat : ${selectedContract}`}
              </h1>
              <p className="text-gray-600">
                {detailJobs.length} offre(s) trouvée(s)
              </p>
            </div>
          </div>
        </div>

        {/* Chargement */}
        {detailLoading && (
          <div className="card flex items-center justify-center py-20">
            <Loader2 className="w-12 h-12 text-blue-600 animate-spin" />
          </div>
        )}

        {/* Résultats */}
        {!detailLoading && detailJobs.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {detailJobs.map((job, idx) => (
              <SearchResultCard 
                key={job.id || idx} 
                job={job} 
                onClick={() => setSelectedJob(job)} // <-- MODIFICATION ICI
              />
            ))}
          </div>
        )}

        {/* Aucun résultat */}
        {!detailLoading && detailJobs.length === 0 && (
          <div className="card text-center py-20">
            <div className="text-6xl mb-4">📭</div>
            <p className="text-gray-600">Aucune offre trouvée</p>
          </div>
        )}

        {/* MODALE AJOUTÉE ICI */}
        {selectedJob && (
          <JobDetailModal 
            job={selectedJob} 
            onClose={() => setSelectedJob(null)} 
          />
        )}
      </div>
    );
  }

  // ============= VUE DASHBOARD PRINCIPAL =============
  return (
    <div className="max-w-7xl mx-auto px-4 py-12">
      <div className="text-center mb-12">
        <h1 className="text-4xl font-bold mb-4 bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
          Dashboard Analytics
        </h1>
        <p className="text-gray-600">
          Vue d'ensemble des offres d'emploi classifiées par IA
        </p>
        
        <button onClick={loadStats} className="mt-4 text-sm text-blue-600 hover:text-blue-800 flex items-center space-x-1 mx-auto">
          <RefreshCw className="w-4 h-4" />
          <span>Actualiser</span>
        </button>
      </div>

      {/* Stats Cards - CLIQUABLES */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
        <div 
          className="card cursor-pointer hover:border-blue-400 transition-all group"
          onClick={viewAllJobs}
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600 mb-1">Total Offres</p>
              <p className="text-4xl font-bold text-gray-900">{totalJobs}</p>
              <p className="text-xs text-blue-600 mt-2 group-hover:underline">
                Cliquer pour voir toutes les offres →
              </p>
            </div>
            <div className="bg-blue-100 p-3 rounded-lg group-hover:bg-blue-200 transition-colors">
              <Briefcase className="w-8 h-8 text-blue-600" />
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600 mb-1">Domaines détectés</p>
              <p className="text-4xl font-bold text-gray-900">
                {Object.keys(stats?.by_domain || {}).length}
              </p>
              <p className="text-xs text-gray-500 mt-2">
                Catégories différentes
              </p>
            </div>
            <div className="bg-green-100 p-3 rounded-lg">
              <TrendingUp className="w-8 h-8 text-green-600" />
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600 mb-1">Types de contrats</p>
              <p className="text-4xl font-bold text-gray-900">
                {Object.keys(stats?.by_contract || {}).length}
              </p>
              <p className="text-xs text-gray-500 mt-2">
                CDI, CDD, Stage...
              </p>
            </div>
            <div className="bg-purple-100 p-3 rounded-lg">
              <CheckCircle className="w-8 h-8 text-purple-600" />
            </div>
          </div>
        </div>
      </div>

      {/* Distribution par domaine */}
      {stats?.by_domain && Object.keys(stats.by_domain).length > 0 && (
        <div className="card mb-8">
          <h2 className="text-2xl font-bold mb-2 text-gray-900">
            📊 Distribution par domaine
          </h2>
          <p className="text-sm text-gray-500 mb-6">
            Cliquez sur un domaine pour voir les offres correspondantes
          </p>
          
          <div className="space-y-4">
            {Object.entries(stats.by_domain)
              .sort(([, a], [, b]) => b - a)
              .map(([domain, count]) => {
                const pct = totalJobs > 0 ? ((count / totalJobs) * 100).toFixed(1) : 0;
                return (
                  <div 
                    key={domain}
                    className="cursor-pointer hover:bg-blue-50 p-3 rounded-lg transition-colors group"
                    onClick={() => viewByDomain(domain)}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-semibold text-gray-700 group-hover:text-blue-600 transition-colors">
                        {domain}
                      </span>
                      <div className="flex items-center space-x-2">
                        <span className="text-sm text-gray-600">
                          {count} offre(s) ({pct}%)
                        </span>
                        <span className="text-xs text-blue-600 opacity-0 group-hover:opacity-100 transition-opacity">
                          Voir →
                        </span>
                      </div>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-3">
                      <div
                        className="bg-gradient-to-r from-blue-600 to-indigo-600 h-3 rounded-full transition-all group-hover:from-blue-500 group-hover:to-indigo-500"
                        style={{ width: `${Math.max(parseFloat(pct), 2)}%` }}
                      />
                    </div>
                  </div>
                );
              })}
          </div>
        </div>
      )}

      {/* Distribution par contrat */}
      {stats?.by_contract && Object.keys(stats.by_contract).length > 0 && (
        <div className="card">
          <h2 className="text-2xl font-bold mb-2 text-gray-900">
            📋 Distribution par type de contrat
          </h2>
          <p className="text-sm text-gray-500 mb-6">
            Cliquez sur un type pour voir les offres
          </p>
          
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
            {Object.entries(stats.by_contract)
              .sort(([, a], [, b]) => b - a)
              .map(([contract, count]) => (
                <div 
                  key={contract} 
                  className="text-center p-4 bg-gradient-to-br from-gray-50 to-gray-100 rounded-lg 
                             cursor-pointer hover:from-blue-50 hover:to-indigo-50 hover:shadow-md 
                             transition-all group"
                  onClick={() => viewByContract(contract)}
                >
                  <div className="text-3xl font-bold text-blue-600 mb-1 group-hover:scale-110 transition-transform">
                    {count}
                  </div>
                  <div className="text-xs text-gray-600 group-hover:text-blue-600 transition-colors">
                    {contract}
                  </div>
                </div>
              ))}
          </div>
        </div>
      )}

      {totalJobs === 0 && (
        <div className="card py-20 text-center">
          <div className="text-6xl mb-4">📊</div>
          <p className="text-xl font-semibold text-gray-700 mb-2">
            Aucune donnée disponible
          </p>
          <p className="text-gray-500 mb-6">
            Importez des offres pour voir les statistiques
          </p>
        </div>
      )}
    </div>
  );
};

export default Dashboard;