import React, { useState } from 'react';
import axios from 'axios';
import { Send, AlertTriangle, CheckCircle, Loader } from 'lucide-react';

const TweetClassifier = ({ onPrediction }) => {
  const [tweetText, setTweetText] = useState('');
  const [keyword, setKeyword] = useState('');
  const [location, setLocation] = useState('');
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!tweetText.trim()) return;

    setLoading(true);
    try {
      const response = await axios.post('/tweets/predict_single/', {
        text: tweetText,
        keyword: keyword,
        location: location
      });
      
      setPrediction(response.data);
      onPrediction && onPrediction();
    } catch (error) {
      console.error('Error classifying tweet:', error);
      setPrediction({
        error: 'Failed to classify tweet. Please try again.'
      });
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setTweetText('');
    setKeyword('');
    setLocation('');
    setPrediction(null);
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow-sm p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">
          Tweet Disaster Classification
        </h2>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="tweet" className="block text-sm font-medium text-gray-700 mb-2">
              Tweet Text
            </label>
            <textarea
              id="tweet"
              value={tweetText}
              onChange={(e) => setTweetText(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent"
              rows={4}
              placeholder="Enter tweet text to classify..."
              maxLength={280}
              required
            />
            <div className="text-right text-xs text-gray-500 mt-1">
              {tweetText.length}/280 characters
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label htmlFor="keyword" className="block text-sm font-medium text-gray-700 mb-2">
                Keyword (Optional)
              </label>
              <input
                type="text"
                id="keyword"
                value={keyword}
                onChange={(e) => setKeyword(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent"
                placeholder="e.g., earthquake, fire, flood"
              />
            </div>

            <div>
              <label htmlFor="location" className="block text-sm font-medium text-gray-700 mb-2">
                Location (Optional)
              </label>
              <input
                type="text"
                id="location"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent"
                placeholder="e.g., New York, USA"
              />
            </div>
          </div>

          <div className="flex space-x-3">
            <button
              type="submit"
              disabled={loading || !tweetText.trim()}
              className="flex items-center space-x-2 px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-red-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? <Loader className="h-5 w-5 animate-spin" /> : <Send className="h-5 w-5" />}
              <span>{loading ? 'Classifying...' : 'Classify Tweet'}</span>
            </button>

            <button
              type="button"
              onClick={resetForm}
              className="px-4 py-2 border border-gray-300 text-gray-700 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-gray-500 focus:ring-offset-2"
            >
              Reset
            </button>
          </div>
        </form>
      </div>

      {/* Prediction Result */}
      {prediction && (
        <div className="bg-white rounded-lg shadow-sm p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Classification Result</h3>
          
          {prediction.error ? (
            <div className="flex items-center space-x-2 text-red-600">
              <AlertTriangle className="h-5 w-5" />
              <span>{prediction.error}</span>
            </div>
          ) : (
            <div className="space-y-4">
              <div className={`flex items-center space-x-3 p-4 rounded-lg ${
                prediction.is_disaster 
                  ? 'bg-red-50 border border-red-200' 
                  : 'bg-green-50 border border-green-200'
              }`}>
                {prediction.is_disaster ? (
                  <AlertTriangle className="h-6 w-6 text-red-500" />
                ) : (
                  <CheckCircle className="h-6 w-6 text-green-500" />
                )}
                <div>
                  <div className={`font-semibold ${
                    prediction.is_disaster ? 'text-red-800' : 'text-green-800'
                  }`}>
                    {prediction.is_disaster ? 'DISASTER TWEET DETECTED' : 'NON-DISASTER TWEET'}
                  </div>
                  <div className={`text-sm ${
                    prediction.is_disaster ? 'text-red-600' : 'text-green-600'
                  }`}>
                    Confidence: {(prediction.confidence * 100).toFixed(1)}%
                  </div>
                </div>
              </div>

              <div className="bg-gray-50 p-4 rounded-lg">
                <h4 className="font-medium text-gray-900 mb-2">Tweet Details</h4>
                <div className="space-y-2 text-sm text-gray-600">
                  <div><strong>Text:</strong> {tweetText}</div>
                  {keyword && <div><strong>Keyword:</strong> {keyword}</div>}
                  {location && <div><strong>Location:</strong> {location}</div>}
                  <div><strong>Tweet ID:</strong> {prediction.tweet_id}</div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default TweetClassifier;