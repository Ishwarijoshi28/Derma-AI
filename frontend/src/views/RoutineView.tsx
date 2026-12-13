import React, { useEffect, useState } from 'react';
import { api } from '../api';
import { RoutineResponse } from '../types';
import { Sun, Moon, Calendar, Clock, CheckCircle, Sparkles } from 'lucide-react';

const formatRoutineDualPrice = (product?: { price?: string | null; price_inr?: string | null; price_usd?: string | null }): string | null => {
  if (!product) return null;
  if (product.price_inr && product.price_usd) {
    return `Price: ${product.price_inr} · USD: ${product.price_usd}`;
  }
  if (product.price_inr) {
    return `Price: ${product.price_inr} · USD: Unavailable`;
  }
  if (product.price_usd) {
    return `INR: Unavailable · USD: ${product.price_usd}`;
  }
  if (product.price) {
    return product.price;
  }
  return 'Price unavailable';
};

export const RoutineView: React.FC = () => {
  const [routine, setRoutine] = useState<RoutineResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [completedSteps, setCompletedSteps] = useState<Record<string, boolean>>(() => {
    try {
      const saved = localStorage.getItem('dermavision_routine_completed');
      return saved ? JSON.parse(saved) : {};
    } catch {
      return {};
    }
  });

  const toggleStep = (key: string) => {
    const updated = { ...completedSteps, [key]: !completedSteps[key] };
    setCompletedSteps(updated);
    localStorage.setItem('dermavision_routine_completed', JSON.stringify(updated));
  };

  useEffect(() => {
    api.getRoutine()
      .then(setRoutine)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="p-12 text-center text-xs text-slate-400">Loading daily care schedule...</div>;
  }

  return (
    <div className="space-y-8 max-w-4xl mx-auto animate-in fade-in duration-300">
      <div>
        <h2 className="text-2xl font-black text-slate-800 dark:text-slate-100">Personalized Care Routine</h2>
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
          Morning, Night, and Weekly schedules calibrated to your skin type, age, and identified conditions. Check off items as you complete them.
        </p>
      </div>

      {routine?.focus_areas && (
        <div className="flex flex-wrap gap-2 items-center bg-white dark:bg-slate-900 p-4 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm transition-colors">
          <span className="text-xs font-bold text-slate-700 dark:text-slate-300 flex items-center space-x-1.5">
            <Sparkles className="w-3.5 h-3.5 text-mint-500" />
            <span>Primary Clinical Targets:</span>
          </span>
          {routine.focus_areas.map((fa, i) => (
            <span key={i} className="text-xs font-semibold px-2.5 py-1 rounded-full bg-mint-50 dark:bg-mint-950/60 text-mint-700 dark:text-mint-300 border border-mint-200 dark:border-mint-800">
              {fa}
            </span>
          ))}
        </div>
      )}

      {/* Morning Routine */}
      <div className="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200/80 dark:border-slate-800 shadow-md transition-colors">
        <div className="flex items-center space-x-2.5 mb-5 pb-3 border-b border-slate-100 dark:border-slate-800">
          <div className="w-8 h-8 rounded-xl bg-amber-50 dark:bg-amber-950/60 text-amber-500 flex items-center justify-center">
            <Sun className="w-4 h-4" />
          </div>
          <div>
            <h3 className="font-bold text-sm text-slate-800 dark:text-slate-100">Morning Regimen (Protect & Hydrate)</h3>
            <p className="text-[11px] text-slate-500 dark:text-slate-400">Prepare skin barrier and shield against UV and oxidation</p>
          </div>
        </div>

        <div className="space-y-4">
          {routine?.morning.map((step) => {
            const stepKey = `morning-${step.step}`;
            const isDone = !!completedSteps[stepKey];
            return (
              <div
                key={step.step}
                onClick={() => toggleStep(stepKey)}
                className={`flex items-start space-x-4 p-3.5 rounded-2xl border transition-all cursor-pointer ${
                  isDone
                    ? 'bg-emerald-50/60 dark:bg-emerald-950/20 border-emerald-200 dark:border-emerald-800/60'
                    : 'bg-slate-50 dark:bg-slate-800/60 border-slate-200/70 dark:border-slate-750 hover:border-mint-300'
                }`}
              >
                <button
                  type="button"
                  className="mt-0.5 shrink-0"
                >
                  {isDone ? (
                    <CheckCircle className="w-5 h-5 text-emerald-500" />
                  ) : (
                    <span className="w-5 h-5 rounded-full bg-gradient-to-tr from-[#0294a5] to-[#7d7bf2] text-white flex items-center justify-center text-[10px] font-bold">
                      {step.step}
                    </span>
                  )}
                </button>
                <div className="flex-1">
                  <div className="flex items-center justify-between">
                    <div className={`text-xs font-bold ${isDone ? 'line-through text-slate-400 dark:text-slate-500' : 'text-slate-800 dark:text-slate-100'}`}>
                      {step.category}: {step.product?.name}
                    </div>
                    <span className="text-[10px] font-mono text-slate-400 dark:text-slate-500 flex items-center space-x-1">
                      <Clock className="w-3 h-3 inline mr-1" />{step.time}
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">{step.instruction}</p>
                  <div className="flex flex-wrap items-center justify-between gap-2 mt-1.5">
                    <div className="text-[11px] text-mint-600 dark:text-mint-400 font-semibold">Benefit: {step.product?.benefit}</div>
                    {formatRoutineDualPrice(step.product) && (
                      <div className="text-[11px] font-mono font-bold text-slate-600 dark:text-slate-300 bg-white dark:bg-slate-900 px-2 py-0.5 rounded-md border border-slate-200 dark:border-slate-700">
                        {formatRoutineDualPrice(step.product)}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Night Routine */}
      <div className="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200/80 dark:border-slate-800 shadow-md transition-colors">
        <div className="flex items-center space-x-2.5 mb-5 pb-3 border-b border-slate-100 dark:border-slate-800">
          <div className="w-8 h-8 rounded-xl bg-indigo-50 dark:bg-indigo-950/60 text-indigo-500 flex items-center justify-center">
            <Moon className="w-4 h-4" />
          </div>
          <div>
            <h3 className="font-bold text-sm text-slate-800 dark:text-slate-100">Night Regimen (Repair & Regenerate)</h3>
            <p className="text-[11px] text-slate-500 dark:text-slate-400">Cellular turnover, deep lipid replenishment, and active repair</p>
          </div>
        </div>

        <div className="space-y-4">
          {routine?.night.map((step) => {
            const stepKey = `night-${step.step}`;
            const isDone = !!completedSteps[stepKey];
            return (
              <div
                key={step.step}
                onClick={() => toggleStep(stepKey)}
                className={`flex items-start space-x-4 p-3.5 rounded-2xl border transition-all cursor-pointer ${
                  isDone
                    ? 'bg-emerald-50/60 dark:bg-emerald-950/20 border-emerald-200 dark:border-emerald-800/60'
                    : 'bg-slate-50 dark:bg-slate-800/60 border-slate-200/70 dark:border-slate-750 hover:border-lavender-300'
                }`}
              >
                <button
                  type="button"
                  className="mt-0.5 shrink-0"
                >
                  {isDone ? (
                    <CheckCircle className="w-5 h-5 text-emerald-500" />
                  ) : (
                    <span className="w-5 h-5 rounded-full bg-gradient-to-tr from-[#7d7bf2] to-[#0294a5] text-white flex items-center justify-center text-[10px] font-bold">
                      {step.step}
                    </span>
                  )}
                </button>
                <div className="flex-1">
                  <div className="flex items-center justify-between">
                    <div className={`text-xs font-bold ${isDone ? 'line-through text-slate-400 dark:text-slate-500' : 'text-slate-800 dark:text-slate-100'}`}>
                      {step.category}: {step.product?.name}
                    </div>
                    <span className="text-[10px] font-mono text-slate-400 dark:text-slate-500 flex items-center space-x-1">
                      <Clock className="w-3 h-3 inline mr-1" />{step.time}
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">{step.instruction}</p>
                  <div className="flex flex-wrap items-center justify-between gap-2 mt-1.5">
                    <div className="text-[11px] text-lavender-600 dark:text-lavender-400 font-semibold">Benefit: {step.product?.benefit}</div>
                    {formatRoutineDualPrice(step.product) && (
                      <div className="text-[11px] font-mono font-bold text-slate-600 dark:text-slate-300 bg-white dark:bg-slate-900 px-2 py-0.5 rounded-md border border-slate-200 dark:border-slate-700">
                        {formatRoutineDualPrice(step.product)}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Weekly Schedule */}
      <div className="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200/80 dark:border-slate-800 shadow-md transition-colors">
        <div className="flex items-center space-x-2.5 mb-5 pb-3 border-b border-slate-100 dark:border-slate-800">
          <div className="w-8 h-8 rounded-xl bg-emerald-50 dark:bg-emerald-950/60 text-emerald-500 flex items-center justify-center">
            <Calendar className="w-4 h-4" />
          </div>
          <div>
            <h3 className="font-bold text-sm text-slate-800 dark:text-slate-100">Weekly Targeted Treatments</h3>
            <p className="text-[11px] text-slate-500 dark:text-slate-400">Exfoliation, scalp detox, and intensive care</p>
          </div>
        </div>

        <div className="space-y-4">
          {routine?.weekly.map((step) => {
            const stepKey = `weekly-${step.step}`;
            const isDone = !!completedSteps[stepKey];
            return (
              <div
                key={step.step}
                onClick={() => toggleStep(stepKey)}
                className={`flex items-start space-x-4 p-3.5 rounded-2xl border transition-all cursor-pointer ${
                  isDone
                    ? 'bg-emerald-50/60 dark:bg-emerald-950/20 border-emerald-200 dark:border-emerald-800/60'
                    : 'bg-slate-50 dark:bg-slate-800/60 border-slate-200/70 dark:border-slate-750'
                }`}
              >
                <span className="px-2.5 py-1 rounded-md bg-emerald-100 dark:bg-emerald-950 text-emerald-800 dark:text-emerald-300 text-[11px] font-bold shrink-0">
                  {step.day}
                </span>
                <div className="flex-1">
                  <div className={`text-xs font-bold ${isDone ? 'line-through text-slate-400 dark:text-slate-500' : 'text-slate-800 dark:text-slate-100'}`}>
                    {step.category}: {step.product?.name}
                  </div>
                  <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">{step.instruction}</p>
                  {formatRoutineDualPrice(step.product) && (
                    <div className="inline-block mt-1.5 text-[11px] font-mono font-bold text-slate-600 dark:text-slate-300 bg-white dark:bg-slate-900 px-2 py-0.5 rounded-md border border-slate-200 dark:border-slate-700">
                      {formatRoutineDualPrice(step.product)}
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
