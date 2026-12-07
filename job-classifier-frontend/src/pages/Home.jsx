import { Link } from 'react-router-dom';
import { Bot, Zap, Brain, TrendingUp, ArrowRight } from 'lucide-react';

const Home = () => {
  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20 pb-16">
        <div className="text-center">
          {/* Animated Icon */}
          <div className="flex justify-center mb-8">
            <div className="relative">
              <div className="absolute inset-0 bg-gradient-to-r from-blue-600 to-indigo-600 rounded-full blur-2xl opacity-50 animate-pulse"></div>
              <div className="relative bg-gradient-to-br from-blue-600 to-indigo-600 p-6 rounded-3xl shadow-2xl animate-float">
                <Bot className="w-16 h-16 text-white" />
              </div>
            </div>
          </div>

          {/* Title */}
          <h1 className="text-6xl font-bold mb-6">
            <span className="bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 bg-clip-text text-transparent">
              JobClassifier AI
            </span>
          </h1>

          <p className="text-xl text-gray-600 mb-4 max-w-2xl mx-auto">
            Classification intelligente d'offres d'emploi propulsée par Azure AI
          </p>

          <p className="text-gray-500 mb-12 max-w-xl mx-auto">
            Automatisez le traitement de milliers d'offres d'emploi en quelques secondes.
            Économisez jusqu'à <strong className="text-blue-600">96% de temps humain</strong>.
          </p>

          {/* CTA Buttons */}
          <div className="flex justify-center space-x-4">
            <Link to="/process" className="btn-primary flex items-center space-x-2">
              <Zap className="w-5 h-5" />
              <span>Commencer maintenant</span>
              <ArrowRight className="w-5 h-5" />
            </Link>
            <Link to="/dashboard" className="btn-secondary">
              Voir le Dashboard
            </Link>
          </div>
        </div>

        {/* Features Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mt-20">
          {/* Feature 1 */}
          <div className="card text-center group hover:border-blue-300 transition-all">
            <div className="bg-gradient-to-br from-blue-100 to-indigo-100 w-16 h-16 rounded-2xl flex items-center justify-center mx-auto mb-4 group-hover:scale-110 transition-transform">
              <Brain className="w-8 h-8 text-blue-600" />
            </div>
            <h3 className="text-xl font-bold mb-2 text-gray-900">Classification IA</h3>
            <p className="text-gray-600">
              Détection automatique du domaine, type de contrat, niveau d'expérience avec 90% de précision
            </p>
          </div>

          {/* Feature 2 */}
          <div className="card text-center group hover:border-indigo-300 transition-all">
            <div className="bg-gradient-to-br from-indigo-100 to-purple-100 w-16 h-16 rounded-2xl flex items-center justify-center mx-auto mb-4 group-hover:scale-110 transition-transform">
              <Zap className="w-8 h-8 text-indigo-600" />
            </div>
            <h3 className="text-xl font-bold mb-2 text-gray-900">Traitement Ultra-Rapide</h3>
            <p className="text-gray-600">
              Analysez une offre en moins de 2 secondes. Batch processing pour milliers d'offres simultanées
            </p>
          </div>

          {/* Feature 3 */}
          <div className="card text-center group hover:border-purple-300 transition-all">
            <div className="bg-gradient-to-br from-purple-100 to-pink-100 w-16 h-16 rounded-2xl flex items-center justify-center mx-auto mb-4 group-hover:scale-110 transition-transform">
              <TrendingUp className="w-8 h-8 text-purple-600" />
            </div>
            <h3 className="text-xl font-bold mb-2 text-gray-900">ROI Garanti</h3>
            <p className="text-gray-600">
              Réduction de 88% des coûts de traitement. De 12 500€/mois à 1 540€/mois
            </p>
          </div>
        </div>

        {/* Stats Section */}
        <div className="mt-20 bg-gradient-to-r from-blue-600 to-indigo-600 rounded-3xl p-12 text-white">
          <div className="text-center mb-8">
            <h2 className="text-3xl font-bold mb-2">Performances en temps réel</h2>
            <p className="text-blue-100">Données basées sur 10 000+ offres traitées</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            <div className="text-center">
              <div className="text-5xl font-bold mb-2">92%</div>
              <div className="text-blue-100">Précision moyenne</div>
            </div>
            <div className="text-center">
              <div className="text-5xl font-bold mb-2">1.8s</div>
              <div className="text-blue-100">Temps de traitement</div>
            </div>
            <div className="text-center">
              <div className="text-5xl font-bold mb-2">80%</div>
              <div className="text-blue-100">Auto-validées</div>
            </div>
            <div className="text-center">
              <div className="text-5xl font-bold mb-2">96%</div>
              <div className="text-blue-100">Économie de coûts</div>
            </div>
          </div>
        </div>

        {/* How it works */}
        <div className="mt-20">
          <h2 className="text-3xl font-bold text-center mb-12 text-gray-900">
            Comment ça fonctionne ?
          </h2>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            {[
              { step: '01', title: 'Upload', desc: 'Importez vos offres (manuel ou batch)' },
              { step: '02', title: 'Analyse IA', desc: 'Azure OpenAI classifie automatiquement' },
              { step: '03', title: 'Validation', desc: '80% validées auto, 20% revue humaine' },
              { step: '04', title: 'Export', desc: 'Données structurées prêtes à l\'emploi' },
            ].map((item, idx) => (
              <div key={idx} className="relative">
                <div className="text-6xl font-bold text-gray-100 mb-4">{item.step}</div>
                <h3 className="text-xl font-bold mb-2 text-gray-900">{item.title}</h3>
                <p className="text-gray-600">{item.desc}</p>
                {idx < 3 && (
                  <div className="hidden md:block absolute top-8 -right-4 text-gray-300">
                    <ArrowRight className="w-8 h-8" />
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Home;