import { useState } from 'react';
import { useNavigate } from 'react-router-dom';

export default function ManualEntry() {
  const [identifier, setIdentifier] = useState('');
  const navigate = useNavigate();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!identifier.trim()) return;
    
    // Immediate redirect to let Result page do the actual fetch and loading UI 
    navigate(`/result?id=${encodeURIComponent(identifier)}`);
  };

  return (
    <div className="max-w-md mx-auto mt-10">
      <div className="glass-card rounded-2xl p-8 shadow-sm relative overflow-hidden">
        {/* Decorative corner */}
        <div className="absolute -top-10 -right-10 w-32 h-32 bg-primary-100 rounded-full blur-2xl"></div>
        
        <div className="text-center mb-8 relative z-10">
          <div className="w-16 h-16 bg-primary-50 rounded-full flex items-center justify-center text-primary-600 text-3xl mx-auto mb-4">
            <i className="bi bi-fonts"></i>
          </div>
          <h2 className="text-2xl font-bold font-bricolage text-slate-800">Manual Verification</h2>
          <p className="text-sm text-slate-500 mt-2">Enter the ID or NAFDAC number found on the packaging to verify.</p>
        </div>

        <form onSubmit={handleSubmit} className="relative z-10 space-y-5">
          <div>
            <label htmlFor="identifier" className="block text-sm font-medium text-slate-700 mb-1">
              Verification Number
            </label>
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-400">
                <i className="bi bi-hash"></i>
              </div>
              <input
                type="text"
                id="identifier"
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
                className="block w-full pl-10 pr-3 py-3 border border-slate-200 rounded-xl focus:ring-2 focus:ring-primary-500 focus:border-primary-500 transition-colors bg-white/50"
                placeholder="e.g. NAF-123456"
                required
              />
            </div>
          </div>
          
          <button
            type="submit"
            disabled={!identifier.trim()}
            className="w-full flex justify-center items-center gap-2 py-3 px-4 border border-transparent rounded-xl shadow-sm text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed transition-all font-medium"
          >
            <i className="bi bi-shield-check"></i>
            Verify Medicine
          </button>
        </form>
      </div>
    </div>
  );
}
