import { useSearchParams, Link, useNavigate } from 'react-router-dom';
import { useEffect, useRef } from 'react';
import { useVerifyMedicine } from '../hooks/useVerifyMedicine';
import { ResultCard } from '../components/ResultCard';

export default function Result() {
  const [searchParams] = useSearchParams();
  const idParam = searchParams.get('id');
  const navigate = useNavigate();
  const { verify, loading, result } = useVerifyMedicine();
  const hasVerifiedRef = useRef(false);

  useEffect(() => {
    if (idParam && !hasVerifiedRef.current) {
      hasVerifiedRef.current = true;
      verify(idParam);
    }
  }, [idParam, verify]);

  if (loading || !result) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[50vh] space-y-4">
        <div className="w-16 h-16 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin"></div>
        <p className="text-slate-600 font-medium animate-pulse">Running verification checks...</p>
      </div>
    );
  }

  return (
    <div className="max-w-lg mx-auto mt-6">
      <div className="mb-4">
        <Link to="/" className="text-slate-500 hover:text-primary-600 transition-colors inline-flex items-center gap-2">
          <i className="bi bi-arrow-left"></i>
          Back Home
        </Link>
      </div>
      <ResultCard 
        status={result.status} 
        identifier={idParam || ''} 
        message={result.message}
        data={result.data}
        onScanAnother={() => navigate('/scan')}
      />
    </div>
  );
}
