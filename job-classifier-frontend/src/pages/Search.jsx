import { useState, useRef, useEffect } from 'react';
import SearchBar from '../components/SearchBar';
import SearchResultCard from '../components/SearchResultCard';
import JobDetailModal from '../components/JobDetailModal';
import { jobAPI } from '../services/api';
import { Loader2, Search as SearchIcon, Send, Bot, User, Sparkles } from 'lucide-react';

const Search = () => {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedJob, setSelectedJob] = useState(null);
  
  // Chat
  const [chatMessages, setChatMessages] = useState([]);
  const [chatInput, setChatInput] = useState('');
  const [chatLoading, setChatLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('filters'); // 'filters' ou 'chat'
  const chatEndRef = useRef(null);

  // Auto-scroll du chat
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatMessages]);

  // Recherche par filtres classique
  const handleSearch = async (filters) => {
    setLoading(true);
    setSearched(true);
    setSearchQuery(filters.query || '');

    try {
      const params = {};
      if (filters.query) params.query = filters.query;
      if (filters.domain) params.domain = filters.domain;
      if (filters.contract_type) params.contract_type = filters.contract_type;
      if (filters.min_confidence > 0) params.min_confidence = filters.min_confidence;
      params.top = 50;

      const results = await jobAPI.searchJobs(params);
      setJobs(results || []);
    } catch (error) {
      console.error('Search error:', error);
      setJobs([]);
    } finally {
      setLoading(false);
    }
  };

  // Recherche par chat IA
  const handleChatSubmit = async (e) => {
    e.preventDefault();
    if (!chatInput.trim() || chatLoading) return;

    const userMessage = chatInput.trim();
    setChatInput('');
    setChatLoading(true);
    setSearched(true);

    // Ajouter le message utilisateur
    setChatMessages(prev => [...prev, {
      role: 'user',
      content: userMessage,
      timestamp: new Date()
    }]);

    try {
      const response = await jobAPI.chatSearch(userMessage);
      
      // Ajouter la réponse IA
      setChatMessages(prev => [...prev, {
        role: 'assistant',
        content: response.message,
        filters: response.filters_applied,
        resultCount: response.total_results,
        timestamp: new Date()
      }]);

      // Mettre à jour les résultats
      setJobs(response.results || []);
      setSearchQuery(response.filters_applied?.query || userMessage);

    } catch (error) {
      console.error('Chat error:', error);
      setChatMessages(prev => [...prev, {
        role: 'assistant',
        content: "Désolé, une erreur s'est produite. Essayez de reformuler votre question.",
        timestamp: new Date()
      }]);
    } finally {
      setChatLoading(false);
    }
  };

  // Suggestions de questions
  const suggestions = [
    "Montre-moi toutes les offres en marketing",
    "Offres en développement en CDI",
    "Stages en communication à Paris",
    "Offres data science bien payées",
    "Alternances en informatique",
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold mb-4 bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
          Rechercher des offres
        </h1>
      </div>

      {/* Tabs : Filtres / Chat IA */}
      <div className="flex justify-center mb-6">
        <div className="bg-gray-100 rounded-xl p-1 flex space-x-1">
          <button
            onClick={() => setActiveTab('filters')}
            className={`px-6 py-2.5 rounded-lg font-medium transition-all ${
              activeTab === 'filters'
                ? 'bg-white text-blue-600 shadow-md'
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            <SearchIcon className="w-4 h-4 inline mr-2" />
            Filtres
          </button>
          <button
            onClick={() => setActiveTab('chat')}
            className={`px-6 py-2.5 rounded-lg font-medium transition-all ${
              activeTab === 'chat'
                ? 'bg-white text-blue-600 shadow-md'
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            <Sparkles className="w-4 h-4 inline mr-2" />
            Maeva
          </button>
        </div>
      </div>

      {/* Mode Filtres classiques */}
      {activeTab === 'filters' && (
        <div className="mb-8">
          <SearchBar onSearch={handleSearch} />
        </div>
      )}

      {/* Mode Chat IA */}
      {activeTab === 'chat' && (
        <div className="card mb-8">
          <div className="flex items-center space-x-2 mb-4">
            <div className="bg-gradient-to-br from-blue-600 to-indigo-600 p-2 rounded-lg">
              <Bot className="w-5 h-5 text-white" />
            </div>
            <div>
              <h3 className="font-bold text-gray-900">Maeva</h3>
              <p className="text-xs text-gray-500">Posez votre question en français</p>
            </div>
          </div>

          {/* Messages du chat */}
          <div className="bg-gray-50 rounded-xl p-4 mb-4 max-h-80 overflow-y-auto min-h-[120px]">
            {chatMessages.length === 0 && (
              <div className="text-center text-gray-400 py-8">
                <Bot className="w-12 h-12 mx-auto mb-3 opacity-50" />
                <p className="text-sm">Demandez-moi n'importe quoi sur les offres !</p>
                
                {/* Suggestions */}
                <div className="mt-4 flex flex-wrap justify-center gap-2">
                  {suggestions.map((s, idx) => (
                    <button
                      key={idx}
                      onClick={() => {
                        setChatInput(s);
                      }}
                      className="text-xs bg-white text-blue-600 border border-blue-200 px-3 py-1.5 rounded-full hover:bg-blue-50 transition-colors"
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {chatMessages.map((msg, idx) => (
              <div key={idx} className={`flex items-start space-x-3 mb-4 ${msg.role === 'user' ? 'flex-row-reverse space-x-reverse' : ''}`}>
                <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
                  msg.role === 'user' ? 'bg-blue-100' : 'bg-gradient-to-br from-blue-600 to-indigo-600'
                }`}>
                  {msg.role === 'user' 
                    ? <User className="w-4 h-4 text-blue-600" />
                    : <Bot className="w-4 h-4 text-white" />
                  }
                </div>
                <div className={`max-w-[80%] ${msg.role === 'user' ? 'text-right' : ''}`}>
                  <div className={`inline-block p-3 rounded-xl text-sm ${
                    msg.role === 'user' 
                      ? 'bg-blue-600 text-white rounded-br-sm' 
                      : 'bg-white text-gray-800 shadow-sm border border-gray-200 rounded-bl-sm'
                  }`}>
                    {msg.content}
                  </div>
                  
                  {/* Filtres appliqués */}
                  {msg.filters && (
                    <div className="mt-2 flex flex-wrap gap-1">
                      {msg.filters.domain && (
                        <span className="text-xs bg-blue-50 text-blue-700 px-2 py-0.5 rounded-full">
                          📊 {msg.filters.domain}
                        </span>
                      )}
                      {msg.filters.contract_type && (
                        <span className="text-xs bg-green-50 text-green-700 px-2 py-0.5 rounded-full">
                          📋 {msg.filters.contract_type}
                        </span>
                      )}
                      {msg.filters.min_salary && (
                        <span className="text-xs bg-yellow-50 text-yellow-700 px-2 py-0.5 rounded-full">
                          💰 ≥{msg.filters.min_salary}€
                        </span>
                      )}
                      {msg.resultCount !== undefined && (
                        <span className="text-xs bg-purple-50 text-purple-700 px-2 py-0.5 rounded-full">
                          🔍 {msg.resultCount} résultat(s)
                        </span>
                      )}
                    </div>
                  )}
                  
                  <p className="text-xs text-gray-400 mt-1">
                    {msg.timestamp.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })}
                  </p>
                </div>
              </div>
            ))}

            {chatLoading && (
              <div className="flex items-start space-x-3 mb-4">
                <div className="w-8 h-8 rounded-full bg-gradient-to-br from-blue-600 to-indigo-600 flex items-center justify-center">
                  <Bot className="w-4 h-4 text-white" />
                </div>
                <div className="bg-white p-3 rounded-xl shadow-sm border border-gray-200">
                  <div className="flex space-x-1">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                  </div>
                </div>
              </div>
            )}

            <div ref={chatEndRef} />
          </div>

          {/* Input du chat */}
          <form onSubmit={handleChatSubmit} className="flex space-x-3">
            <input
              type="text"
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
              placeholder="Ex: Montre-moi les offres en dev CDI à 3500€/mois..."
              className="input-field flex-1"
              disabled={chatLoading}
            />
            <button
              type="submit"
              disabled={chatLoading || !chatInput.trim()}
              className="btn-primary flex items-center space-x-2"
            >
              {chatLoading ? (
                <Loader2 className="w-5 h-5 animate-spin" />
              ) : (
                <Send className="w-5 h-5" />
              )}
            </button>
          </form>
        </div>
      )}

      {/* Résultats */}
      <div>
        {loading && (
          <div className="card flex items-center justify-center py-20">
            <Loader2 className="w-12 h-12 text-blue-600 animate-spin mx-auto mb-4" />
          </div>
        )}

        {!loading && !searched && (
          <div className="card flex items-center justify-center py-20">
            <div className="text-center text-gray-400">
              <SearchIcon className="w-16 h-16 mx-auto mb-4" />
              <p className="text-lg font-semibold">
                {activeTab === 'chat' 
                  ? 'Posez une question pour commencer'
                  : 'Utilisez les filtres ci-dessus'}
              </p>
            </div>
          </div>
        )}

        {!loading && searched && jobs.length === 0 && (
          <div className="card flex items-center justify-center py-20">
            <div className="text-center text-gray-400">
              <div className="text-6xl mb-4">🔍</div>
              <p className="text-lg font-semibold">Aucun résultat</p>
              <p className="text-sm mt-2">Essayez d'élargir votre recherche</p>
            </div>
          </div>
        )}

        {!loading && jobs.length > 0 && (
          <div>
            <div className="flex items-center justify-between mb-6">
              <p className="text-gray-600">
                <strong className="text-gray-900">{jobs.length}</strong> résultat(s)
                {searchQuery && (
                  <span> pour "<mark className="bg-yellow-200 px-1 rounded">{searchQuery}</mark>"</span>
                )}
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {jobs.map((job, idx) => (
                <SearchResultCard 
                  key={job.id || idx} 
                  job={job} 
                  searchQuery={searchQuery}
                  onClick={(j) => setSelectedJob(j)}
                />
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Modal */}
      {selectedJob && (
        <JobDetailModal 
          job={selectedJob} 
          searchQuery={searchQuery}
          onClose={() => setSelectedJob(null)} 
        />
      )}
    </div>
  );
};

export default Search;