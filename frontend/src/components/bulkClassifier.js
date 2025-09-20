import React, { useState } from 'react';
import axios from 'axios';
import { Upload, Download, AlertTriangle, CheckCircle, Loader } from 'lucide-react';

const BulkClassifier = ({ onPrediction }) => {
  const [tweets, setTweets] = useState('');
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!tweets.trim()) return;

    const tweetArray = tweets.split('\n').filter(tweet => tweet.trim());
    if (tweetArray.length === 0) return;

    setLoading(true);
    try {
      const response = await axios.post('/tweets/predict_bulk/', {
        tweets: tweetArray
      });
      
      setResults(response.data);
      onPrediction && onPrediction();
    } catch (error) {
      console.error('Error in bulk classification:', error);
      setResults({
        error: 'Failed to classify tweets. Please try again.'
      });
    } finally {
      setLoading(false);
    }
  };

  const downloadResults = () => {
    if (!results || !results.results) return;

    const csvContent = [
      ['Tweet Text', 'Prediction', 'Confidence', 'Is Disaster'],
      ...results.results.map(r => [
        `"${r.text.replace(/"/g, '""')}"`,
        r.prediction,
        (r.confidence * 100).toFixed(1) + '%',
        r.is_disaster ? 'Yes' : 'No'
      ])
    ].map(row => row.join(',')).join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'disaster_tweets_classification.csv';
    a.click();
    window.URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow-sm p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">
          Bulk Tweet Classification
        </h2>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="bulk-tweets" className="block text-sm font-medium text-gray-700 mb-2">
              Tweet Texts (One per line)
            </label>
            <textarea
              id="bulk-tweets"
              value={tweets}
              onChange={(e) => setTweets(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent"
              rows={10}
              placeholder="Enter multiple tweets, one per line..."
              required
            />
            <div className="text-right text-xs text-gray-500 mt-1">
              {tweets.split('\n').filter(t => t.trim()).length} tweets
            </div>
          </div>

          <button
            type="submit"
            disabled={loading || !tweets.trim()}
            className="flex items-center space-x-2 px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-red-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? <Loader className="h-5 w-5 animate-spin" /> : <Upload className="h-5 w-5" />}
            <span>{loading ? 'Processing...' : 'Classify All Tweets'}</span>
          </button>
        </form>
      </div>

      {/* Results */}
      {results && (
        <div className="bg-white rounded-lg shadow-sm p-6">
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Classification Results</h3>
            {results.results && (
              <button
                onClick={downloadResults}
                className="flex items-center space-x-2 px-3 py-2 text-sm bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200"
              >
                <Download className="h-4 w-4" />
                <span>Download CSV</span>
              </button>
            )}
          </div>

          {results.error ? (
            <div className="flex items-center space-x-2 text-red-600">
              <AlertTriangle className="h-5 w-5" />
              <span>{results.error}</span>
            </div>
          ) : (
            <div className="space-y-4">
              {/* Summary */}
              <div className="grid grid-cols-3 gap-4">
                <div className="bg-blue-50 p-4 rounded-lg text-center">
                  <div className="text-2xl font-bold text-blue-600">{results.total_tweets}</div>
                  <div className="text-sm text-blue-700">Total Tweets</div>
                </div>
                <div className="bg-red-50 p-4 rounded-lg text-center">
                  <div className="text-2xl font-bold text-red-600">{results.disaster_tweets}</div>
                  <div className="text-sm text-red-700">Disaster Tweets</div>
                </div>
                <div className="bg-green-50 p-4 rounded-lg text-center">
                  <div className="text-2xl font-bold text-green-600">{results.non_disaster_tweets}</div>
                  <div className="text-sm text-green-700">Normal Tweets</div>
                </div>
              </div>

              {/* Detailed Results */}
              <div className="max-h-96 overflow-y-auto">
                <div className="space-y-2">
                  {results.results.map((result, index) => (
                    <div
                      key={index}
                      className={`p-3 rounded-lg border ${
                        result.is_disaster 
                          ? 'bg-red-50 border-red-200' 
                          : 'bg-green-50 border-green-200'
                      }`}
                    >
                      <div className="flex items-start space-x-3">
                        {result.is_disaster ? (
                          <AlertTriangle className="h-5 w-5 text-red-500 mt-0.5" />
                        ) : (
                          <CheckCircle className="h-5 w-5 text-green-500 mt-0.5" />
                        )}
                        <div className="flex-1">
                          <div className="text-sm text-gray-900">{result.text}</div>
                          <div className="flex items-center space-x-4 mt-2 text-xs text-gray-600">
                            <span>Confidence: {(result.confidence * 100).toFixed(1)}%</span>
                            <span className={`font-medium ${
                              result.is_disaster ? 'text-red-600' : 'text-green-600'
                            }`}>
                              {result.is_disaster ? 'DISASTER' : 'NORMAL'}
                            </span>
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default BulkClassifier;