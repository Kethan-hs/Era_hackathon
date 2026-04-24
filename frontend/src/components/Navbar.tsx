import Link from 'next/link';
import { Leaf } from 'lucide-react';

export default function Navbar() {
  return (
    <nav className="w-full bg-white/80 backdrop-blur-md border-b border-stone-200 sticky top-0 z-50">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Logo */}
          <Link href="/" className="flex items-center gap-2 group">
            <div className="p-2 bg-emerald-100 rounded-xl group-hover:bg-emerald-200 transition-colors">
              <Leaf className="text-emerald-600" size={22} />
            </div>
            <span className="font-bold text-xl tracking-tight text-stone-900">
              AgriSmart<span className="text-emerald-600">.AI</span>
            </span>
          </Link>

          {/* Links */}
          <div className="flex items-center gap-6">
            <Link href="/recommend" className="text-sm font-medium text-stone-500 hover:text-emerald-600 transition-colors hidden sm:block">
              🌱 Recommend Crop
            </Link>
            <Link href="/yield" className="text-sm font-medium text-stone-500 hover:text-emerald-600 transition-colors hidden sm:block">
              📈 Yield & Profit
            </Link>
            <span className="text-xs font-semibold text-emerald-700 bg-emerald-50 border border-emerald-200 px-3 py-1.5 rounded-full">
              Hackathon Demo
            </span>
          </div>
        </div>
      </div>
    </nav>
  );
}
