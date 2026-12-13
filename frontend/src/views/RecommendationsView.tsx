import React, { useEffect, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { api } from '../api';
import { ProductItem, RecommendationItem } from '../types';
import { AlertTriangle, ShieldCheck } from 'lucide-react';

const renderDualPriceBadges = (prod: ProductItem) => {
  const inrPrice = prod.price_inr || null;
  const usdPrice = prod.price_usd || null;
  const rawPrice = prod.price || null;

  if (inrPrice || usdPrice) {
    return (
      <div className="flex flex-col items-end gap-1 shrink-0">
        <span className="text-xs font-extrabold font-mono text-emerald-700 dark:text-emerald-300 bg-emerald-50 dark:bg-emerald-950/50 px-2 py-0.5 rounded-md border border-emerald-200 dark:border-emerald-800">
          {inrPrice ? `Price: ${inrPrice}` : 'INR: Unavailable'}
        </span>
        <span className="text-[11px] font-bold font-mono text-mint-600 dark:text-mint-400 bg-white dark:bg-slate-900 px-2 py-0.5 rounded-md border border-slate-200 dark:border-slate-700">
          {usdPrice ? `USD: ${usdPrice}` : 'USD: Unavailable'}
        </span>
      </div>
    );
  }

  return (
    <div className="flex flex-col items-end gap-1 shrink-0">
      <span className="text-[11px] font-semibold font-mono text-slate-600 dark:text-slate-300 bg-white dark:bg-slate-900 px-2 py-0.5 rounded-md border border-slate-200 dark:border-slate-700">
        {rawPrice || 'Price unavailable'}
      </span>
    </div>
  );
};

export const RecommendationsView: React.FC = () => {
  const { activeScan } = useAuth();
  const [recs, setRecs] = useState<RecommendationItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (activeScan && activeScan.recommendations?.length) {
      setRecs(activeScan.recommendations);
      setLoading(false);
    } else {
      api.getLatestRecommendations()
        .then(setRecs)
        .catch(() => {})
        .finally(() => setLoading(false));
    }
  }, [activeScan]);

  return (
    <div className="space-y-6 max-w-5xl mx-auto animate-in fade-in duration-300">
      <div>
        <h2 className="text-2xl font-black text-slate-800">Personalized Clinical Recommendations</h2>
        <p className="text-xs text-slate-500 mt-0.5">
          Customized causes, things to avoid, evidence-based remedies, dermatologist ingredients, and tiered product solutions.
        </p>
      </div>

      {loading ? (
        <div className="p-12 text-center text-xs text-slate-400">Loading recommendations...</div>
      ) : recs.length === 0 ? (
        <div className="bg-white rounded-3xl p-8 text-center text-xs text-slate-500 border border-slate-200">
          No recommendations found. Record a scan to generate personalized clinical care.
        </div>
      ) : (
        <div className="space-y-6">
          {recs.map((r, idx) => (
            <div
              key={idx}
              className="bg-white rounded-3xl p-6 border border-slate-200/80 shadow-md space-y-5"
            >
              <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                <div className="flex items-center space-x-2.5">
                  <span className="w-3 h-3 rounded-full bg-gradient-to-r from-[#0294a5] to-[#7d7bf2]"></span>
                  <h3 className="text-lg font-black text-slate-800">{r.problem}</h3>
                  <span className="text-[10px] uppercase font-bold px-2 py-0.5 rounded-full bg-mint-50 text-mint-700 border border-mint-200">
                    {r.category}
                  </span>
                </div>
              </div>

              {/* Causes & Avoid Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="bg-slate-50 rounded-2xl p-4 border border-slate-200/60">
                  <h4 className="text-xs font-bold text-slate-700 mb-2 flex items-center space-x-1.5">
                    <ShieldCheck className="w-3.5 h-3.5 text-mint-600" />
                    <span>Scientific Root Causes</span>
                  </h4>
                  <ul className="text-xs text-slate-600 space-y-1.5 list-disc pl-4">
                    {r.causes.map((c, i) => (
                      <li key={i}>{c}</li>
                    ))}
                  </ul>
                </div>

                <div className="bg-rose-50/50 rounded-2xl p-4 border border-rose-200/60">
                  <h4 className="text-xs font-bold text-rose-800 mb-2 flex items-center space-x-1.5">
                    <AlertTriangle className="w-3.5 h-3.5 text-rose-600" />
                    <span>Things to Avoid</span>
                  </h4>
                  <ul className="text-xs text-rose-700 space-y-1.5 list-disc pl-4">
                    {r.to_avoid.map((a, i) => (
                      <li key={i}>{a}</li>
                    ))}
                  </ul>
                </div>
              </div>

              {/* Home remedies & Dermatologist Ingredients */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="bg-emerald-50/40 rounded-2xl p-4 border border-emerald-200/50">
                  <h4 className="text-xs font-bold text-emerald-800 mb-1.5">Home Remedies</h4>
                  <ul className="text-xs text-emerald-700 space-y-1 list-disc pl-4">
                    {r.home_remedies.map((hr, i) => (
                      <li key={i}>{hr}</li>
                    ))}
                  </ul>
                </div>

                <div className="bg-indigo-50/40 rounded-2xl p-4 border border-indigo-200/50">
                  <h4 className="text-xs font-bold text-indigo-800 mb-1.5">Proven Active Ingredients</h4>
                  <div className="flex flex-wrap gap-1.5 mt-2">
                    {r.ingredients.map((ing, i) => (
                      <span key={i} className="text-[11px] font-semibold bg-white border border-indigo-200 text-indigo-700 px-2.5 py-1 rounded-lg">
                        {ing}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              {/* Legacy flat product strings/list OR Tiered Product Recommendations (Premium vs Affordable) */}
              {Array.isArray(r.products) && r.products.length > 0 ? (
                <div className="pt-2">
                  <h4 className="text-xs font-bold text-slate-700 dark:text-slate-300 uppercase tracking-wider mb-3">
                    Curated Product Solutions
                  </h4>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                    {r.products.map((prodItem, pIdx) => (
                      typeof prodItem === 'string' ? (
                        <div key={pIdx} className="bg-slate-50 dark:bg-slate-800/60 border border-slate-200/80 dark:border-slate-700 rounded-xl p-3 flex items-center justify-between gap-3">
                          <span className="text-xs font-semibold text-slate-800 dark:text-slate-200">{prodItem}</span>
                          <span className="text-[11px] font-mono text-slate-500 dark:text-slate-400 bg-white dark:bg-slate-900 px-2 py-0.5 rounded-md border border-slate-200 dark:border-slate-700 shrink-0">
                            Pricing unavailable
                          </span>
                        </div>
                      ) : (
                        <div key={pIdx} className="bg-slate-50 dark:bg-slate-800/60 border border-slate-200/80 dark:border-slate-700 rounded-xl p-3 flex items-center justify-between gap-3">
                          <div>
                            <div className="text-xs font-bold text-slate-800 dark:text-slate-100">{(prodItem as ProductItem).name}</div>
                            {(prodItem as ProductItem).benefit && (
                              <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">{(prodItem as ProductItem).benefit}</div>
                            )}
                          </div>
                          {renderDualPriceBadges(prodItem as ProductItem)}
                        </div>
                      )
                    ))}
                  </div>
                </div>
              ) : !Array.isArray(r.products) && (r.products?.premium?.length || r.products?.affordable?.length) ? (
                <div className="pt-2">
                  {(() => {
                    const sample = r.products?.premium?.[0] || r.products?.affordable?.[0];
                    const fxRate = sample?.exchange_rate_usd_to_inr;
                    const fxDate = sample?.exchange_rate_date;
                    return (
                      <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                        <h4 className="text-xs font-bold text-slate-700 dark:text-slate-300 uppercase tracking-wider">
                          Curated Product Solutions
                        </h4>
                        {fxRate ? (
                          <span className="text-[11px] text-slate-400 dark:text-slate-500">
                            Live rate: 1 USD = ₹{fxRate}{fxDate ? ` (${fxDate})` : ''}
                          </span>
                        ) : null}
                      </div>
                    );
                  })()}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {/* Premium */}
                    {r.products.premium && r.products.premium.length > 0 && (
                      <div className="space-y-2">
                        <div className="text-[11px] font-bold text-lavender-700 dark:text-lavender-300 uppercase tracking-wide">
                          💎 Premium & Professional Care
                        </div>
                        {r.products.premium.map((prod, pIdx) => (
                          <div key={pIdx} className="bg-slate-50 dark:bg-slate-800/60 border border-slate-200/80 dark:border-slate-700 rounded-xl p-3 flex items-center justify-between gap-3">
                            <div>
                              <div className="text-xs font-bold text-slate-800 dark:text-slate-100">{prod.name}</div>
                              <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">{prod.benefit}</div>
                            </div>
                            {renderDualPriceBadges(prod)}
                          </div>
                        ))}
                      </div>
                    )}

                    {/* Affordable */}
                    {r.products.affordable && r.products.affordable.length > 0 && (
                      <div className="space-y-2">
                        <div className="text-[11px] font-bold text-mint-700 dark:text-mint-300 uppercase tracking-wide">
                          🌿 Daily & Budget-Friendly Care
                        </div>
                        {r.products.affordable.map((prod, pIdx) => (
                          <div key={pIdx} className="bg-slate-50 dark:bg-slate-800/60 border border-slate-200/80 dark:border-slate-700 rounded-xl p-3 flex items-center justify-between gap-3">
                            <div>
                              <div className="text-xs font-bold text-slate-800 dark:text-slate-100">{prod.name}</div>
                              <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">{prod.benefit}</div>
                            </div>
                            {renderDualPriceBadges(prod)}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ) : null}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
