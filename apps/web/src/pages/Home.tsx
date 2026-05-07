import { Link } from 'react-router-dom';

export default function Home() {
  return (
    <div className="flex flex-col items-center justify-center text-center max-w-3xl mx-auto space-y-12">
      {/* Floating Icons Background */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none -z-10">
        <i className="bi bi-capsule text-primary-200 text-5xl absolute top-20 left-[10%] float-animation" style={{ animationDelay: '0s' }}></i>
        <i className="bi bi-bandaid text-blue-200 text-6xl absolute top-40 right-[15%] float-animation" style={{ animationDelay: '1.5s' }}></i>
        <i className="bi bi-heart-pulse text-indigo-100 text-7xl absolute bottom-40 left-[20%] float-animation" style={{ animationDelay: '0.7s' }}></i>
        <i className="bi bi-prescription2 text-primary-100 text-5xl absolute bottom-20 right-[25%] float-animation" style={{ animationDelay: '2s' }}></i>
      </div>

      <div className="space-y-6">
        <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-white border border-primary-100 text-primary-700 text-sm font-medium shadow-sm">
          <span className="relative flex h-2.5 w-2.5">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-primary-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-primary-500"></span>
          </span>
          Live Verification Network
        </div>
        <h1 className="text-5xl md:text-7xl font-extrabold font-bricolage text-slate-900 tracking-tight">
          Verify Medicine <br className="hidden md:block" />
          <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary-600 to-blue-500">
            Authenticity Instantly
          </span>
        </h1>
        <p className="text-lg md:text-xl text-slate-600 max-w-2xl mx-auto font-light">
          Protect yourself from counterfeit drugs. Scan the barcode or enter the NAFDAC number to verify your medication in real-time.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 w-full max-w-2xl">
        <Link to="/scan" className="group relative p-8 glass-card rounded-2xl hover:border-primary-300 transition-all hover:glow-effect flex flex-col items-center gap-4 text-center cursor-pointer">
          <div className="w-16 h-16 rounded-full bg-primary-50 text-primary-600 flex items-center justify-center text-3xl group-hover:scale-110 group-hover:bg-primary-600 group-hover:text-white transition-all duration-300">
            <i className="bi bi-upc-scan"></i>
          </div>
          <div>
            <h3 className="text-xl font-bold font-bricolage text-slate-800 mb-1">Scan Barcode</h3>
            <p className="text-sm text-slate-500">Use your camera to scan medicine packaging</p>
          </div>
        </Link>

        <Link to="/manual" className="group relative p-8 glass-card rounded-2xl hover:border-blue-300 transition-all hover:bg-white flex flex-col items-center gap-4 text-center cursor-pointer">
          <div className="w-16 h-16 rounded-full bg-blue-50 text-blue-600 flex items-center justify-center text-3xl group-hover:scale-110 group-hover:bg-blue-600 group-hover:text-white transition-all duration-300">
            <i className="bi bi-keyboard"></i>
          </div>
          <div>
            <h3 className="text-xl font-bold font-bricolage text-slate-800 mb-1">Manual Entry</h3>
            <p className="text-sm text-slate-500">Type NAFDAC or verification number</p>
          </div>
        </Link>
      </div>
    </div>
  );
}
