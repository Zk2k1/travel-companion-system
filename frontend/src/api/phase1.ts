import http from './http'
import type { ApiResponse } from './health'

export interface PreferenceData {
  id?: number
  user_id?: number
  interest_tags: string[]
  budget_min: number
  budget_max: number
  travel_pace: 'relaxed' | 'moderate' | 'intensive'
  accommodation_pref: 'hostel' | 'budget' | 'comfort' | 'luxury'
  transport_pref: 'public' | 'self_drive' | 'charter' | 'mixed'
  diet_pref?: string | null
  wake_up_habit: 'early_bird' | 'normal' | 'night_owl'
  smoking_ok: boolean
  personality_tags: string[]
}

export interface VacationItem {
  id: number
  user_id: number
  title: string
  start_date: string
  end_date: string
  flexibility_days: number
  constraint_note?: string | null
  status: 'available' | 'booked' | 'expired'
  created_at: string
}

export interface AttractionItem {
  id: number
  destination_id: number
  name: string
  category?: string | null
  ticket_price: number
  suggested_hours: number
  open_time?: string | null
  address?: string | null
  transport_info?: string | null
  tags: string[]
}

export interface DestinationItem {
  id: number
  name: string
  province?: string | null
  country: string
  category: 'nature' | 'culture' | 'city' | 'island' | 'leisure'
  avg_daily_budget: number
  best_seasons: string[]
  tags: string[]
  description?: string | null
  cover_url?: string | null
  is_hot: boolean
  attractions?: AttractionItem[]
}

export interface TravelPlanItem {
  id: number
  user_id: number
  title: string
  destination_id?: number | null
  destination_name: string
  start_date: string
  end_date: string
  budget_min: number
  budget_max: number
  target_size: number
  raw_prompt?: string | null
  notes?: string | null
  status: 'draft' | 'open' | 'matched' | 'completed' | 'cancelled'
  created_at: string
  author?: {
    id: number
    username: string
    nickname: string
    city?: string | null
    credit_score: number
  }
}

export function fetchPreferenceOptionsApi(): Promise<
  ApiResponse<{ interest_tags: string[]; personality_tags: string[] }>
> {
  return http.get('/preferences/options')
}

export function fetchMyPreferenceApi(): Promise<ApiResponse<PreferenceData>> {
  return http.get('/preferences/me')
}

export function saveMyPreferenceApi(data: PreferenceData): Promise<ApiResponse<PreferenceData>> {
  return http.put('/preferences/me', data)
}

export function fetchVacationsApi(): Promise<ApiResponse<VacationItem[]>> {
  return http.get('/vacations')
}

export function createVacationApi(data: {
  title: string
  start_date: string
  end_date: string
  flexibility_days: number
  constraint_note?: string
}): Promise<ApiResponse<VacationItem>> {
  return http.post('/vacations', data)
}

export function deleteVacationApi(id: number): Promise<ApiResponse<null>> {
  return http.delete(`/vacations/${id}`)
}

export function fetchDestinationsApi(params?: {
  keyword?: string
  category?: string
  hot_only?: boolean
}): Promise<ApiResponse<DestinationItem[]>> {
  return http.get('/destinations', { params })
}

export function fetchDestinationDetailApi(id: number): Promise<ApiResponse<DestinationItem>> {
  return http.get(`/destinations/${id}`)
}

export function adminCreateDestinationApi(data: Partial<DestinationItem>): Promise<ApiResponse<DestinationItem>> {
  return http.post('/admin/destinations', data)
}

export function adminCreateAttractionApi(
  destId: number,
  data: Partial<AttractionItem>
): Promise<ApiResponse<AttractionItem>> {
  return http.post(`/admin/destinations/${destId}/attractions`, data)
}

export function fetchPlansApi(params?: {
  destination?: string
  status?: string
}): Promise<ApiResponse<TravelPlanItem[]>> {
  return http.get('/plans', { params })
}

export function fetchMyPlansApi(): Promise<ApiResponse<TravelPlanItem[]>> {
  return http.get('/plans/mine')
}

export function createPlanApi(data: {
  title: string
  destination_name: string
  start_date: string
  end_date: string
  budget_min: number
  budget_max: number
  target_size: number
  notes?: string
}): Promise<ApiResponse<TravelPlanItem>> {
  return http.post('/plans', data)
}

export function updatePlanApi(
  id: number,
  data: Partial<TravelPlanItem>
): Promise<ApiResponse<TravelPlanItem>> {
  return http.put(`/plans/${id}`, data)
}

export function deletePlanApi(id: number): Promise<ApiResponse<null>> {
  return http.delete(`/plans/${id}`)
}
