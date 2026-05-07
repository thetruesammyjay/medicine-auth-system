import { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Html5QrcodeScanner, Html5QrcodeScanType } from 'html5-qrcode';

export default function Scanner() {
  const navigate = useNavigate();
  const scannerRef = useRef<Html5QrcodeScanner | null>(null);
  const [error, setError] = useState<string>('');

  useEffect(() => {
    // Basic configurations for parsing the camera stream
    const config = {
      fps: 10,
      qrbox: { width: 250, height: 250 },
      aspectRatio: 1.0,
      supportedScanTypes: [Html5QrcodeScanType.SCAN_TYPE_CAMERA]
    };

    try {
      if (!scannerRef.current) {
        scannerRef.current = new Html5QrcodeScanner(
          "camera-reader",
          config,
          false
        );

        scannerRef.current.render(
          (decodedText) => {
            // Success handler - navigate to result with parsed content
            if (scannerRef.current) {
              scannerRef.current.clear().catch(console.error);
            }
            navigate(`/result?id=${encodeURIComponent(decodedText)}`);
          },
          (errorMessage) => {
            // Only log actual errors, suppress default not-found logs
            if (!errorMessage.includes("NotFound")) {
              console.log(errorMessage);
            }
          }
        );
      }
    } catch (err: any) {
      setError(err?.message || "Failed to initialize camera.");
    }

    return () => {
      // Cleanup the scanner on unmount
      if (scannerRef.current) {
        scannerRef.current.clear().catch(console.error);
        scannerRef.current = null;
      }
    };
  }, [navigate]);

  return (
    <div className="max-w-lg mx-auto mt-4">
      <div className="glass-card rounded-2xl p-6 shadow-sm flex flex-col items-center">
        <div className="text-center mb-6">
          <h2 className="text-2xl font-bold font-bricolage text-slate-800">Scan Barcode</h2>
          <p className="text-sm text-slate-500 mt-1">Align the packaging barcode within the frame</p>
        </div>

        <div className="w-full max-w-sm rounded-xl overflow-hidden bg-slate-50 border-2 border-slate-200">
          {error ? (
             <div className="p-8 text-center text-red-600 bg-red-50">
               <i className="bi bi-exclamation-triangle block text-3xl mb-2"></i>
               {error}
             </div>
          ) : (
             <div id="camera-reader" className="w-full relative scanner-container"></div>
          )}
        </div>
        
        <button 
          onClick={() => navigate('/manual')}
          className="mt-8 text-primary-600 font-medium hover:text-primary-800 transition-colors text-sm"
        >
          Having trouble scanning? Try manual entry
        </button>
      </div>

      <style>{`
        /* Overriding html5-qrcode default ugly styles */
        .scanner-container a { color: #2B83FF !important; text-decoration: none; }
        .scanner-container select, .scanner-container button {
          padding: 8px 12px; border-radius: 8px; border: 1px solid #e2e8f0;
          background: white; font-family: Outfit, sans-serif;
          margin: 4px; outline: none; cursor: pointer;
        }
        .scanner-container button:hover { background: #f8fafc; }
        #camera-reader__scan_region img { display: none !important; }
        #camera-reader__dashboard_section_csr span { display: block !important; margin-top: 10px; color: #64748b; font-size: 14px; }
      `}</style>
    </div>
  );
}
