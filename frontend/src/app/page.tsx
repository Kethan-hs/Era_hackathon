"use client";

import { motion } from "framer-motion";
import { Leaf, Droplets, TrendingUp, ArrowRight } from "lucide-react";
import Link from "next/link";

export default function Home() {
  return (
    <main className="flex-1 flex flex-col items-center justify-center relative overflow-hidden px-4">
      {/* Background decoration */}
      <div className="absolute top-0 left-0 w-full h-full overflow-hidden -z-10 pointer-events-none">
        <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] rounded-full bg-agri-green-500/10 blur-[100px]" />
        <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] rounded-full bg-agri-gold-500/10 blur-[100px]" />
      </div>

      <div className="max-w-5xl w-full mx-auto flex flex-col items-center text-center space-y-12 py-20">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="space-y-6"
        >
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-agri-green-50 text-agri-green-700 text-sm font-medium border border-agri-green-500/20 mb-4">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-agri-green-500 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-agri-green-600"></span>
            </span>
            AgriSmart AI System Active
          </div>
          <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight text-stone-900">
            Intelligent Farming, <br />
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-agri-green-600 to-agri-green-400">
              Maximum Yield.
            </span>
          </h1>
          <p className="text-xl text-stone-600 max-w-2xl mx-auto">
            Leverage advanced machine learning to predict crop yields, get intelligent planting recommendations, and estimate financial risks.
          </p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="grid grid-cols-1 md:grid-cols-2 gap-6 w-full max-w-4xl"
        >
          <Link href="/recommend" className="group">
            <div className="flex flex-col h-full p-8 rounded-3xl bg-white border border-stone-200 shadow-sm hover:shadow-xl hover:border-agri-green-200 transition-all duration-300 relative overflow-hidden">
              <div className="absolute top-0 right-0 p-8 opacity-5 group-hover:opacity-10 group-hover:scale-110 transition-all duration-500">
                <Leaf size={120} />
              </div>
              <div className="h-14 w-14 rounded-2xl bg-agri-green-50 text-agri-green-600 flex items-center justify-center mb-6">
                <Leaf size={28} />
              </div>
              <h3 className="text-2xl font-bold text-stone-900 mb-3">Crop Recommendation</h3>
              <p className="text-stone-600 mb-8 flex-1">
                Analyze soil nutrients (N, P, K) and environmental factors to determine the most optimal crop for your land.
              </p>
              <div className="flex items-center text-agri-green-600 font-semibold group-hover:gap-2 transition-all">
                Start Analysis <ArrowRight size={18} className="ml-1" />
              </div>
            </div>
          </Link>

          <Link href="/yield" className="group">
            <div className="flex flex-col h-full p-8 rounded-3xl bg-white border border-stone-200 shadow-sm hover:shadow-xl hover:border-agri-gold-200 transition-all duration-300 relative overflow-hidden">
              <div className="absolute top-0 right-0 p-8 opacity-5 group-hover:opacity-10 group-hover:scale-110 transition-all duration-500">
                <TrendingUp size={120} />
              </div>
              <div className="h-14 w-14 rounded-2xl bg-amber-50 text-amber-600 flex items-center justify-center mb-6">
                <TrendingUp size={28} />
              </div>
              <h3 className="text-2xl font-bold text-stone-900 mb-3">Yield & Profit Prediction</h3>
              <p className="text-stone-600 mb-8 flex-1">
                Estimate expected production volume, calculate projected profits, and assess financial risks for your next harvest.
              </p>
              <div className="flex items-center text-amber-600 font-semibold group-hover:gap-2 transition-all">
                Calculate Yield <ArrowRight size={18} className="ml-1" />
              </div>
            </div>
          </Link>
        </motion.div>
      </div>
    </main>
  );
}
