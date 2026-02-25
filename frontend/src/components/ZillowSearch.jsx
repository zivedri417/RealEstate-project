import React from 'react';

const ZillowSearch = ({ location }) => {

    const handleSearch = () => {
        if (!location) return;

        // "Kansas Bug" Fix:
        // Using searchQueryState directly without a numeric 'regionId' often causes Zillow 
        // to fallback to the default map view (Kansas).
        // The most robust way to force a location lookup is to use the semantic URL path.
        // Zillow will then resolve "Miami-FL" to the correct regionId and redirect correctly.

        // Cleaning: "Miami, FL" -> "Miami-FL"
        const formattedLocation = location.replace(/,/g, '').replace(/\s+/g, '-');
        const url = `https://www.zillow.com/homes/${formattedLocation}_rb/`;

        window.open(url, '_blank');
    };

    return (
        <div className="w-full max-w-4xl mx-auto mb-12 animate-fade-in-up flex justify-center">
            <button
                onClick={handleSearch}
                className="group relative inline-flex items-center justify-center px-8 py-4 font-bold text-white transition-all duration-200 bg-blue-600 font-pj rounded-full focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-600 hover:bg-blue-500 shadow-lg hover:shadow-blue-500/50 transform hover:-translate-y-1"
            >
                <span className="absolute inset-0 w-full h-full -mt-1 rounded-lg opacity-30 bg-gradient-to-b from-transparent via-transparent to-black"></span>
                <span className="relative flex items-center gap-3 text-lg">
                    {/* Zillow Icon (Simplified House/Z) */}
                    <svg role="img" viewBox="0 0 24 24" fill="currentColor" className="w-6 h-6">
                        <path d="M12 3L2 12h3v8h6v-6h2v6h6v-8h3L12 3zm5 15h-2v-6H9v6H7v-7.81l5-4.5 5 4.5V18z" />
                        <path d="M7 10.19V18h2v-6h6v6h2v-7.81l-5-4.5z" opacity=".3" />
                    </svg>
                    View Properties on Zillow
                </span>
            </button>
        </div>
    );
};

export default ZillowSearch;
