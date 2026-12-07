import { useState, useRef } from 'react';
import { Upload as UploadIcon, FileText, Loader2, CheckCircle, AlertCircle, Download } from 'lucide-react';
import axios from 'axios';

const Upload = () => {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const fileInputRef = useRef(null);

  // Gérer le drag & drop
  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileChange(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (selectedFile) => {
    if (!selectedFile) return;

    // Pas de vérification stricte - on accepte tout
    setFile(selectedFile);
    setError(null);
    setResult(null);
  };

  const handleUpload = async () => {
    if (!file) {
      setError('Veuillez sélectionner un fichier');
      return;
    }

    setUploading(true);
    setError(null);

    try {
      // Créer FormData pour l'upload de fichier
      const formData = new FormData();
      formData.append('file', file);

      // Envoyer au backend
      const response = await axios.post(
        `${import.meta.env.VITE_API_URL}/jobs/upload-file`,
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        }
      );

      setResult(response.data);
    } catch (err) {
      console.error('Upload error:', err);
      setError(
        err.response?.data?.detail || 
        err.message || 
        'Erreur lors du traitement du fichier'
      );
    } finally {
      setUploading(false);
    }
  };

  const downloadExample = () => {
    const exampleData = [
      {
        id: "job-001",
        source_url: "https://example.com/job/001",
        scraped_at: new Date().toISOString(),
        title: "Développeur Full Stack React/Node.js - CDI",
        company: "TechCorp",
        description: "Nous recherchons un développeur Full Stack expérimenté pour rejoindre notre équipe produit. Vous travaillerez sur notre plateforme SaaS utilisée par 10000+ clients.\n\nMissions :\n- Développement de nouvelles fonctionnalités (React, TypeScript)\n- Architecture backend (Node.js, PostgreSQL)\n- Code reviews et mentorat juniors\n\nProfil recherché :\n- 3-5 ans d'expérience en développement web\n- Maîtrise React, Node.js, SQL\n\nNous offrons :\n- Salaire 45-55K€\n- Télétravail 3j/semaine",
        location: "Paris, France",
        raw_metadata: {}
      },
      {
        id: "job-002",
        source_url: "https://example.com/job/002",
        scraped_at: new Date().toISOString(),
        title: "Data Scientist - Machine Learning",
        company: "DataAI",
        description: "Scale-up fintech cherche Data Scientist pour renforcer son équipe AI/ML.\n\nProjet : Modèles de détection de fraude et scoring crédit.\n\nResponsabilités :\n- Développement et déploiement de modèles ML (Python, scikit-learn, TensorFlow)\n- Feature engineering sur données transactionnelles\n\nProfil :\n- Master/PhD en Data Science\n- 2+ ans d'expérience ML en production\n\nCDI - 50-65K€ - Full remote possible",
        location: "Lyon, France",
        raw_metadata: {}
      }
    ];

    const blob = new Blob([JSON.stringify(exampleData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'example-jobs.json';
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="text-center mb-12">
        <h1 className="text-4xl font-bold mb-4 bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
          Import en masse
        </h1>
        <p className="text-gray-600 max-w-2xl mx-auto">
          Importez un fichier contenant plusieurs offres d'emploi. L'IA comprendra automatiquement le format (JSON, CSV, TXT, etc.)
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Upload zone */}
        <div className="card">
          <h2 className="text-2xl font-bold mb-6 text-gray-900">
            📤 Sélectionner un fichier
          </h2>

          {/* Drag & Drop zone */}
          <div
            className={`border-2 border-dashed rounded-xl p-12 text-center transition-all ${
              dragActive 
                ? 'border-blue-500 bg-blue-50' 
                : 'border-gray-300 hover:border-gray-400'
            }`}
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".json,.csv,.txt,.xlsx,.xls"
              onChange={(e) => handleFileChange(e.target.files[0])}
              className="hidden"
            />

            {!file ? (
              <div>
                <UploadIcon className="w-16 h-16 text-gray-400 mx-auto mb-4" />
                <p className="text-lg font-semibold text-gray-700 mb-2">
                  Glissez-déposez votre fichier ici
                </p>
                <p className="text-sm text-gray-500 mb-4">
                  JSON, CSV, TXT, Excel... L'IA comprendra automatiquement
                </p>
                <button
                  onClick={() => fileInputRef.current?.click()}
                  className="btn-primary"
                >
                  Parcourir les fichiers
                </button>
              </div>
            ) : (
              <div>
                <FileText className="w-16 h-16 text-blue-600 mx-auto mb-4" />
                <p className="text-lg font-semibold text-gray-900 mb-2">
                  {file.name}
                </p>
                <p className="text-sm text-gray-500 mb-4">
                  {(file.size / 1024).toFixed(2)} KB
                </p>
                <div className="flex justify-center space-x-4">
                  <button
                    onClick={handleUpload}
                    disabled={uploading}
                    className="btn-primary flex items-center space-x-2"
                  >
                    {uploading ? (
                      <>
                        <Loader2 className="w-5 h-5 animate-spin" />
                        <span>Traitement...</span>
                      </>
                    ) : (
                      <>
                        <UploadIcon className="w-5 h-5" />
                        <span>Traiter le fichier</span>
                      </>
                    )}
                  </button>
                  <button
                    onClick={() => {
                      setFile(null);
                      setError(null);
                      setResult(null);
                    }}
                    className="btn-secondary"
                  >
                    Annuler
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* Exemple de fichier */}
          <div className="mt-6 p-4 bg-blue-50 rounded-lg border border-blue-200">
            <p className="text-sm font-semibold text-blue-900 mb-2">
              💡 Besoin d'un exemple ?
            </p>
            <button
              onClick={downloadExample}
              className="text-sm text-blue-600 hover:text-blue-800 font-medium flex items-center space-x-2"
            >
              <Download className="w-4 h-4" />
              <span>Télécharger un fichier exemple</span>
            </button>
          </div>
        </div>

        {/* Résultat */}
        <div className="card min-h-[400px] flex items-center justify-center">
          {error && (
            <div className="text-center w-full">
              <AlertCircle className="w-16 h-16 text-red-500 mx-auto mb-4" />
              <p className="text-red-600 font-semibold mb-2">Erreur</p>
              <div className="bg-red-50 p-4 rounded-lg">
                <p className="text-sm text-red-800">{error}</p>
              </div>
            </div>
          )}

          {uploading && (
            <div className="text-center">
              <Loader2 className="w-16 h-16 text-blue-600 animate-spin mx-auto mb-4" />
              <p className="text-gray-600 font-semibold">
                Traitement en cours...
              </p>
              <p className="text-sm text-gray-500 mt-2">
                L'IA analyse le fichier et extrait les offres
              </p>
            </div>
          )}

          {result && !uploading && (
            <div className="text-center w-full">
              <CheckCircle className="w-16 h-16 text-green-600 mx-auto mb-4" />
              <p className="text-green-600 font-semibold mb-6">
                ✅ Traitement terminé !
              </p>

              <div className="grid grid-cols-2 gap-4">
                <div className="card bg-gradient-to-br from-blue-50 to-indigo-50">
                  <p className="text-sm text-gray-600 mb-1">Total offres</p>
                  <p className="text-3xl font-bold text-blue-600">
                    {result.total_jobs || 0}
                  </p>
                </div>

                <div className="card bg-gradient-to-br from-green-50 to-emerald-50">
                  <p className="text-sm text-gray-600 mb-1">Statut</p>
                  <p className="text-sm font-bold text-green-600">
                    {result.status}
                  </p>
                </div>
              </div>

              {result.batch_id && (
                <div className="mt-6 p-4 bg-gray-50 rounded-lg">
                  <p className="text-xs text-gray-500">Batch ID</p>
                  <p className="text-sm font-mono text-gray-700">
                    {result.batch_id}
                  </p>
                </div>
              )}

              <p className="mt-6 text-sm text-gray-600">
                {result.message}
              </p>
            </div>
          )}

          {!uploading && !result && !error && (
            <div className="text-center text-gray-400">
              <div className="text-6xl mb-4">📁</div>
              <p className="text-lg font-semibold">En attente de fichier</p>
              <p className="text-sm mt-2">
                Sélectionnez un fichier pour commencer
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Spécifications du fichier */}
      <div className="card mt-8">
        <h3 className="text-xl font-bold mb-4 text-gray-900">
          🤖 Intelligence artificielle
        </h3>
        <p className="text-gray-600 mb-4">
          Le système utilise Azure OpenAI pour comprendre automatiquement votre fichier, 
          quel que soit son format ou sa structure.
        </p>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="p-4 bg-blue-50 rounded-lg">
            <p className="font-semibold text-blue-900 mb-2">JSON flexible</p>
            <p className="text-sm text-blue-700">
              Noms de champs variables, structures imbriquées acceptées
            </p>
          </div>
          <div className="p-4 bg-green-50 rounded-lg">
            <p className="font-semibold text-green-900 mb-2">CSV/Excel</p>
            <p className="text-sm text-green-700">
              Colonnes dans n'importe quel ordre, détection automatique
            </p>
          </div>
          <div className="p-4 bg-purple-50 rounded-lg">
            <p className="font-semibold text-purple-900 mb-2">Texte brut</p>
            <p className="text-sm text-purple-700">
              Offres séparées par des sauts de ligne, extraction intelligente
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Upload;