export interface VerifyRequest {
  identifier: string;
}

export interface MedicineData {
  manufacturer?: string;
  batch_number?: string;
  expiry_date?: string;
  name?: string;
  [key: string]: any;
}

export interface VerifyResponse {
  status: 'verified' | 'unverified' | 'error';
  message?: string;
  data?: MedicineData;
}
