import { JOURNEY_CONFIG } from './constants';

/**
 * Validation utilities for the application
 */

export function isValidZone(zone: number): boolean {
  return zone >= JOURNEY_CONFIG.minZone && zone <= JOURNEY_CONFIG.maxZone;
}

export function isValidJourneyCount(count: number): boolean {
  return count >= JOURNEY_CONFIG.minJourneysPerDay && count <= JOURNEY_CONFIG.maxJourneysPerDay;
}

export function validateEmail(email: string): boolean {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
}

export function validatePhoneNumber(phone: string): boolean {
  // Simple phone validation - adjust based on requirements
  const phoneRegex = /^\+?[\d\s\-\(\)]+$/;
  return phoneRegex.test(phone) && phone.replace(/\D/g, '').length >= 10;
}

export function sanitizeInput(input: string): string {
  return input.trim().replace(/[<>]/g, '');
}

export function isValidUrl(url: string): boolean {
  try {
    new URL(url);
    return true;
  } catch {
    return false;
  }
}

export function validateJourneyData(journeys: any[]): string[] {
  const errors: string[] = [];

  if (!Array.isArray(journeys)) {
    errors.push('Journeys must be an array');
    return errors;
  }

  if (!isValidJourneyCount(journeys.length)) {
    errors.push(`Journey count must be between ${JOURNEY_CONFIG.minJourneysPerDay} and ${JOURNEY_CONFIG.maxJourneysPerDay}`);
  }

  journeys.forEach((journey, index) => {
    if (!journey.from_zone || !isValidZone(journey.from_zone)) {
      errors.push(`Journey ${index + 1}: Invalid from zone`);
    }
    
    if (!journey.to_zone || !isValidZone(journey.to_zone)) {
      errors.push(`Journey ${index + 1}: Invalid to zone`);
    }
  });

  return errors;
}
