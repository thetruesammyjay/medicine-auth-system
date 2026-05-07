export interface Drug {
  id: string;
  name: string;
  nafdac_number: string;
  manufacturer: string;
  manufacturing_date: string;
  expiry_date: string;
  batch_number: string;
  is_verified: boolean;
}

export interface DrugVerificationResponse {
  message: string;
  is_authentic: boolean;
  drug?: Drug;
  scan_metadata?: {
    location?: string;
    timestamp: string;
  };
}
