import { Search } from 'lucide-react';
import { useState } from 'react';

const SearchBar = ({ onSearch }) => {
  const [query, setQuery] = useState('');
  const [filters, setFilters] = useState({
    domain: '',
    contract_type: '',
    min_confidence: 0,
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    onSearch({ query, ...filters });
  };

  return (
    <form onSubmit={handleSubmit} className="card">
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {/* Search query */}
        <div className="md:col-span-2">
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            Recherche
          </label>
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              className="input-field pl-10"
              placeholder="Rechercher par titre, compétence..."
            />
          </div>
        </div>

        {/* Domain filter */}
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            Domaine
          </label>
          <select
            value={filters.domain}
            onChange={(e) => setFilters({ ...filters, domain: e.target.value })}
            className="input-field"
          >
            <option value="">Tous</option>
            <option value="IT - Développement">IT - Développement</option>
            <option value="IT - Data & IA">IT - Data & IA</option>
            <option value="IT - DevOps/Cloud">IT - DevOps/Cloud</option>
            <option value="Marketing/Communication">Marketing/Communication</option>
            <option value="Commercial/Vente">Commercial/Vente</option>
          </select>
        </div>

        {/* Contract filter */}
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            Contrat
          </label>
          <select
            value={filters.contract_type}
            onChange={(e) => setFilters({ ...filters, contract_type: e.target.value })}
            className="input-field"
          >
            <option value="">Tous</option>
            <option value="CDI">CDI</option>
            <option value="CDD">CDD</option>
            <option value="Stage">Stage</option>
            <option value="Alternance">Alternance</option>
            <option value="Freelance">Freelance</option>
          </select>
        </div>
      </div>

      <div className="mt-4 flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <label className="text-sm font-semibold text-gray-700">
            Confiance minimale: {(filters.min_confidence * 100).toFixed(0)}%
          </label>
          <input
            type="range"
            min="0"
            max="1"
            step="0.1"
            value={filters.min_confidence}
            onChange={(e) => setFilters({ ...filters, min_confidence: parseFloat(e.target.value) })}
            className="w-48"
          />
        </div>

        <button type="submit" className="btn-primary">
          Rechercher
        </button>
      </div>
    </form>
  );
};

export default SearchBar;