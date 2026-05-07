import { Routes, Route, Link } from 'react-router-dom';
import Home from './pages/Home';
import Scanner from './pages/Scanner';
import ManualEntry from './pages/ManualEntry';
import Result from './pages/Result';

function App() {
  return (
    <div className="min-h-screen bg-slate-50 font-outfit text-slate-900 selection:bg-primary-200">
      {/* Background shapes for layout visual interest */}
      <div className="fixed inset-0 -z-10 overflow-hidden pointer-events-none">
        <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] rounded-full bg-primary-100/50 blur-3xl"></div>
        <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] rounded-full bg-blue-100/50 blur-3xl"></div>
      </div>

      <nav className="fixed top-0 left-0 right-0 z-50 pt-4 px-4">
        <div className="max-w-6xl mx-auto">
          <div className="bg-white/95 backdrop-blur-[20px] border border-primary-600/10 shadow-[0_4px_30px_rgba(0,0,0,0.05)] rounded-full px-6 py-3 flex items-center justify-between">
            <Link to="/" className="flex flex-shrink-0 items-center hover:scale-105 transition-transform duration-300">
              <img src="/MedVerify.png" alt="MedVerify Logo" className="h-10 w-auto" />
            </Link>
            
            <div className="flex items-center">
              <Link to="/" className="text-sm font-medium text-slate-600 hover:text-primary-600 transition-colors flex items-center gap-2">
                <i className="bi bi-house-door"></i> Home
              </Link>
            </div>
          </div>
        </div>
      </nav>

      <main className="max-w-6xl mx-auto px-4 pt-28 pb-12">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/scan" element={<Scanner />} />
          <Route path="/manual" element={<ManualEntry />} />
          <Route path="/result" element={<Result />} />
        </Routes>
      </main>
      
      <footer className="mt-auto py-6 border-t border-slate-200/50 bg-white/50">
        <div className="max-w-7xl mx-auto px-4 text-center text-sm text-slate-500">
          <p>© 2026 MedVerify. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
}

export default App;
