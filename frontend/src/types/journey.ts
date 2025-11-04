export interface Journey {
  id: string;
  from_zone: number;
  to_zone: number;
  timestamp?: string;
}

export interface JourneyWithFare extends Journey {
  fare_amount: number;
  journey_number?: number;
  is_same_zone?: boolean;
}

export interface FareCalculationRequest {
  journeys: Journey[];
}

export interface FareCalculationResponse {
  journeys: JourneyWithFare[];
  total_fare: number;
  date: string;
}

export interface Zone {
  id: number;
  number: number;
  name: string;
  description?: string;
  station_count?: number;
  stations?: Station[];
}

export interface Station {
  id: number;
  name: string;
  code?: string;
  zone_id: number;
  zone_number?: number;
  zone_name?: string;
  address?: string;
}

export interface FareRule {
  id?: number;
  from_zone_id: number;
  to_zone_id: number;
  fare_amount: number;
  is_active?: boolean;
  from_zone_number?: number;
  to_zone_number?: number;
  is_same_zone?: boolean;
  created_at?: string;
  updated_at?: string;
}
