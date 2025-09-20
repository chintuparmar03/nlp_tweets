import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { AlertTriangle, MessageSquare, BarChart3, Settings } from 'lucide-react';
import TweetClassifier from './components/TweetClassifier';
import TweetsList from './components/TweetsList';
import Analytics from './components/Analytics';
import BulkClassifier from './components/BulkClassifier';

const API_BASE_URL = 'http://localhost:8000/api';

axios.defaults.baseURL = API_BASE_URL;

function App() {
  const [activeTab, setActiveTab] = useState('classifier');
  const [stats, setStats] = useState({
    total_tweets: 0,
    disaster_tweets: 0,
    non_disaster_tweets: 0
  });

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await axios.get('/tweets/analytics/');
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  const tabs = [
    { id: 'classifier', label: 'Tweet Classifier', icon: MessageSquare },
    { id: 'bulk', label: 'Bulk Analysis', icon: Settings },
    { id: 'tweets', label: 'Tweet History', icon: AlertTriangle },
    { id: 'analytics', label: 'Analytics', icon: BarChart3 }
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-3">
              <AlertTriangle className="h-8 w-8 text-red-500" />
              <h1 className="text-2xl font-bold text-gray-900">
                Disaster Management System
              </h1>
            </div>
            <div className="flex items-center space-x-6 text-sm text-gray-600">
              <div className="text-center">
                <div className="font-semibold text-gray-900">{stats.total_tweets}</div>
                <div>Total Tweets</div>
              </div>
              <div className="text-center">
                <div className="font-semibold text-red-600">{stats.disaster_tweets}</div>
                <div>Disaster Alerts</div>
              </div>
              <div className="text-center">
                <div className="font-semibold text-green-600">{stats.non_disaster_tweets}</div>
                <div>Normal Tweets</div>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation */}
      <nav className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex space-x-8">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center space-x-2 py-4 px-1 border-b-2 font-medium text-sm ${
                    activeTab === tab.id
                      ? 'border-red-500 text-red-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  <Icon className="h-5 w-5" />
                  <span>{tab.label}</span>
                </button>
              );
            })}
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'classifier' && <TweetClassifier onPrediction={fetchStats} />}
        {activeTab === 'bulk' && <BulkClassifier onPrediction={fetchStats} />}
        {activeTab === 'tweets' && <TweetsList />}
        {activeTab === 'analytics' && <Analytics />}
      </main>
    </div>
  );
}

export default App;