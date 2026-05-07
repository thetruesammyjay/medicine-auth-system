import { VerifyRequest, VerifyResponse } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

export const apiService = {
  /**
   * Verifies a medicine identifier (NAFDAC or Barcode) against the backend.
   */
  async verifyMedicine(request: VerifyRequest): Promise<VerifyResponse> {
    try {
      const response = await fetch(`${API_BASE_URL}/verify`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
        },
        body: JSON.stringify(request),
      });

      if (!response.ok) {
        if (response.status === 404 || response.status === 400) {
          // Backend might return 404 for unverified medications
          const errData = await response.json().catch(() => ({}));
          return { 
            status: 'unverified', 
            message: errData.detail || 'Medicine not found in authorized database.' 
          };
        }
        throw new Error(`Server returned ${response.status}`);
      }

      const data = await response.json();
      return {
        status: 'verified',
        data: data.data || data, // Handle based on exact API implementation returning structure
      };
    } catch (error) {
      console.error('Verification Error:', error);
      return { 
        status: 'error', 
        message: 'Unable to reach the verification network. Please check your connection and try again.' 
      };
    }
  }
};
