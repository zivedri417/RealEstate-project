import React from 'react';

const MarketResults = ({ data }) => {
    if (!data) return null;

    // Formatting helpers
    const formatCurrency = (val) => val ? `$${Number(val).toLocaleString(undefined, { maximumFractionDigits: 0 })}` : 'N/A';
    const formatNumber = (val, decimals = 1) => val ? Number(val).toLocaleString(undefined, { maximumFractionDigits: decimals }) : 'N/A';
    const formatPercent = (val) => val ? `${(Number(val) * 100).toFixed(1)}%` : 'N/A';

    // Color Logic Helpers
    const getYieldColor = (val) => {
        if (!val) return 'text-white';
        const num = Number(val);
        if (num > 0.06) return 'text-emerald-400 font-bold'; // > 6% -> Good
        if (num < 0.03) return 'text-rose-400 font-bold';    // < 3% -> Bad
        return 'text-white';
    };

    const getDaysColor = (val) => {
        if (!val) return 'text-white';
        const num = Number(val);
        if (num < 45) return 'text-emerald-400 font-bold';   // < 45 days -> Fast/Good
        if (num > 90) return 'text-rose-400 font-bold';      // > 90 days -> Slow/Bad
        return 'text-white';
    };

    const getPendingColor = (val) => {
        if (!val) return 'text-white';
        const num = Number(val);
        if (num > 0.5) return 'text-emerald-400 font-bold';  // > 0.5 -> Hot/Good
        if (num < 0.1) return 'text-rose-400 font-bold';     // < 0.1 -> Cold/Bad
        return 'text-white';
    };

    const getRentColor = (val) => {
        if (!val) return 'text-white';
        const num = Number(val);
        if (num > 2000) return 'text-emerald-400 font-bold'; // > $2000 -> Good
        return 'text-white'; // No red threshold defined yet
    };

    const getPriceReducedColor = (val) => {
        if (!val) return 'text-white';
        const num = Number(val);
        if (num < 0.10) return 'text-emerald-400 font-bold'; // < 10% -> Stable/Good
        if (num > 0.30) return 'text-rose-400 font-bold';    // > 30% -> Dropping/Bad
        return 'text-white';
    };

    // Tooltip Helper
    const Tooltip = ({ text, children }) => (
        <div className="group relative flex flex-col items-center justify-center z-10 w-full">
            <span className="text-slate-400 text-sm uppercase tracking-wider font-medium mb-1 cursor-help underline decoration-dotted decoration-slate-600 underline-offset-4 hover:text-slate-300 transition-colors">
                {children}
            </span>
            <div className="absolute bottom-full mb-3 w-48 p-3 bg-slate-800 text-white text-xs rounded-xl shadow-xl border border-slate-600 opacity-0 group-hover:opacity-100 transition-all duration-200 pointer-events-none translate-y-2 group-hover:translate-y-0 z-50">
                {text}
                <div className="absolute top-full left-1/2 -translate-x-1/2 border-8 border-transparent border-t-slate-600"></div>
            </div>
        </div>
    );

    return (
        <div className="w-full max-w-6xl mx-auto mt-12 mb-20 animate-fade-in">

            <div className="bg-slate-900 rounded-3xl shadow-2xl border border-slate-700"> {/* Removed overflow-hidden to allow tooltips */}

                {/* Header */}
                {/* Header */}
                <div className="p-8 pb-0 text-center">
                    <h2 className="text-4xl md:text-5xl font-bold text-white mb-2">
                        {data.location}
                    </h2>
                    {data.approx_zip_count > 1 && (
                        <p className="text-white font-bold text-xl mb-2">
                            (Average of {data.approx_zip_count} areas)
                        </p>
                    )}
                    <p className="text-slate-400 uppercase tracking-widest text-sm">Updated Market Analysis</p>
                </div>

                {/* Grid Layout - 3 Columns x 2 Rows */}
                <div className="grid grid-cols-1 md:grid-cols-3 mt-8 border-t border-slate-700">

                    {/* 1. Avg Value */}
                    <div className="p-8 flex flex-col items-center justify-center text-center border-b md:border-b-0 md:border-r border-slate-700 hover:bg-slate-800/30 transition-colors">
                        <div className="w-12 h-12 mb-3 bg-slate-800 rounded-full flex items-center justify-center text-slate-300">
                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-6 h-6"><path strokeLinecap="round" strokeLinejoin="round" d="M2.25 12l8.954-8.955c.44-.439 1.152-.439 1.591 0L21.75 12M4.5 9.75v10.125c0 .621.504 1.125 1.125 1.125H9.75v-4.875c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125V21h4.125c.621 0 1.125-.504 1.125-1.125V9.75M8.25 21h8.25" /></svg>
                        </div>
                        <span className="text-slate-400 text-sm uppercase tracking-wider font-medium mb-1">Avg Property Value</span>
                        <span className="text-3xl font-bold text-white tracking-tight">{formatCurrency(data.average_price)}</span>
                    </div>

                    {/* 2. Avg Rent */}
                    <div className="p-8 flex flex-col items-center justify-center text-center border-b md:border-b-0 md:border-r border-slate-700 hover:bg-slate-800/30 transition-colors">
                        <div className="w-12 h-12 mb-3 bg-slate-800 rounded-full flex items-center justify-center text-slate-300">
                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-6 h-6"><path strokeLinecap="round" strokeLinejoin="round" d="M12 6v12m-3-2.818l.879.659c1.171.879 3.07.879 4.242 0 1.172-.879 1.172-2.303 0-3.182C13.536 12.219 12.768 12 12 12c-.725 0-1.45-.22-2.003-.659-1.106-.879-1.106-2.303 0-3.182s2.9-.879 4.006 0l.415.33M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
                        </div>
                        <span className="text-slate-400 text-sm uppercase tracking-wider font-medium mb-1">Avg Monthly Rent</span>
                        <span className={`text-3xl ${getRentColor(data.average_rent)} tracking-tight`}>{formatCurrency(data.average_rent)}</span>
                    </div>

                    {/* 3. Pending Ratio */}
                    <div className="p-8 flex flex-col items-center justify-center text-center border-b md:border-b-0 border-slate-700 hover:bg-slate-800/30 transition-colors">
                        <div className="w-12 h-12 mb-3 bg-slate-800 rounded-full flex items-center justify-center text-slate-300">
                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-6 h-6"><path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m0 12.75h7.5m-7.5 3H12M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" /></svg>
                        </div>
                        <Tooltip text="The ratio of pending listings to active listings. Higher ratio (e.g. > 0.5) indicates a fast-moving 'hot' market.">
                            Pending Ratio
                        </Tooltip>
                        <span className={`text-3xl ${getPendingColor(data.pending_ratio)} tracking-tight`}>{formatNumber(data.pending_ratio, 2)}</span>
                    </div>

                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 border-t border-slate-700">

                    {/* 4. Days on Market */}
                    <div className="p-8 flex flex-col items-center justify-center text-center border-b md:border-b-0 md:border-r border-slate-700 hover:bg-slate-800/30 transition-colors">
                        <div className="w-12 h-12 mb-3 bg-slate-800 rounded-full flex items-center justify-center text-slate-300">
                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-6 h-6"><path strokeLinecap="round" strokeLinejoin="round" d="M12 6v6h4.5m4.5 0a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
                        </div>
                        <Tooltip text="The median number of days a property stays on the market before being sold.">
                            Median Days
                        </Tooltip>
                        <span className={`text-3xl ${getDaysColor(data.days_on_market)} tracking-tight`}>{formatNumber(data.days_on_market, 0)} days</span>
                    </div>

                    {/* 5. Avg Annual Yield */}
                    <div className="p-8 flex flex-col items-center justify-center text-center border-b md:border-b-0 md:border-r border-slate-700 hover:bg-slate-800/30 transition-colors">
                        <div className="w-12 h-12 mb-3 bg-slate-800 rounded-full flex items-center justify-center text-slate-300">
                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-6 h-6"><path strokeLinecap="round" strokeLinejoin="round" d="M2.25 18L9 11.25l4.306 4.307a11.95 11.95 0 015.814-5.519l2.74-1.22m0 0l-5.94-2.28m5.94 2.28l-2.28 5.941" /></svg>
                        </div>
                        <Tooltip text="Annual Gross Yield: (Monthly Rent * 12) / Property Price. Indicates raw return on investment.">
                            Avg Annual Yield
                        </Tooltip>
                        <span className={`text-3xl ${getYieldColor(data.average_yield)} tracking-tight`}>{formatPercent(data.average_yield)}</span>
                    </div>

                    {/* 6. Price Reduced Share */}
                    <div className="p-8 flex flex-col items-center justify-center text-center hover:bg-slate-800/30 transition-colors">
                        <div className="w-12 h-12 mb-3 bg-slate-800 rounded-full flex items-center justify-center text-slate-300">
                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-6 h-6"><path strokeLinecap="round" strokeLinejoin="round" d="M9.568 3H5.25A2.25 2.25 0 003 5.25v4.318c0 .597.237 1.17.659 1.591l9.581 9.581c.699.699 1.78.872 2.607.33a18.095 18.095 0 005.223-5.223c.542-.827.369-1.908-.33-2.607L11.16 3.66A2.25 2.25 0 009.568 3z" /><path strokeLinecap="round" strokeLinejoin="round" d="M6 6h.008v.008H6V6z" /></svg>
                        </div>
                        <Tooltip text="Percentage of active listings that have had a price cut. High numbers indicate a buyer's market.">
                            Price Reduced Share
                        </Tooltip>
                        <span className={`text-3xl ${getPriceReducedColor(data.price_reduced_share)} tracking-tight`}>{formatPercent(data.price_reduced_share)}</span>
                    </div>

                </div>

            </div>
        </div>
    );
};

export default MarketResults;
