import React, { useState } from 'react';

const DealAnalyzer = ({ defaultLocation }) => {
    // Input State
    const [formData, setFormData] = useState({
        location: defaultLocation || '',
        price: '',
        estimated_rent: '',
        beds: '',
        baths: '',
        sqft: ''
    });

    // UI State
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [result, setResult] = useState(null);

    // Update location if prop changes
    React.useEffect(() => {
        if (defaultLocation) {
            setFormData(prev => ({ ...prev, location: defaultLocation }));
        }
    }, [defaultLocation]);

    const handleChange = (e) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value
        });
    };

    const handleAnalyze = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError(null);
        setResult(null);

        try {
            const response = await fetch('http://127.0.0.1:8000/api/analyze-deal', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    location: formData.location,
                    price: parseFloat(formData.price),
                    estimated_rent: formData.estimated_rent ? parseFloat(formData.estimated_rent) : null,
                    beds: formData.beds ? parseInt(formData.beds) : null,
                    baths: formData.baths ? parseInt(formData.baths) : null,
                    sqft: formData.sqft ? parseInt(formData.sqft) : null
                }),
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || 'Analysis failed');
            }

            setResult(data);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="w-full max-w-4xl mx-auto my-12 animate-fade-in-up">

            {/* Header / Intro */}
            <div className="text-center mb-8">
                <h2 className="text-3xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-emerald-400">
                    Smart Deal Analyzer
                </h2>
                <p className="text-slate-400 mt-2">
                    Enter a specific property's details to get an instant AI investment verdict.
                </p>
            </div>

            <div className="bg-slate-800 rounded-2xl shadow-2xl border border-slate-700 overflow-hidden">
                <div className="p-8">
                    <form onSubmit={handleAnalyze} className="grid grid-cols-1 md:grid-cols-2 gap-6">

                        {/* Location */}
                        <div className="col-span-1 md:col-span-2">
                            <label className="block text-sm font-medium text-slate-300 mb-2">Location (City, State or Zip)</label>
                            <input
                                type="text"
                                name="location"
                                value={formData.location}
                                onChange={handleChange}
                                required
                                placeholder="e.g. Austin, TX or 78701"
                                className="w-full px-4 py-3 rounded-xl bg-slate-900 border border-slate-600 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 text-white placeholder-slate-500 transition-colors"
                            />
                        </div>

                        {/* Price */}
                        <div>
                            <label className="block text-sm font-medium text-slate-300 mb-2">Listing Price ($)</label>
                            <input
                                type="number"
                                name="price"
                                value={formData.price}
                                onChange={handleChange}
                                required
                                placeholder="e.g. 450000"
                                className="w-full px-4 py-3 rounded-xl bg-slate-900 border border-slate-600 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 text-white placeholder-slate-500 transition-colors"
                            />
                        </div>

                        {/* Rent (Optional) */}
                        <div>
                            <label className="block text-sm font-medium text-slate-300 mb-2">
                                Est. Monthly Rent ($) <span className="text-slate-500 text-xs">(Optional)</span>
                            </label>
                            <input
                                type="number"
                                name="estimated_rent"
                                value={formData.estimated_rent}
                                onChange={handleChange}
                                placeholder="Leave empty for area average"
                                className="w-full px-4 py-3 rounded-xl bg-slate-900 border border-slate-600 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 text-white placeholder-slate-500 transition-colors"
                            />
                        </div>

                        {/* Submit Button */}
                        <div className="col-span-1 md:col-span-2 mt-4">
                            <button
                                type="submit"
                                disabled={loading}
                                className="w-full py-4 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white font-bold rounded-xl shadow-lg shadow-blue-900/40 transition-all transform hover:-translate-y-1 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                            >
                                {loading ? (
                                    <>
                                        <svg className="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path></svg>
                                        Analyzing Deal...
                                    </>
                                ) : (
                                    <>
                                        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={2} stroke="currentColor" className="w-5 h-5"><path strokeLinecap="round" strokeLinejoin="round" d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 002.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.456 2.456L21.75 6l-1.035.259a3.375 3.375 0 00-2.456 2.456zM16.894 20.567L16.5 21.75l-.394-1.183a2.25 2.25 0 00-1.423-1.423L13.5 18.75l1.183-.394a2.25 2.25 0 001.423-1.423l.394-1.183.394 1.183a2.25 2.25 0 001.423 1.423l1.183.394-1.183.394a2.25 2.25 0 00-1.423 1.423z" /></svg>
                                        Run AI Analysis
                                    </>
                                )}
                            </button>
                        </div>
                    </form>

                    {error && (
                        <div className="mt-6 p-4 bg-red-500/10 border border-red-500/20 text-red-400 rounded-xl text-center">
                            ⚠️ {error}
                        </div>
                    )}
                </div>

                {/* Results Section */}
                {result && (
                    <div className="border-t border-slate-700 bg-slate-900/50 p-8 animate-fade-in-up">

                        {/* Top Verdict Row */}
                        <div className="flex flex-col md:flex-row items-center justify-between gap-6 mb-8">
                            {/* Score Gauge */}
                            <div className="relative w-32 h-32 flex items-center justify-center">
                                <svg className="w-full h-full" viewBox="0 0 36 36">
                                    <path
                                        d="M18 2.0845
                                        a 15.9155 15.9155 0 0 1 0 31.831
                                        a 15.9155 15.9155 0 0 1 0 -31.831"
                                        fill="none"
                                        stroke="#334155"
                                        strokeWidth="3"
                                    />
                                    <path
                                        d="M18 2.0845
                                        a 15.9155 15.9155 0 0 1 0 31.831
                                        a 15.9155 15.9155 0 0 1 0 -31.831"
                                        fill="none"
                                        stroke={result.ai_analysis.score >= 7 ? "#10B981" : result.ai_analysis.score >= 5 ? "#F59E0B" : "#EF4444"}
                                        strokeWidth="3"
                                        strokeDasharray={`${result.ai_analysis.score * 10}, 100`}
                                    />
                                </svg>
                                <div className="absolute flex flex-col items-center">
                                    <span className="text-3xl font-bold text-white">{result.ai_analysis.score}</span>
                                    <span className="text-xs text-slate-400">/ 10</span>
                                </div>
                            </div>

                            {/* Verdict Text */}
                            <div className="flex-1 text-center md:text-left">
                                <h3 className="text-2xl font-bold text-white mb-2">{result.ai_analysis.verdict}</h3>
                                <p className="text-slate-300 leading-relaxed text-sm">
                                    {result.ai_analysis.analysis}
                                </p>
                            </div>
                        </div>

                        {/* Metrics Grid */}
                        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                            <MetricCard
                                label="Your Price"
                                value={`$${result.metrics.deal_price.toLocaleString()}`}
                                subtext={`Market: $${result.metrics.market_price.toLocaleString()}`}
                                isGood={result.metrics.deal_price < result.metrics.market_price}
                            />
                            <MetricCard
                                label="Yield (Gross)"
                                value={`${result.metrics.deal_yield.toFixed(2)}%`}
                                subtext={`Market: ${result.metrics.market_yield.toFixed(2)}%`}
                                isGood={result.metrics.deal_yield > result.metrics.market_yield}
                            />
                            <MetricCard
                                label="Est. Rent"
                                value={`$${result.metrics.deal_rent.toLocaleString()}`}
                                subtext={`Market: $${result.metrics.market_rent.toLocaleString()}`}
                                isGood={result.metrics.deal_rent >= result.metrics.market_rent}
                            />
                            <MetricCard
                                label="Price Difference"
                                value={`${Math.abs(result.metrics.price_difference_percent).toFixed(1)}%`}
                                subtext={result.metrics.price_difference_percent < 0 ? "Below Market" : "Above Market"}
                                isGood={result.metrics.price_difference_percent < 0}
                            />
                        </div>

                    </div>
                )}

            </div>
        </div>
    );
};

// Helper Component for Metrics
const MetricCard = ({ label, value, subtext, isGood, neutral }) => (
    <div className={`p-4 rounded-xl border ${neutral ? 'bg-slate-800 border-slate-700' : isGood ? 'bg-emerald-500/10 border-emerald-500/20' : 'bg-red-500/10 border-red-500/20'}`}>
        <p className="text-xs text-slate-400 uppercase tracking-wide mb-1">{label}</p>
        <p className={`text-xl font-bold ${neutral ? 'text-white' : isGood ? 'text-emerald-400' : 'text-red-400'}`}>{value}</p>
        <p className="text-xs text-slate-500 mt-1">{subtext}</p>
    </div>
);

export default DealAnalyzer;
