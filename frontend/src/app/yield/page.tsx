"use client";

import { useState, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  ArrowLeft, TrendingUp, Loader2, AlertTriangle,
  CheckCircle, IndianRupee, SlidersHorizontal,
  ArrowUpRight, ArrowDownRight, Info, Minus
} from "lucide-react";
import Link from "next/link";
import axios from "axios";

// Realistic demo for a 5-ha rice farm in Karnataka
const DEMO_DATA = {
  crop: "Rice",
  season: "Kharif",
  state: "Karnataka",
  area: "5",
  annual_rainfall: "1150",
  fertilizer: "120",   // kg per hectare
  pesticide: "2.5",    // kg per hectare
};

export default function YieldPage() {
  const [formData, setFormData] = useState({
    crop: "", season: "", state: "", area: "",
    annual_rainfall: "", fertilizer: "", pesticide: ""
  });
  const [loading, setLoading] = useState(false);
  const [yieldResult, setYieldResult] = useState<any | null>(null);
  const [profitResult, setProfitResult] = useState<any>(null);

  // What-If Simulation
  const [simLoading, setSimLoading] = useState(false);
  const [simFertilizer, setSimFertilizer] = useState<number>(120);
  const [simRainfall, setSimRainfall] = useState<number>(1150);
  const [simYieldResult, setSimYieldResult] = useState<any | null>(null);
  const [simProfitResult, setSimProfitResult] = useState<any>(null);

  const resultsRef = useRef<HTMLDivElement>(null);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) =>
    setFormData({ ...formData, [e.target.name]: e.target.value });

  const loadPreset = () => {
    setFormData(DEMO_DATA);
    setYieldResult(null);
    setProfitResult(null);
    setSimYieldResult(null);
    setSimProfitResult(null);
  };

  const buildPayload = (data: typeof formData, fert: number, rain: number) => ({
    crop: data.crop.trim(),
    season: data.season.trim(),
    state: data.state.trim(),
    area: parseFloat(data.area),
    annual_rainfall: rain,
    fertilizer: fert,
    pesticide: parseFloat(data.pesticide),
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setYieldResult(null);
    setProfitResult(null);
    setSimYieldResult(null);
    setSimProfitResult(null);

    try {
      const payload = buildPayload(formData, parseFloat(formData.fertilizer), parseFloat(formData.annual_rainfall));
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const [yieldRes, profitRes] = await Promise.all([
        axios.post(`${apiUrl}/api/predict/yield`, payload),
        axios.post(`${apiUrl}/api/predict/profit_risk`, payload),
      ]);
      setYieldResult(yieldRes.data);
      setProfitResult(profitRes.data);

      setSimFertilizer(payload.fertilizer);
      setSimRainfall(payload.annual_rainfall);

      setTimeout(() =>
        resultsRef.current?.scrollIntoView({ behavior: "smooth", block: "start" }), 200);
    } catch (error: any) {
      const msg = error.response?.data?.detail || "Backend unavailable — is it running?";
      alert(`Error: ${msg}`);
    } finally {
      setLoading(false);
    }
  };

  const runSimulation = async () => {
    if (!formData.crop) return;
    setSimLoading(true);
    try {
      const payload = buildPayload(formData, simFertilizer, simRainfall);
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const [yRes, pRes] = await Promise.all([
        axios.post(`${apiUrl}/api/predict/yield`, payload),
        axios.post(`${apiUrl}/api/predict/profit_risk`, payload),
      ]);
      setSimYieldResult(yRes.data);
      setSimProfitResult(pRes.data);
    } catch {
      // silently ignore sim errors
    } finally {
      setSimLoading(false);
    }
  };

  const fmtINR = (v: number) =>
    new Intl.NumberFormat("en-IN", { maximumFractionDigits: 0 }).format(v);

  const deltaIcon = (cur: number, base: number) => {
    if (!cur) return null;
    if (cur > base) return <ArrowUpRight size={16} className="text-green-400" />;
    if (cur < base) return <ArrowDownRight size={16} className="text-red-400" />;
    return <Minus size={16} className="text-stone-400" />;
  };

  const riskColor = (c: number) => {
    if (c === 0) return "bg-emerald-50 border-emerald-200 text-emerald-700";
    if (c === 1) return "bg-amber-50 border-amber-200 text-amber-700";
    return "bg-red-50 border-red-200 text-red-700";
  };

  return (
    <main className="min-h-screen bg-stone-50 py-10 px-4">
      <div className="max-w-4xl mx-auto space-y-8">
        {/* Back */}
        <Link href="/" className="inline-flex items-center text-stone-500 hover:text-stone-900 transition-colors text-sm">
          <ArrowLeft size={18} className="mr-1.5" /> Back to Home
        </Link>

        {/* Header */}
        <div>
          <h1 className="text-4xl font-bold text-stone-900 flex items-center gap-3">
            <TrendingUp className="text-amber-500" size={36} /> Yield & Profit Analysis
          </h1>
          <p className="text-stone-500 mt-1">
            Enter your farm details to estimate crop yield, projected net profit, and financial risk.
          </p>
        </div>

        {/* Form */}
        <div className="bg-white rounded-3xl p-8 border border-stone-200 shadow-sm">
          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="flex items-center justify-between">
              <p className="text-sm text-stone-400">All area-based values are <strong>per hectare</strong>.</p>
              <button
                type="button"
                onClick={loadPreset}
                className="text-sm font-semibold text-amber-600 hover:text-amber-700 bg-amber-50 px-4 py-1.5 rounded-lg transition-colors"
              >
                ⚡ Load Demo Data
              </button>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-5">
              {[
                { label: "Crop Name", name: "crop", type: "text", placeholder: "e.g. Rice" },
                { label: "Season", name: "season", type: "text", placeholder: "e.g. Kharif" },
                { label: "State", name: "state", type: "text", placeholder: "e.g. Karnataka" },
                { label: "Area (ha)", name: "area", type: "number", step: "0.1", placeholder: "e.g. 5" },
                { label: "Annual Rainfall (mm)", name: "annual_rainfall", type: "number", step: "1", placeholder: "e.g. 1150" },
                { label: "Fertilizer (kg/ha)", name: "fertilizer", type: "number", step: "1", placeholder: "e.g. 120" },
                { label: "Pesticide (kg/ha)", name: "pesticide", type: "number", step: "0.1", placeholder: "e.g. 2.5" },
              ].map(f => (
                <div key={f.name} className="space-y-1.5">
                  <label className="text-sm font-medium text-stone-700">{f.label}</label>
                  <input
                    required
                    type={f.type}
                    name={f.name}
                    step={f.step}
                    placeholder={f.placeholder}
                    value={formData[f.name as keyof typeof formData]}
                    onChange={handleChange}
                    className="w-full px-4 py-2.5 rounded-xl bg-stone-50 border border-stone-200
                               focus:outline-none focus:ring-2 focus:ring-amber-400/30 focus:border-amber-400
                               transition-all text-sm placeholder:text-stone-300"
                  />
                </div>
              ))}
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-4 rounded-xl bg-stone-900 hover:bg-stone-800 text-white font-semibold
                         flex items-center justify-center gap-2 transition-all disabled:opacity-60"
            >
              {loading ? <><Loader2 className="animate-spin" size={18} /> Analysing…</> : "Run Analysis"}
            </button>
          </form>
        </div>

        {/* Results */}
        <AnimatePresence>
          {yieldResult && profitResult && (
            <motion.div
              ref={resultsRef}
              initial={{ opacity: 0, y: 24 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="space-y-6"
            >
              {/* KPI Cards */}
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">

                {/* Yield */}
                <div className="bg-white rounded-3xl p-6 border border-stone-200 shadow-sm flex flex-col items-center text-center relative overflow-hidden">
                  <span className="absolute top-0 right-0 bg-green-100 text-green-700 text-xs font-bold px-2.5 py-1 rounded-bl-xl">
                    95% CI
                  </span>
                  <p className="text-stone-500 text-sm font-medium mb-1">Estimated Yield</p>
                  <h2 className="text-5xl font-extrabold text-stone-900">{yieldResult.predicted_yield.toFixed(2)}</h2>
                  <p className="text-xs text-stone-400 mt-1">tonnes / hectare</p>
                  <p className="text-xs text-stone-400 mt-2 bg-stone-50 rounded-lg px-3 py-1">
                    Range: {yieldResult.yield_low} – {yieldResult.yield_high} t/ha
                  </p>
                </div>

                {/* Profit */}
                <div className="bg-white rounded-3xl p-6 border border-stone-200 shadow-sm flex flex-col items-center text-center relative overflow-hidden">
                  <span className="absolute top-0 right-0 bg-green-100 text-green-700 text-xs font-bold px-2.5 py-1 rounded-bl-xl">
                    88–112%
                  </span>
                  <p className="text-stone-500 text-sm font-medium mb-1">Projected Net Profit</p>
                  <div className="flex items-center text-emerald-600">
                    <IndianRupee size={26} />
                    <h2 className="text-4xl font-extrabold">{fmtINR(profitResult.profit)}</h2>
                  </div>
                  <p className="text-xs text-stone-400 mt-1">₹{fmtINR(profitResult.profit_per_ha)} / hectare</p>
                  <p className="text-xs text-stone-400 mt-2 bg-stone-50 rounded-lg px-3 py-1">
                    Range: ₹{fmtINR(profitResult.profit_low)} – ₹{fmtINR(profitResult.profit_high)}
                  </p>
                </div>

                {/* Risk */}
                <div className={`rounded-3xl p-6 border flex flex-col items-center text-center justify-center ${riskColor(profitResult.risk_class)}`}>
                  <p className="text-sm font-medium opacity-80 mb-2">Financial Risk</p>
                  <div className="flex items-center gap-2">
                    {profitResult.risk_class === 0
                      ? <CheckCircle size={32} />
                      : <AlertTriangle size={32} />}
                    <h2 className="text-4xl font-extrabold">{profitResult.risk_label}</h2>
                  </div>
                  <p className="text-xs opacity-60 mt-2">Based on rainfall variability & crop profile</p>
                </div>
              </div>

              {/* What-If Simulator */}
              <div className="bg-stone-900 rounded-3xl p-8 border border-stone-800 text-white">
                <div className="flex items-start gap-4 mb-6">
                  <div className="p-3 bg-stone-800 rounded-xl shrink-0">
                    <SlidersHorizontal className="text-amber-400" size={22} />
                  </div>
                  <div>
                    <h3 className="text-xl font-bold">"What If" Simulator</h3>
                    <p className="text-stone-400 text-sm mt-0.5">
                      Adjust rainfall or fertilizer and see how it shifts your profit and yield in real-time.
                    </p>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-6">
                  {/* Fertilizer Slider */}
                  <div className="space-y-3">
                    <div className="flex justify-between text-sm">
                      <span className="text-stone-300 font-medium">Fertilizer (kg/ha)</span>
                      <span className="text-amber-400 font-bold">{simFertilizer}</span>
                    </div>
                    <input
                      type="range" min="0" max="300" step="5"
                      value={simFertilizer}
                      onChange={e => setSimFertilizer(Number(e.target.value))}
                      className="w-full accent-amber-400"
                    />
                    <div className="flex justify-between text-xs text-stone-500">
                      <span>0 kg</span><span>300 kg</span>
                    </div>
                  </div>

                  {/* Rainfall Slider */}
                  <div className="space-y-3">
                    <div className="flex justify-between text-sm">
                      <span className="text-stone-300 font-medium">Annual Rainfall (mm)</span>
                      <span className="text-blue-400 font-bold">{simRainfall}</span>
                    </div>
                    <input
                      type="range" min="200" max="3000" step="50"
                      value={simRainfall}
                      onChange={e => setSimRainfall(Number(e.target.value))}
                      className="w-full accent-blue-400"
                    />
                    <div className="flex justify-between text-xs text-stone-500">
                      <span>200 mm</span><span>3000 mm</span>
                    </div>
                  </div>
                </div>

                {/* Simulation output row */}
                <div className="bg-stone-800 rounded-2xl p-5 flex flex-col sm:flex-row justify-between gap-5 items-center">
                  <div className="flex gap-10">
                    <div>
                      <p className="text-stone-400 text-xs mb-1">Simulated Yield</p>
                      <div className="flex items-center gap-1.5 text-2xl font-bold">
                        {simYieldResult
                          ? <>{simYieldResult.predicted_yield.toFixed(2)} {deltaIcon(simYieldResult.predicted_yield, yieldResult.predicted_yield)}</>
                          : <span className="text-stone-500 text-base">—  run simulation</span>
                        }
                      </div>
                      {simYieldResult && (
                        <p className="text-xs text-stone-500 mt-0.5">t/ha</p>
                      )}
                    </div>
                    <div>
                      <p className="text-stone-400 text-xs mb-1">Simulated Profit</p>
                      <div className="flex items-center gap-1.5 text-2xl font-bold">
                        {simProfitResult
                          ? <><IndianRupee size={18} />{fmtINR(simProfitResult.profit)} {deltaIcon(simProfitResult.profit, profitResult.profit)}</>
                          : <span className="text-stone-500 text-base">—  run simulation</span>
                        }
                      </div>
                      {simProfitResult && (
                        <p className="text-xs text-stone-500 mt-0.5">₹{fmtINR(simProfitResult.profit_per_ha)}/ha</p>
                      )}
                    </div>
                  </div>

                  <button
                    onClick={runSimulation}
                    disabled={simLoading}
                    className="shrink-0 px-6 py-3 bg-amber-500 hover:bg-amber-400 text-stone-900
                               font-bold rounded-xl transition-colors disabled:opacity-60 flex items-center gap-2"
                  >
                    {simLoading ? <Loader2 className="animate-spin" size={18} /> : null}
                    Update Projection
                  </button>
                </div>
              </div>

              {/* Info note */}
              <div className="flex gap-2 text-xs text-stone-400 items-start">
                <Info size={14} className="shrink-0 mt-0.5" />
                <span>
                  Projections based on historical Indian agricultural data (2001–2015). 
                  Profit estimates use crop-specific market benchmarks and are adjusted for rainfall and fertilizer adequacy.
                </span>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </main>
  );
}
