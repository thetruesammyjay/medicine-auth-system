import { MedicineData } from '../types';

interface ResultCardProps {
  status: 'verified' | 'unverified' | 'error';
  identifier: string;
  message?: string;
  data?: MedicineData;
  onScanAnother: () => void;
}

export function ResultCard({ status, identifier, message, data, onScanAnother }: ResultCardProps) {
  const isVerified = status === 'verified';
  
  return (
    <div className={`glass-card rounded-3xl p-8 shadow-lg border-t-8 ${isVerified ? 'border-t-green-500' : 'border-t-red-500'} relative overflow-hidden`}>
      
      {/* Result Header Icon */}
      <div className="flex justify-center mb-6 relative">
        <div className={`absolute inset-0 blur-2xl opacity-50 rounded-full ${isVerified ? 'bg-green-400' : 'bg-red-400'} scale-150`}></div>
        <div className={`w-24 h-24 rounded-full flex items-center justify-center text-5xl text-white relative z-10 shadow-lg ${isVerified ? 'bg-gradient-to-br from-green-400 to-green-600' : 'bg-gradient-to-br from-red-400 to-red-600'}`}>
          <i className={`bi ${isVerified ? 'bi-check2-circle' : 'bi-shield-x'}`}></i>
        </div>
      </div>

      {/* Title */}
      <div className="text-center mb-8">
        <h2 className={`text-3xl font-bricolage font-bold mb-2 ${isVerified ? 'text-green-600' : 'text-red-600'}`}>
          {isVerified ? 'Medicine Verified' : 'Warning: Unverified'}
        </h2>
        <p className="text-slate-600">
          {isVerified 
            ? 'This product is authentic and safe to consume.' 
            : message || 'This product could not be found in our authorized database. Do not consume.'}
        </p>
      </div>

      {/* Details Card */}
      <div className="bg-slate-50 rounded-xl p-5 border border-slate-100 mb-8 space-y-4">
        <div className="flex justify-between items-center pb-3 border-b border-slate-200">
          <span className="text-slate-500 text-sm">Searched ID</span>
          <span className="font-medium text-slate-800 font-mono">{identifier || 'N/A'}</span>
        </div>
        
        {isVerified && data && (
          <>
            {Object.entries(data).map(([key, value]) => {
              if (!value) return null;
              const formattedKey = key.split('_').map(word => word.charAt(0).toUpperCase() + word.slice(1)).join(' ');
              return (
                <div key={key} className="flex justify-between items-center pb-3 border-b last:border-0 border-slate-200">
                  <span className="text-slate-500 text-sm">{formattedKey}</span>
                  <span className="font-medium text-slate-800">{value as string}</span>
                </div>
              );
            })}
          </>
        )}
      </div>

      {/* Actions */}
      <div className="flex justify-center">
        <button 
          onClick={onScanAnother}
          className="w-full py-3 px-4 rounded-xl bg-primary-600 text-white font-medium text-center shadow-md hover:bg-primary-700 hover:shadow-lg transition-all"
        >
          Scan Another
        </button>
      </div>
    </div>
  );
}
