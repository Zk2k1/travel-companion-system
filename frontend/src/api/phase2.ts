import http from './http'
import type { ApiResponse } from './health'

export interface ParsedDemandData {
  source: 'deepseek' | 'rule_fallback'
  model_name: string
  latency_ms: number
  fallback_reason?: string | null
  parsed: {
    title: string
    destination_name: string
    start_date: string
    end_date: string
    budget_min: number
    budget_max: number
    target_size: number
    interest_tags: string[]
    travel_pace: string
    smoking_ok: boolean
    special_constraints: string[]
  }
}

export interface PartnerRecommendation {
  target_plan_id: number
  target_user_id: number
  target_nickname: string
  target_city?: string | null
  target_credit_score: number
  target_destination: string
  target_dates: string
  target_budget: string
  total_score: number
  time_score: number
  budget_score: number
  interest_score: number
  habit_score: number
  overlap_days: number
  explanation: {
    summary: string
    reasons: string[]
    common_interests: string[]
  }
}

export interface TeamOptimizeResult {
  source_plan: {
    id: number
    title: string
    destination_name: string
    start_date: string
    end_date: string
    budget_per_person: number
  }
  optimal_team: {
    objective: number
    compatibility_score: number
    avg_score: number
    min_pair_score: number
    common_overlap_days: number
    budget_overlap: number
    feasible: boolean
    common_start?: string | null
    common_end?: string | null
    elapsed_ms: number
    members: Array<{
      user_id: number
      plan_id: number
      nickname: string
      city?: string | null
      credit_score: number
      destination_name: string
      dates: string
      budget: string
      interest_tags: string[]
      is_anchor: boolean
      match_with_anchor: number
    }>
  }
  algorithm_comparison: Array<{
    algorithm: string
    objective: number
    compatibility_score: number
    avg_score: number
    min_pair_score: number
    common_overlap_days: number
    feasible: boolean
    elapsed_ms: number
  }>
}

export interface TeamItem {
  id: number
  plan_id?: number | null
  leader_id: number
  leader_nickname: string
  name: string
  destination_name: string
  start_date: string
  end_date: string
  budget_per_person: number
  max_members: number
  current_members: number
  compatibility_score?: number | null
  description?: string | null
  status: string
  created_at: string
  members: Array<{
    id: number
    user_id: number
    role: string
    join_status: string
    nickname: string
    city?: string | null
    credit_score: number
  }>
}

export interface TeamApplicationItem {
  id: number
  team_id: number
  team_name?: string
  destination_name?: string
  user_id: number
  nickname?: string
  credit_score?: number
  type: 'apply' | 'invite'
  message?: string | null
  status: 'pending' | 'approved' | 'rejected' | 'cancelled'
  created_at: string
}

export function parseDemandApi(raw_text: string): Promise<ApiResponse<ParsedDemandData>> {
  return http.post('/ai/parse-demand', { raw_text })
}

export function matchPartnersApi(payload: {
  plan_id: number
  top_k?: number
  same_destination_only?: boolean
}): Promise<ApiResponse<{ source_plan: any; recommendations: PartnerRecommendation[] }>> {
  return http.post('/matching/partners', payload)
}

export function optimizeTeamApi(payload: {
  plan_id: number
  team_size: number
  min_overlap_days: number
  min_credit_score: number
  alpha_fairness: number
}): Promise<ApiResponse<TeamOptimizeResult>> {
  return http.post('/matching/teams', payload)
}

export function fetchTeamsApi(params?: { mine?: boolean; status?: string }): Promise<ApiResponse<TeamItem[]>> {
  return http.get('/teams', { params })
}

export function createTeamApi(payload: {
  plan_id?: number
  name: string
  destination_name: string
  start_date: string
  end_date: string
  budget_per_person: number
  max_members: number
  compatibility_score?: number
  description?: string
  invite_user_ids?: number[]
}): Promise<ApiResponse<TeamItem>> {
  return http.post('/teams', payload)
}

export function submitTeamApplicationApi(
  teamId: number,
  payload: { type: 'apply' | 'invite'; target_user_id?: number; message?: string }
): Promise<ApiResponse<{ id: number; status: string }>> {
  return http.post(`/teams/${teamId}/applications`, payload)
}

export function fetchTeamApplicationsApi(teamId: number): Promise<ApiResponse<TeamApplicationItem[]>> {
  return http.get(`/teams/${teamId}/applications`)
}

export function fetchMyApplicationsApi(): Promise<ApiResponse<TeamApplicationItem[]>> {
  return http.get('/teams/my-applications')
}

export function reviewApplicationApi(
  teamId: number,
  appId: number,
  status: 'approved' | 'rejected' | 'cancelled'
): Promise<ApiResponse<{ id: number; status: string }>> {
  return http.put(`/teams/${teamId}/applications/${appId}`, { status })
}
