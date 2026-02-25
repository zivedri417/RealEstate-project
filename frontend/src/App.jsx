import React, { useState, useEffect } from 'react';
import MarketResults from './components/MarketResults';
import ZillowSearch from './components/ZillowSearch';
import Navbar from './components/Navbar';
import DealAnalyzer from './components/DealAnalyzer';

function App() {
  // --- ניהול מצב (State Management) ---

  // 1. נתונים כלליים לדף הבית
  const [topStates, setTopStates] = useState([]); // רשימת המדינות המובילות
  const [loading, setLoading] = useState(true);   // האם אנחנו עדיין טוענים נתונים?

  // 2. נתוני חיפוש
  const [searchQuery, setSearchQuery] = useState("");    // מה שהמשתמש מקליד בתיבת החיפוש
  const [searchResult, setSearchResult] = useState(null); // תוצאת החיפוש שחזרה מהשרת
  const [searchLoading, setSearchLoading] = useState(false); // האם מתבצע חיפוש כרגע?
  const [searchError, setSearchError] = useState(null);   // הודעת שגיאה אם החיפוש נכשל

  // --- טעינה ראשונית (useEffect) ---
  // פונקציה זו רצה פעם אחת בלבד כשהדף עולה (בגלל הסוגריים המרובעים הריקים בסוף)
  useEffect(() => {
    // שליפת רשימת המדינות המובילות מהשרת שלנו
    fetch('http://127.0.0.1:8000/api/top-states')
      .then(response => response.json()) // המרת התשובה ל-JSON
      .then(data => {
        setTopStates(data); // שמירת הנתונים ב-State
        setLoading(false);  // סיימנו לטעון
      })
      .catch(error => {
        console.error('Error fetching data:', error);
        setLoading(false); // גם אם נכשלנו, מסיימים את מצב הטעינה
      });
  }, []);

  // --- ניהול דפים (Routing State) ---
  const [currentPage, setCurrentPage] = useState('home'); // 'home' | 'analyzer'

  // --- פונקציה למעבר דפים ---
  const handleNavigate = (page) => {
    if (page === 'home') {
      handleHome(); // Reset search results when going home
    }
    setCurrentPage(page);
    window.scrollTo(0, 0);
  };

  const handleHome = () => {
    setSearchResult(null);
    setSearchQuery("");
    setSearchError(null);
    setCurrentPage('home');
  };

  // --- לוגיקת החיפוש ---
  const handleSearch = (e) => {
    e.preventDefault(); // מניעת רענון הדף האוטומטי של הדפדפן בעת שליחת טופס
    if (!searchQuery.trim()) return; // אם המשתמש לא כתב כלום, לא עושים כלום

    // אם אנחנו בדף האנלייזר, נעבור אוטומטית לדף הבית כדי להציג תוצאות
    if (currentPage !== 'home') {
      setCurrentPage('home');
    }

    // איפוס והכנה לחיפוש חדש
    setSearchLoading(true);
    setSearchError(null);
    setSearchResult(null);

    // שליחת בקשה לשרת עם מילת החיפוש (מקודדת ב-URL)
    fetch(`http://127.0.0.1:8000/api/market-data?query=${encodeURIComponent(searchQuery)}`)
      .then(res => res.json())
      .then(data => {
        setSearchLoading(false);
        if (data.error) {
          setSearchError(data.error); // השרת החזיר שגיאה (למשל "לא נמצא")
        } else {
          setSearchResult(data); // הצלחה! שומרים את התוצאה
        }
      })
      .catch(err => {
        console.error("Search error:", err);
        setSearchLoading(false);
        setSearchError("Failed to fetch market data."); // שגיאה טכנית בתקשורת
      });
  };

  return (
    <div className="min-h-screen bg-slate-900 font-sans text-white">
      {/* Navbar with Navigation Props */}
      <Navbar
        onNavigate={handleNavigate}
        currentPage={currentPage}
        showBack={!!searchResult}
      />

      {/* --- תצוגת דף הבית (חיפוש + תוצאות) --- */}
      {currentPage === 'home' && (
        <>
          {/* Hero Section */}
          {!searchResult && (
            <header className="relative bg-slate-900 overflow-hidden">
              <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-12 pb-16 text-center">
                <h1 className="text-4xl md:text-6xl font-extrabold text-white tracking-tight mb-6">
                  Find the Best <span className="text-blue-500">Real Estate</span> Deals
                </h1>
                <p className="mt-4 text-xl text-slate-400 max-w-2xl mx-auto mb-10">
                  Analyze market yields, rent prices, and property values in seconds.
                </p>

                <div className="max-w-2xl mx-auto relative">
                  <form onSubmit={handleSearch} className="flex items-center relative">
                    <input
                      type="text"
                      placeholder="Enter City, State, or Zip Code..."
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      className="w-full px-6 py-4 rounded-full bg-slate-800 border border-slate-700 text-white placeholder-slate-500 focus:outline-none focus:ring-4 focus:ring-blue-500/30 shadow-2xl text-lg transition-all pr-32"
                    />
                    <button
                      type="submit"
                      disabled={searchLoading}
                      className="absolute right-2 top-2 bottom-2 px-6 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-full transition-colors disabled:opacity-50"
                    >
                      {searchLoading ? 'Searching...' : 'Search'}
                    </button>
                  </form>

                  {searchError && (
                    <p className="text-red-500 mt-4 font-medium animate-pulse">{searchError}</p>
                  )}
                </div>
              </div>
            </header>
          )}

          <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-20 pt-8">
            {searchResult ? (
              <div>
                <div className="mb-6 flex justify-between items-center">
                  <h2 className="text-2xl font-bold text-white">Search Results</h2>
                </div>
                <MarketResults data={searchResult} />
                <ZillowSearch location={searchQuery} />
              </div>
            ) : (
              <div className="bg-slate-800 rounded-2xl shadow-xl overflow-hidden border border-slate-700">
                <div className="px-6 py-5 border-b border-slate-700 bg-slate-800 flex justify-between items-center">
                  <h3 className="text-lg font-bold text-white">Top Investment Opportunities</h3>
                  <span className="text-sm text-green-400 bg-green-400/10 px-3 py-1 rounded-full font-medium border border-green-400/20">Live Market Data</span>
                </div>

                <div className="overflow-x-auto">
                  <table className="w-full text-left">
                    <thead className="bg-slate-900/50 text-slate-400 font-medium uppercase tracking-wider">
                      <tr>
                        <th scope="col" className="px-6 py-4">State</th>
                        <th scope="col" className="px-6 py-4">Avg Yield (%)</th>
                        <th scope="col" className="px-6 py-4">Avg Cost ($)</th>
                        <th scope="col" className="px-6 py-4">Avg Rent ($)</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-700 text-slate-300">
                      {loading ? (
                        <tr>
                          <td colSpan="4" className="px-6 py-4 text-center text-slate-500">Loading data...</td>
                        </tr>
                      ) : (
                        topStates.map((item) => (
                          <tr key={item.state} className="hover:bg-slate-700/50 transition-colors">
                            <td className="px-6 py-4 font-semibold text-white">{item.state}</td>
                            <td className="px-6 py-4 text-emerald-400 font-bold">{item.yield}</td>
                            <td className="px-6 py-4">{item.cost}</td>
                            <td className="px-6 py-4">{item.rent}</td>
                          </tr>
                        ))
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </main>
        </>
      )}

      {/* --- תצוגת דף האנלייזר (דף נפרד) --- */}
      {currentPage === 'analyzer' && (
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-20 pt-8">
          <DealAnalyzer defaultLocation={searchQuery || ''} />
        </main>
      )}

    </div>
  );
}

export default App;
