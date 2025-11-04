import { z } from 'zod';

export const journeySchema = z.object({
  id: z.string(),
  from_zone: z.number().min(1, 'From zone is required').max(3, 'Invalid zone'),
  to_zone: z.number().min(1, 'To zone is required').max(3, 'Invalid zone'),
  timestamp: z.string().optional(),
});

export const journeyFormSchema = z.object({
  journeys: z
    .array(journeySchema)
    .min(1, 'At least one journey is required')
    .max(20, 'Maximum 20 journeys allowed'),
});

export const singleJourneyFormSchema = z.object({
  from_zone: z.number().min(1, 'From zone is required').max(3, 'Invalid zone'),
  to_zone: z.number().min(1, 'To zone is required').max(3, 'Invalid zone'),
});

export type JourneyFormData = z.infer<typeof journeyFormSchema>;
export type SingleJourneyFormData = z.infer<typeof singleJourneyFormSchema>;
