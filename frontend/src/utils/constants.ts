// Application constants

export const APP_CONFIG = {
  name: 'PearlCard Fare Calculator',
  description: 'Calculate your daily metro fares across zones',
  version: '1.0.0',
} as const;

export const JOURNEY_CONFIG = {
  maxJourneysPerDay: 20,
  minJourneysPerDay: 1,
  defaultZone: 1,
  maxZone: 3,
  minZone: 1,
} as const;

export const UI_CONFIG = {
  notificationDuration: 5000, // 5 seconds
  debounceDelay: 300, // 300ms
  animationDuration: 200, // 200ms
} as const;

export const API_CONFIG = {
  baseUrl: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  timeout: 10000, // 10 seconds
  retryAttempts: 3,
} as const;

export const STORAGE_KEYS = {
  journeys: 'pearlcard_journeys',
  theme: 'pearlcard_theme',
  userPreferences: 'pearlcard_preferences',
} as const;

export const ZONE_COLORS = {
  1: 'bg-blue-100 text-blue-800 border-blue-200',
  2: 'bg-green-100 text-green-800 border-green-200',
  3: 'bg-purple-100 text-purple-800 border-purple-200',
} as const;

export const FARE_RULES = {
  '1-1': 40,
  '1-2': 55,
  '2-1': 55,
  '1-3': 65,
  '3-1': 65,
  '2-2': 35,
  '2-3': 45,
  '3-2': 45,
  '3-3': 30,
} as const;

export const ERROR_MESSAGES = {
  networkError: 'Network error. Please check your connection and try again.',
  serverError: 'Server error. Please try again later.',
  validationError: 'Please check your input and try again.',
  unknownError: 'An unexpected error occurred. Please try again.',
} as const;
