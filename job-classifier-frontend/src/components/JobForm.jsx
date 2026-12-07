import { useState } from 'react';
import { Upload, Loader2 } from 'lucide-react';
import { generateJobId } from '../utils/helpers';

const JobForm = ({ onSubmit, loading }) => {
  const [formData, setFormData] = useState({
    title: '',
    company: '',
    description: '',
    location: '',
  });

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    
    const jobData = {
      id: generateJobId(),
      source_url: 'https://manual-entry.com',
      scraped_at: new Date().toISOString(),
      ...formData,
      raw_metadata: {},
    };

    onSubmit(jobData);
  };

  const fillExample = () => {
    setFormData({
      title: 'Développeur Python Backend - CDI',
      company: 'TechStartup',
      description: `Nous recherchons un développeur Python backend pour rejoindre notre équipe de 5 personnes.

Missions :
- Développement d'APIs REST (FastAPI)
- Optimisation de la base de données PostgreSQL
- Intégration de services Azure (Storage, Functions)
- Tests unitaires et documentation

Profil recherché :
- 2-4 ans d'expérience en Python
- Maîtrise FastAPI, SQLAlchemy, Docker
- Connaissance des microservices
- Anglais technique

Nous offrons :
- Salaire 40-50K€
- Télétravail 2j/semaine
- Tickets restaurant
- Équipement Mac fourni`,
      location: 'Lyon, France',
    });
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-2">
          Titre du poste *
        </label>
        <input
          type="text"
          name="title"
          value={formData.title}
          onChange={handleChange}
          className="input-field"
          placeholder="ex: Développeur Full Stack React/Node.js"
          required
        />
      </div>

      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-2">
          Entreprise
        </label>
        <input
          type="text"
          name="company"
          value={formData.company}
          onChange={handleChange}
          className="input-field"
          placeholder="ex: TechCorp"
        />
      </div>

      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-2">
          Description du poste *
        </label>
        <textarea
          name="description"
          value={formData.description}
          onChange={handleChange}
          className="input-field"
          rows={10}
          placeholder="Missions, profil recherché, avantages..."
          required
        />
      </div>

      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-2">
          Localisation
        </label>
        <input
          type="text"
          name="location"
          value={formData.location}
          onChange={handleChange}
          className="input-field"
          placeholder="ex: Paris, France"
        />
      </div>

      <div className="flex space-x-4">
        <button
          type="submit"
          disabled={loading}
          className="btn-primary flex items-center space-x-2 flex-1"
        >
          {loading ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              <span>Traitement en cours...</span>
            </>
          ) : (
            <>
              <Upload className="w-5 h-5" />
              <span>Traiter l'offre</span>
            </>
          )}
        </button>

        <button
          type="button"
          onClick={fillExample}
          className="btn-secondary"
        >
          Remplir exemple
        </button>
      </div>
    </form>
  );
};

export default JobForm;