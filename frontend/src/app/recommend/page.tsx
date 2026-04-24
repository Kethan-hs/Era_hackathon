"use client";

import { useState, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ArrowLeft, Leaf, Loader2, Calendar, Info, BarChart3, TrendingUp, TrendingDown, Minus } from "lucide-react";
import Link from "next/link";
import axios from "axios";

const DEMO_DATA = {
  n: "90", p: "42", k: "43",
  temperature: "23.5", humidity: "82.0",
  ph: "6.5", rainfall: "202.9"
};

export default function RecommendPage() {
  const [formData, setFormData] = useState({
    n: "", p: "", k: "", temperature: "", humidity: "", ph: "", rainfall: ""
  });
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any | null>(null);
  const resultsRef = useRef<HTMLDivElement>(null);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) =>
    setFormData({ ...formData, [e.target.name]: e.target.value });

  const loadPreset = () => {
    setFormData(DEMO_DATA);
    setResult(null);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);
    try {
      const payload = {
        n: parseFloat(formData.n), p: parseFloat(formData.p), k: parseFloat(formData.k),
        temperature: parseFloat(formData.temperature), humidity: parseFloat(formData.humidity),
        ph: parseFloat(formData.ph), rainfall: parseFloat(formData.rainfall),
      };
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const res = await axios.post(`${apiUrl}/api/predict/crop`, payload);
      setResult(res.data);
      setTimeout(() =>
        resultsRef.current?.scrollIntoView({ behavior: "smooth", block: "start" }), 200);
    } catch (error: any) {
      const detail = error.response?.data?.detail;
      const msg = Array.isArray(detail)
        ? detail.map((d: any) => `${d.loc?.join(".")} — ${d.msg}`).join("\n")
        : (detail || "Backend unavailable. Is the backend running?");
      alert(`Error: ${msg}`);
    } finally {
      setLoading(false);
    }
  };

  const impactIcon = (impact: string) => {
    if (impact === "positive") return <TrendingUp size={14} className="text-emerald-500" />;
    if (impact === "negative") return <TrendingDown size={14} className="text-red-400" />;
    return <Minus size={14} className="text-stone-400" />;
  };

  const tradeoffBadge = (level: string) => {
    if (level === "high")   return "bg-emerald-100 text-emerald-700";
    if (level === "medium") return "bg-amber-100 text-amber-700";
    return "bg-red-100 text-red-600";
  };

  return (
    <main className="min-h-screen bg-stone-50 py-10 px-4">
      <div className="max-w-3xl mx-auto space-y-8">

        {/* Back */}
        <Link href="/" className="inline-flex items-center text-stone-500 hover:text-stone-900 transition-colors text-sm">
          <ArrowLeft size={18} className="mr-1.5" /> Back to Home
        </Link>

        {/* Header */}
        <div>
          <h1 className="text-4xl font-bold text-stone-900 flex items-center gap-3">
            <Leaf className="text-emerald-500" size={36} /> Crop Recommendation
          </h1>
          <p className="text-stone-500 mt-1">
            Enter your soil and climate data to get AI-powered crop recommendations.
          </p>
        </div>

        {/* Form */}
        <div className="bg-white rounded-3xl p-8 border border-stone-200 shadow-sm">
          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="flex justify-end">
              <button
                type="button" onClick={loadPreset}
                className="text-sm font-semibold text-emerald-700 bg-emerald-50 hover:bg-emerald-100 px-4 py-1.5 rounded-lg transition-colors"
              >
                ⚡ Load Demo Data
              </button>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">
              {[
                { label: "Nitrogen (N) kg/ha",  name: "n",           placeholder: "0–300" },
                { label: "Phosphorus (P) kg/ha",name: "p",           placeholder: "0–150" },
                { label: "Potassium (K) kg/ha", name: "k",           placeholder: "0–210" },
                { label: "Temperature (°C)",    name: "temperature",  placeholder: "5–50",  step: "0.1" },
                { label: "Humidity (%)",        name: "humidity",     placeholder: "0–100", step: "0.1" },
                { label: "Soil pH",             name: "ph",           placeholder: "4.0–9.0", step: "0.1" },
                { label: "Rainfall (mm)",       name: "rainfall",     placeholder: "e.g. 202", step: "0.1" },
              ].map(f => (
                <div key={f.name} className="space-y-1.5">
                  <label className="text-sm font-medium text-stone-700">{f.label}</label>
                  <input
                    required type="number" name={f.name}
                    step={f.step || "1"} placeholder={f.placeholder}
                    value={formData[f.name as keyof typeof formData]}
                    onChange={handleChange}
                    className="w-full px-4 py-2.5 rounded-xl bg-stone-50 border border-stone-200
                               focus:outline-none focus:ring-2 focus:ring-emerald-400/30 focus:border-emerald-500
                               transition-all text-sm placeholder:text-stone-300"
                  />
                </div>
              ))}
            </div>

            <button
              type="submit" disabled={loading}
              className="w-full py-4 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold
                         flex items-center justify-center gap-2 transition-all disabled:opacity-60"
            >
              {loading ? <><Loader2 className="animate-spin" size={18} /> Analysing…</> : "Analyse & Recommend"}
            </button>
          </form>
        </div>

        {/* Results */}
        <AnimatePresence>
          {result && (
            <motion.div
              ref={resultsRef}
              initial={{ opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
              className="space-y-5"
            >
              {/* Top recommendation hero */}
              <div className="bg-gradient-to-br from-emerald-600 to-emerald-800 rounded-3xl p-8 text-white text-center relative overflow-hidden shadow-lg">
                <div className="absolute inset-0 opacity-5"
                  style={{ backgroundImage: "url('data:image/svg+xml,%3Csvg width=60 height=60 viewBox=0 0 60 60 xmlns=http://www.w3.org/2000/svg%3E%3Cg fill=none fill-rule=evenodd%3E%3Cg fill=%23ffffff fill-opacity=1%3E%3Cpath d=M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z/%3E%3C/g%3E%3C/g%3E%3C/svg%3E')" }}
                />
                <div className="absolute top-0 right-0 bg-white/20 text-white text-sm font-bold px-3 py-1 rounded-bl-xl">
                  {(result.top_crops[0].probability * 100).toFixed(1)}% Match
                </div>
                <p className="text-emerald-200 text-sm font-medium mb-2">🌱 Top Recommendation</p>
                <h2 className="text-6xl font-black capitalize tracking-tight">
                  {result.top_crops[0].crop}
                </h2>
              </div>

              {/* Info grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-5">

                {/* Top 3 alternatives */}
                <div className="bg-white rounded-3xl p-6 border border-stone-200 shadow-sm">
                  <h3 className="font-bold text-base mb-4 flex items-center gap-2 text-stone-800">
                    <BarChart3 size={18} className="text-stone-400" /> Alternative Crops
                  </h3>
                  <div className="space-y-4">
                    {result.top_crops.map((item: any, i: number) => (
                      <div key={i} className="space-y-1.5">
                        <div className="flex justify-between text-sm font-semibold">
                          <span className="capitalize">{item.crop}</span>
                          <span className="text-stone-400">{(item.probability * 100).toFixed(1)}%</span>
                        </div>
                        <div className="w-full bg-stone-100 rounded-full h-2 overflow-hidden">
                          <motion.div
                            initial={{ width: 0 }}
                            animate={{ width: `${item.probability * 100}%` }}
                            transition={{ delay: i * 0.1, duration: 0.6 }}
                            className={`h-2 rounded-full ${i === 0 ? "bg-emerald-500" : i === 1 ? "bg-emerald-300" : "bg-stone-300"}`}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Right column */}
                <div className="space-y-5">
                  {/* Why this crop */}
                  <div className="bg-white rounded-3xl p-6 border border-stone-200 shadow-sm">
                    <h3 className="font-bold text-base mb-2 flex items-center gap-2 text-stone-800">
                      <Info size={18} className="text-blue-400" /> Why this crop?
                    </h3>
                    <p className="text-stone-500 text-sm leading-relaxed">{result.explanation}</p>
                  </div>

                  {/* Seasonal calendar */}
                  <div className="bg-white rounded-3xl p-6 border border-stone-200 shadow-sm">
                    <h3 className="font-bold text-base mb-2 flex items-center gap-2 text-stone-800">
                      <Calendar size={18} className="text-amber-400" /> Seasonal Calendar
                    </h3>
                    <p className="text-stone-600 text-sm font-mono bg-stone-50 px-3 py-2 rounded-lg">
                      {result.seasonal_calendar}
                    </p>
                  </div>
                </div>
              </div>

              {/* Drivers */}
              {result.drivers && result.drivers.length > 0 && (
                <div className="bg-white rounded-3xl p-6 border border-stone-200 shadow-sm">
                  <h3 className="font-bold text-base mb-4 text-stone-800">Key Decision Factors</h3>
                  <div className="flex flex-wrap gap-2">
                    {result.drivers.map((d: any, i: number) => (
                      <div key={i} className={`flex items-center gap-1.5 text-sm px-3 py-1.5 rounded-full font-medium ${d.impact === "positive" ? "bg-emerald-50 text-emerald-700" : "bg-red-50 text-red-600"}`}>
                        {impactIcon(d.impact)}
                        {d.factor}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Tradeoff view */}
              {result.tradeoff && (
                <div className="bg-white rounded-3xl p-6 border border-stone-200 shadow-sm">
                  <h3 className="font-bold text-base mb-4 text-stone-800">Crop Profile (Tradeoffs)</h3>
                  <div className="grid grid-cols-3 gap-4 text-center">
                    {[
                      { label: "Yield Potential", key: "yield" },
                      { label: "Profit Potential", key: "profit" },
                      { label: "Risk Level", key: "risk" },
                    ].map(({ label, key }) => (
                      <div key={key} className="space-y-2">
                        <p className="text-xs text-stone-400">{label}</p>
                        <span className={`inline-block px-3 py-1 rounded-full text-sm font-bold capitalize ${tradeoffBadge(result.tradeoff[key])}`}>
                          {result.tradeoff[key]}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </main>
  );
}
